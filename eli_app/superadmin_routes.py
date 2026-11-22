"""Step 4.4: Super-Admin Multi-Tenant Onboarding Portal (/superadmin/institutes)."""
from datetime import datetime
import re
from flask import abort, flash, redirect, render_template_string, request, session, url_for
from werkzeug.security import generate_password_hash

from .core import admin_required, app, get_db
from .tenant_context import get_current_institute_id

# Tables cloned from Tenant #1 (ELI Institute Biskra) when onboarding a new partner institute
STARTER_CLONE_TABLES = [
    "placement_age_groups",
    "placement_level_thresholds",
    "question_bank",
    "question_points",
    "listening_script_bank",
    "listening_audio_bank",
    "speaking_settings",
    "notification_templates",
    "email_settings",
    "certificate_template_settings",
    "journey_option_cards",
    "course_page_cards",
    "homepage_blocks",
    "footer_program_options",
    "search_quick_options",
    "site_pages_settings",
    "legal_pages_settings",
    "contact_settings",
    "teacher_portal_settings",
]


def _require_platform_superadmin() -> None:
    """Allow access only to Tenant #1 platform owners."""
    inst_id = session.get("admin_institute_id") or get_current_institute_id()
    if int(inst_id) != 1:
        abort(403)


def _slugify(val: str) -> str:
    s = re.sub(r"[^a-z0-9-]+", "-", (val or "").strip().lower())
    return re.sub(r"-{2,}", "-", s).strip("-")


def clone_starter_data_for_institute(conn, new_institute_id: int, include_courses: bool = True) -> dict:
    """Clone baseline placement tests, CEFR levels, templates, and optional courses into a new tenant."""
    is_pg = conn.__class__.__name__ == "_PgConnectionWrapper"
    tables_to_clone = list(STARTER_CLONE_TABLES)
    if include_courses:
        tables_to_clone.append("managed_courses")

    cloned_counts = {}
    for tbl in tables_to_clone:
        cols_info = conn.execute(f"PRAGMA table_info({tbl})").fetchall()
        if not cols_info:
            continue
        col_names = [r[1] for r in cols_info if r[1] not in {"id", "institute_id"}]
        if not col_names:
            continue

        if is_pg:
            conn.execute("SELECT set_config('app.current_institute_id', '1', true)")
        src_rows = conn.execute(
            f"SELECT {', '.join(col_names)} FROM {tbl} WHERE institute_id = 1"
        ).fetchall()

        if not src_rows:
            cloned_counts[tbl] = 0
            continue

        if is_pg:
            conn.execute(
                "SELECT set_config('app.current_institute_id', %s, true)",
                (str(new_institute_id),),
            )

        insert_cols = col_names + ["institute_id"]
        placeholders = ", ".join(["?"] * len(insert_cols))
        sql = f"INSERT INTO {tbl} ({', '.join(insert_cols)}) VALUES ({placeholders})"

        inserted = 0
        for row in src_rows:
            vals = [row[c] for c in col_names] + [int(new_institute_id)]
            conn.execute(sql, tuple(vals))
            inserted += 1
        cloned_counts[tbl] = inserted

    # Restore session config to Tenant #1
    if is_pg:
        conn.execute("SELECT set_config('app.current_institute_id', '1', true)")
    return cloned_counts


SUPERADMIN_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Super-Admin — Multi-Institute SaaS Onboarding</title>
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; background: #f6f3fb; color: #1f1235; margin: 0; padding: 24px; }
    .wrap { max-width: 1220px; margin: 0 auto; }
    .topbar { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; background: #28104f; color: #fff; padding: 20px 26px; border-radius: 18px; margin-bottom: 22px; }
    .topbar h1 { margin: 0; font-size: 22px; color: #ffde00; }
    .topbar p { margin: 4px 0 0; font-size: 13px; color: #e2d6f5; }
    .btn { display: inline-flex; align-items: center; gap: 6px; padding: 9px 15px; border-radius: 10px; font-weight: 700; font-size: 13px; text-decoration: none; border: none; cursor: pointer; }
    .btn-yellow { background: #ffde00; color: #28104f; }
    .btn-purple { background: #47257A; color: #fff; }
    .btn-light { background: #ede5f8; color: #28104f; }
    .btn-danger { background: #ffe4e6; color: #be123c; }
    .card { background: #fff; border: 1px solid #e4d6f5; border-radius: 18px; padding: 22px; margin-bottom: 22px; box-shadow: 0 4px 16px rgba(40,16,79,0.05); }
    .grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; }
    label { display: block; font-size: 12px; font-weight: 800; color: #47257A; margin-bottom: 5px; text-transform: uppercase; letter-spacing: .03em; }
    input, select { width: 100%; box-sizing: border-box; padding: 10px 12px; border: 1px solid #d8c6f0; border-radius: 10px; font-size: 14px; }
    table { width: 100%; border-collapse: collapse; font-size: 13.5px; }
    th { text-align: left; padding: 11px 12px; background: #f3ebfc; color: #28104f; font-weight: 800; border-bottom: 2px solid #e4d6f5; }
    td { padding: 12px; border-bottom: 1px solid #efe7fa; vertical-align: middle; }
    .pill { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 800; }
    .flash { padding: 12px 16px; border-radius: 12px; margin-bottom: 16px; font-weight: 700; background: #e9f8ef; color: #176b3a; border: 1px solid #bfe6ce; }
    .flash.error { background: #fff0f2; color: #a20a3b; border-color: #ffd8df; }
  </style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <div>
      <h1>🏢 EliPlacement SaaS — Multi-Institute Onboarding Portal</h1>
      <p>Provision isolated partner schools, custom domains, RC numbers, and starter placement datasets</p>
    </div>
    <div style="display:flex;gap:10px;flex-wrap:wrap">
      <a class="btn btn-light" href="{{ url_for('switch_institute_by_slug', slug='eli-biskra') }}">🏠 Reset to ELI Biskra (#1)</a>
      <a class="btn btn-yellow" href="{{ url_for('admin_dashboard') }}">← Back to Admin Dashboard</a>
    </div>
  </div>

  {% with messages = get_flashed_messages(with_categories=true) %}
    {% for cat, msg in messages %}
      <div class="flash {{ cat }}">{{ msg }}</div>
    {% endfor %}
  {% endwith %}

  <div class="card">
    <h2 style="margin:0 0 14px;color:#28104f;font-size:18px">➕ Onboard New Partner Institute</h2>
    <form method="post" action="{{ url_for('superadmin_institutes') }}">
      <input type="hidden" name="action" value="create_institute">
      <div class="grid-3">
        <div>
          <label>Institute Name *</label>
          <input type="text" name="name" placeholder="e.g., Horizon Language Academy Batna" required>
        </div>
        <div>
          <label>URL Slug * (Subdomain / /i/&lt;slug&gt;)</label>
          <input type="text" name="slug" placeholder="e.g., horizon-batna" required>
        </div>
        <div>
          <label>City *</label>
          <input type="text" name="city" placeholder="e.g., Batna" required>
        </div>
        <div>
          <label>Headmaster / Director Full Name *</label>
          <input type="text" name="headmaster_name" placeholder="e.g., DR. KARIM BENALI" required>
        </div>
        <div>
          <label>Official Commercial Register (RC) *</label>
          <input type="text" name="default_rc_number" placeholder="e.g., 05 / 00 9876543 B 24" required>
        </div>
        <div>
          <label>Custom Domain (Optional)</label>
          <input type="text" name="custom_domain" placeholder="e.g., placement.horizon-batna.dz">
        </div>
        <div>
          <label>Primary Brand Color</label>
          <input type="color" name="primary_color" value="#28104f" style="height:41px;padding:4px">
        </div>
        <div>
          <label>Accent Brand Color</label>
          <input type="color" name="accent_color" value="#ffde00" style="height:41px;padding:4px">
        </div>
        <div>
          <label>Subscription Plan Tier</label>
          <select name="plan_tier">
            <option value="pro" selected>Pro Institute</option>
            <option value="enterprise">Enterprise Multi-Branch</option>
            <option value="free">Starter / Trial</option>
          </select>
        </div>
        <div>
          <label>Director Admin Username *</label>
          <input type="text" name="admin_username" placeholder="e.g., horizon_admin" required>
        </div>
        <div>
          <label>Director Admin Password *</label>
          <input type="password" name="admin_password" placeholder="Min 8 characters" required>
        </div>
        <div style="display:flex;align-items:center;gap:8px;padding-top:22px">
          <input type="checkbox" id="clone_courses" name="clone_courses" value="1" checked style="width:18px;height:18px">
          <label for="clone_courses" style="margin:0;text-transform:none;font-size:13px">Clone starter courses + placement test bank</label>
        </div>
      </div>
      <div style="margin-top:18px;display:flex;justify-content:flex-end">
        <button class="btn btn-purple" type="submit" style="padding:11px 22px;font-size:14px">🚀 Provision Institute &amp; Clone Starter Data</button>
      </div>
    </form>
  </div>

  <div class="card">
    <h2 style="margin:0 0 14px;color:#28104f;font-size:18px">🏫 Active &amp; Provisioned Institutes ({{ institutes|length }})</h2>
    <div style="overflow-x:auto">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Institute &amp; Slug</th>
            <th>Headmaster &amp; RC</th>
            <th>Domain / Access URL</th>
            <th>Brand</th>
            <th>Plan</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {% for inst in institutes %}
          <tr>
            <td><strong>#{{ inst.id }}</strong></td>
            <td>
              <strong>{{ inst.name }}</strong><br>
              <small style="color:#6b21a8;font-weight:700">/i/{{ inst.slug }} · {{ inst.city }}</small>
            </td>
            <td>
              <span>{{ inst.headmaster_name }}</span><br>
              <small style="color:#47257A;font-weight:700">RC: {{ inst.default_rc_number }}</small>
            </td>
            <td>
              {% if inst.custom_domain %}
                <code>{{ inst.custom_domain }}</code>
              {% else %}
                <a href="{{ url_for('switch_institute_by_slug', slug=inst.slug) }}" style="color:#47257A;font-weight:700">/i/{{ inst.slug }} ↗</a>
              {% endif %}
            </td>
            <td>
              <span style="display:inline-block;width:16px;height:16px;border-radius:4px;background:{{ inst.primary_color }};vertical-align:middle;border:1px solid #ccc"></span>
              <span style="display:inline-block;width:16px;height:16px;border-radius:4px;background:{{ inst.accent_color }};vertical-align:middle;border:1px solid #ccc"></span>
            </td>
            <td><span class="pill" style="background:#f3ebfc;color:#47257A">{{ inst.plan_tier|upper }}</span></td>
            <td>
              {% if inst.is_active %}
                <span class="pill" style="background:#e9f8ef;color:#176b3a">Active</span>
              {% else %}
                <span class="pill" style="background:#fff0f2;color:#a20a3b">Suspended</span>
              {% endif %}
            </td>
            <td>
              <div style="display:flex;gap:6px;flex-wrap:wrap">
                <a class="btn btn-yellow" href="{{ url_for('switch_institute_by_slug', slug=inst.slug) }}" title="Switch active session into this school's portal">👁️ Preview Portal</a>
                {% if inst.id != 1 %}
                <form method="post" action="{{ url_for('superadmin_institutes') }}" style="margin:0">
                  <input type="hidden" name="action" value="toggle_active">
                  <input type="hidden" name="target_id" value="{{ inst.id }}">
                  <button class="btn {{ 'btn-danger' if inst.is_active else 'btn-light' }}" type="submit">
                    {{ 'Suspend' if inst.is_active else 'Activate' }}
                  </button>
                </form>
                {% endif %}
              </div>
            </td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
</div>
</body>
</html>
"""


@app.route("/superadmin/institutes", methods=["GET", "POST"])
@admin_required
def superadmin_institutes():
    _require_platform_superadmin()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if request.method == "POST":
        action = (request.form.get("action") or "").strip()
        with get_db() as conn:
            is_pg = conn.__class__.__name__ == "_PgConnectionWrapper"
            if action == "create_institute":
                name = (request.form.get("name") or "").strip()
                slug = _slugify(request.form.get("slug") or name)
                city = (request.form.get("city") or "Algiers").strip()
                headmaster_name = (request.form.get("headmaster_name") or "").strip().upper()
                default_rc_number = (request.form.get("default_rc_number") or "").strip()
                custom_domain = (request.form.get("custom_domain") or "").strip().lower() or None
                primary_color = (request.form.get("primary_color") or "#28104f").strip()
                accent_color = (request.form.get("accent_color") or "#ffde00").strip()
                plan_tier = (request.form.get("plan_tier") or "pro").strip()
                admin_username = (request.form.get("admin_username") or "").strip()
                admin_password = (request.form.get("admin_password") or "").strip()
                include_courses = request.form.get("clone_courses") == "1"

                if not name or not slug or not admin_username or len(admin_password) < 6:
                    flash("Please provide institute name, valid slug, admin username, and password (min 6 chars).", "error")
                    return redirect(url_for("superadmin_institutes"))

                exists = conn.execute("SELECT id FROM institutes WHERE slug = ?", (slug,)).fetchone()
                if exists:
                    flash(f"Slug '{slug}' is already in use by another institute.", "error")
                    return redirect(url_for("superadmin_institutes"))

                conn.execute(
                    """INSERT INTO institutes
                       (slug, custom_domain, name, city, headmaster_name, default_rc_number,
                        primary_color, accent_color, plan_tier, is_active, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)""",
                    (
                        slug,
                        custom_domain,
                        name,
                        city,
                        headmaster_name,
                        default_rc_number,
                        primary_color,
                        accent_color,
                        plan_tier,
                        now_str,
                    ),
                )
                new_inst = conn.execute("SELECT id FROM institutes WHERE slug = ?", (slug,)).fetchone()
                new_inst_id = int(new_inst["id"])

                # Provision director admin account under the new institute_id
                if is_pg:
                    conn.execute(
                        "SELECT set_config('app.current_institute_id', %s, true)",
                        (str(new_inst_id),),
                    )
                conn.execute(
                    """INSERT INTO admin_account (username, password_hash, updated_at, institute_id)
                       VALUES (?, ?, ?, ?)""",
                    (admin_username, generate_password_hash(admin_password), now_str, new_inst_id),
                )
                if is_pg:
                    conn.execute("SELECT set_config('app.current_institute_id', '1', true)")

                # Clone starter placement questions, CEFR levels, templates & optional courses
                cloned = clone_starter_data_for_institute(
                    conn, new_inst_id, include_courses=include_courses
                )
                total_cloned = sum(cloned.values())
                conn.commit()
                flash(
                    f"🚀 Provisioned '{name}' (ID #{new_inst_id}, /i/{slug}) and cloned {total_cloned} starter records!",
                    "success",
                )
                return redirect(url_for("superadmin_institutes"))

            elif action == "toggle_active":
                target_id = request.form.get("target_id", type=int) or 0
                if target_id > 1:
                    row = conn.execute("SELECT is_active, name FROM institutes WHERE id = ?", (target_id,)).fetchone()
                    if row:
                        new_state = 0 if row["is_active"] else 1
                        conn.execute("UPDATE institutes SET is_active = ? WHERE id = ?", (new_state, target_id))
                        conn.commit()
                        flash(f"Updated status for {row['name']}.", "success")
                return redirect(url_for("superadmin_institutes"))

    with get_db() as conn:
        institutes = [
            dict(r)
            for r in conn.execute("SELECT * FROM institutes ORDER BY id ASC").fetchall()
        ]

    return render_template_string(SUPERADMIN_HTML, institutes=institutes)
