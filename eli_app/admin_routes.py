"""HTTP routes for the ELI placement test.

Handlers use shared configuration and helpers from :mod:`eli_app.core`.
"""

from .core import *  # noqa: F401,F403 - shared Flask app and helpers

@app.route("/admin/registration-settings", methods=["POST"])
@admin_required
def save_registration_settings():
    registration_start = request.form.get("registration_start", "").strip()
    discount_end = request.form.get("discount_end", "").strip()
    try:
        start_date = datetime.strptime(registration_start, "%Y-%m-%d").date()
        end_date = datetime.strptime(discount_end, "%Y-%m-%d").date()
        if end_date < start_date:
            raise ValueError("The discount end date must be on or after the registration start date.")
    except ValueError as exc:
        flash(str(exc) if str(exc) else "Please enter valid dates.")
        return redirect(url_for("admin_homepage"))
    with get_db() as conn:
        conn.execute("""UPDATE campaign_settings SET registration_start = ?, discount_end = ?, updated_at = ? WHERE id = 1""",
                     (start_date.isoformat(), end_date.isoformat(), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
    flash("Registration and discount countdown dates have been updated.")
    return redirect(url_for("admin"))


@app.route("/admin/update-student-payment", methods=["POST"])
@admin_required
def admin_update_student_payment():
    source_table = request.form.get("source_table", "")
    record_id = request.form.get("record_id", type=int)
    new_status = request.form.get("payment_status", "").strip().lower()
    if not record_id or source_table not in {"online_reg", "booking"} or new_status not in {"approved", "paid", "pending", "rejected"}:
        abort(400)
    if new_status == "paid":
        new_status = "approved"
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    email_to_send = None
    login_url = f"{request.host_url.rstrip('/')}{url_for('student_login')}"
    with get_db() as conn:
        if source_table == "online_reg":
            conn.execute(
                "UPDATE online_course_registrations SET payment_status=?, status=? WHERE id=?",
                (new_status, new_status, record_id),
            )
            if new_status == "approved":
                info_row = conn.execute(
                    """SELECT r.student_account_id, r.contact_email, a.full_name, a.contact_email AS acct_email, c.title
                       FROM online_course_registrations r
                       JOIN student_accounts a ON a.id = r.student_account_id
                       JOIN managed_courses c ON c.id = r.course_id
                       WHERE r.id = ?""",
                    (record_id,),
                ).fetchone()
                if info_row:
                    tpl_pay_on = render_notification_template(
                        "payment_approved_online",
                        {
                            "student_name": info_row["full_name"],
                            "course_name": info_row["title"],
                            "login_url": login_url,
                        },
                    )
                    chat_body_on = (tpl_pay_on["chat_message"] or "").strip() or f"🎉 Congratulations, {info_row['full_name']}! Your payment for '{info_row['title']}' is confirmed and your Online Course is now unlocked!"
                    conn.execute(
                        """INSERT INTO student_messages
                           (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                           VALUES (0, ?, ?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                        (
                            record_id,
                            info_row["student_account_id"],
                            chat_body_on,
                            now_str,
                        ),
                    )
                    target_em = (info_row["contact_email"] or info_row["acct_email"] or "").strip()
                    if target_em and "@" in target_em and tpl_pay_on["send_email"]:
                        email_to_send = (
                            target_em,
                            tpl_pay_on["email_subject"],
                            tpl_pay_on["email_html"],
                        )
        else:
            conn.execute(
                "UPDATE course_bookings SET payment_status=? WHERE id=?",
                (new_status, record_id),
            )
            if new_status == "approved":
                b_row = conn.execute(
                    """SELECT b.id, b.student_account_id, b.full_name, b.email, a.contact_email,
                              s.schedule_label, s.course_type, s.days, s.start_time, s.meeting_url
                       FROM course_bookings b
                       JOIN course_schedules s ON s.id = b.schedule_id
                       LEFT JOIN student_accounts a ON a.id = b.student_account_id
                       WHERE b.id = ?""",
                    (record_id,),
                ).fetchone()
                if b_row:
                    tpl_pay_sc = render_notification_template(
                        "payment_approved_schedule",
                        {
                            "student_name": b_row["full_name"],
                            "course_name": b_row["schedule_label"],
                            "days": b_row["days"],
                            "time": b_row["start_time"],
                        },
                    )
                    chat_body_sc = (tpl_pay_sc["chat_message"] or "").strip() or f"🎉 Congratulations, {b_row['full_name']}! Your payment and enrollment for '{b_row['schedule_label']}' are now confirmed!"
                    if b_row["student_account_id"]:
                        conn.execute(
                            """INSERT INTO student_messages
                               (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                               VALUES (?, 0, ?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                            (
                                record_id,
                                b_row["student_account_id"],
                                chat_body_sc,
                                now_str,
                            ),
                        )
                    target_em = (b_row["email"] or b_row["contact_email"] or "").strip()
                    if target_em and "@" in target_em and tpl_pay_sc["send_email"]:
                        email_to_send = (
                            target_em,
                            tpl_pay_sc["email_subject"],
                            tpl_pay_sc["email_html"],
                        )
        # Mark notification as read whenever Admin clicks Paid OR Not Paid!
        if new_status in {"approved", "rejected"}:
            conn.execute(
                "UPDATE admin_notifications SET is_read=1 WHERE source_table=? AND record_id=?",
                (source_table, record_id),
            )
        conn.commit()
    if email_to_send:
        send_eli_email(email_to_send[0], email_to_send[1], email_to_send[2])
    if new_status == "approved":
        flash("Payment status set to Paid — Student course access is now UNLOCKED and notification sent via Chat & Email!", "success")
    else:
        flash("Payment status set to Not Paid — Student course access is now LOCKED.", "info")
    return redirect(url_for("admin"))



@app.route("/admin/account/manage/<int:account_id>", methods=["GET", "POST"])
@admin_required
def admin_manage_student_account(account_id):
    """Dedicated, clean Admin Account Management page for a single registered user account:
    - Inspect full account profile, status (Active vs. Suspended), login history & courses
    - Open Student Dashboard Preview
    - Reset Password
    - Suspend / Close or Activate Account
    - Permanently Delete Account
    """
    with get_db() as conn:
        row = conn.execute("SELECT * FROM student_accounts WHERE id=?", (account_id,)).fetchone()
        if not row:
            abort(404)
        acct = dict(row)
        if request.method == "POST":
            act = (request.form.get("action") or "save_info").strip()
            if act == "save_info":
                full_name = (request.form.get("full_name") or "").strip()[:120] or acct["full_name"]
                username = (request.form.get("username") or "").strip()[:80]
                contact_email = (request.form.get("contact_email") or "").strip()[:160]
                phone = (request.form.get("phone") or "").strip()[:40]
                category = (request.form.get("category") or "").strip().lower()
                conn.execute(
                    "UPDATE student_accounts SET full_name=?, username=?, contact_email=?, phone=?, category=? WHERE id=?",
                    (full_name, username, contact_email, phone, category, account_id),
                )
                conn.commit()
                flash(f"✓ Account details updated for '{full_name}'.", "success")
                return redirect(url_for("admin_manage_student_account", account_id=account_id))
            elif act == "reset_password":
                new_pw = (request.form.get("new_password") or "").strip()
                if len(new_pw) < 6 or len(new_pw) > 256:
                    flash("Password must be at least 6 characters long.", "error")
                else:
                    conn.execute("UPDATE student_accounts SET password_hash=? WHERE id=?", (generate_password_hash(new_pw), account_id))
                    conn.commit()
                    flash(f"🔑 Password updated for '{acct['full_name']}'! They can now log in with the new password.", "success")
                return redirect(url_for("admin_manage_student_account", account_id=account_id))
            elif act == "toggle_status":
                next_act = 0 if int(acct.get("active", 1) or 0) == 1 else 1
                conn.execute("UPDATE student_accounts SET active=? WHERE id=?", (next_act, account_id))
                conn.commit()
                flash(f"Account '{acct['full_name']}' is now {'ACTIVE' if next_act == 1 else 'SUSPENDED / CLOSED'}.", "success" if next_act == 1 else "info")
                return redirect(url_for("admin_manage_student_account", account_id=account_id))

        online_regs = [dict(r) for r in conn.execute(
            """SELECT r.*, c.title AS course_title FROM online_course_registrations r
               JOIN managed_courses c ON c.id = r.course_id WHERE r.student_account_id=? ORDER BY r.id DESC""",
            (account_id,),
        ).fetchall()]
        bookings = [dict(r) for r in conn.execute(
            """SELECT b.*, s.group_number, s.schedule_label, s.level, s.category, s.course_type
               FROM course_bookings b JOIN course_schedules s ON s.id = b.schedule_id
               WHERE b.student_account_id=? OR (TRIM(b.phone)!='' AND LOWER(TRIM(b.phone))=LOWER(TRIM(?)))
               ORDER BY b.id DESC""",
            (account_id, acct.get("phone") or ""),
        ).fetchall()]

    is_act = int(acct.get("active", 1) or 0) == 1
    content = render_template_string("""
    <section class="hero page-intro">
      <div class="kicker">🔐 ADMIN ACCOUNT CONTROL CENTER · ID #{{ acct.id }}</div>
      <h1>{{ acct.full_name }}</h1>
      <p>Manage account status, reset password, inspect personal dashboard, and review enrolled courses.</p>
      <div class="actions" style="display:flex;gap:10px;flex-wrap:wrap;margin-top:16px">
        <a class="btn btn-yellow" href="{{ url_for('admin_impersonate_student', account_id=acct.id) }}" target="_blank" rel="noopener" style="color:#28104f">👁️ Open Student Dashboard ↗</a>
        <a class="btn btn-purple" href="{{ url_for('admin') }}#admin-registered-accounts" style="border:1px solid rgba(255,255,255,.35)">← Back to Accounts Table</a>
      </div>
    </section>

    <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:20px;max-width:1180px;margin:22px auto">
      <section class="card" style="margin:0">
        <div class="kicker">1. ACCOUNT STATUS &amp; SECURITY</div>
        <h2>Status &amp; Password Control</h2>
        <div style="padding:14px 16px;border-radius:14px;background:{{ '#e9f8ef' if is_act else '#fff0f2' }};border:1.5px solid {{ '#b7e4c7' if is_act else '#ffd8df' }};margin-bottom:16px">
          <strong style="display:block;color:{{ '#176b3a' if is_act else '#a20a3b' }};font-size:15px">
            {{ '🟢 ACTIVE ACCOUNT — Student can log in normally' if is_act else '🔴 CLOSED / SUSPENDED — Student login is blocked' }}
          </strong>
          <small class="muted" style="display:block;margin-top:4px">
            Created: {{ acct.created_at or '—' }} · Last Login: {{ acct.last_login_at or 'Not recorded yet' }} · Logins: {{ acct.login_count or 0 }}
          </small>
        </div>

        <form method="post" style="margin-bottom:18px">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="action" value="toggle_status">
          {% if is_act %}
            <button type="submit" class="btn" style="width:100%;background:#fff7d6;color:#785d00;border:1.5px solid #f5d96b">🔒 Suspend / Close This Account</button>
          {% else %}
            <button type="submit" class="btn" style="width:100%;background:#176b3a;color:#fff">🔓 Reactivate This Account Now</button>
          {% endif %}
        </form>

        <form method="post" style="padding:14px;border-radius:14px;background:#faf7ff;border:1.5px solid #e3d4f4;margin-bottom:16px">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="action" value="reset_password">
          <label style="font-weight:850;color:#28104f;display:block;margin-bottom:6px">🔑 Reset Student Password</label>
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            <input type="text" name="new_password" required minlength="6" maxlength="100" placeholder="Enter new password (min 6 chars)" style="flex:1;min-width:170px">
            <button type="submit" class="btn btn-yellow" style="color:#28104f">Update Password ✓</button>
          </div>
        </form>

        <form method="post" action="{{ url_for('admin_delete_student_account', account_id=acct.id) }}" data-confirm-title="Permanently delete this account?" data-confirm-message="Delete '{{ acct.full_name }}' permanently from the database?">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <button type="submit" class="btn delete-btn" style="width:100%">🗑️ Permanently Delete Account</button>
        </form>
      </section>

      <section class="card" style="margin:0">
        <div class="kicker">2. PROFILE DETAILS</div>
        <h2>Edit Account Holder Info</h2>
        <form method="post">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="action" value="save_info">
          <div class="field"><label>Full Name *</label><input type="text" name="full_name" required value="{{ acct.full_name }}"></div>
          <div class="field"><label>Username</label><input type="text" name="username" value="{{ acct.username or '' }}"></div>
          <div class="field"><label>Email Address</label><input type="email" name="contact_email" value="{{ acct.contact_email or acct.email or '' }}"></div>
          <div class="field"><label>Phone Number</label><input type="text" name="phone" value="{{ acct.phone or '' }}"></div>
          <div class="field">
            <label>Age Category</label>
            <select name="category">
              <option value="" {% if not acct.category %}selected{% endif %}>Not set</option>
              <option value="adults" {% if acct.category == 'adults' %}selected{% endif %}>Adults (15+)</option>
              <option value="teens" {% if acct.category == 'teens' %}selected{% endif %}>Teens (10–14)</option>
              <option value="kids" {% if acct.category == 'kids' %}selected{% endif %}>Kids (5–9)</option>
            </select>
          </div>
          <button type="submit" class="btn btn-purple" style="width:100%">Save Account Information ✓</button>
        </form>
      </section>
    </div>

    <section class="card" style="max-width:1180px;margin:20px auto">
      <h2>Enrolled Courses &amp; Groups ({{ online_regs|length + bookings|length }})</h2>
      {% if online_regs or bookings %}
        <div style="display:grid;gap:10px">
          {% for r in online_regs %}
            <div style="padding:12px 16px;border-radius:14px;background:#faf7ff;border:1px solid #e5d8f4;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">
              <div><strong>💻 {{ r.course_title }}</strong> · <span class="pill">{{ r.level|level_label(r.category) }}</span></div>
              <a class="btn btn-purple" style="padding:6px 12px;min-height:32px;font-size:12px" href="{{ url_for('admin_edit_student', source_table='online_reg', record_id=r.id) }}">Manage Registration →</a>
            </div>
          {% endfor %}
          {% for b in bookings %}
            <div style="padding:12px 16px;border-radius:14px;background:#faf7ff;border:1px solid #e5d8f4;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">
              <div><strong>🏫 Group {{ '%02d'|format(b.group_number or 1) }} — {{ b.schedule_label }}</strong> · <span class="pill">{{ b.level|level_label(b.category) }}</span></div>
              <a class="btn btn-purple" style="padding:6px 12px;min-height:32px;font-size:12px" href="{{ url_for('admin_edit_student', source_table='booking', record_id=b.id) }}">Manage Booking →</a>
            </div>
          {% endfor %}
        </div>
      {% else %}
        <p class="muted">This user created an account and has not registered in any course yet.</p>
      {% endif %}
    </section>
    """, acct=acct, is_act=is_act, online_regs=online_regs, bookings=bookings, csrf_token_value=get_csrf_token())
    return page("Manage User Account · Admin", content)


@app.route("/admin/account/reset-password/<int:account_id>", methods=["POST"])
@admin_required
def admin_reset_student_account_password(account_id):
    """Allow Admin to reset/set a new password for any registered student account."""
    new_pw = (request.form.get("new_password") or "").strip()
    if len(new_pw) < 6 or len(new_pw) > 256:
        flash("Password must be at least 6 characters long.", "error")
        return redirect(url_for("admin") + "#admin-registered-accounts")
    with get_db() as conn:
        acct = conn.execute("SELECT id, full_name, username, email FROM student_accounts WHERE id=?", (account_id,)).fetchone()
        if acct:
            conn.execute(
                "UPDATE student_accounts SET password_hash=? WHERE id=?",
                (generate_password_hash(new_pw), account_id),
            )
            conn.commit()
            uname = acct["username"] or acct["email"]
            flash(f"🔑 Password updated for '{acct['full_name']}' (@{uname}). They can now log in with the new password!", "success")
    return redirect(url_for("admin") + "#admin-registered-accounts")


@app.route("/admin/account/impersonate/<int:account_id>")
@admin_required
def admin_impersonate_student(account_id):
    """Allow Admin to open and inspect any student's personal dashboard directly."""
    with get_db() as conn:
        acct = conn.execute("SELECT id, full_name FROM student_accounts WHERE id=?", (account_id,)).fetchone()
    if not acct:
        abort(404)
    session["student_account_id"] = acct["id"]
    session["admin_impersonating_student"] = True
    flash(f"Admin Preview Mode||Viewing dashboard for {acct['full_name']}. You have full visibility into their courses, progress, and certificates.", "info")
    return redirect(url_for("student_account"))


@app.route("/admin/account/toggle-status/<int:account_id>", methods=["POST"])
@admin_required
def admin_toggle_student_account_status(account_id):
    """Activate or Suspend/Close any registered student account from Admin Dashboard."""
    with get_db() as conn:
        acct = conn.execute("SELECT id, full_name, COALESCE(active, 1) AS active FROM student_accounts WHERE id=?", (account_id,)).fetchone()
        if acct:
            next_active = 0 if int(acct["active"] or 1) == 1 else 1
            conn.execute("UPDATE student_accounts SET active=? WHERE id=?", (next_active, account_id))
            conn.commit()
            state_lbl = "ACTIVATED" if next_active == 1 else "SUSPENDED / CLOSED"
            flash(f"Account for '{acct['full_name']}' is now {state_lbl}.", "success" if next_active == 1 else "info")
    return redirect(url_for("admin") + "#admin-registered-accounts")


@app.route("/admin/account/delete/<int:account_id>", methods=["POST"])
@admin_required
def admin_delete_student_account(account_id):
    """Permanently delete a registered student account and its associated records from Admin Dashboard."""
    with get_db() as conn:
        acct = conn.execute("SELECT id, full_name FROM student_accounts WHERE id=?", (account_id,)).fetchone()
        if acct:
            conn.execute("DELETE FROM student_lesson_progress WHERE student_account_id=?", (account_id,))
            conn.execute("DELETE FROM online_course_registrations WHERE student_account_id=?", (account_id,))
            conn.execute("DELETE FROM student_accounts WHERE id=?", (account_id,))
            conn.commit()
            flash(f"🗑️ Account '{acct['full_name']}' permanently deleted.", "info")
    return redirect(url_for("admin") + "#admin-registered-accounts")


@app.route("/admin/notifications/dismiss", methods=["POST"])
@admin_required
def admin_dismiss_notification():
    notif_id = request.form.get("notification_id", type=int)
    action = request.form.get("action", "single")
    with get_db() as conn:
        if action == "all":
            conn.execute("UPDATE admin_notifications SET is_read=1")
        elif action == "delete_all_read":
            conn.execute("DELETE FROM admin_notifications WHERE is_read=1")
        elif action == "delete_selected":
            raw_ids = request.form.getlist("selected_notif_ids")
            clean_ids = [int(x) for x in raw_ids if str(x).strip().isdigit()]
            if clean_ids:
                placeholders = ",".join("?" for _ in clean_ids)
                conn.execute(f"DELETE FROM admin_notifications WHERE id IN ({placeholders})", clean_ids)
                flash(f"🗑️ Deleted {len(clean_ids)} selected notification(s).", "info")
        elif action == "delete" and notif_id:
            conn.execute("DELETE FROM admin_notifications WHERE id=?", (notif_id,))
        elif notif_id:
            conn.execute("UPDATE admin_notifications SET is_read=1 WHERE id=?", (notif_id,))
        conn.commit()
    return redirect(url_for("admin") + "#admin-notifications-center")


@app.route("/admin/student/edit/<source_table>/<int:record_id>", methods=["GET", "POST"])
@admin_required
def admin_edit_student(source_table, record_id):
    """Edit a student's personal information, email, payment status, Google Meet link, or chat directly with the student."""
    if source_table not in {"online_reg", "booking"}:
        abort(404)
    pending_emails = []
    with get_db() as conn:
        if source_table == "online_reg":
            reg = conn.execute(
                """SELECT r.*, a.id AS account_id, a.full_name, a.phone, a.username, a.email, a.contact_email AS acct_email,
                          a.date_of_birth, a.address, c.title AS course_name
                   FROM online_course_registrations r
                   JOIN student_accounts a ON a.id = r.student_account_id
                   JOIN managed_courses c ON c.id = r.course_id
                   WHERE r.id = ?""",
                (record_id,),
            ).fetchone()
            if not reg:
                abort(404)
            student_data = dict(reg)
            student_data["course_type"] = "Online"
            student_data["notes"] = ""
            student_data["contact_email"] = reg["contact_email"] or reg["acct_email"] or ""
            student_data["schedule_id"] = None
            student_data["meeting_url"] = ""
            student_data["session_name"] = (reg["session_name"] if "session_name" in reg.keys() and reg["session_name"] else "") or get_active_study_session()
            has_login_account = True
        else:
            booking = conn.execute(
                """SELECT b.*, s.id AS sched_id, s.course_type AS sched_course_type, s.course_title, s.schedule_label,
                          s.category AS sched_category, s.level AS sched_level, s.meeting_url AS sched_meeting_url, s.session_name AS sched_session_name,
                          a.id AS account_id, a.username AS acct_username, a.email AS acct_email, a.contact_email AS acct_contact_email
                   FROM course_bookings b
                   JOIN course_schedules s ON s.id = b.schedule_id
                   LEFT JOIN student_accounts a ON a.id = b.student_account_id
                   WHERE b.id = ?""",
                (record_id,),
            ).fetchone()
            if not booking:
                abort(404)
            student_data = dict(booking)
            student_data["course_type"] = (
                "Live" if str(booking["sched_course_type"]).lower() == "live"
                else ("Online" if str(booking["sched_course_type"]).lower() == "online" else "In-Class")
            )
            student_data["course_name"] = (booking["course_title"] or "English Course") + " — " + booking["schedule_label"]
            student_data["username"] = booking["username"] or booking["acct_username"] or ""
            student_data["contact_email"] = booking["email"] or booking["acct_contact_email"] or ""
            student_data["schedule_id"] = booking["sched_id"]
            student_data["meeting_url"] = booking["sched_meeting_url"] or ""
            student_data["session_name"] = (booking["session_name"] if "session_name" in booking.keys() and booking["session_name"] else "") or (booking["sched_session_name"] or "") or get_active_study_session()
            has_login_account = bool(booking["account_id"] or student_data["course_type"] in {"Online", "Live"})

        if request.method == "POST":
            form_action = request.form.get("form_action", "save_info")

            # Action A: Send Chat Message & Optional Email to Student
            if form_action == "send_chat":
                msg_text = (request.form.get("message_text") or "").strip()[:1500]
                also_email = request.form.get("also_send_email") == "1"
                if msg_text:
                    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    conn.execute(
                        """INSERT INTO student_messages
                           (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                           VALUES (?, ?, ?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                        (
                            record_id if source_table == "booking" else 0,
                            record_id if source_table == "online_reg" else 0,
                            student_data.get("account_id"),
                            msg_text,
                            now_str,
                        ),
                    )
                    conn.commit()
                    target_em = (student_data.get("contact_email") or "").strip()
                    if also_email and target_em and "@" in target_em:
                        pending_emails.append((
                            target_em,
                            f"New Message from ELI Institute — {student_data['course_name']}",
                            f"""
                            <div style="font-family:Segoe UI,Arial,sans-serif;max-width:580px;margin:0 auto;padding:24px;border:1px solid #e5d8f4;border-radius:18px;background:#faf7ff">
                              <h2 style="color:#47257A;margin-top:0">Message from ELI Administration</h2>
                              <p>Hello <strong>{student_data['full_name']}</strong>,</p>
                              <div style="padding:16px;border-radius:14px;background:#ffffff;border:1px solid #e2d4f3;white-space:pre-line">{msg_text}</div>
                              <p style="margin-top:16px;font-size:13px;color:#6b5e7a">You can reply directly inside your Course Chat Box on the ELI Institute website.</p>
                            </div>
                            """,
                        ))
            else:
                # Action B: Save Student Details, Email, Google Meet Link & Password
                full_name = request.form.get("full_name", "").strip()[:120]
                phone = request.form.get("phone", "").strip()[:40]
                contact_email = request.form.get("contact_email", "").strip()[:160]
                username = request.form.get("username", "").strip()[:120]
                new_password = request.form.get("new_password", "")
                date_of_birth = request.form.get("date_of_birth", "").strip()[:20]
                address = request.form.get("address", "").strip()[:300]
                notes = request.form.get("notes", "").strip()[:1000]
                payment_method = request.form.get("payment_method", "").strip()
                payment_status = request.form.get("payment_status", "pending").strip().lower()
                session_name = compute_inclass_session_from_date(student_data.get("created_at")) if student_data.get("course_type") == "In-Class" else ""
                meeting_url = request.form.get("meeting_url", "").strip()[:500]
                if meeting_url and not re.match(r"^https?://", meeting_url, re.IGNORECASE):
                    meeting_url = "https://" + meeting_url
                if payment_status not in {"approved", "pending", "rejected"}:
                    payment_status = "pending"

                if not full_name or not phone:
                    flash("Full name and phone number are required.", "error")
                    return redirect(url_for("admin_edit_student", source_table=source_table, record_id=record_id))
                if new_password and len(new_password) < 6:
                    flash("The new password must be at least 6 characters long.", "error")
                    return redirect(url_for("admin_edit_student", source_table=source_table, record_id=record_id))

                account_id = student_data.get("account_id")
                if has_login_account:
                    if account_id:
                        if username:
                            conflict = conn.execute(
                                "SELECT id FROM student_accounts WHERE (LOWER(TRIM(username))=LOWER(?) OR LOWER(TRIM(email))=LOWER(?)) AND id!=?",
                                (username, username, account_id),
                            ).fetchone()
                            if conflict:
                                flash("That username is already used by another student account.", "error")
                                return redirect(url_for("admin_edit_student", source_table=source_table, record_id=record_id))
                            conn.execute(
                                "UPDATE student_accounts SET full_name=?, phone=?, username=?, email=?, contact_email=?, date_of_birth=?, address=? WHERE id=?",
                                (full_name, phone, username, username, contact_email, date_of_birth, address, account_id),
                            )
                        else:
                            conn.execute(
                                "UPDATE student_accounts SET full_name=?, phone=?, contact_email=?, date_of_birth=?, address=? WHERE id=?",
                                (full_name, phone, contact_email, date_of_birth, address, account_id),
                            )
                        if new_password:
                            conn.execute(
                                "UPDATE student_accounts SET password_hash=? WHERE id=?",
                                (generate_password_hash(new_password), account_id),
                            )
                    elif username and new_password:
                        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        cur = conn.execute(
                            """INSERT INTO student_accounts
                               (full_name, email, username, contact_email, password_hash, phone, date_of_birth, address, category, created_at, email_verified)
                               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
                            (
                                full_name,
                                username,
                                username,
                                contact_email,
                                generate_password_hash(new_password),
                                phone,
                                date_of_birth,
                                address,
                                student_data.get("sched_category") or "adults",
                                now_str,
                            ),
                        )
                        account_id = cur.lastrowid

                was_paid = str(student_data.get("payment_status") or "").strip().lower() in {"approved", "paid"}
                now_paid = (payment_status == "approved")
                now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                if source_table == "online_reg":
                    conn.execute(
                        "UPDATE online_course_registrations SET payment_method=?, payment_status=?, status=?, contact_email=?, session_name=? WHERE id=?",
                        (payment_method, payment_status, payment_status, contact_email, session_name, record_id),
                    )
                    if now_paid and not was_paid:
                        conn.execute(
                            """INSERT INTO student_messages
                               (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                               VALUES (0, ?, ?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                            (
                                record_id,
                                account_id,
                                f"🔓 Your payment for '{student_data['course_name']}' has been confirmed! All video chapters and lessons are now unlocked.",
                                now_str,
                            ),
                        )
                        if contact_email and "@" in contact_email:
                            pending_emails.append((
                                contact_email,
                                f"Course Unlocked — {student_data['course_name']} | ELI Institute",
                                f"<div style='font-family:Segoe UI,Arial,sans-serif;max-width:580px;margin:0 auto;padding:24px;border:1px solid #e5d8f4;border-radius:18px;background:#faf7ff'><h2 style='color:#47257A;margin-top:0'>Your Online Course is Now Unlocked!</h2><p>Hello <strong>{full_name}</strong>,</p><p>Your payment for <strong>{student_data['course_name']}</strong> has been confirmed by ELI Administration. Log in to your Student Account anytime to watch your video lessons.</p></div>",
                            ))
                else:
                    conn.execute(
                        """UPDATE course_bookings
                           SET full_name=?, phone=?, username=?, email=?, date_of_birth=?, address=?, notes=?,
                               payment_method=?, payment_status=?, student_account_id=?, session_name=?
                           WHERE id=?""",
                        (
                            full_name,
                            phone,
                            username,
                            contact_email,
                            date_of_birth,
                            address,
                            notes,
                            payment_method,
                            payment_status,
                            account_id,
                            session_name,
                            record_id,
                        ),
                    )
                    if now_paid and not was_paid:
                        conn.execute(
                            """INSERT INTO student_messages
                               (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                               VALUES (?, 0, ?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                            (
                                record_id,
                                account_id,
                                f"🔓 Payment confirmed for '{student_data['course_name']}'! Your course access is now unlocked.",
                                now_str,
                            ),
                        )
                        if contact_email and "@" in contact_email:
                            pending_emails.append((
                                contact_email,
                                f"Course Unlocked — {student_data['course_name']} | ELI Institute",
                                f"<div style='font-family:Segoe UI,Arial,sans-serif;max-width:580px;margin:0 auto;padding:24px;border:1px solid #e5d8f4;border-radius:18px;background:#faf7ff'><h2 style='color:#47257A;margin-top:0'>Payment Confirmed &amp; Course Unlocked!</h2><p>Hello <strong>{full_name}</strong>,</p><p>Your payment for <strong>{student_data['course_name']}</strong> has been confirmed and your registration is now unlocked.</p></div>",
                            ))
                    # Update schedule's Google Meet link ONLY for Live courses when modified by Admin
                    if student_data.get("course_type") == "Live" and student_data.get("schedule_id") and meeting_url != (student_data.get("meeting_url") or ""):
                        conn.execute("UPDATE course_schedules SET meeting_url=? WHERE id=?", (meeting_url, student_data["schedule_id"]))
                        if meeting_url:
                            conn.execute(
                                """INSERT INTO student_messages
                                   (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                                   VALUES (?, 0, ?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                                (
                                    record_id,
                                    account_id,
                                    f"🎥 Google Meet Link Ready! Your live class link is now available: {meeting_url}",
                                    now_str,
                                ),
                            )
                            if contact_email and "@" in contact_email:
                                pending_emails.append((
                                    contact_email,
                                    f"Google Meet Link Ready — {student_data['course_name']} | ELI Institute",
                                    f"<div style='font-family:Segoe UI,Arial,sans-serif;max-width:580px;margin:0 auto;padding:24px;border:1px solid #e5d8f4;border-radius:18px;background:#faf7ff'><h2 style='color:#47257A;margin-top:0'>Google Meet Live Link Ready!</h2><p>Hello <strong>{full_name}</strong>,</p><p>Your Google Meet link for <strong>{student_data['course_name']}</strong> is now ready:</p><p><a href='{meeting_url}' style='display:inline-block;padding:12px 22px;background:#ffde00;color:#28104f;font-weight:800;text-decoration:none;border-radius:12px'>🎥 Join Google Meet Live Class ↗</a></p></div>",
                                ))

                # Keep student's updated full_name, phone, and email synchronized across certificates, results, and transactions
                if account_id:
                    conn.execute(
                        "UPDATE certificate_requests SET student_english_name=?, student_phone=?, student_email=COALESCE(NULLIF(?, ''), student_email) WHERE student_account_id=?",
                        (full_name, phone, contact_email, account_id),
                    )
                    conn.execute(
                        "UPDATE results SET full_name=?, phone=? WHERE student_account_id=?",
                        (full_name, phone, account_id),
                    )
                if source_table == "booking":
                    conn.execute(
                        "UPDATE certificate_requests SET student_english_name=?, student_phone=?, student_email=COALESCE(NULLIF(?, ''), student_email) WHERE booking_id=?",
                        (full_name, phone, contact_email, record_id),
                    )
                else:
                    conn.execute(
                        "UPDATE certificate_requests SET student_english_name=?, student_phone=?, student_email=COALESCE(NULLIF(?, ''), student_email) WHERE online_reg_id=?",
                        (full_name, phone, contact_email, record_id),
                    )
                conn.execute(
                    "UPDATE chargily_transactions SET student_name=? WHERE source_table=? AND record_id=?",
                    (full_name, source_table, record_id),
                )

                if payment_status in {"approved", "rejected"}:
                    conn.execute(
                        "UPDATE admin_notifications SET is_read=1 WHERE source_table=? AND record_id=?",
                        (source_table, record_id),
                    )
                conn.commit()

        # Mark student messages as read by admin
        if request.method == "GET":
            if source_table == "booking":
                conn.execute("UPDATE student_messages SET is_read_by_admin=1 WHERE booking_id=?", (record_id,))
                chat_messages = [dict(r) for r in conn.execute("SELECT * FROM student_messages WHERE booking_id=? ORDER BY id ASC", (record_id,)).fetchall()]
            else:
                conn.execute("UPDATE student_messages SET is_read_by_admin=1 WHERE online_reg_id=?", (record_id,))
                chat_messages = [dict(r) for r in conn.execute("SELECT * FROM student_messages WHERE online_reg_id=? ORDER BY id ASC", (record_id,)).fetchall()]
            conn.commit()

    # Now that the database connection is closed and committed, send any queued emails safely without locking SQLite!
    if request.method == "POST":
        form_action = request.form.get("form_action", "save_info")
        for em_to, em_subj, em_html in pending_emails:
            send_eli_email(to_email=em_to, subject=em_subj, html_body=em_html)
        if form_action == "send_chat":
            if pending_emails:
                flash("Message sent to student's Chat Box and Email!", "success")
            else:
                flash("Message sent to student's Course Chat Box!", "success")
            return redirect(url_for("admin_edit_student", source_table=source_table, record_id=record_id) + "#admin-chat-section")
        else:
            flash("Student information and Google Meet link saved successfully!" if student_data.get("course_type") == "Live" else "Student information saved successfully!", "success")
            return redirect(url_for("admin_edit_student", source_table=source_table, record_id=record_id))

    content = render_template_string("""
    <style>
      .admin-student-split {
        display: grid;
        grid-template-columns: minmax(0, 1.15fr) minmax(340px, 0.85fr);
        gap: 24px;
        align-items: start;
        margin-top: 22px;
      }
      .admin-chat-panel {
        border-radius: 22px;
        background: #ffffff;
        border: 2px solid #e5d8f4;
        box-shadow: 0 12px 32px rgba(45, 18, 82, 0.08);
        overflow: hidden;
      }
      .admin-chat-head {
        padding: 18px 20px;
        background: linear-gradient(125deg, #35145e, #5d2d86);
        color: #fff;
      }
      .admin-chat-list {
        padding: 18px;
        max-height: 420px;
        min-height: 260px;
        overflow-y: auto;
        display: flex;
        flex-direction: column;
        gap: 10px;
        background: #faf7ff;
      }
      .admin-chat-msg {
        max-width: 86%;
        padding: 11px 15px;
        border-radius: 16px;
        font-size: 13.5px;
        line-height: 1.5;
      }
      .admin-chat-msg.from-admin {
        align-self: flex-end;
        background: #47257A;
        color: #fff;
        border-bottom-right-radius: 4px;
      }
      .eli-chat-link {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 4px 10px;
        margin: 2px 0;
        border-radius: 8px;
        background: rgba(255, 222, 0, 0.22);
        color: #28104f;
        font-weight: 850;
        text-decoration: underline;
        word-break: break-all;
        transition: transform 0.15s ease, background 0.15s ease;
      }
      .from-admin .eli-chat-link {
        background: #ffde00;
        color: #28104f !important;
        text-decoration: none;
      }
      .eli-chat-link:hover {
        transform: translateY(-1px);
        background: #ffe84d;
      }
      .eli-chat-studio-pill {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 5px 11px;
        margin: 4px 4px 2px 0;
        border-radius: 999px;
        background: linear-gradient(135deg, #28104f, #47257A);
        color: #ffde00 !important;
        border: 1px solid #ffde00;
        font-size: 12px;
        font-weight: 850;
        text-decoration: none;
        box-shadow: 0 4px 12px rgba(40, 16, 79, 0.2);
      }
      .admin-chat-msg.from-student {
        align-self: flex-start;
        background: #ffffff;
        color: #28104f;
        border: 1px solid #dfd2f0;
        border-bottom-left-radius: 4px;
      }
      @media (max-width: 920px) {
        .admin-student-split { grid-template-columns: 1fr; }
      }
    </style>

    <section class="hero">
      <div class="kicker">Admin · Student Profile{% if student.course_type == 'Live' %}, Google Meet{% endif %} &amp; Direct Chat</div>
      <h1>{{ student.full_name }}</h1>
      <p>{{ student.course_type }} Student · {{ student.course_name }}</p>
      <div class="actions">
        <a class="btn btn-purple" href="{{ url_for('admin') }}">← Back to Students Dashboard</a>
      </div>
    </section>

    <div class="admin-student-split">
      <!-- Left: Edit Student Information, Email, Meet Link & Password -->
      <section class="card" style="margin:0">
        <h2>Student Details &amp; Course Access</h2>
        <form method="post">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="form_action" value="save_info">
          <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
            <div class="field">
              <label for="full_name">Full Name *</label>
              <input id="full_name" name="full_name" type="text" maxlength="120" required value="{{ student.full_name }}">
            </div>
            <div class="field">
              <label for="phone">Phone Number *</label>
              <input id="phone" name="phone" type="tel" maxlength="40" required value="{{ student.phone }}">
            </div>
            <div class="field" style="grid-column:1/-1">
              <label for="contact_email">Student Email Address ({% if student.course_type == 'Live' %}for Google Meet link &amp; notifications{% else %}for course notifications{% endif %})</label>
              <input id="contact_email" name="contact_email" type="email" maxlength="160" value="{{ student.contact_email or '' }}" placeholder="student@gmail.com">
            </div>
            <div class="field">
              <label for="date_of_birth">Date of Birth</label>
              <input id="date_of_birth" name="date_of_birth" type="date" value="{{ student.date_of_birth or '' }}">
            </div>
            <div class="field">
              <label for="address">Address</label>
              <input id="address" name="address" type="text" maxlength="300" value="{{ student.address or '' }}">
            </div>
            <div class="field">
              <label for="payment_method">Payment Method</label>
              <select id="payment_method" name="payment_method">
                <option value="in_person" {% if student.payment_method == 'in_person' %}selected{% endif %}>Pay in person at ELI Institute</option>
                <option value="edahabia" {% if student.payment_method == 'edahabia' %}selected{% endif %}>Edahabia Card</option>
                <option value="cib" {% if student.payment_method == 'cib' %}selected{% endif %}>CIB Bank Card</option>
                {% if chargily_cfg.show_visa_payment %}<option value="visa" {% if student.payment_method == 'visa' %}selected{% endif %}>Visa / Mastercard</option>{% endif %}
              </select>
            </div>
            <div class="field">
              <label for="payment_status">Payment Status &amp; Course Access</label>
              <select id="payment_status" name="payment_status">
                <option value="approved" {% if (student.payment_status or '')|lower in ('approved', 'paid') %}selected{% endif %}>Paid (Course Unlocked)</option>
                <option value="pending" {% if (student.payment_status or 'pending')|lower == 'pending' %}selected{% endif %}>Not Paid / Pending (Course Locked)</option>
                <option value="rejected" {% if (student.payment_status or '')|lower == 'rejected' %}selected{% endif %}>Not Paid / Rejected (Course Locked)</option>
              </select>
            </div>
          </div>

          {% if source_table == 'booking' and student.course_type == 'Live' %}
          <div style="margin-top:16px;padding:18px;border:1.5px solid #c8e6c9;border-radius:16px;background:#f4fbf6">
            <label for="meeting_url" style="color:#176b3a;font-weight:850">Google Meet Link for This Live Schedule</label>
            <input id="meeting_url" name="meeting_url" type="text" maxlength="500" value="{{ student.meeting_url }}" placeholder="https://meet.google.com/xxx-xxxx-xxx">
            <small class="muted" style="display:block;margin-top:6px">Saving a Google Meet link here automatically unlocks it on the student's Course Details page and sends it to their Chat Box and Email.</small>
          </div>
          {% endif %}

          {% if source_table == 'booking' %}
          <div class="field" style="margin-top:14px">
            <label for="notes">Notes / Additional Information</label>
            <textarea id="notes" name="notes" rows="2" maxlength="1000">{{ student.notes or '' }}</textarea>
          </div>
          {% endif %}

          {% if has_login_account %}
          <div style="margin-top:18px;padding:18px;border:1px solid #e7dcf2;border-radius:18px;background:#faf7fe">
            <h3 style="margin:0 0 8px;color:var(--purple)">Login Credentials &amp; Password Reset</h3>
            <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
              <div class="field" style="margin:0">
                <label for="username">Username *</label>
                <input id="username" name="username" type="text" maxlength="120" {{ 'required' if student.account_id else '' }} value="{{ student.username or '' }}" placeholder="Student username">
              </div>
              <div class="field" style="margin:0">
                <label for="new_password">Reset / Change Password (optional)</label>
                <input id="new_password" name="new_password" type="password" minlength="6" maxlength="128" autocomplete="new-password" placeholder="New password (min 6 chars)">
              </div>
            </div>
          </div>
          {% endif %}

          <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:22px">
            <button class="btn btn-yellow" type="submit">Save All Changes ✓</button>
            <a class="btn" href="{{ url_for('admin') }}">Cancel</a>
          </div>
        </form>
      </section>

      <!-- Right: Direct Chat Box & Email Messenger with Student -->
      <section class="admin-chat-panel" id="admin-chat-section">
        <div class="admin-chat-head">
          <strong style="font-size:17px;display:block">Direct Chat &amp; Email with {{ student.full_name }}</strong>
          <small style="opacity:.88">Messages appear inside the student's Course Details page and can also be sent to their email ({{ student.contact_email or 'No email yet' }}).</small>
        </div>

        <div class="admin-chat-list" id="admin-chat-scroll">
          {% if chat_messages %}
            {% for m in chat_messages %}
              <div class="admin-chat-msg {{ 'from-admin' if m.sender_role == 'admin' else 'from-student' }}">
                <div style="font-size:10.5px;font-weight:800;opacity:.82;margin-bottom:3px">
                  {{ 'ELI Admin' if m.sender_role == 'admin' else m.sender_name }} · {{ m.created_at[5:16] }}
                </div>
                <div class="eli-chat-text" style="white-space:pre-line;overflow-wrap:anywhere">{{ m.message_text | eli_chat_format(record_id if source_table == 'booking' else 0) }}</div>
              </div>
            {% endfor %}
          {% else %}
            <p class="muted" style="text-align:center;margin:auto">No messages yet. Send the first message below!</p>
          {% endif %}
        </div>

        <form method="post" style="padding:16px;background:#fff;border-top:1px solid #eadff4">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="form_action" value="send_chat">
          <div class="field" style="margin-bottom:10px">
            <textarea name="message_text" rows="3" required maxlength="1500" placeholder="Write a message{% if student.course_type == 'Live' %}, Google Meet link,{% endif %} or reminder to {{ student.full_name }}..."></textarea>
          </div>
          <label style="display:flex;align-items:center;gap:8px;font-size:13px;font-weight:700;color:#47257A;margin-bottom:12px;cursor:pointer">
            <input type="checkbox" name="also_send_email" value="1" checked style="width:17px;height:17px;accent-color:#47257A">
            <span>Also send this message to the student's Email ({{ student.contact_email or 'if email is set' }})</span>
          </label>
          <button type="submit" class="btn btn-yellow full">Send to Student Chat &amp; Email ➤</button>
        </form>
      </section>
    </div>
    <script>
      (() => {
        const box = document.getElementById('admin-chat-scroll');
        if (box) box.scrollTop = box.scrollHeight;
      })();
    </script>
    """, student=student_data, source_table=source_table, has_login_account=has_login_account, chat_messages=chat_messages, record_id=record_id, all_session_names=get_all_study_sessions(), chargily_cfg=get_chargily_settings(), csrf_token_value=get_csrf_token())
    return page("Edit Student Information", content)


@app.route("/admin/delete-student-registration", methods=["POST"])
@admin_required
def admin_delete_student_registration():
    source_table = request.form.get("source_table", "")
    record_id = request.form.get("record_id", type=int)
    if not record_id or source_table not in {"online_reg", "booking"}:
        abort(400)
    with get_db() as conn:
        freed_schedule_id = None
        if source_table == "online_reg":
            cert_rows = conn.execute("SELECT id, certificate_image_path, signed_certificate_path FROM certificate_requests WHERE online_reg_id=?", (record_id,)).fetchall()
            for cr in cert_rows:
                delete_local_static_file(cr["certificate_image_path"])
                delete_local_static_file(cr["signed_certificate_path"])
            conn.execute("DELETE FROM certificate_requests WHERE online_reg_id=?", (record_id,))
            conn.execute("DELETE FROM student_messages WHERE online_reg_id=?", (record_id,))
            conn.execute("DELETE FROM online_course_registrations WHERE id=?", (record_id,))
        else:
            b_row = conn.execute("SELECT schedule_id FROM course_bookings WHERE id=?", (record_id,)).fetchone()
            freed_schedule_id = b_row["schedule_id"] if b_row else None
            cert_rows = conn.execute("SELECT id, certificate_image_path, signed_certificate_path FROM certificate_requests WHERE booking_id=?", (record_id,)).fetchall()
            for cr in cert_rows:
                delete_local_static_file(cr["certificate_image_path"])
                delete_local_static_file(cr["signed_certificate_path"])
            conn.execute("DELETE FROM certificate_requests WHERE booking_id=?", (record_id,))
            conn.execute("DELETE FROM student_messages WHERE booking_id=?", (record_id,))
            conn.execute("DELETE FROM course_bookings WHERE id=?", (record_id,))
        conn.execute("DELETE FROM chargily_transactions WHERE source_table=? AND record_id=?", (source_table, record_id))
        conn.execute("DELETE FROM admin_notifications WHERE source_table=? AND record_id=?", (source_table, record_id))
        if freed_schedule_id:
            check_and_notify_waitlist_seat_opened(conn, freed_schedule_id)
        conn.commit()
    flash("Student registration and all linked files removed.", "info")
    return redirect(url_for("admin"))


@app.route("/admin/student/change-group", methods=["POST"])
@admin_required
def admin_change_student_group():
    """Allow Admin to move an In-Class or Live student to another Group (schedule_id) smoothly."""
    booking_id = request.form.get("booking_id", type=int)
    new_schedule_id = request.form.get("new_schedule_id", type=int)
    if not booking_id or not new_schedule_id:
        abort(400)
    with get_db() as conn:
        old_b = conn.execute("SELECT schedule_id FROM course_bookings WHERE id=?", (booking_id,)).fetchone()
        old_schedule_id = old_b["schedule_id"] if old_b else None
        sched = conn.execute(
            "SELECT id, group_number, schedule_label, level, category FROM course_schedules WHERE id=?",
            (new_schedule_id,),
        ).fetchone()
        if not sched:
            abort(404)
        conn.execute(
            "UPDATE course_bookings SET schedule_id=? WHERE id=?",
            (new_schedule_id, booking_id),
        )
        if old_schedule_id and old_schedule_id != new_schedule_id:
            check_and_notify_waitlist_seat_opened(conn, old_schedule_id)
        conn.commit()
    flash(
        f"Student moved to Group {int(sched['group_number'] or 1):02d} ({sched['schedule_label']}) successfully!",
        "success",
    )
    return redirect(url_for("admin") + "#students-directory")



@app.route("/admin/waiting-list/add-manual", methods=["POST"])
@admin_required
def admin_waitlist_add_manual():
    """Manually add a student to the Waiting List with structured Format (In-Class / Live),
    Class Style (Group / VIP 1-to-1), Category (Adults / Teens / Kids), Level (A0–C1), and Group/Schedule.
    Online is excluded because Self-Paced Online is always available.
    """
    schedule_id = request.form.get("schedule_id", type=int)
    course_type = (request.form.get("course_type") or "in-class").strip().lower()
    if course_type not in {"in-class", "live"}:
        course_type = "in-class"
    schedule_kind = (request.form.get("schedule_kind") or "group").strip().lower()
    if schedule_kind not in {"group", "individual"}:
        schedule_kind = "group"
    category = (request.form.get("category") or "adults").strip().lower()
    level = (request.form.get("level") or "A0").strip().upper()
    first_name = request.form.get("first_name", "").strip()[:60]
    last_name = request.form.get("last_name", "").strip()[:60]
    full_name = f"{first_name} {last_name}".strip()[:120] or request.form.get("full_name", "").strip()[:120]
    phone = request.form.get("phone", "").strip()[:40]
    email = request.form.get("email", "").strip()[:160]

    if not full_name or not phone or not email:
        flash("Please enter the student's First Name, Last Name, Phone Number, and Email Address.", "error")
        return redirect(url_for("admin") + "#admin-waiting-list")

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_db() as conn:
        sched = None
        if schedule_id:
            sched = conn.execute("SELECT * FROM course_schedules WHERE id=?", (schedule_id,)).fetchone()
        if not sched:
            sched = conn.execute(
                """SELECT * FROM course_schedules
                   WHERE LOWER(TRIM(course_type))=LOWER(?)
                     AND LOWER(TRIM(COALESCE(schedule_kind, 'group')))=LOWER(?)
                     AND LOWER(TRIM(category))=LOWER(?)
                     AND UPPER(TRIM(level))=UPPER(?)
                   ORDER BY COALESCE(group_number, 1) ASC, id ASC LIMIT 1""",
                (course_type, schedule_kind, category, level),
            ).fetchone()
        if not sched:
            sched = conn.execute(
                """SELECT * FROM course_schedules
                   WHERE LOWER(TRIM(course_type))=LOWER(?)
                     AND LOWER(TRIM(category))=LOWER(?)
                   ORDER BY COALESCE(group_number, 1) ASC, id ASC LIMIT 1""",
                (course_type, category),
            ).fetchone()
        if not sched:
            sched = conn.execute("SELECT * FROM course_schedules WHERE LOWER(TRIM(course_type)) IN ('in-class', 'live') ORDER BY id ASC LIMIT 1").fetchone()
        if not sched:
            flash("Please create an In-Class or Live Group / VIP schedule first.", "error")
            return redirect(url_for("admin_schedules"))

        schedule_id = sched["id"]
        cur = conn.execute(
            """INSERT INTO schedule_waiting_list
               (schedule_id, first_name, last_name, full_name, phone, email, status, enrolled_booking_id, created_at)
               VALUES (?, ?, ?, ?, ?, ?, 'waiting', 0, ?)""",
            (schedule_id, first_name, last_name, full_name, phone, email, now_str),
        )
        wl_id = cur.lastrowid
        grp_num = int(sched["group_number"] or 1)
        kind_badge = "VIP 1-to-1" if str(sched["schedule_kind"] or "").lower() == "individual" else f"Group {grp_num:02d}"
        conn.execute(
            """INSERT INTO admin_notifications
               (message, student_name, course_type, course_name, source_table, record_id, is_read, created_at)
               VALUES (?, ?, ?, ?, 'waiting_list', ?, 0, ?)""",
            (
                f"⏳ Waiting List Added: {full_name} ({phone} · {email}) added to Waiting List for {sched['course_type'].title()} {kind_badge} — {sched['schedule_label']} (Level {sched['level']}).",
                full_name,
                sched["course_type"],
                sched["schedule_label"],
                wl_id,
                now_str,
            ),
        )
        conn.commit()
    flash(f"✓ {full_name} has been added to the Waiting List for {kind_badge} ({sched['schedule_label']} · Level {sched['level']})!", "success")
    return redirect(url_for("admin") + "#admin-waiting-list")


@app.route("/admin/waiting-list/enroll-notify", methods=["POST"])
@admin_required
def admin_waitlist_enroll_notify():
    """Send an automatic 'Seat Available' email to a waiting-list student with:
    1. A prominent button & direct link to complete their registration on the website (`/schedules/book/<schedule_id>`),
       where completing registration automatically sends them the official Registration Confirmation email.
    2. ELI Institute Biskra address, phone numbers, and Google Maps link if they prefer to come in person.
    3. Immediately removes the student from `schedule_waiting_list` so they disappear from the Waiting List!
    """
    wl_id = request.form.get("waitlist_id", type=int)
    if not wl_id:
        abort(400)
    email_to_send = None
    with get_db() as conn:
        wl = conn.execute(
            """SELECT w.*, s.id AS sched_id, s.group_number, s.schedule_label, s.course_title,
                      s.category, s.level, s.course_type, s.schedule_kind, s.days, s.start_time, s.end_time,
                      s.capacity,
                      (SELECT COUNT(*) FROM course_bookings b WHERE b.schedule_id = s.id) AS booked_count
               FROM schedule_waiting_list w
               JOIN course_schedules s ON s.id = w.schedule_id
               WHERE w.id = ?""",
            (wl_id,),
        ).fetchone()
        if not wl:
            abort(404)

        sched_id = wl["sched_id"]
        grp_num = int(wl["group_number"] or 1)
        grp_name = f"Group {grp_num:02d} — {wl['schedule_label']}"

        # Ensure there is at least 1 open seat on the schedule so when the student clicks the registration link, the form is open for them!
        if int(wl["booked_count"] or 0) >= int(wl["capacity"] or 1):
            conn.execute("UPDATE course_schedules SET capacity = ? WHERE id = ?", (int(wl["booked_count"] or 0) + 1, sched_id))

        site_base = request.host_url.rstrip("/")
        direct_book_url = f"{site_base}{url_for('book_schedule', schedule_id=sched_id)}"
        home_url = f"{site_base}{url_for('home')}"
        c_cfg = get_contact_settings()
        inst_address = ", ".join(filter(None, [c_cfg.get("address_line1"), c_cfg.get("address_line2"), c_cfg.get("city_country")])) or "Above Royal Furniture – 2nd Floor, Dhalaa Street, Biskra, Algeria"
        inst_phones = " / ".join(filter(None, [c_cfg.get("phone1"), c_cfg.get("phone2")])) or "06 59 72 08 21 / 05 55 07 55 30"
        maps_url = c_cfg.get("maps_url") or "https://www.google.com/maps/search/?api=1&query=Elibiskra"

        if wl["email"] and "@" in wl["email"]:
            tpl_wl = render_notification_template(
                "waitlist_seat_opened",
                {
                    "student_name": wl["full_name"],
                    "group_name": grp_name,
                    "level": wl["level"],
                    "days": wl["days"],
                    "time": f"{wl['start_time']}{'–' + wl['end_time'] if wl['end_time'] else ''}",
                    "direct_url": direct_book_url,
                    "site_url": home_url,
                    "institute_address": inst_address,
                    "institute_phones": inst_phones,
                    "maps_url": maps_url,
                },
            )
            rich_html_email = f"""
            <div style="font-family:'Segoe UI',Arial,sans-serif;max-width:620px;margin:0 auto;padding:28px;border:2px solid #dfd0f2;border-radius:22px;background:#faf7ff;color:#241a34">
              <div style="display:inline-block;padding:6px 14px;border-radius:999px;background:#28104f;color:#ffde00;font-size:11.5px;font-weight:900;letter-spacing:.8px;margin-bottom:14px">🎉 SEAT AVAILABLE NOW · ELI INSTITUTE BISKRA</div>
              <h2 style="color:#28104f;margin:0 0 10px;font-size:24px">Great News, {wl['full_name']}! A Seat Has Opened for You!</h2>
              <p style="font-size:15px;line-height:1.7;color:#3b2c50;margin:0 0 16px">
                A spot has just become available in the group you joined the Waiting List for on our website:
              </p>
              <div style="padding:16px 18px;border-radius:16px;background:#ffffff;border:2px solid #e4d6f5;margin-bottom:20px">
                <strong style="display:block;font-size:17px;color:#47257A;margin-bottom:4px">👥 {grp_name}</strong>
                <span style="font-size:14px;color:#5f5270">🎓 Level {wl['level']} &nbsp;·&nbsp; 📅 {wl['days']} &nbsp;·&nbsp; ⏰ {wl['start_time']}{'–' + wl['end_time'] if wl['end_time'] else ''}</span>
              </div>

              <p style="font-size:15px;line-height:1.7;color:#28104f;font-weight:700;margin:0 0 14px">
                ✅ Since you originally applied through our website, please click the button below to complete your registration online now and secure your seat (you will automatically receive your Registration Confirmation email once you submit):
              </p>

              <div style="text-align:center;margin:22px 0">
                <a href="{direct_book_url}" style="display:inline-block;padding:15px 28px;border-radius:14px;background:#ffde00;color:#28104f;font-size:15.5px;font-weight:900;text-decoration:none;box-shadow:0 8px 20px rgba(40,16,79,.18)">
                  👉 Complete Your Registration on the Website Now ↗
                </a>
              </div>

              <p style="font-size:13px;color:#5f5270;margin:0 0 18px;text-align:center">
                Direct registration link: <a href="{direct_book_url}" style="color:#47257A;font-weight:800">{direct_book_url}</a>
              </p>

              <div style="padding:16px 18px;border-radius:16px;background:#f3ebfc;border:1px solid #dfd0f2;font-size:13.5px;line-height:1.7;color:#28104f">
                <strong style="display:block;color:#47257A;margin-bottom:4px">📍 Or Visit ELI Institute Biskra in Person:</strong>
                • <strong>Address:</strong> {inst_address}<br>
                • <strong>Phone Numbers:</strong> {inst_phones}<br>
                • <strong>Google Maps:</strong> <a href="{maps_url}" style="color:#47257A;font-weight:800">Open Elibiskra Location ↗</a>
              </div>
            </div>
            """
            if tpl_wl["send_email"]:
                email_to_send = (
                    wl["email"].strip(),
                    tpl_wl["email_subject"] or f"🎉 Seat Available Now in {grp_name} — Complete Your Registration Online | ELI Institute",
                    rich_html_email,
                    tpl_wl["email_plain"],
                )

        # Remove the student from the Waiting List immediately so they disappear from the table once notified!
        conn.execute("DELETE FROM schedule_waiting_list WHERE id=?", (wl_id,))
        conn.execute(
            "UPDATE admin_notifications SET is_read=1 WHERE source_table='waiting_list' AND (record_id=? OR record_id=?)",
            (wl_id, sched_id),
        )
        conn.commit()

    if email_to_send:
        send_eli_email(to_email=email_to_send[0], subject=email_to_send[1], html_body=email_to_send[2], plain_body=email_to_send[3])

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return {"ok": True, "student_name": wl["full_name"], "email": wl["email"], "group_name": grp_name}

    flash(
        f"✉️ Seat-Available Email sent to {wl['full_name']} ({wl['email']}) with the direct website registration link & ELI Biskra contact details, and removed from the Waiting List!",
        "success",
    )
    return redirect(url_for("admin") + "#admin-waiting-list")


@app.route("/admin/waiting-list/delete/<int:wl_id>", methods=["POST"])
@admin_required
def delete_waiting_list_entry(wl_id):
    with get_db() as conn:
        conn.execute("DELETE FROM schedule_waiting_list WHERE id=?", (wl_id,))
        conn.execute("DELETE FROM admin_notifications WHERE source_table='waiting_list' AND record_id=?", (wl_id,))
        conn.commit()
    flash("Waiting list entry removed.", "info")
    return redirect(url_for("admin") + "#admin-waiting-list")


@app.route("/admin/student/add-manual", methods=["POST"])
@admin_required
def admin_manual_add_student():
    """Manually register a walk-in / in-person / live / online student directly from the Admin Dashboard.
    - Email is 100% optional.
    - If Email is provided, automatically sends a welcome email with the website link, course/group details, and login credentials.
    - If Email is left blank, registers the student cleanly with their phone number and displays their login username/password on screen.
    """
    full_name = request.form.get("full_name", "").strip()[:120]
    phone = request.form.get("phone", "").strip()[:40]
    contact_email = request.form.get("contact_email", "").strip()[:160]
    course_type = (request.form.get("course_type") or "in-class").strip().lower()
    category = (request.form.get("category") or "adults").strip().lower()
    level = (request.form.get("level") or "A0").strip().upper()
    schedule_id = request.form.get("schedule_id", type=int)
    online_course_id = request.form.get("online_course_id", type=int)
    payment_status = (request.form.get("payment_status") or "approved").strip().lower()
    if payment_status not in {"approved", "pending"}:
        payment_status = "approved"
    payment_method = (request.form.get("payment_method") or "in_person").strip()
    raw_username = request.form.get("username", "").strip()[:120]
    raw_password = request.form.get("password", "").strip() or "eli123456"

    if not full_name or not phone:
        flash("Please enter the student's Full Name and Phone Number.", "error")
        return redirect(url_for("admin") + "#students-directory")

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    clean_phone_digits = re.sub(r"\D+", "", phone)[-8:] or secrets.token_hex(3)
    base_uname = raw_username or (contact_email.split("@")[0] if contact_email and "@" in contact_email else f"eli_{clean_phone_digits}")
    base_uname = re.sub(r"[^a-zA-Z0-9_.-]", "", base_uname) or f"student_{clean_phone_digits}"

    email_payload = None
    enrolled_label = ""

    with get_db() as conn:
        # 1. Find or create student_accounts row so the student can log in to the website
        acct = None
        if contact_email and "@" in contact_email:
            acct = conn.execute(
                "SELECT * FROM student_accounts WHERE LOWER(TRIM(contact_email))=LOWER(?) OR LOWER(TRIM(email))=LOWER(?)",
                (contact_email, contact_email),
            ).fetchone()
        if not acct and raw_username:
            acct = conn.execute(
                "SELECT * FROM student_accounts WHERE LOWER(TRIM(username))=LOWER(?) OR LOWER(TRIM(email))=LOWER(?)",
                (raw_username, raw_username),
            ).fetchone()

        if acct:
            student_account_id = acct["id"]
            final_username = acct["username"] or acct["email"]
            if contact_email:
                conn.execute("UPDATE student_accounts SET contact_email=?, phone=? WHERE id=?", (contact_email, phone, student_account_id))
        else:
            final_username = base_uname
            conflict = conn.execute(
                "SELECT id FROM student_accounts WHERE LOWER(TRIM(username))=LOWER(?) OR LOWER(TRIM(email))=LOWER(?)",
                (final_username, final_username),
            ).fetchall()
            if conflict:
                final_username = f"{base_uname}_{secrets.randbelow(899) + 100}"
            acct_email_unique = contact_email if (contact_email and "@" in contact_email) else final_username
            # Ensure unique email column in student_accounts
            email_conflict = conn.execute(
                "SELECT id FROM student_accounts WHERE LOWER(TRIM(email))=LOWER(?)",
                (acct_email_unique,),
            ).fetchone()
            if email_conflict:
                acct_email_unique = final_username

            cur = conn.execute(
                """INSERT INTO student_accounts
                   (full_name, email, username, contact_email, password_hash, phone, date_of_birth, address, category, created_at, email_verified)
                   VALUES (?, ?, ?, ?, ?, ?, '', '', ?, ?, 1)""",
                (
                    full_name,
                    acct_email_unique[:160],
                    final_username[:120],
                    contact_email[:160],
                    generate_password_hash(raw_password),
                    phone,
                    category,
                    now_str,
                ),
            )
            student_account_id = cur.lastrowid

        # 2. Register into Online Course OR In-Class / Live Group Schedule
        if course_type == "online":
            oc_row = None
            if online_course_id:
                oc_row = conn.execute("SELECT * FROM managed_courses WHERE id=? AND deleted=0", (online_course_id,)).fetchone()
            if not oc_row:
                oc_row = conn.execute(
                    "SELECT * FROM managed_courses WHERE course_type='online' AND deleted=0 AND LOWER(TRIM(category))=LOWER(?) AND UPPER(TRIM(required_level))=UPPER(?) ORDER BY id ASC LIMIT 1",
                    (category, level),
                ).fetchone()
            if not oc_row:
                oc_row = conn.execute("SELECT * FROM managed_courses WHERE course_type='online' AND deleted=0 ORDER BY id ASC LIMIT 1").fetchone()
            if not oc_row:
                flash("No online course found to enroll the student.", "error")
                return redirect(url_for("admin") + "#students-directory")

            final_sess_name = ""
            conn.execute(
                """INSERT OR REPLACE INTO online_course_registrations
                   (student_account_id, course_id, category, level, created_at, status, payment_method, payment_status, contact_email, session_name)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    student_account_id,
                    oc_row["id"],
                    oc_row["category"],
                    oc_row["required_level"] or level,
                    now_str,
                    payment_status,
                    payment_method,
                    payment_status,
                    contact_email,
                    final_sess_name,
                ),
            )
            enrolled_label = f"{oc_row['title']} (Online Course · Level {oc_row['required_level'] or level})"
        else:
            sched_row = None
            if schedule_id:
                sched_row = conn.execute("SELECT * FROM course_schedules WHERE id=?", (schedule_id,)).fetchone()
            if not sched_row:
                sched_row = conn.execute(
                    "SELECT * FROM course_schedules WHERE LOWER(TRIM(course_type))=LOWER(?) AND LOWER(TRIM(category))=LOWER(?) AND UPPER(TRIM(level))=UPPER(?) ORDER BY COALESCE(group_number, 1) ASC, id ASC LIMIT 1",
                    (course_type, category, level),
                ).fetchone()
            if not sched_row:
                sched_row = conn.execute("SELECT * FROM course_schedules ORDER BY id ASC LIMIT 1").fetchone()
            if not sched_row:
                flash("Please create a Group / Schedule first before adding an In-Class or Live student.", "error")
                return redirect(url_for("admin_schedules"))

            # If the group is at capacity, automatically bump capacity by 1 so the admin's manual registration always succeeds
            booked_now = conn.execute("SELECT COUNT(*) FROM course_bookings WHERE schedule_id=?", (sched_row["id"],)).fetchone()[0]
            if booked_now >= int(sched_row["capacity"] or 1):
                conn.execute("UPDATE course_schedules SET capacity = capacity + 1 WHERE id=?", (sched_row["id"],))

            final_sess_name = compute_inclass_session_from_date(now_str) if str(sched_row["course_type"] or "").strip().lower() == "in-class" else ""
            b_cur = conn.execute(
                """INSERT INTO course_bookings
                   (schedule_id, full_name, date_of_birth, phone, email, username, address, notes,
                    payment_method, payment_status, created_at, student_account_id, session_name)
                   VALUES (?, ?, '', ?, ?, ?, '', 'Registered manually by Admin at Reception', ?, ?, ?, ?, ?)""",
                (
                    sched_row["id"],
                    full_name,
                    phone,
                    contact_email,
                    final_username,
                    payment_method,
                    payment_status,
                    now_str,
                    student_account_id,
                    final_sess_name,
                ),
            )
            new_b_id = b_cur.lastrowid
            grp_num = int(sched_row["group_number"] or 1)
            enrolled_label = f"Group {grp_num:02d} — {sched_row['schedule_label']} ({sched_row['course_type'].title()} · Level {sched_row['level']})"

            conn.execute(
                """INSERT INTO student_messages
                   (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                   VALUES (?, 0, ?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                (
                    new_b_id,
                    student_account_id,
                    f"Welcome {full_name}! You have been registered in {enrolled_label} by ELI Administration.",
                    now_str,
                ),
            )

        conn.commit()

    site_url = request.host_url.rstrip("/")
    login_url = f"{site_url}{url_for('student_login')}"

    if contact_email and "@" in contact_email:
        tpl_manual = render_notification_template(
            "manual_student_registration",
            {
                "student_name": full_name,
                "course_name": enrolled_label,
                "site_url": site_url,
                "login_url": login_url,
                "username": final_username,
                "password": raw_password,
            },
        )
        if tpl_manual["send_email"]:
            email_payload = (
                contact_email,
                tpl_manual["email_subject"],
                tpl_manual["email_html"],
            )

    if email_payload:
        send_eli_email(to_email=email_payload[0], subject=email_payload[1], html_body=email_payload[2])
        flash(
            f"✓ Student {full_name} registered in {enrolled_label}!||Welcome email and login credentials (Username: {final_username} / Password: {raw_password}) sent to {contact_email}.",
            "success",
        )
    else:
        flash(
            f"✓ Student {full_name} registered in {enrolled_label}!||Login credentials — Username: {final_username} | Password: {raw_password}",
            "success",
        )

    return redirect(url_for("admin") + "#students-directory")



@app.route("/admin/study-sessions", methods=["POST"])
@admin_required
def admin_manage_study_sessions():
    """Add, set as current, or remove custom In-Class study sessions directly from the Admin Students Dashboard."""
    action = (request.form.get("action") or "add").strip().lower()
    session_name = (request.form.get("session_name") or "").strip()[:100]
    is_current = 1 if request.form.get("is_current") == "1" else 0
    if not session_name:
        flash("Please enter a session name.", "error")
        return redirect(url_for("admin") + "#students-directory")

    with get_db() as conn:
        hidden_set = get_hidden_study_sessions()
        if action == "delete":
            conn.execute("DELETE FROM study_sessions WHERE session_name = ?", (session_name,))
            hidden_set.add(session_name)
            conn.execute(
                "INSERT INTO app_metadata (key, value) VALUES ('hidden_study_sessions', ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (json.dumps(sorted(hidden_set)),),
            )
            conn.commit()
            flash(f"Session '{session_name}' deleted.", "info")
        elif action == "set_current":
            if session_name in hidden_set:
                hidden_set.discard(session_name)
                conn.execute(
                    "INSERT INTO app_metadata (key, value) VALUES ('hidden_study_sessions', ?) "
                    "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                    (json.dumps(sorted(hidden_set)),),
                )
            conn.execute("UPDATE study_sessions SET is_current = 0")
            conn.execute(
                "INSERT INTO study_sessions (session_name, is_current, active) VALUES (?, 1, 1) "
                "ON CONFLICT(session_name) DO UPDATE SET is_current = 1, active = 1",
                (session_name,),
            )
            conn.commit()
            flash(f"★ '{session_name}' is now set as the Current Active Session!", "success")
        else:
            if session_name in hidden_set:
                hidden_set.discard(session_name)
                conn.execute(
                    "INSERT INTO app_metadata (key, value) VALUES ('hidden_study_sessions', ?) "
                    "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                    (json.dumps(sorted(hidden_set)),),
                )
            if is_current:
                conn.execute("UPDATE study_sessions SET is_current = 0")
            conn.execute(
                "INSERT INTO study_sessions (session_name, is_current, active) VALUES (?, ?, 1) "
                "ON CONFLICT(session_name) DO UPDATE SET is_current = excluded.is_current, active = 1",
                (session_name, is_current),
            )
            conn.commit()
            flash(f"✓ Session '{session_name}' added successfully!", "success")
    return redirect(url_for("admin") + "#students-directory")



@app.route("/admin/maintenance-mode", methods=["POST"])
@admin_required
def admin_toggle_maintenance_mode():
    action = (request.form.get("action") or "toggle").strip().lower()
    m_cur = get_maintenance_settings()
    if action == "enable":
        new_enabled = "1"
    elif action == "disable":
        new_enabled = "0"
    elif action == "save_details":
        new_enabled = "1" if request.form.get("maintenance_enabled") == "1" else "0"
    else:
        new_enabled = "0" if m_cur.get("enabled") else "1"

    m_title = (request.form.get("maintenance_title") or m_cur.get("title") or "Website is UNDER MAINTENANCE").strip()[:160]
    m_msg = (request.form.get("maintenance_message") or m_cur.get("message") or "We are upgrading our platform to serve you better. We will be back online shortly!").strip()[:600]
    m_img = m_cur.get("image") or "eli-maintenance.png"

    up_img = request.files.get("maintenance_image_file")
    if up_img and up_img.filename:
        ext = os.path.splitext(secure_filename(up_img.filename))[1].lower()
        if ext in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
            stored_m = f"maintenance_{uuid.uuid4().hex[:10]}{ext}"
            up_img.save(os.path.join(BASE_DIR, "static", stored_m))
            if m_img and m_img != "eli-maintenance.png":
                delete_local_static_file(m_img)
            m_img = stored_m

    with get_db() as conn:
        conn.execute("INSERT OR REPLACE INTO app_metadata (key, value) VALUES ('maintenance_enabled', ?)", (new_enabled,))
        conn.execute("INSERT OR REPLACE INTO app_metadata (key, value) VALUES ('maintenance_title', ?)", (m_title,))
        conn.execute("INSERT OR REPLACE INTO app_metadata (key, value) VALUES ('maintenance_message', ?)", (m_msg,))
        conn.execute("INSERT OR REPLACE INTO app_metadata (key, value) VALUES ('maintenance_image', ?)", (m_img,))
        conn.commit()

    if new_enabled == "1":
        flash("🛠️ Maintenance Mode ENABLED! Visitors now see the Under Maintenance page while you can continue editing the website safely.", "info")
    else:
        flash("🟢 Website is LIVE again! Maintenance Mode has been turned OFF.", "success")

    ret_to = request.form.get("return_to", "admin")
    if ret_to == "homepage":
        return redirect(url_for("admin_homepage"))
    return redirect(url_for("admin"))


@app.route("/admin")
@admin_required
def admin():
    with get_db() as conn:
        # Fetch all active schedules/groups so Admin can filter by Group or reassign students between Groups
        schedules_list = [
            dict(r)
            for r in conn.execute(
                """SELECT s.*,
                          (SELECT COUNT(*) FROM course_bookings b WHERE b.schedule_id = s.id) AS booked_count
                   FROM course_schedules s
                   WHERE s.active = 1
                   ORDER BY s.course_type, s.category, s.level, COALESCE(s.group_number, 1) ASC, s.id ASC"""
            ).fetchall()
        ]

        online_courses_list = [
            dict(r)
            for r in conn.execute(
                "SELECT id, title, category, required_level FROM managed_courses WHERE course_type='online' AND active=1 AND deleted=0 ORDER BY category, required_level, id"
            ).fetchall()
        ]

        # Unified All Students Query (Online + Live + In-Class) with Group Number & Schedule ID
        all_students = [
            dict(r)
            for r in conn.execute(
                """
            SELECT
                'online_reg' AS source_table,
                r.id AS record_id,
                r.created_at AS created_at,
                a.id AS student_account_id,
                a.full_name AS full_name,
                a.phone AS phone,
                COALESCE(NULLIF(TRIM(a.username), ''), a.email) AS username,
                COALESCE(NULLIF(TRIM(r.contact_email), ''), a.contact_email) AS contact_email,
                (SELECT COUNT(*) FROM student_messages m WHERE m.online_reg_id=r.id AND m.sender_role='student' AND m.is_read_by_admin=0) AS unread_msgs,
                a.date_of_birth AS date_of_birth,
                a.address AS address,
                '' AS notes,
                LOWER(TRIM(r.category)) AS category,
                UPPER(TRIM(r.level)) AS level,
                'Online' AS course_type,
                'online' AS filter_type,
                0 AS schedule_id,
                0 AS group_number,
                'Self-Paced' AS group_badge,
                '' AS session_name,
                c.title AS course_name,
                'Self-paced Online Course' AS schedule_detail,
                r.payment_method AS payment_method,
                CASE LOWER(COALESCE(r.payment_method, 'in_person'))
                    WHEN 'edahabia' THEN 'edahabia'
                    WHEN 'cib' THEN 'cib'
                    WHEN 'visa' THEN 'visa'
                    WHEN 'card' THEN 'cib'
                    ELSE 'in_person'
                END AS filter_pay_method,
                CASE LOWER(COALESCE(r.payment_status, 'pending'))
                    WHEN 'approved' THEN 'Paid'
                    WHEN 'paid' THEN 'Paid'
                    ELSE 'Not Paid'
                END AS payment_status_label,
                CASE LOWER(COALESCE(r.payment_status, 'pending'))
                    WHEN 'approved' THEN 'Unlocked'
                    WHEN 'paid' THEN 'Unlocked'
                    ELSE 'Locked'
                END AS access_state,
                LOWER(COALESCE(r.payment_status, 'pending')) AS raw_payment_status
            FROM online_course_registrations r
            JOIN student_accounts a ON a.id = r.student_account_id
            JOIN managed_courses c ON c.id = r.course_id

            UNION ALL

            SELECT
                'booking' AS source_table,
                b.id AS record_id,
                b.created_at AS created_at,
                b.student_account_id AS student_account_id,
                b.full_name AS full_name,
                b.phone AS phone,
                COALESCE(NULLIF(TRIM(b.username), ''), COALESCE(NULLIF(TRIM(a.username), ''), '—')) AS username,
                COALESCE(NULLIF(TRIM(b.email), ''), COALESCE(a.contact_email, '')) AS contact_email,
                (SELECT COUNT(*) FROM student_messages m WHERE m.booking_id=b.id AND m.sender_role='student' AND m.is_read_by_admin=0) AS unread_msgs,
                b.date_of_birth AS date_of_birth,
                b.address AS address,
                b.notes AS notes,
                LOWER(TRIM(s.category)) AS category,
                UPPER(TRIM(s.level)) AS level,
                CASE LOWER(TRIM(s.course_type))
                    WHEN 'live' THEN 'Live'
                    WHEN 'online' THEN 'Online'
                    ELSE 'In-Class'
                END AS course_type,
                CASE LOWER(TRIM(s.course_type))
                    WHEN 'live' THEN 'live'
                    WHEN 'online' THEN 'online'
                    ELSE 'in-class'
                END AS filter_type,
                s.id AS schedule_id,
                COALESCE(s.group_number, 1) AS group_number,
                'Group ' || printf('%02d', COALESCE(s.group_number, 1)) AS group_badge,
                '' AS session_name,
                COALESCE(NULLIF(TRIM(s.course_title), ''), 'English Course') || ' (' || CASE WHEN LOWER(TRIM(COALESCE(s.schedule_kind, 'group'))) = 'individual' THEN 'Individual' ELSE 'Group' END || ')' AS course_name,
                s.schedule_label || ' · ' || COALESCE(s.days, '') || ' ' || COALESCE(s.start_time, '') || CASE WHEN TRIM(COALESCE(s.end_time, '')) != '' THEN '–' || s.end_time ELSE '' END AS schedule_detail,
                b.payment_method AS payment_method,
                CASE LOWER(COALESCE(b.payment_method, 'in_person'))
                    WHEN 'edahabia' THEN 'edahabia'
                    WHEN 'cib' THEN 'cib'
                    WHEN 'visa' THEN 'visa'
                    WHEN 'card' THEN 'cib'
                    ELSE 'in_person'
                END AS filter_pay_method,
                CASE LOWER(COALESCE(b.payment_status, 'pending'))
                    WHEN 'approved' THEN 'Paid'
                    WHEN 'paid' THEN 'Paid'
                    ELSE 'Not Paid'
                END AS payment_status_label,
                CASE LOWER(COALESCE(b.payment_status, 'pending'))
                    WHEN 'approved' THEN 'Unlocked'
                    WHEN 'paid' THEN 'Unlocked'
                    ELSE 'Locked'
                END AS access_state,
                LOWER(COALESCE(b.payment_status, 'pending')) AS raw_payment_status
            FROM course_bookings b
            JOIN course_schedules s ON s.id = b.schedule_id
            LEFT JOIN student_accounts a ON a.id = b.student_account_id

            ORDER BY created_at DESC
            LIMIT 50000
        """
            ).fetchall()
        ]

        all_notifications = conn.execute(
            """SELECT * FROM admin_notifications
               ORDER BY is_read ASC, id DESC
               LIMIT 50000"""
        ).fetchall()

        waiting_list_entries = [
            dict(r)
            for r in conn.execute(
                """SELECT w.*, s.group_number, s.schedule_label, s.course_title, s.category, s.level,
                          s.course_type, s.days, s.start_time, s.end_time, s.capacity,
                          (SELECT COUNT(*) FROM course_bookings b WHERE b.schedule_id = s.id) AS booked_count
                   FROM schedule_waiting_list w
                   JOIN course_schedules s ON s.id = w.schedule_id
                   WHERE w.status = 'waiting'
                   ORDER BY w.id DESC
                   LIMIT 50000"""
            ).fetchall()
        ]

        world_subscribers = conn.execute(
            """SELECT * FROM world_of_eli_subscribers
               ORDER BY id DESC
               LIMIT 50000"""
        ).fetchall()

        student_reviews = conn.execute(
            """SELECT * FROM course_reviews
               ORDER BY CASE WHEN COALESCE(display_order, 0) > 0 THEN 0 ELSE 1 END ASC,
                        display_order ASC, id DESC
               LIMIT 50000"""
        ).fetchall()
        homepage_reviews_limit = get_homepage_reviews_limit()
        all_teachers = [
            dict(r)
            for r in conn.execute(
                """SELECT t.*,
                          (SELECT COUNT(*) FROM teacher_admin_messages m WHERE m.teacher_id = t.id AND m.sender_role = 'teacher' AND m.is_read_by_admin = 0) AS unread_teacher_msgs
                   FROM teacher_accounts t
                   ORDER BY t.id DESC"""
            ).fetchall()
        ]

    unread_notifications = [n for n in all_notifications if not n["is_read"]]
    total_unpaid_count = sum(1 for s in all_students if s["payment_status_label"] != "Paid")
    all_cats = get_all_categories()
    all_session_names = get_all_study_sessions()
    active_session_name = get_active_study_session()
    with get_db() as conn:
        custom_session_names = [
            r["session_name"]
            for r in conn.execute("SELECT session_name FROM study_sessions WHERE active=1").fetchall()
            if (r["session_name"] or "").strip()
        ]

    # Automatically assign English bimonthly In-Class Session from registration date (created_at) ONLY for In-Class students
    inclass_sessions_found = []
    for st in all_students:
        if st.get("filter_type") == "in-class":
            auto_sess = compute_inclass_session_from_date(st.get("created_at"))
            st["session_name"] = auto_sess
            if auto_sess not in inclass_sessions_found:
                inclass_sessions_found.append(auto_sess)
        else:
            st["session_name"] = ""
    for std_s in get_all_study_sessions():
        if std_s not in inclass_sessions_found:
            inclass_sessions_found.append(std_s)
    all_session_names = inclass_sessions_found

    # Map issued/saved certificates to students so Admin can filter students with/without certificates and see their Serial & RC numbers
    with get_db() as conn:
        cert_rows_all = [
            dict(r)
            for r in conn.execute(
                "SELECT id, student_account_id, booking_id, online_reg_id, student_english_name, serial_number, verification_code, rc_number, status FROM certificate_requests ORDER BY id DESC"
            ).fetchall()
        ]
    cert_by_booking = {}
    cert_by_online_reg = {}
    cert_by_account = {}
    cert_by_name = {}
    for cr in cert_rows_all:
        if cr.get("booking_id"):
            cert_by_booking.setdefault(int(cr["booking_id"]), cr)
        if cr.get("online_reg_id"):
            cert_by_online_reg.setdefault(int(cr["online_reg_id"]), cr)
        if cr.get("student_account_id"):
            cert_by_account.setdefault(int(cr["student_account_id"]), cr)
        nm_k = " ".join((cr.get("student_english_name") or "").strip().split()).lower()
        if nm_k:
            cert_by_name.setdefault(nm_k, cr)

    for st in all_students:
        matched_cert = None
        if st.get("source_table") == "booking":
            matched_cert = cert_by_booking.get(int(st["record_id"]))
        elif st.get("source_table") == "online_reg":
            matched_cert = cert_by_online_reg.get(int(st["record_id"]))
        if not matched_cert and st.get("student_account_id"):
            matched_cert = cert_by_account.get(int(st["student_account_id"]))
        if not matched_cert:
            nm_k = " ".join((st.get("full_name") or "").strip().split()).lower()
            matched_cert = cert_by_name.get(nm_k)
        if matched_cert:
            st["has_certificate"] = 1
            st["cert_id"] = matched_cert["id"]
            st["cert_serial"] = (matched_cert.get("serial_number") or matched_cert.get("verification_code") or f"{matched_cert['id']:02d}").strip()
            st["cert_rc"] = (matched_cert.get("rc_number") or "07 / 00 1266644 A 22").strip()
        else:
            st["has_certificate"] = 0
            st["cert_id"] = 0
            st["cert_serial"] = ""
            st["cert_rc"] = ""

    # Map schedules to their enrolled students so Admin can also view separate tables per Group
    students_by_schedule = {}
    for st in all_students:
        sid = st.get("schedule_id") or 0
        if sid:
            students_by_schedule.setdefault(sid, []).append(st)

    with get_db() as conn:
        all_registered_accounts = [
            dict(r)
            for r in conn.execute(
                """SELECT a.*,
                          COALESCE(a.active, 1) AS is_active_acct,
                          (SELECT COUNT(*) FROM online_course_registrations r WHERE r.student_account_id = a.id) AS online_courses_cnt,
                          (SELECT COUNT(*) FROM course_bookings b WHERE LOWER(TRIM(b.phone)) = LOWER(TRIM(a.phone)) AND TRIM(a.phone) != '') AS bookings_cnt
                   FROM student_accounts a
                   ORDER BY COALESCE(NULLIF(a.last_seen_at, ''), NULLIF(a.last_login_at, ''), a.created_at) DESC, a.id DESC"""
            ).fetchall()
        ]
    active_accounts_count = sum(1 for a in all_registered_accounts if int(a.get("is_active_acct", 1) or 0) == 1)
    suspended_accounts_count = len(all_registered_accounts) - active_accounts_count

    content = render_template_string(r"""
        <section class="hero admin-results-hero">
            <div class="kicker">ELI Institute · Staff Dashboard</div>
            <h1>Students, Teachers, Groups &amp; Payment Management</h1>
            <p>Filter students and teachers seamlessly by Study Format, Age Category (Adults, Teens, Kids), Level (A0–C1), and numbered Groups (Group 01, Group 02...).</p>
            <div class="actions" style="display:flex;gap:10px;flex-wrap:wrap;margin-top:16px">
                <a class="btn btn-yellow" href="#students-directory" style="color:#28104f;padding:10px 16px;min-height:40px;font-size:13.5px">👩‍🎓 Students Table ({{ all_students|length }}) ↓</a>
                <a class="btn btn-yellow" href="#admin-teachers-directory" style="color:#28104f;padding:10px 16px;min-height:40px;font-size:13.5px">👨‍🏫 Teachers Table ({{ all_teachers|length }}) ↓</a>
                <a class="btn btn-purple" href="#admin-waiting-list" style="padding:10px 16px;min-height:40px;font-size:13.5px;border:1px solid rgba(255,255,255,.35)">⏳ Waiting List ({{ waiting_list_entries|length }}) ↓</a>
            </div>
        </section>

        <!-- QUICK WEBSITE MAINTENANCE MODE SWITCH (1-CLICK PAUSE / RESUME WEBSITE) -->
        <section class="card" style="margin-bottom:22px;padding:18px 22px;border:2px solid {{ '#f59e0b' if maintenance_cfg.enabled else '#e5d8f4' }};background:{{ 'linear-gradient(135deg,#fffbeb 0%,#fef3c7 100%)' if maintenance_cfg.enabled else 'linear-gradient(135deg,#ffffff 0%,#faf6ff 100%)' }}">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap">
                <div style="display:flex;align-items:center;gap:14px">
                    <img src="{{ url_for('static', filename=maintenance_cfg.image) }}" alt="Maintenance Banner" style="width:92px;height:54px;object-fit:cover;border-radius:12px;border:1.5px solid #47257A">
                    <div>
                        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
                            <strong style="font-size:16px;color:#28104f">🛠️ Website Maintenance Mode (Temporary Pause)</strong>
                            {% if maintenance_cfg.enabled %}
                                <span class="pill" style="background:#d97706;color:#fff;font-weight:900">🟠 PAUSED · UNDER MAINTENANCE</span>
                            {% else %}
                                <span class="pill" style="background:#e9f8ef;color:#176b3a;font-weight:900">🟢 LIVE · OPEN TO VISITORS</span>
                            {% endif %}
                        </div>
                        <p class="muted" style="margin:3px 0 0;font-size:13px">
                            {% if maintenance_cfg.enabled %}
                                Visitors currently see the <strong>Under Maintenance</strong> screen while you edit the site. Click <strong>Resume Live Website</strong> when done.
                            {% else %}
                                Temporarily pause the public website while adding updates — visitors see the ELI Maintenance screen while Admin stays fully accessible.
                            {% endif %}
                        </p>
                    </div>
                </div>
                <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                    <button type="button" class="btn" onclick="const el=document.getElementById('maint-customize-drawer'); el.hidden=!el.hidden;" style="padding:8px 13px;min-height:38px;font-size:12.5px;background:#f3ebfc;color:#47257A;box-shadow:none">✏️ Customize Text / Image</button>
                    <form method="post" action="{{ url_for('admin_toggle_maintenance_mode') }}" style="margin:0">
                        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                        <input type="hidden" name="action" value="{{ 'disable' if maintenance_cfg.enabled else 'enable' }}">
                        <button type="submit" class="btn {{ 'btn-yellow' if maintenance_cfg.enabled else 'btn-purple' }}" style="padding:9px 18px;min-height:40px;font-size:13px;{{ 'color:#28104f' if maintenance_cfg.enabled else '' }}">
                            {{ '🟢 Resume Live Website Now →' if maintenance_cfg.enabled else '🛠️ Pause Website (Enable Maintenance)' }}
                        </button>
                    </form>
                </div>
            </div>
            <div id="maint-customize-drawer" hidden style="margin-top:16px;padding-top:16px;border-top:1px solid #e4d6f5">
                <form method="post" action="{{ url_for('admin_toggle_maintenance_mode') }}" enctype="multipart/form-data">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <input type="hidden" name="action" value="save_details">
                    <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:12px">
                        <div class="field" style="margin:0">
                            <label>Maintenance Heading</label>
                            <input type="text" name="maintenance_title" value="{{ maintenance_cfg.title }}" required>
                        </div>
                        <div class="field" style="margin:0">
                            <label>Replace Maintenance Illustration (Optional)</label>
                            <input type="file" name="maintenance_image_file" accept=".png,.jpg,.jpeg,.webp" style="padding:8px;background:#fff;border:1px solid #d9d0e9;border-radius:10px;width:100%">
                        </div>
                        <div class="field" style="grid-column:1/-1;margin:0">
                            <label>Message Shown to Visitors</label>
                            <textarea name="maintenance_message" rows="2" required>{{ maintenance_cfg.message }}</textarea>
                        </div>
                    </div>
                    <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-top:12px">
                        <label style="display:inline-flex;align-items:center;gap:8px;margin:0;cursor:pointer;font-weight:800;color:#47257A">
                            <input type="checkbox" name="maintenance_enabled" value="1" {% if maintenance_cfg.enabled %}checked{% endif %} style="width:17px;height:17px;accent-color:#47257A">
                            <span>Keep Maintenance Mode Active</span>
                        </label>
                        <button type="submit" class="btn btn-yellow" style="padding:8px 18px;min-height:38px;font-size:13px;color:#28104f">Save Maintenance Settings ✓</button>
                    </div>
                </form>
            </div>
        </section>

        <!-- COLLAPSIBLE PHONE-STYLE NOTIFICATIONS DRAWER IN DASHBOARD -->
        <section class="card admin-results-card" id="admin-notifications-center" style="margin-bottom:26px;padding:18px 22px;border:2px solid #e6d8f6;background:linear-gradient(145deg,#ffffff 0%,#faf6ff 100%)">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap">
                <div style="display:flex;align-items:center;gap:12px;cursor:pointer;user-select:none" id="eli-notif-drawer-toggle" role="button" aria-expanded="false" tabindex="0" title="Click to open or close notifications drawer">
                    <span style="position:relative;width:46px;height:46px;border-radius:14px;background:#28104f;color:#ffde00;border:2px solid #ffde00;display:grid;place-items:center;font-size:21px;box-shadow:0 6px 16px rgba(40,16,79,.18)">
                        🔔
                        {% if unread_notifications %}
                        <span style="position:absolute;top:-6px;right:-6px;min-width:22px;height:22px;padding:0 6px;border-radius:999px;background:#f20b59;color:#fff;font-size:11px;font-weight:900;display:grid;place-items:center;border:2px solid #fff">{{ unread_notifications|length }}</span>
                        {% endif %}
                    </span>
                    <div>
                        <div class="kicker" style="margin:0;font-size:10.5px">DASHBOARD NOTIFICATIONS SHADE</div>
                        <h2 style="margin:2px 0 0;font-size:19px;display:flex;align-items:center;gap:8px">
                            <span>Notifications Center</span>
                            <span id="eli-notif-chevron" style="display:inline-block;font-size:14px;color:var(--purple);transition:transform .28s ease">▼ Show / Pull Down</span>
                        </h2>
                    </div>
                </div>

                <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                    <span class="pill" style="background:#28104f;color:#ffde00;font-weight:850">{{ unread_notifications|length }} Unread</span>
                    <span class="pill" style="background:#f3ebfc;color:#47257A;font-weight:850">{{ all_notifications|length }} Total</span>
                    {% if total_unpaid_count > 0 %}
                    <span class="pill" style="background:#fff0f2;color:#a20a3b;font-weight:850">{{ total_unpaid_count }} Unpaid Student{{ 's' if total_unpaid_count != 1 else '' }}</span>
                    {% endif %}
                    <button type="button" class="btn btn-purple" id="eli-notif-toggle-btn" style="padding:8px 15px;min-height:36px;font-size:12.5px;box-shadow:none">
                        Open Notifications ({{ all_notifications|length }}) ▼
                    </button>
                </div>
            </div>

            <!-- Collapsible Body (Like Phone Notification Shade: Hidden when collapsed, Smoothly slides down when opened) -->
            <div id="eli-notif-drawer-body" hidden style="margin-top:18px;padding-top:16px;border-top:1px solid #eadff4;animation:eliNotifSlideDown .26s cubic-bezier(.22,1,.36,1)">
                <form method="post" action="{{ url_for('admin_notification_templates') }}" style="margin:0 0 14px;padding:12px 16px;border-radius:14px;background:#faf5ff;border:1.5px solid #dfd0f2;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <input type="hidden" name="form_action" value="save_push_settings">
                    <input type="hidden" name="return_to" value="dashboard">
                    <div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap;font-size:12.5px;font-weight:850;color:#28104f">
                        <span style="color:#47257A">📲 Live Phone &amp; PC Push Alerts:</span>
                        <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer"><input type="checkbox" name="global_push_enabled" value="1" {% if push_settings_cfg.global_push_enabled %}checked{% endif %} style="accent-color:#47257A"> All Website</label>
                        <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer"><input type="checkbox" name="admin_push_enabled" value="1" {% if push_settings_cfg.admin_push_enabled %}checked{% endif %} style="accent-color:#47257A"> Admin</label>
                        <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer"><input type="checkbox" name="student_push_enabled" value="1" {% if push_settings_cfg.student_push_enabled %}checked{% endif %} style="accent-color:#47257A"> Students</label>
                        <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer"><input type="checkbox" name="teacher_push_enabled" value="1" {% if push_settings_cfg.teacher_push_enabled %}checked{% endif %} style="accent-color:#47257A"> Teachers</label>
                        <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer"><input type="checkbox" name="play_sound" value="1" {% if push_settings_cfg.play_sound %}checked{% endif %} style="accent-color:#47257A"> 🔊 Sound</label>
                    </div>
                    <div style="display:flex;gap:8px;align-items:center">
                        <button type="button" class="btn" onclick="window.eliTriggerTestPushNotification && window.eliTriggerTestPushNotification()" style="padding:6px 11px;min-height:32px;font-size:11.5px;background:#efe5fb;color:#47257A;box-shadow:none">🔔 Test Alert</button>
                        <button type="submit" class="btn btn-yellow" style="padding:6px 13px;min-height:32px;font-size:12px;color:#28104f;box-shadow:none">Save Push Settings ✓</button>
                    </div>
                </form>
                <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:14px">
                    <div style="display:flex;gap:8px;flex-wrap:wrap">
                        <button type="button" class="eli-notif-filter-btn is-active" data-notif-filter="all" style="padding:7px 15px;border-radius:999px;border:1px solid #d9c8f0;background:#47257A;color:#fff;font-size:12.5px;font-weight:850;cursor:pointer">All Notifications ({{ all_notifications|length }})</button>
                        <button type="button" class="eli-notif-filter-btn" data-notif-filter="unread" style="padding:7px 15px;border-radius:999px;border:1px solid #d9c8f0;background:#f6f0fc;color:#47257A;font-size:12.5px;font-weight:850;cursor:pointer">Unread Only ({{ unread_notifications|length }})</button>
                    </div>
                    <div style="display:flex;gap:8px;flex-wrap:wrap">
                        {% if unread_notifications %}
                        <form method="post" action="{{ url_for('admin_dismiss_notification') }}" style="margin:0">
                            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                            <input type="hidden" name="action" value="all">
                            <button class="btn" type="submit" style="padding:7px 13px;min-height:34px;font-size:12px;background:#e9f8ef;color:#176b3a;border:1px solid #bfe6ce;box-shadow:none">✓ Mark All as Read</button>
                        </form>
                        {% endif %}
                        {% if all_notifications|length > unread_notifications|length %}
                        <form method="post" action="{{ url_for('admin_dismiss_notification') }}" style="margin:0" data-confirm-title="Clear read notifications?" data-confirm-message="All notifications already marked as read will be removed from this list.">
                            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                            <input type="hidden" name="action" value="delete_all_read">
                            <button class="btn" type="submit" style="padding:7px 13px;min-height:34px;font-size:12px;background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df;box-shadow:none">Clear Read</button>
                        </form>
                        {% endif %}
                        <button type="button" class="btn" id="eli-notif-collapse-inside-btn" style="padding:7px 13px;min-height:34px;font-size:12px;background:#f3ebfc;color:#47257A;box-shadow:none">▲ Close Shade</button>
                    </div>
                </div>

                {% if all_notifications %}
                <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;padding:9px 14px;margin-bottom:10px;border-radius:12px;background:#f6f0fd;border:1.5px solid #dfd0f2">
                    <label style="display:inline-flex;align-items:center;gap:8px;margin:0;cursor:pointer;font-size:12.5px;font-weight:850;color:#28104f">
                        <input type="checkbox" id="eli-notif-select-all" style="width:17px;height:17px;accent-color:#47257A;cursor:pointer" onchange="document.querySelectorAll('.eli-notif-select-cb').forEach(cb => cb.checked = this.checked); window.eliUpdateNotifSelectionBar && window.eliUpdateNotifSelectionBar();">
                        <span>Select All Notifications (<span id="eli-notif-selected-count">0</span> selected)</span>
                    </label>
                    <form method="post" action="{{ url_for('admin_dismiss_notification') }}" id="eli-notif-bulk-delete-form" style="margin:0;display:flex;align-items:center;gap:8px" data-confirm-title="Delete selected notifications?" data-confirm-message="All checked notifications will be permanently removed from the database.">
                        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                        <input type="hidden" name="action" value="delete_selected">
                        <div id="eli-notif-bulk-hidden-inputs"></div>
                        <button type="submit" id="eli-notif-delete-selected-btn" disabled class="btn delete-btn" style="padding:6px 14px;min-height:33px;font-size:12px;opacity:0.45;cursor:not-allowed">🗑️ Delete Selected</button>
                    </form>
                </div>
                <script>
                window.eliUpdateNotifSelectionBar = function() {
                  const cbs = Array.from(document.querySelectorAll('.eli-notif-select-cb'));
                  const checked = cbs.filter(cb => cb.checked);
                  const cntEl = document.getElementById('eli-notif-selected-count');
                  const btn = document.getElementById('eli-notif-delete-selected-btn');
                  const box = document.getElementById('eli-notif-bulk-hidden-inputs');
                  const selAll = document.getElementById('eli-notif-select-all');
                  if (cntEl) cntEl.textContent = String(checked.length);
                  if (selAll) selAll.checked = cbs.length > 0 && checked.length === cbs.length;
                  if (box) {
                    box.innerHTML = checked.map(cb => `<input type="hidden" name="selected_notif_ids" value="${cb.value}">`).join('');
                  }
                  if (btn) {
                    btn.disabled = checked.length === 0;
                    btn.style.opacity = checked.length === 0 ? '0.45' : '1';
                    btn.style.cursor = checked.length === 0 ? 'not-allowed' : 'pointer';
                    btn.textContent = checked.length > 0 ? `🗑️ Delete Selected (${checked.length})` : '🗑️ Delete Selected';
                  }
                };
                </script>
                <div style="display:grid;gap:9px;max-height:380px;overflow-y:auto;padding-right:4px" id="eli-notifications-list">
                    {% for n in all_notifications %}
                    <div class="eli-notif-item {{ 'is-read-notif' if n.is_read else 'is-unread-notif' }}" data-notif-state="{{ 'read' if n.is_read else 'unread' }}" style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:12px 15px;border-radius:14px;transition:opacity .28s ease,background .28s ease,border-color .28s ease,filter .28s ease;{{ 'background:rgba(244,239,251,0.52);border:1.5px solid #e5dcf2;opacity:0.55;filter:grayscale(18%)' if n.is_read else 'background:#fffdf2;border:2px solid #ffd84d;opacity:1;box-shadow:0 6px 18px rgba(40,16,79,0.08)' }}">
                        <label style="display:inline-flex;align-items:center;margin:0;cursor:pointer;flex-shrink:0" title="Select notification">
                            <input type="checkbox" class="eli-notif-select-cb" value="{{ n.id }}" style="width:18px;height:18px;accent-color:#47257A;cursor:pointer" onchange="window.eliUpdateNotifSelectionBar && window.eliUpdateNotifSelectionBar()">
                        </label>
                        <div style="flex:1;min-width:210px">
                            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:4px">
                                {% if not n.is_read %}
                                  <span class="pill" style="padding:3px 9px;background:#ffde00;color:#28104f;font-size:10.5px;box-shadow:0 2px 8px rgba(255,222,0,.4)">● UNREAD</span>
                                {% else %}
                                  <span class="pill" style="padding:3px 9px;background:#e6def2;color:#6c5882;font-size:10.5px">✓ Read</span>
                                {% endif %}
                                {% if n.course_type %}
                                  <span class="pill" style="padding:3px 9px;font-size:10.5px">{{ n.course_type|upper }}</span>
                                {% endif %}
                                <small class="muted">{{ n.created_at }}</small>
                            </div>
                            <div style="color:{{ '#5f5270' if n.is_read else '#28104f' }};font-size:13.8px;font-weight:{{ '600' if n.is_read else '850' }}">{{ n.message }}</div>
                        </div>
                        <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">
                            {% if n.source_table == 'waiting_list' %}
                            <a class="btn btn-purple" href="#admin-waiting-list" style="padding:6px 11px;min-height:32px;font-size:12px;box-shadow:none">⏳ Open Waiting List ↓</a>
                            {% elif n.source_table == 'contact_inquiry' %}
                            <a class="btn btn-purple" href="{{ url_for('admin_contact_settings') }}#admin-contact-inquiries" style="padding:6px 11px;min-height:32px;font-size:12px;box-shadow:none">📩 Open Inquiry →</a>
                            {% elif n.source_table == 'certificate_request' %}
                            <a class="btn btn-yellow" href="{{ url_for('admin_certificates', req_id=n.record_id) }}" style="padding:6px 12px;min-height:32px;font-size:12px;color:#28104f;box-shadow:none">🎓 Open in Certificate Maker →</a>
                            {% elif n.source_table == 'teacher_account' %}
                            <a class="btn btn-purple" href="{{ url_for('admin_teachers') }}" style="padding:6px 11px;min-height:32px;font-size:12px;box-shadow:none">👨‍🏫 Open Teacher →</a>
                            {% elif n.source_table in ('online_reg', 'booking') and n.record_id %}
                            <a class="btn btn-purple" href="{{ url_for('admin_edit_student', source_table=n.source_table, record_id=n.record_id) }}" style="padding:6px 11px;min-height:32px;font-size:12px;box-shadow:none">💬 Open Student</a>
                            {% if not n.is_read %}
                            <form method="post" action="{{ url_for('admin_update_student_payment') }}" style="margin:0;display:flex;gap:5px">
                                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                <input type="hidden" name="source_table" value="{{ n.source_table }}">
                                <input type="hidden" name="record_id" value="{{ n.record_id }}">
                                <button class="btn" type="submit" name="payment_status" value="approved" style="padding:6px 11px;min-height:32px;font-size:12px;background:#e9f8ef;color:#176b3a;border:1px solid #bfe6ce;box-shadow:none" title="Mark Paid &amp; mark notification as read">✓ Paid</button>
                                <button class="btn" type="submit" name="payment_status" value="rejected" style="padding:6px 11px;min-height:32px;font-size:12px;background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df;box-shadow:none" title="Mark Not Paid &amp; mark notification as read">✕ Not Paid</button>
                            </form>
                            {% endif %}
                            {% endif %}
                            {% if not n.is_read %}
                            <form method="post" action="{{ url_for('admin_dismiss_notification') }}" style="margin:0">
                                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                <input type="hidden" name="notification_id" value="{{ n.id }}">
                                <button class="btn" type="submit" style="padding:6px 10px;min-height:32px;font-size:12px;background:#f3ebfc;color:#47257A;box-shadow:none" title="Mark as read">✓ Read</button>
                            </form>
                            {% endif %}
                            <form method="post" action="{{ url_for('admin_dismiss_notification') }}" style="margin:0" data-confirm-title="Delete this notification?" data-confirm-message="This notification will be permanently removed from the database.">
                                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                <input type="hidden" name="action" value="delete">
                                <input type="hidden" name="notification_id" value="{{ n.id }}">
                                <button class="btn" type="submit" style="padding:6px 10px;min-height:32px;font-size:12px;background:#fff0f2;color:#a20a3b;box-shadow:none" title="Delete notification">Delete</button>
                            </form>
                        </div>
                    </div>
                    {% endfor %}
                </div>
                {% else %}
                <div class="admin-empty-state" style="padding:22px"><p>No notifications yet.</p></div>
                {% endif %}
            </div>
        </section>
        <style>
          .eli-notif-item.is-read-notif:hover { opacity: 0.88 !important; filter: grayscale(0%) !important; }
          @keyframes eliNotifSlideDown {
            from { opacity: 0; transform: translateY(-10px); }
            to { opacity: 1; transform: translateY(0); }
          }
        </style>
        <script>
          (() => {
            const drawerBody = document.getElementById('eli-notif-drawer-body');
            const toggleHeader = document.getElementById('eli-notif-drawer-toggle');
            const toggleBtn = document.getElementById('eli-notif-toggle-btn');
            const closeInsideBtn = document.getElementById('eli-notif-collapse-inside-btn');
            const chevron = document.getElementById('eli-notif-chevron');
            if (!drawerBody) return;

            let isOpen = false;
            try {
              const savedState = localStorage.getItem('eli_admin_notif_shade_open');
              isOpen = (savedState === '1');
            } catch (e) {}

            function syncNotifShade() {
              drawerBody.hidden = !isOpen;
              if (toggleHeader) toggleHeader.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
              if (chevron) chevron.textContent = isOpen ? '▲ Hide / Close Shade' : '▼ Show / Pull Down';
              if (toggleBtn) {
                toggleBtn.innerHTML = isOpen
                  ? 'Close Notifications ▲'
                  : 'Open Notifications ({{ all_notifications|length }}) ▼';
              }
              try { localStorage.setItem('eli_admin_notif_shade_open', isOpen ? '1' : '0'); } catch (e) {}
            }

            toggleHeader?.addEventListener('click', () => { isOpen = !isOpen; syncNotifShade(); });
            toggleBtn?.addEventListener('click', () => { isOpen = !isOpen; syncNotifShade(); });
            closeInsideBtn?.addEventListener('click', () => { isOpen = false; syncNotifShade(); });
            syncNotifShade();
          })();
        </script>

        <!-- MULTI-LEVEL HIERARCHICAL STUDENTS & GROUPS DIRECTORY -->
        <section class="card admin-results-card" id="students-directory" style="margin-bottom:26px">
            <div class="results-section-heading" style="flex-wrap:wrap;gap:14px">
                <div>
                    <div class="kicker">HIERARCHICAL STUDENT &amp; GROUP MANAGEMENT</div>
                    <h2 id="student-table-active-title">👩‍🎓 All Registered Students (Online · Live · In-Class)</h2>
                    <p class="muted" style="margin:0">Filter by Format (In-Class / Live / Online) → Category (Adults / Teens / Kids) → Level (A0–C1) → Group (Group 01, Group 02...).</p>
                </div>
                <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                    <button type="button" class="btn btn-yellow" id="toggle-add-student-drawer-btn" onclick="const d=document.getElementById('admin-manual-add-student-drawer'); d.hidden=!d.hidden; this.textContent = d.hidden ? '➕ Add / Register Student Manually' : '▲ Close Add Student Form';" style="padding:9px 15px;min-height:38px;font-size:13px;color:#28104f;box-shadow:0 6px 16px rgba(255,222,0,.28)">➕ Add / Register Student Manually</button>
                    <button type="button" class="btn btn-purple" id="toggle-custom-email-drawer-btn" onclick="const d=document.getElementById('admin-quick-email-drawer'); d.hidden=!d.hidden; this.textContent = d.hidden ? '✉️ Send / Schedule Custom Email' : '▲ Close Email Composer';" style="padding:9px 15px;min-height:38px;font-size:13px">✉️ Send / Schedule Custom Email</button>
                    <button type="button" class="btn" id="toggle-filters-panel-btn" style="padding:9px 14px;min-height:38px;font-size:13px;background:#f3ebfc;color:#47257A;border:1.5px solid #dfd0f2;box-shadow:none">▲ Hide Filters</button>
                    <button type="button" class="btn" id="toggle-students-table-btn" style="padding:9px 14px;min-height:38px;font-size:13px;background:#f3ebfc;color:#47257A;border:1.5px solid #dfd0f2;box-shadow:none">▲ Hide Students Table</button>
                    <button type="button" class="btn btn-purple" id="toggle-group-tables-btn" style="padding:9px 15px;min-height:38px;font-size:13px">📋 View Separate Group Tables</button>
                    <span class="results-count" id="student-table-active-count">{{ all_students|length }} students</span>
                </div>
            </div>

            <!-- QUICK SEND / SCHEDULE CUSTOM EMAIL DRAWER DIRECTLY IN MAIN DASHBOARD -->
            <div id="admin-quick-email-drawer" hidden style="margin-bottom:22px;padding:22px 24px;border-radius:20px;background:linear-gradient(145deg,#faf6ff 0%,#fffdf2 100%);border:2px solid #d8c4f2;box-shadow:0 14px 34px rgba(48,16,91,.09);animation:eliNotifSlideDown .26s cubic-bezier(.22,1,.36,1)">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;margin-bottom:14px">
                    <div>
                        <span class="pill" style="background:#28104f;color:#ffde00;font-size:11px;margin-bottom:6px">✉️ QUICK EMAIL COMPOSER &amp; SCHEDULER</span>
                        <h3 style="margin:0;color:#28104f;font-size:20px">Send or Schedule a Custom Email Message</h3>
                        <p class="muted" style="margin:4px 0 0;font-size:13px">Compose any custom email, choose when to send it (Immediately, on a Scheduled Date &amp; Time, or on a Website Event), and select which students or teachers receive it. Use <code>{student_name}</code>, <code>{course_name}</code>, <code>{level}</code>, <code>{group_name}</code>.</p>
                    </div>
                    <a class="btn btn-purple" href="{{ url_for('admin_notification_templates') }}#custom-campaigns-registry" style="padding:8px 14px;min-height:36px;font-size:12.5px">📋 Manage All Scheduled Emails &amp; Rules →</a>
                </div>

                <form method="post" action="{{ url_for('admin_notification_templates') }}">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <input type="hidden" name="form_action" value="save_custom_campaign">
                    <input type="hidden" name="return_to" value="dashboard">
                    <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin-bottom:12px">
                        <div class="field" style="margin:0">
                            <label>Message Title *</label>
                            <input type="text" name="title" required maxlength="180" placeholder="e.g. Class Reminder / Exam Notice">
                        </div>
                        <div class="field" style="margin:0">
                            <label>⏰ When to Send *</label>
                            <select name="trigger_type" id="dash-em-trigger" onchange="document.getElementById('dash-em-sched-wrap').style.display=(this.value==='scheduled'?'block':'none'); document.getElementById('dash-em-event-wrap').style.display=(this.value==='event'?'block':'none');">
                                <option value="immediate">🚀 Send Immediately Now</option>
                                <option value="scheduled">📅 Schedule Date &amp; Time</option>
                                <option value="event">⚡ Automatic Event Rule</option>
                            </select>
                        </div>
                        <div class="field" id="dash-em-sched-wrap" style="margin:0;display:none">
                            <label>📅 Scheduled Date &amp; Time *</label>
                            <input type="datetime-local" name="scheduled_at" style="width:100%;padding:11px;border:1px solid #ddd4eb;border-radius:12px;font:inherit">
                        </div>
                        <div class="field" id="dash-em-event-wrap" style="margin:0;display:none">
                            <label>⚡ Website Event *</label>
                            <select name="trigger_event">
                                <option value="schedule_registration">On Schedule Registration</option>
                                <option value="online_registration">On Online Course Registration</option>
                                <option value="payment_approved_schedule">On Group Payment Approved</option>
                                <option value="payment_approved_online">On Online Payment Approved</option>
                                <option value="meet_link_ready">On Google Meet Link Ready</option>
                            </select>
                        </div>
                        <div class="field" style="margin:0">
                            <label>👥 Target Recipients *</label>
                            <select name="target_audience" onchange="document.getElementById('dash-em-custom-to').style.display=(this.value==='custom_email'?'block':'none');">
                                <option value="all_students">👩‍🎓 All Students (Matching Filters)</option>
                                <option value="paid_students">✅ Paid / Unlocked Students Only</option>
                                <option value="unpaid_students">⏳ Unpaid / Pending Students Only</option>
                                <option value="waiting_list">📋 Waiting List Students</option>
                                <option value="teachers">👨‍🏫 All Active Teachers</option>
                                <option value="custom_email">✉️ Specific Email Address(es)</option>
                            </select>
                        </div>
                        <div class="field" id="dash-em-custom-to" style="margin:0;display:none">
                            <label>✉️ Recipient Email(s) *</label>
                            <input type="text" name="custom_recipient_email" placeholder="student@gmail.com">
                        </div>
                        <div class="field" style="margin:0">
                            <label>🏫 Study Format</label>
                            <select name="target_format">
                                <option value="all">All Formats</option>
                                <option value="in-class">🏫 In-Class Only</option>
                                <option value="live">🎥 Live Online Only</option>
                                <option value="online">💻 Self-Paced Online Only</option>
                            </select>
                        </div>
                        <div class="field" style="margin:0">
                            <label>🎓 Category</label>
                            <select name="target_category">
                                <option value="all">All Categories</option>
                                {% for cat_k, cat_v in categories.items() %}
                                <option value="{{ cat_k }}">{{ cat_v.name }}</option>
                                {% endfor %}
                            </select>
                        </div>
                        <div class="field" style="margin:0">
                            <label>📊 Level</label>
                            <select name="target_level">
                                <option value="all">All Levels (A0–C1)</option>
                                {% for lv in ['A0', 'A1', 'A2', 'B1', 'B2', 'C1'] %}
                                <option value="{{ lv }}">Level {{ lv }}</option>
                                {% endfor %}
                            </select>
                        </div>
                    </div>

                    <div class="field" style="margin-bottom:10px">
                        <label>✉️ Email Subject *</label>
                        <input type="text" name="email_subject" required maxlength="240" placeholder="e.g. Important Update for {student_name} — {course_name} | ELI Institute">
                    </div>
                    <div class="field" style="margin-bottom:12px">
                        <label>📝 Email Message Body *</label>
                        <textarea name="email_body" rows="4" required placeholder="Hello {student_name},&#10;&#10;Write your message here..."></textarea>
                    </div>
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">
                        <label style="display:inline-flex;align-items:center;gap:8px;margin:0;cursor:pointer;font-weight:800;color:#47257A">
                            <input type="checkbox" name="send_chat" value="1" checked style="width:17px;height:17px;accent-color:#47257A">
                            <span>💬 Also deliver to Student/Teacher In-App Chat Box</span>
                        </label>
                        <button type="submit" class="btn btn-yellow" style="color:#28104f">🚀 Send / Schedule Email Now ✓</button>
                    </div>
                </form>
            </div>

            <!-- MANUAL ADD / REGISTER STUDENT DRAWER (WALK-IN / IN-PERSON / LIVE / ONLINE) -->
            <div id="admin-manual-add-student-drawer" hidden style="margin-bottom:22px;padding:22px 24px;border-radius:20px;background:linear-gradient(145deg,#faf6ff 0%,#fffdf2 100%);border:2px solid #d8c4f2;box-shadow:0 14px 34px rgba(48,16,91,.09);animation:eliNotifSlideDown .26s cubic-bezier(.22,1,.36,1)">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;margin-bottom:14px">
                    <div>
                        <span class="pill" style="background:#28104f;color:#ffde00;font-size:11px;margin-bottom:6px">👩‍🎓 RECEPTION DESK · DIRECT ENROLLMENT</span>
                        <h3 style="margin:0;color:#28104f;font-size:20px">Manual Student Registration (Walk-In / In-Person / Live / Online)</h3>
                        <p class="muted" style="margin:4px 0 0;font-size:13px">Register a student directly from the reception desk. <strong>Email is optional</strong> — if provided, an automatic welcome email with the website link and login details is sent immediately. If no email is entered, the student is registered cleanly using their phone number.</p>
                    </div>
                </div>

                <form method="post" action="{{ url_for('admin_manual_add_student') }}">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:14px">
                        <div class="field" style="margin:0">
                            <label>Student Full Name *</label>
                            <input type="text" name="full_name" required maxlength="120" placeholder="e.g. Amine Benali">
                        </div>
                        <div class="field" style="margin:0">
                            <label>Phone Number *</label>
                            <input type="tel" name="phone" required maxlength="40" placeholder="e.g. 06 59 72 08 21">
                        </div>
                        <div class="field" style="margin:0">
                            <label>Email Address (Optional — auto-sends welcome link if entered)</label>
                            <input type="email" name="contact_email" maxlength="160" placeholder="student@gmail.com (optional)">
                        </div>

                        <div class="field" style="margin:0">
                            <label>Study Format *</label>
                            <select name="course_type" id="manual-add-format" required>
                                <option value="in-class">🏫 In-Class (At ELI Biskra)</option>
                                <option value="live">🎥 Live Online (via Google Meet)</option>
                                <option value="online">💻 Online Course (Self-Paced Videos)</option>
                            </select>
                        </div>
                        <div class="field" style="margin:0">
                            <label>Age Category *</label>
                            <select name="category" id="manual-add-category" required>
                                {% for cat_k, cat_v in categories.items() %}
                                <option value="{{ cat_k }}">{{ cat_v.name }} ({{ cat_v.age }})</option>
                                {% endfor %}
                            </select>
                        </div>
                        <div class="field" style="margin:0">
                            <label>Level (A0–C1) *</label>
                            <select name="level" id="manual-add-level" required>
                                {% for lv in ['A0', 'A1', 'A2', 'B1', 'B2', 'C1'] %}
                                <option value="{{ lv }}">Level {{ lv }}</option>
                                {% endfor %}
                            </select>
                        </div>

                        <!-- Group / Schedule Selector (Shown for In-Class & Live) -->
                        <div class="field" id="manual-add-schedule-wrap" style="grid-column:span 2;margin:0">
                            <label>Group / Schedule Time Slot (for In-Class &amp; Live)</label>
                            <select name="schedule_id" id="manual-add-schedule">
                                {% for sc in schedules_list %}
                                <option value="{{ sc.id }}" data-sc-type="{{ sc.course_type|lower }}" data-sc-cat="{{ sc.category|lower }}" data-sc-lvl="{{ sc.level|upper }}">
                                    [{{ sc.course_type|upper }} · {{ categories[sc.category].name if sc.category in categories else sc.category|title }} · {{ sc.level }}] 👥 Group {{ "%02d"|format(sc.group_number or 1) }} — {{ sc.schedule_label }} ({{ sc.days }} · {{ sc.start_time }}) [{{ sc.booked_count }}/{{ sc.capacity }} seats]
                                </option>
                                {% endfor %}
                            </select>
                        </div>

                        <!-- Online Course Selector (Shown when Format == Online) -->
                        <div class="field" id="manual-add-online-wrap" hidden style="grid-column:span 2;margin:0">
                            <label>Online Course (for Self-Paced Online)</label>
                            <select name="online_course_id" id="manual-add-online-course">
                                {% for oc in online_courses_list %}
                                <option value="{{ oc.id }}" data-oc-cat="{{ oc.category|lower }}" data-oc-lvl="{{ oc.required_level|upper }}">
                                    [{{ categories[oc.category].name if oc.category in categories else oc.category|title }} · Level {{ oc.required_level }}+] {{ oc.title }}
                                </option>
                                {% endfor %}
                            </select>
                        </div>

                        <div class="field" style="margin:0">
                            <label>Payment Status *</label>
                            <select name="payment_status" required>
                                <option value="approved">✓ Paid (Unlock Course Immediately)</option>
                                <option value="pending">⏳ Not Paid / Pending (Keep Locked)</option>
                            </select>
                        </div>

                        <div class="field" style="margin:0">
                            <label>Payment Method</label>
                            <select name="payment_method">
                                <option value="in_person">Pay in person at ELI Institute</option>
                                <option value="edahabia">Edahabia Card</option>
                                <option value="cib">CIB Bank Card</option>
                                {% if chargily_cfg.show_visa_payment %}<option value="visa">Visa / Mastercard</option>{% endif %}
                            </select>
                        </div>

                        <div class="field" style="margin:0">
                            <label>Account Username (Optional — auto-generated if blank)</label>
                            <input type="text" name="username" maxlength="120" placeholder="Auto-generated from name/phone if blank">
                        </div>
                        <div class="field" style="margin:0">
                            <label>Account Password (Optional — default: eli123456)</label>
                            <input type="text" name="password" maxlength="120" placeholder="Default: eli123456">
                        </div>
                    </div>

                    <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-top:16px">
                        <button type="submit" class="btn btn-yellow" style="color:#28104f">Register Student Now ✓</button>
                        <button type="button" class="btn" onclick="document.getElementById('admin-manual-add-student-drawer').hidden=true; document.getElementById('toggle-add-student-drawer-btn').textContent='➕ Add / Register Student Manually';">Cancel</button>
                    </div>
                </form>
            </div>
            <script>
              (() => {
                const fmtSel = document.getElementById('manual-add-format');
                const catSel = document.getElementById('manual-add-category');
                const lvlSel = document.getElementById('manual-add-level');
                const schedWrap = document.getElementById('manual-add-schedule-wrap');
                const schedSel = document.getElementById('manual-add-schedule');
                const onlineWrap = document.getElementById('manual-add-online-wrap');
                const onlineSel = document.getElementById('manual-add-online-course');
                if (!fmtSel) return;

                function syncManualAddOptions() {
                  const fmt = fmtSel.value;
                  const cat = (catSel.value || '').toLowerCase();
                  const lvl = (lvlSel.value || '').toUpperCase();

                  if (fmt === 'online') {
                    schedWrap.hidden = true;
                    onlineWrap.hidden = false;
                    let firstVisible = null;
                    Array.from(onlineSel.options).forEach(opt => {
                      const match = (opt.dataset.ocCat === cat);
                      opt.hidden = !match;
                      if (match && !firstVisible) firstVisible = opt;
                      if (match && opt.dataset.ocLvl === lvl) firstVisible = opt;
                    });
                    if (firstVisible) onlineSel.value = firstVisible.value;
                  } else {
                    schedWrap.hidden = false;
                    onlineWrap.hidden = true;
                    let firstMatch = null;
                    Array.from(schedSel.options).forEach(opt => {
                      const match = (opt.dataset.scType === fmt && opt.dataset.scCat === cat && opt.dataset.scLvl === lvl);
                      opt.hidden = !match;
                      if (match && !firstMatch) firstMatch = opt;
                    });
                    if (!firstMatch) {
                      Array.from(schedSel.options).forEach(opt => {
                        const matchCat = (opt.dataset.scType === fmt && opt.dataset.scCat === cat);
                        opt.hidden = !matchCat;
                        if (matchCat && !firstMatch) firstMatch = opt;
                      });
                    }
                    if (firstMatch) schedSel.value = firstMatch.value;
                  }
                }

                fmtSel.addEventListener('change', syncManualAddOptions);
                catSel.addEventListener('change', syncManualAddOptions);
                lvlSel.addEventListener('change', syncManualAddOptions);
                syncManualAddOptions();
              })();
            </script>

            <!-- COLLAPSIBLE FILTERS PANEL (Session/Cohort / Study Format / Age Category / Level / Group) -->
            <div id="eli-students-filters-collapsible" style="transition:all .25s ease">
            <!-- TIER 1: Study Format Buttons (Unified All / In-Class / Live / Online) -->
            <div style="margin-bottom:12px">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:6px">
                    <small style="display:block;font-size:11px;font-weight:900;color:#6c5882;letter-spacing:.8px;text-transform:uppercase">1. Study Format Table:</small>
                    <button type="button" class="btn btn-yellow" id="export-filtered-students-csv-btn" style="padding:7px 14px;min-height:34px;font-size:12px;color:#28104f;box-shadow:none" title="Download an Excel-compatible CSV spreadsheet of the students currently shown in the table below">📥 Download Displayed Students Table (Excel CSV)</button>
                </div>
                <div style="display:flex;gap:8px;flex-wrap:wrap" id="tier-format-bar">
                    <button type="button" class="eli-filter-pill is-active" data-f-type="all">👥 All Students (Unified)</button>
                    <button type="button" class="eli-filter-pill" data-f-type="in-class">🏫 In-Class</button>
                    <button type="button" class="eli-filter-pill" data-f-type="live">🎥 Live</button>
                    <button type="button" class="eli-filter-pill" data-f-type="online">💻 Online</button>
                </div>
            </div>

            <!-- AUTOMATIC IN-CLASS SESSION FILTER (Shown for In-Class; Automatically Computed from Registration Date!) -->
            <div id="tier-inclass-session-wrap" style="margin-bottom:14px;padding:12px 16px;border-radius:16px;background:linear-gradient(135deg,#faf5ff 0%,#fffdf2 100%);border:2px solid #dfd0f2">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:8px">
                    <div>
                        <small style="display:block;font-size:11px;font-weight:900;color:#28104f;letter-spacing:.7px;text-transform:uppercase">🗓️ In-Class Session Filter (Auto-Assigned by Registration Date — Every 2 Months):</small>
                        <span style="font-size:12px;color:#5f5270;font-weight:700">Current Automatic Session: <strong style="color:#47257A">{{ active_session_name }}</strong> (Sep/Oct → October Session · Nov/Dec → December Session · Jan/Feb → February Session · Mar/Apr → April Session)</span>
                    </div>
                </div>
                <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center" id="tier-session-bar">
                    <button type="button" class="eli-filter-pill is-active" data-f-sess="all">🗂️ All In-Class Sessions</button>
                    {% for sn in all_session_names %}
                    <div data-session-pill-wrap="1" style="display:inline-flex;align-items:center;gap:3px">
                        <button type="button" class="eli-filter-pill" data-f-sess="{{ sn }}">
                            🗓️ {{ sn }}{% if sn == active_session_name %} ★{% endif %}
                        </button>
                        <form method="post" action="{{ url_for('admin_manage_study_sessions') }}" style="margin:0" data-confirm-title="Delete this session?" data-confirm-message="Remove '{{ sn }}' from the sessions list?">
                            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                            <input type="hidden" name="action" value="delete">
                            <input type="hidden" name="session_name" value="{{ sn }}">
                            <button type="submit" style="border:1px solid #ffd8df;background:#fff0f2;color:#a20a3b;border-radius:8px;padding:4px 7px;font-size:11px;font-weight:900;cursor:pointer" title="Delete session">✕</button>
                        </form>
                    </div>
                    {% endfor %}
                </div>
                <form method="post" action="{{ url_for('admin_manage_study_sessions') }}" style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-top:12px;padding-top:12px;border-top:1px dashed #d8c4f2">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <input type="hidden" name="action" value="add">
                    <input type="text" name="session_name" required maxlength="100" placeholder="Add any custom session (e.g. Summer Intensive 2026 / January 2027 Session)..." style="flex:1;min-width:240px;min-height:38px;padding:6px 12px;border-radius:10px;border:1.5px solid #cbb6e8;font-size:13px">
                    <label style="display:inline-flex;align-items:center;gap:6px;margin:0;font-size:12.5px;font-weight:800;color:#47257A;cursor:pointer">
                        <input type="checkbox" name="is_current" value="1" checked style="width:16px;height:16px;accent-color:#47257A">
                        <span>Set as Current Active Session ★</span>
                    </label>
                    <button type="submit" class="btn btn-yellow" style="padding:8px 16px;min-height:38px;font-size:12.5px;color:#28104f;box-shadow:none">➕ Add Session</button>
                </form>
            </div>

            <!-- TIER 2: Category Buttons (All / Adults / Teens / Kids / Custom) -->
            <div style="margin-bottom:12px">
                <small style="display:block;font-size:11px;font-weight:900;color:#6c5882;letter-spacing:.8px;text-transform:uppercase;margin-bottom:6px">2. Age Category (Inside Selected Format):</small>
                <div style="display:flex;gap:8px;flex-wrap:wrap" id="tier-category-bar">
                    <button type="button" class="eli-filter-pill is-active" data-f-cat="all">All Categories</button>
                    {% for cat_k, cat_v in categories.items() %}
                    <button type="button" class="eli-filter-pill" data-f-cat="{{ cat_k|lower }}">
                        {{ '🎓' if cat_k == 'adults' else ('🚀' if cat_k == 'teens' else ('🌟' if cat_k == 'kids' else '✦')) }} {{ cat_v.name }}
                    </button>
                    {% endfor %}
                </div>
            </div>

            <!-- TIER 3: Level Buttons (All Levels / A0 / A1 / A2 / B1 / B2 / C1) -->
            <div style="margin-bottom:12px">
                <small style="display:block;font-size:11px;font-weight:900;color:#6c5882;letter-spacing:.8px;text-transform:uppercase;margin-bottom:6px">3. Level (Inside Selected Category):</small>
                <div style="display:flex;gap:8px;flex-wrap:wrap" id="tier-level-bar">
                    <button type="button" class="eli-filter-pill is-active" data-f-lvl="all">All Levels (A0–C1)</button>
                    {% for lv in ['A0', 'A1', 'A2', 'B1', 'B2', 'C1'] %}
                    <button type="button" class="eli-filter-pill" data-f-lvl="{{ lv }}">🎓 Level {{ lv }}</button>
                    {% endfor %}
                </div>
            </div>

            <!-- TIER 4: Group Number Filter Bar (Shown for In-Class & Live) -->
            <div id="tier-group-wrap" style="margin-bottom:16px;padding:12px 14px;border-radius:14px;background:#faf6ff;border:1px solid #e5d8f4">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:6px">
                    <small style="font-size:11px;font-weight:900;color:#47257A;letter-spacing:.8px;text-transform:uppercase">4. Filter by Group / Schedule Time Slot (In-Class &amp; Live):</small>
                    <a href="{{ url_for('admin_schedules') }}" style="font-size:12px;font-weight:800;color:var(--purple);text-decoration:none">📅 + Add / Configure Groups for this Level →</a>
                </div>
                <div style="display:flex;gap:8px;flex-wrap:wrap" id="tier-group-bar">
                    <button type="button" class="eli-filter-pill is-active" data-f-grp="all">All Groups</button>
                    {% set seen_g = namespace(nums=[]) %}
                    {% for sc in schedules_list %}
                      {% set gnum = sc.group_number or 1 %}
                      {% if gnum not in seen_g.nums %}
                        {% set _ = seen_g.nums.append(gnum) %}
                      {% endif %}
                    {% endfor %}
                    {% for gnum in seen_g.nums|sort %}
                      <button type="button" class="eli-filter-pill" data-f-grp="{{ gnum }}">👥 Group {{ "%02d"|format(gnum) }}</button>
                    {% endfor %}
                </div>
            </div>

            </div><!-- /#eli-students-filters-collapsible -->

            <!-- COLLAPSIBLE STUDENTS TABLE AREA -->
            <div id="eli-students-table-collapsible">
            <!-- QUICK SEARCH, PAYMENT FILTER & VISIBLE COLUMNS TOGGLE BAR -->
            <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:14px;padding:12px 16px;border-radius:16px;background:linear-gradient(135deg,#ffffff 0%,#faf6ff 100%);border:2px solid #dfd0f2;box-shadow:0 6px 18px rgba(48,16,91,.05)">
                <div style="flex:1;min-width:260px;max-width:460px;display:flex;align-items:center;gap:6px;background:#fff;padding:4px 10px;border-radius:12px;border:1.5px solid #cbb6e8">
                    <span>🔍</span>
                    <input type="search" id="eli-admin-student-search" placeholder="Search name, phone, email, @username, level, group (Majuscule/Minuscule)..." style="min-height:32px;padding:4px 6px;font-size:13px;border:0;outline:none;width:100%;background:transparent">
                    <button type="button" id="eli-admin-student-search-clear" style="display:none;border:0;background:#f3ebfc;color:#47257A;border-radius:8px;padding:4px 9px;font-size:11.5px;font-weight:800;cursor:pointer;white-space:nowrap">✕ Clear</button>
                </div>
                <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap" id="tier-payment-bar">
                    <small style="font-size:11px;font-weight:900;color:#47257A;text-transform:uppercase;margin-right:2px">💳 Payment:</small>
                    <button type="button" class="eli-filter-pill is-active" data-f-pay="all" style="padding:5px 11px;font-size:12px">All</button>
                    <button type="button" class="eli-filter-pill" data-f-pay="paid" style="padding:5px 11px;font-size:12px">✓ Paid</button>
                    <button type="button" class="eli-filter-pill" data-f-pay="unpaid" style="padding:5px 11px;font-size:12px">⏳ Unpaid / Pending</button>
                </div>
                <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap" id="tier-payment-method-bar">
                    <small style="font-size:11px;font-weight:900;color:#47257A;text-transform:uppercase;margin-right:2px">🏦 Method:</small>
                    <button type="button" class="eli-filter-pill is-active" data-f-pm="all" style="padding:5px 11px;font-size:12px">All Methods</button>
                    <button type="button" class="eli-filter-pill" data-f-pm="edahabia" style="padding:5px 11px;font-size:12px">💳 Edahabia</button>
                    <button type="button" class="eli-filter-pill" data-f-pm="cib" style="padding:5px 11px;font-size:12px">🏦 CIB Card</button>
                    {% if chargily_cfg.show_visa_payment %}<button type="button" class="eli-filter-pill" data-f-pm="visa" style="padding:5px 11px;font-size:12px">🌍 Visa Card</button>{% endif %}
                    <button type="button" class="eli-filter-pill" data-f-pm="in_person" style="padding:5px 11px;font-size:12px">🏫 In-Person</button>
                </div>
                <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap" id="tier-cert-bar">
                    <small style="font-size:11px;font-weight:900;color:#47257A;text-transform:uppercase;margin-right:2px">🎓 Certificate:</small>
                    <button type="button" class="eli-filter-pill is-active" data-f-cert="all" style="padding:5px 11px;font-size:12px">All</button>
                    <button type="button" class="eli-filter-pill" data-f-cert="yes" style="padding:5px 11px;font-size:12px">🎓 Has Certificate</button>
                    <button type="button" class="eli-filter-pill" data-f-cert="no" style="padding:5px 11px;font-size:12px">⏳ No Certificate</button>
                </div>
                <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;font-size:12px;color:#47257A;font-weight:750">
                    <span style="color:var(--muted);font-weight:800;text-transform:uppercase;font-size:11px;letter-spacing:.5px">👁️ Visible Columns:</span>
                    <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer;font-size:12px"><input type="checkbox" class="eli-col-toggle" data-col="date" checked style="accent-color:#47257A"> Date</label>
                    <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer;font-size:12px"><input type="checkbox" class="eli-col-toggle" data-col="session" checked style="accent-color:#47257A"> In-Class Session</label>
                    <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer;font-size:12px"><input type="checkbox" class="eli-col-toggle" data-col="contact" checked style="accent-color:#47257A"> Phone &amp; Email</label>
                    <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer;font-size:12px"><input type="checkbox" class="eli-col-toggle" data-col="program" checked style="accent-color:#47257A"> Program &amp; Level</label>
                    <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer;font-size:12px"><input type="checkbox" class="eli-col-toggle" data-col="group" checked style="accent-color:#47257A"> Group &amp; Schedule</label>
                    <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer;font-size:12px"><input type="checkbox" class="eli-col-toggle" data-col="changegroup" checked style="accent-color:#47257A"> Change Group</label>
                    <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer;font-size:12px"><input type="checkbox" class="eli-col-toggle" data-col="paymethod" checked style="accent-color:#47257A"> Payment Method</label>
                    <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer;font-size:12px"><input type="checkbox" class="eli-col-toggle" data-col="payment" checked style="accent-color:#47257A"> Payment Status</label>
                    <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer;font-size:12px"><input type="checkbox" class="eli-col-toggle" data-col="certificate" checked style="accent-color:#47257A"> Certificate &amp; RC #</label>
                </div>
            </div>

            <!-- VIEW A: Complete & Customizable Unified Students Table -->
            <div id="unified-filtered-table-wrap" class="results-table-wrap">
                <table class="results-table" id="hierarchy-students-table" style="min-width:920px">
                    <thead><tr>
                        <th data-col-id="date">Date</th>
                        <th data-col-id="session">In-Class Session</th>
                        <th>Full Name</th>
                        <th data-col-id="contact">Phone &amp; Email</th>
                        <th data-col-id="program">Program &amp; Level</th>
                        <th data-col-id="group">Group # &amp; Schedule</th>
                        <th data-col-id="changegroup">Change Group</th>
                        <th data-col-id="paymethod">Payment Method</th>
                        <th data-col-id="payment">Payment Status &amp; Access</th>
                        <th data-col-id="certificate">Certificate &amp; RC #</th>
                        <th>Manage Payment / Edit Student</th>
                    </tr></thead>
                    <tbody>
                    {% for s in all_students %}
                    <tr class="eli-student-row"
                        data-s-sess="{{ s.session_name }}"
                        data-s-type="{{ s.filter_type }}"
                        data-s-cat="{{ s.category }}"
                        data-s-lvl="{{ s.level|level_label(s.category) }}"
                        data-s-grp="{{ s.group_number }}"
                        data-s-sched="{{ s.schedule_id }}"
                        data-s-pay="{{ 'paid' if s.raw_payment_status in ('approved', 'paid') else 'unpaid' }}"
                        data-s-pm="{{ s.filter_pay_method }}"
                        data-s-cert="{{ 'yes' if s.has_certificate else 'no' }}"
                        data-s-phone="{{ s.phone }}"
                        data-s-search="{{ (s.full_name ~ ' ' ~ s.phone ~ ' ' ~ (s.contact_email or '') ~ ' ' ~ (s.username or '') ~ ' ' ~ s.course_name ~ ' ' ~ s.schedule_detail ~ ' ' ~ s.group_badge ~ ' ' ~ s.level ~ ' ' ~ s.course_type ~ ' ' ~ (s.session_name or '') ~ ' ' ~ (s.cert_serial or '') ~ ' ' ~ (s.cert_rc or ''))|lower }}">
                        <td class="result-date" data-col-id="date">{{ s.created_at }}</td>
                        <td data-col-id="session">{% if s.filter_type == 'in-class' and s.session_name %}<span class="pill" style="background:#f3ebfc;color:#47257A;border:1px solid #d9c6f2;font-weight:850;white-space:nowrap">🗓️ {{ s.session_name }}</span>{% else %}<span class="muted">—</span>{% endif %}</td>
                        <td class="result-name">
                            <strong>{{ s.full_name }}</strong>
                            {% if s.username and s.username != '—' %}<br><small style="color:var(--purple);font-weight:700">@{{ s.username }}</small>{% endif %}
                        </td>
                        <td data-col-id="contact">
                            <div style="font-weight:700">{{ s.phone }}</div>
                            {% if s.contact_email %}<small class="muted" style="display:block;margin-top:2px">{{ s.contact_email }}</small>{% endif %}
                        </td>
                        <td data-col-id="program">
                            <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">
                                <span class="pill" style="padding:4px 10px;font-size:11.5px;{{ 'background:#e0f2fe;color:#0369a1' if s.course_type == 'Live' else ('background:#f3e8ff;color:#6b21a8' if s.course_type == 'Online' else 'background:#fef3c7;color:#92400e') }}">
                                    {{ 'Live' if s.course_type == 'Live' else ('Online' if s.course_type == 'Online' else 'In-Class') }}
                                </span>
                                <span class="category-chip" style="padding:4px 10px;font-size:11.5px">{{ categories[s.category].name if s.category in categories else s.category|title }} · {{ s.level|level_label(s.category) }}</span>
                            </div>
                        </td>
                        <td data-col-id="group">
                            {% if s.filter_type in ('in-class', 'live') %}
                              <span class="pill" style="background:#28104f;color:#ffde00;font-weight:900;margin-bottom:4px">{{ s.group_badge }}</span><br>
                            {% endif %}
                            <strong>{{ s.course_name }}</strong><br>
                            <small class="muted">{{ s.schedule_detail }}</small>
                        </td>
                        <td data-col-id="changegroup">
                            {% if s.source_table == 'booking' %}
                              <form method="post" action="{{ url_for('admin_change_student_group') }}" style="margin:0;display:flex;gap:4px;align-items:center">
                                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                <input type="hidden" name="booking_id" value="{{ s.record_id }}">
                                <select name="new_schedule_id" onchange="this.form.submit()" title="Click to move student to another Group" style="min-height:34px;padding:4px 8px;font-size:12px;border-radius:9px;max-width:190px;font-weight:750;background:#f7f2fc;border:1px solid #d9c8f0;color:#28104f">
                                  {% for sc in schedules_list if sc.category|lower == s.category and sc.course_type|lower == s.filter_type %}
                                    <option value="{{ sc.id }}" {% if sc.id == s.schedule_id %}selected{% endif %}>
                                      Group {{ "%02d"|format(sc.group_number or 1) }} ({{ sc.level }} · {{ sc.days[:10] }} {{ sc.start_time }})
                                    </option>
                                  {% endfor %}
                                </select>
                              </form>
                            {% else %}
                              <span class="muted">Online Self-Paced</span>
                            {% endif %}
                        </td>
                        <td data-col-id="paymethod">
                            {% if s.filter_pay_method == 'edahabia' %}
                              <span class="pill" style="background:#e9f8ef;color:#176b3a;border:1px solid #bfe6ce;white-space:nowrap">💳 Edahabia</span>
                            {% elif s.filter_pay_method == 'cib' %}
                              <span class="pill" style="background:#e0f2fe;color:#0369a1;border:1px solid #bae6fd;white-space:nowrap">🏦 CIB Card</span>
                            {% elif s.filter_pay_method == 'visa' %}
                              <span class="pill" style="background:#f3e8ff;color:#6b21a8;border:1px solid #e9d5ff;white-space:nowrap">🌍 Visa Card</span>
                            {% else %}
                              <span class="pill" style="background:#fef3c7;color:#92400e;border:1px solid #fde68a;white-space:nowrap">🏫 In-Person</span>
                            {% endif %}
                        </td>
                        <td data-col-id="payment">
                            <div style="display:flex;flex-direction:column;gap:4px;align-items:flex-start">
                                {% if s.raw_payment_status in ('approved', 'paid') %}
                                  <span class="pill" style="background:#e9f8ef;color:#176b3a">✓ Paid</span>
                                {% elif s.raw_payment_status == 'rejected' %}
                                  <span class="pill" style="background:#fff0f2;color:#a20a3b">✕ Not Paid</span>
                                {% else %}
                                  <span class="pill" style="background:#fff7d6;color:#785d00">⏳ Pending</span>
                                {% endif %}
                                <small style="font-size:11px;font-weight:800;color:{{ '#176b3a' if s.access_state == 'Unlocked' else '#a20a3b' }}">
                                    {{ 'Unlocked' if s.access_state == 'Unlocked' else 'Locked' }}
                                </small>
                            </div>
                        </td>
                        <td data-col-id="certificate">
                            {% if s.has_certificate %}
                              <div style="display:flex;flex-direction:column;gap:4px;align-items:flex-start">
                                <a href="{{ url_for('admin_certificates', edit_id=s.cert_id) }}#certificate-studio-editor" style="text-decoration:none" title="Click to view or edit this certificate">
                                  <span class="pill" style="background:#28104f;color:#ffde00;font-size:11.5px;font-weight:900">🎓 n: {{ s.cert_serial }}</span>
                                </a>
                                <small style="font-size:11px;font-weight:800;color:#47257A;white-space:nowrap">RC: {{ s.cert_rc }}</small>
                              </div>
                            {% else %}
                              <span class="muted" style="font-size:12px">— Not issued</span>
                            {% endif %}
                        </td>
                        <td>
                            <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
                                {% if s.raw_payment_status not in ('approved', 'paid', 'rejected') %}
                                <form method="post" action="{{ url_for('admin_update_student_payment') }}" style="margin:0;display:flex;gap:4px">
                                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                    <input type="hidden" name="source_table" value="{{ s.source_table }}">
                                    <input type="hidden" name="record_id" value="{{ s.record_id }}">
                                    <button class="btn" type="submit" name="payment_status" value="approved" style="padding:7px 10px;min-height:34px;font-size:12px;background:#e9f8ef;color:#176b3a;border:1px solid #bfe6ce;box-shadow:none" title="Confirm Paid (buttons will hide afterward)">✓ Paid</button>
                                    <button class="btn" type="submit" name="payment_status" value="rejected" style="padding:7px 10px;min-height:34px;font-size:12px;background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df;box-shadow:none" title="Confirm Not Paid (buttons will hide afterward)">✕ Not Paid</button>
                                </form>
                                {% endif %}
                                {% if s.has_certificate %}
                                <a class="btn" href="{{ url_for('admin_certificates', edit_id=s.cert_id) }}#certificate-studio-editor" style="padding:7px 10px;min-height:34px;font-size:12px;background:#f3ebfc;color:#47257A;border:1px solid #d9c6f2;box-shadow:none" title="View or edit issued RC Certificate (n: {{ s.cert_serial }})">🎓 Edit RC</a>
                                {% else %}
                                <a class="btn btn-yellow" href="{{ url_for('admin_certificates', source_table=s.source_table, record_id=s.record_id) }}#certificate-studio-editor" style="padding:7px 10px;min-height:34px;font-size:12px;color:#28104f;box-shadow:none" title="Issue new RC Certificate for this student">🎓 Issue RC</a>
                                {% endif %}
                                <a class="btn" href="{{ url_for('admin_edit_student', source_table=s.source_table, record_id=s.record_id) }}#student-chat-section" style="padding:7px 10px;min-height:34px;font-size:12px;{{ 'background:#ffde00;color:#28104f;border:1px solid #eab308;font-weight:850;' if s.unread_msgs else 'background:#eef2ff;color:#3730a3;border:1px solid #c7d2fe;' }}box-shadow:none" title="Open direct student chat thread">
                                    💬 Chat{% if s.unread_msgs %} <span style="margin-left:4px;padding:1px 6px;border-radius:99px;background:#28104f;color:#ffde00;font-weight:900">{{ s.unread_msgs }}</span>{% endif %}
                                </a>
                                <a class="btn btn-purple" href="{{ url_for('admin_edit_student', source_table=s.source_table, record_id=s.record_id) }}" style="padding:7px 11px;min-height:34px;font-size:12px;box-shadow:none" title="Open student profile to edit details or change payment status">
                                    {{ 'Manage / Meet' if s.course_type == 'Live' else 'Manage / Edit' }}
                                </a>
                                <form class="delete-form" method="post" action="{{ url_for('admin_delete_student_registration') }}" data-confirm-title="Delete this student registration?" data-confirm-message="This registration record will be removed from the dashboard.">
                                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                    <input type="hidden" name="source_table" value="{{ s.source_table }}">
                                    <input type="hidden" name="record_id" value="{{ s.record_id }}">
                                    <button class="btn delete-btn" type="submit" style="padding:7px 10px;min-height:34px;font-size:12px">Delete</button>
                                </form>
                            </div>
                        </td>
                    </tr>
                    {% endfor %}
                    </tbody>
                </table>
            </div>

            <!-- VIEW B: Separate Dedicated Group Tables (Each Schedule / Time Slot as its own Group Table!) -->
            <div id="separate-group-tables-wrap" hidden style="display:grid;gap:20px;margin-top:16px">
                {% for sc in schedules_list %}
                  {% set grp_students = students_by_schedule.get(sc.id, []) %}
                  <div class="eli-group-table-card"
                       data-g-sess="{{ sc.session_name or active_session_name }}"
                       data-g-type="{{ sc.course_type|lower }}"
                       data-g-cat="{{ sc.category|lower }}"
                       data-g-lvl="{{ sc.level|upper }}"
                       data-g-num="{{ sc.group_number or 1 }}"
                       style="border:2px solid #e4d6f5;border-radius:20px;padding:20px;background:#fcfaff">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:12px;padding-bottom:10px;border-bottom:1px solid #eadff4">
                      <div>
                        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:4px">
                          <span class="pill" style="background:#28104f;color:#ffde00;font-weight:900">👥 Group {{ "%02d"|format(sc.group_number or 1) }}</span>
                          <span class="pill">{{ categories[sc.category].name if sc.category in categories else sc.category|title }} · Level {{ sc.level }}</span>
                          <span class="pill" style="{{ 'background:#e0f2fe;color:#0369a1' if sc.course_type == 'live' else 'background:#fef3c7;color:#92400e' }}">{{ '🎥 Live' if sc.course_type == 'live' else '🏫 In-Class' }}</span>
                        </div>
                        <h3 style="margin:4px 0 0;color:#28104f;font-size:19px">Group {{ "%02d"|format(sc.group_number or 1) }} — {{ sc.schedule_label }}</h3>
                        <small class="muted">📅 {{ sc.days }} · ⏰ {{ sc.start_time }}{% if sc.end_time %}–{{ sc.end_time }}{% endif %} · {{ sc.teacher_name or 'ELI Instructor' }} · {{ sc.classroom or ('Google Meet' if sc.course_type == 'live' else 'ELI Biskra') }}</small>
                      </div>
                      <div style="display:flex;gap:8px;align-items:center">
                        <span class="results-count">{{ grp_students|length }} / {{ sc.capacity }} students</span>
                        <a class="btn btn-purple" style="padding:7px 12px;min-height:34px;font-size:12px" href="{{ url_for('admin_schedules', edit=sc.id) }}">✏️ Edit Group</a>
                      </div>
                    </div>
                    {% if grp_students %}
                      <div class="results-table-wrap">
                        <table class="results-table">
                          <thead><tr><th>Name</th><th>Phone &amp; Email</th><th>Payment Status</th><th>Move to Another Group</th><th>Actions</th></tr></thead>
                          <tbody>
                            {% for gst in grp_students %}
                              <tr>
                                <td class="result-name">{{ gst.full_name }}</td>
                                <td>{{ gst.phone }}{% if gst.contact_email %}<br><small class="muted">✉️ {{ gst.contact_email }}</small>{% endif %}</td>
                                <td><span class="pill" style="{{ 'background:#e9f8ef;color:#176b3a' if gst.payment_status_label == 'Paid' else 'background:#fff0f2;color:#a20a3b' }}">{{ gst.payment_status_label }}</span></td>
                                <td>
                                  <form method="post" action="{{ url_for('admin_change_student_group') }}" style="margin:0">
                                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                    <input type="hidden" name="booking_id" value="{{ gst.record_id }}">
                                    <select name="new_schedule_id" onchange="this.form.submit()" style="min-height:32px;padding:4px 8px;font-size:12px;border-radius:8px">
                                      {% for osc in schedules_list if osc.category|lower == sc.category|lower and osc.course_type|lower == sc.course_type|lower %}
                                        <option value="{{ osc.id }}" {% if osc.id == sc.id %}selected{% endif %}>Group {{ "%02d"|format(osc.group_number or 1) }} ({{ osc.level }} · {{ osc.start_time }})</option>
                                      {% endfor %}
                                    </select>
                                  </form>
                                </td>
                                <td>
                                  <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
                                    <a class="btn btn-yellow" style="padding:6px 10px;min-height:32px;font-size:12px;color:#28104f;box-shadow:none" href="{{ url_for('admin_certificates', source_table='booking', record_id=gst.record_id) }}#certificate-studio-editor" title="Issue or view RC Certificate">🎓 RC Cert</a>
                                    <a class="btn" style="padding:6px 10px;min-height:32px;font-size:12px;background:#eef2ff;color:#3730a3;border:1px solid #c7d2fe;box-shadow:none" href="{{ url_for('admin_edit_student', source_table='booking', record_id=gst.record_id) }}#student-chat-section" title="Open direct chat with student">💬 Chat</a>
                                    <a class="btn btn-purple" style="padding:6px 11px;min-height:32px;font-size:12px;box-shadow:none" href="{{ url_for('admin_edit_student', source_table='booking', record_id=gst.record_id) }}">✏️ Manage</a>
                                    <form class="delete-form" method="post" action="{{ url_for('admin_delete_student_registration') }}" style="margin:0" data-confirm-title="Delete student from group?" data-confirm-message="Permanently delete '{{ gst.full_name }}' from this group and database?">
                                      <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                      <input type="hidden" name="source_table" value="booking">
                                      <input type="hidden" name="record_id" value="{{ gst.record_id }}">
                                      <button type="submit" class="btn delete-btn" style="padding:6px 10px;min-height:32px;font-size:12px">🗑 Delete</button>
                                    </form>
                                  </div>
                                </td>
                              </tr>
                            {% endfor %}
                          </tbody>
                        </table>
                      </div>
                    {% else %}
                      <p class="muted" style="margin:0">No students assigned to Group {{ "%02d"|format(sc.group_number or 1) }} yet.</p>
                    {% endif %}
                  </div>
                {% endfor %}
            </div>
            </div><!-- /#eli-students-table-collapsible -->
        </section>

        <!-- REGISTERED & MANUALLY ADDED TEACHERS TABLE IN ADMIN DASHBOARD -->
        <section class="card admin-results-card" style="margin-top:24px" id="admin-teachers-directory">
            <div class="results-section-heading" style="flex-wrap:wrap;gap:14px">
                <div>
                    <div class="kicker">👨‍🏫 INSTRUCTORS &amp; TELEGRAM DIRECTORY</div>
                    <h2>Registered &amp; Manually Added Teachers Table (<span id="dash-teachers-count-num">{{ all_teachers|length }}</span>)</h2>
                    <p class="muted" style="margin:0">Every teacher who registers on the website or is added manually appears in this organized table with their Categories, Groups, Telegram account, Student Hub QR page, Permissions, and Direct Admin Chat.</p>
                </div>
                <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                    <button type="button" class="btn" id="toggle-teachers-table-visibility-btn" onclick="window.eliToggleTeachersTableVisibility && window.eliToggleTeachersTableVisibility()" style="padding:9px 14px;min-height:38px;font-size:13px;background:#f3ebfc;color:#47257A;border:1.5px solid #d5c2ee;box-shadow:none">👁️ Hide Teachers Table</button>
                    <button type="button" class="btn btn-yellow" id="toggle-add-teacher-drawer-btn" onclick="const d=document.getElementById('admin-manual-add-teacher-drawer'); d.hidden=!d.hidden; this.textContent = d.hidden ? '➕ Add Teacher Manually' : '▲ Close Add Teacher Form';" style="padding:9px 15px;min-height:38px;font-size:13px;color:#28104f;box-shadow:0 6px 16px rgba(255,222,0,.28)">➕ Add Teacher Manually</button>
                    <button type="button" class="btn btn-yellow" id="dash-export-teachers-csv-btn" onclick="window.exportMainDashboardTeachersCsv()" style="padding:9px 14px;min-height:38px;font-size:13px;color:#28104f;box-shadow:none" title="Download an Excel-compatible CSV file of the displayed teachers">📥 Download Teachers Table (Excel CSV)</button>
                    <button type="button" class="btn" id="toggle-teachers-table-btn" onclick="const tb=document.getElementById('eli-teachers-table-collapsible'); tb.hidden=!tb.hidden; this.textContent = tb.hidden ? '▼ Show Teachers Table' : '▲ Hide Teachers Table';" style="padding:9px 14px;min-height:38px;font-size:13px;background:#f3ebfc;color:#47257A;border:1.5px solid #dfd0f2;box-shadow:none">▲ Hide Teachers Table</button>
                    <a class="btn btn-purple" href="{{ url_for('admin_teachers') }}" style="padding:9px 15px;min-height:38px;font-size:13px">⚙️ Permissions &amp; Portal Settings →</a>
                    <span class="results-count" id="dash-teachers-count-badge">{{ all_teachers|length }} Teacher{{ 's' if all_teachers|length != 1 else '' }}</span>
                </div>
            </div>

            <!-- MANUAL ADD TEACHER DRAWER IN MAIN DASHBOARD -->
            <div id="admin-teachers-table-collapsible">
<div id="admin-manual-add-teacher-drawer" hidden style="margin-bottom:20px;padding:20px 22px;border-radius:18px;background:linear-gradient(145deg,#faf6ff 0%,#fffdf2 100%);border:2px solid #d8c4f2">
                <h3 style="margin:0 0 10px;color:#28104f">➕ Add a New Teacher to the Teachers Table</h3>
                <form method="post" action="{{ url_for('admin_teachers') }}">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <input type="hidden" name="action" value="add_teacher">
                    <input type="hidden" name="return_to" value="dashboard">
                    <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:12px">
                        <div class="field" style="margin:0"><label>Teacher Full Name *</label><input type="text" name="full_name" required placeholder="e.g. Ms. Ikram K."></div>
                        <div class="field" style="margin:0"><label>Username *</label><input type="text" name="username" required placeholder="e.g. prof_ikram"></div>
                        <div class="field" style="margin:0"><label>Password (default: eli123456)</label><input type="text" name="password" placeholder="Default: eli123456"></div>
                        <div class="field" style="margin:0"><label>Phone Number</label><input type="tel" name="phone" placeholder="06 59..."></div>
                        <div class="field" style="margin:0"><label>Email Address (Optional — auto-sends welcome email if entered)</label><input type="email" name="email" maxlength="160" placeholder="teacher@gmail.com (optional)"></div>
                        <div class="field" style="margin:0"><label>Telegram Username / Link</label><input type="text" name="telegram_handle" placeholder="@prof_ikram or https://t.me/..."></div>
                        <div class="field" style="grid-column:1/-1;margin:0"><label>Student Telegram Group Link (Optional)</label><input type="text" name="telegram_group_url" placeholder="https://t.me/+xxxx"></div>

                        <div class="field" style="grid-column:1/-1;margin:0;padding:10px 14px;border-radius:12px;background:#fff;border:1px solid #e4d6f5">
                            <label style="color:#47257A;margin-bottom:6px">Categories Taught (Select 1, 2, or more)</label>
                            <div style="display:flex;gap:14px;flex-wrap:wrap">
                                {% for cat_k, cat_v in categories.items() %}
                                <label style="display:inline-flex;align-items:center;gap:6px;margin:0;cursor:pointer;font-weight:750">
                                    <input type="checkbox" name="categories_taught" value="{{ cat_v.name }}" {% if loop.first %}checked{% endif %} style="width:16px;height:16px;accent-color:#47257A">
                                    <span>{{ cat_v.name }}</span>
                                </label>
                                {% endfor %}
                            </div>
                        </div>

                        <div class="field" style="grid-column:1/-1;margin:0;padding:10px 14px;border-radius:12px;background:#fff;border:1px solid #e4d6f5">
                            <label style="color:#47257A;margin-bottom:6px">Groups Taught (Select 1 or more Groups)</label>
                            <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:6px">
                                {% set seen_tg = namespace(nums=[1,2,3,4,5,6]) %}
                                {% for sc in schedules_list %}
                                  {% set gnum = sc.group_number or 1 %}
                                  {% if gnum not in seen_tg.nums %}{% set _ = seen_tg.nums.append(gnum) %}{% endif %}
                                {% endfor %}
                                {% for gnum in seen_tg.nums|sort %}
                                <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer;font-weight:750;padding:3px 9px;border-radius:8px;background:#f7f2fc;border:1px solid #dfd0f2">
                                    <input type="checkbox" name="groups_taught" value="Group {{ '%02d'|format(gnum) }}" {% if loop.first %}checked{% endif %} style="width:15px;height:15px;accent-color:#47257A">
                                    <span>👥 Group {{ "%02d"|format(gnum) }}</span>
                                </label>
                                {% endfor %}
                            </div>
                            <input type="text" name="extra_groups" placeholder="Or type extra groups separated by commas (e.g. Group 07, Group 08)" style="min-height:34px;padding:5px 10px;font-size:12px">
                        </div>
                    </div>
                    <input type="hidden" name="perm_view_groups" value="1">
                    <input type="hidden" name="perm_view_students" value="1">
                    <input type="hidden" name="perm_manage_meet" value="1">
                    <input type="hidden" name="perm_chat_students" value="1">
                    <div style="display:flex;gap:10px;margin-top:14px">
                        <button type="submit" class="btn btn-yellow" style="color:#28104f">Save &amp; Add Teacher to Table ✓</button>
                        <button type="button" class="btn" onclick="document.getElementById('admin-manual-add-teacher-drawer').hidden=true; document.getElementById('toggle-add-teacher-drawer-btn').textContent='➕ Add Teacher Manually';">Cancel</button>
                    </div>
                </form>
            </div>

            <div id="eli-teachers-table-collapsible">
                <div style="display:grid;gap:10px;margin-bottom:14px;padding:14px 16px;border-radius:14px;background:#faf6ff;border:1.5px solid #e5d8f4">
                    <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center" id="dash-teacher-cat-bar">
                        <small style="font-size:11px;font-weight:900;color:#47257A;text-transform:uppercase;margin-right:4px">1. Filter by Category:</small>
                        <button type="button" class="eli-filter-pill is-active" data-dt-cat="all" onclick="window.filterDashTeachers(this, 'cat', 'all')">All Categories ({{ all_teachers|length }})</button>
                        {% for cat_k, cat_v in categories.items() %}
                        <button type="button" class="eli-filter-pill" data-dt-cat="{{ cat_v.name|lower }}" onclick="window.filterDashTeachers(this, 'cat', '{{ cat_v.name|lower }}')">{{ cat_v.name }}</button>
                        {% endfor %}
                    </div>
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">
                        <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center" id="dash-teacher-grp-bar">
                            <small style="font-size:11px;font-weight:900;color:#47257A;text-transform:uppercase;margin-right:4px">2. Filter by Group:</small>
                            <button type="button" class="eli-filter-pill is-active" data-dt-grp="all" onclick="window.filterDashTeachers(this, 'grp', 'all')">All Groups</button>
                            {% set seen_f_tg = namespace(nums=[1,2,3,4,5,6]) %}
                            {% for sc in schedules_list %}
                              {% set gnum = sc.group_number or 1 %}
                              {% if gnum not in seen_f_tg.nums %}{% set _ = seen_f_tg.nums.append(gnum) %}{% endif %}
                            {% endfor %}
                            {% for gnum in seen_f_tg.nums|sort %}
                            <button type="button" class="eli-filter-pill" data-dt-grp="group {{ '%02d'|format(gnum) }}" onclick="window.filterDashTeachers(this, 'grp', 'group {{ '%02d'|format(gnum) }}')">👥 Group {{ "%02d"|format(gnum) }}</button>
                            {% endfor %}
                        </div>
                        <div style="flex:1;min-width:250px;max-width:440px;display:flex;align-items:center;gap:6px;background:#fff;padding:4px 10px;border-radius:12px;border:1.5px solid #d8c8ee;box-shadow:0 3px 10px rgba(71,37,122,.05)">
                            <span>🔍</span>
                            <input type="search" id="dash-teacher-search" placeholder="Search teacher name, @username, group, email, phone (Majuscule/Minuscule)..." oninput="window.filterDashTeachers(null, null, null)" style="min-height:32px;padding:4px 6px;font-size:13px;border:0;outline:none;width:100%;background:transparent">
                            <button type="button" id="dash-teacher-search-clear" onclick="const inp=document.getElementById('dash-teacher-search'); if(inp){inp.value=''; window.filterDashTeachers(null, null, null); inp.focus();}" style="display:none;border:0;background:#f3ebfc;color:#47257A;border-radius:8px;padding:4px 8px;font-size:11.5px;font-weight:800;cursor:pointer">✕ Clear</button>
                        </div>
                    </div>
                </div>
                <script>
                  window.eliNormalizeSearch = function(str) {
                    return String(str || '')
                      .toLowerCase()
                      .normalize('NFD')
                      .replace(/[\u0300-\u036f]/g, '')
                      .replace(/[أإآ]/g, 'ا')
                      .replace(/ة/g, 'ه')
                      .replace(/ى/g, 'ي')
                      .replace(/[-_]+/g, ' ')
                      .replace(/\s+/g, ' ')
                      .trim();
                  };
                  window.eliNormalizeDigits = function(str) {
                    let d = String(str || '').replace(/\D+/g, '');
                    if (d.startsWith('213') && d.length > 9) d = '0' + d.slice(3);
                    return d;
                  };
                  window.eliMatchStudentRow = function(rowEl, rawQuery) {
                    const q = window.eliNormalizeSearch(rawQuery);
                    if (!q) return true;

                    // Exact Group search: "group 1", "group 01", "grp 1", "g1"
                    const grpOnly = q.match(/^(?:group|grp|g)\s*0*([1-9]\d*)$/i);
                    if (grpOnly) {
                      return String(rowEl.dataset.sGrp || '') === String(grpOnly[1]);
                    }

                    // Exact Format search: "in class", "online", "live"
                    const rowTypeNorm = window.eliNormalizeSearch(rowEl.dataset.sType || '');
                    if (q === 'in class' || q === 'inclass') return rowTypeNorm === 'in class';
                    if (q === 'online' || q === 'live') return rowTypeNorm === q;

                    // Build clean searchable string ONLY from the student's actual attributes (never from <select> dropdown options!)
                    const grpNumStr = String(rowEl.dataset.sGrp || '0');
                    const grpTag = (grpNumStr !== '0') ? ('group ' + grpNumStr.padStart(2, '0') + ' group ' + grpNumStr) : 'self paced online';
                    const cleanHay = window.eliNormalizeSearch([
                      rowEl.dataset.sSearch || '',
                      rowEl.dataset.sType || '',
                      rowEl.dataset.sCat || '',
                      rowEl.dataset.sLvl || '',
                      rowEl.dataset.sSess || '',
                      rowEl.dataset.sPay || '',
                      grpTag
                    ].join(' ')).replace(/\bin\s+class\b/g, 'inclass');

                    const phoneDigits = window.eliNormalizeDigits(rowEl.dataset.sPhone || '');
                    let remQ = q.replace(/\bin\s+class\b/g, 'inclass');

                    // Check if query contains "group X" inside a multi-word query
                    const inlineGrp = remQ.match(/\b(?:group|grp|g)\s*0*([1-9]\d*)\b/i);
                    if (inlineGrp) {
                      if (String(rowEl.dataset.sGrp || '') !== String(inlineGrp[1])) return false;
                      remQ = remQ.replace(inlineGrp[0], '').trim();
                    }

                    const tokens = remQ.split(' ').filter(Boolean);
                    return tokens.every(tok => {
                      if (tok === 'inclass') return rowTypeNorm === 'in class';
                      if (tok === 'online' || tok === 'live') return rowTypeNorm === tok;
                      if (/^[a-c][0-2]$/i.test(tok)) {
                        return String(rowEl.dataset.sLvl || '').toLowerCase() === tok.toLowerCase();
                      }
                      const tokDigits = window.eliNormalizeDigits(tok);
                      if (/^\+?\d[\d\s-]*$/.test(tok) && tokDigits.length >= 2) {
                        return phoneDigits.includes(tokDigits);
                      }
                      return cleanHay.includes(tok);
                    });
                  };
                  window.eliMatchTeacherRow = function(rowEl, rawQuery) {
                    const q = window.eliNormalizeSearch(rawQuery);
                    if (!q) return true;
                    const grpList = String(rowEl.dataset.dtGrp || '').split(',').map(s => window.eliNormalizeSearch(s)).filter(Boolean);

                    const grpOnly = q.match(/^(?:group|grp|g)\s*0*([1-9]\d*)$/i);
                    if (grpOnly) {
                      const gPad = 'group ' + String(grpOnly[1]).padStart(2, '0');
                      const gRaw = 'group ' + String(grpOnly[1]);
                      return grpList.includes(gPad) || grpList.includes(gRaw);
                    }

                    const cleanHay = window.eliNormalizeSearch(rowEl.dataset.dtSearch || '');
                    const phoneDigits = window.eliNormalizeDigits(rowEl.dataset.dtPhone || '');
                    let remQ = q;
                    const inlineGrp = remQ.match(/\b(?:group|grp|g)\s*0*([1-9]\d*)\b/i);
                    if (inlineGrp) {
                      const gPad = 'group ' + String(inlineGrp[1]).padStart(2, '0');
                      const gRaw = 'group ' + String(inlineGrp[1]);
                      if (!grpList.includes(gPad) && !grpList.includes(gRaw)) return false;
                      remQ = remQ.replace(inlineGrp[0], '').trim();
                    }

                    const tokens = remQ.split(' ').filter(Boolean);
                    return tokens.every(tok => {
                      const tokDigits = window.eliNormalizeDigits(tok);
                      if (/^\+?\d[\d\s-]*$/.test(tok) && tokDigits.length >= 2) {
                        return phoneDigits.includes(tokDigits);
                      }
                      return cleanHay.includes(tok);
                    });
                  };

                  window._dtState = { cat: 'all', grp: 'all' };
                  window.filterDashTeachers = function(btn, kind, val) {
                    if (btn && kind === 'cat') {
                      window._dtState.cat = window.eliNormalizeSearch(val);
                      document.querySelectorAll('#dash-teacher-cat-bar .eli-filter-pill').forEach(b => b.classList.remove('is-active'));
                      btn.classList.add('is-active');
                    } else if (btn && kind === 'grp') {
                      window._dtState.grp = window.eliNormalizeSearch(val);
                      document.querySelectorAll('#dash-teacher-grp-bar .eli-filter-pill').forEach(b => b.classList.remove('is-active'));
                      btn.classList.add('is-active');
                    }
                    const searchInp = document.getElementById('dash-teacher-search');
                    const clearBtn = document.getElementById('dash-teacher-search-clear');
                    const rawQ = searchInp ? searchInp.value : '';
                    if (clearBtn) clearBtn.style.display = rawQ.trim() ? 'inline-block' : 'none';

                    let visibleCnt = 0;
                    document.querySelectorAll('#dash-teachers-main-table tbody tr.dash-teacher-row').forEach(r => {
                      const rcList = String(r.dataset.dtCat || '').split(',').map(s => window.eliNormalizeSearch(s));
                      const rgList = String(r.dataset.dtGrp || '').split(',').map(s => window.eliNormalizeSearch(s));
                      const okC = (window._dtState.cat === 'all' || rcList.some(c => c.includes(window._dtState.cat)));
                      const okG = (window._dtState.grp === 'all' || rgList.includes(window._dtState.grp));
                      const okQ = window.eliMatchTeacherRow(r, rawQ);
                      const show = (okC && okG && okQ);
                      r.style.display = show ? '' : 'none';
                      const editDrawer = document.getElementById('dash-edit-teacher-drawer-' + (r.dataset.dtId || ''));
                      if (!show && editDrawer) editDrawer.hidden = true;
                      if (show) visibleCnt++;
                    });
                    const bdg = document.getElementById('dash-teachers-count-badge');
                    if (bdg) bdg.textContent = visibleCnt + (visibleCnt === 1 ? ' Teacher' : ' Teachers');
                    const numEl = document.getElementById('dash-teachers-count-num');
                    if (numEl) numEl.textContent = visibleCnt;
                  };

                  window.exportMainDashboardTeachersCsv = function() {
                    const csvRows = [['Registration Date', 'Teacher Name & Username', 'Phone & Email', 'Categories Taught', 'Groups Taught', 'Telegram & Hub', 'Status']];
                    document.querySelectorAll('#dash-teachers-main-table tbody tr.dash-teacher-row').forEach(r => {
                      if (r.style.display === 'none') return;
                      const tds = r.querySelectorAll('td');
                      if (tds.length >= 7) {
                        const rowVals = [
                          tds[0].innerText.trim(),
                          tds[1].innerText.replace(/\s+/g, ' ').trim(),
                          tds[2].innerText.replace(/\s+/g, ' ').trim(),
                          tds[3].innerText.replace(/\s+/g, ' ').trim(),
                          tds[4].innerText.replace(/\s+/g, ' ').trim(),
                          tds[5].innerText.replace(/\s+/g, ' ').trim(),
                          tds[6].innerText.replace(/\s+/g, ' ').trim()
                        ].map(v => '"' + String(v).replace(/"/g, '""') + '"');
                        csvRows.push(rowVals);
                      }
                    });
                    const BOM = String.fromCharCode(0xFEFF);
                    const csvContent = BOM + csvRows.map(e => e.join(',')).join('\r\n');
                    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
                    const url = URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = 'eli_teachers_table.csv';
                    document.body.appendChild(a);
                    a.click();
                    a.remove();
                    URL.revokeObjectURL(url);
                  };
                </script>
                {% if all_teachers %}
                <div class="results-table-wrap">
                    <table class="results-table" id="dash-teachers-main-table" style="min-width:960px">
                        <thead>
                            <tr>
                                <th>Date</th>
                                <th>Teacher &amp; Username</th>
                                <th>Phone &amp; Email</th>
                                <th>Categories Taught</th>
                                <th>Groups Taught</th>
                                <th>Telegram &amp; Student Hub QR</th>
                                <th>Status</th>
                                <th>Chat / Edit / Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for t in all_teachers %}
                            <tr class="dash-teacher-row"
                                data-dt-id="{{ t.id }}"
                                data-dt-phone="{{ t.phone or '' }}"
                                data-dt-cat="{{ (t.categories_taught or t.specialization or 'Adults')|lower }}"
                                data-dt-grp="{{ (t.groups_taught or 'Group 01')|lower }}"
                                data-dt-search="{{ (t.full_name ~ ' ' ~ t.username ~ ' ' ~ (t.phone or '') ~ ' ' ~ (t.email or '') ~ ' ' ~ (t.categories_taught or '') ~ ' ' ~ (t.groups_taught or '') ~ ' ' ~ (t.telegram_handle or '') ~ ' ' ~ (t.custom_permissions_note or ''))|lower }}">
                                <td class="result-date">{{ t.created_at[:16] }}</td>
                                <td class="result-name">
                                    <strong>{{ t.full_name }}</strong><br>
                                    <small style="color:var(--purple);font-weight:750">@{{ t.username }}</small>
                                    {% if t.custom_permissions_note %}<br><small class="muted">{{ t.custom_permissions_note }}</small>{% endif %}
                                </td>
                                <td>
                                    <div>{{ t.phone or '—' }}</div>
                                    {% if t.email %}<small class="muted">{{ t.email }}</small>{% endif %}
                                </td>
                                <td>
                                    {% for c_part in (t.categories_taught or t.specialization or 'Adults').split(',') %}
                                      <span class="pill" style="margin:2px;font-size:11.5px">{{ c_part.strip() }}</span>
                                    {% endfor %}
                                </td>
                                <td>
                                    {% for g_part in (t.groups_taught or 'Group 01').split(',') %}
                                      <span class="pill" style="margin:2px;background:#28104f;color:#ffde00;font-size:11.5px;font-weight:900">👥 {{ g_part.strip() }}</span>
                                    {% endfor %}
                                </td>
                                <td>
                                    <div style="display:flex;flex-direction:column;gap:5px;align-items:flex-start">
                                        {% if t.telegram_handle %}
                                          {% set th_clean = t.telegram_handle.strip() %}
                                          {% set th_url = th_clean if th_clean.startswith('http') else 'https://t.me/' ~ th_clean.lstrip('@') %}
                                          <a href="{{ th_url }}" target="_blank" rel="noopener" class="pill" style="background:#0088cc;color:#fff;text-decoration:none;font-size:11.5px">✈️ {{ t.telegram_handle }} ↗</a>
                                        {% else %}
                                          <span class="muted">No Telegram set</span>
                                        {% endif %}
                                        <a href="{{ url_for('public_teacher_profile', username=t.username) }}" target="_blank" style="font-size:11.5px;font-weight:850;color:var(--purple);text-decoration:none">🌐 Student Hub &amp; QR Page ↗</a>
                                    </div>
                                </td>
                                <td>
                                    {% if t.active %}
                                      <span class="pill" style="background:#e9f8ef;color:#176b3a">Active</span>
                                    {% else %}
                                      <span class="pill" style="background:#fff0f2;color:#a20a3b">Suspended</span>
                                    {% endif %}
                                </td>
                                <td>
                                    <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
                                        <a class="btn btn-purple" href="{{ url_for('admin_teachers', chat_teacher_id=t.id) }}#admin-teacher-chat-box" style="padding:7px 11px;min-height:34px;font-size:12px;box-shadow:none">
                                            💬 Chat
                                            {% if t.unread_teacher_msgs %}<span style="margin-left:5px;padding:2px 7px;border-radius:99px;background:#ffde00;color:#28104f;font-weight:900">{{ t.unread_teacher_msgs }}</span>{% endif %}
                                        </a>
                                        <button type="button" class="btn btn-yellow" style="padding:7px 11px;min-height:34px;font-size:12px;color:#28104f;box-shadow:none" onclick="const er=document.getElementById('dash-edit-teacher-drawer-{{ t.id }}'); er.hidden=!er.hidden;">
                                            ✏️ Edit / Permissions
                                        </button>
                                        <form method="post" action="{{ url_for('admin_teachers') }}" style="margin:0" data-confirm-title="Delete this teacher?" data-confirm-message="Teacher {{ t.full_name }} will be permanently removed from the table.">
                                            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                            <input type="hidden" name="action" value="delete_teacher">
                                            <input type="hidden" name="teacher_id" value="{{ t.id }}">
                                            <input type="hidden" name="return_to" value="dashboard">
                                            <button class="btn delete-btn" type="submit" style="padding:7px 10px;min-height:34px;font-size:12px">Delete</button>
                                        </form>
                                    </div>
                                </td>
                            </tr>
                            <!-- Inline Expandable Teacher Edit & Permissions Drawer right inside Main Dashboard -->
                            <tr id="dash-edit-teacher-drawer-{{ t.id }}" hidden style="background:#faf6ff">
                                <td colspan="8" style="padding:18px 22px;border-bottom:2px solid #d8c4f2">
                                    <form method="post" action="{{ url_for('admin_teachers') }}" style="margin:0">
                                        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                        <input type="hidden" name="action" value="update_teacher">
                                        <input type="hidden" name="teacher_id" value="{{ t.id }}">
                                        <input type="hidden" name="return_to" value="dashboard">
                                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
                                            <strong style="color:#28104f;font-size:15px">✏️ Edit Teacher Details &amp; Permissions — {{ t.full_name }} (@{{ t.username }})</strong>
                                            <button type="button" class="btn" style="padding:5px 10px;min-height:30px;font-size:11.5px;background:#eee5f8;color:#47257A" onclick="document.getElementById('dash-edit-teacher-drawer-{{ t.id }}').hidden=true">✕ Close</button>
                                        </div>
                                        <div class="grid" style="grid-template-columns:repeat(4,minmax(0,1fr));gap:10px">
                                            <div class="field" style="margin:0"><label>Full Name</label><input type="text" name="full_name" value="{{ t.full_name }}" required></div>
                                            <div class="field" style="margin:0"><label>Categories Taught</label><input type="text" name="categories_taught" value="{{ t.categories_taught or 'Adults' }}"></div>
                                            <div class="field" style="margin:0"><label>Groups Taught</label><input type="text" name="groups_taught" value="{{ t.groups_taught or 'Group 01' }}"></div>
                                            <div class="field" style="margin:0"><label>Telegram Handle / Link</label><input type="text" name="telegram_handle" value="{{ t.telegram_handle or '' }}"></div>
                                            <div class="field" style="margin:0"><label>Student Telegram Group Link</label><input type="text" name="telegram_group_url" value="{{ t.telegram_group_url or '' }}"></div>
                                            <div class="field" style="margin:0"><label>Phone</label><input type="text" name="phone" value="{{ t.phone }}"></div>
                                            <div class="field" style="margin:0"><label>Email</label><input type="email" name="email" value="{{ t.email }}"></div>
                                            <div class="field" style="margin:0"><label>Status</label><select name="active"><option value="1" {% if t.active %}selected{% endif %}>Active</option><option value="0" {% if not t.active %}selected{% endif %}>Suspended</option></select></div>
                                            <div class="field" style="grid-column:span 3;margin:0"><label>Admin Note / Custom Role</label><input type="text" name="custom_permissions_note" value="{{ t.custom_permissions_note }}"></div>
                                            <div class="field" style="margin:0"><label>New Password (optional)</label><input type="password" name="new_password" placeholder="Leave blank to keep"></div>
                                        </div>
                                        <div style="display:flex;gap:14px;flex-wrap:wrap;margin:12px 0">
                                            <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="perm_view_groups" value="1" {% if t.perm_view_groups %}checked{% endif %}> View Groups</label>
                                            <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="perm_view_students" value="1" {% if t.perm_view_students %}checked{% endif %}> View Students</label>
                                            <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="perm_manage_meet" value="1" {% if t.perm_manage_meet %}checked{% endif %}> Manage Meet Links</label>
                                            <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="perm_chat_students" value="1" {% if t.perm_chat_students %}checked{% endif %}> Chat with Students</label>
                                            <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="perm_manage_lessons" value="1" {% if t.perm_manage_lessons %}checked{% endif %}> View Online Courses</label>
                                            <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="perm_view_tests" value="1" {% if t.perm_view_tests %}checked{% endif %}> View Placement Tests</label>
                                        </div>
                                        <button type="submit" class="btn btn-yellow" style="padding:8px 16px;min-height:36px;font-size:12.5px;color:#28104f">Save Teacher Details &amp; Permissions ✓</button>
                                    </form>
                                </td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                </div>
                {% else %}
                <p class="muted" style="margin:0">No teachers registered yet. Click <strong>"➕ Add Teacher Manually"</strong> above or share <code>/teacher</code> with your instructors.</p>
                {% endif %}
            </div>
                    </div>
            <script>
            (() => {
              const wrap = document.getElementById('admin-teachers-table-collapsible');
              const btn = document.getElementById('toggle-teachers-table-visibility-btn');
              if (!wrap || !btn) return;
              const applyState = (hidden) => {
                wrap.hidden = hidden;
                const isAr = document.documentElement.getAttribute('lang') === 'ar';
                if (hidden) {
                  btn.textContent = isAr ? '👁️ إظهار جدول الأساتذة' : '👁️ Show Teachers Table';
                  btn.style.background = '#28104f';
                  btn.style.color = '#ffde00';
                } else {
                  btn.textContent = isAr ? '🙈 إخفاء جدول الأساتذة' : '👁️ Hide Teachers Table';
                  btn.style.background = '#f3ebfc';
                  btn.style.color = '#47257A';
                }
              };
              try {
                if (localStorage.getItem('eli_hide_teachers_table') === '1') applyState(true);
              } catch (e) {}
              window.eliToggleTeachersTableVisibility = () => {
                const nextHidden = !wrap.hidden;
                applyState(nextHidden);
                try { localStorage.setItem('eli_hide_teachers_table', nextHidden ? '1' : '0'); } catch (e) {}
              };
            })();
            </script>
        </section>

        <!-- WAITING LIST SECTION FOR FULL GROUPS -->
        
        <!-- REGISTERED USER ACCOUNTS & ACTIVITY CONTROL CENTER -->
        <section class="card admin-results-card" style="margin-top:24px" id="admin-registered-accounts">
            <div class="results-section-heading" style="flex-wrap:wrap;gap:14px">
                <div>
                    <div class="kicker">🔐 FULL ACCOUNT &amp; SESSION CONTROL</div>
                    <h2>Registered User Accounts &amp; Activity Control ({{ all_registered_accounts|length }})</h2>
                    <p class="muted" style="margin:0">Monitor every created account on the website, see when each user logged in or was last active, inspect their personal dashboard, or suspend/close any account.</p>
                </div>
                <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                    <span class="pill" style="background:#e9f8ef;color:#176b3a;font-size:12.5px">🟢 Active Accounts: <strong>{{ active_accounts_count }}</strong></span>
                    <span class="pill" style="background:#fff0f2;color:#a20a3b;font-size:12.5px">🔴 Suspended / Closed: <strong>{{ suspended_accounts_count }}</strong></span>
                </div>
            </div>

            <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:14px 0">
                <input type="search" id="eli-accounts-search-input" placeholder="Search accounts by name, username, email, phone..." style="flex:1;min-width:220px;padding:10px 14px;border-radius:12px;border:1.5px solid #dfd0f2" oninput="window.eliFilterAccountsTable && window.eliFilterAccountsTable()">
                <select id="eli-accounts-status-filter" style="min-height:42px;padding:8px 14px;border-radius:12px;border:1.5px solid #dfd0f2;font-weight:800;color:#28104f" onchange="window.eliFilterAccountsTable && window.eliFilterAccountsTable()">
                    <option value="all">All Accounts ({{ all_registered_accounts|length }})</option>
                    <option value="active">🟢 Active Only ({{ active_accounts_count }})</option>
                    <option value="suspended">🔴 Suspended / Closed ({{ suspended_accounts_count }})</option>
                </select>
            </div>

            <div class="results-table-wrap">
                <table class="results-table" id="eli-registered-accounts-table">
                    <thead>
                        <tr>
                            <th>Status</th>
                            <th>Account Holder</th>
                            <th>Username &amp; Contact</th>
                            <th>Courses</th>
                            <th>Account Created</th>
                            <th>Last Website / Account Login</th>
                            <th>Full Admin Controls</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for acct in all_registered_accounts %}
                        {% set is_act = (acct.is_active_acct == 1) %}
                        <tr class="eli-acct-row" data-acct-status="{{ 'active' if is_act else 'suspended' }}" data-acct-search="{{ (acct.full_name ~ ' ' ~ acct.username ~ ' ' ~ acct.email ~ ' ' ~ acct.contact_email ~ ' ' ~ acct.phone)|lower }}">
                            <td style="white-space:nowrap">
                                {% if is_act %}
                                  <span class="pill" style="background:#e9f8ef;color:#176b3a;font-weight:900;white-space:nowrap">🟢 ACTIVE</span>
                                {% else %}
                                  <span class="pill" style="background:#fff0f2;color:#a20a3b;font-weight:900;white-space:nowrap">🔴 SUSPENDED</span>
                                {% endif %}
                            </td>
                            <td style="white-space:nowrap">
                                <strong>{{ acct.full_name }}</strong>
                                <div style="font-size:11.5px;color:var(--muted)">ID #{{ acct.id }}{% if acct.category %} · {{ acct.category|title }}{% endif %}</div>
                            </td>
                            <td>
                                <div><code style="font-weight:800;color:#47257A">@{{ acct.username or acct.email }}</code></div>
                                <small class="muted">{{ acct.contact_email or acct.email }}{% if acct.phone %} · {{ acct.phone }}{% endif %}</small>
                            </td>
                            <td style="white-space:nowrap">
                                <span class="pill" style="font-size:11.5px;white-space:nowrap">💻 {{ acct.online_courses_cnt }} Online · 🏫 {{ acct.bookings_cnt }} Class</span>
                            </td>
                            <td style="white-space:nowrap"><small>{{ acct.created_at or '—' }}</small></td>
                            <td>
                                {% if acct.last_login_at or acct.last_seen_at %}
                                  <div style="font-size:12px;font-weight:800;color:#28104f">🔑 Login: {{ acct.last_login_at or acct.last_seen_at }}</div>
                                  {% if acct.last_seen_at %}<small class="muted">👁️ Last Seen: {{ acct.last_seen_at }} ({{ acct.login_count or 1 }})</small>{% endif %}
                                {% else %}
                                  <small class="muted">Registered (no login yet)</small>
                                {% endif %}
                            </td>
                            <td style="white-space:nowrap">
                                <div style="display:flex;gap:8px;align-items:center;flex-wrap:nowrap">
                                    <a class="btn btn-purple" href="{{ url_for('admin_manage_student_account', account_id=acct.id) }}" style="padding:7px 14px;min-height:34px;font-size:12.5px;box-shadow:none;white-space:nowrap">⚙️ Manage Account →</a>
                                    <form method="post" action="{{ url_for('admin_delete_student_account', account_id=acct.id) }}" style="margin:0" data-confirm-title="Permanently delete this user account?" data-confirm-message="Delete account '{{ acct.full_name }}' (@{{ acct.username or acct.email }}) permanently from the database?">
                                        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                        <button type="submit" class="btn delete-btn" style="padding:7px 11px;min-height:34px;font-size:12.5px">🗑️</button>
                                    </form>
                                </div>
                            </td>
                        </tr>
                        {% else %}
                        <tr><td colspan="7" style="text-align:center;padding:24px" class="muted">No user accounts created yet.</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
            <script>
            window.eliFilterAccountsTable = function() {
              const q = (document.getElementById('eli-accounts-search-input')?.value || '').trim().toLowerCase();
              const st = document.getElementById('eli-accounts-status-filter')?.value || 'all';
              document.querySelectorAll('#eli-registered-accounts-table tbody tr.eli-acct-row').forEach(tr => {
                const matchText = !q || (tr.dataset.acctSearch || '').includes(q);
                const matchStatus = (st === 'all') || (tr.dataset.acctStatus === st);
                tr.style.display = (matchText && matchStatus) ? '' : 'none';
              });
            };
            </script>
        </section>

        <section class="card admin-results-card" style="margin-top:24px" id="admin-waiting-list">
            <div class="results-section-heading" style="flex-wrap:wrap;gap:14px">
                <div>
                    <div class="kicker">⏳ PRIORITY GROUP WAITING LIST</div>
                    <h2>Group Waiting List (When Max Seats Are Reached)</h2>
                    <p class="muted" style="margin:0">When a seat becomes available in a Group, a notification appears in your Notifications Center. Click <strong>"✉️ Send Seat Available Email"</strong> next to the waiting student to email them the direct website registration link (plus ELI Biskra address &amp; phone numbers) — once clicked, the student is automatically removed from the Waiting List!</p>
                </div>
                <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                    <button type="button" class="btn btn-yellow" id="toggle-add-waitlist-drawer-btn" onclick="const d=document.getElementById('admin-manual-add-waitlist-drawer'); d.hidden=!d.hidden; this.textContent = d.hidden ? '➕ Add to Waiting List Manually' : '▲ Close Waiting List Form';" style="padding:9px 15px;min-height:38px;font-size:13px;color:#28104f;box-shadow:0 6px 16px rgba(255,222,0,.28)">➕ Add to Waiting List Manually</button>
                    <span class="results-count" id="waiting-list-count-badge">{{ waiting_list_entries|length }} Waiting Student{{ 's' if waiting_list_entries|length != 1 else '' }}</span>
                </div>
            </div>

            <!-- MANUAL ADD TO WAITING LIST DRAWER (100% ENGLISH + STEP-BY-STEP FILTERS FOR IN-CLASS/LIVE, GROUP/VIP, CATEGORY, LEVEL & GROUP #) -->
            <div id="admin-manual-add-waitlist-drawer" hidden style="margin-bottom:20px;padding:22px 24px;border-radius:18px;background:linear-gradient(145deg,#faf6ff 0%,#fffdf2 100%);border:2px solid #d8c4f2">
                <h3 style="margin:0 0 6px;color:#28104f">➕ Add a Student to the Waiting List Manually</h3>
                <p class="muted" style="margin:0 0 16px;font-size:13px">Select the Study Format (<strong>In-Class</strong> or <strong>Live</strong> — Online is always available), Class Style (<strong>Group</strong> or <strong>VIP 1-to-1</strong>), Age Category, Level (<strong>A0–C1</strong>), and Group #.</p>
                <form method="post" action="{{ url_for('admin_waitlist_add_manual') }}">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <div class="grid" style="grid-template-columns:repeat(4,minmax(0,1fr));gap:12px">
                        <div class="field" style="margin:0">
                            <label>First Name *</label>
                            <input type="text" name="first_name" required maxlength="60" placeholder="Enter first name">
                        </div>
                        <div class="field" style="margin:0">
                            <label>Last Name *</label>
                            <input type="text" name="last_name" required maxlength="60" placeholder="Enter last name">
                        </div>
                        <div class="field" style="margin:0">
                            <label>Phone Number *</label>
                            <input type="tel" name="phone" required maxlength="40" placeholder="06 59 72 08 21">
                        </div>
                        <div class="field" style="margin:0">
                            <label>Email Address *</label>
                            <input type="email" name="email" required maxlength="160" placeholder="student@gmail.com">
                        </div>

                        <!-- Structured Filters: Format (In-Class / Live only), Style (Group / VIP), Category, Level -->
                        <div class="field" style="margin:0">
                            <label>1. Study Format *</label>
                            <select name="course_type" id="wl-manual-format" required>
                                <option value="in-class">🏫 In-Class (Biskra Campus)</option>
                                <option value="live">🎥 Live Online (Google Meet)</option>
                            </select>
                        </div>
                        <div class="field" style="margin:0">
                            <label>2. Class Style (Group / VIP 1-to-1) *</label>
                            <select name="schedule_kind" id="wl-manual-kind" required>
                                <option value="group">👥 Group Class</option>
                                <option value="individual">👤 VIP 1-to-1 (Individual)</option>
                            </select>
                        </div>
                        <div class="field" style="margin:0">
                            <label>3. Age Category *</label>
                            <select name="category" id="wl-manual-category" required>
                                {% for cat_k, cat_v in categories.items() %}
                                <option value="{{ cat_k }}">{{ cat_v.name }} ({{ cat_v.age }})</option>
                                {% endfor %}
                            </select>
                        </div>
                        <div class="field" style="margin:0">
                            <label>4. English Level (A0–C1) *</label>
                            <select name="level" id="wl-manual-level" required>
                                {% for lv in ['A0', 'A1', 'A2', 'B1', 'B2', 'C1'] %}
                                <option value="{{ lv }}">Level {{ lv }}</option>
                                {% endfor %}
                            </select>
                        </div>

                        <div class="field" style="grid-column:1/-1;margin:0">
                            <label>5. Requested Group &amp; Schedule Time Slot *</label>
                            <select name="schedule_id" id="wl-manual-schedule" required>
                                {% for sc in schedules_list if sc.course_type|lower in ('in-class', 'live') %}
                                <option value="{{ sc.id }}"
                                        data-wl-type="{{ sc.course_type|lower }}"
                                        data-wl-kind="{{ (sc.schedule_kind or 'group')|lower }}"
                                        data-wl-cat="{{ sc.category|lower }}"
                                        data-wl-lvl="{{ sc.level|upper }}">
                                    [{{ 'In-Class' if sc.course_type|lower == 'in-class' else 'Live' }} · {{ 'VIP 1-to-1' if (sc.schedule_kind or 'group')|lower == 'individual' else ('Group ' ~ ('%02d'|format(sc.group_number or 1))) }} · {{ categories[sc.category].name if sc.category in categories else sc.category|title }} · Level {{ sc.level }}] {{ sc.schedule_label }} ({{ sc.days }} · {{ sc.start_time }}) [{{ sc.booked_count }}/{{ sc.capacity }} seats]
                                </option>
                                {% endfor %}
                            </select>
                        </div>
                    </div>
                    <div style="display:flex;gap:10px;margin-top:14px">
                        <button type="submit" class="btn btn-yellow" style="color:#28104f">Save &amp; Add to Waiting List ✓</button>
                        <button type="button" class="btn" onclick="document.getElementById('admin-manual-add-waitlist-drawer').hidden=true; document.getElementById('toggle-add-waitlist-drawer-btn').textContent='➕ Add to Waiting List Manually';">Cancel</button>
                    </div>
                </form>
            </div>
            <script>
              (() => {
                const wlFmt = document.getElementById('wl-manual-format');
                const wlKind = document.getElementById('wl-manual-kind');
                const wlCat = document.getElementById('wl-manual-category');
                const wlLvl = document.getElementById('wl-manual-level');
                const wlSched = document.getElementById('wl-manual-schedule');
                if (!wlFmt || !wlSched) return;

                function syncWaitlistSchedules() {
                  const fmt = (wlFmt.value || 'in-class').toLowerCase();
                  const kind = (wlKind.value || 'group').toLowerCase();
                  const cat = (wlCat.value || 'adults').toLowerCase();
                  const lvl = (wlLvl.value || 'A0').toUpperCase();

                  let exactMatch = null;
                  let fallbackCatLvl = null;
                  let fallbackFmt = null;

                  Array.from(wlSched.options).forEach(opt => {
                    const oType = opt.dataset.wlType || '';
                    const oKind = opt.dataset.wlKind || 'group';
                    const oCat = opt.dataset.wlCat || '';
                    const oLvl = opt.dataset.wlLvl || '';

                    const isExact = (oType === fmt && oKind === kind && oCat === cat && oLvl === lvl);
                    const isCatLvl = (oType === fmt && oCat === cat && oLvl === lvl);
                    const isFmt = (oType === fmt && oCat === cat);

                    opt.hidden = !isExact;
                    if (isExact && !exactMatch) exactMatch = opt;
                    if (isCatLvl && !fallbackCatLvl) fallbackCatLvl = opt;
                    if (isFmt && !fallbackFmt) fallbackFmt = opt;
                  });

                  if (exactMatch) {
                    wlSched.value = exactMatch.value;
                  } else if (fallbackCatLvl) {
                    Array.from(wlSched.options).forEach(opt => {
                      opt.hidden = !(opt.dataset.wlType === fmt && opt.dataset.wlCat === cat && opt.dataset.wlLvl === lvl);
                    });
                    wlSched.value = fallbackCatLvl.value;
                  } else if (fallbackFmt) {
                    Array.from(wlSched.options).forEach(opt => {
                      opt.hidden = !(opt.dataset.wlType === fmt && opt.dataset.wlCat === cat);
                    });
                    wlSched.value = fallbackFmt.value;
                  } else {
                    Array.from(wlSched.options).forEach(opt => { opt.hidden = false; });
                  }
                }

                wlFmt.addEventListener('change', syncWaitlistSchedules);
                wlKind.addEventListener('change', syncWaitlistSchedules);
                wlCat.addEventListener('change', syncWaitlistSchedules);
                wlLvl.addEventListener('change', syncWaitlistSchedules);
                syncWaitlistSchedules();
              })();
            </script>

            {% if waiting_list_entries %}
            <div class="results-table-wrap" id="waiting-list-table-wrap">
                <table class="results-table" style="min-width:900px">
                    <thead>
                        <tr>
                            <th>Date</th>
                            <th>Student (First &amp; Last Name)</th>
                            <th>Phone &amp; Email</th>
                            <th>Requested Group &amp; Schedule</th>
                            <th>Group Seats Status</th>
                            <th>Send Seat-Available Email / Delete</th>
                        </tr>
                    </thead>
                    <tbody id="waiting-list-tbody">
                        {% for w in waiting_list_entries %}
                        {% set seats_left = (w.capacity or 1) - (w.booked_count or 0) %}
                        <tr class="eli-waitlist-row">
                            <td class="result-date">{{ w.created_at }}</td>
                            <td class="result-name">
                                <strong>{{ w.full_name }}</strong>
                                {% if w.first_name or w.last_name %}
                                  <br><small class="muted">First: {{ w.first_name }} · Last: {{ w.last_name }}</small>
                                {% endif %}
                            </td>
                            <td>
                                <a class="contact-link" href="tel:{{ w.phone }}">{{ w.phone }}</a><br>
                                <a class="contact-link" href="mailto:{{ w.email }}" style="font-size:12px">✉️ {{ w.email }}</a>
                            </td>
                            <td>
                                <span class="pill" style="background:#28104f;color:#ffde00;font-weight:900;margin-bottom:4px">👥 Group {{ "%02d"|format(w.group_number or 1) }}</span>
                                <span class="pill">{{ categories[w.category].name if w.category in categories else w.category|title }} · {{ w.level }}</span><br>
                                <strong>{{ w.schedule_label }}</strong><br>
                                <small class="muted">📅 {{ w.days }} · ⏰ {{ w.start_time }}{% if w.end_time %}–{{ w.end_time }}{% endif %}</small>
                            </td>
                            <td>
                                {% if seats_left > 0 %}
                                  <span class="pill" style="background:#e9f8ef;color:#176b3a">🟢 {{ seats_left }} Seat{{ 's' if seats_left != 1 else '' }} Open ({{ w.booked_count }}/{{ w.capacity }})</span>
                                {% else %}
                                  <span class="pill" style="background:#fff0f2;color:#a20a3b">🔴 Full ({{ w.booked_count }}/{{ w.capacity }} seats)</span>
                                {% endif %}
                            </td>
                            <td>
                                <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
                                    <form method="post" action="{{ url_for('admin_waitlist_enroll_notify') }}" class="eli-waitlist-send-form" style="margin:0">
                                        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                        <input type="hidden" name="waitlist_id" value="{{ w.id }}">
                                        <button class="btn btn-yellow" type="submit" style="padding:8px 14px;min-height:36px;font-size:12.5px;color:#28104f;box-shadow:none" title="Send automatic email telling {{ w.full_name }} a seat is available with the direct website registration link and ELI Biskra address/phone, then remove from Waiting List">
                                            ✉️ Send Seat Available Email
                                        </button>
                                    </form>
                                    <form class="delete-form" method="post" action="{{ url_for('delete_waiting_list_entry', wl_id=w.id) }}" data-confirm-title="Delete from Waiting List?" data-confirm-message="This student ({{ w.full_name }}) will be permanently deleted from the Waiting List.">
                                        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                        <button class="btn delete-btn" type="submit" style="padding:7px 11px;min-height:36px;font-size:12px">🗑 Delete</button>
                                    </form>
                                </div>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
            {% else %}
            <p class="muted" id="waiting-list-empty-msg" style="margin:0">No students on the Waiting List right now. Click <strong>"➕ Add to Waiting List Manually"</strong> above or wait for students to join when a Group reaches max seats.</p>
            {% endif %}
        </section>
        <script>
          (() => {
            document.querySelectorAll('.eli-waitlist-send-form').forEach(form => {
              form.addEventListener('submit', async (ev) => {
                ev.preventDefault();
                const row = form.closest('tr');
                const btn = form.querySelector('button[type="submit"]');
                if (btn) {
                  btn.disabled = true;
                  btn.textContent = '✉️ Sending Email...';
                }
                if (row) {
                  row.style.transition = 'opacity 0.38s cubic-bezier(0.22, 1, 0.36, 1), transform 0.38s cubic-bezier(0.22, 1, 0.36, 1)';
                  row.style.opacity = '0.35';
                }
                try {
                  const res = await fetch(form.action, {
                    method: 'POST',
                    body: new FormData(form),
                    headers: { 'X-Requested-With': 'XMLHttpRequest' },
                    credentials: 'same-origin'
                  });
                  if (res.ok) {
                    const data = await res.json();
                    if (row) {
                      row.style.opacity = '0';
                      row.style.transform = 'translateX(24px) scale(0.96)';
                      setTimeout(() => {
                        row.remove();
                        const remaining = document.querySelectorAll('#waiting-list-tbody tr.eli-waitlist-row').length;
                        const badge = document.getElementById('waiting-list-count-badge');
                        if (badge) badge.textContent = remaining + ' Waiting Student' + (remaining === 1 ? '' : 's');
                      }, 360);
                    }
                    if (window.eliShowSmoothAdminToast) {
                      window.eliShowSmoothAdminToast(`✉️ Email sent to ${data.student_name || 'student'} & removed from Waiting List!`);
                    }
                    return;
                  }
                } catch (e) {}
                form.submit();
              });
            });
          })();
        </script>

        <section class="card admin-results-card" style="margin-top:24px" id="admin-world-subscribers">
            <div class="results-section-heading">
                <div>
                    <div class="kicker">✦ FOOTER PROGRAM SELECTION LEADS</div>
                    <h2>Footer Program Requests &amp; Student Inquiries</h2>
                    <p class="muted">Visitors and students who selected a program from the footer box (Adults, Teens, Kids, or custom options) to receive program guidance and schedule information.</p>
                </div>
                <span class="results-count">{{ world_subscribers|length }} Request{{ 's' if world_subscribers|length != 1 else '' }}</span>
            </div>
            {% if world_subscribers %}
            <div class="results-table-wrap">
                <table class="results-table" style="min-width:860px">
                    <thead>
                        <tr>
                            <th>Date</th>
                            <th>Full Name</th>
                            <th>Phone Number</th>
                            <th>Email Address</th>
                            <th>Selected Program</th>
                            <th>Action</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for sub in world_subscribers %}
                        {% set disp_phone = sub.phone_number if sub.phone_number else (sub.contact_value if sub.contact_value and '@' not in sub.contact_value else '') %}
                        {% set disp_email = sub.email_address if sub.email_address else (sub.contact_value if sub.contact_value and '@' in sub.contact_value else '') %}
                        <tr>
                            <td class="result-date">{{ sub.created_at }}</td>
                            <td class="result-name">{{ sub.full_name }}</td>
                            <td style="white-space:nowrap">{% if disp_phone %}<a class="contact-link" href="tel:{{ disp_phone }}">{{ disp_phone }}</a>{% else %}<span class="muted">—</span>{% endif %}</td>
                            <td style="white-space:nowrap">{% if disp_email %}<a class="contact-link" href="mailto:{{ disp_email }}">{{ disp_email }}</a>{% else %}<span class="muted">—</span>{% endif %}</td>
                            <td>
                                <span class="pill" style="background:#f3ebfc;color:#47257A;font-weight:850">{{ sub.interest_tag }}</span>
                            </td>
                            <td>
                                <form class="delete-form" method="post" action="{{ url_for('delete_world_subscriber', sub_id=sub.id) }}" data-confirm-title="Delete this lead?" data-confirm-message="This offer lead will be removed from the dashboard.">
                                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                    <button class="btn delete-btn" type="submit" style="padding:7px 11px;min-height:34px;font-size:12px">Delete</button>
                                </form>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
            {% else %}
            <p class="muted">No program requests submitted yet. Submissions from the footer program selection box will appear here automatically.</p>
            {% endif %}
        </section>

        <section class="card admin-results-card" style="margin-top:24px" id="admin-student-reviews">
            <div class="results-section-heading" style="flex-wrap:wrap;gap:16px">
                <div>
                    <div class="kicker">STUDENT FEEDBACK, DISPLAY COUNT &amp; CUSTOM ORDERING</div>
                    <h2>Course Star Ratings &amp; Reviews</h2>
                    <p class="muted">Control how many comments appear on the Homepage (currently set to <strong>{{ homepage_reviews_limit }}</strong>), hide/show any comment, or arrange their exact order (1st, 2nd, 3rd, 4th, 5th...).</p>
                </div>
                <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap">
                    <form method="post" action="{{ url_for('update_homepage_reviews_limit') }}" style="margin:0;display:flex;align-items:center;gap:8px;padding:8px 14px;border-radius:14px;background:#faf6ff;border:1px solid #e4d6f5">
                        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                        <label for="homepage-reviews-limit-input" style="margin:0;font-size:12.5px;font-weight:850;color:var(--purple);white-space:nowrap">Comments on Homepage:</label>
                        <input id="homepage-reviews-limit-input" type="number" name="homepage_reviews_limit" min="1" max="30" value="{{ homepage_reviews_limit }}" style="width:70px;min-height:36px;padding:6px 10px;text-align:center;font-weight:850;border-radius:10px;border:1px solid #d4c2ec">
                        <button class="btn btn-yellow" type="submit" style="min-height:36px;padding:7px 14px;font-size:12.5px;box-shadow:none">Save Count ✓</button>
                    </form>
                    <span class="results-count">{{ student_reviews|length }} Review{{ 's' if student_reviews|length != 1 else '' }}</span>
                </div>
            </div>
            {% if student_reviews %}
            <div style="overflow-x:auto">
                <table>
                    <thead>
                        <tr><th>Order (#)</th><th>Date</th><th>Student Name</th><th>Program / Course</th><th>Rating</th><th>Comment</th><th>Status</th><th>Action</th></tr>
                    </thead>
                    <tbody>
                        {% for rev in student_reviews %}
                        <tr style="{{ 'opacity:0.62;background:#faf8fc' if not rev.approved else '' }}">
                            <td style="white-space:nowrap">
                                <div style="display:flex;align-items:center;gap:6px">
                                    <form method="post" action="{{ url_for('reorder_course_review', review_id=rev.id) }}" style="margin:0;display:inline-flex;align-items:center;gap:4px">
                                        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                        <input type="hidden" name="move" value="set">
                                        <input type="number" name="new_position" min="1" max="{{ student_reviews|length }}" value="{{ loop.index }}" title="Position {{ loop.index }} — change number and press Enter or ✓" style="width:54px;min-height:34px;padding:4px 6px;text-align:center;font-weight:850;border-radius:9px;border:1px solid #d8c8ee;font-size:13px">
                                        <button class="btn" type="submit" style="padding:6px 9px;min-height:34px;font-size:11.5px;background:#f2ebfb;color:#4d2a87;box-shadow:none" title="Set exact position">✓</button>
                                    </form>
                                    <div style="display:flex;flex-direction:column;gap:3px">
                                        <form method="post" action="{{ url_for('reorder_course_review', review_id=rev.id) }}" style="margin:0">
                                            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                            <input type="hidden" name="move" value="up">
                                            <button type="submit" {% if loop.first %}disabled{% endif %} style="border:1px solid #e2d5f3;background:#fff;color:#4d2a87;border-radius:6px;padding:1px 6px;font-size:10px;cursor:pointer;line-height:1.2" title="Move Up">▲</button>
                                        </form>
                                        <form method="post" action="{{ url_for('reorder_course_review', review_id=rev.id) }}" style="margin:0">
                                            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                            <input type="hidden" name="move" value="down">
                                            <button type="submit" {% if loop.last %}disabled{% endif %} style="border:1px solid #e2d5f3;background:#fff;color:#4d2a87;border-radius:6px;padding:1px 6px;font-size:10px;cursor:pointer;line-height:1.2" title="Move Down">▼</button>
                                        </form>
                                    </div>
                                </div>
                            </td>
                            <td class="result-date">{{ rev.created_at }}</td>
                            <td><strong>{{ rev.student_name }}</strong></td>
                            <td><span class="pill">{{ rev.course_label }}</span></td>
                            <td style="color:#d99000;font-weight:900;font-size:15px;white-space:nowrap">{{ '★' * rev.rating }}{{ '☆' * (5 - rev.rating) }} ({{ rev.rating }}/5)</td>
                            <td style="max-width:380px;white-space:normal;line-height:1.5">{{ rev.comment }}</td>
                            <td style="white-space:nowrap">
                                {% if rev.approved %}
                                    <span class="pill" style="background:#e9f8ef;color:#176b3a">Visible</span>
                                {% else %}
                                    <span class="pill" style="background:#f3eef9;color:#6e627d">Hidden</span>
                                {% endif %}
                            </td>
                            <td>
                                <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
                                    <form method="post" action="{{ url_for('toggle_review_visibility', review_id=rev.id) }}" style="margin:0">
                                        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                        <button class="btn" type="submit" style="padding:9px 12px;min-height:38px;font-size:12px;background:{{ '#e9f8ef' if rev.approved else '#f3eef9' }};color:{{ '#176b3a' if rev.approved else '#5d2d86' }};box-shadow:none" title="{{ 'Hide this comment from the website' if rev.approved else 'Show this comment on the website' }}">
                                            {{ 'Hide' if rev.approved else 'Show' }}
                                        </button>
                                    </form>
                                    <form class="delete-form" method="post" action="{{ url_for('delete_course_review', review_id=rev.id) }}" data-confirm-title="Delete this review?" data-confirm-message="This student rating and comment will be permanently removed from the website.">
                                        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                                        <button class="btn delete-btn" type="submit">Delete</button>
                                    </form>
                                </div>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
            {% else %}
            <p class="muted">No student reviews yet.</p>
            {% endif %}
        </section>

        <style>
          .eli-filter-pill{padding:8px 15px;border-radius:11px;border:1.5px solid #dfd0f2;background:#ffffff;color:#47257A;font:inherit;font-size:13px;font-weight:800;cursor:pointer;transition:all .16s ease}
          .eli-filter-pill:hover{background:#efe5fb;transform:translateY(-1px)}
          .eli-filter-pill.is-active{background:linear-gradient(135deg,#47257A,#6a3ab2);color:#ffffff!important;border-color:transparent;box-shadow:0 6px 16px rgba(71,37,122,.22)}
          .admin-results-hero{padding:34px;}.admin-hero-actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:22px;align-items:center}.admin-hero-actions form{margin:0}.admin-logout-btn{background:#ffffff18;border:1px solid #ffffff55;color:#fff}.admin-results-card{padding:26px}.results-section-heading{display:flex;align-items:center;justify-content:space-between;gap:18px;margin-bottom:22px}.results-section-heading h2{margin:5px 0}.results-count{background:#f4edff;color:var(--purple);font-weight:800;padding:10px 14px;border-radius:100px;white-space:nowrap}.results-table-wrap{overflow-x:auto;border:1px solid #eee8f7;border-radius:15px}.results-table{min-width:1020px;margin:0}.results-table th{padding:15px 13px;text-transform:uppercase;font-size:11px;letter-spacing:.6px;white-space:nowrap}.results-table td{padding:15px 13px;vertical-align:middle}.results-table tbody tr:hover{background:#fcfaff}.result-date{color:var(--muted);font-size:12px;white-space:nowrap}.result-name{font-weight:750;color:var(--purple-dark)}.category-chip{display:inline-block;background:#f5f0fb;color:#62458a;padding:6px 10px;border-radius:100px;font-size:12px;font-weight:700}.score-value{color:var(--purple);white-space:nowrap}.level-pill{white-space:nowrap}.delete-form{margin:0}.delete-btn{background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df;padding:9px 12px;min-height:38px;white-space:nowrap}.delete-btn:hover{background:#ffe0e6}.admin-empty-state{text-align:center;padding:42px 20px;background:#fcfaff;border:1px dashed #ded2ee;border-radius:18px}.empty-state-icon{font-size:35px;margin-bottom:8px}.admin-empty-state h3{margin:0 0 7px;color:var(--purple)}.admin-empty-state p{margin:0;color:var(--muted)}
          @media(max-width:650px){.admin-results-hero{padding:25px 18px}.admin-results-card{padding:17px}.results-section-heading{align-items:flex-start}.results-count{font-size:12px;padding:8px 10px}}
        </style>
        <script>
          (() => {
            let state = { sess: 'all', type: 'all', cat: 'all', lvl: 'all', grp: 'all', pay: 'all', pm: 'all', cert: 'all', groupTablesMode: false };
            try {
              const saved = JSON.parse(sessionStorage.getItem('eli_dashboard_filter_state') || 'null');
              if (saved && typeof saved === 'object') state = { ...state, ...saved };
            } catch (e) {}

            window.eliSaveDashboardFilterState = () => {
              try { sessionStorage.setItem('eli_dashboard_filter_state', JSON.stringify(state)); } catch (e) {}
            };

            const rows = document.querySelectorAll('#hierarchy-students-table tbody tr.eli-student-row');
            const groupCards = document.querySelectorAll('.eli-group-table-card');
            const countBadge = document.getElementById('student-table-active-count');
            const groupTierWrap = document.getElementById('tier-group-wrap');
            const inclassSessionWrap = document.getElementById('tier-inclass-session-wrap');
            const unifiedWrap = document.getElementById('unified-filtered-table-wrap');
            const separateGroupsWrap = document.getElementById('separate-group-tables-wrap');
            const toggleGroupsBtn = document.getElementById('toggle-group-tables-btn');
            const searchBox = document.getElementById('eli-admin-student-search');

            function applyHierarchyFilters() {
              if (groupTierWrap) {
                groupTierWrap.style.display = (state.type === 'online') ? 'none' : '';
              }
              if (inclassSessionWrap) {
                // Only In-Class has Sessions; hide the Session filter when viewing Live or Online!
                if (state.type === 'live' || state.type === 'online') {
                  inclassSessionWrap.style.display = 'none';
                } else {
                  inclassSessionWrap.style.display = '';
                }
              }

              const rawQ = (searchBox ? searchBox.value : '');
              const clearSearchBtn = document.getElementById('eli-admin-student-search-clear');
              if (clearSearchBtn) clearSearchBtn.style.display = rawQ.trim() ? 'inline-block' : 'none';

              let visibleCount = 0;
              rows.forEach(r => {
                const rowType = (r.dataset.sType || '').toLowerCase();
                const rowCat  = (r.dataset.sCat || '').toLowerCase();
                const rowLvl  = (r.dataset.sLvl || '').toUpperCase();
                const rowPay  = (r.dataset.sPay || 'unpaid').toLowerCase();
                const rowPm   = (r.dataset.sPm || 'in_person').toLowerCase();
                const rowCert = (r.dataset.sCert || 'no').toLowerCase();
                const okSess = (state.sess === 'all' || state.type === 'live' || state.type === 'online' || (rowType === 'in-class' && (r.dataset.sSess || '') === state.sess));
                const okType = (state.type === 'all' || rowType === state.type.toLowerCase());
                const okCat  = (state.cat === 'all'  || rowCat === state.cat.toLowerCase());
                const okLvl  = (state.lvl === 'all'  || rowLvl === state.lvl.toUpperCase());
                const okGrp  = (state.grp === 'all'  || String(r.dataset.sGrp) === String(state.grp));
                const okPay  = (!state.pay || state.pay === 'all' || rowPay === state.pay);
                const okPm   = (!state.pm || state.pm === 'all' || rowPm === state.pm);
                const okCert = (!state.cert || state.cert === 'all' || rowCert === state.cert);
                const okSearch = window.eliMatchStudentRow ? window.eliMatchStudentRow(r, rawQ) : true;
                const show = okSess && okType && okCat && okLvl && okGrp && okPay && okPm && okCert && okSearch;
                r.style.display = show ? '' : 'none';
                if (show) visibleCount++;
              });

              groupCards.forEach(card => {
                const okType = (state.type === 'all' || (card.dataset.gType || '').toLowerCase() === state.type.toLowerCase());
                const okCat  = (state.cat === 'all'  || (card.dataset.gCat || '').toLowerCase() === state.cat.toLowerCase());
                const okLvl  = (state.lvl === 'all'  || (card.dataset.gLvl || '').toUpperCase() === state.lvl.toUpperCase());
                const okGrp  = (state.grp === 'all'  || String(card.dataset.gNum) === String(state.grp));
                const cardHay = (card.textContent || '');
                const okSearch = window.eliSmartRowMatch ? window.eliSmartRowMatch(cardHay, rawQ) : (!rawQ.trim() || cardHay.toLowerCase().includes(rawQ.trim().toLowerCase()));
                card.style.display = (okType && okCat && okLvl && okGrp && okSearch) ? '' : 'none';
              });

              if (countBadge) countBadge.textContent = visibleCount + (visibleCount === 1 ? ' student' : ' students');

              if (unifiedWrap && separateGroupsWrap && toggleGroupsBtn) {
                if (state.groupTablesMode && state.type !== 'online') {
                  unifiedWrap.hidden = true;
                  unifiedWrap.style.display = 'none';
                  separateGroupsWrap.hidden = false;
                  separateGroupsWrap.style.display = 'grid';
                  toggleGroupsBtn.textContent = '📊 Back to Unified Table View';
                } else {
                  unifiedWrap.hidden = false;
                  unifiedWrap.style.display = '';
                  separateGroupsWrap.hidden = true;
                  separateGroupsWrap.style.display = 'none';
                  toggleGroupsBtn.textContent = '📋 View Separate Group Tables';
                }
              }
              window.eliSaveDashboardFilterState();
            }

            window.eliRefreshAdminCounts = applyHierarchyFilters;

            function bindBar(barId, attrName, stateKey) {
              const bar = document.getElementById(barId);
              if (!bar) return;
              bar.querySelectorAll('.eli-filter-pill').forEach(btn => {
                if (String(btn.getAttribute(attrName)) === String(state[stateKey])) {
                  bar.querySelectorAll('.eli-filter-pill').forEach(b => b.classList.remove('is-active'));
                  btn.classList.add('is-active');
                }
                btn.addEventListener('click', () => {
                  bar.querySelectorAll('.eli-filter-pill').forEach(b => b.classList.remove('is-active'));
                  btn.classList.add('is-active');
                  state[stateKey] = btn.getAttribute(attrName);
                  // If user clicks a specific In-Class Session while in 'all' format, automatically filter to In-Class students of that session
                  if (stateKey === 'sess' && state.sess !== 'all' && state.type !== 'in-class') {
                    state.type = 'in-class';
                    const fmtBar = document.getElementById('tier-format-bar');
                    if (fmtBar) {
                      fmtBar.querySelectorAll('.eli-filter-pill').forEach(b => {
                        b.classList.toggle('is-active', b.getAttribute('data-f-type') === 'in-class');
                      });
                    }
                  }
                  applyHierarchyFilters();
                });
              });
            }

            bindBar('tier-session-bar', 'data-f-sess', 'sess');
            bindBar('tier-format-bar', 'data-f-type', 'type');
            bindBar('tier-category-bar', 'data-f-cat', 'cat');
            bindBar('tier-level-bar', 'data-f-lvl', 'lvl');
            bindBar('tier-group-bar', 'data-f-grp', 'grp');
            bindBar('tier-payment-bar', 'data-f-pay', 'pay');
            bindBar('tier-payment-method-bar', 'data-f-pm', 'pm');
            bindBar('tier-cert-bar', 'data-f-cert', 'cert');

            const clearSearchBtn = document.getElementById('eli-admin-student-search-clear');
            if (clearSearchBtn && searchBox) {
              clearSearchBtn.addEventListener('click', () => {
                searchBox.value = '';
                applyHierarchyFilters();
                searchBox.focus();
              });
            }

            // 1-Click Export Currently Displayed Students to an Excel-Compatible CSV File
            const exportCsvBtn = document.getElementById('export-filtered-students-csv-btn');
            if (exportCsvBtn) {
              exportCsvBtn.addEventListener('click', () => {
                const csvRows = [['Registration Date', 'In-Class Session', 'Full Name', 'Phone & Email', 'Program & Level', 'Group & Schedule', 'Payment Status']];
                rows.forEach(r => {
                  if (r.style.display === 'none') return;
                  const cells = r.querySelectorAll('td');
                  if (cells.length >= 8) {
                    const rowVals = [
                      cells[0].innerText.trim(),
                      cells[1].innerText.replace('🗓️', '').trim(),
                      cells[2].innerText.replace(/\s+/g, ' ').trim(),
                      cells[3].innerText.replace(/\s+/g, ' ').trim(),
                      cells[4].innerText.replace(/\s+/g, ' ').trim(),
                      cells[5].innerText.replace(/\s+/g, ' ').trim(),
                      cells[7].innerText.replace(/\s+/g, ' ').trim()
                    ].map(v => '"' + String(v).replace(/"/g, '""') + '"');
                    csvRows.push(rowVals);
                  }
                });
                const BOM = String.fromCharCode(0xFEFF);
                const csvContent = BOM + csvRows.map(e => e.join(',')).join('\r\n');
                const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                const sessSlug = state.sess === 'all' ? 'all_students' : state.sess.replace(/\s+/g, '_').toLowerCase();
                a.href = url;
                a.download = 'eli_students_' + sessSlug + '.csv';
                document.body.appendChild(a);
                a.click();
                a.remove();
                URL.revokeObjectURL(url);
              });
            }

            if (toggleGroupsBtn) {
              toggleGroupsBtn.addEventListener('click', () => {
                state.groupTablesMode = !state.groupTablesMode;
                // Ensure the table container is visible when switching to Separate Group Tables
                if (tableHidden) {
                  tableHidden = false;
                  try { localStorage.setItem('eli_admin_students_table_hidden', '0'); } catch (e) {}
                  syncCollapsiblePanels();
                }
                applyHierarchyFilters();
              });
            }

            if (searchBox) {
              searchBox.addEventListener('input', applyHierarchyFilters);
            }

            // Column Visibility Toggle (persisted in localStorage)
            let hiddenCols = {};
            try {
              hiddenCols = JSON.parse(localStorage.getItem('eli_admin_hidden_cols') || '{}') || {};
            } catch (e) {}

            function syncTableColumns() {
              document.querySelectorAll('.eli-col-toggle').forEach(chk => {
                const colName = chk.dataset.col;
                const isHidden = !!hiddenCols[colName];
                chk.checked = !isHidden;
                document.querySelectorAll('[data-col-id="' + colName + '"]').forEach(cell => {
                  cell.style.display = isHidden ? 'none' : '';
                });
              });
            }

            document.querySelectorAll('.eli-col-toggle').forEach(chk => {
              chk.addEventListener('change', () => {
                const colName = chk.dataset.col;
                if (chk.checked) delete hiddenCols[colName];
                else hiddenCols[colName] = true;
                try { localStorage.setItem('eli_admin_hidden_cols', JSON.stringify(hiddenCols)); } catch (e) {}
                syncTableColumns();
              });
            });

            // Filter Notifications Center (All vs Unread)
            const notifBtns = document.querySelectorAll('.eli-notif-filter-btn');
            const notifItems = document.querySelectorAll('.eli-notif-item');
            notifBtns.forEach(btn => {
              btn.addEventListener('click', () => {
                notifBtns.forEach(b => {
                  b.classList.remove('is-active');
                  b.style.background = '#f6f0fc';
                  b.style.color = '#47257A';
                });
                btn.classList.add('is-active');
                btn.style.background = '#47257A';
                btn.style.color = '#ffffff';
                const f = btn.dataset.notifFilter;
                notifItems.forEach(item => {
                  item.style.display = (f === 'all' || item.dataset.notifState === 'unread') ? 'flex' : 'none';
                });
              });
            });

            // Collapsible Filters Panel & Collapsible Students Table
            const filtersCollapsible = document.getElementById('eli-students-filters-collapsible');
            const toggleFiltersBtn = document.getElementById('toggle-filters-panel-btn');
            const tableCollapsible = document.getElementById('eli-students-table-collapsible');
            const toggleTableBtn = document.getElementById('toggle-students-table-btn');

            let filtersHidden = false;
            let tableHidden = false;
            try {
              filtersHidden = localStorage.getItem('eli_admin_filters_hidden') === '1';
              tableHidden = localStorage.getItem('eli_admin_students_table_hidden') === '1';
            } catch (e) {}

            function syncCollapsiblePanels() {
              if (filtersCollapsible && toggleFiltersBtn) {
                filtersCollapsible.hidden = filtersHidden;
                filtersCollapsible.style.display = filtersHidden ? 'none' : '';
                toggleFiltersBtn.textContent = filtersHidden ? '▼ Show Filters' : '▲ Hide Filters';
                toggleFiltersBtn.style.background = filtersHidden ? '#28104f' : '#f3ebfc';
                toggleFiltersBtn.style.color = filtersHidden ? '#ffde00' : '#47257A';
              }
              if (tableCollapsible && toggleTableBtn) {
                tableCollapsible.hidden = tableHidden;
                tableCollapsible.style.display = tableHidden ? 'none' : '';
                toggleTableBtn.textContent = tableHidden ? '▼ Show Students Table' : '▲ Hide Students Table';
                toggleTableBtn.style.background = tableHidden ? '#28104f' : '#f3ebfc';
                toggleTableBtn.style.color = tableHidden ? '#ffde00' : '#47257A';
              }
            }

            if (toggleFiltersBtn) {
              toggleFiltersBtn.addEventListener('click', () => {
                filtersHidden = !filtersHidden;
                try { localStorage.setItem('eli_admin_filters_hidden', filtersHidden ? '1' : '0'); } catch (e) {}
                syncCollapsiblePanels();
              });
            }

            if (toggleTableBtn) {
              toggleTableBtn.addEventListener('click', () => {
                tableHidden = !tableHidden;
                try { localStorage.setItem('eli_admin_students_table_hidden', tableHidden ? '1' : '0'); } catch (e) {}
                syncCollapsiblePanels();
              });
            }

            syncCollapsiblePanels();
            syncTableColumns();
            applyHierarchyFilters();
          })();
        </script>
    """, all_students=all_students, schedules_list=schedules_list, online_courses_list=online_courses_list, students_by_schedule=students_by_schedule,
       waiting_list_entries=waiting_list_entries, all_teachers=all_teachers,
       all_notifications=all_notifications, unread_notifications=unread_notifications, total_unpaid_count=total_unpaid_count,
       world_subscribers=world_subscribers, student_reviews=student_reviews, homepage_reviews_limit=homepage_reviews_limit,
       categories=all_cats, all_session_names=all_session_names, active_session_name=active_session_name, custom_session_names=custom_session_names, push_settings_cfg=get_push_notification_settings(), maintenance_cfg=get_maintenance_settings(), chargily_cfg=get_chargily_settings(), csrf_token_value=get_csrf_token(), all_registered_accounts=all_registered_accounts, active_accounts_count=active_accounts_count, suspended_accounts_count=suspended_accounts_count)
    return page("Admin Dashboard", content)



@app.route("/admin/questions/quick-save-points", methods=["POST"])
@admin_required
def admin_quick_save_question_points():
    category = (request.form.get("category", "adults") or "adults").strip().lower()
    if category not in CATEGORIES:
        category = "adults"
    section = (request.form.get("section", "Reading") or "Reading").strip()
    with get_db() as conn:
        if section == "Speaking":
            try:
                sp_pts = max(1, min(50, int(request.form.get("speaking_points", "4"))))
            except ValueError:
                sp_pts = 4
            conn.execute("UPDATE speaking_settings SET points=? WHERE category=?", (sp_pts, category))
            conn.execute("UPDATE question_points SET points=? WHERE category=? AND question_text LIKE '[Speaking] %'", (sp_pts, category))
            conn.commit()
        else:
            all_qs = get_questions(category) or get_full_default_questions(category)
            if section == "Reading":
                sec_qs = [q for q in all_qs if q[0].startswith(("[Grammar]", "[Vocabulary]", "[Reading]"))]
            else:
                sec_qs = [q for q in all_qs if q[0].startswith("[Listening]")]
            for idx, q in enumerate(sec_qs):
                raw_p = request.form.get(f"pt_{idx}")
                if raw_p is None:
                    continue
                try:
                    pts = max(1, min(50, int(raw_p)))
                except ValueError:
                    pts = 1
                conn.execute(
                    "INSERT INTO question_points(category, question_text, points) VALUES (?, ?, ?) ON CONFLICT(category, question_text) DO UPDATE SET points=excluded.points",
                    (category, q[0], pts),
                )
            conn.commit()
    grand = get_category_total_max_points(category)
    return jsonify({
        "ok": True,
        "grand_total": grand,
        "message": f"{section} points saved! Exam total: {grand} pts."
    })


@app.route("/admin/questions", methods=["GET", "POST"])
@admin_required
def admin_questions():
    category = (request.args.get("category", "adults") or "adults").strip().lower()
    if category not in CATEGORIES:
        category = "adults"
    allowed_sections = {"Grammar", "Vocabulary", "Reading", "Listening", "Speaking"}
    section = (request.args.get("section", "Reading") or "Reading").strip()
    if request.method == "POST":
        category = (request.form.get("category", category) or category).strip().lower()
        section = (request.form.get("section", section) or section).strip()
    if category not in CATEGORIES:
        category = "adults"
    if section not in allowed_sections and section != "menu":
        section = "Reading"

    if request.method == "GET" and section == "menu":
        return render_question_sections_menu(category)

    if request.method == "POST":
        action = request.form.get("action", "save")
        if section not in allowed_sections and action not in {"save_age_groups", "save_level_thresholds"}:
            section = "Grammar" 

        if action == "restore_default_questions":
            with get_db() as conn:
                seed_or_restore_category_questions(conn, category, force_reset=True)
                conn.commit()
            for sec_name in ("Reading", "Grammar", "Vocabulary", "Listening", "Speaking"):
                session.pop(f"question_editor_draft_{category}_{sec_name}", None)
            flash(f"All 40 default placement test questions (30 Reading/Grammar/Vocab + 9 Listening + 1 Speaking) for {CATEGORIES[category]['name']} have been restored!", "success")
            return redirect(url_for("admin_questions", category=category, section="Reading"))

        if action == "save_age_groups":
            with get_db() as conn:
                conn.execute("""CREATE TABLE IF NOT EXISTS placement_age_groups (
                    category TEXT PRIMARY KEY,
                    display_name TEXT NOT NULL,
                    age_range TEXT NOT NULL
                )""")
                for ck in ("kids", "teens", "adults"):
                    d_name = (request.form.get(f"age_name_{ck}", "") or CATEGORIES[ck]["name"]).strip()[:40]
                    a_rng = (request.form.get(f"age_range_{ck}", "") or CATEGORIES[ck]["age"]).strip()[:40]
                    if d_name and a_rng:
                        conn.execute(
                            "INSERT INTO placement_age_groups(category, display_name, age_range) VALUES (?, ?, ?) ON CONFLICT(category) DO UPDATE SET display_name=excluded.display_name, age_range=excluded.age_range",
                            (ck, d_name, a_rng),
                        )
                        conn.execute(
                            "UPDATE course_page_cards SET subtitle=? WHERE card_key=? AND is_default=1",
                            (a_rng, ck),
                        )
                conn.commit()
            flash("Age group ranges updated across the entire website!", "success")
            return redirect(url_for("admin_questions", category=category, section=section))

        if action == "save_level_thresholds":
            levels_list = CATEGORIES[category]["levels"]
            parsed_ranges = []
            for lv in levels_list:
                try:
                    lo = max(0, int(request.form.get(f"thresh_min_{lv}", "0")))
                    hi = max(lo, int(request.form.get(f"thresh_max_{lv}", str(lo))))
                except ValueError:
                    flash(f"Please enter valid point numbers for level {lv}.")
                    return redirect(url_for("admin_questions", category=category, section=section))
                parsed_ranges.append((lv, lo, hi))
            with get_db() as conn:
                conn.execute("""CREATE TABLE IF NOT EXISTS placement_level_thresholds (
                    category TEXT NOT NULL,
                    level_code TEXT NOT NULL,
                    min_points INTEGER NOT NULL DEFAULT 0,
                    max_points INTEGER NOT NULL DEFAULT 0,
                    PRIMARY KEY (category, level_code)
                )""")
                for lv, lo, hi in parsed_ranges:
                    conn.execute(
                        "INSERT INTO placement_level_thresholds(category, level_code, min_points, max_points) VALUES (?, ?, ?, ?) ON CONFLICT(category, level_code) DO UPDATE SET min_points=excluded.min_points, max_points=excluded.max_points",
                        (category, lv, lo, hi),
                    )
                conn.commit()
            flash(f"Level thresholds for {get_all_categories().get(category, CATEGORIES[category])['name']} saved!", "success")
            return redirect(url_for("admin_questions", category=category, section=section))

        if action == "save_speaking_settings":
            topic = request.form.get("speaking_topic", "").strip()[:1000]
            keywords = [x.strip().lower() for x in re.split(r"[,\n]", request.form.get("speaking_keywords", "")) if x.strip()][:40]
            try: required = max(1, min(len(keywords) or 1, int(request.form.get("speaking_required", "3"))))
            except ValueError: required = min(3, len(keywords) or 1)
            try: sp_points = max(1, min(50, int(request.form.get("speaking_points", "1"))))
            except ValueError: sp_points = 1
            if not topic or not keywords:
                flash("Enter a speaking topic and at least one keyword.")
            else:
                with get_db() as conn:
                    sp_cols = {r[1] for r in conn.execute("PRAGMA table_info(speaking_settings)").fetchall()}
                    if "points" not in sp_cols:
                        conn.execute("ALTER TABLE speaking_settings ADD COLUMN points INTEGER NOT NULL DEFAULT 1")
                    conn.execute("INSERT INTO speaking_settings(category, topic, keywords_json, required_count, points) VALUES (?, ?, ?, ?, ?) ON CONFLICT(category) DO UPDATE SET topic=excluded.topic, keywords_json=excluded.keywords_json, required_count=excluded.required_count, points=excluded.points", (category, topic, json.dumps(keywords, ensure_ascii=False), required, sp_points))
                    sp_q_text = "[Speaking] " + topic
                    updated_prompt = conn.execute("UPDATE question_bank SET question_text=? WHERE category=? AND question_text LIKE '[Speaking] %'", (sp_q_text, category))
                    if updated_prompt.rowcount == 0:
                        next_position = conn.execute("SELECT COALESCE(MAX(position), -1) + 1 FROM question_bank WHERE category=?", (category,)).fetchone()[0]
                        conn.execute("INSERT INTO question_bank(category, position, question_text, options_json, correct_index) VALUES (?, ?, ?, ?, 0)", (category, next_position, sp_q_text, json.dumps(["Speaking response", "Not applicable"], ensure_ascii=False)))
                    conn.execute("INSERT INTO question_points(category, question_text, points) VALUES (?, ?, ?) ON CONFLICT(category, question_text) DO UPDATE SET points=excluded.points", (category, sp_q_text, sp_points))
                    conn.commit()
                flash(f"Speaking topic, keyword criteria, and points ({sp_points} pt{'s' if sp_points != 1 else ''}) saved.", "success")
            return redirect(url_for("admin_questions", category=category, section=section))

        # Delete a listening recording together with its paired question, options, points, and script.
        if action == "delete_listening_audio_question":
            try:
                listening_position = int(request.form.get("listening_position", "-1"))
            except ValueError:
                abort(400)
            with get_db() as conn:
                listening_rows = conn.execute("SELECT position, question_text FROM question_bank WHERE category=? AND question_text LIKE '[Listening] %' ORDER BY position", (category,)).fetchall()
                if listening_position < 0 or listening_position >= len(listening_rows):
                    abort(404)
                target = listening_rows[listening_position]
                audio_row = conn.execute("SELECT filename FROM listening_audio_bank WHERE category=? AND position=?", (category, listening_position)).fetchone()
                # Remove the question and its scoring metadata.
                conn.execute("DELETE FROM question_bank WHERE category=? AND position=?", (category, target["position"]))
                conn.execute("DELETE FROM question_points WHERE category=? AND question_text=?", (category, target["question_text"]))
                # Reindex question positions through temporary values to avoid unique-key collisions.
                remaining_questions = conn.execute("SELECT position FROM question_bank WHERE category=? ORDER BY position", (category,)).fetchall()
                conn.execute("UPDATE question_bank SET position=position+100000 WHERE category=?", (category,))
                for new_position, item in enumerate(remaining_questions):
                    conn.execute("UPDATE question_bank SET position=? WHERE category=? AND position=?", (new_position, category, item["position"] + 100000))
                # Remove the paired audio and script, then safely reindex the remaining slots.
                conn.execute("DELETE FROM listening_audio_bank WHERE category=? AND position=?", (category, listening_position))
                audio_positions = conn.execute("SELECT position FROM listening_audio_bank WHERE category=? ORDER BY position", (category,)).fetchall()
                conn.execute("UPDATE listening_audio_bank SET position=position+100000 WHERE category=?", (category,))
                for new_position, item in enumerate(audio_positions):
                    conn.execute("UPDATE listening_audio_bank SET position=? WHERE category=? AND position=?", (new_position, category, item["position"] + 100000))
                conn.execute("DELETE FROM listening_script_bank WHERE category=? AND position=?", (category, listening_position))
                script_positions = conn.execute("SELECT position FROM listening_script_bank WHERE category=? ORDER BY position", (category,)).fetchall()
                conn.execute("UPDATE listening_script_bank SET position=position+100000 WHERE category=?", (category,))
                for new_position, item in enumerate(script_positions):
                    conn.execute("UPDATE listening_script_bank SET position=? WHERE category=? AND position=?", (new_position, category, item["position"] + 100000))
                conn.commit()
            if audio_row:
                try:
                    os.remove(os.path.join(AUDIO_DIR, audio_row["filename"]))
                except OSError:
                    pass
            session.pop(f"question_editor_draft_{category}_Listening", None)
            flash("Listening audio, its question, answer options, and related script were deleted.")
            return redirect(url_for("admin_questions", category=category, section="Listening"))

        # Listening audio slots are independent: each recording owns exactly one MCQ.
        if action == "add_listening_audio":
            with get_db() as conn:
                next_position = conn.execute("SELECT COALESCE(MAX(position), -1) + 1 FROM question_bank WHERE category=?", (category,)).fetchone()[0]
                conn.execute("INSERT INTO question_bank(category, position, question_text, options_json, correct_index) VALUES (?, ?, ?, ?, 0)", (category, next_position, "[Listening] What is the main idea of the recording?", json.dumps(["Option A", "Option B", "Option C"], ensure_ascii=False)))
                listening_count = conn.execute("SELECT COUNT(*) FROM question_bank WHERE category=? AND question_text LIKE '[Listening] %'", (category,)).fetchone()[0]
                conn.execute("INSERT OR IGNORE INTO listening_script_bank(category, position, script_text) VALUES (?, ?, '')", (category, listening_count - 1))
                conn.commit()
            flash("A new listening audio slot and its question were added. Edit the question and upload its recording below.")
            return redirect(url_for("admin_questions", category=category, section="Listening", focus_new="1") + "#eli-newest-audio-card")

        if action == "save_listening_question":
            try:
                listening_position = int(request.form.get("listening_position", "-1"))
                points = max(1, min(50, int(request.form.get("points", "1"))))
                correct = int(request.form.get("correct_index", "0"))
            except ValueError:
                abort(400)
            question_text = request.form.get("question_text", "").strip()[:1000]
            # Listening questions require three answer choices; a fourth is optional.
            options = [request.form.get(f"option_{i}", "").strip()[:500] for i in range(3)]
            optional_fourth = request.form.get("option_3", "").strip()[:500]
            if optional_fourth:
                options.append(optional_fourth)
            if listening_position < 0 or not question_text or any(not x for x in options[:3]) or correct < 0 or correct >= len(options):
                flash("Please enter the question, the first three answer options, and select a correct answer. Option 4 is optional.")
                return redirect(url_for("admin_questions", category=category, section="Listening"))
            with get_db() as conn:
                rows = conn.execute("SELECT position, question_text FROM question_bank WHERE category=? AND question_text LIKE '[Listening] %' ORDER BY position", (category,)).fetchall()
                if listening_position >= len(rows):
                    abort(404)
                row = rows[listening_position]
                updated_text = "[Listening] " + question_text
                conn.execute("UPDATE question_bank SET question_text=?, options_json=?, correct_index=? WHERE category=? AND position=?", (updated_text, json.dumps(options, ensure_ascii=False), correct, category, row["position"]))
                conn.execute("INSERT INTO question_points(category, question_text, points) VALUES (?, ?, ?) ON CONFLICT(category, question_text) DO UPDATE SET points=excluded.points", (category, updated_text, points))
                conn.commit()
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify({"ok": True, "message": f"Listening audio {listening_position + 1} saved ({points} pt{'s' if points != 1 else ''})!"})
            flash(f"Question for Listening audio {listening_position + 1} saved.")
            return redirect(url_for("admin_questions", category=category, section="Listening"))

        if action == "save_all_listening":
            try:
                listening_count = int(request.form.get("listening_count", "0"))
            except ValueError:
                abort(400)
            with get_db() as conn:
                rows = conn.execute(
                    "SELECT position, question_text FROM question_bank WHERE category=? AND question_text LIKE '[Listening] %' ORDER BY position",
                    (category,),
                ).fetchall()
                if listening_count != len(rows) or listening_count < 1:
                    flash("Please review the Listening questions list and try saving again.")
                    return redirect(url_for("admin_questions", category=category, section="Listening"))
                updates = []
                for idx in range(listening_count):
                    q_txt = request.form.get(f"question_text_{idx}", "").strip()[:1000]
                    opts = [request.form.get(f"option_{idx}_{oi}", "").strip()[:500] for oi in range(3)]
                    opt_fourth = request.form.get(f"option_{idx}_3", "").strip()[:500]
                    if opt_fourth:
                        opts.append(opt_fourth)
                    try:
                        corr = int(request.form.get(f"correct_index_{idx}", "0"))
                        pts = max(1, min(50, int(request.form.get(f"points_{idx}", "1"))))
                    except ValueError:
                        corr, pts = 0, 1
                    if not q_txt or any(not x for x in opts[:3]) or corr < 0 or corr >= len(opts):
                        flash(f"Listening audio {idx + 1}: please enter the question, the first three answer options, and select a valid correct answer.")
                        return redirect(url_for("admin_questions", category=category, section="Listening"))
                    updates.append((rows[idx]["position"], "[Listening] " + q_txt, opts, corr, pts))
                for db_pos, full_q_txt, opts, corr, pts in updates:
                    conn.execute(
                        "UPDATE question_bank SET question_text=?, options_json=?, correct_index=? WHERE category=? AND position=?",
                        (full_q_txt, json.dumps(opts, ensure_ascii=False), corr, category, db_pos),
                    )
                    conn.execute(
                        "INSERT INTO question_points(category, question_text, points) VALUES (?, ?, ?) ON CONFLICT(category, question_text) DO UPDATE SET points=excluded.points",
                        (category, full_q_txt, pts),
                    )
                conn.commit()
            flash(f"All {listening_count} Listening questions and point values saved successfully!", "success")
            return redirect(url_for("admin_questions", category=category, section="Listening"))

        # Listening scripts are saved independently from the multiple-choice bank,
        # so changing audio text never discards edits to questions/options.
        if action == "save_listening_scripts":
            try:
                script_count = int(request.form.get("listening_script_count", "0"))
            except ValueError:
                abort(400)
            current_listening_count = sum(
                1 for q in get_questions(category) if q[0].startswith("[Listening]")
            )
            if script_count != current_listening_count or script_count < 0 or script_count > 10000:
                flash("The number of audio scripts must match the number of Listening questions. Save the question list first, then edit its scripts.")
                return redirect(url_for("admin_questions", category=category, section=section))
            submitted_scripts = [
                request.form.get(f"listening_script_{i}", "").strip()
                for i in range(script_count)
            ]
            if any(not item for item in submitted_scripts):
                flash("Please fill in every Listening script before saving.")
                return redirect(url_for("admin_questions", category=category, section=section))
            with get_db() as conn:
                conn.execute("DELETE FROM listening_script_bank WHERE category = ?", (category,))
                conn.executemany(
                    "INSERT INTO listening_script_bank (category, position, script_text) VALUES (?, ?, ?)",
                    [(category, i, script) for i, script in enumerate(submitted_scripts)],
                )
                conn.commit()
            flash(f"{CATEGORIES[category]['name']} Listening scripts saved successfully.")
            return redirect(url_for("admin_questions", category=category, section=section))

        all_questions = get_questions(category) or get_full_default_questions(category)
        if section == "Reading":
            questions = [q for q in all_questions if q[0].startswith(("[Grammar]", "[Vocabulary]", "[Reading]"))]
        else:
            questions = [q for q in all_questions if q[0].startswith(f"[{section}]")]
        if not questions and section == "Speaking":
            questions = [("[Speaking] " + get_speaking_settings(category).get("topic", "Tell us about yourself."), ["Speaking response", "Not applicable"], 0)]

        # Rebuild the current form state before handling add/remove actions so
        # edits are preserved across the redirect and browser refresh never
        # repeats a POST request.
        try:
            posted_count = int(request.form.get("question_count", "0"))
        except ValueError:
            posted_count = 0
        def _resolve_posted_q_img(idx_i, raw_q_str):
            existing_url = (request.form.get(f"question_img_url_{idx_i}") or "").strip()
            up_file = request.files.get(f"question_img_file_{idx_i}")
            if up_file and up_file.filename:
                ext = os.path.splitext(secure_filename(up_file.filename))[1].lower()
                if ext in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
                    os.makedirs(QUESTION_IMG_DIR, exist_ok=True)
                    fname = f"q_{category}_{uuid.uuid4().hex[:12]}{ext}"
                    up_file.save(os.path.join(QUESTION_IMG_DIR, fname))
                    existing_url = url_for("static", filename=f"question_images/{fname}")
            clean_txt, _ = extract_question_image_and_text(raw_q_str)
            if existing_url:
                return f"[IMG:{existing_url}] {clean_txt}".strip()
            return clean_txt

        if 1 <= posted_count <= 10000:
            posted_questions = []
            valid_sections = {"Grammar", "Vocabulary", "Reading", "Listening", "Speaking"}
            for i in range(posted_count):
                raw_text = request.form.get(f"question_{i}", "").strip()
                selected_section = request.form.get(f"question_type_{i}", section) if section == "Reading" else section
                if selected_section not in valid_sections or (section == "Reading" and selected_section not in {"Grammar", "Vocabulary", "Reading"}):
                    selected_section = "Reading" if section == "Reading" else "Grammar"
                for name in valid_sections:
                    if raw_text.startswith(f"[{name}]"):
                        raw_text = raw_text[len(name) + 2:].strip()
                        break
                q_text = f"[{selected_section}] {_resolve_posted_q_img(i, raw_text)}".strip()
                if selected_section == "Speaking":
                    posted_questions.append((q_text, ["Speaking response", "Not applicable"], 0))
                    continue
                try:
                    opt_count = int(request.form.get(f"option_count_{i}", "0"))
                except ValueError:
                    opt_count = 0
                if 2 <= opt_count <= 8:
                    opts = [request.form.get(f"option_{i}_{j}", "").strip() for j in range(opt_count)]
                    try:
                        correct = int(request.form.get(f"correct_{i}", "0"))
                    except ValueError:
                        correct = 0
                    correct = max(0, min(correct, opt_count - 1))
                    posted_questions.append((q_text, opts, correct))
                else:
                    posted_questions.append((q_text, ["", "", ""], 0))
            questions = posted_questions

        # Store draft edits in the session and redirect after small actions.
        # This avoids the browser's "Confirm Form Resubmission" popup on refresh.
        def redirect_with_question_draft():
            session[f"question_editor_draft_{category}_{section}"] = questions
            try:
                session[f"question_editor_scroll_{category}_{section}"] = max(0, int(request.form.get("editor_scroll_y", "0")))
            except (TypeError, ValueError):
                session[f"question_editor_scroll_{category}_{section}"] = 0
            return redirect(url_for("admin_questions", category=category, section=section))
        if action == "add_question":
            default_question_type = "Reading" if section == "Reading" else section
            questions.append((f"[{default_question_type}] ", ["", "", ""], 0))
            session[f"question_editor_draft_{category}_{section}"] = questions
            session[f"question_editor_scroll_{category}_{section}"] = -1
            flash("A new question was added. Complete it and save your changes.")
            return redirect(url_for("admin_questions", category=category, section=section, focus_new="1") + "#eli-newest-question-card")

        if action.startswith("delete_question_"):
            try:
                index = int(action.rsplit("_", 1)[1])
            except ValueError:
                abort(400)
            if 0 <= index < len(questions):
                if len(questions) > 1:
                    questions.pop(index)
                    flash("Question removed. Click Save Changes to apply the updated question list.")
                else:
                    flash("Keep at least one question in each test.")
            return redirect_with_question_draft()

        if action.startswith("add_option_"):
            try:
                index = int(action.rsplit("_", 1)[1])
            except ValueError:
                abort(400)
            if 0 <= index < len(questions):
                q_text, options, correct_index = questions[index]
                if len(options) < 8:
                    options = list(options) + [""]
                    questions[index] = (q_text, options, correct_index)
                    flash("An answer option was added. Complete it and save your changes.")
                else:
                    flash("A question can have up to 8 answer options.")
            return redirect_with_question_draft()

        if action.startswith("remove_option_"):
            try:
                _, _, idx_text, opt_text = action.split("_")
                index, option_index = int(idx_text), int(opt_text)
            except (ValueError, TypeError):
                abort(400)
            if 0 <= index < len(questions):
                q_text, options, correct_index = questions[index]
                if len(options) > 2 and 0 <= option_index < len(options):
                    options = list(options)
                    options.pop(option_index)
                    if correct_index == option_index:
                        correct_index = 0
                    elif correct_index > option_index:
                        correct_index -= 1
                    questions[index] = (q_text, options, correct_index)
                    flash("Answer option removed. Review the correct answer before saving.")
                else:
                    flash("Each question must have at least 2 answer options.")
            return redirect_with_question_draft()

        # Save a variable number of questions and options.
        try:
            count = int(request.form.get("question_count", "0"))
        except ValueError:
            abort(400)
        if count < 1 or count > 10000:
            flash("A test must contain at least one question.")
            return redirect(url_for("admin_questions", category=category, section=section))

        submitted_questions = []
        valid_sections = {"Grammar", "Vocabulary", "Reading", "Listening", "Speaking"}
        for i in range(count):
            raw_text = request.form.get(f"question_{i}", "").strip()
            selected_section = request.form.get(f"question_type_{i}", section) if section == "Reading" else section
            if selected_section not in valid_sections or (section == "Reading" and selected_section not in {"Grammar", "Vocabulary", "Reading"}):
                selected_section = "Reading" if section == "Reading" else "Grammar"
            for name in valid_sections:
                if raw_text.startswith(f"[{name}]"):
                    raw_text = raw_text[len(name) + 2:].strip()
                    break
            question_text = f"[{selected_section}] {_resolve_posted_q_img(i, raw_text)}".strip()
            if selected_section == "Speaking":
                submitted_questions.append((question_text, ["Speaking response", "Not applicable"], 0))
                continue
            try:
                option_count = int(request.form.get(f"option_count_{i}", "0"))
            except ValueError:
                abort(400)
            if not question_text or option_count < 2 or option_count > 8:
                flash(f"Question {i + 1}: enter the question and between 2 and 8 options.")
                return redirect(url_for("admin_questions", category=category, section=section))
            options = [request.form.get(f"option_{i}_{j}", "").strip() for j in range(option_count)]
            correct_raw = request.form.get(f"correct_{i}", "")
            if any(not option for option in options):
                flash(f"Please fill in every option for question {i + 1}.")
                return redirect(url_for("admin_questions", category=category, section=section))
            if not correct_raw.isdigit() or int(correct_raw) < 0 or int(correct_raw) >= option_count:
                flash(f"Please select the correct answer for question {i + 1}.")
                return redirect(url_for("admin_questions", category=category, section=section))
            submitted_questions.append((question_text, options, int(correct_raw)))

        # Editing one section must not replace or delete the other sections.
        existing_all = get_questions(category) or get_full_default_questions(category)
        if section == "Reading":
            managed_prefixes = ("[Grammar]", "[Vocabulary]", "[Reading]")
            other_sections = [q for q in existing_all if not q[0].startswith(managed_prefixes)]
        else:
            other_sections = [q for q in existing_all if not q[0].startswith(f"[{section}]")]
        merged_questions = other_sections + submitted_questions
        section_order = {name: i for i, name in enumerate(["Grammar", "Vocabulary", "Reading", "Listening", "Speaking"])}
        merged_questions.sort(key=lambda q: section_order.get(next((name for name in section_order if q[0].startswith(f"[{name}]")), "Grammar"), 0))
        section_counts = {
            "Speaking": sum(1 for q in merged_questions if q[0].startswith("[Speaking]")),
            "Listening": sum(1 for q in merged_questions if q[0].startswith("[Listening]")),
            "Reading": sum(1 for q in merged_questions if q[0].startswith("[Reading]")),
            "Vocabulary": sum(1 for q in merged_questions if q[0].startswith("[Vocabulary]")),
            "Grammar": sum(1 for q in merged_questions if q[0].startswith("[Grammar]")),
        }
        # Preserve the administrator's draft whenever validation fails. Without this,
        # a failed save redirected to the editor and silently reloaded the saved bank,
        # making it appear that Add/Remove or edits had not worked.
        draft_key = f"question_editor_draft_{category}_{section}"
        if section_counts["Speaking"] != 1:
            session[draft_key] = submitted_questions
            flash("Your draft has been kept. Keep exactly one [Speaking] prompt so the microphone and automatic transcript evaluation continue to work correctly.")
            return redirect(url_for("admin_questions", category=category, section=section))
        if any(not q[0].startswith(("[Speaking]", "[Listening]", "[Reading]", "[Vocabulary]", "[Grammar]")) for q in merged_questions):
            session[draft_key] = submitted_questions
            flash("Your draft has been kept. Every question must start with [Grammar], [Vocabulary], [Reading], [Listening], or [Speaking].")
            return redirect(url_for("admin_questions", category=category, section=section))

        with get_db() as conn:
            old_points = {q[0]: get_question_points(category, q[0]) for q in existing_all}
            submitted_points = {}
            for local_pos, (q_text, _opts, _correct) in enumerate(submitted_questions):
                try:
                    submitted_points[q_text] = max(1, min(50, int(request.form.get(f"points_{local_pos}", "1"))))
                except ValueError:
                    submitted_points[q_text] = 1
            conn.execute("DELETE FROM question_bank WHERE category = ?", (category,))
            for position, (question_text, options, correct_index) in enumerate(merged_questions):
                conn.execute("""
                    INSERT INTO question_bank
                        (category, position, question_text, options_json, correct_index)
                    VALUES (?, ?, ?, ?, ?)
                """, (category, position, question_text,
                      json.dumps(options, ensure_ascii=False), correct_index))
                points = submitted_points.get(question_text, old_points.get(question_text, 1))
                conn.execute("INSERT INTO question_points(category, question_text, points) VALUES (?, ?, ?) ON CONFLICT(category, question_text) DO UPDATE SET points=excluded.points", (category, question_text, points))

            # Keep the script list aligned with the number of Listening questions.
            # Existing scripts are preserved in order; newly added slots start blank
            # so the administrator can fill them in before using the updated test.
            listening_count = sum(1 for q in merged_questions if q[0].startswith("[Listening]"))
            current_scripts = conn.execute(
                "SELECT position FROM listening_script_bank WHERE category = ? ORDER BY position",
                (category,),
            ).fetchall()
            for row in current_scripts:
                if row["position"] >= listening_count:
                    conn.execute(
                        "DELETE FROM listening_script_bank WHERE category = ? AND position = ?",
                        (category, row["position"]),
                    )
            existing_positions = {row["position"] for row in conn.execute(
                "SELECT position FROM listening_script_bank WHERE category = ?", (category,)
            ).fetchall()}
            for script_position in range(listening_count):
                if script_position not in existing_positions:
                    conn.execute(
                        "INSERT INTO listening_script_bank (category, position, script_text) VALUES (?, ?, '')",
                        (category, script_position),
                    )
            conn.commit()
        flash(f"{CATEGORIES[category]['name']} questions saved successfully.")
        return redirect(url_for("admin_questions", category=category, section=section))

    draft_key = f"question_editor_draft_{category}_{section}"
    draft = session.pop(draft_key, None)
    saved_scroll = session.pop(f"question_editor_scroll_{category}_{section}", 0)
    all_questions = get_questions(category) or get_full_default_questions(category)
    if draft and isinstance(draft, list) and len(draft) > 0:
        questions = [(item[0], item[1], item[2]) for item in draft if isinstance(item, (list, tuple)) and len(item) >= 3]
    else:
        questions = []
    if not questions:
        if section == "Reading":
            questions = [q for q in all_questions if str(q[0]).strip().lower().startswith(("[grammar]", "[vocabulary]", "[reading]"))]
        else:
            questions = [q for q in all_questions if str(q[0]).strip().lower().startswith(f"[{section.lower()}]")]
    if not questions:
        defaults_for_cat = get_full_default_questions(category)
        if section == "Reading":
            questions = [q for q in defaults_for_cat if q[0].startswith(("[Grammar]", "[Vocabulary]", "[Reading]"))]
        elif section == "Listening":
            questions = [q for q in defaults_for_cat if q[0].startswith("[Listening]")]
        elif section == "Speaking":
            questions = [("[Speaking] " + get_speaking_settings(category).get("topic", "Tell us about yourself."), ["Speaking response", "Not applicable"], 0)]
    return render_question_editor(category, questions, get_listening_scripts(category), saved_scroll, section)


@app.route("/admin/listening-audio/<category>/<int:position>", methods=["POST"])
@admin_required
def upload_listening_audio(category, position):
    if category not in CATEGORIES or position < 0:
        abort(400)
    action = request.form.get("action", "save")
    with get_db() as conn:
        old = conn.execute(
            "SELECT filename FROM listening_audio_bank WHERE category=? AND position=?",
            (category, position),
        ).fetchone()
        if action == "delete":
            conn.execute("DELETE FROM listening_audio_bank WHERE category=? AND position=?", (category, position))
            conn.commit()
            if old:
                try:
                    os.remove(os.path.join(AUDIO_DIR, old["filename"]))
                except OSError:
                    pass
            flash("Listening audio removed.")
            return redirect(url_for("admin_questions", category=category, section="Listening"))

        uploaded = request.files.get("audio_file")
        if not uploaded or not uploaded.filename:
            flash("Choose and preview an MP3 or WAV audio file before saving.")
            return redirect(url_for("admin_questions", category=category, section="Listening"))
        ext = os.path.splitext(secure_filename(uploaded.filename))[1].lower()
        if ext not in {".mp3", ".wav", ".ogg", ".m4a", ".aac", ".webm"}:
            flash("Supported audio formats: MP3, WAV, M4A, OGG, AAC, WEBM.")
            return redirect(url_for("admin_questions", category=category, section="Listening"))
        os.makedirs(AUDIO_DIR, exist_ok=True)
        filename = f"{category}_{position}_{secrets.token_hex(5)}{ext}"
        uploaded.save(os.path.join(AUDIO_DIR, filename))
        conn.execute(
            "INSERT INTO listening_audio_bank(category, position, filename) VALUES (?, ?, ?) "
            "ON CONFLICT(category, position) DO UPDATE SET filename=excluded.filename",
            (category, position, filename),
        )
        conn.commit()
    if old and old["filename"] and old["filename"] != filename:
        try:
            os.remove(os.path.join(AUDIO_DIR, old["filename"]))
        except OSError:
            pass
    flash(f"✓ Listening audio {position + 1} uploaded and saved!", "success")
    return redirect(url_for("admin_questions", category=category, section="Listening") + f"#listening-audio-card-{position}")


@app.route("/admin/homepage", methods=["GET"])
@admin_required
def admin_homepage():
    """Homepage administration landing page; video editing has its own dedicated screen."""
    with get_db() as conn:
        campaign = conn.execute("SELECT registration_start, discount_end FROM campaign_settings WHERE id = 1").fetchone()
    content = render_template_string(r"""
    <nav class="eli-admin-nav" aria-label="Admin navigation"><a href="{{ url_for('admin') }}" class="eli-admin-nav-brand">ELI <span>ADMIN</span></a><a href="{{ url_for('admin') }}">👩‍🎓 Students / Dashboard</a><a class="active" href="{{ url_for('admin_questions') }}">✏️ Questions</a><a href="{{ url_for('admin_news') }}">📣 News &amp; Events</a><a href="{{ url_for('admin_homepage') }}">🎬 Homepage</a></nav><style>.eli-admin-nav{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:12px 16px;margin:0 0 18px;border:1px solid #e9def5;border-radius:16px;background:#fff;box-shadow:0 8px 24px rgba(63,30,88,.06)}.eli-admin-nav a{display:inline-flex;align-items:center;padding:9px 12px;border-radius:10px;text-decoration:none;font-size:13px;font-weight:750;color:#5d2d86;background:#f7f2fc;transition:background .15s ease,transform .15s ease}.eli-admin-nav a:hover{background:#eadcf8;transform:translateY(-1px)}.eli-admin-nav .eli-admin-nav-brand{margin-right:auto;background:#5d2d86;color:#fff;letter-spacing:.4px}.eli-admin-nav-brand span{margin-left:6px;opacity:.8;font-size:10px}@media(max-width:600px){.eli-admin-nav .eli-admin-nav-brand{width:100%;margin:0}.eli-admin-nav a{flex:1;justify-content:center;font-size:12px}}</style>
    <section class="hero"><div class="kicker">Staff Dashboard · Home Page</div><h1>Homepage Content Manager</h1><p>Manage the homepage video and the registration countdown settings.</p><div class="actions"><a class="btn btn-yellow" href="{{ url_for('home') }}" target="_blank">Preview Student Homepage ↗</a><a class="btn btn-purple" href="{{ url_for('admin') }}">Back to Dashboard</a></div></section>
    <section class="card campaign-admin-card"><div class="campaign-admin-heading"><div><div class="kicker">HOMEPAGE PROMOTION</div><h2>Registration &amp; Discount Countdown</h2><p class="muted">Choose when registration opens and when the discount ends. These dates control the countdown shown on the homepage.</p></div><div class="campaign-admin-icon">⏳</div></div>
      <form method="post" action="{{ url_for('save_registration_settings') }}" class="campaign-admin-form"><input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}"><div class="field"><label for="registration_start">Registration opens</label><input id="registration_start" type="date" name="registration_start" value="{{ campaign.registration_start }}" required></div><div class="field"><label for="discount_end">Discount ends</label><input id="discount_end" type="date" name="discount_end" value="{{ campaign.discount_end }}" min="{{ campaign.registration_start }}" required></div>
            <div id="eli-campaign-promo-toggle" style="grid-column:1/-1;margin:12px 0;padding:12px 14px;border-radius:12px;background:linear-gradient(135deg,#faf5ff 0%,#fefce8 100%);border:1.5px solid #e9d5ff">
              <input type="hidden" name="_eli_promo_toggle_present" value="1">
              <label style="display:flex;align-items:center;gap:9px;margin:0;cursor:pointer;font-weight:800;color:#2e1065;font-size:13.5px">
                <input type="checkbox" name="show_floating_promo_bubble" value="1" {% if eli_promo_bubble_enabled() %}checked{% endif %} style="width:18px;height:18px;accent-color:#47257A">
                <span>Show Floating Sales Icon (SALE Bubble) during active discounts (Uncheck to hide even during a sale)</span>
              </label>
            </div>
<button class="btn btn-purple" type="submit">Save Countdown Dates</button></form><p class="campaign-admin-note">Default dates: 1 December 2026 – 30 December 2026. You can change them at any time.</p>
    </section>
    <section class="homepage-manager-shortcuts" aria-label="Homepage management shortcuts">
      <a class="homepage-manager-shortcut card" href="{{ url_for('admin_why_choose_video') }}"><span class="homepage-manager-shortcut-icon">🎬</span><span><strong>Why Choose ELI Video</strong><small>Add or replace the video displayed in the homepage’s Why Choose ELI section.</small></span><span class="homepage-manager-arrow">→</span></a>
      <a class="homepage-manager-shortcut card" href="{{ url_for('admin_news') }}"><span class="homepage-manager-shortcut-icon">📣</span><span><strong>Manage News &amp; Events</strong><small>Create, edit, publish, and remove institute announcements and events.</small></span><span class="homepage-manager-arrow">→</span></a>
      <a class="homepage-manager-shortcut card" href="{{ url_for('admin_schedules') }}"><span class="homepage-manager-shortcut-icon">📅</span><span><strong>Manage Schedules</strong><small>Manage available schedules and the options students can choose.</small></span><span class="homepage-manager-arrow">→</span></a>
      <a class="homepage-manager-shortcut card" href="{{ url_for('admin_managed_courses') }}"><span class="homepage-manager-shortcut-icon">📚</span><span><strong>Manage Courses</strong><small>Add courses, set levels and formats, and control which courses students can see.</small></span><span class="homepage-manager-arrow">→</span></a>
      <a class="homepage-manager-shortcut card" href="{{ url_for('admin_email_settings') }}"><span class="homepage-manager-shortcut-icon">📧</span><span><strong>Email &amp; SMTP Settings</strong><small>Configure your Gmail / SMTP email to automatically send Google Meet links, course unlocks, and chat messages to students.</small></span><span class="homepage-manager-arrow">→</span></a>
      <a class="homepage-manager-shortcut card" href="{{ url_for('admin_contact_settings') }}"><span class="homepage-manager-shortcut-icon" style="background:#fce7f3;color:#9d174d">📍</span><span><strong>Manage Contact Us, FAQs &amp; Inquiries</strong><small>Edit Biskra campus address, phone numbers, Google Maps link, opening hours, poster, FAQs, and read visitor messages.</small></span><span class="homepage-manager-arrow">→</span></a>
      <a class="homepage-manager-shortcut card" href="{{ url_for('admin_site_content') }}"><span class="homepage-manager-shortcut-icon" style="background:#ede9fe;color:#5b21b6">🏛️</span><span><strong>Manage Hero, About Us &amp; Footer Offers</strong><small>Customize the Homepage Hero banner text &amp; photo, About ELI page texts, and the Footer Instant Voucher Offer box.</small></span><span class="homepage-manager-arrow">→</span></a>
<a class="homepage-manager-shortcut card" href="/admin/chatbot">Chatbot Manager</a>
      <a class="homepage-manager-shortcut card" href="{{ url_for('admin_study_journey_cards') }}"><span class="homepage-manager-shortcut-icon" style="background:#fef3c7;color:#92400e">🖼️</span><span><strong>Manage Study Formats &amp; Starting Cards (Online, In-Class, Live, Start A0, Take Test)</strong><small>Change photos, titles, badges, descriptions, and button labels for Online, In-Class, Live, Start from the Beginning, Take a Test, Individual, and Group cards.</small></span><span class="homepage-manager-arrow">→</span></a>
      <a class="homepage-manager-shortcut card" href="{{ url_for('admin_course_page_cards') }}"><span class="homepage-manager-shortcut-icon" style="background:#e9f8ef;color:#176b3a">🎓</span><span><strong>Manage Course Categories</strong><small>Edit Adults, Teens, Kids &amp; custom category cards, photos, minimum levels, and starting options.</small></span><span class="homepage-manager-arrow">→</span></a>
      <a class="homepage-manager-shortcut card" href="{{ url_for('admin_notification_templates') }}"><span class="homepage-manager-shortcut-icon" style="background:#dcfce7;color:#166534">✉️</span><span><strong>Automated Messages &amp; Emails Control</strong><small>Control every case where notifications or emails are sent to students and edit their exact text.</small></span><span class="homepage-manager-arrow">→</span></a>
      <a class="homepage-manager-shortcut card" href="{{ url_for('admin_teachers') }}"><span class="homepage-manager-shortcut-icon" style="background:#fef9c3;color:#854d0e">👨‍🏫</span><span><strong>Manage Teachers, Permissions &amp; Portal Button</strong><small>Show/hide the Teacher Login button, create teacher accounts manually, and set flexible teacher permissions.</small></span><span class="homepage-manager-arrow">→</span></a>
      <a class="homepage-manager-shortcut card" href="{{ url_for('admin_certificates') }}"><span class="homepage-manager-shortcut-icon" style="background:#fff7d6;color:#785d00">🎓</span><span><strong>Certificate Maker &amp; Delivery Studio</strong><small>Upload certificate templates, edit student names &amp; verification QR codes, print for In-Class or email to students.</small></span><span class="homepage-manager-arrow">→</span></a>
      <a class="homepage-manager-shortcut card" href="{{ url_for('admin_legal_settings') }}"><span class="homepage-manager-shortcut-icon" style="background:#f3ebfc;color:#47257A">⚖️</span><span><strong>Manage Terms of Service &amp; Privacy Policy</strong><small>Edit the bilingual (English &amp; Arabic) Terms of Service &amp; Privacy Policy page (Algerian Law 18-05 &amp; 18-07).</small></span><span class="homepage-manager-arrow">→</span></a>
      <a class="homepage-manager-shortcut card" href="{{ url_for('admin_chargily_settings') }}"><span class="homepage-manager-shortcut-icon" style="background:#fef3c7;color:#92400e">💳</span><span><strong>Chargily Pay Gateway (Edahabia &amp; Visa Card)</strong><small>Connect Chargily Pay V2 (Test or Live API keys) so students can pay online with Edahabia, CIB, or Visa Card and unlock their courses automatically.</small></span><span class="homepage-manager-arrow">→</span></a>
    </section>
    <style>.homepage-manager-shortcuts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin:0 0 22px}.homepage-manager-shortcut{display:flex;align-items:center;gap:15px;padding:22px;text-decoration:none;color:inherit;border:1px solid #e8def3;transition:transform .16s ease,box-shadow .16s ease,border-color .16s ease}.homepage-manager-shortcut:hover{transform:translateY(-2px);box-shadow:0 12px 28px rgba(55,25,83,.1);border-color:#b99bd8}.homepage-manager-shortcut-icon{display:grid;place-items:center;flex:0 0 54px;width:54px;height:54px;border-radius:16px;background:#f1e8fb;font-size:25px}.homepage-manager-shortcut strong{display:block;color:var(--purple,#5d2d86);font-size:17px;margin-bottom:5px}.homepage-manager-shortcut small{display:block;color:var(--muted,#71677c);font-size:13px;line-height:1.55}.homepage-manager-arrow{margin-left:auto;color:var(--purple,#5d2d86);font-size:25px;font-weight:800}.campaign-admin-card{padding:26px;margin-bottom:24px;border:1px solid #e9dff6;background:linear-gradient(145deg,#fff 0%,#fcf9ff 100%)}.campaign-admin-heading{display:flex;justify-content:space-between;align-items:flex-start;gap:18px}.campaign-admin-heading h2{color:var(--purple);margin:5px 0 8px}.campaign-admin-heading p{max-width:680px;margin:0;line-height:1.65}.campaign-admin-icon{display:grid;place-items:center;flex:0 0 52px;height:52px;border-radius:17px;background:#f2eaff;font-size:25px}.campaign-admin-form{display:grid;grid-template-columns:repeat(2,minmax(0,1fr)) auto;align-items:end;gap:14px;margin-top:22px}.campaign-admin-form .field{display:grid;gap:7px}.campaign-admin-form input{width:100%;padding:12px;border:1px solid #d9d0e9;border-radius:12px;background:#fff;font:inherit;min-height:46px}.campaign-admin-form .btn{min-height:46px;white-space:nowrap}.campaign-admin-note{font-size:12px;color:var(--muted);margin:14px 0 0}@media(max-width:800px){.campaign-admin-form{grid-template-columns:1fr 1fr}.campaign-admin-form .btn{grid-column:1/-1}}@media(max-width:650px){.homepage-manager-shortcuts{grid-template-columns:1fr}.homepage-manager-shortcut{padding:17px}}@media(max-width:520px){.campaign-admin-card{padding:18px}.campaign-admin-form{grid-template-columns:1fr}.campaign-admin-form .btn{grid-column:auto;width:100%}.campaign-admin-heading{gap:10px}.campaign-admin-icon{flex-basis:42px;height:42px}}</style>
    """, campaign=campaign, csrf_token_value=get_csrf_token())
    return page("Homepage Content Manager", content)


@app.route("/admin/why-choose-eli-video", methods=["GET", "POST"])
@admin_required
def admin_why_choose_video():
    """Manage the single homepage Why Choose ELI video via URL or local upload."""
    if request.method == "POST":
        # Delete the currently published Why Choose ELI video without requiring a replacement.
        if request.form.get("action") == "delete_video":
            with get_db() as conn:
                all_vids = conn.execute(
                    "SELECT id, media_url FROM homepage_blocks WHERE media_type='video'"
                ).fetchall()
                if all_vids:
                    for v_row in all_vids:
                        delete_local_static_file(v_row["media_url"])
                    conn.execute("DELETE FROM homepage_blocks WHERE media_type='video'")
                    conn.commit()
                    flash("Why Choose ELI video permanently deleted from the database and server files.")
                else:
                    flash("There is no published Why Choose ELI video to delete.")
            return redirect(url_for("admin_why_choose_video"))

        description = request.form.get("description", "").strip()
        auto_play_visible = 1 if request.form.get("auto_play_visible") == "on" else 0
        uploaded = request.files.get("video_file")
        media_url = ""
        try:
            if uploaded and uploaded.filename:
                from werkzeug.utils import secure_filename
                original = secure_filename(uploaded.filename)
                ext = original.rsplit(".", 1)[-1].lower() if "." in original else ""
                if ext not in ALLOWED_WHY_VIDEO_EXTENSIONS:
                    raise ValueError("Unsupported video format. Upload MP4, WEBM, OGG, MOV, or M4V.")
                os.makedirs(WHY_VIDEO_UPLOAD_DIR, exist_ok=True)
                stored_name = f"why-choose-{uuid.uuid4().hex}.{ext}"
                video_path = os.path.join(WHY_VIDEO_UPLOAD_DIR, stored_name)
                uploaded.save(video_path)
                # Supports large multi-minute / multi-gigabyte videos without artificial 500 MB restriction
                media_url = url_for("static", filename="why_choose_videos/" + stored_name)
            else:
                media_url = safe_video_url(request.form.get("media_url", ""))
                if not media_url:
                    raise ValueError("Choose a video file from your computer or enter a video URL.")
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with get_db() as conn:
                existing = conn.execute("SELECT id, media_url FROM homepage_blocks WHERE media_type='video' ORDER BY position ASC, id DESC LIMIT 1").fetchone()
                conn.execute("UPDATE homepage_blocks SET published=0 WHERE media_type='video'")
                if existing:
                    if existing["media_url"] and existing["media_url"] != media_url:
                        delete_local_static_file(existing["media_url"])
                    conn.execute("UPDATE homepage_blocks SET title=?, description=?, media_type='video', media_url=?, image_filename=NULL, position=0, published=1, auto_play_visible=?, updated_at=? WHERE id=?", ("Why Choose ELI Video", description, media_url, auto_play_visible, now, existing["id"]))
                else:
                    conn.execute("INSERT INTO homepage_blocks(title,description,media_type,media_url,image_filename,button_text,button_url,media_width,media_align,position,published,created_at,updated_at,auto_play_visible) VALUES (?, ?, 'video', ?, NULL, NULL, NULL, 100, 'center', 0, 1, ?, ?, ?)", ("Why Choose ELI Video", description, media_url, now, now, auto_play_visible))
                conn.commit()
            flash("Why Choose ELI video uploaded and published." if uploaded and uploaded.filename else "Why Choose ELI video published on the homepage.")
            return redirect(url_for("admin_why_choose_video"))
        except ValueError as exc:
            flash(str(exc))

    with get_db() as conn:
        video = conn.execute("SELECT * FROM homepage_blocks WHERE media_type='video' AND published=1 ORDER BY position ASC, id DESC LIMIT 1").fetchone()
    content = render_template_string(r"""
    <section class="hero"><div class="kicker">Homepage Media</div><h1>Why Choose ELI Video</h1><p>Upload a video from your computer or publish a YouTube, Vimeo, or direct video link.</p><div class="actions"><a class="btn btn-purple" href="{{ url_for('admin_homepage') }}">← Back to Homepage Manager</a><a class="btn btn-yellow" href="{{ url_for('home') }}" target="_blank">Preview Homepage ↗</a></div></section>
    <section class="card why-video-editor"><h2>Upload from your computer</h2><p class="muted">Supported formats: MP4, WEBM, OGG, MOV, M4V. High-capacity video upload enabled (supports long multi-minute HD videos of any size).</p><form method="post" enctype="multipart/form-data" class="why-video-form"><input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}"><div class="field"><label for="why-video-file">Choose video file</label><input id="why-video-file" name="video_file" type="file" accept="video/mp4,video/webm,video/ogg,video/quicktime,.m4v"></div><div class="upload-divider"><span>OR USE A VIDEO LINK</span></div><div class="field"><label for="why-video-url">YouTube / Vimeo / Video URL</label><input id="why-video-url" name="media_url" type="text" value="{{ video.media_url if video and not video.media_url.startswith('/static/why_choose_videos/') else '' }}" placeholder="Paste any YouTube link (watch, youtu.be, Shorts) or Vimeo link"><small>If you select a video file above, it takes priority over the URL. Otherwise paste any YouTube or Vimeo link here.</small></div><div class="field"><label for="why-video-description">Short description (optional)</label><textarea id="why-video-description" name="description" rows="3" placeholder="A short introduction to ELI Institute">{{ video.description if video else '' }}</textarea></div><div class="field why-video-autoplay-option"><label><input type="checkbox" name="auto_play_visible" {% if not video or video.auto_play_visible %}checked{% endif %}> Automatically play while visible</label><small>When enabled, uploaded or direct video files play muted when most of the video is visible and pause when the visitor scrolls away. Visitors can still use the video controls.</small></div><div class="actions"><button class="btn btn-yellow" type="submit">Upload &amp; Publish Video</button></div></form>{% if video %}<p class="video-current-status">✓ A video is currently published on the homepage.</p><form method="post" class="why-video-delete-form" data-confirm-title="Delete current homepage video?" data-confirm-message="The Why Choose ELI video will be removed from the public homepage immediately." data-confirm-note="You can upload or link a new video anytime." data-confirm-btn="Delete Video"><input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}"><input type="hidden" name="action" value="delete_video"><button class="btn btn-danger" type="submit">🗑 Delete Current Video</button></form>{% else %}<p class="muted">No video is currently published.</p>{% endif %}</section>
    <style>.why-video-editor{max-width:900px;padding:28px}.why-video-form{display:grid;gap:18px}.why-video-form .field{display:grid;gap:8px}.why-video-form input,.why-video-form textarea{width:100%;padding:13px 14px;border:1px solid #d9d0e9;border-radius:12px;background:#fff;font:inherit}.why-video-form input[type=file]{padding:15px;background:#faf7ff}.why-video-autoplay-option label{display:flex;align-items:center;gap:10px;font-weight:750}.why-video-autoplay-option input[type=checkbox]{width:18px;height:18px;accent-color:#5d2d86}.why-video-form input:focus,.why-video-form textarea:focus{outline:3px solid #eee4ff;border-color:#8b69bd}.why-video-form small{color:var(--muted);line-height:1.6}.upload-divider{text-align:center;color:var(--muted);font-size:12px;font-weight:800;letter-spacing:1px}.video-current-status{margin-top:20px;padding:12px 15px;border-radius:12px;background:#eaf8ef;color:#167343;font-weight:700}.why-video-delete-form{margin-top:12px}.why-video-delete-form .btn-danger{border:0;border-radius:12px;padding:12px 18px;background:#b42318;color:#fff;font:inherit;font-weight:800;cursor:pointer}.why-video-delete-form .btn-danger:hover{background:#8f1c13}</style>
    """, video=video, csrf_token_value=get_csrf_token())
    return page("Why Choose ELI Video", content)


@app.route("/news")
def news_events():
    now_iso_min = datetime.now().strftime("%Y-%m-%d %H:%M")
    ev_cfg = get_events_page_settings()
    with get_db() as conn:
        conn.execute(
            """UPDATE announcements
               SET published = 1
               WHERE published = 0
                 AND TRIM(COALESCE(schedule_publish_at, '')) != ''
                 AND REPLACE(SUBSTR(TRIM(schedule_publish_at), 1, 16), 'T', ' ') <= ?""",
            (now_iso_min,),
        )
        conn.commit()
        posts = conn.execute(
            """SELECT * FROM announcements WHERE published = 1
               ORDER BY COALESCE(is_featured, 0) DESC,
                        COALESCE(sort_order, 0) ASC,
                        CASE WHEN event_date IS NULL OR TRIM(event_date) = '' THEN 1 ELSE 0 END ASC,
                        event_date DESC, created_at DESC, id DESC"""
        ).fetchall()
    content = render_template_string(r"""
      <section class="hero page-intro eli-events-hero">
        <div class="eli-events-hero-orb orb-a" aria-hidden="true"></div>
        <div class="eli-events-hero-orb orb-b" aria-hidden="true"></div>
        <div class="eli-events-hero-inner">
          <span class="eli-events-live-pill"><i class="pulse-dot"></i> {{ ev_cfg.hero_pill }}</span>
          <h1>{{ ev_cfg.hero_title }}</h1>
          <p>{{ ev_cfg.hero_subtitle }}</p>
          <div class="eli-events-hero-badges">
            {% if ev_cfg.badge_1 %}<span>{{ ev_cfg.badge_1 }}</span>{% endif %}
            {% if ev_cfg.badge_2 %}<span>{{ ev_cfg.badge_2 }}</span>{% endif %}
            {% if ev_cfg.badge_3 %}<span>{{ ev_cfg.badge_3 }}</span>{% endif %}
          </div>
        </div>
      </section>

      {% if posts %}
      <section class="eli-events-section no-scroll-hide" aria-label="Latest news and events">
        <!-- Interactive Filter & Search Bar (Show/Hide Controlled from Admin) -->
        {% if ev_cfg.show_filter_tabs or ev_cfg.show_search_bar %}
        <div class="eli-events-control-bar">
          {% if ev_cfg.show_filter_tabs %}
          <div class="eli-events-tabs" role="tablist" aria-label="Filter announcements">
            <button type="button" class="eli-event-tab is-active" data-event-filter="all">All Events ({{ posts|length }})</button>
            <button type="button" class="eli-event-tab" data-event-filter="dated">📅 Scheduled Events</button>
            <button type="button" class="eli-event-tab" data-event-filter="media">🎬 Video Events</button>
          </div>
          {% endif %}
          {% if ev_cfg.show_search_bar %}
          <div class="eli-events-search-box">
            <svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><line x1="20" y1="20" x2="16.35" y2="16.35"></line></svg>
            <input type="search" id="eli-events-filter-input" placeholder="Search events or workshops..." aria-label="Search events">
          </div>
          {% endif %}
        </div>
        {% endif %}

        <!-- Unified, Non-Duplicated Animated Events Grid (Each Event Appears Exactly Once) -->
        <div class="eli-events-track" id="eli-events-track">
          {% for post in posts %}
          <article class="card news-card eli-event-slide" style="--card-idx:{{ loop.index0 }}" data-event-item data-has-date="{{ 'yes' if post.event_date else 'no' }}" data-has-media="{{ 'yes' if post.video_url else 'no' }}" data-search-text="{{ (post.title ~ ' ' ~ post.description)|lower }}">
            <div class="eli-event-media-wrap">
              {% if post.video_url %}
                {% if post.video_url.split('?')[0].lower().endswith(('.mp4', '.webm', '.ogg', '.mov', '.m4v')) %}
                  <video controls playsinline preload="metadata" src="{{ post.video_url }}">Your browser does not support video playback.</video>
                {% else %}
                  <div class="news-video-frame"><iframe src="{{ post.video_url }}" title="{{ post.title }}" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>
                {% endif %}
              {% elif post.image_filename %}
                <img class="news-image" src="{{ url_for('static', filename='news_uploads/' ~ post.image_filename) }}" alt="{{ post.title }}" loading="lazy">
              {% else %}
                <div class="eli-event-fallback-banner">
                  <span>✦ ELI INSTITUTE BISKRA</span>
                </div>
              {% endif %}

              {% if post.is_featured or loop.first %}
                <span class="eli-latest-ribbon">{{ '⭐ FEATURED EVENT' if post.is_featured else '✦ LATEST HIGHLIGHT' }}</span>
              {% endif %}

              <div class="eli-floating-badges-row">
                {% if post.event_date %}
                  <span class="eli-floating-date-badge">📅 {{ post.event_date }}{% if post.event_time %} · ⏰ {{ post.event_time }}{% endif %}</span>
                {% else %}
                  <span class="eli-floating-date-badge">📣 {{ post.event_category or 'Official Update' }}</span>
                {% endif %}
                {% if post.video_url %}
                  <span class="eli-floating-video-badge">🎬 Video</span>
                {% elif post.image_filename %}
                  <span class="eli-floating-poster-badge">🖼️ Poster</span>
                {% endif %}
              </div>
            </div>

            <div class="news-card-body">
              <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
                <span class="eli-event-kicker">{{ post.event_category or 'ELI Institute Event' }}</span>
                {% if post.event_location %}<span style="font-size:11.5px;font-weight:750;color:#5f5270">· 📍 {{ post.event_location }}</span>{% endif %}
                {% if post.event_organizer %}<span style="font-size:11.5px;font-weight:750;color:#47257A">· 🎙️ {{ post.event_organizer }}</span>{% endif %}
                {% if post.event_seats_info %}<span class="pill" style="font-size:11px;padding:3px 9px;background:#f3ebfc;color:#47257A">👥 {{ post.event_seats_info }}</span>{% endif %}
                {% if post.event_price_badge %}<span class="pill" style="font-size:11px;padding:3px 9px;background:#e9f8ef;color:#176b3a;font-weight:850">🎟️ {{ post.event_price_badge }}</span>{% endif %}
              </div>
              <h2>{{ post.title }}</h2>
              <p class="news-description eli-event-summary">{{ post.description }}</p>
              <div class="eli-event-card-actions">
                <button class="btn btn-purple eli-event-more" type="button" data-event-open="{{ loop.index0 }}">Read Full Details →</button>
                {% if post.external_url %}
                  <a class="eli-external-pill" href="{{ post.external_url }}" target="_blank" rel="noopener noreferrer">{{ post.cta_label or 'Event Link ↗' }}</a>
                {% endif %}
              </div>
            </div>

            <!-- Smooth Glass Modal for Full Event Details -->
            <div class="eli-event-full-content" id="eli-event-full-{{ loop.index0 }}" hidden>
              <div class="eli-event-modal-backdrop" data-event-close></div>
              <section class="eli-event-modal" role="dialog" aria-modal="true" aria-labelledby="eli-event-modal-title-{{ loop.index0 }}">
                <button class="eli-event-close" type="button" aria-label="Close details" data-event-close>×</button>
                <div class="eli-event-meta-row" style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px">
                  {% if post.event_date %}<span class="news-date">📅 {{ post.event_date }}</span>{% endif %}
                  {% if post.event_time %}<span class="news-date">⏰ {{ post.event_time }}</span>{% endif %}
                  {% if post.event_location %}<span class="news-date">📍 {{ post.event_location }}</span>{% endif %}
                  <span class="eli-event-category-tag">{{ post.event_category or 'ELI Institute Biskra' }}</span>
                </div>
                <h2 id="eli-event-modal-title-{{ loop.index0 }}">{{ post.title }}</h2>
                {% if post.video_url %}
                  <div class="eli-event-detail-media">
                    {% if post.video_url.split('?')[0].lower().endswith(('.mp4', '.webm', '.ogg', '.mov', '.m4v')) %}
                      <video controls playsinline preload="metadata" src="{{ post.video_url }}">Your browser does not support video playback.</video>
                    {% else %}
                      <div class="news-video-frame"><iframe src="{{ post.video_url }}" title="{{ post.title }}" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>
                    {% endif %}
                  </div>
                {% endif %}
                {% if post.image_filename %}
                  <img class="eli-event-detail-image" src="{{ url_for('static', filename='news_uploads/' ~ post.image_filename) }}" alt="{{ post.title }}">
                {% endif %}
                <div class="eli-event-detail-description">{{ post.description }}</div>
                <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:22px;padding-top:16px;border-top:1px solid #eee5f8">
                  {% if post.external_url %}<a class="btn btn-yellow" href="{{ post.external_url }}" target="_blank" rel="noopener noreferrer">{{ post.cta_label or "Open Event Link ↗" }}</a>{% endif %}
                  <a class="btn btn-purple" href="{{ url_for('courses') }}">Explore Our Courses →</a>
                </div>
              </section>
            </div>
          </article>
          {% endfor %}
        </div>

        <div id="eli-events-empty-filter" hidden style="text-align:center;padding:42px 24px;margin-top:20px;border-radius:22px;background:#fff;border:1.5px dashed #d8c8ee">
          <div style="font-size:32px;margin-bottom:8px">🔍</div>
          <h3 style="margin:0 0 6px;color:var(--purple)">No matching events found</h3>
          <p class="muted" style="margin:0">Try clearing your search filter or switching to "All Events".</p>
        </div>
      </section>
      {% else %}
      <section class="card empty-news">
        <div class="empty-news-badge">📣</div>
        <h2>Exciting Events Are on the Way!</h2>
        <p class="muted">We are preparing new workshops, speaking clubs, and course announcements at ELI Institute. Follow our Instagram or explore our courses while you wait.</p>
        <div style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:22px">
          <a class="btn btn-yellow" href="{{ url_for('courses') }}">Explore Courses →</a>
          <a class="btn btn-purple" href="https://www.instagram.com/elibiskra/" target="_blank" rel="noopener">Follow @elibiskra ↗</a>
        </div>
      </section>
      {% endif %}

      <!-- Community Call-to-Action Banner (Editable & Show/Hide Controlled from Admin) -->
      {% if ev_cfg.show_instagram_banner %}
      <section class="eli-events-community-banner">
        <div>
          <span class="kicker">{{ ev_cfg.banner_kicker }}</span>
          <h2>{{ ev_cfg.banner_title }}</h2>
          <p>{{ ev_cfg.banner_subtitle }}</p>
        </div>
        <div style="display:flex;gap:12px;flex-wrap:wrap">
          {% if ev_cfg.banner_cta_text and ev_cfg.banner_cta_url %}
            <a class="btn btn-yellow" href="{{ ev_cfg.banner_cta_url }}" target="_blank" rel="noopener noreferrer">{{ ev_cfg.banner_cta_text }}</a>
          {% endif %}
          <a class="btn" style="background:rgba(255,255,255,.15);color:#fff;border:1px solid rgba(255,255,255,.35)" href="{{ url_for('contact') }}">Contact Our Team →</a>
        </div>
      </section>
      {% endif %}

      <style>
        .eli-events-hero{position:relative;isolation:isolate;overflow:hidden;padding:clamp(36px,4.5vw,58px) clamp(24px,4vw,52px)!important;background:linear-gradient(125deg,#240d47 0%,#4d2a87 55%,#6b3fa0 100%);border-radius:28px;box-shadow:0 22px 54px rgba(40,16,79,.22)}
        .eli-events-hero-orb{position:absolute;border-radius:50%;filter:blur(50px);opacity:.38;pointer-events:none;z-index:-1;animation:eliEventOrb 8s ease-in-out infinite alternate}
        .eli-events-hero-orb.orb-a{width:260px;height:260px;top:-80px;left:-60px;background:radial-gradient(circle,#ffde00,transparent 70%)}
        .eli-events-hero-orb.orb-b{width:320px;height:320px;bottom:-110px;right:-50px;background:radial-gradient(circle,#f20b59,#a463f2,transparent 70%);animation-delay:-4s}
        @keyframes eliEventOrb{0%{transform:translate3d(0,0,0) scale(1)}100%{transform:translate3d(24px,18px,0) scale(1.12)}}
        .eli-events-hero-inner{max-width:820px;margin:0 auto;text-align:center}
        .eli-events-live-pill{display:inline-flex;align-items:center;gap:8px;padding:7px 16px;border-radius:999px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.28);color:#ffde00;font-size:11px;font-weight:900;letter-spacing:1.5px;margin-bottom:14px;backdrop-filter:blur(8px)}
        .eli-events-live-pill .pulse-dot{width:8px;height:8px;border-radius:50%;background:#ffde00;box-shadow:0 0 0 0 rgba(255,222,0,.7);animation:eliDotPulse 2s infinite}
        @keyframes eliDotPulse{0%{box-shadow:0 0 0 0 rgba(255,222,0,.7)}70%{box-shadow:0 0 0 9px rgba(255,222,0,0)}100%{box-shadow:0 0 0 0 rgba(255,222,0,0)}}
        .eli-events-hero h1{margin:0 0 12px;font-size:clamp(30px,4.2vw,52px);line-height:1.1}
        .eli-events-hero p{margin:0 auto 22px;max-width:650px;font-size:clamp(15.5px,1.25vw,18.5px);color:rgba(255,255,255,.92)}
        .eli-events-hero-badges{display:flex;justify-content:center;gap:10px;flex-wrap:wrap}
        .eli-events-hero-badges span{padding:8px 15px;border-radius:999px;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.2);color:#fff;font-size:12.5px;font-weight:750;backdrop-filter:blur(6px)}

        .eli-events-section{max-width:1380px;margin:28px auto 48px}
        .eli-events-control-bar{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;padding:14px 20px;margin-bottom:28px;border-radius:20px;background:#fff;border:1.5px solid #e5d8f4;box-shadow:0 10px 28px rgba(48,16,91,.06)}
        .eli-events-tabs{display:flex;gap:8px;flex-wrap:wrap}
        .eli-event-tab{padding:10px 18px;border-radius:999px;border:1px solid #e5d8f4;background:#faf7ff;color:#4d2a87;font:inherit;font-size:13px;font-weight:800;cursor:pointer;transition:all .22s ease}
        .eli-event-tab:hover{background:#f0e6fc;transform:translateY(-2px)}
        .eli-event-tab.is-active{background:linear-gradient(135deg,#4d2a87,#6d3fb3);color:#fff;border-color:transparent;box-shadow:0 6px 18px rgba(77,42,135,.24)}
        .eli-events-search-box{display:flex;align-items:center;gap:9px;padding:6px 14px;border-radius:999px;border:1px solid #dfd2f0;background:#fcfaff;min-width:250px;flex:0 1 320px;transition:border-color .2s,box-shadow .2s}
        .eli-events-search-box:focus-within{border-color:#5d2d86;box-shadow:0 0 0 3px rgba(93,45,134,.12)}
        .eli-events-search-box svg{color:#6a3ea1;flex-shrink:0}
        .eli-events-search-box input{border:0;background:transparent!important;outline:none;width:100%;font-size:13.5px;min-height:32px;padding:4px 0;color:var(--ink)}

        /* Responsive 16:9 Video Frame */
        .news-video-frame{position:relative;width:100%;aspect-ratio:16/9;background:#140926;overflow:hidden}
        .news-video-frame iframe{position:absolute;inset:0;width:100%;height:100%;border:0;display:block}

        /* Organized Vertical Editorial Stack with Smooth Hover Expansion & Focus */
        .eli-events-track{display:flex;flex-direction:column;gap:24px;max-width:1100px;margin:0 auto}
        .eli-event-slide{
          position:relative;
          width:100%;
          min-width:0;
          padding:0!important;
          margin:0!important;
          overflow:hidden;
          display:grid;
          grid-template-columns:minmax(290px,0.92fr) minmax(0,1.35fr);
          align-items:stretch;
          border:1.5px solid #e4d8f3;
          border-radius:26px;
          background:linear-gradient(145deg,#ffffff 0%,#fcf9ff 100%);
          box-shadow:0 12px 32px rgba(45,24,69,.07);
          animation:eliEventCardReveal .58s cubic-bezier(.22,1,.36,1) calc(var(--card-idx, 0) * 0.08s) both;
          transition:transform .42s cubic-bezier(.22,1,.36,1),box-shadow .42s ease,border-color .32s ease,opacity .32s ease,background .32s ease;
        }
        @keyframes eliEventCardReveal{
          from{opacity:0;transform:translateY(26px) scale(.97)}
          to{opacity:1;transform:translateY(0) scale(1)}
        }
        .eli-events-track:hover .eli-event-slide:not(:hover){
          opacity:0.86;
          transform:scale(0.992);
        }
        .eli-event-slide:hover{
          transform:translateY(-6px) scale(1.024);
          border-color:var(--yellow,#ffde00);
          background:#ffffff;
          box-shadow:0 28px 64px rgba(40,16,79,.22),0 0 0 3px rgba(255,222,0,.28);
          z-index:5;
        }
        .eli-event-slide .eli-event-summary{
          display:-webkit-box;
          -webkit-line-clamp:3;
          -webkit-box-orient:vertical;
          overflow:hidden;
          transition:all .35s ease;
        }
        .eli-event-slide:hover .eli-event-summary{
          -webkit-line-clamp:unset;
          color:#28104f;
        }
        .eli-event-media-wrap{position:relative;aspect-ratio:16/10;width:100%;overflow:hidden;background:#1e0f36;display:flex;align-items:center;justify-content:center}
        .eli-event-media-wrap .news-image,.eli-event-media-wrap video{display:block;width:100%!important;height:100%;object-fit:cover;transition:transform .65s cubic-bezier(.22,1,.36,1)}
        .eli-event-media-wrap .news-video-frame{height:100%;aspect-ratio:auto}
        .eli-event-slide:hover .eli-event-media-wrap .news-image{transform:scale(1.07)}
        .eli-event-fallback-banner{width:100%;height:100%;display:grid;place-items:center;background:linear-gradient(135deg,#381966,#673ab7);color:var(--yellow);font-weight:900;letter-spacing:1.8px;font-size:16px}
        .eli-latest-ribbon{position:absolute;top:14px;left:14px;z-index:2;padding:6px 13px;border-radius:999px;background:var(--yellow,#ffde00);color:#28104f;font-size:10.5px;font-weight:900;letter-spacing:1px;box-shadow:0 6px 18px rgba(0,0,0,.24)}
        .eli-floating-badges-row{position:absolute;bottom:12px;left:12px;right:12px;display:flex;justify-content:space-between;align-items:center;gap:8px;pointer-events:none;z-index:2}
        .eli-floating-date-badge{padding:6px 12px;border-radius:999px;background:rgba(40,16,79,.9);color:#ffde00;border:1px solid rgba(255,222,0,.5);font-size:11.5px;font-weight:850;box-shadow:0 6px 16px rgba(0,0,0,.22);backdrop-filter:blur(6px)}
        .eli-floating-video-badge{padding:5px 11px;border-radius:999px;background:#ffde00;color:#28104f;font-size:11px;font-weight:900;box-shadow:0 6px 16px rgba(0,0,0,.22)}
        .eli-floating-poster-badge{padding:5px 11px;border-radius:999px;background:rgba(255,255,255,.92);color:#28104f;font-size:11px;font-weight:850;box-shadow:0 6px 16px rgba(0,0,0,.18)}

        .news-card-body{padding:24px 25px 25px;display:flex;flex-direction:column;gap:10px;flex:1;min-width:0}
        .eli-event-kicker{font-size:11px;font-weight:850;letter-spacing:1.1px;text-transform:uppercase;color:#7e57c2}
        .news-card h2{margin:0;color:var(--purple-dark);font-family:Georgia,serif;font-size:clamp(20px,1.8vw,24px);line-height:1.28}
        .news-description{white-space:pre-line;line-height:1.68;color:var(--muted);margin:0 0 8px;font-size:14.4px;flex:1}
        .news-date{display:inline-flex;align-items:center;gap:8px;width:max-content;max-width:100%;padding:7px 13px;border-radius:999px;background:#f2ebfb;color:var(--purple);font-size:12.5px;font-weight:850}
        .eli-event-category-tag{padding:6px 12px;border-radius:999px;background:#fff4c2;color:#6b4e00;font-size:11.5px;font-weight:850}
        .eli-event-card-actions{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-top:auto;padding-top:14px;border-top:1px solid #f0e8fa}
        .eli-external-pill{padding:9px 14px;border-radius:12px;background:#f5f0fc;color:var(--purple);font-size:12.5px;font-weight:800;text-decoration:none;transition:background .2s,transform .2s}
        .eli-external-pill:hover{background:var(--yellow);color:#28104f;transform:translateY(-2px)}

        /* Modal */
        .eli-event-full-content[hidden]{display:none}
        .eli-event-full-content:not([hidden]){position:fixed;inset:0;z-index:10000;display:grid;place-items:center;padding:22px}
        .eli-event-modal-backdrop{position:absolute;inset:0;background:rgba(20,8,36,.75);backdrop-filter:blur(8px)}
        .eli-event-modal{position:relative;z-index:1;width:min(840px,100%);max-height:min(88vh,900px);overflow:auto;background:#fff;border:1px solid #e6daf5;border-radius:26px;padding:clamp(24px,4vw,44px);box-shadow:0 30px 100px rgba(13,5,25,.42);animation:eliEventModalIn .26s cubic-bezier(.22,1,.36,1)}
        .eli-event-modal h2{font-family:Georgia,serif;font-size:clamp(24px,2.8vw,34px);line-height:1.2;margin:6px 48px 18px 0;color:var(--purple-dark)}
        .eli-event-detail-image{display:block;width:100%;max-height:440px;object-fit:cover;border-radius:18px;margin:8px 0 22px;background:#f2edf7}
        .eli-event-detail-media{margin:8px 0 22px;border-radius:18px;overflow:hidden;background:#160c22}
        .eli-event-detail-media video{display:block;width:100%;max-height:440px;background:#160c22}
        .eli-event-detail-description{white-space:pre-line;line-height:1.85;color:var(--ink);font-size:15.5px;margin:0 0 20px}
        .eli-event-close{position:absolute;right:18px;top:18px;width:42px;height:42px;border:1px solid #e8dff1;border-radius:50%;background:#f7f3fb;color:var(--purple);font-size:28px;line-height:1;cursor:pointer;transition:transform .2s ease,background .2s ease}
        .eli-event-close:hover{transform:rotate(90deg);background:var(--yellow);color:#28104f}

        .empty-news{text-align:center;max-width:740px;margin:32px auto;padding:52px 32px;border:1px solid #e7dcf3;border-radius:26px}
        .empty-news-badge{width:68px;height:68px;margin:0 auto 16px;border-radius:22px;display:grid;place-items:center;background:#f3eafa;font-size:32px}
        .eli-events-community-banner{display:flex;align-items:center;justify-content:space-between;gap:24px;flex-wrap:wrap;padding:clamp(26px,4vw,42px);margin-top:36px;border-radius:26px;background:linear-gradient(125deg,#34155c,#5d2d86 60%,#7b47aa);color:#fff;box-shadow:0 18px 42px rgba(52,21,92,.18)}
        .eli-events-community-banner h2{color:#fff;margin:6px 0 8px;font-size:clamp(24px,2.8vw,34px)}
        .eli-events-community-banner p{color:rgba(255,255,255,.9);margin:0;max-width:580px;line-height:1.65}

        @keyframes eliEventModalIn{from{opacity:0;transform:translateY(14px) scale(.98)}to{opacity:1;transform:translateY(0) scale(1)}}
        @media(max-width:780px){.eli-event-slide{grid-template-columns:1fr}.eli-events-search-box{width:100%;flex:1 1 100%}}
      </style>
      <script>
      (() => {
        document.querySelectorAll('[data-event-open]').forEach(button => {
          button.addEventListener('click', () => {
            const panel = document.getElementById('eli-event-full-' + button.dataset.eventOpen);
            if (panel) { panel.hidden = false; document.body.style.overflow = 'hidden'; }
          });
        });
        document.querySelectorAll('[data-event-close]').forEach(button => {
          button.addEventListener('click', () => {
            const panel = button.closest('.eli-event-full-content');
            if (panel) { panel.hidden = true; document.body.style.overflow = ''; }
          });
        });
        document.addEventListener('keydown', event => {
          if (event.key === 'Escape') {
            document.querySelectorAll('.eli-event-full-content:not([hidden])').forEach(panel => { panel.hidden = true; });
            document.body.style.overflow = '';
          }
        });

        const tabs = document.querySelectorAll('[data-event-filter]');
        const searchInput = document.getElementById('eli-events-filter-input');
        const items = document.querySelectorAll('[data-event-item]');
        const emptyBox = document.getElementById('eli-events-empty-filter');
        let currentFilter = 'all';

        function applyFilters() {
          const query = (searchInput ? searchInput.value : '').trim().toLowerCase();
          let visibleCount = 0;
          items.forEach(item => {
            const matchesTab =
              currentFilter === 'all' ||
              (currentFilter === 'dated' && item.dataset.hasDate === 'yes') ||
              (currentFilter === 'media' && item.dataset.hasMedia === 'yes');
            const matchesQuery = !query || (item.dataset.searchText || '').includes(query);
            const show = (matchesTab && matchesQuery);
            item.style.display = show ? '' : 'none';
            if (show) visibleCount++;
          });
          if (emptyBox) emptyBox.hidden = (visibleCount > 0);
        }

        tabs.forEach(tab => {
          tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('is-active'));
            tab.classList.add('is-active');
            currentFilter = tab.dataset.eventFilter || 'all';
            applyFilters();
          });
        });
        if (searchInput) {
          searchInput.addEventListener('input', applyFilters);
        }
      })();
      </script>
    """, posts=posts, ev_cfg=ev_cfg)
    return page("News & Events", content)


@app.route("/admin/news", methods=["GET", "POST"])
@admin_required
def admin_news():
    """Complete Admin Control Center for Events, Scheduled Events, Workshops & Announcements + Events Page Customization."""
    os.makedirs(NEWS_UPLOAD_DIR, exist_ok=True)
    now_iso_min = datetime.now().strftime("%Y-%m-%d %H:%M")
    with get_db() as conn:
        conn.execute(
            """UPDATE announcements
               SET published = 1
               WHERE published = 0
                 AND TRIM(COALESCE(schedule_publish_at, '')) != ''
                 AND REPLACE(SUBSTR(TRIM(schedule_publish_at), 1, 16), 'T', ' ') <= ?""",
            (now_iso_min,),
        )
        conn.commit()

    edit_id = request.args.get("edit", type=int)
    editing = None
    if edit_id:
        with get_db() as conn:
            editing = conn.execute("SELECT * FROM announcements WHERE id = ?", (edit_id,)).fetchone()
        if editing is None:
            abort(404)

    if request.method == "POST":
        action = request.form.get("action", "save")
        post_id = request.form.get("post_id", type=int)

        if action == "save_events_page_settings":
            hero_pill = (request.form.get("hero_pill") or "").strip()[:120] or "ELI INSTITUTE · COMMUNITY & UPDATES"
            hero_title = (request.form.get("hero_title") or "").strip()[:180] or "News, Workshops & Institute Events"
            hero_subtitle = (request.form.get("hero_subtitle") or "").strip()[:500]
            badge_1 = (request.form.get("badge_1") or "").strip()[:80]
            badge_2 = (request.form.get("badge_2") or "").strip()[:80]
            badge_3 = (request.form.get("badge_3") or "").strip()[:80]
            show_filter_tabs = 1 if request.form.get("show_filter_tabs") == "1" else 0
            show_search_bar = 1 if request.form.get("show_search_bar") == "1" else 0
            show_instagram_banner = 1 if request.form.get("show_instagram_banner") == "1" else 0
            banner_kicker = (request.form.get("banner_kicker") or "").strip()[:100]
            banner_title = (request.form.get("banner_title") or "").strip()[:160]
            banner_subtitle = (request.form.get("banner_subtitle") or "").strip()[:400]
            banner_cta_text = (request.form.get("banner_cta_text") or "").strip()[:80]
            banner_cta_url = (request.form.get("banner_cta_url") or "").strip()[:300]
            with get_db() as conn:
                conn.execute(
                    """UPDATE events_page_settings
                       SET hero_pill=?, hero_title=?, hero_subtitle=?, badge_1=?, badge_2=?, badge_3=?,
                           show_filter_tabs=?, show_search_bar=?, show_instagram_banner=?,
                           banner_kicker=?, banner_title=?, banner_subtitle=?, banner_cta_text=?, banner_cta_url=?
                       WHERE id=1""",
                    (hero_pill, hero_title, hero_subtitle, badge_1, badge_2, badge_3,
                     show_filter_tabs, show_search_bar, show_instagram_banner,
                     banner_kicker, banner_title, banner_subtitle, banner_cta_text, banner_cta_url),
                )
                conn.commit()
            flash("✓ Events Page Header, Badges, Filter Controls & Community Banner saved!", "success")
            return redirect(url_for("admin_news"))

        if action == "delete":
            with get_db() as conn:
                row = conn.execute("SELECT image_filename, video_url FROM announcements WHERE id = ?", (post_id,)).fetchone()
                if row:
                    conn.execute("DELETE FROM announcements WHERE id = ?", (post_id,))
                    conn.commit()
            if row and row["image_filename"]:
                try: os.remove(os.path.join(NEWS_UPLOAD_DIR, row["image_filename"]))
                except OSError: pass
            if row and row["video_url"] and str(row["video_url"]).startswith("/static/news_uploads/"):
                try: os.remove(os.path.join(NEWS_UPLOAD_DIR, os.path.basename(row["video_url"])))
                except OSError: pass
            flash("🗑️ Event / announcement permanently deleted.", "info")
            return redirect(url_for("admin_news"))

        if action == "toggle_publish" and post_id:
            with get_db() as conn:
                row = conn.execute("SELECT published, title FROM announcements WHERE id = ?", (post_id,)).fetchone()
                if row:
                    next_pub = 0 if int(row["published"] or 0) == 1 else 1
                    conn.execute(
                        "UPDATE announcements SET published=?, updated_at=? WHERE id=?",
                        (next_pub, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), post_id),
                    )
                    conn.commit()
                    flash(
                        f"✓ '{row['title']}' is now {'PUBLISHED on the Events page' if next_pub == 1 else 'moved to DRAFTS (hidden)'}.",
                        "success" if next_pub == 1 else "info",
                    )
            return redirect(url_for("admin_news"))

        if action == "toggle_featured" and post_id:
            with get_db() as conn:
                row = conn.execute("SELECT COALESCE(is_featured, 0) AS feat, title FROM announcements WHERE id = ?", (post_id,)).fetchone()
                if row:
                    next_feat = 0 if int(row["feat"] or 0) == 1 else 1
                    conn.execute("UPDATE announcements SET is_featured=? WHERE id=?", (next_feat, post_id))
                    conn.commit()
                    flash(
                        f"⭐ '{row['title']}' {'pinned as Featured Event' if next_feat == 1 else 'unpinned from Featured'}.",
                        "success",
                    )
            return redirect(url_for("admin_news"))

        if action not in {"save", "publish", "draft", "schedule"}:
            abort(400)
        title = request.form.get("title", "").strip()[:160]
        description = request.form.get("description", "").strip()[:5000]
        event_date = request.form.get("event_date", "").strip()[:25] or None
        event_time = request.form.get("event_time", "").strip()[:80]
        event_location = request.form.get("event_location", "").strip()[:160]
        event_category = request.form.get("event_category", "Scheduled Event").strip()[:80] or "Scheduled Event"
        cta_label = request.form.get("cta_label", "").strip()[:80]
        event_organizer = request.form.get("event_organizer", "").strip()[:120]
        event_seats_info = request.form.get("event_seats_info", "").strip()[:80]
        event_price_badge = request.form.get("event_price_badge", "").strip()[:80]
        sort_order = request.form.get("sort_order", type=int) or 0
        is_featured = 1 if request.form.get("is_featured") == "1" else 0
        schedule_publish_at = (request.form.get("schedule_publish_at") or "").strip()[:25]
        uploaded_video_url = None
        try:
            external_url = validate_external_url(request.form.get("external_url"))
            media_width = max(35, min(100, int(request.form.get("media_width", "100"))))
            media_align = request.form.get("media_align", "center")
            if media_align not in {"left", "center", "right"}:
                media_align = "center"
            if not title or not description:
                raise ValueError("Please enter both an event title and description.")
            if action == "schedule" and not schedule_publish_at:
                raise ValueError("Please choose the Scheduled Publish Date & Time before clicking Schedule Event.")
            uploaded_image = save_news_image(request.files.get("image"))

            video_file = request.files.get("video_file")
            if video_file and video_file.filename:
                v_orig = secure_filename(video_file.filename)
                v_ext = v_orig.rsplit(".", 1)[-1].lower() if "." in v_orig else ""
                if v_ext not in {"mp4", "webm", "ogg", "mov", "m4v"}:
                    raise ValueError("Supported video file formats: MP4, WEBM, OGG, MOV, M4V.")
                stored_vname = f"event_video_{uuid.uuid4().hex[:16]}.{v_ext}"
                video_file.save(os.path.join(NEWS_UPLOAD_DIR, stored_vname))
                uploaded_video_url = url_for("static", filename="news_uploads/" + stored_vname)

            raw_video_link = (request.form.get("video_url") or "").strip()
            video_url_link = safe_video_url(raw_video_link) if raw_video_link else None
        except ValueError as exc:
            flash(str(exc), "error")
            return redirect(url_for("admin_news", edit=post_id) if post_id else url_for("admin_news"))

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if action == "schedule":
            sched_cmp = schedule_publish_at.replace("T", " ")[:16]
            published = 1 if sched_cmp <= now_iso_min else 0
        elif action == "draft":
            published = 0
        else:
            published = 1
            if action == "publish":
                schedule_publish_at = ""

        with get_db() as conn:
            existing = conn.execute("SELECT * FROM announcements WHERE id = ?", (post_id,)).fetchone() if post_id else None
            if post_id and not existing:
                abort(404)
            remove_news_image = request.form.get("remove_news_image") == "1"
            remove_news_video = request.form.get("remove_news_video") == "1"

            if uploaded_image:
                image_filename = uploaded_image
            elif remove_news_image:
                image_filename = None
            else:
                image_filename = existing["image_filename"] if existing else None

            if uploaded_video_url:
                final_video_url = uploaded_video_url
            elif remove_news_video:
                final_video_url = None
            elif video_url_link:
                final_video_url = video_url_link
            else:
                final_video_url = existing["video_url"] if (existing and not raw_video_link) else None

            if existing:
                if existing["video_url"] and existing["video_url"] != final_video_url:
                    delete_local_static_file(existing["video_url"])
                conn.execute(
                    """UPDATE announcements
                       SET title=?, description=?, image_filename=?, external_url=?, event_date=?, published=?,
                           updated_at=?, video_url=?, media_width=?, media_align=?, event_category=?,
                           event_time=?, event_location=?, cta_label=?, event_organizer=?, event_seats_info=?,
                           event_price_badge=?, sort_order=?, is_featured=?, schedule_publish_at=?
                       WHERE id=?""",
                    (title, description, image_filename, external_url, event_date, published, now,
                     final_video_url, media_width, media_align, event_category, event_time,
                     event_location, cta_label, event_organizer, event_seats_info, event_price_badge,
                     sort_order, is_featured, schedule_publish_at, post_id),
                )
                old_image = existing["image_filename"] if (uploaded_image or remove_news_image) else None
            else:
                conn.execute(
                    """INSERT INTO announcements
                       (title, description, image_filename, external_url, event_date, published, created_at,
                        updated_at, video_url, media_width, media_align, event_category, event_time,
                        event_location, cta_label, event_organizer, event_seats_info, event_price_badge,
                        sort_order, is_featured, schedule_publish_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (title, description, image_filename, external_url, event_date, published, now, now,
                     final_video_url, media_width, media_align, event_category, event_time,
                     event_location, cta_label, event_organizer, event_seats_info, event_price_badge,
                     sort_order, is_featured, schedule_publish_at),
                )
                old_image = None
            conn.commit()
        if old_image:
            try: os.remove(os.path.join(NEWS_UPLOAD_DIR, old_image))
            except OSError: pass

        if action == "schedule" and published == 0:
            flash(f"⏰ Event scheduled! It will automatically publish on {schedule_publish_at.replace('T', ' ')}.", "success")
        elif published == 1:
            flash("✓ Event published live to the Events page!", "success")
        else:
            flash("Saved as a hidden draft.", "info")
        return redirect(url_for("admin_news"))

    ev_cfg = get_events_page_settings()
    with get_db() as conn:
        posts = [
            dict(r) for r in conn.execute(
                """SELECT * FROM announcements
                   ORDER BY COALESCE(is_featured, 0) DESC,
                            COALESCE(sort_order, 0) ASC,
                            CASE WHEN event_date IS NULL OR TRIM(event_date) = '' THEN 1 ELSE 0 END ASC,
                            event_date DESC, created_at DESC, id DESC"""
            ).fetchall()
        ]
    published_cnt = sum(1 for p in posts if int(p.get("published") or 0) == 1)
    scheduled_cnt = sum(1 for p in posts if int(p.get("published") or 0) == 0 and (p.get("schedule_publish_at") or "").strip())
    draft_cnt = sum(1 for p in posts if int(p.get("published") or 0) == 0 and not (p.get("schedule_publish_at") or "").strip())

    content = render_template_string(r"""
      <section class="hero">
        <div class="kicker">Admin · Full Events &amp; Schedule Control Center</div>
        <h1>Manage News, Workshops &amp; Scheduled Events</h1>
        <p>Create, edit, schedule, pin featured highlights, publish/hide, or delete any event, and customize every element of the public Events page.</p>
        <div class="actions" style="display:flex;gap:10px;flex-wrap:wrap">
          <a class="btn btn-yellow" href="{{ url_for('news_events') }}" target="_blank">View Live Events Page ↗</a>
          <a class="btn btn-purple" href="{{ url_for('admin') }}">← Back to Admin Dashboard</a>
        </div>
      </section>

      <section class="card">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:10px">
          <div>
            <span class="kicker">{{ '✏️ EDITING EVENT #' ~ editing.id if editing else '➕ CREATE NEW EVENT OR SCHEDULED ANNOUNCEMENT' }}</span>
            <h2 style="margin:4px 0 0">{{ 'Edit Event Details' if editing else 'Add New Event / Scheduled Event' }}</h2>
          </div>
          {% if editing %}
            <a class="btn" href="{{ url_for('admin_news') }}" style="background:#f3ebfc;color:#47257A">＋ Switch to New Event</a>
          {% endif %}
        </div>

        <form method="post" enctype="multipart/form-data" class="news-form" style="margin-top:14px">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          {% if editing %}<input type="hidden" name="post_id" value="{{ editing.id }}">{% endif %}

          <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:14px">
            <div class="field" style="margin:0">
              <label for="news-title">Event Title *</label>
              <input id="news-title" name="title" maxlength="160" required value="{{ editing.title if editing else '' }}" placeholder="e.g. English Speaking Club &amp; Workshop">
            </div>
            <div class="field" style="margin:0">
              <label for="news-category">Event Category / Type</label>
              <select id="news-category" name="event_category">
                {% set cur_ecat = editing.event_category if editing and editing.event_category else 'Scheduled Event' %}
                {% for opt_cat in ['Scheduled Event', 'Speaking Club', 'Workshop', 'Academic Announcement', 'Student Celebration', 'Open Day / Registration'] %}
                  <option value="{{ opt_cat }}" {% if cur_ecat == opt_cat %}selected{% endif %}>{{ opt_cat }}</option>
                {% endfor %}
              </select>
            </div>
          </div>

          <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:14px">
            <div class="field" style="margin:0">
              <label for="news-date">📅 Event Date</label>
              <input id="news-date" type="date" name="event_date" value="{{ editing.event_date if editing and editing.event_date else '' }}">
            </div>
            <div class="field" style="margin:0">
              <label for="news-time">⏰ Event Time / Hours</label>
              <input id="news-time" type="text" name="event_time" maxlength="80" value="{{ editing.event_time if editing and editing.event_time else '' }}" placeholder="e.g. 14:00 – 16:30">
            </div>
            <div class="field" style="margin:0">
              <label for="news-location">📍 Location / Venue</label>
              <input id="news-location" type="text" name="event_location" maxlength="160" value="{{ editing.event_location if editing and editing.event_location else '' }}" placeholder="e.g. ELI Campus Biskra / Google Meet">
            </div>
          </div>

          <div class="grid" style="grid-template-columns:repeat(4,minmax(0,1fr));gap:12px">
            <div class="field" style="margin:0">
              <label for="news-organizer">🎙️ Speaker / Host / Teacher</label>
              <input id="news-organizer" type="text" name="event_organizer" maxlength="120" value="{{ editing.event_organizer if editing and editing.event_organizer else '' }}" placeholder="e.g. Prof. Ikram / ELI Team">
            </div>
            <div class="field" style="margin:0">
              <label for="news-seats">👥 Seats / Capacity Badge</label>
              <input id="news-seats" type="text" name="event_seats_info" maxlength="80" value="{{ editing.event_seats_info if editing and editing.event_seats_info else '' }}" placeholder="e.g. 25 Seats Only">
            </div>
            <div class="field" style="margin:0">
              <label for="news-price-badge">🎟️ Entry / Registration Badge</label>
              <input id="news-price-badge" type="text" name="event_price_badge" maxlength="80" value="{{ editing.event_price_badge if editing and editing.event_price_badge else '' }}" placeholder="e.g. Free Entry / Open to All">
            </div>
            <div class="field" style="margin:0">
              <label for="news-sort-order">🔢 Display Order (0 = Top)</label>
              <input id="news-sort-order" type="number" name="sort_order" min="0" max="999" value="{{ editing.sort_order if editing and editing.sort_order is not none else 0 }}">
            </div>
          </div>

          <div class="field">
            <label for="news-description">Event Description &amp; Program Details *</label>
            <textarea id="news-description" name="description" rows="5" maxlength="5000" required placeholder="Write full event details, agenda, target audience, or registration instructions...">{{ editing.description if editing else '' }}</textarea>
          </div>

          <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:14px">
            <div class="field" style="margin:0">
              <label for="news-link">🔗 External / Registration / Instagram Link (Optional)</label>
              <input id="news-link" type="url" name="external_url" value="{{ editing.external_url if editing and editing.external_url else '' }}" placeholder="https://www.instagram.com/p/... or /register">
            </div>
            <div class="field" style="margin:0">
              <label for="news-cta-label">🏷️ Custom Action Button Text (Optional)</label>
              <input id="news-cta-label" type="text" name="cta_label" maxlength="80" value="{{ editing.cta_label if editing and editing.cta_label else '' }}" placeholder="e.g. Register for Event ↗ or View on Instagram ↗">
            </div>
          </div>

          <div class="field">
            <label for="news-image">🖼️ Event Poster / Cover Image (PNG, JPG, WEBP, GIF)</label>
            <input id="news-image" type="file" name="image" accept="image/png,image/jpeg,image/webp,image/gif">
            <input type="hidden" name="remove_news_image" id="remove-news-image-flag" value="0">
            {% if editing and editing.image_filename %}
              <div class="eli-saved-file-notice" style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin-top:10px;padding:12px 14px;border:1.5px solid #bfe6ce;border-radius:14px;background:#f0fbf4">
                <img class="news-preview" src="{{ url_for('static', filename='news_uploads/' ~ editing.image_filename) }}" alt="Current image" style="width:84px;height:60px;object-fit:cover;border-radius:9px">
                <div style="flex:1;min-width:160px">
                  <strong style="display:block;font-size:13px;color:#176b3a">✓ Image attached</strong>
                  <small class="muted">{{ editing.image_filename }}</small>
                </div>
                <a class="btn btn-purple" style="padding:7px 12px;min-height:34px;font-size:12px" href="{{ url_for('static', filename='news_uploads/' ~ editing.image_filename) }}" download>Download</a>
                <button type="button" class="btn" data-eli-remove-saved="remove-news-image-flag" style="padding:7px 12px;min-height:34px;font-size:12px;background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df">Delete Image</button>
              </div>
            {% endif %}
          </div>

          <div class="field" style="padding:16px;border:1.5px solid #e4d6f5;border-radius:16px;background:#faf7ff">
            <label for="news-video-file" style="color:var(--purple);font-size:15px">🎬 Event Video — Upload File (MP4, WebM, MOV) OR Paste YouTube / Vimeo Link</label>
            <input id="news-video-file" type="file" name="video_file" accept="video/mp4,video/webm,video/ogg,video/quicktime,.mp4,.webm,.ogg,.mov,.m4v" style="background:#fff">
            <input type="hidden" name="remove_news_video" id="remove-news-video-flag" value="0">
            <div style="margin-top:10px">
              <label for="news-video">Or Paste a YouTube / Vimeo Link (optional)</label>
              <input id="news-video" type="text" name="video_url" value="{{ editing.video_url if editing and editing.video_url else '' }}" placeholder="https://www.youtube.com/watch?v=... or https://vimeo.com/...">
            </div>
            {% if editing and editing.video_url %}
              <div class="eli-saved-file-notice" style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-top:12px;padding:12px 14px;border:1.5px solid #bfe6ce;border-radius:14px;background:#f0fbf4">
                <div style="flex:1;min-width:180px">
                  <strong style="display:block;font-size:13px;color:#176b3a">✓ Video attached</strong>
                  <small class="muted" style="word-break:break-all">{{ editing.video_url }}</small>
                </div>
                <button type="button" class="btn" data-eli-remove-saved="remove-news-video-flag" data-eli-clear-path="news-video" style="padding:7px 12px;min-height:34px;font-size:12px;background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df">Delete Video</button>
              </div>
            {% endif %}
          </div>

          <div style="padding:16px;border-radius:16px;background:#fffdf4;border:1.5px solid #f5d96b;display:grid;gap:12px">
            <label style="display:flex;align-items:center;gap:10px;font-weight:850;color:#28104f;cursor:pointer;margin:0">
              <input type="checkbox" name="is_featured" value="1" {% if editing and editing.is_featured %}checked{% endif %} style="width:18px;height:18px;accent-color:#47257A">
              <span>⭐ Pin as Featured Highlight Event (Appears first at the top of Events)</span>
            </label>
            <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:14px">
              <div class="field" style="margin:0">
                <label for="news-sched-pub">⏰ Schedule Auto-Publish Date &amp; Time (Optional)</label>
                <input id="news-sched-pub" type="datetime-local" name="schedule_publish_at" value="{{ (editing.schedule_publish_at or '').replace(' ', 'T')[:16] if editing else '' }}">
                <small class="muted">Choose a future date/time and click <strong>Schedule Event</strong> to publish automatically.</small>
              </div>
              <div class="field media-layout-fields" style="margin:0">
                <div>
                  <label for="media-width">Media Width</label>
                  <select id="media-width" name="media_width">{% for width in [35, 50, 65, 75, 85, 100] %}<option value="{{ width }}" {% if editing and editing.media_width|int == width or (not editing and width == 100) %}selected{% endif %}>{{ width }}%</option>{% endfor %}</select>
                </div>
                <div>
                  <label for="media-align">Media Alignment</label>
                  <select id="media-align" name="media_align">{% for align in ['left', 'center', 'right'] %}<option value="{{ align }}" {% if editing and editing.media_align == align or (not editing and align == 'center') %}selected{% endif %}>{{ align|capitalize }}</option>{% endfor %}</select>
                </div>
              </div>
            </div>
          </div>

          <div class="actions" style="display:flex;gap:10px;flex-wrap:wrap">
            <button class="btn btn-yellow" type="submit" name="action" value="publish" style="color:#28104f">🚀 {{ 'Save & Publish Now' if editing else 'Publish Event Now' }}</button>
            <button class="btn btn-purple" type="submit" name="action" value="schedule">⏰ Schedule Event</button>
            <button class="btn" type="submit" name="action" value="draft" style="background:#f3ebfc;color:#47257A;border:1px solid #d5c2ee">📥 Save as Draft</button>
            {% if editing %}<a class="btn" href="{{ url_for('admin_news') }}">Cancel Edit</a>{% endif %}
          </div>
        </form>
      </section>

      <section class="card">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:14px">
          <div>
            <h2 style="margin:0">All Events, Scheduled Events &amp; Drafts ({{ posts|length }})</h2>
            <p class="muted" style="margin:4px 0 0">Manage visibility, featured pins, dates, times, locations, or delete any event.</p>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap" id="eli-admin-events-filter-tabs">
            <button type="button" class="btn btn-purple" data-ev-admin-tab="all" style="padding:7px 13px;min-height:34px;font-size:12px">All ({{ posts|length }})</button>
            <button type="button" class="btn" data-ev-admin-tab="published" style="padding:7px 13px;min-height:34px;font-size:12px;background:#e9f8ef;color:#176b3a">🟢 Published ({{ published_cnt }})</button>
            <button type="button" class="btn" data-ev-admin-tab="scheduled" style="padding:7px 13px;min-height:34px;font-size:12px;background:#fff7d6;color:#785d00">⏰ Scheduled ({{ scheduled_cnt }})</button>
            <button type="button" class="btn" data-ev-admin-tab="draft" style="padding:7px 13px;min-height:34px;font-size:12px;background:#f3ebfc;color:#47257A">📥 Drafts ({{ draft_cnt }})</button>
          </div>
        </div>

        {% if posts %}
          <div class="admin-news-list" id="eli-admin-events-list">
            {% for post in posts %}
              {% set ev_state = 'published' if post.published else ('scheduled' if (post.schedule_publish_at or '').strip() else 'draft') %}
              <article class="admin-news-item" data-ev-state="{{ ev_state }}">
                {% if post.image_filename %}
                  <img src="{{ url_for('static', filename='news_uploads/' ~ post.image_filename) }}" alt="">
                {% elif post.video_url %}
                  <div class="admin-news-placeholder">🎬</div>
                {% else %}
                  <div class="admin-news-placeholder">📣</div>
                {% endif %}
                <div class="admin-news-copy">
                  <div style="display:flex;gap:7px;align-items:center;flex-wrap:wrap">
                    {% if ev_state == 'published' %}
                      <span class="news-status is-published">🟢 Published</span>
                    {% elif ev_state == 'scheduled' %}
                      <span class="news-status is-draft">⏰ Scheduled: {{ post.schedule_publish_at.replace('T', ' ')[:16] }}</span>
                    {% else %}
                      <span class="news-status is-draft">📥 Draft (Hidden)</span>
                    {% endif %}
                    {% if post.is_featured %}<span class="pill" style="background:#28104f;color:#ffde00;font-size:11px;padding:4px 9px">⭐ Featured</span>{% endif %}
                    <span class="pill" style="font-size:11px;padding:4px 9px">{{ post.event_category or 'Scheduled Event' }}</span>
                    {% if post.event_price_badge %}<span class="pill" style="background:#e9f8ef;color:#176b3a;font-size:11px;padding:4px 9px">🎟️ {{ post.event_price_badge }}</span>{% endif %}
                  </div>
                  <h3>{{ post.title }}</h3>
                  <p>{{ post.description[:220] }}{% if post.description|length > 220 %}…{% endif %}</p>
                  <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:6px;font-size:12px;color:#47257A;font-weight:750">
                    {% if post.event_date %}<span>📅 {{ post.event_date }}</span>{% endif %}
                    {% if post.event_time %}<span>⏰ {{ post.event_time }}</span>{% endif %}
                    {% if post.event_location %}<span>📍 {{ post.event_location }}</span>{% endif %}
                    {% if post.event_organizer %}<span>🎙️ {{ post.event_organizer }}</span>{% endif %}
                    {% if post.event_seats_info %}<span>👥 {{ post.event_seats_info }}</span>{% endif %}
                  </div>
                </div>
                <div class="admin-news-actions">
                  <form method="post" style="margin:0">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <input type="hidden" name="post_id" value="{{ post.id }}">
                    <input type="hidden" name="action" value="toggle_publish">
                    <button type="submit" class="btn" style="padding:7px 11px;min-height:36px;font-size:12px;background:{{ '#fff7d6' if post.published else '#e9f8ef' }};color:{{ '#785d00' if post.published else '#176b3a' }};border:1px solid {{ '#f5d96b' if post.published else '#b7e4c7' }}">
                      {{ '👁️ Hide / Draft' if post.published else '🚀 Publish Now' }}
                    </button>
                  </form>
                  <form method="post" style="margin:0">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <input type="hidden" name="post_id" value="{{ post.id }}">
                    <input type="hidden" name="action" value="toggle_featured">
                    <button type="submit" class="btn" style="padding:7px 11px;min-height:36px;font-size:12px;background:#f3ebfc;color:#47257A;border:1px solid #d5c2ee">
                      {{ '★ Unpin' if post.is_featured else '☆ Feature' }}
                    </button>
                  </form>
                  <a class="btn btn-purple" style="padding:7px 13px;min-height:36px;font-size:12px" href="{{ url_for('admin_news', edit=post.id) }}">✏️ Edit</a>
                  <form method="post" style="margin:0" data-confirm-title="Delete this event?" data-confirm-message="This event or announcement will be permanently deleted. This action cannot be undone.">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <input type="hidden" name="post_id" value="{{ post.id }}">
                    <button class="btn delete-btn" type="submit" name="action" value="delete">🗑 Delete</button>
                  </form>
                </div>
              </article>
            {% endfor %}
          </div>
          <script>
          (() => {
            const tabs = document.querySelectorAll('[data-ev-admin-tab]');
            const items = document.querySelectorAll('#eli-admin-events-list .admin-news-item');
            tabs.forEach(btn => {
              btn.addEventListener('click', () => {
                const mode = btn.getAttribute('data-ev-admin-tab');
                items.forEach(el => {
                  el.style.display = (mode === 'all' || el.getAttribute('data-ev-state') === mode) ? '' : 'none';
                });
              });
            });
          })();
          </script>
        {% else %}
          <p class="muted">No events or announcements yet. Create your first one above.</p>
        {% endif %}
      </section>

      <section class="card" style="margin-top:24px;border:1.5px solid #dfd0f2;background:linear-gradient(145deg,#ffffff 0%,#faf7ff 100%)">
        <div class="kicker" style="color:var(--purple)">🎨 FULL EVENTS PAGE CUSTOMIZATION (STUDENT VIEW)</div>
        <h2 style="margin:4px 0 6px">Customize Events Page Hero Banner, Badges, Search Controls &amp; Footer Banner</h2>
        <p class="muted" style="margin-bottom:16px">Every badge, heading, search/filter bar, and community banner displayed on the student <strong>Events</strong> page can be edited or shown/hidden here.</p>
        <form method="post" class="news-form">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="action" value="save_events_page_settings">
          <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:14px">
            <div class="field" style="margin:0">
              <label>Top Hero Pill Badge</label>
              <input type="text" name="hero_pill" maxlength="120" value="{{ ev_cfg.hero_pill }}">
            </div>
            <div class="field" style="margin:0">
              <label>Main Events Page Heading</label>
              <input type="text" name="hero_title" maxlength="180" value="{{ ev_cfg.hero_title }}">
            </div>
          </div>
          <div class="field">
            <label>Events Page Hero Subtitle</label>
            <textarea name="hero_subtitle" rows="2" maxlength="500">{{ ev_cfg.hero_subtitle }}</textarea>
          </div>
          <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:12px">
            <div class="field" style="margin:0"><label>Hero Feature Badge 1</label><input type="text" name="badge_1" maxlength="80" value="{{ ev_cfg.badge_1 }}"></div>
            <div class="field" style="margin:0"><label>Hero Feature Badge 2</label><input type="text" name="badge_2" maxlength="80" value="{{ ev_cfg.badge_2 }}"></div>
            <div class="field" style="margin:0"><label>Hero Feature Badge 3</label><input type="text" name="badge_3" maxlength="80" value="{{ ev_cfg.badge_3 }}"></div>
          </div>
          <div style="display:flex;gap:18px;flex-wrap:wrap;padding:12px 14px;border-radius:14px;background:#f3ebfc;border:1px solid #d5c2ee">
            <label style="display:flex;align-items:center;gap:8px;font-weight:800;color:#28104f;cursor:pointer">
              <input type="checkbox" name="show_filter_tabs" value="1" {% if ev_cfg.show_filter_tabs %}checked{% endif %} style="width:17px;height:17px;accent-color:#47257A">
              <span>Show Category Filter Tabs (All / Scheduled / Video)</span>
            </label>
            <label style="display:flex;align-items:center;gap:8px;font-weight:800;color:#28104f;cursor:pointer">
              <input type="checkbox" name="show_search_bar" value="1" {% if ev_cfg.show_search_bar %}checked{% endif %} style="width:17px;height:17px;accent-color:#47257A">
              <span>Show Events Search Box</span>
            </label>
            <label style="display:flex;align-items:center;gap:8px;font-weight:800;color:#28104f;cursor:pointer">
              <input type="checkbox" name="show_instagram_banner" value="1" {% if ev_cfg.show_instagram_banner %}checked{% endif %} style="width:17px;height:17px;accent-color:#47257A">
              <span>Show Bottom Instagram / Community Banner</span>
            </label>
          </div>
          <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:14px">
            <div class="field" style="margin:0"><label>Community Banner Kicker</label><input type="text" name="banner_kicker" maxlength="100" value="{{ ev_cfg.banner_kicker }}"></div>
            <div class="field" style="margin:0"><label>Community Banner Heading</label><input type="text" name="banner_title" maxlength="160" value="{{ ev_cfg.banner_title }}"></div>
          </div>
          <div class="field"><label>Community Banner Description</label><textarea name="banner_subtitle" rows="2" maxlength="400">{{ ev_cfg.banner_subtitle }}</textarea></div>
          <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:14px">
            <div class="field" style="margin:0"><label>Community Button Text</label><input type="text" name="banner_cta_text" maxlength="80" value="{{ ev_cfg.banner_cta_text }}"></div>
            <div class="field" style="margin:0"><label>Community Button URL</label><input type="url" name="banner_cta_url" maxlength="300" value="{{ ev_cfg.banner_cta_url }}"></div>
          </div>
          <div><button type="submit" class="btn btn-purple">Save Events Page Appearance &amp; Controls ✓</button></div>
        </form>
      </section>

      <style>
        .news-form{display:grid;gap:15px;max-width:980px}.news-form .field{display:grid;gap:7px}.news-form input,.news-form textarea,.news-form select{width:100%;padding:12px;border:1px solid #d9d0e9;border-radius:12px;font:inherit;background:#fff}.media-layout-fields{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.media-layout-fields>div{display:grid;gap:7px}.news-form input:focus,.news-form textarea:focus{outline:3px solid #eee4ff;border-color:#8b69bd}.news-preview{max-width:260px;max-height:200px;object-fit:contain;border-radius:14px;border:1px solid #eee8f7}.admin-news-list{display:grid;gap:15px}.admin-news-item{display:grid;grid-template-columns:120px minmax(0,1fr) auto;gap:18px;align-items:center;padding:17px;border:1px solid #eee8f7;border-radius:18px;background:linear-gradient(145deg,#fff 0%,#fdfbff 100%);box-shadow:0 5px 18px #30105b08}.admin-news-item>img,.admin-news-placeholder{width:120px;height:100px;object-fit:cover;border-radius:13px;background:#f4effb}.admin-news-placeholder{display:grid;place-items:center;font-size:32px}.admin-news-copy h3{margin:7px 0;color:var(--purple);font-size:18px}.admin-news-copy p{margin:5px 0;color:var(--muted);white-space:pre-line;overflow-wrap:anywhere;line-height:1.6}.admin-news-actions{display:flex;gap:7px;flex-wrap:wrap;align-items:center;justify-content:flex-end}.admin-news-actions form{margin:0}.news-status{display:inline-block;font-size:11px;font-weight:850;text-transform:uppercase;letter-spacing:.7px;padding:6px 9px;border-radius:100px}.is-published{color:#16834a;background:#e8f8ef}.is-draft{color:#8a6a00;background:#fff5d8}.delete-btn{background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df;padding:7px 11px;min-height:36px;font-size:12px;white-space:nowrap}.delete-btn:hover{background:#ffe0e6}@media(max-width:860px){.media-layout-fields{grid-template-columns:1fr}.admin-news-item{grid-template-columns:76px minmax(0,1fr);gap:12px;padding:13px}.admin-news-item>img,.admin-news-placeholder{width:76px;height:76px}.admin-news-actions{grid-column:1/-1;justify-content:flex-start}}
      </style>
    """, editing=editing, posts=posts, ev_cfg=ev_cfg, published_cnt=published_cnt, scheduled_cnt=scheduled_cnt, draft_cnt=draft_cnt, csrf_token_value=get_csrf_token())
    return page("Manage News & Events", content)


@app.route("/admin/delete/<int:result_id>", methods=["POST"])
@admin_required
def delete_result(result_id):
    with get_db() as conn:
        conn.execute("DELETE FROM results WHERE id = ?", (result_id,))
        conn.commit()
    flash("The result has been deleted.")
    return redirect(url_for("admin"))


@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    session.clear()
    flash("See you soon!||You have been safely logged out of the Admin Dashboard.", "logout")
    return redirect(url_for("home"))




@app.route("/admin/reviews/homepage-limit", methods=["POST"])
@admin_required
def update_homepage_reviews_limit():
    try:
        new_limit = int(request.form.get("homepage_reviews_limit", "3"))
    except ValueError:
        new_limit = 3
    new_limit = max(1, min(30, new_limit))
    with get_db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO app_metadata (key, value) VALUES ('homepage_reviews_limit', ?)",
            (str(new_limit),),
        )
        conn.commit()
    flash(f"Homepage reviews count updated to {new_limit} comment{'s' if new_limit != 1 else ''}.", "success")
    return redirect(url_for("admin") + "#admin-student-reviews")


@app.route("/admin/reviews/reorder/<int:review_id>", methods=["POST"])
@admin_required
def reorder_course_review(review_id):
    move_type = (request.form.get("move") or "set").strip().lower()
    with get_db() as conn:
        rows = conn.execute(
            """SELECT id FROM course_reviews
               ORDER BY CASE WHEN COALESCE(display_order, 0) > 0 THEN 0 ELSE 1 END ASC,
                        display_order ASC, id DESC"""
        ).fetchall()
        ids = [r["id"] for r in rows]
        if review_id not in ids:
            abort(404)
        cur_idx = ids.index(review_id)
        if move_type == "up" and cur_idx > 0:
            ids[cur_idx], ids[cur_idx - 1] = ids[cur_idx - 1], ids[cur_idx]
        elif move_type == "down" and cur_idx < len(ids) - 1:
            ids[cur_idx], ids[cur_idx + 1] = ids[cur_idx + 1], ids[cur_idx]
        else:
            try:
                target_pos = int(request.form.get("new_position", str(cur_idx + 1)))
            except ValueError:
                target_pos = cur_idx + 1
            target_idx = max(0, min(len(ids) - 1, target_pos - 1))
            ids.pop(cur_idx)
            ids.insert(target_idx, review_id)
        for pos, r_id in enumerate(ids, start=1):
            conn.execute("UPDATE course_reviews SET display_order=? WHERE id=?", (pos, r_id))
        conn.commit()
    flash("Comments order updated successfully.", "success")
    return redirect(url_for("admin") + "#admin-student-reviews")

@app.route("/admin/toggle-review/<int:review_id>", methods=["POST"])
@admin_required
def toggle_review_visibility(review_id):
    with get_db() as conn:
        rev = conn.execute("SELECT approved FROM course_reviews WHERE id=?", (review_id,)).fetchone()
        if not rev:
            abort(404)
        new_status = 0 if rev["approved"] else 1
        conn.execute("UPDATE course_reviews SET approved=? WHERE id=?", (new_status, review_id))
        conn.commit()
    flash("Review visibility updated successfully.", "success")
    return redirect(url_for("admin") + "#admin-student-reviews")


@app.route("/admin/delete-world-subscriber/<int:sub_id>", methods=["POST"])
@admin_required
def delete_world_subscriber(sub_id):
    with get_db() as conn:
        conn.execute("DELETE FROM world_of_eli_subscribers WHERE id = ?", (sub_id,))
        conn.execute("DELETE FROM admin_notifications WHERE source_table='world_of_eli' AND record_id=?", (sub_id,))
        conn.commit()
    flash("Offer lead removed.", "info")
    return redirect(url_for("admin") + "#admin-world-subscribers")


@app.route("/admin/delete-review/<int:review_id>", methods=["POST"])
@admin_required
def delete_course_review(review_id):
    with get_db() as conn:
        conn.execute("DELETE FROM course_reviews WHERE id = ?", (review_id,))
        conn.execute("DELETE FROM admin_notifications WHERE source_table='course_reviews' AND record_id=?", (review_id,))
        conn.commit()
    flash("The student review has been deleted.", "info")
    return redirect(url_for("admin") + "#admin-student-reviews")



@app.route("/admin/email-logs/delete", methods=["POST"])
@admin_required
def admin_delete_email_log():
    """Permanently delete a single outgoing email log row or clear all logs."""
    log_id = request.form.get("log_id", type=int)
    action = (request.form.get("action") or "single").strip()
    with get_db() as conn:
        if action == "all":
            conn.execute("DELETE FROM email_logs")
            flash("🗑️ All outgoing email logs cleared.", "info")
        elif log_id:
            conn.execute("DELETE FROM email_logs WHERE id=?", (log_id,))
            flash("🗑️ Email log entry deleted.", "info")
        conn.commit()
    return redirect(url_for("admin_email_settings"))


@app.route("/admin/email-settings", methods=["GET", "POST"])
@admin_required
def admin_email_settings():
    """Configure SMTP (e.g. Gmail App Password) so the website sends automatic emails for Google Meet links, payments, and student chat."""
    with get_db() as conn:
        cfg = conn.execute("SELECT * FROM email_settings WHERE id = 1").fetchone()
    if request.method == "POST":
        action = request.form.get("action", "save")
        smtp_host = request.form.get("smtp_host", "smtp.gmail.com").strip()[:120]
        smtp_port = request.form.get("smtp_port", type=int) or 587
        smtp_user = request.form.get("smtp_user", "").strip()[:160]
        smtp_password = request.form.get("smtp_password", "").strip()
        if not smtp_password and cfg:
            smtp_password = cfg["smtp_password"]
        sender_name = request.form.get("sender_name", "ELI Institute Biskra").strip()[:120]
        sender_email = (request.form.get("sender_email", "").strip() or smtp_user)[:160]
        enabled = 1 if request.form.get("enabled") == "1" else 0
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with get_db() as conn:
            conn.execute(
                """UPDATE email_settings
                   SET smtp_host=?, smtp_port=?, smtp_user=?, smtp_password=?, sender_name=?, sender_email=?, enabled=?, updated_at=?
                   WHERE id = 1""",
                (smtp_host, smtp_port, smtp_user, smtp_password, sender_name, sender_email, enabled, now_str),
            )
            conn.commit()
        if action == "test":
            test_to = (request.form.get("test_recipient") or smtp_user).strip()
            ok, status_msg = send_eli_email(
                to_email=test_to,
                subject="ELI Institute — Test Email Connection ✓",
                html_body="<div style='font-family:Segoe UI,Arial,sans-serif;padding:20px;border-radius:16px;background:#faf7ff;border:1px solid #e5d8f4'><h2 style='color:#47257A'>ELI Institute Email is Connected!</h2><p>Your website can now send Google Meet live links, payment confirmations, and chat messages directly to students' emails.</p></div>",
            )
            if ok:
                flash(f"Test email sent successfully to {test_to}!", "success")
            else:
                flash(f"Settings saved (Outbox status: {status_msg}). Check your Gmail App Password if you want live SMTP delivery.", "info")
        else:
            flash("Email & SMTP settings saved successfully!", "success")
        return redirect(url_for("admin_email_settings"))

    with get_db() as conn:
        cfg = conn.execute("SELECT * FROM email_settings WHERE id = 1").fetchone()
        logs = conn.execute("SELECT * FROM email_logs ORDER BY id DESC LIMIT 40").fetchall()

    content = render_template_string("""
    <section class="hero">
      <div class="kicker">Admin · Email &amp; Google Meet Delivery</div>
      <h1>Email &amp; Notification Settings</h1>
      <p>Connect your institute Gmail (or any SMTP email) to automatically email students their Google Meet live links, course unlock confirmations, and admin chat replies.</p>
      <div class="actions">
        <a class="btn btn-purple" href="{{ url_for('admin_homepage') }}">← Back to Homepage Manager</a>
      </div>
    </section>

    <section class="card" style="max-width:860px;margin:24px auto">
      <h2>SMTP / Gmail Configuration</h2>
      <p class="muted">Tip for Gmail: Use <strong>smtp.gmail.com</strong>, port <strong>587</strong>, your Gmail address, and a 16-character <strong>Google App Password</strong>. Even before SMTP is enabled, every email is safely recorded in the Outbox Log below.</p>
      <form method="post">
        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
        <label style="display:flex;align-items:center;gap:10px;margin:14px 0 18px;font-weight:800;color:var(--purple);cursor:pointer">
          <input type="checkbox" name="enabled" value="1" {% if cfg and cfg.enabled %}checked{% endif %} style="width:18px;height:18px;accent-color:var(--purple)">
          <span>Enable Live SMTP Email Sending</span>
        </label>
        <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
          <div class="field">
            <label>SMTP Server Host</label>
            <input name="smtp_host" value="{{ cfg.smtp_host if cfg else 'smtp.gmail.com' }}" required>
          </div>
          <div class="field">
            <label>SMTP Port</label>
            <input name="smtp_port" type="number" value="{{ cfg.smtp_port if cfg else 587 }}" required>
          </div>
          <div class="field">
            <label>Gmail / SMTP Username (Email)</label>
            <input name="smtp_user" type="email" value="{{ cfg.smtp_user if cfg else '' }}" placeholder="elibiskra@gmail.com">
          </div>
          <div class="field">
            <label>Gmail App Password / SMTP Password</label>
            <input name="smtp_password" type="password" placeholder="{{ '•••••••• (Saved — leave blank to keep)' if cfg and cfg.smtp_password else '16-character Gmail App Password' }}">
          </div>
          <div class="field">
            <label>Sender Display Name</label>
            <input name="sender_name" value="{{ cfg.sender_name if cfg else 'ELI Institute Biskra' }}">
          </div>
          <div class="field">
            <label>Test Recipient Email (optional)</label>
            <input name="test_recipient" type="email" placeholder="Enter an email to test">
          </div>
        </div>
        <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:16px">
          <button class="btn btn-yellow" type="submit" name="action" value="save">Save Email Settings ✓</button>
          <button class="btn btn-purple" type="submit" name="action" value="test">Save &amp; Send Test Email ✉️</button>
        </div>
      </form>
    </section>

    <section class="card" style="max-width:1180px;margin:24px auto">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:12px">
        <h2 style="margin:0">Recent Outgoing Emails Log ({{ logs|length }})</h2>
        {% if logs %}
        <form method="post" action="{{ url_for('admin_delete_email_log') }}" style="margin:0" data-confirm-title="Clear all email logs?" data-confirm-message="Permanently delete all outgoing email log records?">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="action" value="all">
          <button type="submit" class="btn delete-btn" style="padding:7px 13px;min-height:34px;font-size:12px">🗑️ Clear All Logs</button>
        </form>
        {% endif %}
      </div>
      {% if logs %}
        <div style="overflow-x:auto">
          <table>
            <thead><tr><th>Date</th><th>Recipient Email</th><th>Subject</th><th>Preview</th><th>Status</th><th>Action</th></tr></thead>
            <tbody>
              {% for l in logs %}
                <tr>
                  <td>{{ l.created_at }}</td>
                  <td><strong>{{ l.recipient_email }}</strong></td>
                  <td>{{ l.subject }}</td>
                  <td><small class="muted">{{ l.body_preview[:110] }}</small></td>
                  <td><span class="pill" style="{{ 'background:#e9f8ef;color:#176b3a' if l.status == 'sent' else 'background:#f3ebfc;color:#47257A' }}">{{ l.status }}</span></td>
                  <td>
                    <form method="post" action="{{ url_for('admin_delete_email_log') }}" style="margin:0" data-confirm-title="Delete this email log?" data-confirm-message="Permanently delete this outgoing email record?">
                      <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                      <input type="hidden" name="action" value="single">
                      <input type="hidden" name="log_id" value="{{ l.id }}">
                      <button type="submit" class="btn delete-btn" style="padding:5px 10px;min-height:30px;font-size:11.5px">🗑 Delete</button>
                    </form>
                  </td>
                </tr>
              {% endfor %}
            </tbody>
          </table>
        </div>
      {% else %}
        <p class="muted">No emails triggered yet.</p>
      {% endif %}
    </section>
    """, cfg=cfg, logs=logs, csrf_token_value=get_csrf_token())
    return page("Homepage Content Manager", content)



@app.route("/admin/contact-settings", methods=["GET", "POST"])
@admin_required
def admin_contact_settings():
    """Complete Admin Manager for the Contact Us page:
    - Hero Badge, Title, and Subtitle
    - Campus Address Lines, City/Country, and Google Maps Link
    - Direct Phone Numbers (Phone 1, Phone 2), Contact Email, WhatsApp
    - Instagram Handle & URL
    - Reception Opening Hours (Days, Time, Note)
    - Right-hand Institute Poster Image (Upload or Path) & Map Card Labels
    - Frequently Asked Questions (FAQs: Add, Edit, Reorder, Show/Hide, Delete)
    - Visitor Contact Inquiries Inbox (Read, Mark Contacted, Reply by Email, Delete)
    """
    if request.method == "POST":
        form_type = request.form.get("form_type", "save_contact_info")
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with get_db() as conn:
            if form_type == "save_contact_info":
                cur_cfg = get_contact_settings()
                old_poster = cur_cfg.get("poster_image") or "eli-poster.png"
                poster_image = old_poster
                if request.form.get("remove_poster_image") == "1":
                    poster_image = "eli-poster.png"

                uploaded_poster = request.files.get("poster_file")
                if uploaded_poster and uploaded_poster.filename:
                    ext = os.path.splitext(secure_filename(uploaded_poster.filename))[1].lower()
                    if ext in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
                        os.makedirs(NEWS_UPLOAD_DIR, exist_ok=True)
                        stored_name = f"contact_poster_{uuid.uuid4().hex[:12]}{ext}"
                        uploaded_poster.save(os.path.join(NEWS_UPLOAD_DIR, stored_name))
                        poster_image = f"news_uploads/{stored_name}"
                    else:
                        flash("Supported poster formats: PNG, JPG, WEBP, GIF.", "error")
                        return redirect(url_for("admin_contact_settings"))

                if old_poster and old_poster != poster_image:
                    delete_local_static_file(old_poster)

                conn.execute(
                    """UPDATE contact_settings
                       SET hero_badge=?, hero_title=?, hero_subtitle=?,
                           address_line1=?, address_line2=?, city_country=?, maps_url=?,
                           phone1=?, phone2=?, contact_email=?,
                           instagram_handle=?, instagram_url=?,
                           facebook_handle=?, facebook_url=?, whatsapp_number=?,
                           hours_days=?, hours_time=?, hours_note=?,
                           poster_badge=?, poster_image=?, map_card_title=?, map_card_status=?,
                           updated_at=?
                       WHERE id = 1""",
                    (
                        request.form.get("hero_badge", "").strip()[:120] or "ELI INSTITUTE BISKRA · GET IN TOUCH",
                        request.form.get("hero_title", "").strip()[:180] or "Let’s Talk About Your English Goals.",
                        request.form.get("hero_subtitle", "").strip()[:600],
                        request.form.get("address_line1", "").strip()[:160],
                        request.form.get("address_line2", "").strip()[:160],
                        request.form.get("city_country", "").strip()[:120] or "Biskra, Algeria",
                        request.form.get("maps_url", "").strip()[:500] or "https://www.google.com/maps/search/?api=1&query=Elibiskra",
                        request.form.get("phone1", "").strip()[:40],
                        request.form.get("phone2", "").strip()[:40],
                        request.form.get("contact_email", "").strip()[:160],
                        request.form.get("instagram_handle", "").strip()[:80] or "@elibiskra",
                        request.form.get("instagram_url", "").strip()[:300] or "https://www.instagram.com/elibiskra/",
                        request.form.get("facebook_handle", "").strip()[:120] or "ELI Institute Biskra",
                        request.form.get("facebook_url", "").strip()[:300],
                        request.form.get("whatsapp_number", "").strip()[:40],
                        request.form.get("hours_days", "").strip()[:100] or "Saturday – Thursday:",
                        request.form.get("hours_time", "").strip()[:100] or "9:00 AM – 8:00 PM",
                        request.form.get("hours_note", "").strip()[:200],
                        request.form.get("poster_badge", "").strip()[:140] or "ELI INSTITUTE · ENGLISH BEYOND IMAGINATION",
                        poster_image,
                        request.form.get("map_card_title", "").strip()[:120] or "ELI Institute (Elibiskra)",
                        request.form.get("map_card_status", "").strip()[:80] or "Open in Biskra",
                        now_str,
                    ),
                )
                conn.commit()
                flash("✓ All Contact Us page details, phones, address, hours, and poster have been saved!", "success")

            elif form_type == "add_faq":
                q = request.form.get("question", "").strip()[:300]
                a = request.form.get("answer", "").strip()[:1500]
                if q and a:
                    max_pos = conn.execute("SELECT COALESCE(MAX(position), 0) + 1 FROM contact_faqs").fetchone()[0]
                    conn.execute("INSERT INTO contact_faqs (question, answer, position, active) VALUES (?, ?, ?, 1)", (q, a, max_pos))
                    conn.commit()
                    flash("New FAQ added to Contact Us page!", "success")

            elif form_type == "edit_faq":
                faq_id = request.form.get("faq_id", type=int)
                q = request.form.get("question", "").strip()[:300]
                a = request.form.get("answer", "").strip()[:1500]
                active = 1 if request.form.get("active") == "1" else 0
                if faq_id and q and a:
                    conn.execute("UPDATE contact_faqs SET question=?, answer=?, active=? WHERE id=?", (q, a, active, faq_id))
                    conn.commit()
                    flash("FAQ updated successfully!", "success")

            elif form_type == "delete_faq":
                faq_id = request.form.get("faq_id", type=int)
                if faq_id:
                    conn.execute("DELETE FROM contact_faqs WHERE id=?", (faq_id,))
                    conn.commit()
                    flash("FAQ removed from Contact Us page.", "info")

            elif form_type == "mark_inquiry":
                inq_id = request.form.get("inquiry_id", type=int)
                new_st = request.form.get("status", "contacted")
                if inq_id:
                    conn.execute("UPDATE contact_inquiries SET status=? WHERE id=?", (new_st, inq_id))
                    conn.execute("UPDATE admin_notifications SET is_read=1 WHERE source_table='contact_inquiry' AND record_id=?", (inq_id,))
                    conn.commit()
                    flash("Inquiry status updated.", "success")

            elif form_type == "delete_inquiry":
                inq_id = request.form.get("inquiry_id", type=int)
                if inq_id:
                    conn.execute("DELETE FROM contact_inquiries WHERE id=?", (inq_id,))
                    conn.execute("DELETE FROM admin_notifications WHERE source_table='contact_inquiry' AND record_id=?", (inq_id,))
                    conn.commit()
                    flash("Contact inquiry deleted.", "info")

        return redirect(url_for("admin_contact_settings"))

    cfg = get_contact_settings()
    with get_db() as conn:
        faqs = [dict(r) for r in conn.execute("SELECT * FROM contact_faqs ORDER BY position ASC, id ASC").fetchall()]
        inquiries = [dict(r) for r in conn.execute("SELECT * FROM contact_inquiries ORDER BY CASE WHEN status='new' THEN 0 ELSE 1 END ASC, id DESC LIMIT 5000").fetchall()]

    content = render_template_string("""
    <section class="hero">
      <div class="kicker">📍 Admin · Complete Contact Us Page &amp; Inquiries Manager</div>
      <h1>Manage Contact Us Page &amp; Visitor Inquiries</h1>
      <p>Customize every single detail on the public <strong>Contact Us</strong> page (Hero banner, Biskra address, Google Maps link, phone numbers, Instagram, opening hours, poster photo, and FAQs) and view all messages sent by visitors.</p>
      <div class="actions" style="display:flex;gap:10px;flex-wrap:wrap">
        <a class="btn btn-yellow" href="{{ url_for('contact') }}" target="_blank">Preview Public Contact Us Page ↗</a>
        <a class="btn btn-purple" href="{{ url_for('admin_homepage') }}">← Back to Site &amp; Courses Manager</a>
      </div>
    </section>

    <!-- 1. VISITOR INQUIRIES INBOX FROM CONTACT US FORM -->
    <section class="card" id="admin-contact-inquiries" style="border:2px solid #e5d8f4">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:14px">
        <div>
          <div class="kicker">📩 VISITOR MESSAGES INBOX</div>
          <h2 style="margin:4px 0 0">Contact Us Form Inquiries ({{ inquiries|length }})</h2>
          <p class="muted" style="margin:2px 0 0">Messages submitted by students and parents through the "Send Us a Quick Inquiry" form on the Contact Us page.</p>
        </div>
      </div>
      {% if inquiries %}
        <div style="overflow-x:auto">
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Sender Name</th>
                <th>Phone &amp; Email</th>
                <th>Program &amp; Format</th>
                <th>Message / Question</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {% for inq in inquiries %}
              <tr>
                <td style="white-space:nowrap;color:var(--muted);font-size:12px">{{ inq.created_at }}</td>
                <td><strong>{{ inq.full_name }}</strong></td>
                <td>
                  <a class="contact-link" href="tel:{{ inq.phone }}">{{ inq.phone }}</a>
                  {% if inq.email %}<br><a class="contact-link" href="mailto:{{ inq.email }}" style="font-size:12px">{{ inq.email }}</a>{% endif %}
                </td>
                <td><span class="pill">{{ inq.program }} · {{ inq.study_format }}</span></td>
                <td style="max-width:360px;white-space:pre-line;line-height:1.5">{{ inq.message }}</td>
                <td>
                  {% if inq.status == 'new' %}
                    <span class="pill" style="background:#fff7d6;color:#785d00">● New</span>
                  {% else %}
                    <span class="pill" style="background:#e9f8ef;color:#176b3a">✓ Contacted</span>
                  {% endif %}
                </td>
                <td>
                  <div style="display:flex;gap:6px;flex-wrap:wrap">
                    <form method="post" style="margin:0">
                      <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                      <input type="hidden" name="form_type" value="mark_inquiry">
                      <input type="hidden" name="inquiry_id" value="{{ inq.id }}">
                      <input type="hidden" name="status" value="{{ 'contacted' if inq.status == 'new' else 'new' }}">
                      <button class="btn" type="submit" style="padding:6px 11px;min-height:32px;font-size:12px;background:#e9f8ef;color:#176b3a;box-shadow:none">
                        {{ '✓ Mark Contacted' if inq.status == 'new' else 'Reopen' }}
                      </button>
                    </form>
                    <form method="post" style="margin:0" data-confirm-title="Delete this inquiry?" data-confirm-message="This message from {{ inq.full_name }} will be removed.">
                      <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                      <input type="hidden" name="form_type" value="delete_inquiry">
                      <input type="hidden" name="inquiry_id" value="{{ inq.id }}">
                      <button class="btn" type="submit" style="padding:6px 11px;min-height:32px;font-size:12px;background:#fff0f2;color:#a20a3b;box-shadow:none">Delete</button>
                    </form>
                  </div>
                </td>
              </tr>
              {% endfor %}
            </tbody>
          </table>
        </div>
      {% else %}
        <p class="muted" style="margin:0">No inquiries submitted yet. When someone sends a message on the Contact Us page, it will appear right here and trigger a notification bell alert.</p>
      {% endif %}
    </section>

    <!-- 2. EDIT ALL CONTACT US DETAILS (ADDRESS, PHONES, HOURS, INSTAGRAM, MAPS, POSTER) -->
    <section class="card" style="margin-top:24px">
      <div class="kicker">✏️ FULL PAGE DETAILS EDITOR</div>
      <h2>Edit Contact Us Channels, Address, Phones, Hours &amp; Poster</h2>
      <p class="muted">Changes saved here update both the <strong>Contact Us</strong> page and the website <strong>Footer</strong> automatically.</p>

      <form method="post" enctype="multipart/form-data">
        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
        <input type="hidden" name="form_type" value="save_contact_info">

        <h3 style="color:var(--purple);margin:18px 0 10px">1. Hero Banner Text</h3>
        <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
          <div class="field">
            <label>Top Badge Text</label>
            <input name="hero_badge" type="text" maxlength="120" value="{{ cfg.hero_badge }}" required>
          </div>
          <div class="field">
            <label>Main Hero Title</label>
            <input name="hero_title" type="text" maxlength="180" value="{{ cfg.hero_title }}" required>
          </div>
          <div class="field" style="grid-column:1/-1">
            <label>Hero Subtitle / Welcome Description</label>
            <textarea name="hero_subtitle" rows="2" maxlength="600">{{ cfg.hero_subtitle }}</textarea>
          </div>
        </div>

        <h3 style="color:var(--purple);margin:18px 0 10px">2. Campus Address &amp; Google Maps Link</h3>
        <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
          <div class="field">
            <label>Address Line 1 (Building / Floor)</label>
            <input name="address_line1" type="text" maxlength="160" value="{{ cfg.address_line1 }}" placeholder="Above Royal Furniture – 2nd Floor">
          </div>
          <div class="field">
            <label>Address Line 2 (Street / Landmark)</label>
            <input name="address_line2" type="text" maxlength="160" value="{{ cfg.address_line2 }}" placeholder="Air Algérie Lines – Dhalaa Street">
          </div>
          <div class="field">
            <label>City &amp; Country</label>
            <input name="city_country" type="text" maxlength="120" value="{{ cfg.city_country }}" placeholder="Biskra, Algeria">
          </div>
          <div class="field">
            <label>Map Card Title</label>
            <input name="map_card_title" type="text" maxlength="120" value="{{ cfg.map_card_title }}">
          </div>
          <div class="field">
            <label>Map Card Status Pill</label>
            <input name="map_card_status" type="text" maxlength="80" value="{{ cfg.map_card_status }}" placeholder="Open in Biskra">
          </div>
          <div class="field">
            <label>Google Maps Link (URL)</label>
            <input name="maps_url" type="url" maxlength="500" value="{{ cfg.maps_url }}">
          </div>
        </div>

        <h3 style="color:var(--purple);margin:18px 0 10px">3. Direct Phone Numbers, Email &amp; Instagram</h3>
        <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
          <div class="field">
            <label>Primary Phone Number</label>
            <input name="phone1" type="text" maxlength="40" value="{{ cfg.phone1 }}" placeholder="06 59 72 08 21">
          </div>
          <div class="field">
            <label>Secondary Phone Number (leave blank to hide)</label>
            <input name="phone2" type="text" maxlength="40" value="{{ cfg.phone2 }}" placeholder="05 55 07 55 30">
          </div>
          <div class="field">
            <label>Public Contact Email</label>
            <input name="contact_email" type="email" maxlength="160" value="{{ cfg.contact_email }}" placeholder="contact@elibiskra.dz">
          </div>
          <div class="field">
            <label>Facebook Page Name / Handle</label>
            <input name="facebook_handle" type="text" maxlength="120" value="{{ cfg.facebook_handle or 'ELI Institute Biskra' }}" placeholder="ELI Institute Biskra">
          </div>
          <div class="field">
            <label>Facebook Page Link (URL)</label>
            <input name="facebook_url" type="url" maxlength="300" value="{{ cfg.facebook_url or 'https://www.facebook.com/elibiskra' }}" placeholder="https://www.facebook.com/elibiskra">
          </div>
          <div class="field">
            <label>Instagram Handle</label>
            <input name="instagram_handle" type="text" maxlength="80" value="{{ cfg.instagram_handle }}" placeholder="@elibiskra">
          </div>
          <div class="field">
            <label>Instagram Profile Link (URL)</label>
            <input name="instagram_url" type="url" maxlength="300" value="{{ cfg.instagram_url }}" placeholder="https://www.instagram.com/elibiskra/">
          </div>
          <div class="field">
            <label>WhatsApp Number (optional)</label>
            <input name="whatsapp_number" type="text" maxlength="40" value="{{ cfg.whatsapp_number }}">
          </div>
        </div>

        <h3 style="color:var(--purple);margin:18px 0 10px">4. Opening Hours &amp; Institute Poster Image</h3>
        <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
          <div class="field">
            <label>Working Days Label</label>
            <input name="hours_days" type="text" maxlength="100" value="{{ cfg.hours_days }}" placeholder="Saturday – Thursday:">
          </div>
          <div class="field">
            <label>Opening Hours</label>
            <input name="hours_time" type="text" maxlength="100" value="{{ cfg.hours_time }}" placeholder="9:00 AM – 8:00 PM">
          </div>
          <div class="field">
            <label>Hours Subtitle Note</label>
            <input name="hours_note" type="text" maxlength="200" value="{{ cfg.hours_note }}">
          </div>
          <div class="field">
            <label>Poster Card Header Label</label>
            <input name="poster_badge" type="text" maxlength="140" value="{{ cfg.poster_badge }}">
          </div>
          <div class="field" style="grid-column:span 2">
            <label>Upload New Contact Page Poster Image (PNG, JPG, WEBP — optional)</label>
            <input type="file" name="poster_file" accept="image/png,image/jpeg,image/webp,image/gif" style="padding:10px;border:1px solid #d9d0e9;border-radius:12px;background:#fff;width:100%">
            <input type="hidden" name="remove_poster_image" id="remove-contact-poster-flag" value="0">
            <div class="eli-saved-file-notice" style="display:flex;align-items:center;gap:12px;margin-top:8px;padding:10px 14px;border:1.5px solid #bfe6ce;border-radius:12px;background:#f0fbf4">
              <img src="{{ url_for('static', filename=(cfg.poster_image or 'eli-poster.png')) }}" alt="Poster" style="width:64px;height:48px;object-fit:cover;border-radius:8px">
              <div style="flex:1">
                <strong style="display:block;font-size:12.5px;color:#176b3a">Current Poster Image Active</strong>
                <small class="muted">{{ cfg.poster_image }}</small>
              </div>
              {% if cfg.poster_image != 'eli-poster.png' %}
                <button type="button" class="btn" data-eli-remove-saved="remove-contact-poster-flag" style="padding:6px 10px;min-height:32px;font-size:11.5px;background:#fff0f2;color:#a20a3b">Restore Default Poster</button>
              {% endif %}
            </div>
          </div>
        </div>

        <button class="btn btn-yellow" type="submit" style="margin-top:16px">Save All Contact Us Details ✓</button>
      </form>
    </section>

    <!-- 3. MANAGE FREQUENTLY ASKED QUESTIONS (FAQs) ON CONTACT US PAGE -->
    <section class="card" style="margin-top:24px" id="admin-contact-faqs">
      <div class="kicker">❓ FAQ ACCORDION MANAGER</div>
      <h2>Manage Frequently Asked Questions ({{ faqs|length }})</h2>
      <p class="muted">Add, edit, or remove the FAQ questions and answers displayed at the bottom of the Contact Us page.</p>

      <!-- Add New FAQ Form -->
      <form method="post" style="padding:18px;border-radius:16px;background:#faf7ff;border:1.5px solid #e4d6f5;margin-bottom:20px">
        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
        <input type="hidden" name="form_type" value="add_faq">
        <strong style="display:block;color:var(--purple);margin-bottom:10px">＋ Add a New FAQ Question &amp; Answer</strong>
        <div class="grid" style="grid-template-columns:1fr">
          <div class="field" style="margin-bottom:10px">
            <label>Question *</label>
            <input name="question" type="text" maxlength="300" required placeholder="e.g. Do you provide a certificate at the end of each level?">
          </div>
          <div class="field" style="margin-bottom:12px">
            <label>Answer *</label>
            <textarea name="answer" rows="2" maxlength="1500" required placeholder="Write the clear answer here..."></textarea>
          </div>
        </div>
        <button class="btn btn-purple" type="submit">Add FAQ Question →</button>
      </form>

      <!-- Existing FAQs List -->
      <div style="display:grid;gap:14px">
        {% for f in faqs %}
          <div style="padding:16px 18px;border-radius:16px;background:#fff;border:1px solid #e6daf5">
            <form method="post" style="margin:0">
              <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
              <input type="hidden" name="form_type" value="edit_faq">
              <input type="hidden" name="faq_id" value="{{ f.id }}">
              <div class="grid" style="grid-template-columns:1fr auto;gap:12px;align-items:center">
                <div class="field" style="margin:0">
                  <label>Question #{{ loop.index }}</label>
                  <input name="question" type="text" maxlength="300" required value="{{ f.question }}">
                </div>
                <div class="field" style="margin:0">
                  <label>Status</label>
                  <select name="active" style="min-height:44px">
                    <option value="1" {% if f.active %}selected{% endif %}>Visible</option>
                    <option value="0" {% if not f.active %}selected{% endif %}>Hidden</option>
                  </select>
                </div>
                <div class="field" style="grid-column:1/-1;margin:0">
                  <label>Answer</label>
                  <textarea name="answer" rows="2" maxlength="1500" required>{{ f.answer }}</textarea>
                </div>
              </div>
              <div style="display:flex;gap:8px;margin-top:12px">
                <button class="btn btn-yellow" type="submit" style="padding:8px 14px;min-height:36px;font-size:12.5px">Save FAQ ✓</button>
              </div>
            </form>
            <form method="post" style="margin-top:8px" data-confirm-title="Delete this FAQ?" data-confirm-message="This FAQ item will be removed from the Contact Us page.">
              <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
              <input type="hidden" name="form_type" value="delete_faq">
              <input type="hidden" name="faq_id" value="{{ f.id }}">
              <button class="btn" type="submit" style="padding:6px 12px;min-height:32px;font-size:12px;background:#fff0f2;color:#a20a3b;box-shadow:none">Delete FAQ</button>
            </form>
          </div>
        {% endfor %}
      </div>
    </section>
    """, cfg=cfg, faqs=faqs, inquiries=inquiries, csrf_token_value=get_csrf_token())
    return page("Manage Contact Us & Inquiries", content)



def _eli_ensure_site_pages_schema(conn):
    """Ensure all 42 columns used by /admin/site-content exist in site_pages_settings (SQLite & PostgreSQL)."""
    needed = {
        "hero_kicker": "TEXT NOT NULL DEFAULT 'Your English Journey Starts Here'",
        "hero_title": "TEXT NOT NULL DEFAULT 'Welcome to ELI Institute.'",
        "hero_subtitle": "TEXT NOT NULL DEFAULT ''",
        "hero_cta_text": "TEXT NOT NULL DEFAULT 'Register Now →'",
        "hero_image": "TEXT NOT NULL DEFAULT 'big-ben.jpg'",
        "about_kicker": "TEXT NOT NULL DEFAULT 'Beyond Imagination'",
        "about_title": "TEXT NOT NULL DEFAULT 'About ELI Institute'",
        "about_subtitle": "TEXT NOT NULL DEFAULT ''",
        "about_section_title": "TEXT NOT NULL DEFAULT 'Four skills. One learning journey.'",
        "about_cta_title": "TEXT NOT NULL DEFAULT 'Find your starting point'",
        "about_cta_text": "TEXT NOT NULL DEFAULT ''",
        "about_skill_1_title": "TEXT NOT NULL DEFAULT 'Reading'",
        "about_skill_1_desc": "TEXT NOT NULL DEFAULT ''",
        "about_skill_2_title": "TEXT NOT NULL DEFAULT 'Writing'",
        "about_skill_2_desc": "TEXT NOT NULL DEFAULT ''",
        "about_skill_3_title": "TEXT NOT NULL DEFAULT 'Listening'",
        "about_skill_3_desc": "TEXT NOT NULL DEFAULT ''",
        "about_skill_4_title": "TEXT NOT NULL DEFAULT 'Speaking'",
        "about_skill_4_desc": "TEXT NOT NULL DEFAULT ''",
        "about_kids_levels": "TEXT NOT NULL DEFAULT 'A0 (Kids Starter) → C1 (Kids 5)'",
        "about_teens_levels": "TEXT NOT NULL DEFAULT 'A0 (T1.1) → C1 (T4)'",
        "about_adults_levels": "TEXT NOT NULL DEFAULT 'PreA1 (A0) → C2'",
        "about_section_text": "TEXT NOT NULL DEFAULT ''",
        "about_image": "TEXT NOT NULL DEFAULT 'eli-skills.png'",
        "show_about_highlights": "INTEGER NOT NULL DEFAULT 1",
        "show_about_image": "INTEGER NOT NULL DEFAULT 1",
        "show_about_skills": "INTEGER NOT NULL DEFAULT 1",
        "show_about_tracks": "INTEGER NOT NULL DEFAULT 1",
        "show_about_cta": "INTEGER NOT NULL DEFAULT 1",
        "about_kids_desc": "TEXT NOT NULL DEFAULT ''",
        "about_teens_desc": "TEXT NOT NULL DEFAULT ''",
        "about_adults_desc": "TEXT NOT NULL DEFAULT ''",
        "footer_offer_badge": "TEXT NOT NULL DEFAULT '✦ EXPLORE ELI INSTITUTE PROGRAMS'",
        "footer_offer_title": "TEXT NOT NULL DEFAULT 'Choose Your English Program at ELI'",
        "footer_offer_subtitle": "TEXT NOT NULL DEFAULT ''",
        "footer_brand_tagline": "TEXT NOT NULL DEFAULT 'English Beyond Imagination'",
        "footer_brand_bio": "TEXT NOT NULL DEFAULT ''",
        "footer_copyright": "TEXT NOT NULL DEFAULT '© 2026 ELI Institute (Elibiskra) · All rights reserved.'",
        "show_footer_offers": "INTEGER NOT NULL DEFAULT 1",
        "show_footer_columns": "INTEGER NOT NULL DEFAULT 1",
        "show_footer_socials": "INTEGER NOT NULL DEFAULT 1",
        "updated_at": "TEXT NOT NULL DEFAULT ''",
    }
    is_pg = conn.__class__.__name__ == "_PgConnectionWrapper"
    existing = set()
    try:
        if is_pg:
            rows = conn.execute(
                "SELECT column_name FROM information_schema.columns WHERE table_name = 'site_pages_settings'"
            ).fetchall()
            existing = {
                str(r["column_name"] if hasattr(r, "keys") and "column_name" in r.keys() else r[0]).strip().lower()
                for r in rows
            }
        else:
            rows = conn.execute("PRAGMA table_info(site_pages_settings)").fetchall()
            existing = {
                str(r["name"] if hasattr(r, "keys") and "name" in r.keys() else r[1]).strip().lower()
                for r in rows
            }
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
    changed = False
    for col_n, col_d in needed.items():
        if col_n.lower() not in existing:
            try:
                if is_pg:
                    conn.execute(f"ALTER TABLE site_pages_settings ADD COLUMN IF NOT EXISTS {col_n} {col_d}")
                else:
                    conn.execute(f"ALTER TABLE site_pages_settings ADD COLUMN {col_n} {col_d}")
                changed = True
            except Exception:
                try:
                    conn.rollback()
                except Exception:
                    pass
    if changed:
        conn.commit()


@app.route("/admin/site-content", methods=["GET", "POST"])
@admin_required
def admin_site_content():
    """Manage Homepage Hero Banner Texts & Photo, About ELI Page Texts, and Footer Program Selection Section + Options & Custom Emails."""
    if request.method == "POST":
        form_action = request.form.get("form_action", "save_site_texts")
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if form_action == "toggle_chatbot":
            new_cb = request.form.get("show_eli_chatbot") == "1"
            with get_db() as conn:
                _eli_set_chatbot_enabled(conn, new_cb)
                conn.commit()
            if new_cb:
                flash("✓ ELI Smart Chatbot is now ENABLED on the website.", "success")
            else:
                flash("✓ ELI Smart Chatbot is now HIDDEN across the website.", "info")
            return redirect(url_for("admin_site_content"))

        if form_action == "toggle_promo_bubble":
            new_enabled = request.form.get("show_floating_promo_bubble") == "1"
            with get_db() as conn:
                _eli_set_promo_bubble_enabled(conn, new_enabled)
                conn.commit()
            if new_enabled:
                flash("✓ Floating Sales Icon is now ENABLED (displays automatically whenever a discount is active).", "success")
            else:
                flash("✓ Floating Sales Icon is now HIDDEN across the entire website (even during active discounts).", "info")
            return redirect(url_for("admin_site_content"))

        if form_action == "add_footer_option":
            opt_title = (request.form.get("title") or "").strip()[:100]
            opt_badge = (request.form.get("badge_text") or opt_title).strip()[:100]
            opt_subj = (request.form.get("email_subject") or "").strip()[:200] or f"Information Regarding {opt_title} | ELI Institute"
            opt_body = (request.form.get("email_body") or "").strip()[:4000]
            if opt_title:
                with get_db() as conn:
                    max_p = conn.execute("SELECT COALESCE(MAX(position), -1) + 1 FROM footer_program_options").fetchone()[0]
                    conn.execute(
                        "INSERT INTO footer_program_options (title, badge_text, description, email_subject, email_body, position, active) VALUES (?, ?, '', ?, ?, ?, 1)",
                        (opt_title, opt_badge, opt_subj, opt_body, max_p),
                    )
                    conn.commit()
                flash(f"✓ Program option '{opt_title}' and its custom email template added to the Footer section!", "success")
            return redirect(url_for("admin_site_content") + "#footer-program-options-manager")

        if form_action == "edit_footer_option":
            opt_id = request.form.get("option_id", type=int)
            opt_title = (request.form.get("title") or "").strip()[:100]
            opt_badge = (request.form.get("badge_text") or opt_title).strip()[:100]
            opt_subj = (request.form.get("email_subject") or "").strip()[:200]
            opt_body = (request.form.get("email_body") or "").strip()[:4000]
            opt_active = 1 if request.form.get("active") == "1" else 0
            if opt_id and opt_title:
                with get_db() as conn:
                    conn.execute(
                        "UPDATE footer_program_options SET title=?, badge_text=?, email_subject=?, email_body=?, active=? WHERE id=?",
                        (opt_title, opt_badge, opt_subj, opt_body, opt_active, opt_id),
                    )
                    conn.commit()
                flash(f"✓ Updated '{opt_title}' and its automatic email message!", "success")
            return redirect(url_for("admin_site_content") + "#footer-program-options-manager")

        if form_action == "delete_footer_option":
            opt_id = request.form.get("option_id", type=int)
            if opt_id:
                with get_db() as conn:
                    conn.execute("DELETE FROM footer_program_options WHERE id=?", (opt_id,))
                    conn.commit()
                flash("Program option removed from the Footer section.", "info")
            return redirect(url_for("admin_site_content") + "#footer-program-options-manager")

        if form_action == "add_search_option":
            lbl = (request.form.get("label") or "").strip()[:80]
            sq = (request.form.get("search_query") or lbl).strip()[:100]
            turl = (request.form.get("target_url") or "").strip()[:200]
            if turl and not turl.startswith("/"):
                turl = "/" + turl
            if lbl:
                with get_db() as conn:
                    max_p = conn.execute("SELECT COALESCE(MAX(position), -1) + 1 FROM search_quick_options").fetchone()[0]
                    conn.execute(
                        "INSERT INTO search_quick_options (label, search_query, target_url, position, active) VALUES (?, ?, ?, ?, 1)",
                        (lbl, sq, turl, max_p),
                    )
                    conn.commit()
                flash(f"✓ Search option '{lbl}' added!", "success")
            return redirect(url_for("admin_site_content") + "#search-options-manager")

        if form_action == "edit_search_option":
            opt_id = request.form.get("option_id", type=int)
            lbl = (request.form.get("label") or "").strip()[:80]
            sq = (request.form.get("search_query") or lbl).strip()[:100]
            turl = (request.form.get("target_url") or "").strip()[:200]
            if turl and not turl.startswith("/"):
                turl = "/" + turl
            act = 1 if request.form.get("active") == "1" else 0
            if opt_id and lbl:
                with get_db() as conn:
                    conn.execute(
                        "UPDATE search_quick_options SET label=?, search_query=?, target_url=?, active=? WHERE id=?",
                        (lbl, sq, turl, act, opt_id),
                    )
                    conn.commit()
                flash(f"✓ Updated search option '{lbl}'!", "success")
            return redirect(url_for("admin_site_content") + "#search-options-manager")

        if form_action == "delete_search_option":
            opt_id = request.form.get("option_id", type=int)
            if opt_id:
                with get_db() as conn:
                    conn.execute("DELETE FROM search_quick_options WHERE id=?", (opt_id,))
                    conn.commit()
                flash("Search option deleted.", "info")
            return redirect(url_for("admin_site_content") + "#search-options-manager")

        try:
            cur_cfg = get_site_pages_settings()
            old_hero_image = cur_cfg.get("hero_image") or "big-ben.jpg"

            current_about_cfg = get_site_pages_settings()
            about_image = current_about_cfg.get("about_image") or "eli-skills.png"
            if request.form.get("remove_about_image") == "1":
                about_image = "eli-skills.png"
            about_file = request.files.get("about_image_file")
            if about_file and about_file.filename:
                ext = os.path.splitext(secure_filename(about_file.filename))[1].lower()
                if ext in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
                    os.makedirs(STATIC_DIR, exist_ok=True)
                    saved_about_name = f"about_custom_{int(datetime.now().timestamp())}{ext}"
                    about_file.save(os.path.join(STATIC_DIR, saved_about_name))
                    about_image = saved_about_name
            hero_image = old_hero_image
            if request.form.get("remove_hero_image") == "1":
                hero_image = "big-ben.jpg"

            uploaded_hero = request.files.get("hero_image_file")
            if uploaded_hero and uploaded_hero.filename:
                ext = os.path.splitext(secure_filename(uploaded_hero.filename))[1].lower()
                if ext in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
                    os.makedirs(NEWS_UPLOAD_DIR, exist_ok=True)
                    stored_name = f"hero_banner_{uuid.uuid4().hex[:12]}{ext}"
                    uploaded_hero.save(os.path.join(NEWS_UPLOAD_DIR, stored_name))
                    hero_image = f"news_uploads/{stored_name}"
                else:
                    flash("Supported image formats: PNG, JPG, WEBP, GIF.", "error")
                    return redirect(url_for("admin_site_content"))

            if old_hero_image and old_hero_image != hero_image:
                delete_local_static_file(old_hero_image)

            with get_db() as conn:
                _eli_ensure_site_pages_schema(conn)
                conn.execute(
                    """UPDATE site_pages_settings
                       SET hero_kicker=?, hero_title=?, hero_subtitle=?, hero_cta_text=?, hero_image=?,
                           about_kicker=?, about_title=?, about_subtitle=?, about_section_title=?, about_cta_title=?, about_cta_text=?, about_skill_1_title=?, about_skill_1_desc=?, about_skill_2_title=?, about_skill_2_desc=?, about_skill_3_title=?, about_skill_3_desc=?, about_skill_4_title=?, about_skill_4_desc=?, about_kids_levels=?, about_teens_levels=?, about_adults_levels=?, about_section_text=?, about_image=?, show_about_highlights=?, show_about_image=?, show_about_skills=?, show_about_tracks=?, show_about_cta=?, about_kids_desc=?, about_teens_desc=?, about_adults_desc=?,
                           footer_offer_badge=?, footer_offer_title=?, footer_offer_subtitle=?,
                           footer_brand_tagline=?, footer_brand_bio=?, footer_copyright=?,
                           show_footer_offers=?, show_footer_columns=?, show_footer_socials=?,
                           updated_at=?
                       WHERE id = 1""",
                    (
                        request.form.get("hero_kicker", "").strip()[:120] or "Your English Journey Starts Here",
                        request.form.get("hero_title", "").strip()[:180] or "Welcome to ELI Institute.",
                        request.form.get("hero_subtitle", "").strip()[:500],
                        request.form.get("hero_cta_text", "").strip()[:80] or "Register Now →",
                        hero_image,
                        request.form.get("about_kicker", "").strip()[:120] or "Beyond Imagination",
                        request.form.get("about_title", "").strip()[:180] or "About ELI Institute",
                        request.form.get("about_subtitle", "").strip()[:600],
                        request.form.get("about_section_title", "").strip()[:180] or "Four skills. One learning journey.",
                        request.form.get("about_cta_title", "").strip()[:180] or "Find your starting point",
                        request.form.get("about_cta_text", "").strip()[:600] or "Take the placement test to receive a preliminary recommendation based on your selected age group and answers. Your result guides you to the right ELI starting level.",
                        request.form.get("about_skill_1_title", "").strip()[:80] or "Reading",
                        request.form.get("about_skill_1_desc", "").strip()[:260] or "Understand texts, identify main ideas, and grow useful vocabulary.",
                        request.form.get("about_skill_2_title", "").strip()[:80] or "Writing",
                        request.form.get("about_skill_2_desc", "").strip()[:260] or "Express information and ideas clearly in written English.",
                        request.form.get("about_skill_3_title", "").strip()[:80] or "Listening",
                        request.form.get("about_skill_3_desc", "").strip()[:260] or "Practise understanding spoken English in different situations.",
                        request.form.get("about_skill_4_title", "").strip()[:80] or "Speaking",
                        request.form.get("about_skill_4_desc", "").strip()[:260] or "Build confidence communicating ideas and joining conversations.",
                        request.form.get("about_kids_levels", "").strip()[:120] or "A0 (Kids Starter) → C1 (Kids 5)",
                        request.form.get("about_teens_levels", "").strip()[:120] or "A0 (T1.1) → C1 (T4)",
                        request.form.get("about_adults_levels", "").strip()[:120] or "PreA1 (A0) → C2",
                        request.form.get("about_section_text", "").strip()[:800],
                        about_image,
                        1 if request.form.get("show_about_highlights") == "1" else 0,
                        1 if request.form.get("show_about_image") == "1" else 0,
                        1 if request.form.get("show_about_skills") == "1" else 0,
                        1 if request.form.get("show_about_tracks") == "1" else 0,
                        1 if request.form.get("show_about_cta") == "1" else 0,
                        request.form.get("about_kids_desc", "").strip()[:280] or "Interactive foundations building natural pronunciation and confidence early.",
                        request.form.get("about_teens_desc", "").strip()[:280] or "Structured speaking, listening, and grammar supporting school excellence.",
                        request.form.get("about_adults_desc", "").strip()[:280] or "General and intensive courses for university, career growth, and communication.",
                        request.form.get("footer_offer_badge", "").strip()[:140] or "✦ EXPLORE ELI INSTITUTE PROGRAMS",
                        request.form.get("footer_offer_title", "").strip()[:180] or "Choose Your English Program at ELI",
                        request.form.get("footer_offer_subtitle", "").strip()[:500],
                        request.form.get("footer_brand_tagline", "").strip()[:140] or "English Beyond Imagination",
                        request.form.get("footer_brand_bio", "").strip()[:600],
                        request.form.get("footer_copyright", "").strip()[:200] or "© 2026 ELI Institute (Elibiskra) · All rights reserved.",
                        1 if request.form.get("show_footer_offers") == "1" else 0,
                        1 if request.form.get("show_footer_columns") == "1" else 0,
                        1 if request.form.get("show_footer_socials") == "1" else 0,
                        now_str,
                    ),
                )
                conn.commit()
        except Exception as _sc_err:
            import traceback
            print(traceback.format_exc(), flush=True)
            flash(f"Could not save site content settings: {_sc_err}", "error")
            return redirect(url_for("admin_site_content"))
        flash("✓ Homepage Hero, About ELI page, and Footer section texts updated successfully!", "success")
        return redirect(url_for("admin_site_content"))

    cfg = get_site_pages_settings()
    with get_db() as conn:
        footer_opts = [dict(r) for r in conn.execute("SELECT * FROM footer_program_options ORDER BY position ASC, id ASC").fetchall()]
        search_opts = [dict(r) for r in conn.execute("SELECT * FROM search_quick_options ORDER BY position ASC, id ASC").fetchall()]

    content = render_template_string("""
    <section class="hero">
      <div class="kicker">🏛️ Admin · Website Pages &amp; Footer Program Options Manager</div>
      <h1>Manage Homepage Hero, About Us &amp; Footer Section</h1>
      <p>Edit the main Homepage Hero headlines and photo, customize the <strong>About ELI</strong> page content, and manage the <strong>Footer Program Selection Section</strong> (Adults, Teens, Kids, or custom options + automatic email per option).</p>
      {% set _promo_on = eli_promo_bubble_enabled() %}
      <div style="margin:14px 0 4px;padding:14px 18px;border-radius:16px;background:linear-gradient(135deg,#faf5ff 0%,#fefce8 100%);border:1.5px solid #e9d5ff;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap">
        <div style="min-width:240px">
          <div style="font-weight:900;color:#2e1065;font-size:14px">Floating Sales Icon (SALE Bubble) Visibility</div>
          <div style="font-size:12.5px;color:#5b4d6e;margin-top:3px">
            Status: <strong style="color:{{ '#15803d' if _promo_on else '#b91c1c' }}">{{ 'Visible during active discounts' if _promo_on else 'Hidden everywhere (even during sales)' }}</strong>
            · Always hidden in Admin, Teacher Portal, Placement Test, Payment &amp; for enrolled students.
          </div>
        </div>
        <form method="post" style="margin:0;display:flex;align-items:center;gap:10px">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="form_action" value="toggle_promo_bubble">
          <input type="hidden" name="show_floating_promo_bubble" value="{{ '0' if _promo_on else '1' }}">
          <button type="submit" class="btn" style="padding:9px 16px;min-height:38px;border-radius:12px;font-weight:800;font-size:13px;background:{{ '#b91c1c' if _promo_on else '#4c1d95' }};color:{{ '#ffffff' if _promo_on else '#facc15' }};border:none;cursor:pointer">
            {{ 'Hide Sales Icon' if _promo_on else 'Show Sales Icon' }}
          </button>
        </form>
      </div>
      {% set _cb_on = eli_chatbot_enabled() %}
      <div style="margin:10px 0 4px;padding:14px 18px;border-radius:16px;background:linear-gradient(135deg,#f5f3ff 0%,#ffffff 100%);border:1.5px solid #ddd6fe;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap">
        <div style="min-width:240px">
          <div style="font-weight:900;color:#2e1065;font-size:14px">ELI Smart Chatbot Assistant</div>
          <div style="font-size:12.5px;color:#5b4d6e;margin-top:3px">
            Status: <strong style="color:{{ '#15803d' if _cb_on else '#b91c1c' }}">{{ 'Active on public pages' if _cb_on else 'Hidden everywhere' }}</strong>
            · Auto-hidden in Admin, Teacher Portal, Placement Test &amp; Payment pages.
          </div>
        </div>
        <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap"><a href="/admin/chatbot" class="btn" style="padding:9px 16px;min-height:38px;border-radius:12px;font-weight:800;font-size:13px;background:#facc15;color:#2e1065;text-decoration:none;display:inline-flex;align-items:center">Manage Chatbot Settings →</a><form method="post" style="margin:0;display:flex;align-items:center;gap:10px">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="form_action" value="toggle_chatbot">
          <input type="hidden" name="show_eli_chatbot" value="{{ '0' if _cb_on else '1' }}">
          <button type="submit" class="btn" style="padding:9px 16px;min-height:38px;border-radius:12px;font-weight:800;font-size:13px;background:{{ '#b91c1c' if _cb_on else '#4c1d95' }};color:{{ '#ffffff' if _cb_on else '#facc15' }};border:none;cursor:pointer">
            {{ 'Hide Chatbot' if _cb_on else 'Show Chatbot' }}
          </button>
        </form></div>
      </div>
      <div class="actions" style="display:flex;gap:10px;flex-wrap:wrap">
        <a class="btn btn-yellow" href="{{ url_for('home') }}#eli-world-hub" target="_blank">Preview Footer Section ↗</a>
        <a class="btn btn-purple" href="#footer-program-options-manager">⚙️ Manage Footer Options &amp; Emails ↓</a>
        <a class="btn" style="background:rgba(255,255,255,.15);color:#fff;border:1px solid rgba(255,255,255,.3)" href="{{ url_for('admin_homepage') }}">← Back to Site Manager</a>
      </div>
    </section>

    <!-- FOOTER PROGRAM OPTIONS & PER-OPTION EMAIL STUDIO -->
    
    <section class="card" id="search-options-manager" style="margin-bottom:22px">
      <div class="kicker">🔍 HEADER SEARCH BAR QUICK OPTIONS</div>
      <h2>Manage Search Box Suggestions &amp; Quick Access Pills</h2>
      <p class="muted" style="margin:0 0 16px">Control every clickable option that appears inside the website Search Box. You can edit existing labels/keywords, hide/show any option, or add a new quick search shortcut.</p>

      <div style="display:grid;gap:12px;margin-bottom:18px">
        {% for so in search_opts %}
        <div style="padding:14px 16px;border-radius:16px;background:{{ '#faf7ff' if so.active else '#f4f2f7' }};border:1.5px solid {{ '#e3d4f4' if so.active else '#dcd6e4' }};opacity:{{ '1' if so.active else '0.72' }}">
          <form method="post" style="display:grid;grid-template-columns:1.2fr 1.2fr 1.2fr auto auto;gap:10px;align-items:end">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
            <input type="hidden" name="form_action" value="edit_search_option">
            <input type="hidden" name="option_id" value="{{ so.id }}">
            <div class="field" style="margin:0">
              <label style="font-size:11.5px">Button Label *</label>
              <input type="text" name="label" required maxlength="80" value="{{ so.label }}">
            </div>
            <div class="field" style="margin:0">
              <label style="font-size:11.5px">Search Keyword (English or Arabic) *</label>
              <input type="text" name="search_query" required maxlength="100" value="{{ so.search_query }}" placeholder="e.g. Adults, Kids, A0, Test">
            </div>
            <div class="field" style="margin:0">
              <label style="font-size:11.5px">Direct Page Path (Optional)</label>
              <input type="text" name="target_url" maxlength="200" value="{{ so.target_url }}" placeholder="Leave empty for /search, or e.g. /courses">
            </div>
            <label style="display:flex;align-items:center;gap:6px;margin:0 0 8px;cursor:pointer;font-size:12.5px;font-weight:800;color:#28104f">
              <input type="checkbox" name="active" value="1" {% if so.active %}checked{% endif %} style="width:17px;height:17px;accent-color:#47257A">
              <span>Visible</span>
            </label>
            <button type="submit" class="btn btn-yellow" style="padding:8px 14px;min-height:38px;font-size:12.5px;color:#28104f">Save ✓</button>
          </form>
          <form method="post" style="margin:8px 0 0;text-align:right" data-confirm-title="Delete search option?" data-confirm-message="Remove '{{ so.label }}' from the search box quick access list?">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
            <input type="hidden" name="form_action" value="delete_search_option">
            <input type="hidden" name="option_id" value="{{ so.id }}">
            <button type="submit" class="btn delete-btn" style="padding:4px 10px;min-height:28px;font-size:11.5px">🗑️ Delete Option</button>
          </form>
        </div>
        {% endfor %}
      </div>

      <form method="post" style="padding:16px;border-radius:16px;background:#fffdf4;border:1.5px dashed #e2c84b">
        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
        <input type="hidden" name="form_action" value="add_search_option">
        <strong style="display:block;color:#28104f;font-size:14px;margin-bottom:10px">➕ Add New Search Box Option</strong>
        <div style="display:grid;grid-template-columns:1.2fr 1.2fr 1.2fr auto;gap:10px;align-items:end">
          <div class="field" style="margin:0">
            <label style="font-size:11.5px">Button Label *</label>
            <input type="text" name="label" required maxlength="80" placeholder="e.g. Live Classes">
          </div>
          <div class="field" style="margin:0">
            <label style="font-size:11.5px">Search Keyword *</label>
            <input type="text" name="search_query" required maxlength="100" placeholder="e.g. Live">
          </div>
          <div class="field" style="margin:0">
            <label style="font-size:11.5px">Direct Page Path (Optional)</label>
            <input type="text" name="target_url" maxlength="200" placeholder="e.g. /schedules or leave blank">
          </div>
          <button type="submit" class="btn btn-purple" style="padding:9px 16px;min-height:40px;font-size:13px">Add Option →</button>
        </div>
      </form>
    </section>

    <section class="card" id="footer-program-options-manager" style="margin-top:24px;border:2px solid #d8c4f2;background:linear-gradient(150deg,#ffffff 0%,#faf5ff 100%)">
      <div class="kicker">✦ FOOTER PROGRAM OPTIONS &amp; AUTOMATIC EMAIL PER OPTION</div>
      <h2 style="margin:4px 0 8px">Manage Footer Options (Adults, Teens, Kids &amp; Custom Options)</h2>
      <p class="muted" style="margin:0 0 18px">Add new program buttons, edit existing options, or customize the exact email subject &amp; message sent to any visitor who selects that option. Placeholders supported: <code>{student_name}</code>, <code>{phone}</code>, <code>{email}</code>, <code>{program_title}</code>.</p>

      <!-- Add New Option Form -->
      <form method="post" style="padding:18px;border-radius:18px;background:#ffffff;border:1.5px solid #e4d6f5;margin-bottom:22px">
        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
        <input type="hidden" name="form_action" value="add_footer_option">
        <strong style="display:block;color:#28104f;font-size:15px;margin-bottom:12px">➕ Add a New Program Option to Footer</strong>
        <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:12px">
          <div class="field" style="margin:0">
            <label>Option Internal Name *</label>
            <input type="text" name="title" required maxlength="100" placeholder="e.g. IELTS / TOEFL Preparation">
          </div>
          <div class="field" style="margin:0">
            <label>Button Label Shown on Website *</label>
            <input type="text" name="badge_text" required maxlength="100" placeholder="e.g. 🎯 IELTS &amp; TOEFL">
          </div>
          <div class="field" style="margin:0">
            <label>Automatic Email Subject *</label>
            <input type="text" name="email_subject" required maxlength="200" placeholder="e.g. ELI IELTS Preparation Details">
          </div>
          <div class="field" style="grid-column:1/-1;margin:0">
            <label>Automatic Email Message Sent When Visitor Selects This Option *</label>
            <textarea name="email_body" rows="3" required maxlength="4000" placeholder="Hello {student_name},&#10;&#10;Thank you for your interest in {program_title} at ELI Institute..."></textarea>
          </div>
        </div>
        <button type="submit" class="btn btn-yellow" style="margin-top:14px;color:#28104f">➕ Add Program Option &amp; Email ✓</button>
      </form>

      <!-- Existing Options List -->
      <div style="display:grid;gap:16px">
        {% for opt in footer_opts %}
        <div style="padding:18px 20px;border-radius:18px;background:#ffffff;border:1.5px solid #e5d8f4;box-shadow:0 6px 18px rgba(40,16,79,.05)">
          <form method="post" style="margin:0">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
            <input type="hidden" name="form_action" value="edit_footer_option">
            <input type="hidden" name="option_id" value="{{ opt.id }}">
            <div class="grid" style="grid-template-columns:1.1fr 1.1fr 1.3fr 0.7fr;gap:12px;align-items:end">
              <div class="field" style="margin:0">
                <label>Option Title *</label>
                <input type="text" name="title" required maxlength="100" value="{{ opt.title }}">
              </div>
              <div class="field" style="margin:0">
                <label>Button Label *</label>
                <input type="text" name="badge_text" required maxlength="100" value="{{ opt.badge_text }}">
              </div>
              <div class="field" style="margin:0">
                <label>Email Subject *</label>
                <input type="text" name="email_subject" required maxlength="200" value="{{ opt.email_subject }}">
              </div>
              <div class="field" style="margin:0">
                <label>Status</label>
                <select name="active" style="min-height:44px">
                  <option value="1" {% if opt.active %}selected{% endif %}>Visible</option>
                  <option value="0" {% if not opt.active %}selected{% endif %}>Hidden</option>
                </select>
              </div>
              <div class="field" style="grid-column:1/-1;margin:0">
                <label>Email Body Sent to Visitor for "{{ opt.title }}" *</label>
                <textarea name="email_body" rows="3" required maxlength="4000">{{ opt.email_body }}</textarea>
              </div>
            </div>
            <div style="display:flex;gap:10px;align-items:center;margin-top:12px">
              <button type="submit" class="btn btn-purple" style="padding:8px 16px;min-height:38px;font-size:13px">💾 Save Option &amp; Email ✓</button>
            </div>
          </form>
          <form method="post" style="margin-top:8px" data-confirm-title="Delete this footer option?" data-confirm-message="Option '{{ opt.title }}' will be removed from the footer selection bar.">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
            <input type="hidden" name="form_action" value="delete_footer_option">
            <input type="hidden" name="option_id" value="{{ opt.id }}">
            <button type="submit" class="btn" style="padding:6px 12px;min-height:32px;font-size:12px;background:#fff0f2;color:#a20a3b;box-shadow:none">🗑 Delete Option</button>
          </form>
        </div>
        {% endfor %}
      </div>
    </section>

    <section class="card" style="margin-top:24px">
      <form method="post" enctype="multipart/form-data">
        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
        <input type="hidden" name="form_action" value="save_site_texts">

        <h2 style="color:var(--purple);margin-top:0">1. Homepage Hero Banner (Top Welcome Section)</h2>
        <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
          <div class="field">
            <label>Hero Eyebrow / Kicker</label>
            <input name="hero_kicker" type="text" maxlength="120" value="{{ cfg.hero_kicker }}" required>
          </div>
          <div class="field">
            <label>Hero Main Headline</label>
            <input name="hero_title" type="text" maxlength="180" value="{{ cfg.hero_title }}" required>
          </div>
          <div class="field" style="grid-column:1/-1">
            <label>Hero Welcome Description</label>
            <textarea name="hero_subtitle" rows="2" maxlength="500">{{ cfg.hero_subtitle }}</textarea>
          </div>
          <div class="field">
            <label>Hero Call-to-Action Button Text</label>
            <input name="hero_cta_text" type="text" maxlength="80" value="{{ cfg.hero_cta_text }}">
          </div>
          <div class="field">
            <label>Hero Right-Side Image (Upload PNG/JPG/WEBP to replace default Big Ben photo)</label>
            <input type="file" name="hero_image_file" accept="image/png,image/jpeg,image/webp,image/gif" style="padding:10px;border:1px solid #d9d0e9;border-radius:12px;background:#fff;width:100%">
            <input type="hidden" name="remove_hero_image" id="remove-hero-img-flag" value="0">
            {% if cfg.hero_image and cfg.hero_image != 'big-ben.jpg' %}
              <div class="eli-saved-file-notice" style="display:flex;align-items:center;gap:10px;margin-top:8px;padding:8px 12px;border:1.5px solid #bfe6ce;border-radius:12px;background:#f0fbf4">
                <img src="{{ url_for('static', filename=cfg.hero_image) }}" alt="" style="width:60px;height:42px;object-fit:cover;border-radius:6px">
                <small style="flex:1;color:#176b3a;font-weight:800">Custom Hero Image Active</small>
                <button type="button" class="btn" data-eli-remove-saved="remove-hero-img-flag" style="padding:5px 10px;min-height:30px;font-size:11px;background:#fff0f2;color:#a20a3b">Restore Default Photo</button>
              </div>
            {% endif %}
          </div>
        </div>

        <hr style="border:0;border-top:1px solid #eadff4;margin:24px 0">

        <h2 style="color:var(--purple)">2. About ELI Institute Page (/about)</h2>
        <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
          <div class="field">
            <label>About Page Kicker</label>
            <input name="about_kicker" type="text" maxlength="120" value="{{ cfg.about_kicker }}">
          </div>
          <div class="field">
            <label>About Page Main Title</label>
            <input name="about_title" type="text" maxlength="180" value="{{ cfg.about_title }}">
          </div>
          <div class="field" style="grid-column:1/-1">
            <label>About Page Intro Description</label>
            <textarea name="about_subtitle" rows="2" maxlength="600">{{ cfg.about_subtitle }}</textarea>
          </div>
          <div class="field">
            <label>Skills Section Heading</label>
            <input name="about_section_title" type="text" maxlength="180" value="{{ cfg.about_section_title }}">
          </div>
          <div class="field">
            <label>Skills Section Description</label>
            <textarea name="about_section_text" rows="2" maxlength="800">{{ cfg.about_section_text }}</textarea>
          </div>
        <div style="margin-top:16px;padding:16px;border-radius:16px;background:#faf7ff;border:1.5px solid #e4d8f8">
          
        <div style="margin-top:16px;padding:18px;border-radius:16px;background:#f4effc;border:1.5px solid #d8c7f5">
          <h3 style="color:var(--purple);margin-top:0;margin-bottom:10px">🖼️ About Page Image &amp; Section Visibility (Show / Hide)</h3>
          <div class="field" style="margin-bottom:14px">
            <label>About Illustration Image (Upload PNG/JPG/WEBP to replace default illustration)</label>
            <input type="file" name="about_image_file" accept="image/png,image/jpeg,image/webp,image/gif" style="padding:10px;border:1px solid #d9d0e9;border-radius:12px;background:#fff;width:100%">
            <input type="hidden" name="remove_about_image" id="remove-about-img-flag" value="0">
            {% if cfg.about_image and cfg.about_image != 'eli-skills.png' %}
              <div style="display:flex;align-items:center;gap:10px;margin-top:8px;padding:8px 12px;border:1.5px solid #bfe6ce;border-radius:12px;background:#f0fbf4">
                <img src="{{ url_for('static', filename=cfg.about_image) }}" alt="" style="width:60px;height:42px;object-fit:cover;border-radius:6px">
                <small style="flex:1;color:#176b3a;font-weight:800">Custom About Image Active ({{ cfg.about_image }})</small>
                <button type="button" class="btn" onclick="document.getElementById('remove-about-img-flag').value='1';this.closest('form').submit();" style="padding:5px 10px;min-height:30px;font-size:11px;background:#fff0f2;color:#a20a3b">Restore Default Image</button>
              </div>
            {% endif %}
          </div>

          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px">
            <label style="display:flex;align-items:center;gap:8px;background:#fff;padding:10px 12px;border-radius:12px;border:1px solid #e0d3f5;cursor:pointer">
              <input type="checkbox" name="show_about_highlights" value="1" {% if cfg.show_about_highlights is not defined or cfg.show_about_highlights %}checked{% endif %}>
              <span>Show 4 Highlights Strip</span>
            </label>
            <label style="display:flex;align-items:center;gap:8px;background:#fff;padding:10px 12px;border-radius:12px;border:1px solid #e0d3f5;cursor:pointer">
              <input type="checkbox" name="show_about_image" value="1" {% if cfg.show_about_image is not defined or cfg.show_about_image %}checked{% endif %}>
              <span>Show Illustration Image</span>
            </label>
            <label style="display:flex;align-items:center;gap:8px;background:#fff;padding:10px 12px;border-radius:12px;border:1px solid #e0d3f5;cursor:pointer">
              <input type="checkbox" name="show_about_skills" value="1" {% if cfg.show_about_skills is not defined or cfg.show_about_skills %}checked{% endif %}>
              <span>Show 4 Skills Cards</span>
            </label>
            <label style="display:flex;align-items:center;gap:8px;background:#fff;padding:10px 12px;border-radius:12px;border:1px solid #e0d3f5;cursor:pointer">
              <input type="checkbox" name="show_about_tracks" value="1" {% if cfg.show_about_tracks is not defined or cfg.show_about_tracks %}checked{% endif %}>
              <span>Show Age Programs (Kids/Teens/Adults)</span>
            </label>
            <label style="display:flex;align-items:center;gap:8px;background:#fff;padding:10px 12px;border-radius:12px;border:1px solid #e0d3f5;cursor:pointer">
              <input type="checkbox" name="show_about_cta" value="1" {% if cfg.show_about_cta is not defined or cfg.show_about_cta %}checked{% endif %}>
              <span>Show Bottom Start-Test Banner</span>
            </label>
          </div>
        </div>
    
          <h3 style="color:var(--purple);margin-bottom:10px">🎯 About Page: 4 Skills, Age Levels &amp; Bottom CTA</h3>
          <div class="grid-2" style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
            <div><label>Skill 1 Title</label><input type="text" name="about_skill_1_title" value="{{ cfg.about_skill_1_title or 'Reading' }}"></div>
            <div><label>Skill 1 Description</label><input type="text" name="about_skill_1_desc" value="{{ cfg.about_skill_1_desc or 'Understand texts, identify main ideas, and grow useful vocabulary.' }}"></div>
            <div><label>Skill 2 Title</label><input type="text" name="about_skill_2_title" value="{{ cfg.about_skill_2_title or 'Writing' }}"></div>
            <div><label>Skill 2 Description</label><input type="text" name="about_skill_2_desc" value="{{ cfg.about_skill_2_desc or 'Express information and ideas clearly in written English.' }}"></div>
            <div><label>Skill 3 Title</label><input type="text" name="about_skill_3_title" value="{{ cfg.about_skill_3_title or 'Listening' }}"></div>
            <div><label>Skill 3 Description</label><input type="text" name="about_skill_3_desc" value="{{ cfg.about_skill_3_desc or 'Practise understanding spoken English in different situations.' }}"></div>
            <div><label>Skill 4 Title</label><input type="text" name="about_skill_4_title" value="{{ cfg.about_skill_4_title or 'Speaking' }}"></div>
            <div><label>Skill 4 Description</label><input type="text" name="about_skill_4_desc" value="{{ cfg.about_skill_4_desc or 'Build confidence communicating ideas and joining conversations.' }}"></div>
          </div>
          <div class="grid-3" style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:12px">
            <div><label>🧸 Kids Levels Badge</label><input type="text" name="about_kids_levels" value="{{ cfg.about_kids_levels or 'A0 (Kids Starter) → C1 (Kids 5)' }}"></div>
            <div><label>🎒 Teens Levels Badge</label><input type="text" name="about_teens_levels" value="{{ cfg.about_teens_levels or 'A0 (T1.1) → C1 (T4)' }}"></div>
            <div><label>💼 Adults Levels Badge</label><input type="text" name="about_adults_levels" value="{{ cfg.about_adults_levels or 'PreA1 (A0) → C2' }}"></div>
            <div><label>🧸 Kids Description</label><input type="text" name="about_kids_desc" value="{{ cfg.about_kids_desc or 'Interactive foundations building natural pronunciation and confidence early.' }}"></div>
            <div><label>🎒 Teens Description</label><input type="text" name="about_teens_desc" value="{{ cfg.about_teens_desc or 'Structured speaking, listening, and grammar supporting school excellence.' }}"></div>
            <div><label>💼 Adults Description</label><input type="text" name="about_adults_desc" value="{{ cfg.about_adults_desc or 'General and intensive courses for university, career growth, and communication.' }}"></div>
          </div>
          <div style="margin-top:12px">
            <label>Bottom Call-to-Action Title</label>
            <input type="text" name="about_cta_title" value="{{ cfg.about_cta_title or 'Find your starting point' }}">
          </div>
          <div style="margin-top:10px">
            <label>Bottom Call-to-Action Description</label>
            <textarea name="about_cta_text" rows="2">{{ cfg.about_cta_text or 'Take the placement test to receive a preliminary recommendation based on your selected age group and answers. Your result guides you to the right ELI starting level.' }}</textarea>
          </div>
        </div>
    
        </div>

        <hr style="border:0;border-top:1px solid #eadff4;margin:24px 0">

        <h2 style="color:var(--purple)">3. Manage Footer Sections (Show / Hide &amp; Customize Texts)</h2>
        <div style="padding:16px 20px;border-radius:16px;background:#faf6ff;border:1.5px solid #dfd0f2;margin-bottom:18px">
          <strong style="display:block;color:#28104f;font-size:15px;margin-bottom:10px">👁️ Footer Sections Visibility (Show / Hide)</strong>
          <div style="display:grid;gap:10px">
            <label style="display:flex;align-items:center;gap:10px;margin:0;cursor:pointer;font-size:14px;color:#47257A;font-weight:800">
              <input type="checkbox" name="show_footer_offers" value="1" {% if cfg.show_footer_offers != 0 %}checked{% endif %} style="width:18px;height:18px;accent-color:#47257A">
              <span>🎓 Show Program Selection Box in Footer (Uncheck to Hide)</span>
            </label>
            <label style="display:flex;align-items:center;gap:10px;margin:0;cursor:pointer;font-size:14px;color:#47257A;font-weight:800">
              <input type="checkbox" name="show_footer_columns" value="1" {% if cfg.show_footer_columns != 0 %}checked{% endif %} style="width:18px;height:18px;accent-color:#47257A">
              <span>🏛️ Show Multi-Column Navigation Links &amp; Brand Bio in Footer (Uncheck to Hide)</span>
            </label>
            <label style="display:flex;align-items:center;gap:10px;margin:0;cursor:pointer;font-size:14px;color:#47257A;font-weight:800">
              <input type="checkbox" name="show_footer_socials" value="1" {% if cfg.show_footer_socials != 0 %}checked{% endif %} style="width:18px;height:18px;accent-color:#47257A">
              <span>📍 Show Social Media &amp; Google Maps Icons in Footer (Uncheck to Hide)</span>
            </label>
          </div>
        </div>
        <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
          <div class="field">
            <label>Footer Section Top Badge</label>
            <input name="footer_offer_badge" type="text" maxlength="140" value="{{ '✦ EXPLORE ELI INSTITUTE PROGRAMS' if ('VOUCHER' in (cfg.footer_offer_badge or '') or 'OFFER' in (cfg.footer_offer_badge or '')) else cfg.footer_offer_badge }}">
          </div>
          <div class="field">
            <label>Footer Section Main Headline</label>
            <input name="footer_offer_title" type="text" maxlength="180" value="{{ 'Choose Your English Program at ELI' if ('Offer' in (cfg.footer_offer_title or '') or 'Voucher' in (cfg.footer_offer_title or '')) else cfg.footer_offer_title }}">
          </div>
          <div class="field" style="grid-column:1/-1">
            <label>Footer Section Subtitle</label>
            <textarea name="footer_offer_subtitle" rows="2" maxlength="500">{{ 'Select your program below and enter your contact details to receive program information and schedule guidance.' if ('Voucher' in (cfg.footer_offer_subtitle or '') or 'Discount' in (cfg.footer_offer_subtitle or '')) else cfg.footer_offer_subtitle }}</textarea>
          </div>
          <div class="field">
            <label>Footer Brand Tagline</label>
            <input name="footer_brand_tagline" type="text" maxlength="140" value="{{ cfg.footer_brand_tagline }}">
          </div>
          <div class="field">
            <label>Footer Copyright Line</label>
            <input name="footer_copyright" type="text" maxlength="200" value="{{ cfg.footer_copyright }}">
          </div>
          <div class="field" style="grid-column:1/-1">
            <label>Footer Institute Short Bio</label>
            <textarea name="footer_brand_bio" rows="2" maxlength="600">{{ cfg.footer_brand_bio }}</textarea>
          </div>
        </div>

        <button class="btn btn-yellow" type="submit" style="margin-top:18px">Save All Page Texts &amp; Settings ✓</button>
      </form>
    </section>
    """, cfg=cfg, footer_opts=footer_opts, search_opts=search_opts, csrf_token_value=get_csrf_token())
    return page("Manage About & Site Content", content)


@app.route("/admin/notification-templates", methods=["GET", "POST"])
@admin_required
def admin_notification_templates():
    """Manage all automated student/teacher/admin phone & desktop push notifications, emails, chat messages,
    and Custom Scheduled / Event-Triggered Email Campaigns.
    """
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        process_due_scheduled_campaigns()
    except Exception:
        pass

    with get_db() as conn:
        sched_nums = sorted({
            int(r["group_number"] or 1)
            for r in conn.execute("SELECT DISTINCT COALESCE(group_number, 1) AS group_number FROM course_schedules WHERE active=1").fetchall()
        } | {1, 2, 3, 4, 5, 6})
    available_group_labels = [f"Group {n:02d}" for n in sched_nums]
    all_cats = get_all_categories()

    if request.method == "POST":
        form_action = request.form.get("form_action", "save_template")
        return_to = request.form.get("return_to", "")

        if form_action == "save_push_settings":
            global_push = 1 if request.form.get("global_push_enabled") == "1" else 0
            admin_push = 1 if request.form.get("admin_push_enabled") == "1" else 0
            student_push = 1 if request.form.get("student_push_enabled") == "1" else 0
            teacher_push = 1 if request.form.get("teacher_push_enabled") == "1" else 0
            play_sound = 1 if request.form.get("play_sound") == "1" else 0
            with get_db() as conn:
                conn.execute(
                    """UPDATE push_notification_settings
                       SET global_push_enabled=?, admin_push_enabled=?, student_push_enabled=?,
                           teacher_push_enabled=?, play_sound=?, updated_at=?
                       WHERE id=1""",
                    (global_push, admin_push, student_push, teacher_push, play_sound, now_str),
                )
                conn.commit()
            flash("✓ Phone & Desktop Live Push Notification settings saved!", "success")
            if return_to == "dashboard":
                return redirect(url_for("admin") + "#admin-notifications-center")
            return redirect(url_for("admin_notification_templates"))

        if form_action == "save_custom_campaign":
            camp_id = request.form.get("campaign_id", type=int)
            title = (request.form.get("title") or "").strip()[:180] or "Custom ELI Email Message"
            trigger_type = (request.form.get("trigger_type") or "immediate").strip().lower()
            if trigger_type not in {"immediate", "scheduled", "event"}:
                trigger_type = "immediate"
            trigger_event = (request.form.get("trigger_event") or "schedule_registration").strip() if trigger_type == "event" else ""
            scheduled_at = (request.form.get("scheduled_at") or "").strip()[:25] if trigger_type == "scheduled" else ""
            target_audience = (request.form.get("target_audience") or "all_students").strip()
            target_category = (request.form.get("target_category") or "all").strip()
            target_format = (request.form.get("target_format") or "all").strip()
            target_level = (request.form.get("target_level") or "all").strip()
            target_group = (request.form.get("target_group") or "all").strip()
            custom_recipient_email = (request.form.get("custom_recipient_email") or "").strip()[:500]
            email_theme = (request.form.get("email_theme") or "celebration").strip()
            email_subject = (request.form.get("email_subject") or "").strip()[:240] or title
            email_body = (request.form.get("email_body") or "").strip()[:8000]
            send_chat = 1 if request.form.get("send_chat") == "1" else 0
            chat_message = (request.form.get("chat_message") or "").strip()[:2000]

            init_status = "scheduled" if trigger_type == "scheduled" else ("active_rule" if trigger_type == "event" else "pending")

            with get_db() as conn:
                if camp_id:
                    conn.execute(
                        """UPDATE custom_email_campaigns
                           SET title=?, trigger_type=?, trigger_event=?, scheduled_at=?,
                               target_audience=?, target_category=?, target_format=?, target_level=?, target_group=?,
                               custom_recipient_email=?, email_theme=?, email_subject=?, email_body=?,
                               send_chat=?, chat_message=?, status=?, active=1
                           WHERE id=?""",
                        (
                            title, trigger_type, trigger_event, scheduled_at,
                            target_audience, target_category, target_format, target_level, target_group,
                            custom_recipient_email, email_theme, email_subject, email_body,
                            send_chat, chat_message, init_status, camp_id,
                        ),
                    )
                    saved_id = camp_id
                else:
                    cur = conn.execute(
                        """INSERT INTO custom_email_campaigns
                           (title, trigger_type, trigger_event, scheduled_at,
                            target_audience, target_category, target_format, target_level, target_group,
                            custom_recipient_email, email_theme, email_subject, email_body,
                            send_chat, chat_message, active, status, sent_count, last_sent_at, created_at)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, 0, '', ?)""",
                        (
                            title, trigger_type, trigger_event, scheduled_at,
                            target_audience, target_category, target_format, target_level, target_group,
                            custom_recipient_email, email_theme, email_subject, email_body,
                            send_chat, chat_message, init_status, now_str,
                        ),
                    )
                    saved_id = cur.lastrowid
                conn.commit()

            if trigger_type == "immediate":
                em_cnt, ch_cnt = execute_custom_email_campaign(saved_id)
                flash(
                    f"🚀 Email Campaign '{title}' Sent Immediately!||Delivered to {em_cnt} email address(es)" + (f" and {ch_cnt} in-app chat box(es)." if ch_cnt else "."),
                    "success",
                )
            elif trigger_type == "scheduled":
                # Check if the chosen scheduled date/time is already due right now
                process_due_scheduled_campaigns()
                flash(
                    f"📅 Custom Email '{title}' Scheduled!||It will be sent automatically on {scheduled_at.replace('T', ' at ')} (or you can click 'Send Now' anytime).",
                    "success",
                )
            else:
                flash(
                    f"⚡ Automated Email Rule '{title}' Saved & Active!||It will be sent automatically whenever the selected event occurs.",
                    "success",
                )

            if return_to == "dashboard":
                return redirect(url_for("admin") + "#students-directory")
            return redirect(url_for("admin_notification_templates") + "#custom-campaigns-registry")

        if form_action == "send_campaign_now":
            cid = request.form.get("campaign_id", type=int)
            if cid:
                em_cnt, ch_cnt = execute_custom_email_campaign(cid)
                flash(f"✉️ Campaign sent now to {em_cnt} email recipient(s)" + (f" and {ch_cnt} chat box(es)!" if ch_cnt else "!"), "success")
            if return_to == "dashboard":
                return redirect(url_for("admin") + "#students-directory")
            return redirect(url_for("admin_notification_templates") + "#custom-campaigns-registry")

        if form_action == "toggle_campaign_active":
            cid = request.form.get("campaign_id", type=int)
            if cid:
                with get_db() as conn:
                    row = conn.execute("SELECT active FROM custom_email_campaigns WHERE id=?", (cid,)).fetchone()
                    if row:
                        new_act = 0 if row["active"] else 1
                        conn.execute("UPDATE custom_email_campaigns SET active=? WHERE id=?", (new_act, cid))
                        conn.commit()
                flash("✓ Campaign status updated!", "success")
            return redirect(url_for("admin_notification_templates") + "#custom-campaigns-registry")

        if form_action == "delete_notification_template":
            t_key = request.form.get("event_key", "").strip()
            if t_key:
                with get_db() as conn:
                    conn.execute("DELETE FROM notification_templates WHERE event_key=?", (t_key,))
                    conn.commit()
                flash("🗑 Email template deleted.", "info")
            return redirect(url_for("admin_notification_templates"))

        if form_action == "delete_campaign":
            cid = request.form.get("campaign_id", type=int)
            if cid:
                with get_db() as conn:
                    conn.execute("DELETE FROM custom_email_campaigns WHERE id=?", (cid,))
                    conn.commit()
                flash("🗑 Custom email campaign deleted.", "info")
            return redirect(url_for("admin_notification_templates") + "#custom-campaigns-registry")

        event_key = request.form.get("event_key", "").strip()
        send_email = 1 if request.form.get("send_email") == "1" else 0
        send_chat = 1 if request.form.get("send_chat") == "1" else 0
        email_subject = request.form.get("email_subject", "").strip()[:240]
        email_body = request.form.get("email_body", "").strip()[:5000]
        chat_message = request.form.get("chat_message", "").strip()[:2000]
        with get_db() as conn:
            conn.execute(
                """UPDATE notification_templates
                   SET send_email=?, send_chat=?, email_subject=?, email_body=?, chat_message=?, updated_at=?
                   WHERE event_key=?""",
                (send_email, send_chat, email_subject, email_body, chat_message, now_str, event_key),
            )
            conn.commit()
        flash("✓ Notification & Email template updated successfully!", "success")
        return redirect(url_for("admin_notification_templates"))

    edit_campaign_id = request.args.get("edit_campaign", type=int)
    editing_campaign = None
    push_cfg = get_push_notification_settings()
    with get_db() as conn:
        templates_list = [dict(r) for r in conn.execute("SELECT * FROM notification_templates ORDER BY event_title ASC").fetchall()]
        custom_campaigns = [dict(r) for r in conn.execute("SELECT * FROM custom_email_campaigns ORDER BY id DESC").fetchall()]
        if edit_campaign_id:
            erow = conn.execute("SELECT * FROM custom_email_campaigns WHERE id=?", (edit_campaign_id,)).fetchone()
            if erow:
                editing_campaign = dict(erow)

    content = render_template_string("""
    <section class="hero">
      <div class="kicker">🔔 Admin · Custom Email Creator, Scheduler &amp; Automated Rules</div>
      <h1>Manage Push Notifications, Custom Emails &amp; Schedules</h1>
      <p>Create and send any custom email message immediately, schedule it for a specific date &amp; time, or set it as an automatic rule triggered by website events.</p>
      <div class="actions" style="display:flex;gap:10px;flex-wrap:wrap">
        <a class="btn btn-yellow" href="#custom-email-studio" style="color:#28104f">➕ Create / Schedule New Email ↓</a>
        <a class="btn btn-purple" href="#custom-campaigns-registry" style="border:1px solid rgba(255,255,255,.35)">📋 View Scheduled &amp; Custom Emails ({{ custom_campaigns|length }}) ↓</a>
        <a class="btn btn-purple" href="{{ url_for('admin') }}" style="border:1px solid rgba(255,255,255,.35)">← Back to Main Dashboard</a>
        <a class="btn btn-purple" href="{{ url_for('admin_homepage') }}" style="border:1px solid rgba(255,255,255,.35)">← Back to Site Manager</a>
      </div>
    </section>

    <!-- 1. CUSTOM EMAIL CREATOR, SCHEDULER & EVENT RULE STUDIO -->
    <section class="card" id="custom-email-studio" style="margin-top:22px;border:2.5px solid #d4bdf0;background:linear-gradient(145deg,#ffffff 0%,#faf5ff 100%);box-shadow:0 18px 44px rgba(48,16,91,.10)">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:14px;flex-wrap:wrap;margin-bottom:16px;padding-bottom:14px;border-bottom:1.5px solid #eadff4">
        <div>
          <span class="pill" style="background:#28104f;color:#ffde00;font-weight:900;margin-bottom:6px">✉️ CUSTOM EMAIL CREATOR · SCHEDULER · AUTOMATIC TRIGGERS</span>
          <h2 style="margin:0;color:#28104f">{% if editing_campaign %}✏️ Edit Custom Email / Rule: {{ editing_campaign.title }}{% else %}➕ Create &amp; Schedule Custom Email Message or Automated Rule{% endif %}</h2>
          <p class="muted" style="margin:4px 0 0">Write any email message, choose <strong>when it is sent</strong> (Immediately, on a Scheduled Date &amp; Time, or Automatically on an Event), and select <strong>who receives it</strong>.</p>
        </div>
        {% if editing_campaign %}
        <a class="btn" href="{{ url_for('admin_notification_templates') }}#custom-email-studio" style="background:#f3ebfc;color:#47257A;padding:9px 15px;min-height:38px;font-size:13px">✕ Cancel Edit</a>
        {% endif %}
      </div>

      <form method="post" action="{{ url_for('admin_notification_templates') }}">
        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
        <input type="hidden" name="form_action" value="save_custom_campaign">
        {% if editing_campaign %}<input type="hidden" name="campaign_id" value="{{ editing_campaign.id }}">{% endif %}

        <!-- STEP A: TITLE, WHEN TO SEND (TRIGGER) & DESIGN THEME -->
        <div style="padding:18px;border-radius:18px;background:#ffffff;border:1.5px solid #e4d6f5;margin-bottom:16px">
          <strong style="display:block;color:#47257A;font-size:14px;margin-bottom:12px">1. Message Title &amp; When to Send (Delivery Timing)</strong>
          <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px">
            <div class="field" style="margin:0">
              <label>Campaign / Message Name (For Admin Reference) *</label>
              <input type="text" name="title" required maxlength="180" value="{{ editing_campaign.title if editing_campaign else '' }}" placeholder="e.g. Exam Date Reminder / Payment Reminder / Holiday Notice">
            </div>

            <div class="field" style="margin:0">
              <label>⏰ When Should This Email Be Sent? *</label>
              <select name="trigger_type" id="camp-trigger-type" onchange="window.eliSyncCampaignFormUI && window.eliSyncCampaignFormUI()" required>
                <option value="immediate" {% if not editing_campaign or editing_campaign.trigger_type == 'immediate' %}selected{% endif %}>🚀 Send Immediately Now (When Clicking Save)</option>
                <option value="scheduled" {% if editing_campaign and editing_campaign.trigger_type == 'scheduled' %}selected{% endif %}>📅 Schedule for a Specific Date &amp; Time</option>
                <option value="event" {% if editing_campaign and editing_campaign.trigger_type == 'event' %}selected{% endif %}>⚡ Automatic Event Rule (When Student Registers / Pays / etc.)</option>
              </select>
            </div>

            <div class="field" id="camp-scheduled-wrap" style="margin:0;display:none">
              <label>📅 Scheduled Date &amp; Time *</label>
              <input type="datetime-local" name="scheduled_at" id="camp-scheduled-input" value="{{ editing_campaign.scheduled_at if editing_campaign else '' }}" style="width:100%;padding:12px 14px;border:1px solid #ddd4eb;border-radius:12px;font:inherit">
            </div>

            <div class="field" id="camp-event-wrap" style="margin:0;display:none">
              <label>⚡ Choose Automatic Website Event *</label>
              <select name="trigger_event" id="camp-event-select">
                <option value="schedule_registration" {% if editing_campaign and editing_campaign.trigger_event == 'schedule_registration' %}selected{% endif %}>1. When Student Registers in Group / Schedule (In-Class or Live)</option>
                <option value="online_registration" {% if editing_campaign and editing_campaign.trigger_event == 'online_registration' %}selected{% endif %}>2. When Student Registers in Self-Paced Online Course</option>
                <option value="payment_approved_schedule" {% if editing_campaign and editing_campaign.trigger_event == 'payment_approved_schedule' %}selected{% endif %}>3. When Group / Schedule Payment is Approved (Unlocked)</option>
                <option value="payment_approved_online" {% if editing_campaign and editing_campaign.trigger_event == 'payment_approved_online' %}selected{% endif %}>4. When Online Course Payment is Approved (Unlocked)</option>
                <option value="meet_link_ready" {% if editing_campaign and editing_campaign.trigger_event == 'meet_link_ready' %}selected{% endif %}>5. When Live Google Meet Link is Added or Updated</option>
                <option value="waitlist_seat_opened" {% if editing_campaign and editing_campaign.trigger_event == 'waitlist_seat_opened' %}selected{% endif %}>6. When Seat Opens on Waiting List</option>
                <option value="manual_student_registration" {% if editing_campaign and editing_campaign.trigger_event == 'manual_student_registration' %}selected{% endif %}>7. When Student is Added Manually at Reception</option>
                <option value="voucher_offer_claimed" {% if editing_campaign and editing_campaign.trigger_event == 'voucher_offer_claimed' %}selected{% endif %}>8. When Visitor Claims Footer Discount Voucher</option>
                <option value="teacher_welcome_registration" {% if editing_campaign and editing_campaign.trigger_event == 'teacher_welcome_registration' %}selected{% endif %}>9. When New Teacher Registers or is Added</option>
              </select>
            </div>

            <div class="field" style="margin:0">
              <label>🎨 Email Visual Theme</label>
              <select name="email_theme">
                <option value="celebration" {% if not editing_campaign or editing_campaign.email_theme == 'celebration' %}selected{% endif %}>🎉 Royal Purple &amp; Gold Celebration</option>
                <option value="classroom" {% if editing_campaign and editing_campaign.email_theme == 'classroom' %}selected{% endif %}>🎥 Classroom / Academic Notice</option>
                <option value="voucher" {% if editing_campaign and editing_campaign.email_theme == 'voucher' %}selected{% endif %}>🎁 Special Offer / Voucher Card</option>
                <option value="auto" {% if editing_campaign and editing_campaign.email_theme == 'auto' %}selected{% endif %}>🏛️ Official Standard ELI Letter</option>
              </select>
            </div>
          </div>
        </div>

        <!-- STEP B: WHO RECEIVES THIS EMAIL (TARGET AUDIENCE & FILTERS) -->
        <div style="padding:18px;border-radius:18px;background:#ffffff;border:1.5px solid #e4d6f5;margin-bottom:16px">
          <strong style="display:block;color:#47257A;font-size:14px;margin-bottom:12px">2. Who Should Receive This Message? (Target Audience &amp; Filters)</strong>
          <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px">
            <div class="field" style="margin:0">
              <label>👥 Target Recipients *</label>
              <select name="target_audience" id="camp-target-audience" onchange="window.eliSyncCampaignFormUI && window.eliSyncCampaignFormUI()">
                <option value="all_students" {% if not editing_campaign or editing_campaign.target_audience == 'all_students' %}selected{% endif %}>👩‍🎓 All Registered Students (Matching Filters)</option>
                <option value="paid_students" {% if editing_campaign and editing_campaign.target_audience == 'paid_students' %}selected{% endif %}>✅ Paid / Unlocked Students Only</option>
                <option value="unpaid_students" {% if editing_campaign and editing_campaign.target_audience == 'unpaid_students' %}selected{% endif %}>⏳ Unpaid / Pending Students Only (Payment Reminder)</option>
                <option value="waiting_list" {% if editing_campaign and editing_campaign.target_audience == 'waiting_list' %}selected{% endif %}>📋 Students on Group Waiting List</option>
                <option value="teachers" {% if editing_campaign and editing_campaign.target_audience == 'teachers' %}selected{% endif %}>👨‍🏫 All Active Teachers / Instructors</option>
                <option value="custom_email" {% if editing_campaign and editing_campaign.target_audience == 'custom_email' %}selected{% endif %}>✉️ Specific Email Address(es) (Enter Manually)</option>
              </select>
            </div>

            <div class="field" id="camp-custom-email-wrap" style="margin:0;display:none;grid-column:span 2">
              <label>✉️ Enter Recipient Email Address(es) (comma-separated) *</label>
              <input type="text" name="custom_recipient_email" value="{{ editing_campaign.custom_recipient_email if editing_campaign else '' }}" placeholder="e.g. student1@gmail.com, student2@gmail.com">
            </div>

            <div class="field camp-student-filter" style="margin:0">
              <label>🏫 Study Format Filter</label>
              <select name="target_format">
                <option value="all" {% if not editing_campaign or editing_campaign.target_format == 'all' %}selected{% endif %}>All Formats (In-Class, Live &amp; Online)</option>
                <option value="in-class" {% if editing_campaign and editing_campaign.target_format == 'in-class' %}selected{% endif %}>🏫 In-Class Only (Biskra Campus)</option>
                <option value="live" {% if editing_campaign and editing_campaign.target_format == 'live' %}selected{% endif %}>🎥 Live Online Only (Google Meet)</option>
                <option value="online" {% if editing_campaign and editing_campaign.target_format == 'online' %}selected{% endif %}>💻 Self-Paced Online Only</option>
              </select>
            </div>

            <div class="field camp-student-filter" style="margin:0">
              <label>🎓 Age Category Filter</label>
              <select name="target_category">
                <option value="all" {% if not editing_campaign or editing_campaign.target_category == 'all' %}selected{% endif %}>All Categories (Adults, Teens, Kids)</option>
                {% for cat_k, cat_v in categories.items() %}
                <option value="{{ cat_k }}" {% if editing_campaign and editing_campaign.target_category == cat_k %}selected{% endif %}>{{ cat_v.name }} ({{ cat_v.age }})</option>
                {% endfor %}
              </select>
            </div>

            <div class="field camp-student-filter" style="margin:0">
              <label>📊 Level Filter</label>
              <select name="target_level">
                <option value="all" {% if not editing_campaign or editing_campaign.target_level == 'all' %}selected{% endif %}>All Levels (A0–C1)</option>
                {% for lv in ['A0', 'A1', 'A2', 'B1', 'B2', 'C1'] %}
                <option value="{{ lv }}" {% if editing_campaign and editing_campaign.target_level == lv %}selected{% endif %}>Level {{ lv }}</option>
                {% endfor %}
              </select>
            </div>

            <div class="field camp-student-filter" style="margin:0">
              <label>👥 Group Filter</label>
              <select name="target_group">
                <option value="all" {% if not editing_campaign or editing_campaign.target_group == 'all' %}selected{% endif %}>All Groups</option>
                {% for g_lbl in available_group_labels %}
                <option value="{{ g_lbl }}" {% if editing_campaign and editing_campaign.target_group == g_lbl %}selected{% endif %}>{{ g_lbl }}</option>
                {% endfor %}
              </select>
            </div>
          </div>
        </div>

        <!-- STEP C: EMAIL SUBJECT, BODY & OPTIONAL IN-APP CHAT MESSAGE -->
        <div style="padding:18px;border-radius:18px;background:#ffffff;border:1.5px solid #e4d6f5;margin-bottom:16px">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:10px">
            <strong style="color:#47257A;font-size:14px">3. Email Subject, Message Content &amp; Optional Chat Box Delivery</strong>
            <label style="display:inline-flex;align-items:center;gap:8px;margin:0;cursor:pointer;font-weight:850;color:#47257A;font-size:13px">
              <input type="checkbox" name="send_chat" value="1" {% if not editing_campaign or editing_campaign.send_chat %}checked{% endif %} style="width:17px;height:17px;accent-color:#47257A">
              <span>💬 Also send to Student/Teacher In-App Chat Box</span>
            </label>
          </div>

          <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:12px;font-size:12px">
            <span class="muted" style="font-weight:700">Click to insert placeholder:</span>
            {% for ph in ['{student_name}', '{course_name}', '{level}', '{group_name}', '{days}', '{time}', '{start_date}', '{meet_url}', '{login_url}'] %}
            <button type="button" onclick="window.eliInsertPlaceholder && window.eliInsertPlaceholder('{{ ph }}')" style="padding:4px 9px;border-radius:8px;border:1px solid #d8c4f2;background:#f5effc;color:#47257A;font-family:monospace;font-size:11.5px;font-weight:800;cursor:pointer">{{ ph }}</button>
            {% endfor %}
          </div>

          <div class="field" style="margin-bottom:12px">
            <label>✉️ Email Subject Line *</label>
            <input type="text" name="email_subject" id="camp-email-subject" required maxlength="240" value="{{ editing_campaign.email_subject if editing_campaign else '' }}" placeholder="e.g. Important Update for {student_name} — {course_name} | ELI Institute">
          </div>

          <div class="grid" style="grid-template-columns:1.35fr 1fr;gap:14px">
            <div class="field" style="margin:0">
              <label>📝 Email Body Text (Automatically wrapped in Official ELI Logo &amp; Royal Purple Frame) *</label>
              <textarea name="email_body" id="camp-email-body" rows="6" required placeholder="Hello {student_name},&#10;&#10;Write your custom email message here...">{{ editing_campaign.email_body if editing_campaign else '' }}</textarea>
            </div>
            <div class="field" style="margin:0">
              <label>💬 In-App Chat Box Message (Optional — leave blank to use Email Body)</label>
              <textarea name="chat_message" id="camp-chat-body" rows="6" placeholder="Optional shorter message for the student's Course Chat Box on the website...">{{ editing_campaign.chat_message if editing_campaign else '' }}</textarea>
            </div>
          </div>
        </div>

        <div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap">
          <button type="submit" class="btn btn-yellow" id="camp-submit-btn" style="color:#28104f;padding:13px 26px;font-size:15px">🚀 Send / Save Custom Email Campaign ✓</button>
        </div>
      </form>
    </section>

    <!-- 2. SCHEDULED & CUSTOM EMAIL CAMPAIGNS REGISTRY TABLE -->
    <section class="card" id="custom-campaigns-registry" style="margin-top:22px">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:14px">
        <div>
          <span class="kicker">CUSTOM &amp; SCHEDULED EMAILS ARCHIVE</span>
          <h2 style="margin:4px 0 0">📋 Your Custom Emails, Scheduled Messages &amp; Active Rules ({{ custom_campaigns|length }})</h2>
        </div>
      </div>

      {% if custom_campaigns %}
      <div class="results-table-wrap">
        <table class="results-table" style="min-width:960px">
          <thead>
            <tr>
              <th>Title &amp; Subject</th>
              <th>When to Send (Trigger)</th>
              <th>Target Audience &amp; Filters</th>
              <th>Status &amp; Sent Count</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {% for c in custom_campaigns %}
            <tr>
              <td>
                <strong style="color:#28104f;font-size:14.5px">{{ c.title }}</strong><br>
                <small class="muted">✉️ {{ c.email_subject }}</small>
                {% if c.send_chat %}<br><span class="pill" style="font-size:10px;padding:2px 8px;background:#e0f2fe;color:#0369a1">+ 💬 In-App Chat</span>{% endif %}
              </td>
              <td>
                {% if c.trigger_type == 'immediate' %}
                  <span class="pill" style="background:#f3ebfc;color:#47257A">🚀 Immediate Broadcast</span>
                {% elif c.trigger_type == 'scheduled' %}
                  <span class="pill" style="background:#fff7d6;color:#785d00">📅 Scheduled: {{ c.scheduled_at|replace('T', ' ') }}</span>
                {% else %}
                  <span class="pill" style="background:#dcfce7;color:#166534">⚡ Event: {{ c.trigger_event }}</span>
                {% endif %}
              </td>
              <td>
                <strong style="font-size:13px">{{ c.target_audience|replace('_', ' ')|title }}</strong>
                {% if c.target_audience == 'custom_email' and c.custom_recipient_email %}
                  <br><small class="muted">{{ c.custom_recipient_email }}</small>
                {% else %}
                  <br><small class="muted">Format: {{ c.target_format|upper }} · Cat: {{ c.target_category|title }} · Lvl: {{ c.target_level|upper }} · {{ c.target_group }}</small>
                {% endif %}
              </td>
              <td>
                {% if not c.active %}
                  <span class="pill" style="background:#fee2e2;color:#991b1b">⏸ Paused</span>
                {% elif c.status == 'scheduled' %}
                  <span class="pill" style="background:#fef3c7;color:#92400e">⏳ Waiting for Scheduled Time</span>
                {% elif c.status == 'active_rule' %}
                  <span class="pill" style="background:#dcfce7;color:#166534">⚡ Active Rule ({{ c.sent_count }} sent)</span>
                {% else %}
                  <span class="pill" style="background:#dcfce7;color:#166534">✓ Sent ({{ c.sent_count }} delivered)</span>
                {% endif %}
                {% if c.last_sent_at %}<br><small class="muted" style="font-size:11px">Last sent: {{ c.last_sent_at }}</small>{% endif %}
              </td>
              <td>
                <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
                  <form method="post" style="margin:0">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <input type="hidden" name="form_action" value="send_campaign_now">
                    <input type="hidden" name="campaign_id" value="{{ c.id }}">
                    <button type="submit" class="btn btn-yellow" style="padding:7px 11px;min-height:34px;font-size:12px;color:#28104f">▶️ Send Now</button>
                  </form>
                  <a class="btn" href="{{ url_for('admin_notification_templates', edit_campaign=c.id) }}#custom-email-studio" style="padding:7px 11px;min-height:34px;font-size:12px;background:#f3ebfc;color:#47257A">✏️ Edit</a>
                  {% if c.trigger_type in ('scheduled', 'event') %}
                  <form method="post" style="margin:0">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <input type="hidden" name="form_action" value="toggle_campaign_active">
                    <input type="hidden" name="campaign_id" value="{{ c.id }}">
                    <button type="submit" class="btn" style="padding:7px 11px;min-height:34px;font-size:12px;background:#fef3c7;color:#92400e">{{ '⏸ Pause' if c.active else '▶️ Activate' }}</button>
                  </form>
                  {% endif %}
                  <form method="post" style="margin:0" onsubmit="return confirm('Delete this custom email campaign?');">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <input type="hidden" name="form_action" value="delete_campaign">
                    <input type="hidden" name="campaign_id" value="{{ c.id }}">
                    <button type="submit" class="btn delete-btn" style="padding:7px 11px;min-height:34px;font-size:12px">🗑 Delete</button>
                  </form>
                </div>
              </td>
            </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
      {% else %}
      <div class="admin-empty-state" style="padding:28px 18px">
        <h3 style="margin:0 0 6px">No custom or scheduled emails created yet</h3>
        <p class="muted" style="margin:0">Use the studio form above to send an immediate broadcast, schedule an email for a future date/time, or add an automatic event rule.</p>
      </div>
      {% endif %}
    </section>

    <script>
    (() => {
      const trigSel = document.getElementById('camp-trigger-type');
      const schedWrap = document.getElementById('camp-scheduled-wrap');
      const schedInput = document.getElementById('camp-scheduled-input');
      const evWrap = document.getElementById('camp-event-wrap');
      const audSel = document.getElementById('camp-target-audience');
      const customEmWrap = document.getElementById('camp-custom-email-wrap');
      const studentFilters = document.querySelectorAll('.camp-student-filter');
      const submitBtn = document.getElementById('camp-submit-btn');

      window.eliSyncCampaignFormUI = function() {
        const t = trigSel ? trigSel.value : 'immediate';
        if (schedWrap) schedWrap.style.display = (t === 'scheduled') ? 'block' : 'none';
        if (schedInput) schedInput.required = (t === 'scheduled');
        if (evWrap) evWrap.style.display = (t === 'event') ? 'block' : 'none';

        const aud = audSel ? audSel.value : 'all_students';
        if (customEmWrap) customEmWrap.style.display = (aud === 'custom_email') ? 'block' : 'none';
        studentFilters.forEach(el => {
          el.style.display = (aud === 'custom_email' || aud === 'teachers') ? 'none' : 'block';
        });

        if (submitBtn) {
          if (t === 'immediate') submitBtn.textContent = '🚀 Send Email Message Immediately Now ✓';
          else if (t === 'scheduled') submitBtn.textContent = '📅 Save & Schedule Email for Selected Date/Time ✓';
          else submitBtn.textContent = '⚡ Save & Activate Automatic Event Email Rule ✓';
        }
      };

      let lastFocusedField = document.getElementById('camp-email-body');
      ['camp-email-subject', 'camp-email-body', 'camp-chat-body'].forEach(id => {
        const el = document.getElementById(id);
        el?.addEventListener('focus', () => { lastFocusedField = el; });
      });

      window.eliInsertPlaceholder = function(ph) {
        const target = lastFocusedField || document.getElementById('camp-email-body');
        if (!target) return;
        const start = target.selectionStart || 0;
        const end = target.selectionEnd || 0;
        const val = target.value || '';
        target.value = val.slice(0, start) + ph + val.slice(end);
        target.focus();
        target.selectionStart = target.selectionEnd = start + ph.length;
      };

      window.eliSyncCampaignFormUI();
    })();
    </script>

    <!-- 3. MASTER PUSH NOTIFICATIONS CONTROL CARD (ADMIN / STUDENTS / TEACHERS) -->
    <section class="card" style="margin-top:22px;border:2px solid #dfd0f2;background:linear-gradient(145deg,#ffffff 0%,#faf5ff 100%)">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:14px">
        <div>
          <span class="pill" style="background:#28104f;color:#ffde00;font-weight:900;margin-bottom:6px">📲 PHONE &amp; COMPUTER TOP-BANNER PUSH NOTIFICATIONS</span>
          <h2 style="margin:0;color:#28104f">Master Live Push Notifications Control (Website, Mobile &amp; Desktop)</h2>
          <p class="muted" style="margin:4px 0 0">Enable or disable instant top-of-screen pop-up notifications and native OS/browser alerts for Admin, Students, and Teachers. Individual students and teachers can also toggle their own notifications on or off anytime from their header bell or profile.</p>
        </div>
        <button type="button" class="btn btn-purple" onclick="window.eliTriggerTestPushNotification && window.eliTriggerTestPushNotification()" style="padding:9px 15px;min-height:38px;font-size:13px">🔔 Send Test Push Notification Now</button>
      </div>

      <form method="post">
        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
        <input type="hidden" name="form_action" value="save_push_settings">
        <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px">
          <label style="display:flex;align-items:center;gap:10px;padding:14px;border-radius:14px;background:#fff;border:1.5px solid #dfd0f2;cursor:pointer;font-weight:850;color:#28104f">
            <input type="checkbox" name="global_push_enabled" value="1" {% if push_cfg.global_push_enabled %}checked{% endif %} style="width:19px;height:19px;accent-color:#47257A">
            <span>🌍 Enable Website Push Notifications (Master Switch)</span>
          </label>
          <label style="display:flex;align-items:center;gap:10px;padding:14px;border-radius:14px;background:#fff;border:1.5px solid #dfd0f2;cursor:pointer;font-weight:850;color:#28104f">
            <input type="checkbox" name="admin_push_enabled" value="1" {% if push_cfg.admin_push_enabled %}checked{% endif %} style="width:19px;height:19px;accent-color:#47257A">
            <span>🛡️ Admin Notifications (Registrations, Payments, Chats)</span>
          </label>
          <label style="display:flex;align-items:center;gap:10px;padding:14px;border-radius:14px;background:#fff;border:1.5px solid #dfd0f2;cursor:pointer;font-weight:850;color:#28104f">
            <input type="checkbox" name="student_push_enabled" value="1" {% if push_cfg.student_push_enabled %}checked{% endif %} style="width:19px;height:19px;accent-color:#47257A">
            <span>👩‍🎓 Student Notifications (Course Unlocks, Meet Links, Chats)</span>
          </label>
          <label style="display:flex;align-items:center;gap:10px;padding:14px;border-radius:14px;background:#fff;border:1.5px solid #dfd0f2;cursor:pointer;font-weight:850;color:#28104f">
            <input type="checkbox" name="teacher_push_enabled" value="1" {% if push_cfg.teacher_push_enabled %}checked{% endif %} style="width:19px;height:19px;accent-color:#47257A">
            <span>👨‍🏫 Teacher Notifications (Admin Messages &amp; Group Updates)</span>
          </label>
          <label style="display:flex;align-items:center;gap:10px;padding:14px;border-radius:14px;background:#fff;border:1.5px solid #dfd0f2;cursor:pointer;font-weight:850;color:#28104f">
            <input type="checkbox" name="play_sound" value="1" {% if push_cfg.play_sound %}checked{% endif %} style="width:19px;height:19px;accent-color:#47257A">
            <span>🔊 Play Soft Chime Sound When Notification Arrives</span>
          </label>
        </div>
        <button type="submit" class="btn btn-yellow" style="margin-top:14px;color:#28104f">Save Push Notification Settings ✓</button>
      </form>
    </section>

    <!-- 4. BUILT-IN SYSTEM AUTOMATED EMAIL & CHAT TEMPLATES -->
    <section class="card" style="margin-top:22px">
      <div style="margin-bottom:14px">
        <span class="kicker">DEFAULT SYSTEM EVENT TEMPLATES</span>
        <h2 style="margin:4px 0 6px">⚙️ Built-In Automated Website Event Templates ({{ templates_list|length }})</h2>
        <p class="muted" style="margin:0"><strong>Available placeholders you can use in your text:</strong> <code>{student_name}</code>, <code>{teacher_name}</code>, <code>{course_name}</code>, <code>{hub_url}</code>, <code>{level}</code>, <code>{days}</code>, <code>{time}</code>, <code>{start_date}</code>, <code>{meet_url}</code>, <code>{group_name}</code>, <code>{username}</code>, <code>{password}</code>, <code>{login_url}</code>, <code>{site_url}</code>, <code>{voucher_code}</code>, <code>{offer_title}</code>.</p>
      </div>
      <div style="display:grid;gap:20px">
        {% for t in templates_list %}
        <form method="post" style="padding:20px;border-radius:18px;background:#faf7ff;border:2px solid #e5d8f4">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="event_key" value="{{ t.event_key }}">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;margin-bottom:12px">
            <div>
              <h3 style="margin:0;color:#28104f">{{ t.event_title }}</h3>
              <small class="muted">{{ t.event_description }}</small>
            </div>
            <div style="display:flex;gap:16px;flex-wrap:wrap">
              <label style="display:flex;align-items:center;gap:7px;margin:0;cursor:pointer;color:#47257A;font-weight:800">
                <input type="checkbox" name="send_email" value="1" {% if t.send_email %}checked{% endif %} style="width:17px;height:17px;accent-color:#47257A">
                <span>✉️ Send Email</span>
              </label>
              <label style="display:flex;align-items:center;gap:7px;margin:0;cursor:pointer;color:#47257A;font-weight:800">
                <input type="checkbox" name="send_chat" value="1" {% if t.send_chat %}checked{% endif %} style="width:17px;height:17px;accent-color:#47257A">
                <span>💬 Send In-App Chat Message</span>
              </label>
            </div>
          </div>
          <div class="field" style="margin-bottom:10px">
            <label>Email Subject</label>
            <input type="text" name="email_subject" value="{{ t.email_subject }}" required>
          </div>
          <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:12px">
            <div class="field" style="margin:0">
              <label>Email Body Text</label>
              <textarea name="email_body" rows="5">{{ t.email_body }}</textarea>
            </div>
            <div class="field" style="margin:0">
              <label>Student Chat Box Message</label>
              <textarea name="chat_message" rows="5">{{ t.chat_message }}</textarea>
            </div>
          </div>
          <div style="display:flex;gap:10px;align-items:center;margin-top:12px">
            <button type="submit" class="btn btn-yellow" style="color:#28104f;flex:1">Save Template ✓</button>
            <button type="button" data-confirm-action="delete_notification_template" class="btn delete-btn" style="padding:9px 16px;min-height:38px;font-size:13px" data-confirm-title="Delete this email template?" data-confirm-message="This automated notification template will be permanently deleted from the database.">🗑 Delete Template</button>
          </div>
        </form>
        {% endfor %}
      </div>
    </section>
    """, templates_list=templates_list, custom_campaigns=custom_campaigns, editing_campaign=editing_campaign,
       categories=all_cats, available_group_labels=available_group_labels, push_cfg=push_cfg, csrf_token_value=get_csrf_token())
    return page("Manage Automated Messages & Emails", content)



def _eli_encode_teacher_avatar(up_file, required=True):
    """Validate and encode an uploaded teacher photo into a compact base64 Data URI stored permanently in PostgreSQL."""
    import base64
    from io import BytesIO
    if not up_file or not getattr(up_file, "filename", "").strip():
        return ("", "Please upload a Profile Photo (JPG, PNG, or WEBP). A photo is required to create the teacher profile and homepage card.") if required else ("", "")
    fname = up_file.filename.strip().lower()
    ext = fname.rsplit(".", 1)[-1] if "." in fname else ""
    allowed = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp", "gif": "image/gif"}
    if ext not in allowed:
        return "", "Invalid photo format. Please upload a JPG, PNG, WEBP, or GIF image."
    raw = up_file.read()
    if not raw:
        return "", "Uploaded photo file is empty. Please choose a valid image."
    if len(raw) > 6 * 1024 * 1024:
        return "", "Photo is too large (max 6 MB). Please upload a smaller image."
    try:
        from PIL import Image, ImageOps
        img = Image.open(BytesIO(raw))
        img = ImageOps.exif_transpose(img)
        if img.mode not in ("RGB", "L"):
            img = img.convert("RGB")
        elif img.mode == "L":
            img = img.convert("RGB")
        img.thumbnail((420, 420))
        buf = BytesIO()
        img.save(buf, format="JPEG", quality=82, optimize=True)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}", ""
    except Exception:
        if len(raw) > 2 * 1024 * 1024:
            return "", "Photo is too large (max 2 MB). Please resize it and try again."
        b64 = base64.b64encode(raw).decode("ascii")
        return f"data:{allowed[ext]};base64,{b64}", ""



def _eli_get_instructors_badge_cfg():
    show = True
    count = "50+"
    try:
        with get_db() as conn:
            r1 = conn.execute("SELECT value FROM app_metadata WHERE key = 'homepage_instructors_badge_show'").fetchone()
            if r1 is not None:
                show = str(r1["value"]).strip() != "0"
            r2 = conn.execute("SELECT value FROM app_metadata WHERE key = 'homepage_instructors_badge_count'").fetchone()
            if r2 is not None and str(r2["value"]).strip():
                count = str(r2["value"]).strip()[:20]
    except Exception:
        pass
    return {"show": show, "count": count}

app.jinja_env.globals["eli_instructors_badge_cfg"] = _eli_get_instructors_badge_cfg

_ELI_ENROLL_TABLES_CACHE = None

def _eli_get_promo_bubble_enabled():
    """Return True unless Admin explicitly disabled the floating Sales bubble."""
    try:
        with get_db() as conn:
            row = conn.execute(
                "SELECT value FROM app_metadata WHERE key = 'show_floating_promo_bubble'"
            ).fetchone()
            if row is not None:
                return str(row["value"]).strip() != "0"
    except Exception:
        pass
    return True


def _eli_set_promo_bubble_enabled(conn, enabled):
    val = "1" if enabled else "0"
    if conn.execute("SELECT 1 FROM app_metadata WHERE key = 'show_floating_promo_bubble'").fetchone():
        conn.execute("UPDATE app_metadata SET value = ? WHERE key = 'show_floating_promo_bubble'", (val,))
    else:
        conn.execute("INSERT INTO app_metadata (key, value) VALUES ('show_floating_promo_bubble', ?)", (val,))


def _eli_parse_discount_end(raw_val):
    s = (raw_val or "").strip()
    if not s:
        return None
    s_clean = re.sub(r"(Z|[+-]\d{2}:?\d{2})$", "", s).strip()
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(s_clean[:19], fmt)
        except Exception:
            pass
    try:
        d = datetime.strptime(s_clean[:10], "%Y-%m-%d")
        return d.replace(hour=23, minute=59, second=59)
    except Exception:
        return None


def _eli_discover_enrollment_tables(conn):
    global _ELI_ENROLL_TABLES_CACHE
    if _ELI_ENROLL_TABLES_CACHE is not None:
        return _ELI_ENROLL_TABLES_CACHE
    is_pg = conn.__class__.__name__ == "_PgConnectionWrapper"
    found = {}
    try:
        if is_pg:
            t_rows = conn.execute(
                "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'"
            ).fetchall()
            tables = [str(r["table_name"] if hasattr(r, "keys") and "table_name" in r.keys() else r[0]) for r in t_rows]
        else:
            t_rows = conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()
            tables = [str(r["name"] if hasattr(r, "keys") and "name" in r.keys() else r[0]) for r in t_rows]
        skip_words = ("waiting", "setting", "template", "notif", "log", "review", "account", "result", "attempt", "question", "schedule", "message", "chat", "teacher", "option", "block")
        keep_words = ("booking", "enroll", "registration", "order", "purchase", "subscription")
        for tbl in tables:
            tl = tbl.lower()
            if not re.fullmatch(r"[a-zA-Z0-9_]+", tbl):
                continue
            if any(sw in tl for sw in skip_words):
                continue
            if not any(kw in tl for kw in keep_words):
                continue
            if is_pg:
                c_rows = conn.execute(
                    "SELECT column_name FROM information_schema.columns WHERE table_schema = 'public' AND table_name = ?",
                    (tbl,),
                ).fetchall()
                cols = {str(r["column_name"] if hasattr(r, "keys") and "column_name" in r.keys() else r[0]).lower() for r in c_rows}
            else:
                c_rows = conn.execute(f"PRAGMA table_info({tbl})").fetchall()
                cols = {str(r["name"] if hasattr(r, "keys") and "name" in r.keys() else r[1]).lower() for r in c_rows}
            if cols & {"student_account_id", "student_id", "email", "student_email", "phone", "student_phone"}:
                found[tbl] = cols
        _ELI_ENROLL_TABLES_CACHE = found
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
    return found


def _eli_student_has_course_enrollment(conn, student_id):
    if not student_id:
        return False
    try:
        stu = conn.execute("SELECT * FROM student_accounts WHERE id = ?", (student_id,)).fetchone()
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        return False
    if not stu:
        return False
    stu_d = dict(stu)
    s_email = (stu_d.get("email") or "").strip().lower()
    s_phone = (stu_d.get("phone") or "").strip()

    for tbl, cols in _eli_discover_enrollment_tables(conn).items():
        conds = []
        params = []
        if "student_account_id" in cols:
            conds.append("student_account_id = ?")
            params.append(student_id)
        elif "student_id" in cols:
            conds.append("student_id = ?")
            params.append(student_id)
        if s_email and "email" in cols:
            conds.append("LOWER(TRIM(email)) = ?")
            params.append(s_email)
        elif s_email and "student_email" in cols:
            conds.append("LOWER(TRIM(student_email)) = ?")
            params.append(s_email)
        if s_phone and "phone" in cols:
            conds.append("TRIM(phone) = ?")
            params.append(s_phone)
        elif s_phone and "student_phone" in cols:
            conds.append("TRIM(student_phone) = ?")
            params.append(s_phone)
        if not conds:
            continue
        where_sql = "(" + " OR ".join(conds) + ")"
        if "deleted" in cols:
            where_sql += " AND COALESCE(deleted, 0) = 0"
        if "status" in cols:
            where_sql += " AND LOWER(COALESCE(status, '')) NOT IN ('cancelled', 'canceled', 'rejected', 'deleted')"
        try:
            hit = conn.execute(f"SELECT 1 FROM {tbl} WHERE {where_sql} LIMIT 1", tuple(params)).fetchone()
            if hit:
                return True
        except Exception:
            try:
                conn.rollback()
            except Exception:
                pass
    return False


def _eli_should_show_promo_bubble():
    """Decide whether the floating Sales bubble should be visible on the current request."""
    try:
        path = (request.path or "/").strip().lower()
    except Exception:
        path = "/"

    # 1) Hide on Admin, Superadmin, Teacher portal, Placement Test, Payment & Learning pages
    hidden_exact = {"/admin", "/superadmin", "/teacher", "/test", "/submit", "/payment", "/checkout", "/learn"}
    hidden_prefixes = ("/admin/", "/superadmin/", "/test/", "/submit/", "/payment/", "/pay/", "/checkout/", "/chargily/", "/learn/")
    if path in hidden_exact or path.startswith(hidden_prefixes):
        return False
    if path.startswith("/teacher/") and not path.startswith("/teacher/profile/"):
        return False

    # 2) Admin manual toggle override (hide even during active discount)
    if not _eli_get_promo_bubble_enabled():
        return False

    # 3) Hide if no active discount or discount_end has passed
    try:
        with get_db() as conn:
            row = conn.execute("SELECT discount_end FROM campaign_settings WHERE id = 1").fetchone()
            raw_end = (row["discount_end"] if row else "") or ""
            if not str(raw_end).strip():
                return False
            end_dt = _eli_parse_discount_end(str(raw_end))
            if end_dt is not None and datetime.now() > end_dt:
                return False

            # 4) Hide for logged-in students who already booked/enrolled in a course
            student_id = session.get("student_account_id")
            if student_id and _eli_student_has_course_enrollment(conn, student_id):
                return False
    except Exception:
        return True

    return True


app.jinja_env.globals["eli_promo_bubble_enabled"] = _eli_get_promo_bubble_enabled
app.jinja_env.globals["eli_show_promo_bubble"] = _eli_should_show_promo_bubble

# === ELI SMART CHATBOT BACKEND ===
_ELI_CHAT_CFG_CACHE = {"ts": 0.0, "data": None}
_ELI_CHAT_CTX_CACHE = {"ts": 0.0, "data": None}

_ELI_CHAT_DEFAULT_CFG = {
    "enabled": True,
    "mode": "hybrid",
    "gemini_api_key": "",
    "gemini_model": "gemini-2.5-flash",
    "temperature": 0.4,
    "title_en": "ELI Smart Assistant",
    "title_ar": "مساعد معهد ELI الذكي",
    "subtitle_en": "Online · Instant Answers",
    "subtitle_ar": "متصل الآن · إجابات فورية",
    "placeholder_en": "Ask about courses, levels, registration...",
    "placeholder_ar": "اسأل عن الدورات، المستوى، التسجيل...",
    "welcome_en": "Welcome to ELI Institute Biskra. Choose a quick topic below or type your question in English or Arabic for an instant answer.",
    "welcome_ar": "مرحباً بك في معهد ELI بسكرة. اختر سؤالاً سريعاً أدناه أو اكتب استفسارك بالعربية أو الإنجليزية وسأساعدك فوراً.",
    "fallback_en": "Thank you for reaching out to ELI Institute. You can tap any quick topic below, or ask about our courses, placement test, registration steps, discounts, or Biskra location.",
    "fallback_ar": "شكراً لتواصلك مع معهد ELI. يمكنك اختيار أحد المواضيع السريعة أدناه، أو الاستفسار عن الدورات، اختبار تحديد المستوى، طريقة التسجيل، العروض، أو موقع المعهد وسأرشدك فوراً.",
    "position": "right",
    "bottom_offset": 84,
    "show_online_dot": True,
    "auto_open_seconds": 0,
    "hidden_paths": "/admin, /superadmin, /teacher, /test, /submit, /register, /login, /payment, /pay, /checkout, /chargily",
    "system_prompt": (
        "ELI Institute (English Language Institute) is located in Biskra (El-Dalaa), Algeria. "
        "We offer Kids, Teens, Adults General & Intensive English, Business English, and IELTS preparation, plus an online CEFR Placement Test (A0 to C2). "
        "Be polite, concise (2 to 4 sentences), accurate, avoid emojis, and guide students to /courses, /placement-test, or /contact."
    ),
    "chips": [
        {"label_en": "Placement Test", "label_ar": "اختبار المستوى", "q_en": "How do I take the placement test?", "q_ar": "كيف أجري اختبار تحديد المستوى؟"},
        {"label_en": "Courses", "label_ar": "الدورات المتاحة", "q_en": "What English courses do you offer?", "q_ar": "ما هي الدورات المتاحة في المعهد؟"},
        {"label_en": "Discounts", "label_ar": "التخفيضات والأسعار", "q_en": "Are there any active discounts or offers?", "q_ar": "هل توجد تخفيضات أو تفاصيل الأسعار؟"},
        {"label_en": "How to Register", "label_ar": "طريقة التسجيل", "q_en": "How can I register for a course?", "q_ar": "كيف يمكنني التسجيل؟"},
        {"label_en": "Location & Contact", "label_ar": "الموقع والتواصل", "q_en": "Where is ELI Institute located?", "q_ar": "أين يقع المعهد وكيف أتواصل معكم؟"},
    ],
    "custom_rules": [],
}


def _eli_norm_text(s):
    s = (s or "").strip().lower()
    s = re.sub(r"[\u064B-\u065F\u0670]", "", s)
    s = s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
    return s


def _eli_meta_set(conn, key, value):
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS app_metadata (key TEXT PRIMARY KEY, value TEXT)")
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
    if conn.execute("SELECT 1 FROM app_metadata WHERE key = ?", (key,)).fetchone():
        conn.execute("UPDATE app_metadata SET value = ? WHERE key = ?", (value, key))
    else:
        conn.execute("INSERT INTO app_metadata (key, value) VALUES (?, ?)", (key, value))


def _eli_get_chatbot_cfg(force_reload=False):
    import json as _json
    import time as _time
    now_ts = _time.time()
    if (not force_reload) and _ELI_CHAT_CFG_CACHE["data"] is not None and (now_ts - _ELI_CHAT_CFG_CACHE["ts"]) < 30.0:
        return _ELI_CHAT_CFG_CACHE["data"]

    cfg = _json.loads(_json.dumps(_ELI_CHAT_DEFAULT_CFG))
    try:
        with get_db() as conn:
            r_json = conn.execute("SELECT value FROM app_metadata WHERE key = 'eli_chatbot_config_json'").fetchone()
            if r_json and r_json["value"]:
                saved = _json.loads(r_json["value"])
                if isinstance(saved, dict):
                    cfg.update(saved)
            r_en = conn.execute("SELECT value FROM app_metadata WHERE key = 'show_eli_chatbot'").fetchone()
            if r_en is not None and str(r_en["value"]).strip() in ("0", "1"):
                cfg["enabled"] = str(r_en["value"]).strip() == "1"
    except Exception:
        pass

    if "/placement-test" in str(cfg.get("hidden_paths") or ""):
        cfg["hidden_paths"] = re.sub(r",?\s*/placement-test\b", "", str(cfg["hidden_paths"])).strip(", ")
    if not isinstance(cfg.get("chips"), list):
        cfg["chips"] = _json.loads(_json.dumps(_ELI_CHAT_DEFAULT_CFG["chips"]))
    if not isinstance(cfg.get("custom_rules"), list):
        cfg["custom_rules"] = []
    try:
        cfg["bottom_offset"] = max(16, min(260, int(cfg.get("bottom_offset", 84))))
    except Exception:
        cfg["bottom_offset"] = 84
    try:
        cfg["auto_open_seconds"] = max(0, min(120, int(cfg.get("auto_open_seconds", 0))))
    except Exception:
        cfg["auto_open_seconds"] = 0
    try:
        cfg["temperature"] = max(0.0, min(1.0, float(cfg.get("temperature", 0.4))))
    except Exception:
        cfg["temperature"] = 0.4

    _ELI_CHAT_CFG_CACHE["ts"] = now_ts
    _ELI_CHAT_CFG_CACHE["data"] = cfg
    return cfg


def _eli_save_chatbot_cfg(conn, cfg):
    import json as _json
    _eli_meta_set(conn, "eli_chatbot_config_json", _json.dumps(cfg, ensure_ascii=False))
    _eli_meta_set(conn, "show_eli_chatbot", "1" if cfg.get("enabled", True) else "0")
    _ELI_CHAT_CFG_CACHE["data"] = None
    _ELI_CHAT_CFG_CACHE["ts"] = 0.0
    _ELI_CHAT_CTX_CACHE["data"] = None
    _ELI_CHAT_CTX_CACHE["ts"] = 0.0


def _eli_get_chatbot_enabled():
    return bool(_eli_get_chatbot_cfg().get("enabled", True))


def _eli_set_chatbot_enabled(conn, enabled):
    cfg = _eli_get_chatbot_cfg(force_reload=True)
    cfg["enabled"] = bool(enabled)
    _eli_save_chatbot_cfg(conn, cfg)


def _eli_parse_hidden_paths(raw):
    items = re.split(r"[,\n;]+", str(raw or ""))
    out = []
    for it in items:
        s = it.strip().lower()
        if not s:
            continue
        if not s.startswith("/"):
            s = "/" + s
        out.append(s.rstrip("/") or "/")
    return out


def _eli_should_show_chatbot():
    cfg = _eli_get_chatbot_cfg()
    if not cfg.get("enabled", True):
        return False
    try:
        path = (request.path or "/").strip().lower()
    except Exception:
        path = "/"
    if path.startswith("/admin") or path.startswith("/superadmin"):
        return False
    for hp in _eli_parse_hidden_paths(cfg.get("hidden_paths")):
        if hp == "/":
            if path == "/":
                return False
        elif hp == "/teacher":
            if path == "/teacher" or (path.startswith("/teacher/") and not path.startswith("/teacher/profile/")):
                return False
        elif path == hp or path.startswith(hp + "/"):
            return False
    return True


def _eli_chatbot_public_cfg():
    cfg = _eli_get_chatbot_cfg()
    return {
        "title_en": cfg.get("title_en") or "ELI Smart Assistant",
        "title_ar": cfg.get("title_ar") or "مساعد معهد ELI الذكي",
        "subtitle_en": cfg.get("subtitle_en") or "Online · Instant Answers",
        "subtitle_ar": cfg.get("subtitle_ar") or "متصل الآن · إجابات فورية",
        "placeholder_en": cfg.get("placeholder_en") or "Ask about courses, levels, registration...",
        "placeholder_ar": cfg.get("placeholder_ar") or "اسأل عن الدورات، المستوى، التسجيل...",
        "welcome_en": cfg.get("welcome_en") or _ELI_CHAT_DEFAULT_CFG["welcome_en"],
        "welcome_ar": cfg.get("welcome_ar") or _ELI_CHAT_DEFAULT_CFG["welcome_ar"],
        "position": "left" if cfg.get("position") == "left" else "right",
        "bottom_offset": int(cfg.get("bottom_offset", 84)),
        "show_online_dot": bool(cfg.get("show_online_dot", True)),
        "auto_open_seconds": int(cfg.get("auto_open_seconds", 0)),
        "hidden_paths": _eli_parse_hidden_paths(cfg.get("hidden_paths")),
        "chips": cfg.get("chips") or [],
    }


app.jinja_env.globals["eli_chatbot_enabled"] = _eli_get_chatbot_enabled
app.jinja_env.globals["eli_show_chatbot"] = _eli_should_show_chatbot
app.jinja_env.globals["eli_chatbot_public_cfg"] = _eli_chatbot_public_cfg


def _eli_collect_chatbot_context():
    import time as _time
    now_ts = _time.time()
    if _ELI_CHAT_CTX_CACHE["data"] is not None and (now_ts - _ELI_CHAT_CTX_CACHE["ts"]) < 60.0:
        return _ELI_CHAT_CTX_CACHE["data"]

    ctx = {
        "programs": [],
        "discount_active": False,
        "discount_end": "",
        "instructors_count": "50+",
    }
    try:
        with get_db() as conn:
            try:
                rows = conn.execute(
                    "SELECT title FROM footer_program_options WHERE COALESCE(active, 1) = 1 ORDER BY position ASC, id ASC LIMIT 8"
                ).fetchall()
                ctx["programs"] = [str(r["title"]).strip() for r in rows if r and str(r["title"]).strip()]
            except Exception:
                try:
                    conn.rollback()
                except Exception:
                    pass
            try:
                c_row = conn.execute("SELECT * FROM campaign_settings WHERE id = 1").fetchone()
                if c_row:
                    cd = dict(c_row)
                    d_end = str(cd.get("discount_end") or "").strip()
                    ctx["discount_end"] = d_end
                    if d_end:
                        clean_end = re.sub(r"(Z|[+-]\d{2}:?\d{2})$", "", d_end).strip()
                        dt_end = None
                        for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
                            try:
                                dt_end = datetime.strptime(clean_end[:19], fmt)
                                break
                            except Exception:
                                pass
                        if dt_end is None:
                            try:
                                dt_end = datetime.strptime(clean_end[:10], "%Y-%m-%d").replace(hour=23, minute=59, second=59)
                            except Exception:
                                pass
                        ctx["discount_active"] = (dt_end is None) or (datetime.now() <= dt_end)
            except Exception:
                try:
                    conn.rollback()
                except Exception:
                    pass
            try:
                r_cnt = conn.execute("SELECT value FROM app_metadata WHERE key = 'homepage_instructors_badge_count'").fetchone()
                if r_cnt and str(r_cnt["value"]).strip():
                    ctx["instructors_count"] = str(r_cnt["value"]).strip()
            except Exception:
                try:
                    conn.rollback()
                except Exception:
                    pass
    except Exception:
        pass
    _ELI_CHAT_CTX_CACHE["ts"] = now_ts
    _ELI_CHAT_CTX_CACHE["data"] = ctx
    return ctx


def _eli_match_custom_rule(user_msg, lang, cfg):
    qn = _eli_norm_text(user_msg)
    has_ar = bool(re.search(r"[\u0600-\u06FF]", user_msg or ""))
    ar = has_ar or (str(lang or "").lower().startswith("ar"))

    best = None
    best_score = 0
    for rule in (cfg.get("custom_rules") or []):
        if not rule.get("active", True):
            continue
        kws = [k.strip() for k in re.split(r"[,،\n;]+", str(rule.get("keywords") or "")) if k.strip()]
        score = 0
        for kw in kws:
            kwn = _eli_norm_text(kw)
            if kwn and kwn in qn:
                score += max(1, len(kwn))
        if score > best_score:
            best_score = score
            best = rule

    if not best:
        return None

    rep = (best.get("reply_ar") or best.get("reply_en") or "").strip() if ar else (best.get("reply_en") or best.get("reply_ar") or "").strip()
    if not rep:
        return None

    links = []
    lurl = (best.get("link_url") or "").strip()
    if lurl:
        llbl = ((best.get("link_label_ar") or best.get("link_label_en") or "فتح الرابط") if ar else (best.get("link_label_en") or best.get("link_label_ar") or "Open Link")).strip()
        links.append({"label": llbl, "url": lurl})
    return {"reply": rep, "links": links}


def _eli_try_gemini_reply(user_msg, lang, ctx, cfg):
    api_key = (cfg.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY") or "").strip()
    if not api_key:
        return None
    import json as _json
    import urllib.request as _ureq

    progs = ", ".join(ctx["programs"]) if ctx["programs"] else "Kids English, Teens English, Adults General & Intensive English, Business English, IELTS Preparation"
    disc = f"Active until {ctx['discount_end']}" if ctx["discount_active"] else "No active discount right now"

    custom_kb_lines = []
    for r in (cfg.get("custom_rules") or [])[:25]:
        if r.get("active", True):
            k = (r.get("keywords") or "").strip()
            a_en = (r.get("reply_en") or "").strip()
            a_ar = (r.get("reply_ar") or "").strip()
            if k and (a_en or a_ar):
                custom_kb_lines.append(f"- Topics [{k}]: EN={a_en} | AR={a_ar}")
    kb_extra = ("\nAdmin Custom Q&A Knowledge:\n" + "\n".join(custom_kb_lines)) if custom_kb_lines else ""

    sys_prompt = (
        f"{cfg.get('system_prompt') or _ELI_CHAT_DEFAULT_CFG['system_prompt']}\n"
        f"Live Institute Data: Programs={progs}; Certified Instructors={ctx['instructors_count']}; Discount={disc}.\n"
        "Website pages: /courses, /placement-test, /about, /contact.\n"
        "Reply in the exact language/dialect of the user (Arabic, Algerian Darija, English, or French), concisely (2 to 4 sentences), and without emojis."
        + kb_extra
    )
    model_name = (cfg.get("gemini_model") or "gemini-2.5-flash").strip()
    if not re.fullmatch(r"[a-zA-Z0-9._-]+", model_name):
        model_name = "gemini-2.5-flash"

    payload = _json.dumps({
        "system_instruction": {"parts": [{"text": sys_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_msg}]}],
        "generationConfig": {"temperature": float(cfg.get("temperature", 0.4)), "maxOutputTokens": 260},
    }).encode("utf-8")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
    try:
        req = _ureq.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
        with _ureq.urlopen(req, timeout=8) as resp:
            data = _json.loads(resp.read().decode("utf-8"))
        cands = data.get("candidates") or []
        if cands:
            parts = (cands[0].get("content") or {}).get("parts") or []
            txt = "".join(p.get("text", "") for p in parts).strip()
            if txt:
                return txt
    except Exception:
        return None
    return None


def _eli_rule_based_reply(user_msg, lang, ctx, cfg):
    q = (user_msg or "").strip()
    ql = _eli_norm_text(q)
    has_ar = bool(re.search(r"[\u0600-\u06FF]", q))
    ar = has_ar or (str(lang or "").lower().startswith("ar"))

    progs_en = ", ".join(ctx["programs"]) if ctx["programs"] else "Kids, Teens, Adults (General & Intensive), Business English, and IELTS Preparation"
    progs_ar = "، ".join(ctx["programs"]) if ctx["programs"] else "الأطفال، المراهقين، الكبار (عام ومكثف)، الإنجليزية للأعمال، والتحضير لاختبار IELTS"

    def match_any(words):
        return any(_eli_norm_text(w) in ql for w in words)

    if match_any(["hello", "hi", "hey", "salam", "salem", "bonjour", "salut", "السلام", "سلام", "مرحبا", "اهلا", "صباح", "مساء"]):
        if len(ql.split()) <= 4:
            return {
                "reply": cfg.get("welcome_ar") if ar else cfg.get("welcome_en"),
                "links": [
                    {"label": "اختبار تحديد المستوى" if ar else "Placement Test", "url": "/placement-test"},
                    {"label": "تصفح الدورات" if ar else "Explore Courses", "url": "/courses"},
                ],
                "matched": True,
            }

    if match_any(["placement", "level", "cefr", "test", "niveau", "مستوى", "مستواي", "اختبار", "امتحان", "تقييم", "تيست"]):
        return {
            "reply": "يمكنك إجراء اختبار تحديد المستوى الإلكتروني مباشرةً عبر الموقع لتقييم مستواك وفق الإطار الأوروبي (من A0 إلى C2) والحصول على توجيه فوري للدورة المناسبة لعمرك ومستواك."
            if ar else
            "You can take our online Placement Test directly on the website to evaluate your level (CEFR A0 to C2) and receive an immediate recommendation for the course that fits your age group.",
            "links": [{"label": "ابدأ اختبار المستوى الآن" if ar else "Start Placement Test", "url": "/placement-test"}],
            "matched": True,
        }

    if match_any(["discount", "sale", "promo", "offer", "price", "cost", "fee", "prix", "tarif", "تخفيض", "خصم", "عرض", "عروض", "سعر", "اسعار", "ثمن", "قداه", "بقداش", "شحال", "مبلغ", "دفع", "تخفيضات"]):
        if ctx["discount_active"]:
            rep = (
                "يوجد تخفيض خاص متاح حالياً لفترة محدودة في معهد ELI. يمكنك الاطلاع على تفاصيل الدورات والرسوم والتسجيل قبل انتهاء العرض من صفحة الدورات أو عبر صفحة التواصل."
                if ar else
                "A special limited-time discount is currently live at ELI Institute. You can view available courses and register before the offer ends on our Courses page or contact our team directly."
            )
        else:
            rep = (
                "تختلف رسوم الدورات حسب المسار (أطفال، مراهقين، كبار، أو دورات مكثفة ومتخصصة). يمكنك تصفح تفاصيل البرامج الحالية من صفحة الدورات أو التواصل مع الإدارة لمعرفة الأسعار وأحدث العروض."
                if ar else
                "Tuition fees vary by program track (Kids, Teens, Adults, Intensive, or Specialized). Please check our Courses page for current programs or reach out to our team for full pricing details."
            )
        return {
            "reply": rep,
            "links": [
                {"label": "عرض الدورات والتسجيل" if ar else "View Courses", "url": "/courses"},
                {"label": "تواصل مع الإدارة" if ar else "Contact Us", "url": "/contact"},
            ],
            "matched": True,
        }

    if match_any(["course", "program", "class", "schedule", "kids", "teen", "adult", "ielts", "business", "cours", "formation", "دورة", "دورات", "برامج", "برنامج", "اطفال", "مراهق", "كبار", "مكثف", "اوقات", "توقيت", "مواعيد", "ساعات", "جدول"]):
        return {
            "reply": f"نقدم في معهد ELI مسارات شاملة لجميع الفئات العمرية والمستويات، تشمل: {progs_ar}. يمكنك الاطلاع على المواعيد القادمة وتفاصيل كل دورة من صفحة الدورات."
            if ar else
            f"ELI Institute offers structured English tracks for all ages and goals, including: {progs_en}. Visit our Courses page to view details and upcoming schedules.",
            "links": [
                {"label": "تصفح الدورات والمواعيد" if ar else "Courses & Schedules", "url": "/courses"},
                {"label": "اختبار تحديد المستوى" if ar else "Placement Test", "url": "/placement-test"},
            ],
            "matched": True,
        }

    if match_any(["register", "enroll", "sign up", "join", "book", "inscri", "سجل", "نسجل", "تسجيل", "انضم", "حجز", "كيفاش"]):
        return {
            "reply": "التسجيل في معهد ELI سهل وسريع: ابدأ بإجراء اختبار تحديد المستوى الإلكتروني لمعرفة مستواك المناسب، أو ادخل مباشرةً إلى صفحة الدورات لاختيار المسار وإتمام طلب التسجيل."
            if ar else
            "Registering at ELI Institute is simple: start with our online Placement Test to identify your ideal level, or go directly to the Courses page to choose your track and submit your registration.",
            "links": [
                {"label": "صفحة الدورات والتسجيل" if ar else "Register via Courses", "url": "/courses"},
                {"label": "اختبار تحديد المستوى" if ar else "Take Placement Test", "url": "/placement-test"},
            ],
            "matched": True,
        }

    if match_any(["location", "address", "where", "phone", "call", "contact", "whatsapp", "email", "biskra", "adresse", "lieu", "telephone", "موقع", "عنوان", "وين", "اين", "بسكرة", "الضلاع", "هاتف", "رقم", "اتصال", "تواصل", "واتساب", "ايميل"]):
        return {
            "reply": "يقع معهد ELI لتعليم اللغة الإنجليزية في بسكرة (الضلاع). يمكنك إيجاد الخريطة وأرقام الهاتف وساعات العمل أو إرسال رسالة مباشرة لفريق الإدارة من صفحة التواصل."
            if ar else
            "ELI Institute is located in Biskra (El-Dalaa). You can view our exact map location, phone numbers, working hours, or send a direct message to our team on the Contact page.",
            "links": [{"label": "صفحة الموقع والتواصل" if ar else "Location & Contact", "url": "/contact"}],
            "matched": True,
        }

    if match_any(["teacher", "instructor", "team", "about", "staff", "prof", "استاذ", "اساتذة", "معلم", "طاقم", "فريق", "عن المعهد", "معلومات"]):
        return {
            "reply": f"يضم معهد ELI فريقاً أكاديمياً متميزاً ({ctx['instructors_count']} أستاذ مؤهل) يركز على تنمية مهارات الاستماع، التحدث، القراءة، والكتابة بأساليب حديثة وعملية."
            if ar else
            f"ELI Institute is backed by a dedicated academic team ({ctx['instructors_count']} certified instructors) focused on practical fluency across Speaking, Listening, Reading, and Writing.",
            "links": [
                {"label": "تعرّف على معهد ELI" if ar else "About ELI Institute", "url": "/about"},
                {"label": "تصفح الدورات" if ar else "Explore Courses", "url": "/courses"},
            ],
            "matched": True,
        }

    return {
        "reply": (cfg.get("fallback_ar") if ar else cfg.get("fallback_en")) or _ELI_CHAT_DEFAULT_CFG["fallback_en"],
        "links": [
            {"label": "الدورات" if ar else "Courses", "url": "/courses"},
            {"label": "اختبار المستوى" if ar else "Placement Test", "url": "/placement-test"},
            {"label": "تواصل معنا" if ar else "Contact Us", "url": "/contact"},
        ],
        "matched": False,
    }


def _eli_log_chat_question(question, lang, mode_used):
    import json as _json
    try:
        with get_db() as conn:
            r = conn.execute("SELECT value FROM app_metadata WHERE key = 'eli_chatbot_logs_json'").fetchone()
            logs = _json.loads(r["value"]) if (r and r["value"]) else []
            if not isinstance(logs, list):
                logs = []
            logs.insert(0, {
                "q": (question or "")[:240],
                "lang": (lang or "en")[:5],
                "mode": mode_used,
                "ts": datetime.now().strftime("%Y-%m-%d %H:%M"),
            })
            logs = logs[:50]
            _eli_meta_set(conn, "eli_chatbot_logs_json", _json.dumps(logs, ensure_ascii=False))
            conn.commit()
    except Exception:
        pass


def _eli_get_chat_logs():
    import json as _json
    try:
        with get_db() as conn:
            r = conn.execute("SELECT value FROM app_metadata WHERE key = 'eli_chatbot_logs_json'").fetchone()
            if r and r["value"]:
                logs = _json.loads(r["value"])
                if isinstance(logs, list):
                    return logs
    except Exception:
        pass
    return []


@app.route("/api/eli-chat", methods=["GET", "POST"])
def api_eli_chat():
    from flask import jsonify
    q = ""
    lang = "en"
    is_admin_test = False
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        q = (data.get("message") or request.form.get("message") or "").strip()[:450]
        lang = (data.get("lang") or request.form.get("lang") or "en").strip()[:10]
        is_admin_test = bool(data.get("admin_test"))
    else:
        q = (request.args.get("q") or "").strip()[:450]
        lang = (request.args.get("lang") or "en").strip()[:10]
        is_admin_test = request.args.get("admin_test") == "1"

    if not q:
        return jsonify({"ok": False, "reply": ""}), 400

    cfg = _eli_get_chatbot_cfg()
    ctx = _eli_collect_chatbot_context()
    mode_cfg = (cfg.get("mode") or "hybrid").strip().lower()

    custom_hit = _eli_match_custom_rule(q, lang, cfg)
    builtin_res = _eli_rule_based_reply(q, lang, ctx, cfg)

    reply_text = ""
    links = []
    used_mode = "smart"

    if mode_cfg == "smart_only":
        if custom_hit:
            reply_text, links, used_mode = custom_hit["reply"], custom_hit["links"], "custom_rule"
        else:
            reply_text, links = builtin_res["reply"], builtin_res["links"]
            used_mode = "smart" if builtin_res.get("matched") else "fallback"
    elif mode_cfg == "ai_first":
        ai_reply = _eli_try_gemini_reply(q, lang, ctx, cfg)
        if ai_reply:
            reply_text = ai_reply
            links = (custom_hit["links"] if custom_hit else builtin_res["links"])
            used_mode = "ai"
        elif custom_hit:
            reply_text, links, used_mode = custom_hit["reply"], custom_hit["links"], "custom_rule"
        else:
            reply_text, links = builtin_res["reply"], builtin_res["links"]
            used_mode = "smart" if builtin_res.get("matched") else "fallback"
    else:
        # hybrid: Custom Rules take highest accuracy priority -> then AI (if configured) -> then Smart Built-in
        if custom_hit:
            reply_text, links, used_mode = custom_hit["reply"], custom_hit["links"], "custom_rule"
        else:
            ai_reply = _eli_try_gemini_reply(q, lang, ctx, cfg)
            if ai_reply:
                reply_text, links, used_mode = ai_reply, builtin_res["links"], "ai"
            else:
                reply_text, links = builtin_res["reply"], builtin_res["links"]
                used_mode = "smart" if builtin_res.get("matched") else "fallback"

    if not is_admin_test:
        _eli_log_chat_question(q, lang, used_mode)

    return jsonify({"ok": True, "mode": used_mode, "reply": reply_text, "links": links})


CHATBOT_ADMIN_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>ELI Chatbot Control Center · Admin</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      background: #f6f3fc;
      color: #23113d;
      line-height: 1.5;
    }
    .top-bar {
      background: linear-gradient(135deg, #2e1065 0%, #5b21b6 100%);
      color: #fff;
      padding: 14px 24px;
      border-bottom: 3px solid #facc15;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
      flex-wrap: wrap;
      position: sticky;
      top: 0;
      z-index: 50;
      box-shadow: 0 8px 24px rgba(46,16,101,0.22);
    }
    .top-bar h1 {
      margin: 0;
      font-size: 18px;
      font-weight: 900;
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .top-badge {
      background: rgba(250,204,21,0.18);
      color: #facc15;
      border: 1px solid rgba(250,204,21,0.5);
      border-radius: 999px;
      padding: 3px 10px;
      font-size: 11px;
      font-weight: 800;
    }
    .top-links {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .nav-btn {
      text-decoration: none;
      padding: 8px 14px;
      border-radius: 10px;
      font-size: 13px;
      font-weight: 700;
      color: #fff;
      background: rgba(255,255,255,0.12);
      border: 1px solid rgba(255,255,255,0.22);
      transition: background 0.18s ease;
    }
    .nav-btn:hover { background: rgba(255,255,255,0.24); }
    .nav-btn.gold { background: #facc15; color: #2e1065; border-color: #facc15; }
    .wrap { max-width: 1140px; margin: 24px auto 64px; padding: 0 18px; }
    .flash {
      padding: 12px 16px;
      border-radius: 12px;
      margin-bottom: 16px;
      font-weight: 700;
      font-size: 13.5px;
      border: 1px solid transparent;
    }
    .flash.success { background: #ecfdf5; color: #065f46; border-color: #a7f3d0; }
    .flash.error { background: #fef2f2; color: #991b1b; border-color: #fecaca; }
    .flash.info { background: #eff6ff; color: #1e40af; border-color: #bfdbfe; }
    .tabs {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      margin-bottom: 18px;
    }
    .tab-btn {
      border: 1.5px solid #ddd6fe;
      background: #fff;
      color: #3b0764;
      padding: 9px 16px;
      border-radius: 12px;
      font-weight: 800;
      font-size: 13px;
      cursor: pointer;
      transition: all 0.18s ease;
    }
    .tab-btn.active {
      background: #4c1d95;
      color: #facc15;
      border-color: #4c1d95;
      box-shadow: 0 6px 16px rgba(76,29,149,0.22);
    }
    .tab-pane { display: none; }
    .tab-pane.active { display: block; }
    .card {
      background: #fff;
      border: 1px solid #e9e1fa;
      border-radius: 18px;
      padding: 20px 22px;
      margin-bottom: 18px;
      box-shadow: 0 8px 24px rgba(46,16,101,0.05);
    }
    .card h2 {
      margin: 0 0 6px;
      font-size: 16.5px;
      color: #2e1065;
    }
    .card p.desc {
      margin: 0 0 16px;
      font-size: 13px;
      color: #64537c;
    }
    .grid-2 {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
    }
    .grid-3 {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 14px;
    }
    @media (max-width: 780px) {
      .grid-2, .grid-3 { grid-template-columns: 1fr; }
    }
    label.fld {
      display: block;
      font-size: 12.5px;
      font-weight: 800;
      color: #3b0764;
      margin-bottom: 5px;
    }
    input[type="text"], input[type="password"], input[type="number"], select, textarea {
      width: 100%;
      padding: 10px 12px;
      border-radius: 11px;
      border: 1.5px solid #dcd1f5;
      background: #fcfbff;
      color: #1f0e38;
      font-size: 13.5px;
      font-family: inherit;
      outline: none;
    }
    input:focus, select:focus, textarea:focus { border-color: #6d28d9; background: #fff; }
    textarea { min-height: 82px; resize: vertical; }
    .chk-row {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 12px 14px;
      border-radius: 12px;
      background: #faf7ff;
      border: 1px solid #e9d5ff;
      font-weight: 800;
      font-size: 13.5px;
      color: #2e1065;
      cursor: pointer;
    }
    .chk-row input { width: 18px; height: 18px; accent-color: #5b21b6; }
    .item-box {
      border: 1.5px solid #e9d5ff;
      background: #fdfcff;
      border-radius: 14px;
      padding: 14px;
      margin-bottom: 12px;
      position: relative;
    }
    .item-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 10px;
    }
    .item-title { font-size: 13px; font-weight: 900; color: #4c1d95; }
    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      padding: 10px 18px;
      border-radius: 12px;
      border: none;
      font-weight: 800;
      font-size: 13.5px;
      cursor: pointer;
      transition: transform 0.14s ease, opacity 0.16s ease;
    }
    .btn:hover { opacity: 0.94; transform: translateY(-1px); }
    .btn-primary { background: linear-gradient(135deg, #4c1d95, #6d28d9); color: #facc15; box-shadow: 0 8px 20px rgba(76,29,149,0.24); }
    .btn-soft { background: #f3e8ff; color: #4c1d95; border: 1px solid #d8b4fe; }
    .btn-danger { background: #fee2e2; color: #b91c1c; border: 1px solid #fecaca; padding: 6px 11px; font-size: 12px; border-radius: 9px; }
    .save-bar {
      position: sticky;
      bottom: 14px;
      background: rgba(46,16,101,0.96);
      color: #fff;
      padding: 12px 18px;
      border-radius: 16px;
      border: 1.5px solid #facc15;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      box-shadow: 0 14px 36px rgba(30,10,64,0.34);
      z-index: 40;
    }
    .log-tbl { width: 100%; border-collapse: collapse; font-size: 13px; }
    .log-tbl th, .log-tbl td { padding: 9px 10px; border-bottom: 1px solid #eee7fb; text-align: left; }
    .log-tbl th { background: #f5f0ff; color: #3b0764; font-weight: 800; }
    .pill {
      display: inline-block;
      padding: 2px 9px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 800;
      background: #ede9fe;
      color: #4c1d95;
    }
    .pill.ai { background: #dcfce7; color: #166534; }
    .pill.custom_rule { background: #fef9c3; color: #854d0e; }
    .pill.fallback { background: #fee2e2; color: #991b1b; }
    .test-out {
      margin-top: 12px;
      padding: 14px;
      border-radius: 12px;
      background: #faf7ff;
      border: 1.5px solid #ddd6fe;
      display: none;
    }
  </style>
</head>
<body>
  <div class="top-bar">
    <h1>
      ELI Chatbot Control Center
      <span class="top-badge">{{ 'ACTIVE' if cfg.enabled else 'HIDDEN' }}</span>
    </h1>
    <div class="top-links">
      <a class="nav-btn" href="/admin">← Admin Dashboard</a>
      <a class="nav-btn" href="/admin/site-content">Site Content</a>
      <a class="nav-btn gold" href="/" target="_blank">Preview Website ↗</a>
    </div>
  </div>

  <div class="wrap">
    {% with messages = get_flashed_messages(with_categories=true) %}
      {% if messages %}
        {% for cat, msg in messages %}
          <div class="flash {{ cat }}">{{ msg }}</div>
        {% endfor %}
      {% endif %}
    {% endwith %}

    <div class="tabs" id="cbTabs">
      <button type="button" class="tab-btn active" data-tab="general">1. Identity, Texts &amp; Position</button>
      <button type="button" class="tab-btn" data-tab="ai">2. AI Engine &amp; Knowledge Base</button>
      <button type="button" class="tab-btn" data-tab="chips">3. Quick Buttons ({{ cfg.chips|length }})</button>
      <button type="button" class="tab-btn" data-tab="rules">4. Custom Q&amp;A Rules ({{ cfg.custom_rules|length }})</button>
      <button type="button" class="tab-btn" data-tab="logs">5. Live Tester &amp; Visitor Logs ({{ logs|length }})</button>
    </div>

    <form method="post" id="chatbotMainForm">
      <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
      <input type="hidden" name="form_action" value="save_all_chatbot">
      <input type="hidden" name="chips_json" id="chipsJsonInput">
      <input type="hidden" name="rules_json" id="rulesJsonInput">

      <!-- TAB 1: GENERAL -->
      <div class="tab-pane active" data-pane="general">
        <div class="card">
          <h2>Visibility, Placement &amp; Behavior</h2>
          <p class="desc">Control whether the chatbot is visible, where it floats, and which pages exclude it.</p>
          <div class="grid-2" style="margin-bottom:14px">
            <label class="chk-row">
              <input type="checkbox" name="enabled" value="1" {% if cfg.enabled %}checked{% endif %}>
              <span>Enable ELI Chatbot on public website</span>
            </label>
            <label class="chk-row">
              <input type="checkbox" name="show_online_dot" value="1" {% if cfg.show_online_dot %}checked{% endif %}>
              <span>Show green online status indicator dot</span>
            </label>
          </div>
          <div class="grid-3">
            <div>
              <label class="fld">Widget Corner Position</label>
              <select name="position">
                <option value="right" {% if cfg.position != 'left' %}selected{% endif %}>Bottom Right (Above Dark Mode)</option>
                <option value="left" {% if cfg.position == 'left' %}selected{% endif %}>Bottom Left</option>
              </select>
            </div>
            <div>
              <label class="fld">Distance from Bottom (px)</label>
              <input type="number" name="bottom_offset" min="16" max="240" value="{{ cfg.bottom_offset }}">
            </div>
            <div>
              <label class="fld">Auto-Open After Seconds (0 = Disabled)</label>
              <input type="number" name="auto_open_seconds" min="0" max="120" value="{{ cfg.auto_open_seconds }}">
            </div>
          </div>
          <div style="margin-top:14px">
            <label class="fld">Hidden Pages / Path Prefixes (comma-separated)</label>
            <input type="text" name="hidden_paths" value="{{ cfg.hidden_paths }}">
          </div>
        </div>

        <div class="card">
          <h2>Bilingual Identity &amp; Messages (English &amp; Arabic)</h2>
          <p class="desc">Every visible label and default message updates instantly across both languages.</p>
          <div class="grid-2">
            <div>
              <label class="fld">Assistant Title (English)</label>
              <input type="text" name="title_en" value="{{ cfg.title_en }}">
            </div>
            <div>
              <label class="fld">Assistant Title (Arabic)</label>
              <input type="text" name="title_ar" dir="rtl" value="{{ cfg.title_ar }}">
            </div>
            <div>
              <label class="fld">Subtitle / Status (English)</label>
              <input type="text" name="subtitle_en" value="{{ cfg.subtitle_en }}">
            </div>
            <div>
              <label class="fld">Subtitle / Status (Arabic)</label>
              <input type="text" name="subtitle_ar" dir="rtl" value="{{ cfg.subtitle_ar }}">
            </div>
            <div>
              <label class="fld">Input Placeholder (English)</label>
              <input type="text" name="placeholder_en" value="{{ cfg.placeholder_en }}">
            </div>
            <div>
              <label class="fld">Input Placeholder (Arabic)</label>
              <input type="text" name="placeholder_ar" dir="rtl" value="{{ cfg.placeholder_ar }}">
            </div>
            <div>
              <label class="fld">Welcome Greeting (English)</label>
              <textarea name="welcome_en">{{ cfg.welcome_en }}</textarea>
            </div>
            <div>
              <label class="fld">Welcome Greeting (Arabic)</label>
              <textarea name="welcome_ar" dir="rtl">{{ cfg.welcome_ar }}</textarea>
            </div>
            <div>
              <label class="fld">Fallback Reply When Unknown (English)</label>
              <textarea name="fallback_en">{{ cfg.fallback_en }}</textarea>
            </div>
            <div>
              <label class="fld">Fallback Reply When Unknown (Arabic)</label>
              <textarea name="fallback_ar" dir="rtl">{{ cfg.fallback_ar }}</textarea>
            </div>
          </div>
        </div>
      </div>

      <!-- TAB 2: AI & KNOWLEDGE -->
      <div class="tab-pane" data-pane="ai">
        <div class="card">
          <h2>Response Engine &amp; AI Settings</h2>
          <p class="desc">Choose how the chatbot prioritizes your Custom Q&amp;A Rules, built-in smart answers, and optional Gemini AI.</p>
          <div class="grid-3">
            <div>
              <label class="fld">Response Mode</label>
              <select name="mode">
                <option value="hybrid" {% if cfg.mode == 'hybrid' %}selected{% endif %}>Hybrid (Custom Q&amp;A → AI if set → Built-in Smart)</option>
                <option value="ai_first" {% if cfg.mode == 'ai_first' %}selected{% endif %}>AI First (Gemini AI → Custom Q&amp;A → Smart)</option>
                <option value="smart_only" {% if cfg.mode == 'smart_only' %}selected{% endif %}>Smart Only (100% Local Free Rules, No External AI)</option>
              </select>
            </div>
            <div>
              <label class="fld">Gemini Model Name</label>
              <input type="text" name="gemini_model" value="{{ cfg.gemini_model }}">
            </div>
            <div>
              <label class="fld">Creativity / Temperature (0.0 – 1.0)</label>
              <input type="number" step="0.1" min="0" max="1" name="temperature" value="{{ cfg.temperature }}">
            </div>
          </div>
          <div class="grid-2" style="margin-top:14px">
            <div>
              <label class="fld">Gemini API Key (Optional — leave blank to keep current)</label>
              <input type="password" name="gemini_api_key" autocomplete="new-password" placeholder="{{ 'Saved in settings (leave blank to keep)' if has_db_key else ('Using Render ENV GEMINI_API_KEY' if has_env_key else 'Paste AIza... key here (optional)') }}">
            </div>
            <div style="display:flex;align-items:flex-end">
              <label class="chk-row" style="width:100%">
                <input type="checkbox" name="clear_gemini_key" value="1">
                <span>Clear saved API key from database</span>
              </label>
            </div>
          </div>
          <div style="margin-top:14px">
            <label class="fld">Institute Knowledge Base &amp; AI Instructions (Prices, Hours, Phones, Address, Policies)</label>
            <textarea name="system_prompt" style="min-height:150px">{{ cfg.system_prompt }}</textarea>
          </div>
        </div>
      </div>

      <!-- TAB 3: QUICK CHIPS -->
      <div class="tab-pane" data-pane="chips">
        <div class="card">
          <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:12px">
            <div>
              <h2 style="margin:0">Quick Suggestion Buttons</h2>
              <p class="desc" style="margin:4px 0 0">Buttons shown above the chat input so visitors can tap instead of typing.</p>
            </div>
            <button type="button" class="btn btn-soft" id="addChipBtn">+ Add Quick Button</button>
          </div>
          <div id="chipsContainer"></div>
        </div>
      </div>

      <!-- TAB 4: CUSTOM RULES -->
      <div class="tab-pane" data-pane="rules">
        <div class="card">
          <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:12px">
            <div>
              <h2 style="margin:0">Custom Q&amp;A Rules (Keyword Auto-Replies)</h2>
              <p class="desc" style="margin:4px 0 0">Define exact answers for prices, working hours, WhatsApp, certificates, or Darija questions. Matched automatically before built-in replies.</p>
            </div>
            <button type="button" class="btn btn-soft" id="addRuleBtn">+ Add Custom Q&amp;A Rule</button>
          </div>
          <div id="rulesContainer"></div>
        </div>
      </div>

      <!-- TAB 5: TESTER & LOGS -->
      <div class="tab-pane" data-pane="logs">
        <div class="card">
          <h2>Live Chatbot Tester</h2>
          <p class="desc">Test your saved chatbot configuration right here without logging into visitor analytics.</p>
          <div style="display:flex;gap:10px;flex-wrap:wrap">
            <input type="text" id="testQInput" style="flex:1;min-width:220px" placeholder="Type any question in English, Arabic, or Darija...">
            <select id="testLangSel" style="width:140px">
              <option value="en">English</option>
              <option value="ar">العربية</option>
            </select>
            <button type="button" class="btn btn-primary" id="runTestBtn">Test Reply</button>
          </div>
          <div class="test-out" id="testOutBox"></div>
        </div>

        <div class="card">
          <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:12px">
            <div>
              <h2 style="margin:0">Recent Visitor Questions (Last 50)</h2>
              <p class="desc" style="margin:4px 0 0">See what visitors actually ask and turn any question into a Custom Q&amp;A rule with one click.</p>
            </div>
            <button type="button" class="btn btn-danger" id="clearLogsBtn">Clear Logs</button>
          </div>
          {% if logs %}
          <div style="overflow-x:auto">
            <table class="log-tbl">
              <thead>
                <tr>
                  <th>Time</th>
                  <th>Visitor Question</th>
                  <th>Lang</th>
                  <th>Engine</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {% for lg in logs %}
                <tr>
                  <td style="white-space:nowrap;color:#6b5b82">{{ lg.ts }}</td>
                  <td style="font-weight:700">{{ lg.q }}</td>
                  <td>{{ lg.lang }}</td>
                  <td><span class="pill {{ lg.mode }}">{{ lg.mode }}</span></td>
                  <td>
                    <button type="button" class="btn btn-soft" style="padding:5px 10px;font-size:11.5px" onclick='createRuleFromLog({{ lg.q | tojson }})'>+ Make Rule</button>
                  </td>
                </tr>
                {% endfor %}
              </tbody>
            </table>
          </div>
          {% else %}
          <p style="color:#6b5b82;font-size:13.5px;margin:6px 0 0">No visitor questions logged yet.</p>
          {% endif %}
        </div>
      </div>

      <div class="save-bar">
        <div style="font-size:13px;font-weight:700">Remember to save after modifying any tab (texts, AI, buttons, or custom rules).</div>
        <button type="submit" class="btn" style="background:#facc15;color:#2e1065">Save All Chatbot Settings</button>
      </div>
    </form>

    <form method="post" id="clearLogsForm" style="display:none">
      <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
      <input type="hidden" name="form_action" value="clear_chatbot_logs">
    </form>
  </div>

  <script>
    var CHIPS_DATA = {{ cfg.chips | tojson }};
    var RULES_DATA = {{ cfg.custom_rules | tojson }};

    // Tabs
    document.querySelectorAll('#cbTabs .tab-btn').forEach(function(btn){
      btn.addEventListener('click', function(){
        var t = btn.getAttribute('data-tab');
        document.querySelectorAll('#cbTabs .tab-btn').forEach(function(b){ b.classList.toggle('active', b === btn); });
        document.querySelectorAll('.tab-pane').forEach(function(p){ p.classList.toggle('active', p.getAttribute('data-pane') === t); });
      });
    });

    function esc(v){
      return String(v == null ? '' : v).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
    }

    function renderChips(){
      var box = document.getElementById('chipsContainer');
      if (!CHIPS_DATA.length) {
        box.innerHTML = '<p style="color:#6b5b82;font-size:13px">No quick buttons yet. Click "+ Add Quick Button" to create one.</p>';
        return;
      }
      box.innerHTML = CHIPS_DATA.map(function(c, i){
        return '<div class="item-box">' +
          '<div class="item-head"><span class="item-title">Quick Button #' + (i+1) + '</span>' +
          '<button type="button" class="btn btn-danger" onclick="removeChip(' + i + ')">Delete</button></div>' +
          '<div class="grid-2">' +
            '<div><label class="fld">Button Label (EN)</label><input type="text" value="' + esc(c.label_en) + '" oninput="CHIPS_DATA[' + i + '].label_en=this.value"></div>' +
            '<div><label class="fld">Button Label (AR)</label><input type="text" dir="rtl" value="' + esc(c.label_ar) + '" oninput="CHIPS_DATA[' + i + '].label_ar=this.value"></div>' +
            '<div><label class="fld">Message Sent on Click (EN)</label><input type="text" value="' + esc(c.q_en) + '" oninput="CHIPS_DATA[' + i + '].q_en=this.value"></div>' +
            '<div><label class="fld">Message Sent on Click (AR)</label><input type="text" dir="rtl" value="' + esc(c.q_ar) + '" oninput="CHIPS_DATA[' + i + '].q_ar=this.value"></div>' +
          '</div></div>';
      }).join('');
    }
    window.removeChip = function(i){ CHIPS_DATA.splice(i, 1); renderChips(); };
    document.getElementById('addChipBtn').addEventListener('click', function(){
      CHIPS_DATA.push({ label_en: '', label_ar: '', q_en: '', q_ar: '' });
      renderChips();
    });

    function renderRules(){
      var box = document.getElementById('rulesContainer');
      if (!RULES_DATA.length) {
        box.innerHTML = '<p style="color:#6b5b82;font-size:13px">No custom Q&amp;A rules yet. Click "+ Add Custom Q&amp;A Rule" to add exact answers for prices, working hours, WhatsApp, etc.</p>';
        return;
      }
      box.innerHTML = RULES_DATA.map(function(r, i){
        return '<div class="item-box">' +
          '<div class="item-head">' +
            '<label style="display:flex;align-items:center;gap:8px;font-weight:900;font-size:13px;color:#4c1d95;cursor:pointer">' +
              '<input type="checkbox" ' + (r.active !== false ? 'checked' : '') + ' onchange="RULES_DATA[' + i + '].active=this.checked" style="width:16px;height:16px;accent-color:#5b21b6">' +
              '<span>Custom Rule #' + (i+1) + ' (Active)</span>' +
            '</label>' +
            '<button type="button" class="btn btn-danger" onclick="removeRule(' + i + ')">Delete</button>' +
          '</div>' +
          '<div style="margin-bottom:10px"><label class="fld">Trigger Keywords (comma-separated: Arabic, Darija, English, French)</label>' +
            '<input type="text" placeholder="e.g. price, fee, prix, سعر, اسعار, قداه, شحال" value="' + esc(r.keywords) + '" oninput="RULES_DATA[' + i + '].keywords=this.value"></div>' +
          '<div class="grid-2">' +
            '<div><label class="fld">Reply (English)</label><textarea oninput="RULES_DATA[' + i + '].reply_en=this.value">' + esc(r.reply_en) + '</textarea></div>' +
            '<div><label class="fld">Reply (Arabic)</label><textarea dir="rtl" oninput="RULES_DATA[' + i + '].reply_ar=this.value">' + esc(r.reply_ar) + '</textarea></div>' +
          '</div>' +
          '<div class="grid-3" style="margin-top:10px">' +
            '<div><label class="fld">Optional Button Label (EN)</label><input type="text" placeholder="View Courses" value="' + esc(r.link_label_en) + '" oninput="RULES_DATA[' + i + '].link_label_en=this.value"></div>' +
            '<div><label class="fld">Optional Button Label (AR)</label><input type="text" dir="rtl" placeholder="عرض الدورات" value="' + esc(r.link_label_ar) + '" oninput="RULES_DATA[' + i + '].link_label_ar=this.value"></div>' +
            '<div><label class="fld">Optional Button URL</label><input type="text" placeholder="/courses or https://wa.me/..." value="' + esc(r.link_url) + '" oninput="RULES_DATA[' + i + '].link_url=this.value"></div>' +
          '</div></div>';
      }).join('');
    }
    window.removeRule = function(i){ RULES_DATA.splice(i, 1); renderRules(); };
    document.getElementById('addRuleBtn').addEventListener('click', function(){
      RULES_DATA.push({ active: true, keywords: '', reply_en: '', reply_ar: '', link_label_en: '', link_label_ar: '', link_url: '' });
      renderRules();
    });

    window.createRuleFromLog = function(qText){
      RULES_DATA.unshift({ active: true, keywords: qText, reply_en: '', reply_ar: '', link_label_en: '', link_label_ar: '', link_url: '' });
      renderRules();
      document.querySelector('#cbTabs .tab-btn[data-tab="rules"]').click();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    };

    document.getElementById('chatbotMainForm').addEventListener('submit', function(){
      document.getElementById('chipsJsonInput').value = JSON.stringify(CHIPS_DATA);
      document.getElementById('rulesJsonInput').value = JSON.stringify(RULES_DATA);
    });

    document.getElementById('clearLogsBtn').addEventListener('click', function(){
      if (confirm('Clear all logged visitor questions?')) {
        document.getElementById('clearLogsForm').submit();
      }
    });

    document.getElementById('runTestBtn').addEventListener('click', function(){
      var q = document.getElementById('testQInput').value.trim();
      var lg = document.getElementById('testLangSel').value;
      var out = document.getElementById('testOutBox');
      if (!q) return;
      out.style.display = 'block';
      out.innerHTML = 'Testing...';
      fetch('/api/eli-chat?admin_test=1&lang=' + encodeURIComponent(lg) + '&q=' + encodeURIComponent(q), { cache: 'no-store' })
        .then(function(r){ return r.json(); })
        .then(function(d){
          var linksHtml = (d.links || []).map(function(l){ return '<span class="pill" style="margin-inline-end:6px">' + esc(l.label) + ' → ' + esc(l.url) + '</span>'; }).join('');
          out.innerHTML = '<div style="margin-bottom:6px"><span class="pill ' + esc(d.mode) + '">Engine: ' + esc(d.mode) + '</span></div>' +
            '<div style="font-weight:700;margin-bottom:8px">' + esc(d.reply) + '</div>' + linksHtml;
        })
        .catch(function(){ out.innerHTML = 'Could not reach /api/eli-chat.'; });
    });

    renderChips();
    renderRules();
  </script>
</body>
</html>"""


@app.route("/admin/chatbot", methods=["GET", "POST"])
@admin_required
def admin_chatbot_manager():
    import json as _json
    if request.method == "POST":
      try:
        action = request.form.get("form_action", "save_all_chatbot")
        if action == "clear_chatbot_logs":
            with get_db() as conn:
                _eli_meta_set(conn, "eli_chatbot_logs_json", "[]")
                conn.commit()
            flash("✓ Visitor question logs cleared.", "info")
            return redirect(url_for("admin_chatbot_manager"))

        cfg = _eli_get_chatbot_cfg(force_reload=True)
        cfg["enabled"] = request.form.get("enabled") == "1"
        cfg["show_online_dot"] = request.form.get("show_online_dot") == "1"
        cfg["position"] = "left" if request.form.get("position") == "left" else "right"
        try:
            cfg["bottom_offset"] = max(16, min(240, int(request.form.get("bottom_offset") or 84)))
        except Exception:
            cfg["bottom_offset"] = 84
        try:
            cfg["auto_open_seconds"] = max(0, min(120, int(request.form.get("auto_open_seconds") or 0)))
        except Exception:
            cfg["auto_open_seconds"] = 0

        cfg["hidden_paths"] = (request.form.get("hidden_paths") or "").strip()[:800]
        cfg["title_en"] = (request.form.get("title_en") or "").strip()[:100] or "ELI Smart Assistant"
        cfg["title_ar"] = (request.form.get("title_ar") or "").strip()[:100] or "مساعد معهد ELI الذكي"
        cfg["subtitle_en"] = (request.form.get("subtitle_en") or "").strip()[:120] or "Online · Instant Answers"
        cfg["subtitle_ar"] = (request.form.get("subtitle_ar") or "").strip()[:120] or "متصل الآن · إجابات فورية"
        cfg["placeholder_en"] = (request.form.get("placeholder_en") or "").strip()[:160]
        cfg["placeholder_ar"] = (request.form.get("placeholder_ar") or "").strip()[:160]
        cfg["welcome_en"] = (request.form.get("welcome_en") or "").strip()[:800]
        cfg["welcome_ar"] = (request.form.get("welcome_ar") or "").strip()[:800]
        cfg["fallback_en"] = (request.form.get("fallback_en") or "").strip()[:800]
        cfg["fallback_ar"] = (request.form.get("fallback_ar") or "").strip()[:800]

        mode_val = (request.form.get("mode") or "hybrid").strip().lower()
        cfg["mode"] = mode_val if mode_val in ("hybrid", "ai_first", "smart_only") else "hybrid"
        cfg["gemini_model"] = (request.form.get("gemini_model") or "gemini-2.5-flash").strip()[:80]
        try:
            cfg["temperature"] = max(0.0, min(1.0, float(request.form.get("temperature") or 0.4)))
        except Exception:
            cfg["temperature"] = 0.4
        cfg["system_prompt"] = (request.form.get("system_prompt") or "").strip()[:4000]

        if request.form.get("clear_gemini_key") == "1":
            cfg["gemini_api_key"] = ""
        else:
            new_key = (request.form.get("gemini_api_key") or "").strip()
            if new_key:
                cfg["gemini_api_key"] = new_key[:200]

        try:
            raw_chips = _json.loads(request.form.get("chips_json") or "[]")
            clean_chips = []
            if isinstance(raw_chips, list):
                for c in raw_chips[:20]:
                    if not isinstance(c, dict):
                        continue
                    le = (c.get("label_en") or "").strip()[:60]
                    la = (c.get("label_ar") or "").strip()[:60]
                    qe = (c.get("q_en") or le).strip()[:240]
                    qa = (c.get("q_ar") or la).strip()[:240]
                    if le or la:
                        clean_chips.append({"label_en": le or la, "label_ar": la or le, "q_en": qe or qa, "q_ar": qa or qe})
            cfg["chips"] = clean_chips
        except Exception:
            pass

        try:
            raw_rules = _json.loads(request.form.get("rules_json") or "[]")
            clean_rules = []
            if isinstance(raw_rules, list):
                for r in raw_rules[:80]:
                    if not isinstance(r, dict):
                        continue
                    kw = (r.get("keywords") or "").strip()[:400]
                    re_en = (r.get("reply_en") or "").strip()[:1200]
                    re_ar = (r.get("reply_ar") or "").strip()[:1200]
                    if kw and (re_en or re_ar):
                        clean_rules.append({
                            "active": bool(r.get("active", True)),
                            "keywords": kw,
                            "reply_en": re_en,
                            "reply_ar": re_ar,
                            "link_label_en": (r.get("link_label_en") or "").strip()[:60],
                            "link_label_ar": (r.get("link_label_ar") or "").strip()[:60],
                            "link_url": (r.get("link_url") or "").strip()[:260],
                        })
            cfg["custom_rules"] = clean_rules
        except Exception:
            pass

        with get_db() as conn:
            _eli_save_chatbot_cfg(conn, cfg)
            conn.commit()
        flash("✓ All ELI Chatbot settings, quick buttons, and custom Q&A rules saved successfully!", "success")
        return redirect(url_for("admin_chatbot_manager"))
      except Exception as _cb_err:
        import traceback
        print(traceback.format_exc(), flush=True)
        flash(f"Could not save chatbot settings: {_cb_err}", "error")
        return redirect(url_for("admin_chatbot_manager"))

    cfg = _eli_get_chatbot_cfg(force_reload=True)
    logs = _eli_get_chat_logs()
    return render_template_string(
        CHATBOT_ADMIN_HTML,
        cfg=cfg,
        logs=logs,
        has_db_key=bool((cfg.get("gemini_api_key") or "").strip()),
        has_env_key=bool((os.environ.get("GEMINI_API_KEY") or "").strip()),
        csrf_token_value=(session.get("_csrf_token") or session.get("csrf_token") or ""),
    )
# === /ELI SMART CHATBOT BACKEND ===




@app.route("/admin/teachers", methods=["GET", "POST"])
@admin_required
def admin_teachers():
    """Manage Teacher Portal button visibility, self-registration toggle, manual teacher creation,
    multi-category & multi-group assignments, Telegram details, and Direct Chat between Admin and Teachers.
    """
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_db() as conn:
        sched_nums = sorted({
            int(r["group_number"] or 1)
            for r in conn.execute("SELECT DISTINCT COALESCE(group_number, 1) AS group_number FROM course_schedules WHERE active=1").fetchall()
        } | {1, 2, 3, 4, 5, 6})
    available_group_labels = [f"Group {n:02d}" for n in sched_nums]
    all_cats = get_all_categories()

    if request.method == "POST":
        action = request.form.get("action", "save_settings")
        return_to = request.form.get("return_to", "")
        with get_db() as conn:
            if action == "save_settings":
                btn_text = (request.form.get("teacher_button_text") or "").strip()[:60] or "Teacher"
                conn.execute(
                    """UPDATE teacher_portal_settings
                       SET show_teacher_button=?, teacher_button_text=?, allow_teacher_registration=?,
                           default_perm_view_groups=?, default_perm_view_students=?,
                           default_perm_manage_meet=?, default_perm_chat_students=?,
                           default_perm_manage_lessons=?, default_perm_view_tests=?,
                           updated_at=?
                       WHERE id=1""",
                    (
                        1 if request.form.get("show_teacher_button") == "1" else 0,
                        btn_text,
                        1 if request.form.get("allow_teacher_registration") == "1" else 0,
                        1 if request.form.get("default_perm_view_groups") == "1" else 0,
                        1 if request.form.get("default_perm_view_students") == "1" else 0,
                        1 if request.form.get("default_perm_manage_meet") == "1" else 0,
                        1 if request.form.get("default_perm_chat_students") == "1" else 0,
                        1 if request.form.get("default_perm_manage_lessons") == "1" else 0,
                        1 if request.form.get("default_perm_view_tests") == "1" else 0,
                        now_str,
                    ),
                )
                conn.commit()
                flash("✓ Teacher Portal visibility and default permissions updated!", "success")

            elif action == "add_teacher":
                full_name = request.form.get("full_name", "").strip()[:120]
                username = re.sub(r"[^a-zA-Z0-9_.-]", "", request.form.get("username", "").strip())[:80]
                email = request.form.get("email", "").strip()[:160]
                phone = request.form.get("phone", "").strip()[:40]
                telegram_handle = request.form.get("telegram_handle", "").strip()[:120]
                telegram_group_url = request.form.get("telegram_group_url", "").strip()[:300]
                selected_cats = request.form.getlist("categories_taught")
                categories_str = ", ".join(selected_cats) if selected_cats else (request.form.get("specialization", "").strip() or "Adults")
                selected_grps = request.form.getlist("groups_taught")
                extra_grps = request.form.get("extra_groups", "").strip()[:120]
                if extra_grps:
                    selected_grps.extend([g.strip() for g in extra_grps.split(",") if g.strip()])
                groups_str = ", ".join(dict.fromkeys(selected_grps)) if selected_grps else "Group 01"
                specialization = f"{categories_str} ({groups_str})"[:120]
                password = request.form.get("password", "").strip() or "eli123456"
                note = request.form.get("custom_permissions_note", "").strip()[:500]
                bio_adm = request.form.get("bio", "").strip()[:600]
                avatar_uri_adm, av_err_adm = _eli_encode_teacher_avatar(request.files.get("avatar_file"), required=True)
                if not full_name or not username:
                    flash("Please enter the teacher's Full Name and Username.", "error")
                elif av_err_adm:
                    flash(av_err_adm, "error")
                else:
                    conflict = conn.execute(
                        "SELECT id FROM teacher_accounts WHERE LOWER(TRIM(username))=LOWER(?)",
                        (username,),
                    ).fetchone()
                    if conflict:
                        flash("That teacher username is already in use. Please choose another username.", "error")
                    else:
                        cur = conn.execute(
                            """INSERT INTO teacher_accounts
                               (full_name, username, email, phone, specialization, password_hash, active,
                                perm_view_groups, perm_view_students, perm_manage_meet, perm_chat_students,
                                perm_manage_lessons, perm_view_tests, custom_permissions_note, created_at,
                                categories_taught, groups_taught, telegram_handle, telegram_group_url, bio, avatar_image)
                               VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                            (
                                full_name, username, email, phone, specialization,
                                generate_password_hash(password),
                                1 if request.form.get("perm_view_groups") == "1" else 0,
                                1 if request.form.get("perm_view_students") == "1" else 0,
                                1 if request.form.get("perm_manage_meet") == "1" else 0,
                                1 if request.form.get("perm_chat_students") == "1" else 0,
                                1 if request.form.get("perm_manage_lessons") == "1" else 0,
                                1 if request.form.get("perm_view_tests") == "1" else 0,
                                note, now_str,
                                categories_str, groups_str, telegram_handle, telegram_group_url, bio_adm, avatar_uri_adm,
                            ),
                        )
                        new_tid = cur.lastrowid
                        site_url = request.host_url.rstrip("/")
                        login_url = f"{site_url}{url_for('teacher_portal')}"
                        hub_url = f"{site_url}{url_for('public_teacher_profile', username=username)}"
                        tpl_t_admin = render_notification_template(
                            "teacher_welcome_registration",
                            {
                                "teacher_name": full_name,
                                "student_name": full_name,
                                "course_name": specialization,
                                "site_url": site_url,
                                "login_url": login_url,
                                "hub_url": hub_url,
                                "username": username,
                                "password": password,
                            },
                        )
                        welcome_chat_msg = (
                            tpl_t_admin["chat_message"]
                            if (tpl_t_admin.get("send_chat") and tpl_t_admin.get("chat_message"))
                            else f"Welcome {full_name}! Your ELI Instructor account has been created for {categories_str} ({groups_str})."
                        )
                        conn.execute(
                            """INSERT INTO teacher_admin_messages
                               (teacher_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_teacher, created_at)
                               VALUES (?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                            (
                                new_tid,
                                welcome_chat_msg,
                                now_str,
                            ),
                        )
                        conn.commit()
                        if email and "@" in email and tpl_t_admin.get("send_email"):
                            send_eli_email(
                                to_email=email,
                                subject=tpl_t_admin["email_subject"] or f"Welcome to ELI Institute — Instructor Account Ready ({full_name})",
                                html_body=tpl_t_admin["email_html"],
                                plain_body=tpl_t_admin.get("email_plain", ""),
                            )
                            flash(f"✓ Teacher {full_name} added to the Teachers Table!||Welcome email and login credentials (Username: {username} | Password: {password}) sent to {email}.", "success")
                        else:
                            flash(f"✓ Teacher {full_name} added to the Teachers Table!||Login credentials — Username: {username} | Password: {password}", "success")
                if return_to == "dashboard":
                    return redirect(url_for("admin") + "#admin-teachers-directory")

            elif action == "update_teacher":
                tid = request.form.get("teacher_id", type=int)
                if tid:
                    categories_str = request.form.get("categories_taught", "").strip()[:200] or "Adults"
                    groups_str = request.form.get("groups_taught", "").strip()[:200] or "Group 01"
                    telegram_handle = request.form.get("telegram_handle", "").strip()[:120]
                    telegram_group_url = request.form.get("telegram_group_url", "").strip()[:300]
                    specialization = f"{categories_str} ({groups_str})"[:120]
                    conn.execute(
                        """UPDATE teacher_accounts
                           SET full_name=?, specialization=?, categories_taught=?, groups_taught=?,
                               telegram_handle=?, telegram_group_url=?, phone=?, email=?, active=?,
                               perm_view_groups=?, perm_view_students=?, perm_manage_meet=?,
                               perm_chat_students=?, perm_manage_lessons=?, perm_view_tests=?,
                               custom_permissions_note=?
                           WHERE id=?""",
                        (
                            request.form.get("full_name", "").strip()[:120],
                            specialization,
                            categories_str,
                            groups_str,
                            telegram_handle,
                            telegram_group_url,
                            request.form.get("phone", "").strip()[:40],
                            request.form.get("email", "").strip()[:160],
                            1 if request.form.get("active") == "1" else 0,
                            1 if request.form.get("perm_view_groups") == "1" else 0,
                            1 if request.form.get("perm_view_students") == "1" else 0,
                            1 if request.form.get("perm_manage_meet") == "1" else 0,
                            1 if request.form.get("perm_chat_students") == "1" else 0,
                            1 if request.form.get("perm_manage_lessons") == "1" else 0,
                            1 if request.form.get("perm_view_tests") == "1" else 0,
                            request.form.get("custom_permissions_note", "").strip()[:500],
                            tid,
                        ),
                    )
                    new_pw = request.form.get("new_password", "").strip()
                    if len(new_pw) >= 6:
                        conn.execute("UPDATE teacher_accounts SET password_hash=? WHERE id=?", (generate_password_hash(new_pw), tid))
                    conn.commit()
                    flash("✓ Teacher details, groups, Telegram info, and permissions updated!", "success")
                if return_to == "dashboard":
                    return redirect(url_for("admin") + "#admin-teachers-directory")

            elif action == "send_teacher_chat":
                tid = request.form.get("teacher_id", type=int)
                msg_text = (request.form.get("message_text") or "").strip()[:1500]
                if tid and msg_text:
                    conn.execute(
                        """INSERT INTO teacher_admin_messages
                           (teacher_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_teacher, created_at)
                           VALUES (?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                        (tid, msg_text, now_str),
                    )
                    conn.commit()
                    flash("Message sent to Teacher's Workspace Chat!", "success")
                return redirect(url_for("admin_teachers", chat_teacher_id=tid) + "#admin-teacher-chat-box")

            elif action == "delete_teacher":
                tid = request.form.get("teacher_id", type=int)
                if tid:
                    conn.execute("DELETE FROM teacher_admin_messages WHERE teacher_id=?", (tid,))
                    conn.execute("DELETE FROM admin_notifications WHERE source_table='teacher_account' AND record_id=?", (tid,))
                    conn.execute("DELETE FROM teacher_accounts WHERE id=?", (tid,))
                    conn.commit()
                    flash("Teacher account permanently removed from the database.", "info")
                if return_to == "dashboard":
                    return redirect(url_for("admin") + "#admin-teachers-directory")

        return redirect(url_for("admin_teachers"))

    t_cfg = get_teacher_portal_settings()
    chat_teacher_id = request.args.get("chat_teacher_id", type=int)
    with get_db() as conn:
        teachers = [
            dict(r)
            for r in conn.execute(
                """SELECT t.*,
                          (SELECT COUNT(*) FROM teacher_admin_messages m WHERE m.teacher_id = t.id AND m.sender_role = 'teacher' AND m.is_read_by_admin = 0) AS unread_msgs
                   FROM teacher_accounts t
                   ORDER BY t.id DESC"""
            ).fetchall()
        ]
        active_chat_teacher = None
        teacher_chat_history = []
        if not chat_teacher_id and teachers:
            chat_teacher_id = teachers[0]["id"]
        if chat_teacher_id:
            active_chat_teacher = next((t for t in teachers if t["id"] == chat_teacher_id), None)
            if active_chat_teacher:
                conn.execute("UPDATE teacher_admin_messages SET is_read_by_admin=1 WHERE teacher_id=?", (chat_teacher_id,))
                conn.execute("UPDATE admin_notifications SET is_read=1 WHERE source_table='teacher_account' AND record_id=?", (chat_teacher_id,))
                conn.commit()
                teacher_chat_history = [
                    dict(r)
                    for r in conn.execute(
                        "SELECT * FROM teacher_admin_messages WHERE teacher_id=? ORDER BY id ASC",
                        (chat_teacher_id,),
                    ).fetchall()
                ]

    content = render_template_string("""
    <section class="hero">
      <div class="kicker">👨‍🏫 Admin · Teachers Table, Telegram &amp; Direct Chat Manager</div>
      <h1>Manage Teachers, Groups, Telegram &amp; Permissions</h1>
      <p>Show or hide the compact Teacher icon under Profile/Admin in the Header, register teachers with multiple Categories &amp; Groups, open their Telegram or Student Hub QR page, and chat directly with any teacher.</p>
      <div class="actions">
        <a class="btn btn-yellow" href="{{ url_for('teacher_portal') }}" target="_blank" style="color:#28104f">Open Teacher Portal (/teacher) ↗</a>
        <a class="btn btn-purple" href="{{ url_for('admin') }}#admin-teachers-directory">← Back to Main Dashboard</a>
      </div>
    </section>

    <div class="grid" style="grid-template-columns:minmax(0,1.15fr) minmax(340px,0.85fr);gap:22px;margin-top:22px;align-items:start">
      <!-- Left: Portal Visibility & Add Teacher Form -->
      <div style="display:grid;gap:22px">
        <section class="card" style="margin:0">
          <h2>1. Header Teacher Icon Visibility &amp; Default Permissions</h2>
          <form method="post">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
            <input type="hidden" name="action" value="save_settings">
            <div style="display:grid;gap:10px;padding:16px;border-radius:16px;background:#faf6ff;border:1.5px solid #dfd0f2;margin-bottom:14px">
              <label style="display:flex;align-items:center;gap:10px;margin:0;cursor:pointer;color:#28104f;font-weight:850">
                <input type="checkbox" name="show_teacher_button" value="1" {% if t_cfg.show_teacher_button %}checked{% endif %} style="width:18px;height:18px;accent-color:#47257A">
                <span>👁️ Show compact "👨‍🏫 {{ t_cfg.teacher_button_text or 'Teacher' }}" button under Admin/Profile in the Header (Uncheck to Hide)</span>
              </label>
              <div class="field" style="margin:4px 0 4px 28px;max-width:440px">
                <label style="font-size:12.5px;color:#47257A;margin-bottom:4px">✏️ Custom Button Text / Label in Header (e.g. Teacher, Log In as Teacher, Instructor Log In...)</label>
                <input type="text" name="teacher_button_text" maxlength="60" value="{{ t_cfg.teacher_button_text or 'Teacher' }}" placeholder="e.g. Teacher or Log In as Teacher" style="min-height:38px;padding:7px 12px;font-size:13.5px;font-weight:800;color:#28104f;background:#fff">
                <small class="muted" style="display:block;margin-top:3px;font-size:11.5px">Expands horizontally only (single line) so it always stays sleek and aligned inside the Header.</small>
              </div>
              <label style="display:flex;align-items:center;gap:10px;margin:0;cursor:pointer;color:#28104f;font-weight:850">
                <input type="checkbox" name="allow_teacher_registration" value="1" {% if t_cfg.allow_teacher_registration %}checked{% endif %} style="width:18px;height:18px;accent-color:#47257A">
                <span>✨ Allow teachers to self-register on /teacher (Uncheck if only Admin adds teachers)</span>
              </label>
            </div>
            <strong style="display:block;color:#47257A;margin-bottom:8px">Default Permissions for New Teachers:</strong>
            <div style="display:flex;gap:14px;flex-wrap:wrap;margin-bottom:14px">
              <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="default_perm_view_groups" value="1" {% if t_cfg.default_perm_view_groups %}checked{% endif %}> View Groups</label>
              <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="default_perm_view_students" value="1" {% if t_cfg.default_perm_view_students %}checked{% endif %}> View Students</label>
              <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="default_perm_manage_meet" value="1" {% if t_cfg.default_perm_manage_meet %}checked{% endif %}> Manage Meet Links</label>
              <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="default_perm_chat_students" value="1" {% if t_cfg.default_perm_chat_students %}checked{% endif %}> Student Messaging</label>
              <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="default_perm_manage_lessons" value="1" {% if t_cfg.default_perm_manage_lessons %}checked{% endif %}> View Online Courses</label>
              <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="default_perm_view_tests" value="1" {% if t_cfg.default_perm_view_tests %}checked{% endif %}> View Placement Tests</label>
            </div>
            
            {% set _ib = eli_instructors_badge_cfg() %}
            <div style="grid-column:1/-1;width:100%;margin:14px 0;padding:14px 16px;border-radius:14px;background:linear-gradient(135deg,#faf5ff 0%,#fefce8 100%);border:1.5px solid #e9d5ff">
              <div style="font-weight:900;color:#2e1065;font-size:13.5px;margin-bottom:8px">🏆 Homepage Instructors Counter Badge (e.g. 50+ / 200+ Instructors)</div>
              <label style="display:inline-flex;align-items:center;gap:8px;margin:0 0 10px;cursor:pointer;font-weight:700;color:#2e1065">
                <input type="checkbox" name="show_instructors_count_badge" value="1" {% if _ib.show %}checked{% endif %} style="width:18px;height:18px;accent-color:#47257A">
                <span>Show Instructors Counter Badge on Homepage (Uncheck to hide completely)</span>
              </label>
              <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
                <label style="margin:0;font-size:12.5px;font-weight:800;color:#47257A">Displayed Number:</label>
                <input type="text" name="instructors_count_display" maxlength="20" value="{{ _ib.count }}" placeholder="e.g. 50+ or 200+" style="max-width:170px;min-height:38px;padding:7px 12px;font-size:13.5px;font-weight:800;color:#28104f;background:#fff;border:1.5px solid #c4b5fd;border-radius:10px">
                <span style="font-size:12px;color:#5b4d6e">Example: type <b>50</b> or <b>200+</b> — displays automatically in English &amp; Arabic.</span>
              </div>
            </div>
<button type="submit" class="btn btn-yellow" style="color:#28104f">Save Portal Settings ✓</button>
          </form>
        </section>

        <section class="card" style="margin:0">
          <h2>2. Add Teacher Manually (Multi-Category, Multi-Group &amp; Telegram)</h2>
          <form method="post" enctype="multipart/form-data">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
            <input type="hidden" name="action" value="add_teacher">
            <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:12px">
              <div class="field" style="margin:0"><label>Teacher Full Name *</label><input type="text" name="full_name" required placeholder="e.g. Ms. Ikram K."></div>
              <div class="field" style="margin:0"><label>Username *</label><input type="text" name="username" required placeholder="e.g. prof_ikram"></div>
              <div class="field" style="margin:0"><label>Password (default: eli123456)</label><input type="text" name="password" placeholder="Default: eli123456"></div>
              <div class="field" style="margin:0"><label>Phone Number</label><input type="tel" name="phone" placeholder="06 59..."></div>
              <div class="field" style="grid-column:1/-1;margin:0"><label>Email Address (Optional — auto-sends welcome email with login link if entered)</label><input type="email" name="email" maxlength="160" placeholder="teacher@gmail.com (optional)"></div>
              <div class="field" style="margin:0"><label>Telegram Username / Link</label><input type="text" name="telegram_handle" placeholder="@prof_ikram or https://t.me/..."></div>
              <div class="field" style="margin:0"><label>Student Telegram Group Link</label><input type="text" name="telegram_group_url" placeholder="https://t.me/+xxxx"></div>

              <div class="field" style="grid-column:1/-1;margin:0;padding:10px 14px;border-radius:12px;background:#faf7ff;border:1px solid #e4d6f5">
                <label style="color:#47257A;margin-bottom:6px">Categories Taught (Select 1, 2, or more)</label>
                <div style="display:flex;gap:14px;flex-wrap:wrap">
                  {% for ck, cv in all_cats.items() %}
                  <label style="display:inline-flex;align-items:center;gap:6px;margin:0;cursor:pointer;font-weight:750">
                    <input type="checkbox" name="categories_taught" value="{{ cv.name }}" {% if loop.first %}checked{% endif %} style="width:16px;height:16px;accent-color:#47257A">
                    <span>{{ cv.name }}</span>
                  </label>
                  {% endfor %}
                </div>
              </div>

              <div class="field" style="grid-column:1/-1;margin:0;padding:10px 14px;border-radius:12px;background:#faf7ff;border:1px solid #e4d6f5">
                <label style="color:#47257A;margin-bottom:6px">Groups Taught (Select 1 or more Groups)</label>
                <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:6px">
                  {% for glbl in available_group_labels %}
                  <label style="display:inline-flex;align-items:center;gap:5px;margin:0;cursor:pointer;font-weight:750;padding:3px 9px;border-radius:8px;background:#fff;border:1px solid #dfd0f2">
                    <input type="checkbox" name="groups_taught" value="{{ glbl }}" {% if loop.first %}checked{% endif %} style="width:15px;height:15px;accent-color:#47257A">
                    <span>👥 {{ glbl }}</span>
                  </label>
                  {% endfor %}
                </div>
                <input type="text" name="extra_groups" placeholder="Extra groups (e.g. Group 07, Group 08)" style="min-height:34px;padding:5px 10px;font-size:12px">
              </div>

              <div class="field" style="grid-column:1/-1;margin:0"><label>Custom Responsibilities / Note for this Teacher</label><input type="text" name="custom_permissions_note" placeholder="e.g. Evening Groups A1 & B1"></div>
              <div class="field" style="grid-column:1/-1;margin:0"><label>Teacher Profile Photo * (Required — displays automatically on Homepage &amp; Profile)</label><input id="eli-adm-teacher-avatar" type="file" name="avatar_file" accept="image/png,image/jpeg,image/webp,image/gif" required style="background:#fff;padding:8px;border:1.5px solid #c4b5fd;border-radius:10px;width:100%"></div>
              <div class="field" style="grid-column:1/-1;margin:0"><label>Short Bio (Optional — shown on Homepage Instructor Card)</label><textarea name="bio" rows="2" maxlength="600" placeholder="e.g. Senior English &amp; IELTS specialist with 7+ years of experience..."></textarea></div>
            </div>
            <div style="display:flex;gap:14px;flex-wrap:wrap;margin:12px 0">
              <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="perm_view_groups" value="1" checked> View Groups</label>
              <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="perm_view_students" value="1" checked> View Students</label>
              <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="perm_manage_meet" value="1" checked> Manage Meet Links</label>
              <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="perm_chat_students" value="1" checked> Chat with Students</label>
              <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="perm_manage_lessons" value="1"> View Online Courses</label>
              <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" name="perm_view_tests" value="1"> View Placement Tests</label>
            </div>
            <button type="submit" class="btn btn-purple">➕ Create Teacher Account ✓</button>
          </form>
        </section>
      </div>

      <!-- Right: Direct Chat Box Between Admin and Selected Teacher + Telegram Link -->
      <section class="card" id="admin-teacher-chat-box" style="margin:0;padding:0;overflow:hidden;border:2px solid #e5d8f4;display:flex;flex-direction:column">
        <div style="padding:18px 20px;background:linear-gradient(125deg,#28104f,#47257A);color:#fff">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px">
            <div>
              <strong style="font-size:17px;display:block;color:#fff">💬 Direct Chat with Teachers</strong>
              <small style="color:rgba(255,255,255,.85)">Instant website chat + 1-click Telegram connection</small>
            </div>
            {% if active_chat_teacher and active_chat_teacher.telegram_handle %}
              {% set th_c = active_chat_teacher.telegram_handle.strip() %}
              {% set th_u = th_c if th_c.startswith('http') else 'https://t.me/' ~ th_c.lstrip('@') %}
              <a href="{{ th_u }}" target="_blank" rel="noopener" class="pill" style="background:#0088cc;color:#fff;text-decoration:none;font-weight:850">✈️ Open {{ active_chat_teacher.full_name }} on Telegram ↗</a>
            {% endif %}
          </div>

          <!-- Teacher Selector Tabs -->
          {% if teachers %}
          <div style="display:flex;gap:6px;flex-wrap:wrap">
            {% for t in teachers %}
              <a href="{{ url_for('admin_teachers', chat_teacher_id=t.id) }}#admin-teacher-chat-box"
                 style="padding:5px 11px;border-radius:999px;font-size:12px;font-weight:800;text-decoration:none;{{ 'background:#ffde00;color:#28104f' if active_chat_teacher and active_chat_teacher.id == t.id else 'background:rgba(255,255,255,.16);color:#fff' }}">
                👨‍🏫 {{ t.full_name }}
                {% if t.unread_msgs %}<span style="margin-left:4px;padding:1px 6px;border-radius:99px;background:#f20b59;color:#fff;font-size:10.5px">{{ t.unread_msgs }}</span>{% endif %}
              </a>
            {% endfor %}
          </div>
          {% endif %}
        </div>

        {% if active_chat_teacher %}
          <div id="admin-tchat-scroll" style="padding:18px;max-height:420px;min-height:280px;overflow-y:auto;display:flex;flex-direction:column;gap:10px;background:#faf7ff">
            {% if teacher_chat_history %}
              {% for m in teacher_chat_history %}
                <div style="max-width:86%;padding:11px 15px;border-radius:16px;font-size:13.5px;line-height:1.5;{{ 'align-self:flex-end;background:#47257A;color:#fff;border-bottom-right-radius:4px' if m.sender_role == 'admin' else 'align-self:flex-start;background:#fff;color:#28104f;border:1px solid #dfd2f0;border-bottom-left-radius:4px' }}">
                  <div style="font-size:10.5px;font-weight:800;opacity:.82;margin-bottom:3px">
                    {{ '🛡️ ELI Admin' if m.sender_role == 'admin' else '👨‍🏫 ' ~ m.sender_name }} · {{ m.created_at[5:16] }}
                  </div>
                  <div style="white-space:pre-line;overflow-wrap:anywhere">{{ m.message_text | eli_chat_format(0) }}</div>
                </div>
              {% endfor %}
            {% else %}
              <p class="muted" style="text-align:center;margin:auto">No messages with {{ active_chat_teacher.full_name }} yet.</p>
            {% endif %}
          </div>

          <form method="post" style="padding:14px 16px;background:#fff;border-top:1px solid #eadff4;display:flex;gap:8px;align-items:flex-end">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
            <input type="hidden" name="action" value="send_teacher_chat">
            <input type="hidden" name="teacher_id" value="{{ active_chat_teacher.id }}">
            <textarea name="message_text" rows="2" required maxlength="1500" placeholder="Write a message to {{ active_chat_teacher.full_name }}..." style="flex:1;padding:10px 12px;border-radius:12px;border:1.5px solid #dccbf0;font-size:13.5px"></textarea>
            <button type="submit" class="btn btn-yellow" style="min-height:48px;padding:0 18px;color:#28104f">Send ➤</button>
          </form>
        {% else %}
          <div style="padding:36px 20px;text-align:center"><p class="muted">Add a teacher on the left to start chatting.</p></div>
        {% endif %}
      </section>
    </div>
    <script>
      (() => {
        const box = document.getElementById('admin-tchat-scroll');
        if (box) box.scrollTop = box.scrollHeight;
      })();
    </script>

        <section class="card" style="margin-top:22px;padding:18px 22px;background:linear-gradient(135deg,#faf6ff 0%,#fffdf2 100%);border:2px solid #dfd0f2;display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap">
      <div>
        <strong style="color:#28104f;font-size:16px;display:block">👨‍🏫 Organized Teachers Table ({{ teachers|length }} Teacher{{ 's' if teachers|length != 1 else '' }})</strong>
        <span class="muted" style="font-size:13.5px">The full Registered &amp; Manually Added Teachers Table (with Category/Group filters, inline permissions editor, and Excel CSV download) is located on the main Admin Dashboard.</span>
      </div>
      <a class="btn btn-yellow" href="{{ url_for('admin') }}#admin-teachers-directory" style="color:#28104f">Open Teachers Table in Main Dashboard →</a>
    </section>
    """, t_cfg=t_cfg, teachers=teachers, all_cats=all_cats, available_group_labels=available_group_labels,
       active_chat_teacher=active_chat_teacher, teacher_chat_history=teacher_chat_history, csrf_token_value=get_csrf_token())
    return page("Manage Teachers & Permissions", content)


@app.route("/certificates/download-pdf/<int:cert_id>")
def download_certificate_pdf(cert_id):
    """Direct PDF download endpoint for students and admin so clicking Download saves the Signed Scanned Certificate (if uploaded) or a print-ready A4 Landscape PDF."""
    import io
    from flask import send_file
    with get_db() as conn:
        row = conn.execute("SELECT * FROM certificate_requests WHERE id=?", (cert_id,)).fetchone()
    if not row:
        abort(404)
    rel_target = ""
    if "signed_certificate_path" in row.keys() and (row["signed_certificate_path"] or "").strip():
        rel_target = row["signed_certificate_path"].strip()
    elif (row["certificate_image_path"] or "").strip():
        rel_target = row["certificate_image_path"].strip()
    if not rel_target:
        abort(404)
    img_full_path = os.path.join(BASE_DIR, "static", rel_target)
    if not os.path.isfile(img_full_path):
        abort(404)

    serial_clean = re.sub(r"[^a-zA-Z0-9_-]", "", str(row["serial_number"] or row["verification_code"] or row["id"]))
    name_clean = re.sub(r"[^a-zA-Z0-9_-]", "_", str(row["student_english_name"] or "Student").strip())

    if img_full_path.lower().endswith(".pdf"):
        return send_file(
            img_full_path,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f"ELI_Signed_Certificate_n{serial_clean}_{name_clean}.pdf",
        )

    # Convert PNG to a print-ready PDF using Pillow (or pure-Python JPEG-in-PDF fallback if Pillow is not installed)
    pdf_buf = io.BytesIO()
    try:
        from PIL import Image
        im = Image.open(img_full_path).convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[3])
        bg.save(pdf_buf, format="PDF", resolution=150.0)
        pdf_buf.seek(0)
    except Exception:
        # Fallback if Pillow is unavailable: serve the saved .pdf if generated alongside the .png
        alt_pdf_path = os.path.splitext(img_full_path)[0] + ".pdf"
        if os.path.isfile(alt_pdf_path):
            return send_file(
                alt_pdf_path,
                mimetype="application/pdf",
                as_attachment=True,
                download_name=f"ELI_Certificate_n{serial_clean}_{name_clean}.pdf",
            )
        return send_file(
            img_full_path,
            mimetype="image/png",
            as_attachment=True,
            download_name=f"ELI_Certificate_n{serial_clean}_{name_clean}.png",
        )

    return send_file(
        pdf_buf,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"ELI_Certificate_n{serial_clean}_{name_clean}.pdf",
    )


def _build_semantic_rc_number(category="Kids", course_type="In-Class", level="A1", serial_str="01", year_str=None):
    """Build a meaningful, structured ELI Institute Certificate Registration Code:
    Format: 07 / <FormatCode> <LevelNum><SerialPadded> <CatCode> <YY>
      - 07       : Wilaya of Biskra (07)
      - Format   : 01 = In-Class (Campus), 02 = Live Online, 03 = Self-Paced Online
      - LevelNum : 0=A0, 1=A1, 2=A2, 3=B1, 4=B2, 5=C1 + 5-digit padded serial (e.g. 100001)
      - CatCode  : A = Adults (15+), T = Teens (10-14), K = Kids (5-9), E = ELI General
      - YY       : 2-digit Year (e.g. 26 for 2026)
    """
    fmt_low = (course_type or "").strip().lower()
    fmt_code = "02" if "live" in fmt_low else ("03" if "online" in fmt_low else "01")
    cat_low = (category or "").strip().lower()
    if "adult" in cat_low:
        cat_code = "A"
    elif "teen" in cat_low:
        cat_code = "T"
    elif "kid" in cat_low:
        cat_code = "K"
    else:
        cat_code = "E"
    lvl_up = (level or "A1").strip().upper()
    lvl_map = {"A0": "0", "A1": "1", "A2": "2", "B1": "3", "B2": "4", "C1": "5"}
    lvl_digit = next((v for k, v in lvl_map.items() if k in lvl_up), "1")
    digits_only = re.sub(r"\D+", "", str(serial_str or "1")) or "1"
    seq_num = int(digits_only)
    yy = (year_str or datetime.now().strftime("%y"))[-2:]
    return f"07 / {fmt_code} {lvl_digit}{seq_num:05d} {cat_code} {yy}"


@app.route("/admin/certificates", methods=["GET", "POST"])
@admin_required
def admin_certificates():
    """Official ELI INSTITUTE — CERTIFICATE OF ACHIEVEMENT Studio & 10,000+ Certificates Registry:
    - Uses the exact original ELI Institute certificate design (logo, Islamic corners, purple ornamental divider,
      MOHAMED RAMI DAHNOUN - HEADMASTER, RC : 07 / 00 1266644 A 22, and purple/gold corner ribbons) with ZERO QR code.
    - Allows editing the Student Name, Serial Number (n: 01, 02...), Level & Course line, and Date, or auto-filling from any registered student.
    - Saves every issued/created certificate with its Serial Number and all student registration details into a searchable, editable 10,000+ Certificates Registry table below.
    """
    import base64
    from .cert_template_asset import ELI_OFFICIAL_CERT_BG_B64

    cert_dir = os.path.join(BASE_DIR, "static", "certificates")
    os.makedirs(cert_dir, exist_ok=True)
    clean_tpl_file = os.path.join(cert_dir, "eli_official_template_clean.png")
    if not os.path.isfile(clean_tpl_file):
        try:
            with open(clean_tpl_file, "wb") as f_bg:
                f_bg.write(base64.b64decode(ELI_OFFICIAL_CERT_BG_B64))
        except Exception:
            pass

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    all_cats = get_all_categories()

    if request.method == "POST":
        action = request.form.get("action", "save_certificate")
        with get_db() as conn:
            if action == "delete_certificate":
                del_id = request.form.get("cert_id", type=int)
                if del_id:
                    row_old = conn.execute("SELECT certificate_image_path, signed_certificate_path FROM certificate_requests WHERE id=?", (del_id,)).fetchone()
                    if row_old:
                        if row_old["certificate_image_path"]:
                            delete_local_static_file(row_old["certificate_image_path"])
                        if "signed_certificate_path" in row_old.keys() and row_old["signed_certificate_path"]:
                            delete_local_static_file(row_old["signed_certificate_path"])
                    conn.execute("DELETE FROM certificate_requests WHERE id=?", (del_id,))
                    conn.commit()
                    flash("Certificate record removed from the registry.", "info")
                return redirect(url_for("admin_certificates") + "#certificates-registry-section")

            elif action == "upload_signed_row":
                row_cert_id = request.form.get("cert_id", type=int) or 0
                signed_file = request.files.get("signed_certificate_file")
                if not row_cert_id or not signed_file or not signed_file.filename:
                    flash("Please choose your scanned signed certificate file (PDF, PNG, JPG, or WEBP) first.", "error")
                    return redirect(url_for("admin_certificates") + "#certificates-registry-section")
                ext = os.path.splitext(secure_filename(signed_file.filename))[1].lower()
                if ext not in {".pdf", ".png", ".jpg", ".jpeg", ".webp"}:
                    flash("Supported scanned certificate formats: PDF, PNG, JPG, or WEBP.", "error")
                    return redirect(url_for("admin_certificates") + "#certificates-registry-section")
                c_row = conn.execute("SELECT * FROM certificate_requests WHERE id=?", (row_cert_id,)).fetchone()
                if not c_row:
                    abort(404)
                c_dict = dict(c_row)
                sn_clean = re.sub(r"[^a-zA-Z0-9_-]", "", str(c_dict.get("serial_number") or c_dict.get("verification_code") or row_cert_id))
                signed_fname = f"signed_cert_{sn_clean}_{uuid.uuid4().hex[:8]}{ext}"
                signed_file.save(os.path.join(cert_dir, signed_fname))
                signed_rel_path = f"certificates/{signed_fname}"
                if c_dict.get("signed_certificate_path"):
                    delete_local_static_file(c_dict["signed_certificate_path"])
                conn.execute(
                    "UPDATE certificate_requests SET signed_certificate_path=?, status='issued', issued_at=? WHERE id=?",
                    (signed_rel_path, now_str, row_cert_id),
                )
                conn.execute(
                    "UPDATE admin_notifications SET is_read=1 WHERE source_table='certificate_request' AND record_id=?",
                    (row_cert_id,),
                )
                st_name = c_dict.get("student_english_name") or "Student"
                st_email = (c_dict.get("student_email") or "").strip()
                st_level = c_dict.get("level") or ""
                st_course = c_dict.get("course_title") or "English Program"
                online_reg_id = c_dict.get("online_reg_id") or 0
                booking_id = c_dict.get("booking_id") or 0
                student_account_id = c_dict.get("student_account_id") or 0
                signed_direct_url = f"{request.host_url.rstrip('/')}{url_for('static', filename=signed_rel_path)}"
                signed_pdf_url = f"{request.host_url.rstrip('/')}{url_for('download_certificate_pdf', cert_id=row_cert_id)}"

                if online_reg_id or booking_id:
                    conn.execute(
                        """INSERT INTO student_messages
                           (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                           VALUES (?, ?, ?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                        (
                            booking_id,
                            online_reg_id,
                            student_account_id,
                            f"✍️🎓 Congratulations {st_name}! Your official SIGNED & STAMPED ELI Certificate (n: {sn_clean} · Level {st_level}) is ready!\n📄 Download Official Signed Certificate: {signed_pdf_url}",
                            now_str,
                        ),
                    )
                conn.commit()

                if st_email and "@" in st_email:
                    cert_email_html = build_eli_unified_email_html(
                        subject=f"✍️🎓 Your Official Signed ELI Certificate (n: {sn_clean}) — Level {st_level}",
                        badge_text=f"✍️🎓 OFFICIAL SIGNED & STAMPED CERTIFICATE (n: {sn_clean})",
                        headline=f"Congratulations, {st_name}!",
                        body_html_or_text=(
                            f"<p style='margin:0 0 12px'>We are proud to present your official <strong>Signed &amp; Stamped ELI Institute Certificate of Achievement</strong> "
                            f"for holding an <strong>{html_escape(st_level)}</strong> Level in <strong>{html_escape(st_course)}</strong> at ELI Institute Biskra.</p>"
                            f"<p style='margin:0'>Click the button below to download your official signed certificate:</p>"
                        ),
                        theme="celebration",
                        cta_label="📄 Download Official Signed Certificate ↓",
                        cta_url=signed_pdf_url,
                        secondary_cta_label="🔗 Open Direct File ↗",
                        secondary_cta_url=signed_direct_url,
                        use_cid_logo=True,
                    )
                    send_eli_email(
                        to_email=st_email,
                        subject=f"✍️🎓 Your Official Signed ELI Certificate (n: {sn_clean}) — Level {st_level}",
                        html_body=cert_email_html,
                        theme="celebration",
                    )
                    flash(f"✍️🎓 Signed Scanned Certificate (n: {sn_clean}) for {st_name} saved and sent to {st_email}!", "success")
                else:
                    flash(f"✍️✓ Signed Scanned Certificate (n: {sn_clean}) for {st_name} saved to Registry & Student Chat!", "success")
                return redirect(url_for("admin_certificates", edit_id=row_cert_id) + "#certificates-registry-section")

            elif action in {"save_certificate", "send_certificate", "send_signed_certificate"}:
                cert_id = request.form.get("cert_id", type=int) or 0
                serial_number = (request.form.get("serial_number") or "").strip()[:40] or "01"
                rc_number = (request.form.get("rc_number") or "").strip()[:80]
                if not rc_number:
                    rc_number = f"07 / 00 1266644 A 22 - {serial_number}"
                # Ensure each certificate has a unique RC number
                dup_rc = conn.execute(
                    "SELECT id, student_english_name FROM certificate_requests WHERE LOWER(TRIM(rc_number)) = LOWER(?) AND id != ?",
                    (rc_number, cert_id),
                ).fetchone()
                if dup_rc:
                    flash(f"RC Number '{rc_number}' is already used on certificate #{dup_rc['id']} ({dup_rc['student_english_name']}). Please use a unique RC number for each certificate.", "error")
                    return redirect(url_for("admin_certificates", edit_id=cert_id or None))
                student_name = (request.form.get("student_name") or "").strip()[:120] or "Harper Russo"
                student_phone = (request.form.get("student_phone") or "").strip()[:40]
                student_email = (request.form.get("student_email") or "").strip()[:160]
                category = (request.form.get("category") or "Kids").strip()[:60]
                course_type = (request.form.get("course_type") or "In-Class").strip()[:60]
                group_label = (request.form.get("group_label") or "").strip()[:120]
                level = (request.form.get("level") or "").strip()[:60] or "A1 (Kids 1)"
                course_title = (request.form.get("course_title") or "").strip()[:160] or "ENGLISH FOR CONVERSATIONAL PURPOSES."
                issue_date = (request.form.get("issue_date") or "").strip()[:40] or datetime.now().strftime("%d / %m / %Y")
                notes = (request.form.get("notes") or "").strip()[:500]
                source_table = (request.form.get("source_table") or "").strip()
                record_id = request.form.get("record_id", type=int) or 0
                data_url = request.form.get("certificate_data_url") or ""

                saved_rel_path = ""
                if data_url.startswith("data:image/png;base64,"):
                    raw_b64 = data_url.split(",", 1)[1]
                    img_bytes = base64.b64decode(raw_b64)
                    fname = f"issued_cert_{serial_number.replace('/', '_')}_{uuid.uuid4().hex[:8]}.png"
                    with open(os.path.join(cert_dir, fname), "wb") as f_out:
                        f_out.write(img_bytes)
                    saved_rel_path = f"certificates/{fname}"

                signed_rel_path = ""
                signed_up = request.files.get("signed_certificate_file")
                if signed_up and signed_up.filename:
                    s_ext = os.path.splitext(secure_filename(signed_up.filename))[1].lower()
                    if s_ext not in {".pdf", ".png", ".jpg", ".jpeg", ".webp"}:
                        flash("Supported scanned signed certificate formats: PDF, PNG, JPG, or WEBP.", "error")
                        return redirect(url_for("admin_certificates", edit_id=cert_id or None))
                    s_fname = f"signed_cert_{serial_number.replace('/', '_')}_{uuid.uuid4().hex[:8]}{s_ext}"
                    signed_up.save(os.path.join(cert_dir, s_fname))
                    signed_rel_path = f"certificates/{s_fname}"

                if action == "send_signed_certificate" and not signed_rel_path:
                    existing_chk = conn.execute("SELECT signed_certificate_path FROM certificate_requests WHERE id=?", (cert_id,)).fetchone() if cert_id else None
                    if not existing_chk or not (existing_chk["signed_certificate_path"] or "").strip():
                        flash("Please upload the scanned signed certificate file (PDF, PNG, or JPG) first before clicking 'Send Signed Certificate'.", "error")
                        return redirect(url_for("admin_certificates", edit_id=cert_id or None))

                booking_id = record_id if source_table == "booking" else 0
                online_reg_id = record_id if source_table == "online_reg" else 0
                student_account_id = 0

                if cert_id:
                    existing_c = conn.execute("SELECT * FROM certificate_requests WHERE id=?", (cert_id,)).fetchone()
                    if existing_c:
                        student_account_id = existing_c["student_account_id"] or 0
                        booking_id = existing_c["booking_id"] or booking_id
                        online_reg_id = existing_c["online_reg_id"] or online_reg_id
                        if saved_rel_path and existing_c["certificate_image_path"] and existing_c["certificate_image_path"] != saved_rel_path:
                            delete_local_static_file(existing_c["certificate_image_path"])
                        final_img_path = saved_rel_path or existing_c["certificate_image_path"] or ""
                        prev_signed = existing_c["signed_certificate_path"] if "signed_certificate_path" in existing_c.keys() else ""
                        if signed_rel_path and prev_signed and prev_signed != signed_rel_path:
                            delete_local_static_file(prev_signed)
                        final_signed_path = signed_rel_path or prev_signed or ""
                        conn.execute(
                            """UPDATE certificate_requests
                               SET serial_number=?, verification_code=?, rc_number=?, student_english_name=?, student_phone=?,
                                   student_email=?, category=?, course_type=?, group_label=?, level=?,
                                   course_title=?, issue_date=?, notes=?, status='issued',
                                   certificate_image_path=?, signed_certificate_path=?, issued_at=?
                               WHERE id=?""",
                            (
                                serial_number, serial_number, rc_number, student_name, student_phone,
                                student_email, category, course_type, group_label, level,
                                course_title, issue_date, notes, final_img_path, final_signed_path, now_str, cert_id,
                            ),
                        )
                        conn.execute(
                            "UPDATE admin_notifications SET is_read=1 WHERE source_table='certificate_request' AND record_id=?",
                            (cert_id,),
                        )
                else:
                    final_img_path = saved_rel_path
                    final_signed_path = signed_rel_path
                    # Resolve student_account_id automatically if booking_id or online_reg_id is provided
                    if not student_account_id and booking_id:
                        b_acc = conn.execute("SELECT student_account_id FROM course_bookings WHERE id=?", (booking_id,)).fetchone()
                        if b_acc and b_acc["student_account_id"]:
                            student_account_id = int(b_acc["student_account_id"])
                    elif not student_account_id and online_reg_id:
                        o_acc = conn.execute("SELECT student_account_id FROM online_course_registrations WHERE id=?", (online_reg_id,)).fetchone()
                        if o_acc and o_acc["student_account_id"]:
                            student_account_id = int(o_acc["student_account_id"])
                    cur = conn.execute(
                        """INSERT INTO certificate_requests
                           (student_account_id, course_id, booking_id, online_reg_id,
                            serial_number, verification_code, rc_number, student_english_name, student_phone,
                            student_email, category, course_type, group_label, level,
                            course_title, issue_date, notes, status, certificate_image_path,
                            signed_certificate_path, created_at, issued_at)
                           VALUES (?, 0, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'issued', ?, ?, ?, ?)""",
                        (
                            student_account_id, booking_id, online_reg_id,
                            serial_number, serial_number, rc_number, student_name, student_phone,
                            student_email, category, course_type, group_label, level,
                            course_title, issue_date, notes, final_img_path, final_signed_path, now_str, now_str,
                        ),
                    )
                    cert_id = cur.lastrowid

                is_signed_send = (action == "send_signed_certificate")
                active_rel_for_send = final_signed_path if (is_signed_send and final_signed_path) else final_img_path
                cert_public_url = f"{request.host_url.rstrip('/')}{url_for('static', filename=active_rel_for_send)}" if active_rel_for_send else ""
                cert_pdf_url = f"{request.host_url.rstrip('/')}{url_for('download_certificate_pdf', cert_id=cert_id)}" if cert_id else cert_public_url

                if action in {"send_certificate", "send_signed_certificate"} and (online_reg_id or booking_id):
                    chat_msg_txt = (
                        f"✍️🎓 Congratulations {student_name}! Your official SIGNED & STAMPED ELI Certificate (n: {serial_number} · Level {level}) is ready!\n📄 Download Signed Certificate: {cert_pdf_url}"
                        if is_signed_send else
                        f"🎓 Congratulations {student_name}! Your official ELI Certificate (n: {serial_number} · Level {level}) is ready!\n📄 Download Printable PDF Certificate: {cert_pdf_url}\n🖼️ View/Download Image (PNG): {cert_public_url}"
                    )
                    conn.execute(
                        """INSERT INTO student_messages
                           (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                           VALUES (?, ?, ?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                        (
                            booking_id,
                            online_reg_id,
                            student_account_id,
                            chat_msg_txt,
                            now_str,
                        ),
                    )
                conn.commit()

                if action in {"send_certificate", "send_signed_certificate"} and student_email and "@" in student_email:
                    if is_signed_send:
                        cert_email_html = build_eli_unified_email_html(
                            subject=f"✍️🎓 Your Official Signed ELI Institute Certificate (n: {serial_number}) — Level {level}",
                            badge_text=f"✍️🎓 OFFICIAL SIGNED & STAMPED CERTIFICATE (n: {serial_number})",
                            headline=f"Congratulations, {student_name}!",
                            body_html_or_text=(
                                f"<p style='margin:0 0 12px'>We are proud to present your official <strong>Signed &amp; Stamped ELI Institute Certificate of Achievement</strong> "
                                f"for holding an <strong>{html_escape(level)}</strong> Level in <strong>{html_escape(course_title)}</strong> at ELI Institute Biskra.</p>"
                                f"<p style='margin:0'>Click the button below to download your official signed certificate:</p>"
                            ),
                            theme="celebration",
                            cta_label="📄 Download Official Signed Certificate ↓",
                            cta_url=cert_pdf_url,
                            secondary_cta_label="🔗 View / Download File ↗",
                            secondary_cta_url=cert_public_url,
                            use_cid_logo=True,
                        )
                        send_eli_email(
                            to_email=student_email,
                            subject=f"✍️🎓 Your Official Signed ELI Certificate (n: {serial_number}) — Level {level}",
                            html_body=cert_email_html,
                            theme="celebration",
                        )
                        flash(f"✍️🎓 Signed Scanned Certificate (n: {serial_number}) for {student_name} saved and sent to {student_email}!", "success")
                    else:
                        cert_email_html = build_eli_unified_email_html(
                            subject=f"🎓 Your Official ELI Institute Certificate (n: {serial_number}) — Level {level}",
                            badge_text=f"🎓 OFFICIAL ELI CERTIFICATE OF ACHIEVEMENT (n: {serial_number})",
                            headline=f"Congratulations, {student_name}!",
                            body_html_or_text=(
                                f"<p style='margin:0 0 12px'>We are proud to present your official <strong>ELI Institute Certificate of Achievement</strong> "
                                f"for holding an <strong>{html_escape(level)}</strong> Level in <strong>{html_escape(course_title)}</strong> at ELI Institute Biskra.</p>"
                                f"<p style='margin:0'>Click the button below to download your print-ready <strong>PDF Certificate</strong> (or high-resolution PNG image):</p>"
                            ),
                            theme="celebration",
                            cta_label="📄 Download Certificate as PDF (Ready to Print) ↓",
                            cta_url=cert_pdf_url,
                            secondary_cta_label="🖼️ Download Image (PNG) ↓",
                            secondary_cta_url=cert_public_url,
                            use_cid_logo=True,
                        )
                        send_eli_email(
                            to_email=student_email,
                            subject=f"🎓 Your Official ELI Institute Certificate (n: {serial_number}) — Level {level} (PDF & PNG)",
                            html_body=cert_email_html,
                            theme="celebration",
                        )
                        flash(f"🎓 Digital Certificate (without physical signature) (n: {serial_number}) for {student_name} sent to {student_email}!", "success")
                elif action in {"send_certificate", "send_signed_certificate"}:
                    flash(f"✓ Certificate (n: {serial_number}) for {student_name} saved to Registry & Student Chat (no email address entered).", "success")
                else:
                    flash(f"✓ Certificate (n: {serial_number}) for {student_name} saved to the Certificates Registry Table!", "success")

                return redirect(url_for("admin_certificates", edit_id=cert_id) + "#certificates-registry-section")

    edit_id = request.args.get("edit_id", type=int) or request.args.get("req_id", type=int) or 0
    source_table = (request.args.get("source_table") or "").strip()
    record_id = request.args.get("record_id", type=int) or 0

    with get_db() as conn:
        # Load up to 10,000+ certificates in the registry table
        all_certificates = [
            dict(r)
            for r in conn.execute(
                """SELECT * FROM certificate_requests
                   ORDER BY id DESC
                   LIMIT 15000"""
            ).fetchall()
        ]

        # Compute next auto serial number (01, 02, 03...)
        max_serial_num = 0
        for c_row in all_certificates:
            sn_raw = str(c_row.get("serial_number") or c_row.get("verification_code") or "").strip()
            m_num = re.search(r"(\d+)$", sn_raw)
            if m_num:
                val = int(m_num.group(1))
                if val < 900000 and val > max_serial_num:
                    max_serial_num = val
        next_serial_str = f"{max_serial_num + 1:02d}"
        used_rcs = {(c_row.get("rc_number") or "").strip().lower() for c_row in all_certificates if (c_row.get("rc_number") or "").strip()}
        rc_seq = max_serial_num + 1
        next_rc_str = _build_semantic_rc_number("Kids", "In-Class", "A1", f"{rc_seq:02d}")
        while next_rc_str.lower() in used_rcs:
            rc_seq += 1
            next_rc_str = _build_semantic_rc_number("Kids", "In-Class", "A1", f"{rc_seq:02d}")

        # Load all registered students so Admin can pick any student with 1 click to auto-fill their registration info
        registered_students_picker = [
            dict(r)
            for r in conn.execute(
                """SELECT 'booking' AS src_table, b.id AS rec_id, b.full_name, b.phone,
                          COALESCE(NULLIF(TRIM(b.email), ''), COALESCE(a.contact_email, '')) AS email,
                          s.category, s.course_type, s.level,
                          'Group ' || printf('%02d', COALESCE(s.group_number, 1)) || ' — ' || s.schedule_label AS grp_label,
                          COALESCE(NULLIF(TRIM(s.course_title), ''), 'ENGLISH FOR CONVERSATIONAL PURPOSES.') AS course_title
                   FROM course_bookings b
                   JOIN course_schedules s ON s.id = b.schedule_id
                   LEFT JOIN student_accounts a ON a.id = b.student_account_id
                   UNION ALL
                   SELECT 'online_reg' AS src_table, r.id AS rec_id, a.full_name, a.phone,
                          COALESCE(NULLIF(TRIM(r.contact_email), ''), COALESCE(a.contact_email, '')) AS email,
                          r.category, 'Online' AS course_type, r.level,
                          'Self-Paced Online' AS grp_label,
                          c.title AS course_title
                   FROM online_course_registrations r
                   JOIN student_accounts a ON a.id = r.student_account_id
                   JOIN managed_courses c ON c.id = r.course_id
                   ORDER BY rec_id DESC
                   LIMIT 10000"""
            ).fetchall()
        ]

        prefill = {
            "cert_id": 0,
            "serial_number": next_serial_str,
            "rc_number": next_rc_str,
            "student_name": "Harper Russo",
            "student_phone": "",
            "student_email": "",
            "category": "Kids",
            "course_type": "In-Class",
            "group_label": "Group 01",
            "level": "A1 (Kids 1)",
            "course_title": "ENGLISH FOR CONVERSATIONAL PURPOSES.",
            "issue_date": datetime.now().strftime("%d / %m / %Y"),
            "notes": "",
            "signed_certificate_path": "",
            "source_table": source_table,
            "record_id": record_id,
        }

        if edit_id:
            r_row = conn.execute("SELECT * FROM certificate_requests WHERE id=?", (edit_id,)).fetchone()
            if r_row:
                r_dict = dict(r_row)
                prefill["cert_id"] = r_dict["id"]
                prefill["serial_number"] = r_dict.get("serial_number") or r_dict.get("verification_code") or next_serial_str
                prefill["rc_number"] = r_dict.get("rc_number") or next_rc_str
                prefill["student_name"] = r_dict.get("student_english_name") or "Harper Russo"
                prefill["student_phone"] = r_dict.get("student_phone") or ""
                prefill["student_email"] = r_dict.get("student_email") or ""
                prefill["category"] = r_dict.get("category") or "Adults"
                prefill["course_type"] = r_dict.get("course_type") or "In-Class"
                prefill["group_label"] = r_dict.get("group_label") or ""
                prefill["level"] = r_dict.get("level") or "A1 (Kids 1)"
                prefill["course_title"] = r_dict.get("course_title") or "ENGLISH FOR CONVERSATIONAL PURPOSES."
                prefill["issue_date"] = r_dict.get("issue_date") or (r_dict.get("issued_at") or r_dict.get("created_at") or "")[:10] or datetime.now().strftime("%d / %m / %Y")
                prefill["notes"] = r_dict.get("notes") or ""
                prefill["signed_certificate_path"] = r_dict.get("signed_certificate_path") or ""
                prefill["source_table"] = "online_reg" if r_dict.get("online_reg_id") else ("booking" if r_dict.get("booking_id") else "")
                prefill["record_id"] = r_dict.get("online_reg_id") or r_dict.get("booking_id") or 0
        elif source_table == "booking" and record_id:
            b_row = conn.execute(
                """SELECT b.full_name, b.phone, b.email, a.contact_email, s.category, s.course_type,
                          s.group_number, s.course_title, s.schedule_label, s.level
                   FROM course_bookings b
                   JOIN course_schedules s ON s.id = b.schedule_id
                   LEFT JOIN student_accounts a ON a.id = b.student_account_id
                   WHERE b.id=?""",
                (record_id,),
            ).fetchone()
            if b_row:
                cat_disp = all_cats.get((b_row["category"] or "").lower(), {}).get("name", (b_row["category"] or "Adults").title())
                prefill["student_name"] = b_row["full_name"]
                prefill["student_phone"] = b_row["phone"] or ""
                prefill["student_email"] = b_row["email"] or b_row["contact_email"] or ""
                prefill["category"] = cat_disp
                prefill["course_type"] = "Live" if str(b_row["course_type"] or "").lower() == "live" else "In-Class"
                prefill["group_label"] = f"Group {int(b_row['group_number'] or 1):02d} — {b_row['schedule_label']}"
                prefill["level"] = f"{b_row['level']} ({cat_disp} 1)" if b_row["level"] else "A1"
                prefill["course_title"] = "ENGLISH FOR CONVERSATIONAL PURPOSES."
                cand_rc = _build_semantic_rc_number(prefill["category"], prefill["course_type"], prefill["level"], prefill["serial_number"])
                r_try = int(prefill["serial_number"]) if prefill["serial_number"].isdigit() else rc_seq
                while cand_rc.lower() in used_rcs:
                    r_try += 1
                    cand_rc = _build_semantic_rc_number(prefill["category"], prefill["course_type"], prefill["level"], f"{r_try:02d}")
                prefill["rc_number"] = cand_rc
        elif source_table == "online_reg" and record_id:
            o_row = conn.execute(
                """SELECT a.full_name, a.phone, r.contact_email, a.contact_email AS acct_email,
                          r.category, c.title, r.level
                   FROM online_course_registrations r
                   JOIN student_accounts a ON a.id = r.student_account_id
                   JOIN managed_courses c ON c.id = r.course_id
                   WHERE r.id=?""",
                (record_id,),
            ).fetchone()
            if o_row:
                cat_disp = all_cats.get((o_row["category"] or "").lower(), {}).get("name", (o_row["category"] or "Adults").title())
                prefill["student_name"] = o_row["full_name"]
                prefill["student_phone"] = o_row["phone"] or ""
                prefill["student_email"] = o_row["contact_email"] or o_row["acct_email"] or ""
                prefill["category"] = cat_disp
                prefill["course_type"] = "Online"
                prefill["group_label"] = "Self-Paced Online"
                prefill["level"] = f"{o_row['level']} ({cat_disp})" if o_row["level"] else "A1"
                prefill["course_title"] = "ENGLISH FOR CONVERSATIONAL PURPOSES."
                cand_rc = _build_semantic_rc_number(prefill["category"], prefill["course_type"], prefill["level"], prefill["serial_number"])
                r_try = int(prefill["serial_number"]) if prefill["serial_number"].isdigit() else rc_seq
                while cand_rc.lower() in used_rcs:
                    r_try += 1
                    cand_rc = _build_semantic_rc_number(prefill["category"], prefill["course_type"], prefill["level"], f"{r_try:02d}")
                prefill["rc_number"] = cand_rc

    content = render_template_string(r"""
    <link href="https://fonts.googleapis.com/css2?family=Great+Vibes&family=Montserrat:ital,wght@0,400;0,500;0,600;0,700;1,400&display=swap" rel="stylesheet">
    <style>
      .cert-studio-grid {
        display: grid;
        grid-template-columns: minmax(360px, 0.92fr) minmax(0, 1.38fr);
        gap: 24px;
        margin-top: 22px;
        align-items: start;
      }
      .cert-canvas-stage {
        position: relative;
        background: #20103a;
        padding: 14px;
        border-radius: 20px;
        box-shadow: inset 0 4px 20px rgba(0,0,0,.4);
      }
      #eli-certificate-canvas {
        width: 100%;
        height: auto;
        border-radius: 10px;
        display: block;
        background: #ffffff;
        box-shadow: 0 12px 32px rgba(0,0,0,.28);
      }
      @media (max-width: 980px) {
        .cert-studio-grid { grid-template-columns: 1fr; }
      }
    </style>

    <section class="hero">
      <div class="kicker">🎓 Admin · Official ELI Institute Certificate Maker &amp; 10,000+ Registry</div>
      <h1>ELI Certificate of Achievement Studio</h1>
      <p>100% identical to your official ELI Institute certificate template (with the original ELI logo, golden frame, Islamic corners, <em>MOHAMED RAMI DAHNOUN — HEADMASTER</em>, and <em>RC : 07 / 00 1266644 A 22</em>). Edit the <strong>Student Name</strong>, <strong>Serial Number (n: 01)</strong>, <strong>Level &amp; Course</strong>, and <strong>Date</strong>, and save or edit up to <strong>10,000+ certificates</strong> in the registry table below.</p>
      <div class="actions" style="display:flex;gap:10px;flex-wrap:wrap">
        <a class="btn btn-yellow" href="#certificates-registry-section" style="color:#28104f">📋 View Saved Certificates Registry ({{ all_certificates|length }}) ↓</a>
        {% if prefill.cert_id %}
          <a class="btn btn-purple" href="{{ url_for('admin_certificates') }}">➕ Create New Certificate (Next Serial n: {{ next_serial_str }})</a>
        {% endif %}
        <a class="btn" style="background:rgba(255,255,255,.16);color:#fff;border:1px solid rgba(255,255,255,.32)" href="{{ url_for('admin_homepage') }}">← Back to Site Manager</a>
      </div>
    </section>

    <div class="cert-studio-grid" id="certificate-studio-editor">
      <!-- LEFT COLUMN: AUTO-FILL STUDENT PICKER & CERTIFICATE FIELDS -->
      <section class="card" style="margin:0;border:2px solid #e5d8f4">
        <div class="kicker" style="margin-bottom:4px">
          {% if prefill.cert_id %}✏️ EDITING SAVED CERTIFICATE (ID #{{ prefill.cert_id }} · n: {{ prefill.serial_number }}){% else %}✨ CREATE NEW CERTIFICATE (NEXT SERIAL n: {{ prefill.serial_number }}){% endif %}
        </div>
        <h2 style="margin:0 0 12px;color:#28104f;font-size:21px">Certificate &amp; Student Information</h2>

        <!-- 1-Click Auto-Fill from Any Registered Student -->
        <div style="padding:13px 15px;border-radius:14px;background:linear-gradient(135deg,#faf5ff 0%,#fffdf2 100%);border:1.5px solid #d8c4f2;margin-bottom:16px">
          <label style="font-size:12px;font-weight:900;color:#47257A;text-transform:uppercase;margin-bottom:6px;display:block">🔍 Quick Auto-Fill from Registered Students (Optional):</label>
          <select id="student-autofill-picker" style="min-height:38px;padding:6px 10px;font-size:13px;border-radius:10px;border:1px solid #cbb6e8;width:100%;background:#fff;font-weight:750;color:#28104f">
            <option value="">— Select a registered student to auto-fill their details —</option>
            {% for st in registered_students_picker %}
              <option value="{{ st.rec_id }}"
                      data-src="{{ st.src_table }}"
                      data-rec="{{ st.rec_id }}"
                      data-name="{{ st.full_name }}"
                      data-phone="{{ st.phone or '' }}"
                      data-email="{{ st.email or '' }}"
                      data-cat="{{ all_cats[st.category|lower].name if (st.category|lower) in all_cats else (st.category|title) }}"
                      data-type="{{ 'Live' if st.course_type|lower == 'live' else ('Online' if st.course_type|lower == 'online' else 'In-Class') }}"
                      data-grp="{{ st.grp_label }}"
                      data-lvl="{{ st.level|level_label(st.category) }} ({{ all_cats[st.category|lower].name if (st.category|lower) in all_cats else (st.category|title) }} 1)">
                {{ st.full_name }} — [{{ st.course_type|title }} · {{ st.category|title }} · Level {{ st.level|level_label(st.category) }} · {{ st.grp_label }}] ({{ st.phone }})
              </option>
            {% endfor %}
          </select>
        </div>

        <form method="post" enctype="multipart/form-data" id="cert-main-form">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="action" id="cert-form-action" value="save_certificate">
          <input type="hidden" name="cert_id" value="{{ prefill.cert_id }}">
          <input type="hidden" name="source_table" id="c-source-table" value="{{ prefill.source_table }}">
          <input type="hidden" name="record_id" id="c-record-id" value="{{ prefill.record_id }}">
          <input type="hidden" name="certificate_data_url" id="c-data-url">

          <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:12px">
            <div class="field" style="margin:0">
              <label style="color:#47257A;font-weight:850">🔢 Serial Number (n: ...) *</label>
              <input type="text" id="c-serial" name="serial_number" required maxlength="40" value="{{ prefill.serial_number }}" placeholder="e.g. 01" style="font-weight:900;color:#28104f;background:#fffdf2;border:1.5px solid #ffce00">
              <small class="muted" style="font-size:11px">Printed on the right as <code>n: {{ prefill.serial_number }}</code></small>
            </div>

            <div class="field" style="margin:0">
              <label style="color:#47257A;font-weight:850">📅 Issue Date *</label>
              <input type="text" id="c-date" name="issue_date" required maxlength="40" value="{{ prefill.issue_date }}" placeholder="e.g. 13 / 01 / 2026" style="font-weight:800;color:#28104f">
              <small class="muted" style="font-size:11px">Printed above <code>Date</code> on the bottom right</small>
            </div>

            <div class="field" style="grid-column:1/-1;margin:0;padding:12px 14px;border-radius:14px;background:#faf6ff;border:1.5px solid #dfd0f2">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px">
                <label style="color:#47257A;font-weight:850;margin:0">🏛️ Semantic RC Number (RC : ...) *</label>
                <button type="button" id="btn-auto-semantic-rc" class="btn" style="padding:4px 10px;min-height:28px;font-size:11px;background:#28104f;color:#ffde00;box-shadow:none" title="Generate semantic RC code from Category, Format, Level & Serial">✨ Auto-Generate Meaningful RC</button>
              </div>
              <input type="text" id="c-rc" name="rc_number" required maxlength="80" value="{{ prefill.rc_number }}" placeholder="e.g. 07 / 01 100001 A 26" style="font-weight:850;color:#28104f;background:#fffdf2;border:1.5px solid #d8c4f2">
              <small class="muted" style="display:block;margin-top:6px;font-size:11px;line-height:1.55">
                <strong>Code Meaning:</strong> <code>07</code> = Biskra · <code>01/02/03</code> = In-Class / Live / Online · <code>100001</code> = Level (0=A0..5=C1) + Serial · <code>A/T/K</code> = Adults / Teens / Kids · <code>26</code> = Year. (100% editable!)
              </small>
            </div>

            <div class="field" style="grid-column:1/-1;margin:0">
              <label style="color:#47257A;font-weight:850">👩‍🎓 Student Full Name (Golden Script on Certificate) *</label>
              <input type="text" id="c-student-name" name="student_name" required maxlength="120" value="{{ prefill.student_name }}" placeholder="e.g. Harper Russo" style="font-size:16px;font-weight:850;color:#d98200">
            </div>

            <div class="field" style="margin:0">
              <label style="color:#47257A;font-weight:850">🎓 Level Text (after "For holding an ...") *</label>
              <input type="text" id="c-level" name="level" required maxlength="60" value="{{ prefill.level }}" placeholder="e.g. A1 (Kids 1)">
            </div>

            <div class="field" style="margin:0">
              <label style="color:#47257A;font-weight:850">📘 Program Title (after "Level in ...") *</label>
              <input type="text" id="c-course-title" name="course_title" required maxlength="160" value="{{ prefill.course_title }}" placeholder="ENGLISH FOR CONVERSATIONAL PURPOSES.">
            </div>

            <div style="grid-column:1/-1;margin-top:4px;padding-top:12px;border-top:1px dashed #dfd0f2">
              <small style="display:block;font-size:11px;font-weight:900;color:#6c5882;text-transform:uppercase;margin-bottom:8px">📋 Student Registration Details (Saved with Serial Number in Registry Table):</small>
              <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:10px">
                <div class="field" style="margin:0">
                  <label style="font-size:12px">Phone Number</label>
                  <input type="text" id="c-phone" name="student_phone" maxlength="40" value="{{ prefill.student_phone }}" placeholder="06 59 72 08 21">
                </div>
                <div class="field" style="margin:0">
                  <label style="font-size:12px">Email Address (for Email delivery)</label>
                  <input type="email" id="c-email" name="student_email" maxlength="160" value="{{ prefill.student_email }}" placeholder="student@gmail.com">
                </div>
                <div class="field" style="margin:0">
                  <label style="font-size:12px">Age Category</label>
                  <input type="text" id="c-category" name="category" maxlength="60" value="{{ prefill.category }}" placeholder="Kids / Teens / Adults">
                </div>
                <div class="field" style="margin:0">
                  <label style="font-size:12px">Study Format</label>
                  <select id="c-course-type" name="course_type" style="min-height:40px;padding:6px 10px">
                    <option value="In-Class" {% if prefill.course_type == 'In-Class' %}selected{% endif %}>🏫 In-Class</option>
                    <option value="Live" {% if prefill.course_type == 'Live' %}selected{% endif %}>🎥 Live Online</option>
                    <option value="Online" {% if prefill.course_type == 'Online' %}selected{% endif %}>💻 Self-Paced Online</option>
                  </select>
                </div>
                <div class="field" style="margin:0">
                  <label style="font-size:12px">Group / Schedule</label>
                  <input type="text" id="c-group" name="group_label" maxlength="120" value="{{ prefill.group_label }}" placeholder="e.g. Group 01">
                </div>
                <div class="field" style="margin:0">
                  <label style="font-size:12px">Notes (Optional)</label>
                  <input type="text" id="c-notes" name="notes" maxlength="500" value="{{ prefill.notes }}" placeholder="Optional note">
                </div>
              </div>
            </div>
          </div>

          <!-- STEP 2: OPTIONAL UPLOAD OF SCANNED SIGNED & STAMPED CERTIFICATE (PDF / PNG / JPG) -->
          <div style="margin-top:16px;padding:15px 16px;border-radius:16px;background:linear-gradient(135deg,#f0fbf4 0%,#faf6ff 100%);border:1.5px solid #9ae6b4">
            <strong style="display:block;color:#176b3a;font-size:13.5px;margin-bottom:4px">✍️ Step 2 (Optional): Upload Scanned Signed &amp; Stamped Certificate</strong>
            <small class="muted" style="display:block;margin-bottom:8px;font-size:12px">
              1) Print the certificate from the preview on the right &rarr; 2) Sign &amp; stamp it by hand &rarr; 3) Scan it (PDF, JPG, or PNG) and attach it below to send the signed version to the student:
            </small>
            <input type="file" name="signed_certificate_file" id="c-signed-file" accept=".pdf,.png,.jpg,.jpeg,.webp,application/pdf,image/*" style="padding:8px;border:1px solid #b7e4c7;border-radius:10px;background:#fff;width:100%;font-size:12.5px">
            {% if prefill.signed_certificate_path %}
              <div style="margin-top:8px;padding:7px 10px;border-radius:9px;background:#dcfce7;color:#166534;font-size:12px;font-weight:800;display:flex;align-items:center;justify-content:space-between;gap:8px">
                <span>✓ Signed Scanned File Attached</span>
                <a href="{{ url_for('static', filename=prefill.signed_certificate_path) }}" target="_blank" style="color:#166534;text-decoration:underline">View File ↗</a>
              </div>
            {% endif %}
          </div>

          <div style="display:grid;gap:10px;margin-top:16px">
            <button type="submit" onclick="document.getElementById('cert-form-action').value='save_certificate';" class="btn btn-yellow full" style="color:#28104f;font-size:14.5px;min-height:46px">
              💾 {% if prefill.cert_id %}Update Certificate (n: {{ prefill.serial_number }}) in Registry ✓{% else %}Save Certificate &amp; Serial Number to Registry Table ✓{% endif %}
            </button>

            <button type="submit" onclick="document.getElementById('cert-form-action').value='send_signed_certificate';" class="btn full" style="background:linear-gradient(135deg,#15803d,#16a34a);color:#fff;font-size:13.5px;min-height:45px;box-shadow:0 8px 20px rgba(21,128,61,.25)">
              ✍️ Save &amp; Send Signed Scanned Certificate to Student →
            </button>

            <button type="submit" onclick="document.getElementById('cert-form-action').value='send_certificate';" class="btn btn-purple full" style="font-size:13px;min-height:42px">
              ✉️ Send Digital Certificate (Without Physical Signature) →
            </button>
          </div>
        </form>
      </section>

      <!-- RIGHT COLUMN: EXACT OFFICIAL ELI CERTIFICATE PREVIEW + DOWNLOAD & PRINT -->
      <section class="card" style="margin:0;border:2px solid #e5d8f4;position:sticky;top:90px">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:12px">
          <div>
            <div class="kicker">🖼️ OFFICIAL ELI INSTITUTE TEMPLATE (EXACT ORIGINAL)</div>
            <h2 style="margin:2px 0 0">Live Certificate Preview</h2>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            <button type="button" id="btn-download-cert-pdf" class="btn btn-yellow" style="padding:9px 15px;min-height:38px;font-size:13px;color:#28104f">📄 Download PDF (Print-Ready)</button>
            <button type="button" id="btn-download-cert-png" class="btn btn-purple" style="padding:9px 15px;min-height:38px;font-size:13px">🖼️ Download PNG</button>
            <button type="button" id="btn-print-cert" class="btn" style="padding:9px 14px;min-height:38px;font-size:13px;background:#f3ebfc;color:#47257A;border:1px solid #d8c4f2;box-shadow:none">🖨️ Print (A4)</button>
          </div>
        </div>

        <div class="cert-canvas-stage">
          <canvas id="eli-certificate-canvas" width="1564" height="1122"></canvas>
        </div>
      </section>
    </div>

    <!-- SAVED & ISSUED CERTIFICATES REGISTRY TABLE (SUPPORTS 10,000+ CERTIFICATES WITH SEARCH, EDIT, DOWNLOAD, EXCEL EXPORT & DELETE) -->
    <section class="card admin-results-card" id="certificates-registry-section" style="margin-top:28px;border:2px solid #dfd0f2">
      <div class="results-section-heading" style="flex-wrap:wrap;gap:14px">
        <div>
          <div class="kicker">🗂️ OFFICIAL SERIAL NUMBERS &amp; STUDENT CERTIFICATES ARCHIVE (10,000+ CAPACITY)</div>
          <h2>Saved &amp; Issued Certificates Registry (<span id="cert-registry-count-num">{{ all_certificates|length }}</span>)</h2>
          <p class="muted" style="margin:0">Every certificate you save or issue is archived here with its Serial Number (<code>n: 01</code>, <code>n: 02</code>...), Student Name, Phone, Email, Category, Format, Group, Level, Course, and Issue Date. Click <strong>"✏️ Edit"</strong> on any row to load it back into the studio and modify anything.</p>
        </div>
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
          <button type="button" class="btn btn-yellow" onclick="window.exportCertificatesRegistryCsv()" style="padding:9px 14px;min-height:38px;font-size:13px;color:#28104f;box-shadow:none">📥 Download Certificates Registry (Excel CSV)</button>
          <span class="results-count" id="cert-registry-count-badge">{{ all_certificates|length }} Certificate{{ 's' if all_certificates|length != 1 else '' }}</span>
        </div>
      </div>

      <!-- Instant Case-Insensitive Search & Format Filter for the 10,000+ Certificates Table -->
      <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:16px;padding:12px 16px;border-radius:14px;background:#faf6ff;border:1.5px solid #e5d8f4">
        <div style="flex:1;min-width:260px;max-width:480px;display:flex;align-items:center;gap:6px;background:#fff;padding:4px 10px;border-radius:12px;border:1.5px solid #cbb6e8">
          <span>🔍</span>
          <input type="search" id="cert-registry-search" placeholder="Search by serial (n: 01), student name, phone, level, group, or date (Majuscule/Minuscule)..." oninput="window.filterCertificatesRegistry()" style="min-height:32px;padding:4px 6px;font-size:13px;border:0;outline:none;width:100%;background:transparent">
          <button type="button" id="cert-registry-search-clear" onclick="const inp=document.getElementById('cert-registry-search'); if(inp){inp.value=''; window.filterCertificatesRegistry(); inp.focus();}" style="display:none;border:0;background:#f3ebfc;color:#47257A;border-radius:8px;padding:4px 9px;font-size:11.5px;font-weight:800;cursor:pointer">✕ Clear</button>
        </div>
        <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap" id="cert-registry-type-bar">
          <small style="font-size:11px;font-weight:900;color:#47257A;text-transform:uppercase">Filter Format:</small>
          <button type="button" class="eli-filter-pill is-active" data-cr-type="all" onclick="window.setCertRegistryType(this, 'all')" style="padding:5px 11px;font-size:12px">All ({{ all_certificates|length }})</button>
          <button type="button" class="eli-filter-pill" data-cr-type="in-class" onclick="window.setCertRegistryType(this, 'in-class')" style="padding:5px 11px;font-size:12px">🏫 In-Class</button>
          <button type="button" class="eli-filter-pill" data-cr-type="live" onclick="window.setCertRegistryType(this, 'live')" style="padding:5px 11px;font-size:12px">🎥 Live</button>
          <button type="button" class="eli-filter-pill" data-cr-type="online" onclick="window.setCertRegistryType(this, 'online')" style="padding:5px 11px;font-size:12px">💻 Online</button>
        </div>
      </div>

      {% if all_certificates %}
      <div class="results-table-wrap" style="max-height:640px;overflow-y:auto">
        <table class="results-table" id="certificates-registry-table" style="min-width:980px">
          <thead style="position:sticky;top:0;z-index:2">
            <tr>
              <th>Serial # (n:)</th>
              <th>RC Number</th>
              <th>Issue Date</th>
              <th>Student Name</th>
              <th>Phone &amp; Email</th>
              <th>Format · Category · Group</th>
              <th>Level &amp; Course on Certificate</th>
              <th>Status</th>
              <th>Edit / Download / Actions</th>
            </tr>
          </thead>
          <tbody>
            {% for cr in all_certificates %}
            {% set cr_serial = cr.serial_number or cr.verification_code or ('%02d'|format(cr.id)) %}
            {% set cr_rc = cr.rc_number or '07 / 00 1266644 A 22' %}
            {% set cr_date = cr.issue_date or (cr.issued_at or cr.created_at or '')[:10] %}
            {% set cr_type_norm = (cr.course_type or 'In-Class')|lower %}
            <tr class="cert-registry-row"
                data-cr-type="{{ 'live' if 'live' in cr_type_norm else ('online' if 'online' in cr_type_norm else 'in-class') }}"
                data-cr-phone="{{ cr.student_phone or '' }}"
                data-cr-serial="{{ cr_serial|lower }}"
                data-cr-search="{{ ('n: ' ~ cr_serial ~ ' ' ~ cr_serial ~ ' ' ~ cr_rc ~ ' ' ~ cr.student_english_name ~ ' ' ~ (cr.student_phone or '') ~ ' ' ~ (cr.student_email or '') ~ ' ' ~ (cr.category or '') ~ ' ' ~ (cr.course_type or '') ~ ' ' ~ (cr.group_label or '') ~ ' ' ~ (cr.level or '') ~ ' ' ~ (cr.course_title or '') ~ ' ' ~ cr_date ~ ' ' ~ (cr.notes or ''))|lower }}">
              <td>
                <span class="pill" style="background:#28104f;color:#ffde00;font-size:13px;font-weight:900">n: {{ cr_serial }}</span>
              </td>
              <td>
                <span class="pill" style="background:#f3ebfc;color:#47257A;font-size:12px;font-weight:850;white-space:nowrap">RC: {{ cr_rc }}</span>
              </td>
              <td class="result-date">{{ cr_date }}</td>
              <td class="result-name">
                <strong style="font-size:14.5px;color:#28104f">{{ cr.student_english_name }}</strong>
                {% if cr.notes %}<br><small class="muted">{{ cr.notes }}</small>{% endif %}
              </td>
              <td>
                <div>{{ cr.student_phone or '—' }}</div>
                {% if cr.student_email %}<small class="muted">{{ cr.student_email }}</small>{% endif %}
              </td>
              <td>
                <span class="pill" style="font-size:11px;{{ 'background:#e0f2fe;color:#0369a1' if 'live' in cr_type_norm else ('background:#f3e8ff;color:#6b21a8' if 'online' in cr_type_norm else 'background:#fef3c7;color:#92400e') }}">
                  {{ cr.course_type or 'In-Class' }}
                </span>
                {% if cr.category %}<span class="pill" style="font-size:11px">{{ cr.category }}</span>{% endif %}
                {% if cr.group_label %}<br><small style="font-weight:750;color:#47257A">{{ cr.group_label }}</small>{% endif %}
              </td>
              <td>
                <span class="pill" style="background:#f3ebfc;color:#47257A;font-weight:900">{{ cr.level }}</span><br>
                <small class="muted">{{ cr.course_title }}</small>
              </td>
              <td>
                {% if cr.signed_certificate_path %}
                  <span class="pill" style="background:#dcfce7;color:#166534;font-weight:900">✍️ Signed &amp; Sent</span>
                {% elif cr.status == 'issued' %}
                  <span class="pill" style="background:#e9f8ef;color:#176b3a">✓ Saved / Issued</span>
                {% else %}
                  <span class="pill" style="background:#fff7d6;color:#785d00">⏳ Pending Request</span>
                {% endif %}
              </td>
              <td>
                <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
                  <a class="btn btn-yellow" href="{{ url_for('admin_certificates', edit_id=cr.id) }}#certificate-studio-editor" style="padding:6px 11px;min-height:32px;font-size:12px;color:#28104f;box-shadow:none">
                    ✏️ Edit / Load
                  </a>
                  <form method="post" enctype="multipart/form-data" style="margin:0;display:inline-flex">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <input type="hidden" name="action" value="upload_signed_row">
                    <input type="hidden" name="cert_id" value="{{ cr.id }}">
                    <label class="btn" style="padding:6px 11px;min-height:32px;font-size:12px;background:#15803d;color:#fff;cursor:pointer;margin:0;box-shadow:none" title="Upload scanned signed certificate (PDF/JPG/PNG) & send directly to {{ cr.student_english_name }}">
                      ✍️ Upload &amp; Send Signed
                      <input type="file" name="signed_certificate_file" accept=".pdf,.png,.jpg,.jpeg,.webp,application/pdf,image/*" onchange="if(this.files && this.files.length){ this.form.submit(); }" style="display:none">
                    </label>
                  </form>
                  {% if cr.certificate_image_path %}
                    <a class="btn btn-purple" href="{{ url_for('download_certificate_pdf', cert_id=cr.id) }}" download style="padding:6px 11px;min-height:32px;font-size:12px;box-shadow:none" title="Download Print-Ready PDF">
                      📄 PDF
                    </a>
                    <a class="btn" href="{{ url_for('static', filename=cr.certificate_image_path) }}" download="ELI_Certificate_{{ cr_serial }}_{{ cr.student_english_name|replace(' ', '_') }}.png" style="padding:6px 10px;min-height:32px;font-size:12px;background:#f3ebfc;color:#47257A;box-shadow:none" title="Download PNG Image">
                      🖼️ PNG
                    </a>
                  {% endif %}
                  <form method="post" style="margin:0" data-confirm-title="Delete Certificate n: {{ cr_serial }}?" data-confirm-message="This certificate record for {{ cr.student_english_name }} will be removed from the registry.">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <input type="hidden" name="action" value="delete_certificate">
                    <input type="hidden" name="cert_id" value="{{ cr.id }}">
                    <button type="submit" class="btn delete-btn" style="padding:6px 10px;min-height:32px;font-size:12px">Delete</button>
                  </form>
                </div>
              </td>
            </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
      {% else %}
      <p class="muted" style="margin:0">No certificates saved yet. Fill in the form above and click <strong>"💾 Save Certificate &amp; Serial Number to Registry Table ✓"</strong>.</p>
      {% endif %}
    </section>

    <script>
      (() => {
        const canvas = document.getElementById('eli-certificate-canvas');
        if (!canvas) return;
        const ctx = canvas.getContext('2d');

        const officialBgUrl = {{ url_for('static', filename='certificates/eli_official_template_clean.png')|tojson }};
        const bgImg = new Image();
        bgImg.crossOrigin = 'anonymous';
        let bgLoaded = false;

        bgImg.onload = () => {
          bgLoaded = true;
          canvas.width = bgImg.naturalWidth || 1564;
          canvas.height = bgImg.naturalHeight || 1122;
          drawOfficialCertificate();
          if (document.fonts && document.fonts.load) {
            Promise.all([
              document.fonts.load('400 96px "Great Vibes"'),
              document.fonts.load('400 28px "Montserrat"')
            ]).then(() => drawOfficialCertificate()).catch(() => drawOfficialCertificate());
          }
        };
        bgImg.src = officialBgUrl;

        function drawOfficialCertificate() {
          const W = canvas.width;
          const H = canvas.height;
          ctx.clearRect(0, 0, W, H);

          if (bgLoaded) {
            ctx.drawImage(bgImg, 0, 0, W, H);
          } else {
            ctx.fillStyle = '#ffffff';
            ctx.fillRect(0, 0, W, H);
          }

          const serialVal = (document.getElementById('c-serial')?.value || '01').trim();
          const studentName = (document.getElementById('c-student-name')?.value || 'Harper Russo').trim();
          const levelVal = (document.getElementById('c-level')?.value || 'A1 (Kids 1)').trim();
          const courseVal = (document.getElementById('c-course-title')?.value || 'ENGLISH FOR CONVERSATIONAL PURPOSES.').trim();
          const dateVal = (document.getElementById('c-date')?.value || '').trim();

          // 1. Serial Number on the right ("n: 01") — Exact position from original template
          ctx.save();
          ctx.fillStyle = '#1a1a1a';
          ctx.font = `500 ${Math.round(H * 0.022)}px "Montserrat", "Segoe UI", Arial, sans-serif`;
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          const serialDisplay = serialVal.toLowerCase().startsWith('n:') ? serialVal : ('n: ' + serialVal);
          ctx.fillText(serialDisplay, W * 0.862, H * 0.441);
          ctx.restore();

          // 2. Student Full Name in Crisp Golden Calligraphy Script ("Great Vibes") with Clear Word Spacing between First & Last Name
          ctx.save();
          ctx.fillStyle = '#d98200';
          ctx.textBaseline = 'middle';
          if ('letterSpacing' in ctx) {
            ctx.letterSpacing = '1.8px';
          }

          const nameWords = studentName.split(/\s+/).filter(Boolean);
          let nameFontSize = Math.round(H * 0.126);
          const fontSpec = (sz) => `400 ${sz}px "Great Vibes", "Edwardian Script ITC", "Brush Script MT", cursive`;
          ctx.font = fontSpec(nameFontSize);

          const maxNameWidth = W * 0.64;
          const measureWordsTotal = (sz) => {
            ctx.font = fontSpec(sz);
            const wordGap = Math.max(36, Math.round(sz * 0.35)); // Clear, generous gap between First Name & Last Name
            const wordsWidth = nameWords.reduce((acc, w) => acc + ctx.measureText(w).width, 0);
            return {
              total: wordsWidth + Math.max(0, nameWords.length - 1) * wordGap,
              gap: wordGap
            };
          };

          let measured = measureWordsTotal(nameFontSize);
          while (measured.total > maxNameWidth && nameFontSize > 42) {
            nameFontSize -= 3;
            measured = measureWordsTotal(nameFontSize);
          }

          // Subtle crisp stroke/halo so golden calligraphy is 100% sharp and legible like the original image
          ctx.lineJoin = 'round';
          ctx.strokeStyle = 'rgba(217, 130, 0, 0.22)';
          ctx.lineWidth = 1.1;
          ctx.textAlign = 'left';
          let cursorX = (W * 0.501) - (measured.total / 2);
          const nameY = H * 0.525;
          for (let i = 0; i < nameWords.length; i++) {
            const word = nameWords[i];
            ctx.strokeText(word, cursorX, nameY);
            ctx.fillText(word, cursorX, nameY);
            cursorX += ctx.measureText(word).width + measured.gap;
          }
          ctx.restore();

          // 3. Achievement & Level Line ("For holding an A1 (Kids 1) Level in ENGLISH FOR CONVERSATIONAL / PURPOSES.")
          ctx.save();
          ctx.fillStyle = '#181818';
          const bodyFontSize = Math.round(H * 0.0275);
          ctx.font = `400 ${bodyFontSize}px "Montserrat", "Segoe UI", Arial, sans-serif`;
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';

          const fullSentence = `For holding an ${levelVal} Level in ${courseVal}`.replace(/\s+/g, ' ').trim();
          const maxLineWidth = W * 0.68;

          // If the course ends with "PURPOSES." or exceeds 1 line, split cleanly into 2 centered lines exactly like the original image!
          if (fullSentence.toUpperCase().endsWith(' CONVERSATIONAL PURPOSES.') && ctx.measureText(fullSentence).width > maxLineWidth * 0.82) {
            const line1 = fullSentence.slice(0, fullSentence.length - 'PURPOSES.'.length).trim();
            const line2 = fullSentence.slice(fullSentence.length - 'PURPOSES.'.length).trim();
            ctx.fillText(line1, W * 0.512, H * 0.651);
            ctx.fillText(line2, W * 0.512, H * 0.691);
          } else {
            const words = fullSentence.split(' ');
            const lines = [];
            let cur = '';
            for (const w of words) {
              const test = cur ? (cur + ' ' + w) : w;
              if (ctx.measureText(test).width > maxLineWidth && cur) {
                lines.push(cur);
                cur = w;
              } else {
                cur = test;
              }
            }
            if (cur) lines.push(cur);
            if (lines.length === 1) {
              ctx.fillText(lines[0], W * 0.512, H * 0.665);
            } else {
              ctx.fillText(lines[0], W * 0.512, H * 0.651);
              ctx.fillText(lines.slice(1).join(' '), W * 0.512, H * 0.691);
            }
          }
          ctx.restore();

          // 4. Editable RC Number at bottom center
          // Erase the baked-in RC text area cleanly with pure white background and render the exact RC number provided
          const rcVal = (document.getElementById('c-rc')?.value || 'RC : 07 / 00 1266644 A 22').trim();
          ctx.save();
          ctx.fillStyle = '#ffffff';
          ctx.fillRect(W * 0.38, H * 0.795, W * 0.34, H * 0.065);
          ctx.fillStyle = '#222222';
          let rcFontSize = Math.round(H * 0.0195);
          const rcDisplay = rcVal;
          ctx.font = `500 ${rcFontSize}px "Montserrat", "Segoe UI", Arial, sans-serif`;
          while (ctx.measureText(rcDisplay).width > W * 0.32 && rcFontSize > 11) {
            rcFontSize -= 1;
            ctx.font = `500 ${rcFontSize}px "Montserrat", "Segoe UI", Arial, sans-serif`;
          }
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText(rcDisplay, W * 0.55, H * 0.8315);
          ctx.restore();

          // 5. Issue Date above the dashed "Date" line ("13 / 01 / 2026")
          ctx.save();
          ctx.fillStyle = '#181818';
          ctx.font = `italic 600 ${Math.round(H * 0.025)}px "Times New Roman", Georgia, serif`;
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText(dateVal, W * 0.758, H * 0.812);
          ctx.restore();
        }

        ['c-serial', 'c-rc', 'c-student-name', 'c-level', 'c-course-title', 'c-date'].forEach(id => {
          document.getElementById(id)?.addEventListener('input', drawOfficialCertificate);
        });

        // Student Picker Auto-Fill
        const picker = document.getElementById('student-autofill-picker');
        picker?.addEventListener('change', () => {
          const opt = picker.options[picker.selectedIndex];
          if (!opt || !opt.value) return;
          document.getElementById('c-source-table').value = opt.dataset.src || '';
          document.getElementById('c-record-id').value = opt.dataset.rec || '0';
          document.getElementById('c-student-name').value = opt.dataset.name || '';
          document.getElementById('c-phone').value = opt.dataset.phone || '';
          document.getElementById('c-email').value = opt.dataset.email || '';
          document.getElementById('c-category').value = opt.dataset.cat || '';
          document.getElementById('c-course-type').value = opt.dataset.type || 'In-Class';
          document.getElementById('c-group').value = opt.dataset.grp || '';
          if (opt.dataset.lvl) document.getElementById('c-level').value = opt.dataset.lvl;
          if (window.eliComputeSemanticRc) {
            document.getElementById('c-rc').value = window.eliComputeSemanticRc();
          }
          drawOfficialCertificate();
        });

        window.eliComputeSemanticRc = function() {
          const catVal = (document.getElementById('c-category')?.value || '').toLowerCase();
          const typeVal = (document.getElementById('c-course-type')?.value || '').toLowerCase();
          const lvlVal = (document.getElementById('c-level')?.value || 'A1').toUpperCase();
          const serRaw = (document.getElementById('c-serial')?.value || '01').replace(/\D+/g, '') || '1';
          const dateRaw = (document.getElementById('c-date')?.value || '').trim();

          const fmtCode = typeVal.includes('live') ? '02' : (typeVal.includes('online') ? '03' : '01');
          let catCode = 'E';
          if (catVal.includes('adult')) catCode = 'A';
          else if (catVal.includes('teen')) catCode = 'T';
          else if (catVal.includes('kid')) catCode = 'K';

          const lvlMap = { 'A0': '0', 'A1': '1', 'A2': '2', 'B1': '3', 'B2': '4', 'C1': '5' };
          let lvlDigit = '1';
          for (const [k, v] of Object.entries(lvlMap)) {
            if (lvlVal.includes(k)) { lvlDigit = v; break; }
          }

          const seqPadded = String(parseInt(serRaw, 10) || 1).padStart(5, '0');
          const yrMatch = dateRaw.match(/(\d{2})$/);
          const yy = yrMatch ? yrMatch[1] : String(new Date().getFullYear()).slice(-2);
          return `07 / ${fmtCode} ${lvlDigit}${seqPadded} ${catCode} ${yy}`;
        };

        document.getElementById('btn-auto-semantic-rc')?.addEventListener('click', () => {
          const rcInput = document.getElementById('c-rc');
          if (rcInput && window.eliComputeSemanticRc) {
            rcInput.value = window.eliComputeSemanticRc();
            drawOfficialCertificate();
          }
        });

        // Sync PNG data URL on form submit so the exact rendered certificate is saved
        document.getElementById('cert-main-form')?.addEventListener('submit', () => {
          drawOfficialCertificate();
          document.getElementById('c-data-url').value = canvas.toDataURL('image/png');
        });

        // Build a real, standalone PDF binary in JS from the canvas JPEG so "Download PDF" immediately downloads a .pdf file!
        function canvasToPdfBlob(cnv) {
          const tmpCanvas = document.createElement('canvas');
          tmpCanvas.width = cnv.width;
          tmpCanvas.height = cnv.height;
          const tCtx = tmpCanvas.getContext('2d');
          tCtx.fillStyle = '#ffffff';
          tCtx.fillRect(0, 0, tmpCanvas.width, tmpCanvas.height);
          tCtx.drawImage(cnv, 0, 0);

          const jpegDataUrl = tmpCanvas.toDataURL('image/jpeg', 0.96);
          const b64 = jpegDataUrl.split(',')[1];
          const binStr = atob(b64);
          const imgBytes = new Uint8Array(binStr.length);
          for (let i = 0; i < binStr.length; i++) imgBytes[i] = binStr.charCodeAt(i);

          // A4 Landscape dimensions in PDF points: 841.89 x 595.28
          const pdfW = 842;
          const pdfH = 595;
          const imgW = tmpCanvas.width;
          const imgH = tmpCanvas.height;

          const parts = [];
          const offsets = [];
          let byteCount = 0;
          const enc = new TextEncoder();
          const pushStr = (s) => {
            const b = enc.encode(s);
            parts.push(b);
            byteCount += b.length;
          };
          const pushBytes = (b) => {
            parts.push(b);
            byteCount += b.length;
          };

          pushStr("%PDF-1.4\n%\xFF\xFF\xFF\xFF\n");
          offsets.push(byteCount);
          pushStr("1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n");
          offsets.push(byteCount);
          pushStr("2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n");
          offsets.push(byteCount);
          pushStr(`3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${pdfW} ${pdfH}] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>\nendobj\n`);
          offsets.push(byteCount);
          pushStr(`4 0 obj\n<< /Type /XObject /Subtype /Image /Width ${imgW} /Height ${imgH} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${imgBytes.length} >>\nstream\n`);
          pushBytes(imgBytes);
          pushStr("\nendstream\nendobj\n");
          const contentStream = `q\n${pdfW} 0 0 ${pdfH} 0 0 cm\n/Im0 Do\nQ\n`;
          offsets.push(byteCount);
          pushStr(`5 0 obj\n<< /Length ${contentStream.length} >>\nstream\n${contentStream}endstream\nendobj\n`);
          const xrefOffset = byteCount;
          pushStr(`xref\n0 6\n0000000000 65535 f \n`);
          for (const off of offsets) {
            pushStr(String(off).padStart(10, '0') + " 00000 n \n");
          }
          pushStr(`trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n${xrefOffset}\n%%EOF`);
          return new Blob(parts, { type: 'application/pdf' });
        }

        document.getElementById('btn-download-cert-pdf')?.addEventListener('click', () => {
          drawOfficialCertificate();
          const pdfBlob = canvasToPdfBlob(canvas);
          const url = URL.createObjectURL(pdfBlob);
          const a = document.createElement('a');
          const sName = (document.getElementById('c-student-name')?.value || 'student').replace(/\s+/g, '_');
          const sNum = (document.getElementById('c-serial')?.value || '01').replace(/\s+/g, '');
          a.download = `ELI_Certificate_n${sNum}_${sName}.pdf`;
          a.href = url;
          document.body.appendChild(a);
          a.click();
          a.remove();
          setTimeout(() => URL.revokeObjectURL(url), 2000);
        });

        document.getElementById('btn-download-cert-png')?.addEventListener('click', () => {
          drawOfficialCertificate();
          const a = document.createElement('a');
          const sName = (document.getElementById('c-student-name')?.value || 'student').replace(/\s+/g, '_');
          const sNum = (document.getElementById('c-serial')?.value || '01').replace(/\s+/g, '');
          a.download = `ELI_Certificate_n${sNum}_${sName}.png`;
          a.href = canvas.toDataURL('image/png');
          a.click();
        });

        document.getElementById('btn-print-cert')?.addEventListener('click', () => {
          drawOfficialCertificate();
          const dataUrl = canvas.toDataURL('image/png');
          const win = window.open('', '_blank');
          if (win) {
            win.document.write(`<html><head><title>Print ELI Certificate</title><style>@page{size:landscape;margin:0}body{margin:0;display:grid;place-items:center;height:100vh;background:#fff}img{max-width:100%;max-height:100vh}</style></head><body><img src="${dataUrl}" onload="window.print()"></body></html>`);
            win.document.close();
          }
        });

        // Search & Filter for the 10,000+ Certificates Registry Table
        window._crType = 'all';
        window.setCertRegistryType = function(btn, val) {
          window._crType = val;
          document.querySelectorAll('#cert-registry-type-bar .eli-filter-pill').forEach(b => b.classList.remove('is-active'));
          if (btn) btn.classList.add('is-active');
          window.filterCertificatesRegistry();
        };

        window.filterCertificatesRegistry = function() {
          const inp = document.getElementById('cert-registry-search');
          const clearBtn = document.getElementById('cert-registry-search-clear');
          const rawQ = (inp ? inp.value : '').trim().toLowerCase().replace(/[-_]+/g, ' ').replace(/\s+/g, ' ');
          if (clearBtn) clearBtn.style.display = rawQ ? 'inline-block' : 'none';

          const tokens = rawQ ? rawQ.split(' ').filter(Boolean) : [];
          let visible = 0;
          document.querySelectorAll('#certificates-registry-table tbody tr.cert-registry-row').forEach(r => {
            const rType = r.dataset.crType || 'in-class';
            const okType = (window._crType === 'all' || rType === window._crType);
            const hay = (r.dataset.crSearch || '').toLowerCase().replace(/[-_]+/g, ' ');
            const phoneDigits = String(r.dataset.crPhone || '').replace(/\D+/g, '');
            const okSearch = tokens.every(tok => {
              const tokDigits = tok.replace(/\D+/g, '');
              if (/^\+?\d+$/.test(tok) && tokDigits.length >= 3) {
                return phoneDigits.includes(tokDigits) || hay.includes(tok);
              }
              return hay.includes(tok);
            });
            const show = okType && okSearch;
            r.style.display = show ? '' : 'none';
            if (show) visible++;
          });
          const bdg = document.getElementById('cert-registry-count-badge');
          if (bdg) bdg.textContent = visible + (visible === 1 ? ' Certificate' : ' Certificates');
          const numEl = document.getElementById('cert-registry-count-num');
          if (numEl) numEl.textContent = visible;
        };

        window.exportCertificatesRegistryCsv = function() {
          const csvRows = [['Serial Number', 'RC Number', 'Issue Date', 'Student Name', 'Phone & Email', 'Format & Group', 'Level & Course', 'Status']];
          document.querySelectorAll('#certificates-registry-table tbody tr.cert-registry-row').forEach(r => {
            if (r.style.display === 'none') return;
            const tds = r.querySelectorAll('td');
            if (tds.length >= 8) {
              csvRows.push([
                tds[0].innerText.trim(),
                tds[1].innerText.trim(),
                tds[2].innerText.trim(),
                tds[3].innerText.replace(/\s+/g, ' ').trim(),
                tds[4].innerText.replace(/\s+/g, ' ').trim(),
                tds[5].innerText.replace(/\s+/g, ' ').trim(),
                tds[6].innerText.replace(/\s+/g, ' ').trim(),
                tds[7].innerText.replace(/\s+/g, ' ').trim()
              ].map(v => '"' + String(v).replace(/"/g, '""') + '"'));
            }
          });
          const BOM = String.fromCharCode(0xFEFF);
          const blob = new Blob([BOM + csvRows.map(e => e.join(',')).join('\r\n')], { type: 'text/csv;charset=utf-8;' });
          const url = URL.createObjectURL(blob);
          const a = document.createElement('a');
          a.href = url;
          a.download = 'eli_certificates_registry.csv';
          document.body.appendChild(a);
          a.click();
          a.remove();
          URL.revokeObjectURL(url);
        };
      })();
    </script>
    """, prefill=prefill, all_certificates=all_certificates, next_serial_str=next_serial_str,
       registered_students_picker=registered_students_picker, all_cats=all_cats, csrf_token_value=get_csrf_token())
    return page("Certificate Maker", content)


@app.route("/admin/chargily-transactions/delete", methods=["POST"])
@admin_required
def admin_delete_chargily_transaction():
    """Delete a single Chargily transaction or clear old/failed/all transactions smoothly."""
    action = (request.form.get("action") or "single").strip().lower()
    tx_id = request.form.get("tx_id", type=int)
    with get_db() as conn:
        if action == "delete_non_paid":
            conn.execute("DELETE FROM chargily_transactions WHERE LOWER(COALESCE(status, 'pending')) != 'paid'")
            flash("All non-paid (pending/failed) transactions removed.", "info")
        elif action == "delete_all":
            conn.execute("DELETE FROM chargily_transactions")
            flash("All transaction history cleared.", "info")
        elif tx_id:
            conn.execute("DELETE FROM chargily_transactions WHERE id=?", (tx_id,))
            flash("Transaction deleted.", "info")
        conn.commit()
    return redirect(url_for("admin_chargily_settings") + "#recent-transactions-section")


@app.route("/admin/chargily-settings", methods=["GET", "POST"])
@admin_required
def admin_chargily_settings():
    """Clean, concise & 100% flexible Chargily Pay V2 & Course Pricing Manager."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if request.method == "POST":
        enabled = 1 if request.form.get("enabled") == "1" else 0
        show_visa_payment = 1 if request.form.get("show_visa_payment") == "1" else 0
        mode = (request.form.get("mode") or "test").strip().lower()
        if mode not in {"test", "live"}:
            mode = "test"
        public_key = (request.form.get("public_key") or "").strip()[:240]
        secret_key = (request.form.get("secret_key") or "").strip()[:240]
        if public_key.lower() == "admin":
            public_key = ""
            secret_key = ""

        default_inclass_price = max(100, request.form.get("default_inclass_price", type=int) or 6000)
        default_inclass_original_price = max(0, request.form.get("default_inclass_original_price", type=int) or 0)
        default_inclass_monthly_price = max(0, request.form.get("default_inclass_monthly_price", type=int) or 0)
        inclass_hours_text = (request.form.get("inclass_hours_text") or "").strip()[:120]
        inclass_price_note = (request.form.get("inclass_price_note") or "").strip()[:140]

        default_inclass_vip_price = max(100, request.form.get("default_inclass_vip_price", type=int) or 12000)
        default_inclass_vip_original_price = max(0, request.form.get("default_inclass_vip_original_price", type=int) or 0)
        default_inclass_vip_monthly_price = max(0, request.form.get("default_inclass_vip_monthly_price", type=int) or 0)
        inclass_vip_session_price = max(0, request.form.get("inclass_vip_session_price", type=int) or 0)
        inclass_vip_hours_text = (request.form.get("inclass_vip_hours_text") or "").strip()[:120]
        inclass_vip_price_note = (request.form.get("inclass_vip_price_note") or "").strip()[:140]

        default_live_price = max(100, request.form.get("default_live_price", type=int) or 6000)
        default_live_original_price = max(0, request.form.get("default_live_original_price", type=int) or 0)
        default_live_monthly_price = max(0, request.form.get("default_live_monthly_price", type=int) or 0)
        live_hours_text = (request.form.get("live_hours_text") or "").strip()[:120]
        live_price_note = (request.form.get("live_price_note") or "").strip()[:140]

        default_live_vip_price = max(100, request.form.get("default_live_vip_price", type=int) or 10000)
        default_live_vip_original_price = max(0, request.form.get("default_live_vip_original_price", type=int) or 0)
        default_live_vip_monthly_price = max(0, request.form.get("default_live_vip_monthly_price", type=int) or 0)
        live_vip_session_price = max(0, request.form.get("live_vip_session_price", type=int) or 0)
        live_vip_hours_text = (request.form.get("live_vip_hours_text") or "").strip()[:120]
        live_vip_price_note = (request.form.get("live_vip_price_note") or "").strip()[:140]

        default_online_price = max(100, request.form.get("default_online_price", type=int) or 4500)
        default_online_original_price = max(0, request.form.get("default_online_original_price", type=int) or 0)

        cur_cfg_before = get_chargily_settings()
        usd_rate = max(1.0, request.form.get("usd_rate", type=float) or float(cur_cfg_before.get("usd_rate") or 135.0))
        eur_rate = max(1.0, request.form.get("eur_rate", type=float) or float(cur_cfg_before.get("eur_rate") or 145.0))

        with get_db() as conn:
            cur_row = conn.execute("SELECT secret_key FROM chargily_settings WHERE id=1").fetchone()
            if not secret_key and cur_row and cur_row["secret_key"]:
                secret_key = cur_row["secret_key"]
            conn.execute(
                """UPDATE chargily_settings
                   SET enabled=?, show_visa_payment=?, mode=?, public_key=?, secret_key=?,
                       default_inclass_price=?, default_inclass_original_price=?, default_inclass_monthly_price=?, inclass_hours_text=?, inclass_price_note=?,
                       default_inclass_vip_price=?, default_inclass_vip_original_price=?, default_inclass_vip_monthly_price=?, inclass_vip_session_price=?, inclass_vip_hours_text=?, inclass_vip_price_note=?,
                       default_live_price=?, default_live_original_price=?, default_live_monthly_price=?, live_hours_text=?, live_price_note=?,
                       default_live_vip_price=?, default_live_vip_original_price=?, default_live_vip_monthly_price=?, live_vip_session_price=?, live_vip_hours_text=?, live_vip_price_note=?,
                       default_online_price=?, default_online_original_price=?,
                       usd_rate=?, eur_rate=?, updated_at=?
                   WHERE id=1""",
                (
                    enabled, show_visa_payment, mode, public_key, secret_key,
                    default_inclass_price, default_inclass_original_price, default_inclass_monthly_price, inclass_hours_text, inclass_price_note,
                    default_inclass_vip_price, default_inclass_vip_original_price, default_inclass_vip_monthly_price, inclass_vip_session_price, inclass_vip_hours_text, inclass_vip_price_note,
                    default_live_price, default_live_original_price, default_live_monthly_price, live_hours_text, live_price_note,
                    default_live_vip_price, default_live_vip_original_price, default_live_vip_monthly_price, live_vip_session_price, live_vip_hours_text, live_vip_price_note,
                    default_online_price, default_online_original_price,
                    usd_rate, eur_rate, now_str,
                ),
            )
            conn.commit()
        flash("✓ Pricing & Chargily settings saved!", "success")
        return redirect(url_for("admin_chargily_settings"))

    cfg = get_chargily_settings()
    with get_db() as conn:
        tx_rows = [dict(r) for r in conn.execute("SELECT * FROM chargily_transactions ORDER BY id DESC LIMIT 500").fetchall()]

    content = render_template_string("""
    <section class="hero" style="padding:26px 28px">
      <div class="kicker">💳 Admin · Payment &amp; Pricing</div>
      <h1 style="font-size:clamp(24px,3vw,34px);margin:4px 0 8px">Course Pricing &amp; Chargily Gateway</h1>
      <p style="margin:0;font-size:14.5px">Manage In-Class, VIP 1-to-1, Live, and Online prices, study hours, discounts, Edahabia &amp; CIB cards, and optional Visa international display.</p>
      <div class="actions" style="margin-top:14px">
        <a class="btn btn-purple" href="{{ url_for('admin_homepage') }}" style="padding:9px 15px;min-height:38px;font-size:13px">← Back to Site Manager</a>
        <a class="btn btn-yellow" href="{{ url_for('admin_managed_courses') }}" style="color:#28104f;padding:9px 15px;min-height:38px;font-size:13px">💻 Online Courses Pricing →</a>
      </div>
    </section>

    <section class="card" style="margin-top:20px;border:2px solid #e5d8f4">
      <form method="post">
        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">

        <h2 style="margin-top:0;font-size:19px;margin-bottom:12px">1. Course Prices &amp; Discounts (DZD)</h2>

        <div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px">
          <!-- 1. In-Class Group -->
          <div style="padding:16px;border-radius:16px;background:#faf7ff;border:1.5px solid #dfd0f2">
            <span class="pill" style="background:#28104f;color:#ffde00;font-weight:900;margin-bottom:10px">🏫 In-Class Group</span>
            <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:10px">
              <div class="field" style="margin:0">
                <label>Current Price (DZD) *</label>
                <input type="number" name="default_inclass_price" min="100" step="100" value="{{ cfg.default_inclass_price }}" required>
              </div>
              <div class="field" style="margin:0">
                <label>Original Price (2.5 Months DZD)</label>
                <input type="number" name="default_inclass_original_price" min="0" step="100" value="{{ cfg.default_inclass_original_price }}" placeholder="0 = No discount">
              </div>
              <div class="field" style="margin:0">
                <label>Monthly Price (In Parentheses DZD)</label>
                <input type="number" name="default_inclass_monthly_price" min="0" step="100" value="{{ cfg.default_inclass_monthly_price }}" placeholder="e.g. 3000">
              </div>
              <div class="field" style="margin:0">
                <label>Study Hours / Duration</label>
                <input type="text" name="inclass_hours_text" maxlength="120" value="{{ cfg.inclass_hours_text }}" placeholder="e.g. 40 Hours · 2.5 Months">
              </div>
              <div class="field" style="grid-column:1/-1;margin:0">
                <label>Offer / Discount Note</label>
                <input type="text" name="inclass_price_note" maxlength="140" value="{{ cfg.inclass_price_note }}" placeholder="e.g. Group Course">
              </div>
            </div>
          </div>

          <!-- 2. In-Class VIP 1-to-1 -->
          <div style="padding:16px;border-radius:16px;background:#faf7ff;border:1.5px solid #dfd0f2">
            <span class="pill" style="background:#47257A;color:#ffde00;font-weight:900;margin-bottom:10px">👤 In-Class VIP (1-to-1)</span>
            <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:10px">
              <div class="field" style="margin:0">
                <label>Price Per Session (DZD)</label>
                <input type="number" name="inclass_vip_session_price" min="0" step="100" value="{{ cfg.inclass_vip_session_price }}" placeholder="e.g. 1500">
              </div>
              <div class="field" style="margin:0">
                <label>Package / Total Price (DZD) *</label>
                <input type="number" name="default_inclass_vip_price" min="100" step="100" value="{{ cfg.default_inclass_vip_price }}" required>
              </div>
              <div class="field" style="margin:0">
                <label>Original Package Price (DZD)</label>
                <input type="number" name="default_inclass_vip_original_price" min="0" step="100" value="{{ cfg.default_inclass_vip_original_price }}" placeholder="0 = No discount">
              </div>
              <div class="field" style="margin:0">
                <label>Monthly Price (Optional DZD)</label>
                <input type="number" name="default_inclass_vip_monthly_price" min="0" step="100" value="{{ cfg.default_inclass_vip_monthly_price }}" placeholder="0 = Hide">
              </div>
              <div class="field" style="margin:0">
                <label>Study Hours / Duration</label>
                <input type="text" name="inclass_vip_hours_text" maxlength="120" value="{{ cfg.inclass_vip_hours_text }}" placeholder="e.g. 40 Hours Package">
              </div>
              <div class="field" style="margin:0">
                <label>VIP Discount Rule / Note</label>
                <input type="text" name="inclass_vip_price_note" maxlength="140" value="{{ cfg.inclass_vip_price_note }}" placeholder="e.g. 20% OFF for 40+ Hours">
              </div>
            </div>
          </div>

          <!-- 3. Live Online Group -->
          <div style="padding:16px;border-radius:16px;background:#faf7ff;border:1.5px solid #dfd0f2">
            <span class="pill" style="background:#0369a1;color:#fff;font-weight:900;margin-bottom:10px">🎥 Live Group</span>
            <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:10px">
              <div class="field" style="margin:0">
                <label>Current Price (DZD) *</label>
                <input type="number" name="default_live_price" min="100" step="100" value="{{ cfg.default_live_price }}" required>
              </div>
              <div class="field" style="margin:0">
                <label>Original Price (2.5 Months DZD)</label>
                <input type="number" name="default_live_original_price" min="0" step="100" value="{{ cfg.default_live_original_price }}" placeholder="0 = No discount">
              </div>
              <div class="field" style="margin:0">
                <label>Monthly Price (In Parentheses DZD)</label>
                <input type="number" name="default_live_monthly_price" min="0" step="100" value="{{ cfg.default_live_monthly_price }}" placeholder="e.g. 3000">
              </div>
              <div class="field" style="margin:0">
                <label>Study Hours / Duration</label>
                <input type="text" name="live_hours_text" maxlength="120" value="{{ cfg.live_hours_text }}" placeholder="e.g. 40 Hours · 2.5 Months">
              </div>
              <div class="field" style="grid-column:1/-1;margin:0">
                <label>Offer / Discount Note</label>
                <input type="text" name="live_price_note" maxlength="140" value="{{ cfg.live_price_note }}" placeholder="e.g. Live Interactive Group">
              </div>
            </div>
          </div>

          <!-- 4. Live Online VIP 1-to-1 -->
          <div style="padding:16px;border-radius:16px;background:#faf7ff;border:1.5px solid #dfd0f2">
            <span class="pill" style="background:#0284c7;color:#ffde00;font-weight:900;margin-bottom:10px">👤 Live VIP (1-to-1)</span>
            <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:10px">
              <div class="field" style="margin:0">
                <label>Price Per Session (DZD)</label>
                <input type="number" name="live_vip_session_price" min="0" step="100" value="{{ cfg.live_vip_session_price }}" placeholder="e.g. 1200">
              </div>
              <div class="field" style="margin:0">
                <label>Package / Total Price (DZD) *</label>
                <input type="number" name="default_live_vip_price" min="100" step="100" value="{{ cfg.default_live_vip_price }}" required>
              </div>
              <div class="field" style="margin:0">
                <label>Original Package Price (DZD)</label>
                <input type="number" name="default_live_vip_original_price" min="0" step="100" value="{{ cfg.default_live_vip_original_price }}" placeholder="0 = No discount">
              </div>
              <div class="field" style="margin:0">
                <label>Monthly Price (Optional DZD)</label>
                <input type="number" name="default_live_vip_monthly_price" min="0" step="100" value="{{ cfg.default_live_vip_monthly_price }}" placeholder="0 = Hide">
              </div>
              <div class="field" style="margin:0">
                <label>Study Hours / Duration</label>
                <input type="text" name="live_vip_hours_text" maxlength="120" value="{{ cfg.live_vip_hours_text }}" placeholder="e.g. 40 Hours Package">
              </div>
              <div class="field" style="margin:0">
                <label>VIP Discount Rule / Note</label>
                <input type="text" name="live_vip_price_note" maxlength="140" value="{{ cfg.live_vip_price_note }}" placeholder="e.g. 20% OFF for 40+ Hours">
              </div>
            </div>
          </div>
        </div>

        <hr style="border:0;border-top:1px solid #eadff4;margin:20px 0">

        <h2 style="font-size:18px;margin:0 0 10px">2. Online Default Price &amp; Optional Visa / International Currency Display</h2>
        <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:12px">
          <div class="field" style="margin:0">
            <label>Default Online Price (DZD)</label>
            <input type="number" name="default_online_price" min="100" step="100" value="{{ cfg.default_online_price }}" required>
          </div>
          <div class="field" style="margin:0">
            <label>Default Online Original (DZD)</label>
            <input type="number" name="default_online_original_price" min="0" step="100" value="{{ cfg.default_online_original_price }}">
          </div>
        </div>

        <!-- Toggle to Show or Hide Visa Card & USD/EUR Currency Buttons across the entire website -->
        <div style="margin-top:14px;padding:13px 16px;border-radius:14px;background:#faf6ff;border:1.5px solid #dfd0f2">
          <label style="display:flex;align-items:center;gap:10px;margin:0;cursor:pointer;font-weight:850;color:#28104f;font-size:14px">
            <input type="checkbox" id="chk-show-visa-payment" name="show_visa_payment" value="1" {% if cfg.show_visa_payment %}checked{% endif %} onchange="document.getElementById('visa-currency-rates-wrap').style.display = this.checked ? 'grid' : 'none';" style="width:18px;height:18px;accent-color:#47257A">
            <span>🌍 Show Visa / Mastercard Option &amp; USD / EUR Currency Prices on Public Pages (Unchecked = Hidden; Edahabia &amp; CIB Only)</span>
          </label>
          <div id="visa-currency-rates-wrap" class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:12px;display:{{ 'grid' if cfg.show_visa_payment else 'none' }}">
            <div class="field" style="margin:0">
              <label>💵 1 USD = ? DZD (Used when Visa is shown)</label>
              <input type="number" name="usd_rate" min="1" step="0.5" value="{{ cfg.usd_rate }}">
            </div>
            <div class="field" style="margin:0">
              <label>💶 1 EUR = ? DZD (Used when Visa is shown)</label>
              <input type="number" name="eur_rate" min="1" step="0.5" value="{{ cfg.eur_rate }}">
            </div>
          </div>
        </div>

        <hr style="border:0;border-top:1px solid #eadff4;margin:20px 0">

        <h2 style="font-size:18px;margin:0 0 10px">3. Chargily Pay Gateway (Edahabia &amp; CIB)</h2>
        <div style="padding:11px 14px;border-radius:12px;background:#faf6ff;border:1px solid #dfd0f2;margin-bottom:12px">
          <label style="display:flex;align-items:center;gap:10px;margin:0;cursor:pointer;font-weight:850;color:#28104f;font-size:14px">
            <input type="checkbox" name="enabled" value="1" {% if cfg.enabled %}checked{% endif %} style="width:18px;height:18px;accent-color:#47257A">
            <span>⚡ Enable Online Card Payment (Chargily Pay)</span>
          </label>
        </div>
        <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:12px">
          <div class="field" style="margin:0">
            <label>Mode</label>
            <select name="mode">
              <option value="test" {% if cfg.mode == 'test' %}selected{% endif %}>Test Mode (Sandbox)</option>
              <option value="live" {% if cfg.mode == 'live' %}selected{% endif %}>Live Mode (Real Payments)</option>
            </select>
          </div>
          <div class="field" style="margin:0">
            <label>Public Key (from Chargily Dashboard)</label>
            <input type="text" name="public_key" autocomplete="off" value="{{ '' if cfg.public_key == 'admin' else cfg.public_key }}" placeholder="test_pk_... or live_pk_...">
          </div>
          <div class="field" style="margin:0">
            <label>Secret Key (from Chargily Dashboard)</label>
            <input type="password" name="secret_key" autocomplete="new-password" placeholder="{{ '•••••••• (Saved)' if cfg.secret_key else 'test_sk_... or live_sk_...' }}">
          </div>
        </div>

        <button type="submit" class="btn btn-yellow full" style="margin-top:18px;color:#28104f">Save All Settings ✓</button>
      </form>
    </section>

    <section class="card" id="recent-transactions-section" style="margin-top:20px">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:14px">
        <h2 style="font-size:18px;margin:0">Recent Transactions (<span id="tx-total-count">{{ tx_rows|length }}</span>)</h2>
        {% if tx_rows %}
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
          <form method="post" action="{{ url_for('admin_delete_chargily_transaction') }}" style="margin:0" data-confirm-title="Delete all pending/failed transactions?" data-confirm-message="All transactions that are not marked as Paid will be permanently removed.">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
            <input type="hidden" name="action" value="delete_non_paid">
            <button type="submit" class="btn" style="padding:7px 12px;min-height:34px;font-size:12px;background:#fff7d6;color:#785d00;border:1px solid #fde68a;box-shadow:none">🧹 Delete Pending / Failed</button>
          </form>
          <form method="post" action="{{ url_for('admin_delete_chargily_transaction') }}" style="margin:0" data-confirm-title="Clear all transaction logs?" data-confirm-message="All transaction records in this table will be permanently deleted.">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
            <input type="hidden" name="action" value="delete_all">
            <button type="submit" class="btn delete-btn" style="padding:7px 12px;min-height:34px;font-size:12px">🗑 Clear All Transactions</button>
          </form>
        </div>
        {% endif %}
      </div>
      {% if tx_rows %}
        <div class="results-table-wrap">
          <table class="results-table" id="chargily-tx-table">
            <thead><tr><th>Date</th><th>Student</th><th>Method</th><th>Amount</th><th>Status</th><th>Action</th></tr></thead>
            <tbody>
              {% for tx in tx_rows %}
              <tr>
                <td>{{ tx.created_at }}</td>
                <td><strong>{{ tx.student_name }}</strong></td>
                <td><span class="pill">{{ 'CIB CARD' if tx.payment_method == 'cib' else ('EDAHABIA' if tx.payment_method == 'edahabia' else tx.payment_method|upper) }}</span></td>
                <td><strong>{{ tx.amount_dzd }} DZD</strong></td>
                <td>
                  {% if tx.status == 'paid' %}
                    <span class="pill" style="background:#e9f8ef;color:#176b3a">✓ Paid</span>
                  {% elif tx.status == 'failed' %}
                    <span class="pill" style="background:#fff0f2;color:#a20a3b">✕ Failed</span>
                  {% else %}
                    <span class="pill" style="background:#fff7d6;color:#785d00">⏳ Pending</span>
                  {% endif %}
                </td>
                <td>
                  <form class="delete-form" method="post" action="{{ url_for('admin_delete_chargily_transaction') }}" style="margin:0" data-confirm-title="Delete this transaction?" data-confirm-message="Transaction for {{ tx.student_name }} ({{ tx.amount_dzd }} DZD) will be permanently deleted.">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <input type="hidden" name="action" value="single">
                    <input type="hidden" name="tx_id" value="{{ tx.id }}">
                    <button type="submit" class="btn delete-btn" style="padding:6px 11px;min-height:32px;font-size:12px">Delete</button>
                  </form>
                </td>
              </tr>
              {% endfor %}
            </tbody>
          </table>
        </div>
      {% else %}
        <p class="muted" style="margin:0">No transactions yet.</p>
      {% endif %}
    </section>
    """, cfg=cfg, tx_rows=tx_rows, csrf_token_value=get_csrf_token())
    return page("Chargily Payment Gateway", content)


def _unlock_student_record_after_chargily_payment(source_table, record_id):
    """Mark a booking or online_reg as Paid/Approved, unlock course access, and notify both Student and Admin."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    email_to_send = None
    login_url = f"{request.host_url.rstrip('/')}{url_for('student_login')}"
    with get_db() as conn:
        if source_table == "online_reg":
            conn.execute(
                "UPDATE online_course_registrations SET payment_status='approved', status='approved' WHERE id=?",
                (int(record_id),),
            )
            info_row = conn.execute(
                """SELECT r.student_account_id, r.contact_email, r.payment_method, a.full_name, a.contact_email AS acct_email, c.title, c.price_dzd
                   FROM online_course_registrations r
                   JOIN student_accounts a ON a.id = r.student_account_id
                   JOIN managed_courses c ON c.id = r.course_id
                   WHERE r.id = ?""",
                (int(record_id),),
            ).fetchone()
            if info_row:
                tpl_pay_on = render_notification_template(
                    "payment_approved_online",
                    {
                        "student_name": info_row["full_name"],
                        "course_name": info_row["title"],
                        "login_url": login_url,
                    },
                )
                if tpl_pay_on["send_chat"] and tpl_pay_on["chat_message"]:
                    conn.execute(
                        """INSERT INTO student_messages
                           (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                           VALUES (0, ?, ?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                        (int(record_id), info_row["student_account_id"], tpl_pay_on["chat_message"], now_str),
                    )
                conn.execute(
                    """INSERT INTO admin_notifications
                       (message, student_name, course_type, course_name, source_table, record_id, is_read, created_at)
                       VALUES (?, ?, 'online', ?, 'online_reg', ?, 0, ?)""",
                    (
                        f"💳 Payment Confirmed ({'Visa / Mastercard' if (info_row['payment_method'] or '') == 'visa' else 'Edahabia / CIB Card'} · {info_row['price_dzd'] or 4500} DZD via Chargily Pay): {info_row['full_name']} completed online registration & payment for '{info_row['title']}' — Course automatically UNLOCKED!",
                        info_row["full_name"],
                        info_row["title"],
                        int(record_id),
                        now_str,
                    ),
                )
                target_em = (info_row["contact_email"] or info_row["acct_email"] or "").strip()
                if target_em and "@" in target_em and tpl_pay_on["send_email"]:
                    email_to_send = (target_em, tpl_pay_on["email_subject"], tpl_pay_on["email_html"])
        elif source_table == "booking":
            conn.execute(
                "UPDATE course_bookings SET payment_status='approved' WHERE id=?",
                (int(record_id),),
            )
            b_row = conn.execute(
                """SELECT b.id, b.student_account_id, b.full_name, b.email, b.payment_method, a.contact_email,
                          s.schedule_label, s.course_type, s.days, s.start_time
                   FROM course_bookings b
                   JOIN course_schedules s ON s.id = b.schedule_id
                   LEFT JOIN student_accounts a ON a.id = b.student_account_id
                   WHERE b.id = ?""",
                (int(record_id),),
            ).fetchone()
            if b_row:
                tpl_pay_sc = render_notification_template(
                    "payment_approved_schedule",
                    {
                        "student_name": b_row["full_name"],
                        "course_name": b_row["schedule_label"],
                        "days": b_row["days"],
                        "time": b_row["start_time"],
                    },
                )
                if tpl_pay_sc["send_chat"] and tpl_pay_sc["chat_message"]:
                    conn.execute(
                        """INSERT INTO student_messages
                           (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                           VALUES (?, 0, ?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                        (int(record_id), b_row["student_account_id"], tpl_pay_sc["chat_message"], now_str),
                    )
                conn.execute(
                    """INSERT INTO admin_notifications
                       (message, student_name, course_type, course_name, source_table, record_id, is_read, created_at)
                       VALUES (?, ?, ?, ?, 'booking', ?, 0, ?)""",
                    (
                        f"💳 Payment Confirmed ({'Visa / Mastercard' if (b_row['payment_method'] or '') == 'visa' else 'Edahabia / CIB Card'} via Chargily Pay): {b_row['full_name']} completed online registration & payment for '{b_row['schedule_label']}' — Registration automatically UNLOCKED!",
                        b_row["full_name"],
                        b_row["course_type"],
                        b_row["schedule_label"],
                        int(record_id),
                        now_str,
                    ),
                )
                target_em = (b_row["email"] or b_row["contact_email"] or "").strip()
                if target_em and "@" in target_em and tpl_pay_sc["send_email"]:
                    email_to_send = (target_em, tpl_pay_sc["email_subject"], tpl_pay_sc["email_html"])
        conn.commit()
    if email_to_send:
        send_eli_email(email_to_send[0], email_to_send[1], email_to_send[2])


@app.route("/chargily/pay/<source_table>/<int:record_id>")
def chargily_start_checkout(source_table, record_id):
    """Create a Chargily Pay V2 checkout session for an existing booking or online registration and redirect the student."""
    if source_table not in {"online_reg", "booking"}:
        abort(404)
    cfg = get_chargily_settings()
    with get_db() as conn:
        if source_table == "online_reg":
            row = conn.execute(
                """SELECT r.*, a.full_name, a.phone, a.contact_email AS acct_email,
                          c.title AS course_title, c.price_dzd, c.original_price_dzd, c.monthly_price_dzd, c.session_price_dzd, c.hours_text, c.price_note
                   FROM online_course_registrations r
                   JOIN student_accounts a ON a.id = r.student_account_id
                   JOIN managed_courses c ON c.id = r.course_id
                   WHERE r.id = ?""",
                (record_id,),
            ).fetchone()
            if not row:
                abort(404)
            student_name = row["full_name"]
            student_email = row["contact_email"] or row["acct_email"] or ""
            student_phone = row["phone"] or ""
            course_title = row["course_title"]
            payment_method = row["payment_method"] or "edahabia"
            p_info = get_online_course_pricing_details(dict(row))
            amount_dzd = int(p_info["price_dzd"] or 4500)
        else:
            row = conn.execute(
                """SELECT b.*, s.schedule_label, s.course_title, s.course_type, s.schedule_kind,
                          s.custom_price_dzd, s.custom_original_price_dzd, s.custom_monthly_price_dzd, s.custom_session_price_dzd, s.custom_hours_text, s.custom_price_note
                   FROM course_bookings b
                   JOIN course_schedules s ON s.id = b.schedule_id
                   WHERE b.id = ?""",
                (record_id,),
            ).fetchone()
            if not row:
                abort(404)
            student_name = row["full_name"]
            student_email = row["email"] or ""
            student_phone = row["phone"] or ""
            course_title = row["course_title"] or row["schedule_label"]
            payment_method = row["payment_method"] or "edahabia"
            p_info = get_schedule_pricing_details(dict(row))
            amount_dzd = int(p_info["price_dzd"] or 6000)

    ok, url_or_err, _cid = create_chargily_v2_checkout(
        source_table=source_table,
        record_id=record_id,
        student_name=student_name,
        student_email=student_email,
        student_phone=student_phone,
        course_title=course_title,
        payment_method=payment_method,
        amount_dzd=amount_dzd,
        host_url=request.host_url,
    )
    if ok and url_or_err:
        return redirect(url_or_err)
    # In Test Mode (or when testing locally on 127.0.0.1 / without a live Chargily merchant key),
    # redirect to the interactive ELI Chargily Pay V2 Test Checkout Simulator so you can see & test Edahabia / CIB and Visa / Mastercard!
    if str(cfg.get("mode") or "test").strip().lower() == "test" or "127.0.0.1" in request.host_url or "localhost" in request.host_url:
        return redirect(url_for("chargily_test_simulator", source_table=source_table, record_id=record_id))
    flash(
        "Registration Saved Successfully!||Online card payment (Chargily Pay) is currently awaiting account activation. Your seat and registration are safely reserved — you can complete payment at ELI Institute reception or online once activated.",
        "register",
    )
    if source_table == "online_reg":
        return redirect(url_for("student_account"))
    return redirect(url_for("student_booking_detail", booking_id=record_id))


@app.route("/chargily/test-simulator/<source_table>/<int:record_id>", methods=["GET", "POST"])
def chargily_test_simulator(source_table, record_id):
    """Interactive Chargily Pay V2 Test Mode Checkout Simulator for Edahabia (DZD), CIB Bank Card (DZD), and optional Visa / Mastercard."""
    if source_table not in {"online_reg", "booking"}:
        abort(404)
    cfg = get_chargily_settings()
    with get_db() as conn:
        if source_table == "online_reg":
            row = conn.execute(
                """SELECT r.*, a.full_name, a.phone, a.contact_email AS acct_email,
                          c.title AS course_title, c.price_dzd, c.original_price_dzd, c.monthly_price_dzd, c.session_price_dzd, c.hours_text, c.price_note
                   FROM online_course_registrations r
                   JOIN student_accounts a ON a.id = r.student_account_id
                   JOIN managed_courses c ON c.id = r.course_id
                   WHERE r.id = ?""",
                (record_id,),
            ).fetchone()
            if not row:
                abort(404)
            student_name = row["full_name"]
            course_title = row["course_title"]
            payment_method = (request.args.get("method") or row["payment_method"] or "edahabia").strip().lower()
            p_info = get_online_course_pricing_details(dict(row))
        else:
            row = conn.execute(
                """SELECT b.*, s.schedule_label, s.course_title, s.course_type, s.schedule_kind,
                          s.custom_price_dzd, s.custom_original_price_dzd, s.custom_monthly_price_dzd, s.custom_session_price_dzd, s.custom_hours_text, s.custom_price_note
                   FROM course_bookings b
                   JOIN course_schedules s ON s.id = b.schedule_id
                   WHERE b.id = ?""",
                (record_id,),
            ).fetchone()
            if not row:
                abort(404)
            student_name = row["full_name"]
            course_title = f"{row['course_title'] or 'English Course'} — {row['schedule_label']}"
            payment_method = (request.args.get("method") or row["payment_method"] or "edahabia").strip().lower()
            p_info = get_schedule_pricing_details(dict(row))

    allowed_sim = {"edahabia", "cib", "visa"} if cfg.get("show_visa_payment") else {"edahabia", "cib"}
    if payment_method not in allowed_sim:
        payment_method = "edahabia"

    if request.method == "POST":
        sim_action = request.form.get("sim_action", "pay_success")
        chosen_method = request.form.get("payment_method", payment_method)
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sim_checkout_id = f"test_chk_{secrets.token_hex(6)}"
        with get_db() as conn:
            conn.execute(
                """INSERT INTO chargily_transactions
                   (checkout_id, source_table, record_id, student_name, payment_method, amount_dzd, status, checkout_url, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    sim_checkout_id,
                    source_table,
                    record_id,
                    student_name[:120],
                    chosen_method,
                    int(p_info["price_dzd"] or 4500),
                    "paid" if sim_action == "pay_success" else "failed",
                    request.url,
                    now_str,
                    now_str,
                ),
            )
            conn.commit()
        if sim_action == "pay_success":
            return redirect(url_for("chargily_return", status="success", source_table=source_table, record_id=record_id))
        else:
            return redirect(url_for("chargily_return", status="failed", source_table=source_table, record_id=record_id))

    content = render_template_string("""
    <style>
      .eli-ch-sim-shell {
        max-width: 960px;
        margin: 18px auto 44px;
        display: grid;
        grid-template-columns: minmax(280px, 0.88fr) minmax(0, 1.12fr);
        border-radius: 26px;
        overflow: hidden;
        background: #ffffff;
        border: 2px solid #dfd0f2;
        box-shadow: 0 24px 60px rgba(40, 16, 79, 0.16);
      }
      .eli-ch-sim-left {
        padding: 32px 28px;
        background: linear-gradient(145deg, #28104f 0%, #47257A 58%, #5e339e 100%);
        color: #ffffff;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
      }
      .eli-ch-sim-right {
        padding: 32px 34px;
        background: #ffffff;
        color: #28104f;
      }
      .eli-ch-method-tabs {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
        gap: 10px;
        margin-bottom: 22px;
      }
      .eli-ch-method-tab {
        padding: 12px 14px;
        border-radius: 14px;
        border: 2px solid #e4d6f5;
        background: #faf7ff;
        color: #47257A;
        font-weight: 850;
        font-size: 13px;
        cursor: pointer;
        text-align: center;
        transition: all 0.2s ease;
      }
      .eli-ch-method-tab.is-active {
        border-color: #47257A;
        background: #28104f;
        color: #ffde00;
        box-shadow: 0 8px 20px rgba(40, 16, 79, 0.15);
      }
      .eli-visual-card {
        padding: 20px 22px;
        border-radius: 18px;
        color: #ffffff;
        margin-bottom: 20px;
        position: relative;
        overflow: hidden;
        box-shadow: 0 12px 28px rgba(20, 8, 42, 0.18);
      }
      .eli-visual-card.is-edahabia {
        background: linear-gradient(135deg, #0f5132 0%, #198754 52%, #d4af37 100%);
        border: 2px solid #ffde00;
      }
      .eli-visual-card.is-cib {
        background: linear-gradient(135deg, #1e3a8a 0%, #0284c7 55%, #38bdf8 100%);
        border: 2px solid #bae6fd;
      }
      .eli-visual-card.is-visa {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 55%, #2563eb 100%);
        border: 2px solid #93c5fd;
      }
      @media (max-width: 820px) {
        .eli-ch-sim-shell { grid-template-columns: 1fr; }
      }
    </style>

    <div style="max-width:960px;margin:0 auto 12px;display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
      <span class="pill" style="background:#fff7d6;color:#785d00;border:1.5px solid #ffd84d;font-weight:900">
        🧪 CHARGILY PAY V2 · INTERACTIVE TEST MODE CHECKOUT
      </span>
      <a class="contact-link" href="{{ url_for('student_account') }}">← Return to Student Account</a>
    </div>

    <section class="eli-ch-sim-shell" aria-label="Chargily Pay V2 Test Checkout">
      <!-- Left Column: Order Summary & ELI Branding -->
      <aside class="eli-ch-sim-left">
        <div>
          <div style="display:flex;align-items:center;gap:12px;margin-bottom:22px">
            <img src="{{ url_for('static', filename='eli-logo.png') }}" alt="ELI Logo" style="width:54px;height:54px;object-fit:contain;background:#fff;border-radius:12px;padding:3px">
            <div>
              <strong style="display:block;font-size:19px;letter-spacing:1px;color:#fff">ELI INSTITUTE</strong>
              <small style="color:#ffde00;font-weight:800;letter-spacing:1.4px">SECURE ONLINE CHECKOUT</small>
            </div>
          </div>

          <span style="display:inline-block;padding:4px 11px;border-radius:999px;background:rgba(255,222,0,0.2);color:#ffde00;font-size:11px;font-weight:900;margin-bottom:10px">
            ORDER SUMMARY · TEST MODE
          </span>
          <h2 style="color:#fff;margin:0 0 8px;font-size:22px">{{ course_title }}</h2>
          <p style="color:rgba(255,255,255,0.88);font-size:14px;margin:0 0 20px">Student: <strong>{{ student_name }}</strong></p>

          <div style="padding:18px;border-radius:18px;background:rgba(255,255,255,0.10);border:1px solid rgba(255,255,255,0.22);margin-bottom:18px">
            {% if p_info.has_discount %}
              <div style="font-size:13px;color:#fda4af;margin-bottom:4px">
                <s>{{ p_info.original_price_dzd }} DZD{% if p_info.monthly_price_dzd %} ({{ p_info.monthly_price_dzd }} DZD / Month){% endif %}</s>
                <span class="pill" style="background:#f20b59;color:#fff;font-size:10px;padding:2px 8px;margin-left:6px">🔥 -{{ p_info.discount_pct }}% OFF</span>
              </div>
            {% endif %}
            <small style="display:block;color:rgba(255,255,255,0.8);font-size:11px;text-transform:uppercase;font-weight:800">Total Amount to Pay</small>
            <strong id="sim-amount-primary" style="display:block;font-size:32px;color:#ffde00;font-weight:900;margin-top:2px">
              {% if payment_method == 'visa' and cfg.show_visa_payment %}
                ${{ p_info.price_usd }} USD <span style="font-size:16px;color:#fff">/ €{{ p_info.price_eur }} EUR</span>
              {% else %}
                {{ p_info.price_dzd }} DZD
              {% endif %}
            </strong>
            <small id="sim-amount-secondary" style="display:block;color:#dcfce7;font-size:12.5px;font-weight:750;margin-top:4px">
              {% if payment_method == 'visa' and cfg.show_visa_payment %}
                Equivalent to {{ p_info.price_dzd }} DZD
              {% elif cfg.show_visa_payment %}
                International Visa Equivalent: ${{ p_info.price_usd }} USD · €{{ p_info.price_eur }} EUR
              {% else %}
                Official Algerian Dinar Tuition (Chargily Pay)
              {% endif %}
            </small>
          </div>
        </div>

        <div style="font-size:12px;color:rgba(255,255,255,0.8);line-height:1.6;border-top:1px solid rgba(255,255,255,0.18);padding-top:14px">
          🔒 <strong>Powered by Chargily Pay V2 (Test Sandbox)</strong><br>
          In Test Mode, no real money is charged. Click <em>"Confirm &amp; Simulate Successful Payment"</em> on the right to see how the course unlocks automatically!
        </div>
      </aside>

      <!-- Right Column: Interactive Edahabia, CIB & Optional Visa Form -->
      <div class="eli-ch-sim-right">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:14px">
          <h3 style="margin:0;color:#28104f;font-size:20px">Select Payment Card Type</h3>
          <span class="pill" style="background:#e9f8ef;color:#176b3a;font-size:11.5px">● Sandbox Ready</span>
        </div>

        <div class="eli-ch-method-tabs" role="tablist">
          <button type="button" id="tab-btn-edahabia" class="eli-ch-method-tab {{ 'is-active' if payment_method == 'edahabia' else '' }}" onclick="window.switchSimMethod('edahabia')">
            💳 Edahabia Card (DZD)
          </button>
          <button type="button" id="tab-btn-cib" class="eli-ch-method-tab {{ 'is-active' if payment_method == 'cib' else '' }}" onclick="window.switchSimMethod('cib')">
            🏦 CIB Bank Card (DZD)
          </button>
          {% if cfg.show_visa_payment %}
          <button type="button" id="tab-btn-visa" class="eli-ch-method-tab {{ 'is-active' if payment_method == 'visa' else '' }}" onclick="window.switchSimMethod('visa')">
            🌍 Visa / Mastercard ($ / €)
          </button>
          {% endif %}
        </div>

        <!-- Visual Card Preview -->
        <div id="sim-visual-card" class="eli-visual-card {{ 'is-visa' if payment_method == 'visa' else ('is-cib' if payment_method == 'cib' else 'is-edahabia') }}">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:18px">
            <span id="sim-card-issuer" style="font-size:12px;font-weight:900;letter-spacing:1.2px;text-transform:uppercase">
              {{ 'INTERNATIONAL VISA / MASTERCARD' if payment_method == 'visa' else ('SATIM · CARTE INTERBANCAIRE (CIB)' if payment_method == 'cib' else 'ALGÉRIE POSTE · CARTE EDAHABIA') }}
            </span>
            <span id="sim-card-badge" style="padding:4px 10px;border-radius:8px;background:rgba(255,255,255,0.22);font-size:11.5px;font-weight:900">
              {{ 'VISA / MC' if payment_method == 'visa' else ('CIB · DZD' if payment_method == 'cib' else 'EDAHABIA · DZD') }}
            </span>
          </div>
          <div id="sim-card-number-display" style="font-size:21px;font-weight:900;letter-spacing:2.5px;margin-bottom:16px;font-family:monospace">
            {{ '4242 •••• •••• 4242' if payment_method == 'visa' else ('5021 •••• •••• 8841' if payment_method == 'cib' else '6280 •••• •••• 0019') }}
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;font-size:12px;opacity:0.92">
            <span>CARDHOLDER: <strong>{{ student_name|upper }}</strong></span>
            <span>EXP: <strong>12/28</strong></span>
          </div>
        </div>

        <form method="post">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="payment_method" id="sim-method-input" value="{{ payment_method }}">

          <div class="field" style="margin-bottom:12px">
            <label id="sim-num-label">
              {{ 'Visa / Mastercard Number (Test Card Pre-filled)' if payment_method == 'visa' else ('CIB Bank Card Number (16 Digits — Test Card Pre-filled)' if payment_method == 'cib' else 'Edahabia Card Number (16 Digits — Test Card Pre-filled)') }}
            </label>
            <input type="text" id="sim-num-input" value="{{ '4242 4242 4242 4242' if payment_method == 'visa' else ('5021 7700 1234 8841' if payment_method == 'cib' else '6280 5901 2345 0019') }}" maxlength="24" required style="font-family:monospace;font-weight:800;letter-spacing:1px">
          </div>

          <div class="grid" style="grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px">
            <div class="field" style="margin:0">
              <label>Expiration Date</label>
              <input type="text" value="12/28" maxlength="7" required>
            </div>
            <div class="field" style="margin:0">
              <label id="sim-cvv-label">{{ 'CVV (3 Digits)' if payment_method == 'visa' else 'CVC2 / CVV2 (Back of Card)' }}</label>
              <input type="text" value="123" maxlength="4" required>
            </div>
          </div>

          <div class="field" style="margin-bottom:18px">
            <label>Cardholder Full Name</label>
            <input type="text" value="{{ student_name }}" required>
          </div>

          <div style="display:grid;gap:10px">
            <button type="submit" name="sim_action" value="pay_success" id="sim-pay-btn" class="btn btn-yellow full" style="min-height:50px;font-size:15px;color:#28104f">
              {% if payment_method == 'visa' and cfg.show_visa_payment %}
                ✓ Confirm Test Visa Payment (${{ p_info.price_usd }} USD / €{{ p_info.price_eur }} EUR) &amp; Unlock Course →
              {% elif payment_method == 'cib' %}
                ✓ Confirm Test CIB Payment ({{ p_info.price_dzd }} DZD) &amp; Unlock Course →
              {% else %}
                ✓ Confirm Test Edahabia Payment ({{ p_info.price_dzd }} DZD) &amp; Unlock Course →
              {% endif %}
            </button>
            <button type="submit" name="sim_action" value="pay_cancel" class="btn full" style="min-height:42px;font-size:13px;background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df;box-shadow:none">
              ✕ Simulate Cancelled / Failed Payment
            </button>
          </div>
        </form>
      </div>
    </section>

    <script>
      window.switchSimMethod = function(m) {
        const tabEd = document.getElementById('tab-btn-edahabia');
        const tabCib = document.getElementById('tab-btn-cib');
        const tabVi = document.getElementById('tab-btn-visa');
        const vCard = document.getElementById('sim-visual-card');
        const issuer = document.getElementById('sim-card-issuer');
        const badge = document.getElementById('sim-card-badge');
        const numDisp = document.getElementById('sim-card-number-display');
        const numLbl = document.getElementById('sim-num-label');
        const numInp = document.getElementById('sim-num-input');
        const mInp = document.getElementById('sim-method-input');
        const payBtn = document.getElementById('sim-pay-btn');
        const amtPri = document.getElementById('sim-amount-primary');
        const amtSec = document.getElementById('sim-amount-secondary');
        const showVisa = {{ 'true' if cfg.show_visa_payment else 'false' }};

        mInp.value = m;
        [tabEd, tabCib, tabVi].forEach(el => { if (el) el.classList.remove('is-active'); });

        if (m === 'visa' && showVisa) {
          if (tabVi) tabVi.classList.add('is-active');
          vCard.className = 'eli-visual-card is-visa';
          issuer.textContent = 'INTERNATIONAL VISA / MASTERCARD';
          badge.textContent = 'VISA / MC';
          numDisp.textContent = '4242 •••• •••• 4242';
          numLbl.textContent = 'Visa / Mastercard Number (Test Card Pre-filled)';
          numInp.value = '4242 4242 4242 4242';
          amtPri.innerHTML = '${{ p_info.price_usd }} USD <span style="font-size:16px;color:#fff">/ €{{ p_info.price_eur }} EUR</span>';
          amtSec.textContent = 'Equivalent to {{ p_info.price_dzd }} DZD';
          payBtn.innerHTML = '✓ Confirm Test Visa Payment (${{ p_info.price_usd }} USD / €{{ p_info.price_eur }} EUR) & Unlock Course →';
        } else if (m === 'cib') {
          if (tabCib) tabCib.classList.add('is-active');
          vCard.className = 'eli-visual-card is-cib';
          issuer.textContent = 'SATIM · CARTE INTERBANCAIRE (CIB)';
          badge.textContent = 'CIB · DZD';
          numDisp.textContent = '5021 •••• •••• 8841';
          numLbl.textContent = 'CIB Bank Card Number (16 Digits — Test Card Pre-filled)';
          numInp.value = '5021 7700 1234 8841';
          amtPri.textContent = '{{ p_info.price_dzd }} DZD';
          amtSec.textContent = showVisa ? 'International Visa Equivalent: ${{ p_info.price_usd }} USD · €{{ p_info.price_eur }} EUR' : 'Official Algerian Dinar Tuition (Chargily Pay)';
          payBtn.innerHTML = '✓ Confirm Test CIB Payment ({{ p_info.price_dzd }} DZD) & Unlock Course →';
        } else {
          if (tabEd) tabEd.classList.add('is-active');
          vCard.className = 'eli-visual-card is-edahabia';
          issuer.textContent = 'ALGÉRIE POSTE · CARTE EDAHABIA';
          badge.textContent = 'EDAHABIA · DZD';
          numDisp.textContent = '6280 •••• •••• 0019';
          numLbl.textContent = 'Edahabia Card Number (16 Digits — Test Card Pre-filled)';
          numInp.value = '6280 5901 2345 0019';
          amtPri.textContent = '{{ p_info.price_dzd }} DZD';
          amtSec.textContent = showVisa ? 'International Visa Equivalent: ${{ p_info.price_usd }} USD · €{{ p_info.price_eur }} EUR' : 'Official Algerian Dinar Tuition (Chargily Pay)';
          payBtn.innerHTML = '✓ Confirm Test Edahabia Payment ({{ p_info.price_dzd }} DZD) & Unlock Course →';
        }
      };
    </script>
    """, cfg=cfg, student_name=student_name, course_title=course_title, payment_method=payment_method, p_info=p_info, csrf_token_value=get_csrf_token())
    return page("Chargily Pay V2 · Test Checkout", content)


@app.route("/chargily/return")
def chargily_return():
    """Return URL after student completes or cancels payment on Chargily Pay V2."""
    import urllib.request
    status = (request.args.get("status") or "").strip().lower()
    source_table = (request.args.get("source_table") or "").strip()
    record_id = request.args.get("record_id", type=int) or 0
    checkout_id = (request.args.get("checkout_id") or "").strip()

    cfg = get_chargily_settings()
    secret_key = (cfg.get("secret_key") or "").strip()
    mode = (cfg.get("mode") or "test").strip().lower()
    base_api = "https://pay.chargily.net/test/api/v2" if mode == "test" else "https://pay.chargily.net/api/v2"

    verified_paid = False
    if checkout_id and secret_key:
        try:
            req = urllib.request.Request(
                f"{base_api}/checkouts/{checkout_id}",
                headers={"Authorization": f"Bearer {secret_key}", "Accept": "application/json", "User-Agent": "ELI-Institute-Biskra/2.0"},
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                cdata = json.loads(resp.read().decode("utf-8"))
                if str(cdata.get("status") or "").lower() == "paid":
                    verified_paid = True
        except Exception:
            pass
    elif status == "success" and mode == "test":
        verified_paid = True

    if verified_paid and source_table in {"online_reg", "booking"} and record_id:
        with get_db() as conn:
            conn.execute(
                "UPDATE chargily_transactions SET status='paid', updated_at=? WHERE source_table=? AND record_id=?",
                (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), source_table, record_id),
            )
            conn.commit()
        _unlock_student_record_after_chargily_payment(source_table, record_id)
        flash("🎉 Payment Confirmed via Chargily Pay!||Your course access has been unlocked automatically.", "success")
    elif status == "failed":
        flash("Payment was cancelled or not completed. You can retry payment anytime from your Student Account or pay at ELI Institute.", "info")
    else:
        flash("Thank you! Your payment is being processed by Chargily Pay.", "info")

    if verified_paid and source_table in {"online_reg", "booking"} and record_id:
        session["recent_reg_token"] = f"{source_table}:{record_id}"
        return redirect(url_for("registration_success_page", source_table=source_table, record_id=record_id))
    if source_table == "booking" and record_id:
        return redirect(url_for("student_booking_detail", booking_id=record_id))
    return redirect(url_for("student_account"))


@app.route("/chargily/webhook", methods=["POST"])
def chargily_webhook():
    """Chargily Pay V2 Webhook receiver (verifies HMAC-SHA256 signature and unlocks course automatically on checkout.paid)."""
    import hmac
    import hashlib
    cfg = get_chargily_settings()
    secret_key = (cfg.get("secret_key") or "").strip()
    raw_body = request.get_data() or b""
    sig_header = (request.headers.get("signature") or "").strip()

    if secret_key and sig_header:
        computed_sig = hmac.new(secret_key.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(computed_sig.lower(), sig_header.lower()):
            return {"ok": False, "error": "Invalid signature"}, 403

    try:
        payload = json.loads(raw_body.decode("utf-8") or "{}")
    except Exception:
        return {"ok": False}, 400

    event_type = str(payload.get("type") or "").lower()
    data = payload.get("data") or {}
    metadata = data.get("metadata") or {}
    source_table = str(metadata.get("source_table") or "")
    record_id = int(metadata.get("record_id") or 0) if str(metadata.get("record_id") or "").isdigit() else 0
    checkout_id = str(data.get("id") or "")

    if event_type == "checkout.paid" and source_table in {"online_reg", "booking"} and record_id:
        with get_db() as conn:
            conn.execute(
                "UPDATE chargily_transactions SET status='paid', updated_at=? WHERE checkout_id=? OR (source_table=? AND record_id=?)",
                (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), checkout_id, source_table, record_id),
            )
            conn.commit()
        _unlock_student_record_after_chargily_payment(source_table, record_id)

    return {"ok": True}, 200



@app.route("/admin/study-journey-cards", methods=["GET", "POST"])
@admin_required
def admin_study_journey_cards():
    """Complete Admin Studio to edit all images, titles, badges, descriptions, bullet perks, and buttons
    for:
      1. Study Format Cards: Online Courses, In-Class Courses, Live Courses (including Adults, Teens & Kids photos)
      2. Starting Point Cards: Start from the Beginning (A0) & Start by Taking a Placement Test
      3. Class Style Cards: Individual (1-to-1) & Group Classes (for In-Class & Live)
    """
    upload_dir = os.path.join(BASE_DIR, "static", "course-options", "custom")
    os.makedirs(upload_dir, exist_ok=True)
    allowed_exts = {".jpg", ".jpeg", ".png", ".webp", ".gif"}

    if request.method == "POST":
        card_key = (request.form.get("card_key") or "").strip()
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with get_db() as conn:
            row = conn.execute("SELECT * FROM journey_option_cards WHERE card_key=?", (card_key,)).fetchone()
            if not row:
                flash("Card not found.", "error")
                return redirect(url_for("admin_study_journey_cards"))
            existing = dict(row)

            badge_text = (request.form.get("badge_text") or "").strip()[:140]
            title = (request.form.get("title") or "").strip()[:140] or existing["title"]
            description = (request.form.get("description") or "").strip()[:1200]
            perks_text = (request.form.get("perks_text") or "").strip()[:2000]
            cta_text = (request.form.get("cta_text") or "").strip()[:120]

            def _process_image_upload(file_field, remove_flag, current_val, default_fallback):
                if request.form.get(remove_flag) == "1":
                    if current_val and current_val != default_fallback:
                        delete_local_static_file(current_val)
                    return default_fallback
                up = request.files.get(file_field)
                if up and up.filename:
                    ext = os.path.splitext(secure_filename(up.filename))[1].lower()
                    if ext not in allowed_exts:
                        raise ValueError("Please upload JPG, PNG, WEBP, or GIF images only.")
                    stored = f"{card_key}_{file_field}_{uuid.uuid4().hex[:10]}{ext}"
                    up.save(os.path.join(upload_dir, stored))
                    new_rel = f"course-options/custom/{stored}"
                    if current_val and current_val != new_rel:
                        delete_local_static_file(current_val)
                    return new_rel
                return current_val

            default_map = {
                "online": ("course-options/adults-online.jpg", "course-options/adults-online.jpg", "course-options/teens-online.jpg", "course-options/kids-online.jpg"),
                "in-class": ("course-options/adults-inclass.jpg", "course-options/adults-inclass.jpg", "course-options/teens-inclass.jpg", "course-options/kids-inclass.jpg"),
                "live": ("course-options/adults-live.jpg", "course-options/adults-live.jpg", "course-options/teens-live.jpg", "course-options/kids-live.jpg"),
                "start_beginning": ("course-options/start-from-beginning.jpg", "", "", ""),
                "take_test": ("course-options/take-a-test.jpg", "", "", ""),
                "inclass_individual": ("course-options/adults-inclass-individual.jpg", "course-options/adults-inclass-individual.jpg", "course-options/teens-inclass-individual.jpg", "course-options/kids-inclass-individual.jpg"),
                "inclass_group": ("course-options/adults-inclass-group.jpg", "course-options/adults-inclass-group.jpg", "course-options/teens-inclass-group.jpg", "course-options/kids-inclass-group.jpg"),
                "live_individual": ("course-options/live-individual.jpg", "course-options/live-individual.jpg", "course-options/live-individual.jpg", "course-options/live-individual.jpg"),
                "live_group": ("course-options/live-group.jpg", "course-options/live-group.jpg", "course-options/live-group.jpg", "course-options/live-group.jpg"),
            }
            def_main, def_ad, def_te, def_ki = default_map.get(card_key, ("", "", "", ""))
            age_cards = {"online", "in-class", "live", "inclass_individual", "inclass_group", "live_individual", "live_group"}

            try:
                new_image_path = _process_image_upload("image_file", "remove_image_file", existing.get("image_path") or def_main, def_main)
                new_adults_img = _process_image_upload("adults_image_file", "remove_adults_image", existing.get("adults_image") or def_ad, def_ad) if card_key in age_cards else existing.get("adults_image", "")
                new_teens_img = _process_image_upload("teens_image_file", "remove_teens_image", existing.get("teens_image") or def_te, def_te) if card_key in age_cards else existing.get("teens_image", "")
                new_kids_img = _process_image_upload("kids_image_file", "remove_kids_image", existing.get("kids_image") or def_ki, def_ki) if card_key in age_cards else existing.get("kids_image", "")
                if card_key in age_cards and new_adults_img:
                    new_image_path = new_adults_img
            except ValueError as exc:
                flash(str(exc), "error")
                return redirect(url_for("admin_study_journey_cards") + f"#card-{card_key}")

            conn.execute(
                """UPDATE journey_option_cards
                   SET badge_text=?, title=?, description=?, perks_text=?, cta_text=?,
                       image_path=?, adults_image=?, teens_image=?, kids_image=?, updated_at=?
                   WHERE card_key=?""",
                (
                    badge_text, title, description, perks_text, cta_text,
                    new_image_path, new_adults_img, new_teens_img, new_kids_img, now_str, card_key
                ),
            )
            conn.commit()
        flash(f"✓ Updated '{title}' card image and content across the entire website!", "success")
        return redirect(url_for("admin_study_journey_cards") + f"#card-{card_key}")

    with get_db() as conn:
        all_cards = [dict(r) for r in conn.execute("SELECT * FROM journey_option_cards").fetchall()]

    order_keys = [
        "online", "in-class", "live",
        "start_beginning", "take_test",
        "inclass_individual", "inclass_group", "live_individual", "live_group"
    ]
    cards_by_key = {c["card_key"]: c for c in all_cards}
    format_cards = [cards_by_key[k] for k in ["online", "in-class", "live"] if k in cards_by_key]
    start_cards = [cards_by_key[k] for k in ["start_beginning", "take_test"] if k in cards_by_key]
    kind_cards = [cards_by_key[k] for k in ["inclass_individual", "inclass_group", "live_individual", "live_group"] if k in cards_by_key]

    content = render_template_string("""
    <section class="hero">
      <div class="kicker">🖼️ Admin · Complete Study Format &amp; Starting Cards Studio</div>
      <h1>Manage Online, In-Class, Live &amp; Starting Point Cards</h1>
      <p>Customize every image, title, badge, description, bullet point, and button for <strong>Online Courses</strong>, <strong>In-Class Courses</strong>, <strong>Live Courses</strong>, <strong>Start from the Beginning</strong>, <strong>Start by Taking a Test</strong>, and <strong>Individual / Group</strong> cards.</p>
      <div class="actions" style="display:flex;gap:10px;flex-wrap:wrap">
        <a class="btn btn-yellow" href="#section-formats" style="color:#28104f">1. Online, In-Class &amp; Live Cards ↓</a>
        <a class="btn btn-yellow" href="#section-starting" style="color:#28104f">2. Start from Beginning &amp; Take a Test ↓</a>
        <a class="btn btn-purple" href="#section-kinds" style="border:1px solid rgba(255,255,255,.35)">3. Individual &amp; Group Cards ↓</a>
        <a class="btn btn-purple" href="{{ url_for('admin_homepage') }}" style="border:1px solid rgba(255,255,255,.35)">← Back to Site Manager</a>
      </div>
    </section>

    <!-- SECTION 1: ONLINE, IN-CLASS, LIVE STUDY FORMAT CARDS -->
    <section class="card" id="section-formats" style="margin-top:24px;border:2px solid #e4d6f5">
      <div class="kicker">1. STUDY FORMAT CARDS (ONLINE · IN-CLASS · LIVE)</div>
      <h2 style="margin:4px 0 6px">Edit Online, In-Class &amp; Live Cards (Images &amp; Content)</h2>
      <p class="muted" style="margin:0 0 20px">Upload custom images for Adults, Teens, and Kids (or a shared image) and edit the titles, top badges, descriptions, bullet points, and button texts.</p>

      <div style="display:grid;gap:24px">
        {% for c in format_cards %}
        <article id="card-{{ c.card_key }}" style="padding:22px;border-radius:20px;background:#faf7ff;border:1.5px solid #dfd0f2">
          <form method="post" enctype="multipart/form-data" style="margin:0">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
            <input type="hidden" name="card_key" value="{{ c.card_key }}">

            <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:14px;padding-bottom:10px;border-bottom:1px solid #e6daf5">
              <div>
                <span class="pill" style="background:#28104f;color:#ffde00;font-weight:900">{{ c.card_key|upper }} FORMAT</span>
                <strong style="font-size:19px;color:#28104f;margin-left:8px">{{ c.title }}</strong>
              </div>
              <button type="submit" class="btn btn-yellow" style="color:#28104f;padding:9px 20px;min-height:38px">💾 Save {{ c.title }} ✓</button>
            </div>

            <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:14px">
              <div class="field" style="margin:0">
                <label>Card Title *</label>
                <input type="text" name="title" required value="{{ c.title }}">
              </div>
              <div class="field" style="margin:0">
                <label>Top Pill Badge Text</label>
                <input type="text" name="badge_text" value="{{ c.badge_text }}">
              </div>
              <div class="field" style="grid-column:1/-1;margin:0">
                <label>Card Description *</label>
                <textarea name="description" rows="2" required>{{ c.description }}</textarea>
              </div>
              <div class="field" style="margin:0">
                <label>Feature Bullet Points (One per line)</label>
                <textarea name="perks_text" rows="3">{{ c.perks_text }}</textarea>
              </div>
              <div class="field" style="margin:0">
                <label>Button / Call-to-Action Label</label>
                <input type="text" name="cta_text" value="{{ c.cta_text }}">
              </div>
            </div>

            <!-- 3 Age-Group Photo Uploads (Adults, Teens, Kids) -->
            <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:16px">
              {% for grp_key, grp_label, img_col, rem_name in [
                ('adults', 'Adults Photo (15+)', c.adults_image or c.image_path, 'remove_adults_image'),
                ('teens', 'Teens Photo (10–14)', c.teens_image or c.image_path, 'remove_teens_image'),
                ('kids', 'Kids Photo (5–9)', c.kids_image or c.image_path, 'remove_kids_image')
              ] %}
              <div style="padding:12px;border-radius:14px;background:#fff;border:1.5px solid #e4d6f5">
                <strong style="display:block;font-size:13px;color:#47257A;margin-bottom:8px">🖼️ {{ grp_label }}</strong>
                {% if img_col %}
                  <img src="{{ url_for('static', filename=img_col) }}" alt="{{ grp_label }}" style="width:100%;height:140px;object-fit:cover;border-radius:10px;margin-bottom:8px;border:1px solid #eadff4">
                {% endif %}
                <input type="file" name="{{ grp_key }}_image_file" accept=".jpg,.jpeg,.png,.webp,.gif" style="font-size:12px;padding:6px;width:100%;border:1px solid #d9d0e9;border-radius:9px">
                <input type="hidden" name="{{ rem_name }}" id="rem-{{ c.card_key }}-{{ grp_key }}" value="0">
                <button type="button" onclick="document.getElementById('rem-{{ c.card_key }}-{{ grp_key }}').value='1'; this.textContent='✓ Will reset on Save';" style="margin-top:6px;border:1px solid #ffd8df;background:#fff0f2;color:#a20a3b;border-radius:8px;padding:4px 9px;font-size:11px;font-weight:800;cursor:pointer">↺ Reset Default Photo</button>
              </div>
              {% endfor %}
            </div>
          </form>
        </article>
        {% endfor %}
      </div>
    </section>

    <!-- SECTION 2: START FROM THE BEGINNING & START BY TAKING A TEST CARDS -->
    <section class="card" id="section-starting" style="margin-top:26px;border:2px solid #e4d6f5">
      <div class="kicker">2. STARTING POINT CARDS (START FROM BEGINNING · TAKE A TEST)</div>
      <h2 style="margin:4px 0 6px">Edit "Start from the Beginning" &amp; "Start by Taking a Test" Cards</h2>
      <p class="muted" style="margin:0 0 20px">Replace the photos, titles, badges, descriptions, bullet points, and buttons shown when students choose how to begin.</p>

      <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:20px">
        {% for c in start_cards %}
        <article id="card-{{ c.card_key }}" style="padding:20px;border-radius:20px;background:#faf7ff;border:1.5px solid #dfd0f2">
          <form method="post" enctype="multipart/form-data" style="margin:0">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
            <input type="hidden" name="card_key" value="{{ c.card_key }}">

            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:12px">
              <span class="pill" style="background:#47257A;color:#ffde00;font-weight:900">{{ 'START FROM BEGINNING' if c.card_key == 'start_beginning' else 'TAKE A PLACEMENT TEST' }}</span>
              <button type="submit" class="btn btn-yellow" style="color:#28104f;padding:8px 16px;min-height:36px;font-size:13px">💾 Save Card ✓</button>
            </div>

            {% if c.image_path %}
              <img src="{{ url_for('static', filename=c.image_path) }}" alt="{{ c.title }}" style="width:100%;height:190px;object-fit:cover;border-radius:14px;margin-bottom:12px;border:1.5px solid #e4d6f5">
            {% endif %}

            <div class="field" style="margin-bottom:10px">
              <label>Upload New Card Photo (JPG, PNG, WEBP)</label>
              <input type="file" name="image_file" accept=".jpg,.jpeg,.png,.webp,.gif" style="background:#fff;padding:8px;border:1px solid #d9d0e9;border-radius:10px;width:100%">
              <input type="hidden" name="remove_image_file" id="rem-{{ c.card_key }}" value="0">
              <button type="button" onclick="document.getElementById('rem-{{ c.card_key }}').value='1'; this.textContent='✓ Will reset on Save';" style="margin-top:6px;border:1px solid #ffd8df;background:#fff0f2;color:#a20a3b;border-radius:8px;padding:4px 9px;font-size:11px;font-weight:800;cursor:pointer">↺ Reset Default Photo</button>
            </div>

            <div class="field" style="margin-bottom:10px">
              <label>Top Badge Text</label>
              <input type="text" name="badge_text" value="{{ c.badge_text }}">
            </div>
            <div class="field" style="margin-bottom:10px">
              <label>Card Title *</label>
              <input type="text" name="title" required value="{{ c.title }}">
            </div>
            <div class="field" style="margin-bottom:10px">
              <label>Description *</label>
              <textarea name="description" rows="2" required>{{ c.description }}</textarea>
            </div>
            <div class="field" style="margin-bottom:10px">
              <label>Checkmark Bullet Points (One per line)</label>
              <textarea name="perks_text" rows="3">{{ c.perks_text }}</textarea>
            </div>
            <div class="field" style="margin:0">
              <label>Button Text</label>
              <input type="text" name="cta_text" value="{{ c.cta_text }}">
            </div>
          </form>
        </article>
        {% endfor %}
      </div>
    </section>

    <!-- SECTION 3: INDIVIDUAL & GROUP CLASS STYLE CARDS (IN-CLASS & LIVE) -->
    <section class="card" id="section-kinds" style="margin-top:26px;border:2px solid #e4d6f5">
      <div class="kicker">3. CLASS STYLE CARDS (INDIVIDUAL 1-TO-1 · GROUP CLASSES)</div>
      <h2 style="margin:4px 0 6px">Edit Individual &amp; Group Cards (In-Class &amp; Live)</h2>
      <p class="muted" style="margin:0 0 20px">Customize the photos, titles, descriptions, and buttons when students choose between Individual (1-to-1) and Group classes.</p>

      <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:20px">
        {% for c in kind_cards %}
        <article id="card-{{ c.card_key }}" style="padding:20px;border-radius:20px;background:#faf7ff;border:1.5px solid #dfd0f2">
          <form method="post" enctype="multipart/form-data" style="margin:0">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
            <input type="hidden" name="card_key" value="{{ c.card_key }}">

            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:12px">
              <span class="pill" style="background:#28104f;color:#ffde00;font-weight:900">{{ c.card_key|replace('_', ' ')|upper }}</span>
              <button type="submit" class="btn btn-yellow" style="color:#28104f;padding:8px 16px;min-height:36px;font-size:13px">💾 Save Card ✓</button>
            </div>

            <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-bottom:12px">
              {% for grp_key, grp_label, img_col, rem_name in [
                ('adults', 'Adults (15+)', c.adults_image or c.image_path, 'remove_adults_image'),
                ('teens', 'Teens (10–14)', c.teens_image or c.image_path, 'remove_teens_image'),
                ('kids', 'Kids (5–9)', c.kids_image or c.image_path, 'remove_kids_image')
              ] %}
              <div style="padding:10px;border-radius:12px;background:#fff;border:1.5px solid #e4d6f5">
                <strong style="display:block;font-size:12px;color:#47257A;margin-bottom:6px">🖼️ {{ grp_label }}</strong>
                {% if img_col %}
                  <img src="{{ url_for('static', filename=img_col) }}" alt="{{ grp_label }}" style="width:100%;height:115px;object-fit:cover;border-radius:8px;margin-bottom:6px;border:1px solid #eadff4">
                {% endif %}
                <input type="file" name="{{ grp_key }}_image_file" accept=".jpg,.jpeg,.png,.webp,.gif" style="font-size:11px;padding:5px;width:100%;border:1px solid #d9d0e9;border-radius:8px">
                <input type="hidden" name="{{ rem_name }}" id="rem-{{ c.card_key }}-{{ grp_key }}" value="0">
                <button type="button" onclick="document.getElementById('rem-{{ c.card_key }}-{{ grp_key }}').value='1'; this.textContent='✓ Will reset on Save';" style="margin-top:5px;border:1px solid #ffd8df;background:#fff0f2;color:#a20a3b;border-radius:7px;padding:3px 7px;font-size:10.5px;font-weight:800;cursor:pointer">↺ Reset Default</button>
              </div>
              {% endfor %}
            </div>

            <div class="field" style="margin-bottom:10px">
              <label>Top Badge Text</label>
              <input type="text" name="badge_text" value="{{ c.badge_text }}">
            </div>
            <div class="field" style="margin-bottom:10px">
              <label>Card Title *</label>
              <input type="text" name="title" required value="{{ c.title }}">
            </div>
            <div class="field" style="margin-bottom:10px">
              <label>Description *</label>
              <textarea name="description" rows="2" required>{{ c.description }}</textarea>
            </div>
            <div class="field" style="margin-bottom:10px">
              <label>Bullet Points (One per line)</label>
              <textarea name="perks_text" rows="2">{{ c.perks_text }}</textarea>
            </div>
            <div class="field" style="margin:0">
              <label>Button Text</label>
              <input type="text" name="cta_text" value="{{ c.cta_text }}">
            </div>
          </form>
        </article>
        {% endfor %}
      </div>
    </section>
    """, format_cards=format_cards, start_cards=start_cards, kind_cards=kind_cards, csrf_token_value=get_csrf_token())
    return page("Manage Study Format & Starting Cards", content)


@app.route("/admin/legal-settings", methods=["GET", "POST"])
@admin_required
def admin_legal_settings():
    """Admin editor for the bilingual (English & Arabic) Terms of Service & Privacy Policy page."""
    if request.method == "POST":
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with get_db() as conn:
            conn.execute(
                """UPDATE legal_pages_settings
                   SET hero_badge=?, hero_title=?, hero_subtitle=?,
                       en_terms_heading=?, en_terms_body=?,
                       en_privacy_heading=?, en_privacy_body=?,
                       ar_terms_heading=?, ar_terms_body=?,
                       ar_privacy_heading=?, ar_privacy_body=?,
                       show_legal_id_box=?, show_legal_en=?, show_legal_ar=?,
                       en_id_institution=?, en_id_address=?, en_id_phones=?, en_id_email=?,
                       ar_id_institution=?, ar_id_address=?, ar_id_phones=?, ar_id_email=?,
                       updated_at=?
                   WHERE id = 1""",
                (
                    (request.form.get("hero_badge") or "").strip()[:140] or "⚖️ ALGERIAN LAW 18-05 & 18-07 COMPLIANT",
                    (request.form.get("hero_title") or "").strip()[:180] or "Terms of Service & Privacy Policy",
                    (request.form.get("hero_subtitle") or "").strip()[:400],
                    (request.form.get("en_terms_heading") or "").strip()[:200],
                    (request.form.get("en_terms_body") or "").strip()[:12000],
                    (request.form.get("en_privacy_heading") or "").strip()[:200],
                    (request.form.get("en_privacy_body") or "").strip()[:12000],
                    (request.form.get("ar_terms_heading") or "").strip()[:200],
                    (request.form.get("ar_terms_body") or "").strip()[:12000],
                    (request.form.get("ar_privacy_heading") or "").strip()[:200],
                    (request.form.get("ar_privacy_body") or "").strip()[:12000],
                    1 if request.form.get("show_legal_id_box") == "1" else 0,
                    1 if request.form.get("show_legal_en") == "1" else 0,
                    1 if request.form.get("show_legal_ar") == "1" else 0,
                    (request.form.get("en_id_institution") or "").strip()[:220],
                    (request.form.get("en_id_address") or "").strip()[:260],
                    (request.form.get("en_id_phones") or "").strip()[:140],
                    (request.form.get("en_id_email") or "").strip()[:160],
                    (request.form.get("ar_id_institution") or "").strip()[:220],
                    (request.form.get("ar_id_address") or "").strip()[:260],
                    (request.form.get("ar_id_phones") or "").strip()[:140],
                    (request.form.get("ar_id_email") or "").strip()[:160],
                    now_str,
                ),
            )
            conn.commit()
        flash("✓ Terms of Service & Privacy Policy (English & Arabic) updated successfully!", "success")
        return redirect(url_for("admin_legal_settings"))

    legal = get_legal_pages_settings()
    content = render_template_string("""
    <section class="hero">
      <div class="kicker">⚖️ Admin · Algerian Law 18-05 &amp; 18-07 Compliance</div>
      <h1>Manage Terms of Service &amp; Privacy Policy</h1>
      <p>Customize the English and Arabic Terms of Service &amp; Privacy Policy displayed at <code>/terms-and-privacy</code>. Your institute address, phone numbers, and email are automatically synced from <strong>Contact Us Settings</strong>.</p>
      <div class="actions" style="display:flex;gap:10px;flex-wrap:wrap">
        <a class="btn btn-yellow" href="{{ url_for('terms_privacy') }}" target="_blank" style="color:#28104f">Preview Public Legal Page ↗</a>
        <a class="btn btn-purple" href="{{ url_for('admin_homepage') }}">← Back to Site &amp; Courses Manager</a>
      </div>
    </section>

    <section class="card" style="margin-top:24px">
      <form method="post">
        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">

        <h2 style="color:var(--purple);margin-top:0">1. Page Header Banner</h2>
        <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
          <div class="field">
            <label>Top Badge</label>
            <input name="hero_badge" type="text" maxlength="140" value="{{ legal.hero_badge }}" required>
          </div>
          <div class="field">
            <label>Main Page Title</label>
            <input name="hero_title" type="text" maxlength="180" value="{{ legal.hero_title }}" required>
          </div>
          <div class="field" style="grid-column:1/-1">
            <label>Subtitle</label>
            <input name="hero_subtitle" type="text" maxlength="400" value="{{ legal.hero_subtitle }}">
          </div>
        </div>

        <hr style="border:0;border-top:1px solid #eadff4;margin:24px 0">

        
        <div style="margin-top:18px;padding:18px;border-radius:16px;background:#faf7ff;border:1.5px solid #e4d8f8">
          <h3 style="color:var(--purple);margin-top:0">👁️ Section Visibility &amp; Institution Identification Box</h3>
          <p class="muted" style="font-size:13px;margin-bottom:12px">Leave identification fields blank to automatically pull live values from <strong>Contact Settings</strong>, or enter custom overrides below.</p>
          <div style="display:flex;flex-wrap:wrap;gap:12px;margin-bottom:14px">
            <label style="display:flex;align-items:center;gap:8px;background:#fff;padding:9px 14px;border-radius:12px;border:1px solid #e0d3f5;cursor:pointer">
              <input type="checkbox" name="show_legal_id_box" value="1" {% if legal.show_legal_id_box is not defined or legal.show_legal_id_box %}checked{% endif %}>
              <span>Show Service Provider Identification Box</span>
            </label>
            <label style="display:flex;align-items:center;gap:8px;background:#fff;padding:9px 14px;border-radius:12px;border:1px solid #e0d3f5;cursor:pointer">
              <input type="checkbox" name="show_legal_en" value="1" {% if legal.show_legal_en is not defined or legal.show_legal_en %}checked{% endif %}>
              <span>Show English Legal Section</span>
            </label>
            <label style="display:flex;align-items:center;gap:8px;background:#fff;padding:9px 14px;border-radius:12px;border:1px solid #e0d3f5;cursor:pointer">
              <input type="checkbox" name="show_legal_ar" value="1" {% if legal.show_legal_ar is not defined or legal.show_legal_ar %}checked{% endif %}>
              <span>Show Arabic Legal Section</span>
            </label>
          </div>
          <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:12px">
            <div class="field"><label>English Institution Name (Optional Override)</label><input type="text" name="en_id_institution" value="{{ legal.en_id_institution or '' }}" placeholder="ELI Institute (English Language Institute — Elibiskra)"></div>
            <div class="field"><label>English Address (Optional Override)</label><input type="text" name="en_id_address" value="{{ legal.en_id_address or '' }}" placeholder="Auto-synced from Contact Settings"></div>
            <div class="field"><label>English Phones (Optional Override)</label><input type="text" name="en_id_phones" value="{{ legal.en_id_phones or '' }}" placeholder="Auto-synced from Contact Settings"></div>
            <div class="field"><label>English Official Email (Optional Override)</label><input type="text" name="en_id_email" value="{{ legal.en_id_email or '' }}" placeholder="Auto-synced from Contact Settings"></div>
            <div class="field" style="direction:rtl;text-align:right"><label>اسم المؤسسة بالعربية (اختياري)</label><input type="text" name="ar_id_institution" value="{{ legal.ar_id_institution or '' }}" placeholder="معهد إيلي لتعليم اللغة الإنجليزية"></div>
            <div class="field" style="direction:rtl;text-align:right"><label>العنوان بالعربية (اختياري)</label><input type="text" name="ar_id_address" value="{{ legal.ar_id_address or '' }}" placeholder="يُجلب تلقائياً من إعدادات التواصل"></div>
            <div class="field" style="direction:rtl;text-align:right"><label>أرقام الهاتف بالعربية (اختياري)</label><input type="text" name="ar_id_phones" value="{{ legal.ar_id_phones or '' }}" placeholder="يُجلب تلقائياً من إعدادات التواصل"></div>
            <div class="field" style="direction:rtl;text-align:right"><label>البريد الإلكتروني الرسمي (اختياري)</label><input type="text" name="ar_id_email" value="{{ legal.ar_id_email or '' }}" placeholder="يُجلب تلقائياً من إعدادات التواصل"></div>
          </div>
        </div>
    
        <h2 style="color:var(--purple)">2. English Version (Terms of Service &amp; Privacy Policy)</h2>
        <div class="field">
          <label>English Terms of Service Heading</label>
          <input name="en_terms_heading" type="text" maxlength="200" value="{{ legal.en_terms_heading }}" required>
        </div>
        <div class="field">
          <label>English Terms of Service Content (Law n° 18-05)</label>
          <textarea name="en_terms_body" rows="9" maxlength="12000" required>{{ legal.en_terms_body }}</textarea>
        </div>
        <div class="field">
          <label>English Privacy Policy Heading</label>
          <input name="en_privacy_heading" type="text" maxlength="200" value="{{ legal.en_privacy_heading }}" required>
        </div>
        <div class="field">
          <label>English Privacy Policy Content (Law n° 18-07)</label>
          <textarea name="en_privacy_body" rows="8" maxlength="12000" required>{{ legal.en_privacy_body }}</textarea>
        </div>

        <hr style="border:0;border-top:1px solid #eadff4;margin:24px 0">

        <h2 style="color:var(--purple)">3. النسخة العربية (شروط الاستخدام وسياسة الخصوصية)</h2>
        <div class="field" style="direction:rtl;text-align:right">
          <label>عنوان شروط الاستخدام بالعربية</label>
          <input name="ar_terms_heading" type="text" maxlength="200" value="{{ legal.ar_terms_heading }}" required style="direction:rtl;text-align:right">
        </div>
        <div class="field" style="direction:rtl;text-align:right">
          <label>نص شروط الاستخدام والأحكام العامة (القانون 18-05)</label>
          <textarea name="ar_terms_body" rows="9" maxlength="12000" required style="direction:rtl;text-align:right">{{ legal.ar_terms_body }}</textarea>
        </div>
        <div class="field" style="direction:rtl;text-align:right">
          <label>عنوان سياسة الخصوصية بالعربية</label>
          <input name="ar_privacy_heading" type="text" maxlength="200" value="{{ legal.ar_privacy_heading }}" required style="direction:rtl;text-align:right">
        </div>
        <div class="field" style="direction:rtl;text-align:right">
          <label>نص سياسة الخصوصية وحماية البيانات الشخصية (القانون 18-07)</label>
          <textarea name="ar_privacy_body" rows="8" maxlength="12000" required style="direction:rtl;text-align:right">{{ legal.ar_privacy_body }}</textarea>
        </div>

        <button class="btn btn-yellow" type="submit" style="margin-top:16px;color:#28104f">💾 Save Terms &amp; Privacy Policy ✓</button>
      </form>
    </section>
    """, legal=legal, csrf_token_value=get_csrf_token())
    return page("Manage Terms & Privacy Policy", content)



@app.route("/admin/instructors", methods=["GET", "POST"])
def admin_instructors():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))
    conn = get_db()
    if request.method == "POST":
        action = request.form.get("action", "save")
        if action == "delete":
            inst_id = request.form.get("id")
            if inst_id:
                conn.execute("DELETE FROM instructors WHERE id = %s", (inst_id,))
                conn.commit()
            return redirect(url_for("admin_instructors"))

        inst_id = request.form.get("id", "").strip()
        name = request.form.get("name", "").strip()
        experience = request.form.get("experience", "").strip()
        role = request.form.get("role", "").strip()
        bio = request.form.get("bio", "").strip()
        image_url = request.form.get("image_url", "/static/student-man.jpg").strip() or "/static/student-man.jpg"
        sort_order = int(request.form.get("sort_order", "0") or 0)

        if "image_file" in request.files and request.files["image_file"].filename:
            enc_uri, _enc_err = _eli_encode_teacher_avatar(request.files["image_file"], required=False)
            if enc_uri:
                image_url = enc_uri

        if name:
            if inst_id:
                conn.execute(
                    "UPDATE instructors SET name=%s, experience=%s, role=%s, bio=%s, image_url=%s, sort_order=%s WHERE id=%s",
                    (name, experience, role, bio, image_url, sort_order, inst_id),
                )
            else:
                conn.execute(
                    "INSERT INTO instructors (name, experience, role, bio, image_url, sort_order) VALUES (%s, %s, %s, %s, %s, %s)",
                    (name, experience, role, bio, image_url, sort_order),
                )
            conn.commit()
        return redirect(url_for("admin_instructors"))

    rows = conn.execute("SELECT id, name, experience, role, bio, image_url, sort_order FROM instructors ORDER BY sort_order ASC, id ASC").fetchall()
    return render_template_string("""
    <!doctype html>
    <html lang="en">
    <head>
      <meta charset="utf-8">
      <title>Manage Instructors | ELI Admin</title>
      <style>
        body{font-family:system-ui,sans-serif;background:#f7f4fc;color:#2e1065;margin:0;padding:28px}
        .wrap{max-width:1080px;margin:0 auto}
        .card{background:#fff;border:1px solid #e6d8f7;border-radius:18px;padding:22px;margin-bottom:20px;box-shadow:0 8px 24px rgba(46,16,101,.06)}
        h1{margin:0 0 16px}
        .grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
        label{display:block;font-size:12px;font-weight:700;margin-bottom:4px}
        input,textarea{width:100%;box-sizing:border-box;padding:9px 11px;border:1px solid #d8c7ef;border-radius:10px;font-size:14px}
        .btn{background:#60318b;color:#fff;border:none;padding:10px 18px;border-radius:10px;font-weight:700;cursor:pointer}
        .btn-del{background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df}
        table{width:100%;border-collapse:collapse}
        th,td{padding:10px;border-bottom:1px solid #efe7fa;text-align:left;vertical-align:middle}
        img.thumb{width:48px;height:48px;border-radius:50%;object-fit:cover}
      </style>
    </head>
    <body>
      <div class="wrap">
        <a href="/admin" style="color:#60318b;font-weight:700;text-decoration:none">&larr; Back to Admin Dashboard</a>
        <h1>Manage Instructors</h1>

        <div class="card">
          <h3>Add New Instructor</h3>
          <form method="post" enctype="multipart/form-data">
            <input type="hidden" name="action" value="save">
            <div class="grid">
              <div><label>Name</label><input name="name" required placeholder="Mr. Yacine Benali"></div>
              <div><label>Experience</label><input name="experience" required placeholder="8+ Years Experience"></div>
              <div><label>Role / Specialty</label><input name="role" required placeholder="Senior IELTS & Academic English Lead"></div>
              <div><label>Sort Order</label><input type="number" name="sort_order" value="0"></div>
              <div><label>Image URL (optional)</label><input name="image_url" value="/static/student-man.jpg"></div>
              <div><label>Or Upload Image</label><input type="file" name="image_file" accept="image/*"></div>
            </div>
            <div style="margin-top:12px"><label>Short Bio</label><textarea name="bio" rows="2" required></textarea></div>
            <div style="margin-top:14px"><button class="btn" type="submit">Add Instructor</button></div>
          </form>
        </div>

        <div class="card">
          <h3>Current Instructors ({{ rows|length }})</h3>
          <table>
            <thead><tr><th>Photo</th><th>Name</th><th>Experience</th><th>Role</th><th>Order</th><th>Actions</th></tr></thead>
            <tbody>
            {% for r in rows %}
              <tr>
                <td><img class="thumb" src="{{ r[5] }}" alt="{{ r[1] }}"></td>
                <td><strong>{{ r[1] }}</strong><br><small>{{ r[4] }}</small></td>
                <td>{{ r[2] }}</td>
                <td>{{ r[3] }}</td>
                <td>{{ r[6] }}</td>
                <td>
                  <form method="post" style="display:inline" onsubmit="return confirm('Delete this instructor?')">
                    <input type="hidden" name="action" value="delete">
                    <input type="hidden" name="id" value="{{ r[0] }}">
                    <button class="btn btn-del" type="submit">Delete</button>
                  </form>
                </td>
              </tr>
            {% else %}
              <tr><td colspan="6">No instructors added yet.</td></tr>
            {% endfor %}
            </tbody>
          </table>
        </div>
      </div>
    </body>
    </html>
    """, rows=rows)
