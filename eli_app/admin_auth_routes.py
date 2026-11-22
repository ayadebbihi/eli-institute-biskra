"""HTTP routes for the ELI placement test.

Handlers use shared configuration and helpers from :mod:`eli_app.core`.
"""

from .core import *  # noqa: F401,F403 - shared Flask app and helpers

@app.route("/admin/setup", methods=["GET", "POST"])
def admin_setup():
    with get_db() as conn:
        account = conn.execute(
            "SELECT id FROM admin_account WHERE id = 1"
        ).fetchone()

    if account:
        return redirect(url_for("admin_login"))
    if not is_local_request():
        abort(404)

    if request.method == "POST":
        password = request.form.get("password", "")
        confirmation = request.form.get("confirm_password", "")

        if len(password) < 14:
            flash("Use a password of at least 14 characters.")
        elif len(password) > 256:
            flash("The password is too long.")
        elif password != confirmation:
            flash("The password confirmation does not match.")
        else:
            password_hash = generate_password_hash(password)
            version = secrets.token_urlsafe(32)
            with get_db() as conn:
                cursor = conn.execute("""
                    INSERT OR IGNORE INTO admin_account (
                        id, password_hash, session_version, updated_at
                    ) VALUES (1, ?, ?, ?)
                """, (
                    password_hash,
                    version,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ))
                created = cursor.rowcount == 1
                conn.commit()

            if created:
                session.clear()
                session.permanent = True
                session["admin_logged_in"] = True
                from .tenant_context import get_current_institute_id
                session["admin_institute_id"] = get_current_institute_id()
                session["admin_session_version"] = version
                flash("Admin account created successfully.")
                return redirect(url_for("admin"))

            flash("The admin account has already been created.")
            return redirect(url_for("admin_login"))

    content = render_template_string("""
        <section class="hero">
            <div class="kicker">Initial Setup</div>
            <h1>Set Admin Password</h1>
            <p>Create a strong password for the admin dashboard.</p>
        </section>
        <section class="card">
            <p style="margin:0 0 20px">
                <a class="btn btn-purple" href="{{ url_for('admin') }}">← Back to Dashboard</a>
            </p>
            <form method="post">
                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                <div class="field">
                    <label for="password">New Password</label>
                    <input id="password" type="password" name="password"
                           minlength="14" maxlength="256"
                           autocomplete="new-password" required>
                </div>
                <div class="field">
                    <label for="confirm_password">Confirm Password</label>
                    <input id="confirm_password" type="password"
                           name="confirm_password" minlength="14"
                           maxlength="256" autocomplete="new-password" required>
                </div>
                <button class="btn full" type="submit">Create Admin Account</button>
            </form>
        </section>
    """, csrf_token_value=get_csrf_token())
    return page("Initial Admin Setup", content)


@app.route("/admin-access", methods=["GET"])
def admin_access():
    """Short, independent URL for staff to reach the admin login page."""
    return redirect(url_for("admin_login"))


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    with get_db() as conn:
        account = conn.execute("""
            SELECT password_hash, session_version
            FROM admin_account WHERE id = 1
        """).fetchone()

    if not account:
        if is_local_request():
            return redirect(url_for("admin_setup"))
        abort(404)

    if request.method == "POST":
        remote_addr = request.remote_addr or "unknown"
        if login_is_rate_limited(remote_addr):
            flash("Too many failed attempts. Please wait 15 minutes before trying again.")
        else:
            username_in = (request.form.get("username") or "admin").strip().lower()
            password = request.form.get("password", "")
            password_is_valid = (
                username_in == "admin"
                and len(password) <= 256
                and check_password_hash(account["password_hash"], password)
            )
            if password_is_valid:
                with get_db() as conn:
                    conn.execute(
                        "DELETE FROM admin_login_attempts WHERE remote_addr = ?",
                        (remote_addr,)
                    )
                    conn.commit()
                session.clear()
                session.permanent = True
                session["admin_logged_in"] = True
                session["admin_session_version"] = account["session_version"]
                return redirect(url_for("admin"))

            record_failed_login(remote_addr)
            if username_in != "admin":
                flash(f"Incorrect Username!||No admin account was found with username '{username_in}'. Please use 'admin'.", "error")
            else:
                flash("Incorrect Password!||The password you entered for the Admin account is incorrect. Please try again.", "error")

    content = render_template_string("""
        <section class="hero">
            <div class="kicker">Staff Area</div>
            <h1>Admin Login</h1>
            <p>Sign in to review student placement test results.</p>
        </section>
        <section class="card">
            <form method="post">
                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                <div class="field">
                    <label for="username">Username</label>
                    <input id="username" type="text" name="username" value="admin"
                           autocomplete="username" required>
                </div>
                <div class="field">
                    <label for="password">Password</label>
                    <input id="password" type="password" name="password"
                           autocomplete="current-password" required>
                </div>
                <button class="btn btn-yellow full" type="submit">Sign In</button>
            </form>
        </section>
    """, csrf_token_value=get_csrf_token())
    return page("Admin Login", content)


@app.route("/admin/change-password", methods=["GET", "POST"])
@admin_required
def admin_change_password():
    if request.method == "POST":
        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")
        confirmation = request.form.get("confirm_password", "")

        with get_db() as conn:
            account = conn.execute("""
                SELECT password_hash, session_version
                FROM admin_account WHERE id = 1
            """).fetchone()

        if not account or not check_password_hash(
            account["password_hash"], current_password
        ):
            flash("The current password is incorrect.")
        elif len(new_password) < 14:
            flash("Use a password of at least 14 characters.")
        elif len(new_password) > 256:
            flash("The new password is too long.")
        elif new_password != confirmation:
            flash("The password confirmation does not match.")
        elif secrets.compare_digest(current_password, new_password):
            flash("Choose a password different from the current one.")
        else:
            new_hash = generate_password_hash(new_password)
            new_version = secrets.token_urlsafe(32)
            with get_db() as conn:
                cursor = conn.execute("""
                    UPDATE admin_account
                    SET password_hash = ?, session_version = ?, updated_at = ?
                    WHERE id = 1 AND session_version = ?
                """, (
                    new_hash,
                    new_version,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    session.get("admin_session_version")
                ))
                changed = cursor.rowcount == 1
                conn.commit()

            if changed:
                session.clear()
                flash("Password changed successfully. Please sign in again.")
                return redirect(url_for("admin_login"))

            session.clear()
            flash("Your session expired. Please sign in again.")
            return redirect(url_for("admin_login"))

    content = render_template_string("""
        <section class="hero">
            <div class="kicker">Account Security</div>
            <h1>Change Password</h1>
            <p>Verify your current password before changing it.</p>
        </section>
        <section class="card">
            <p style="margin:0 0 20px"><a class="btn btn-purple" href="{{ url_for('admin') }}">← Back to Admin Dashboard (Results)</a></p>
            <form method="post">
                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                <div class="field">
                    <label for="current_password">Current Password</label>
                    <input id="current_password" type="password"
                           name="current_password" autocomplete="current-password" required>
                </div>
                <div class="field">
                    <label for="new_password">New Password</label>
                    <input id="new_password" type="password" name="new_password"
                           minlength="14" maxlength="256" autocomplete="new-password" required>
                </div>
                <div class="field">
                    <label for="confirm_password">Confirm New Password</label>
                    <input id="confirm_password" type="password" name="confirm_password"
                           minlength="14" maxlength="256" autocomplete="new-password" required>
                </div>
                <button class="btn full" type="submit">Change Password</button>
            </form>
        </section>
    """, csrf_token_value=get_csrf_token())
    return page("Change Password", content)


