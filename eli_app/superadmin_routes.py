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

<!-- ELI_LUXURY_AUTH_START -->
<style id="eliLuxuryAuthCSS">
  @keyframes eliAuthCardIn {
    from { opacity: 0; transform: translateY(18px) scale(0.985); }
    to { opacity: 1; transform: translateY(0) scale(1); }
  }
  @keyframes eliAuthGlowDrift {
    0%, 100% { transform: translate3d(0, 0, 0) scale(1); }
    50% { transform: translate3d(0, -14px, 0) scale(1.04); }
  }
  body.eli-luxury-auth {
    position: relative;
    min-height: 100vh;
    background:
      radial-gradient(circle at 14% 18%, rgba(124, 58, 237, 0.14) 0%, transparent 42%),
      radial-gradient(circle at 86% 82%, rgba(250, 204, 21, 0.16) 0%, transparent 44%),
      radial-gradient(circle at 50% 0%, rgba(109, 40, 217, 0.10) 0%, transparent 55%),
      linear-gradient(160deg, #faf8ff 0%, #f3ecff 52%, #fdfbf3 100%) !important;
  }
  html[data-theme="dark"] body.eli-luxury-auth,
  html.dark body.eli-luxury-auth {
    background:
      radial-gradient(circle at 16% 18%, rgba(124, 58, 237, 0.28) 0%, transparent 44%),
      radial-gradient(circle at 84% 82%, rgba(250, 204, 21, 0.14) 0%, transparent 42%),
      linear-gradient(155deg, #0f0520 0%, #1c0a38 52%, #130626 100%) !important;
  }
  body.eli-luxury-auth::before {
    content: "";
    position: fixed;
    inset: 0;
    background-image: radial-gradient(rgba(76, 29, 149, 0.08) 1px, transparent 1px);
    background-size: 26px 26px;
    pointer-events: none;
    z-index: 0;
  }
  html[data-theme="dark"] body.eli-luxury-auth::before,
  html.dark body.eli-luxury-auth::before {
    background-image: radial-gradient(rgba(250, 204, 21, 0.07) 1px, transparent 1px);
  }
  body.eli-luxury-auth > main,
  body.eli-luxury-auth > section,
  body.eli-luxury-auth > .container,
  body.eli-luxury-auth > .wrap {
    position: relative;
    z-index: 1;
  }
  body.eli-luxury-auth .eli-auth-lux-card {
    position: relative !important;
    overflow: hidden !important;
    background: rgba(255, 255, 255, 0.92) !important;
    backdrop-filter: blur(18px) !important;
    -webkit-backdrop-filter: blur(18px) !important;
    border: 1.5px solid rgba(109, 40, 217, 0.16) !important;
    border-radius: 26px !important;
    padding: 36px 34px 32px !important;
    box-shadow:
      0 26px 68px rgba(46, 16, 101, 0.14),
      0 6px 20px rgba(76, 29, 149, 0.07),
      inset 0 1px 0 rgba(255, 255, 255, 0.95) !important;
    animation: eliAuthCardIn 0.48s cubic-bezier(0.22, 1, 0.36, 1) both;
    margin-inline: auto !important;
  }
  body.eli-luxury-auth.eli-auth-compact .eli-auth-lux-card {
    max-width: 470px !important;
    width: min(100%, 470px) !important;
  }
  body.eli-luxury-auth.eli-auth-wide .eli-auth-lux-card {
    max-width: 780px !important;
  }
  body.eli-luxury-auth .eli-auth-lux-card::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: linear-gradient(90deg, #3b0764 0%, #7c3aed 42%, #facc15 74%, #eab308 100%);
    pointer-events: none;
  }
  body.eli-luxury-auth .eli-auth-lux-card::after {
    content: "";
    position: absolute;
    top: -90px;
    right: -90px;
    width: 220px;
    height: 220px;
    border-radius: 999px;
    background: radial-gradient(
      circle,
      rgba(250, 204, 21, 0.16) 0%,
      rgba(124, 58, 237, 0.08) 48%,
      transparent 72%
    );
    pointer-events: none;
    animation: eliAuthGlowDrift 8s ease-in-out infinite;
  }
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card,
  html.dark body.eli-luxury-auth .eli-auth-lux-card {
    background: rgba(31, 13, 62, 0.88) !important;
    border-color: rgba(250, 204, 21, 0.28) !important;
    box-shadow:
      0 28px 72px rgba(0, 0, 0, 0.58),
      0 0 0 1px rgba(124, 58, 237, 0.22),
      inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
  }
  .eli-auth-crest {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    margin-bottom: 20px;
    position: relative;
    z-index: 2;
  }
  .eli-auth-crest-emblem {
    width: 58px;
    height: 58px;
    border-radius: 18px;
    background: linear-gradient(145deg, #3b0764 0%, #6d28d9 100%);
    border: 2px solid #facc15;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 12px 28px rgba(59, 7, 100, 0.30), 0 0 0 5px rgba(250, 204, 21, 0.14);
    margin-bottom: 12px;
  }
  .eli-auth-crest-emblem svg {
    width: 28px !important;
    height: 28px !important;
    stroke: #facc15 !important;
    fill: none !important;
    display: block !important;
  }
  .eli-auth-crest-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 4px 13px;
    border-radius: 999px;
    background: linear-gradient(135deg, rgba(109, 40, 217, 0.10), rgba(250, 204, 21, 0.16));
    border: 1px solid rgba(109, 40, 217, 0.22);
    color: #4c1d95;
    font-size: 11.5px;
    font-weight: 800;
    letter-spacing: 0.55px;
    text-transform: uppercase;
  }
  html[data-theme="dark"] .eli-auth-crest-pill,
  html.dark .eli-auth-crest-pill {
    background: rgba(250, 204, 21, 0.13);
    border-color: rgba(250, 204, 21, 0.36);
    color: #facc15;
  }
  .eli-auth-crest-line {
    width: 56px;
    height: 3px;
    border-radius: 999px;
    margin-top: 12px;
    background: linear-gradient(90deg, #6d28d9, #facc15);
  }
  body.eli-luxury-auth .eli-auth-lux-card h1,
  body.eli-luxury-auth .eli-auth-lux-card h2 {
    color: #2e1065 !important;
    font-weight: 900 !important;
    letter-spacing: -0.02em;
    text-shadow: 0 4px 18px rgba(109, 40, 217, 0.14);
  }
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card h1,
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card h2,
  html.dark body.eli-luxury-auth .eli-auth-lux-card h1,
  html.dark body.eli-luxury-auth .eli-auth-lux-card h2 {
    color: #ffffff !important;
    text-shadow: 0 4px 18px rgba(0, 0, 0, 0.45);
  }
  body.eli-luxury-auth .eli-auth-lux-card p { color: #5b4b73; }
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card p,
  html.dark body.eli-luxury-auth .eli-auth-lux-card p {
    color: rgba(241, 236, 255, 0.84);
  }
  body.eli-luxury-auth .eli-auth-lux-card label {
    font-weight: 800 !important;
    font-size: 13px !important;
    color: #3b0764 !important;
    margin-bottom: 6px;
  }
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card label,
  html.dark body.eli-luxury-auth .eli-auth-lux-card label {
    color: #f3e8ff !important;
  }
  body.eli-luxury-auth .eli-auth-lux-card input[type="text"],
  body.eli-luxury-auth .eli-auth-lux-card input[type="email"],
  body.eli-luxury-auth .eli-auth-lux-card input[type="password"],
  body.eli-luxury-auth .eli-auth-lux-card input[type="tel"],
  body.eli-luxury-auth .eli-auth-lux-card input[type="number"],
  body.eli-luxury-auth .eli-auth-lux-card select,
  body.eli-luxury-auth .eli-auth-lux-card textarea {
    width: 100%;
    min-height: 48px;
    padding: 11px 15px !important;
    border-radius: 14px !important;
    border: 1.5px solid rgba(109, 40, 217, 0.22) !important;
    background: #fcfbff !important;
    color: #1f0e38 !important;
    font-size: 14.5px !important;
    box-shadow: inset 0 1px 2px rgba(46, 16, 101, 0.04) !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease, background 0.2s ease !important;
    outline: none !important;
  }
  body.eli-luxury-auth .eli-auth-lux-card input[type="file"] {
    width: 100%;
    padding: 12px 14px !important;
    border-radius: 14px !important;
    border: 1.5px dashed rgba(109, 40, 217, 0.36) !important;
    background: rgba(124, 58, 237, 0.04) !important;
    color: #3b0764 !important;
    cursor: pointer;
  }
  body.eli-luxury-auth .eli-auth-lux-card input:focus,
  body.eli-luxury-auth .eli-auth-lux-card select:focus,
  body.eli-luxury-auth .eli-auth-lux-card textarea:focus {
    border-color: #6d28d9 !important;
    background: #ffffff !important;
    box-shadow: 0 0 0 4px rgba(109, 40, 217, 0.14), 0 4px 14px rgba(76, 29, 149, 0.08) !important;
  }
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card input[type="text"],
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card input[type="email"],
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card input[type="password"],
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card input[type="tel"],
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card input[type="number"],
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card select,
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card textarea,
  html.dark body.eli-luxury-auth .eli-auth-lux-card input[type="text"],
  html.dark body.eli-luxury-auth .eli-auth-lux-card input[type="email"],
  html.dark body.eli-luxury-auth .eli-auth-lux-card input[type="password"],
  html.dark body.eli-luxury-auth .eli-auth-lux-card input[type="tel"],
  html.dark body.eli-luxury-auth .eli-auth-lux-card input[type="number"],
  html.dark body.eli-luxury-auth .eli-auth-lux-card select,
  html.dark body.eli-luxury-auth .eli-auth-lux-card textarea {
    background: rgba(18, 6, 38, 0.85) !important;
    color: #ffffff !important;
    border-color: rgba(250, 204, 21, 0.28) !important;
  }
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card input[type="file"],
  html.dark body.eli-luxury-auth .eli-auth-lux-card input[type="file"] {
    background: rgba(250, 204, 21, 0.06) !important;
    border-color: rgba(250, 204, 21, 0.38) !important;
    color: #f3e8ff !important;
  }
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card input:focus,
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card select:focus,
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card textarea:focus,
  html.dark body.eli-luxury-auth .eli-auth-lux-card input:focus,
  html.dark body.eli-luxury-auth .eli-auth-lux-card select:focus,
  html.dark body.eli-luxury-auth .eli-auth-lux-card textarea:focus {
    border-color: #facc15 !important;
    background: rgba(24, 9, 49, 0.96) !important;
    box-shadow: 0 0 0 4px rgba(250, 204, 21, 0.16) !important;
  }
  .eli-pw-wrap {
    position: relative !important;
    width: 100% !important;
    display: block !important;
  }
  .eli-pw-wrap > input { padding-inline-end: 46px !important; }
  .eli-pw-eye {
    position: absolute !important;
    top: 50% !important;
    inset-inline-end: 10px !important;
    transform: translateY(-50%) !important;
    width: 34px !important;
    height: 34px !important;
    min-width: 34px !important;
    min-height: 34px !important;
    padding: 0 !important;
    margin: 0 !important;
    border: none !important;
    border-radius: 10px !important;
    background: transparent !important;
    color: #6d28d9 !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    cursor: pointer !important;
    box-shadow: none !important;
    z-index: 3 !important;
  }
  .eli-pw-eye:hover {
    background: rgba(109, 40, 217, 0.10) !important;
    color: #3b0764 !important;
  }
  html[data-theme="dark"] .eli-pw-eye,
  html.dark .eli-pw-eye { color: #facc15 !important; }
  .eli-pw-eye svg {
    width: 19px !important;
    height: 19px !important;
    stroke: currentColor !important;
    fill: none !important;
    display: block !important;
  }
  body.eli-luxury-auth .eli-auth-lux-card button[type="submit"],
  body.eli-luxury-auth .eli-auth-lux-card input[type="submit"] {
    width: 100%;
    min-height: 50px !important;
    padding: 12px 22px !important;
    border-radius: 14px !important;
    border: 1.5px solid rgba(250, 204, 21, 0.58) !important;
    background: linear-gradient(135deg, #3b0764 0%, #5b21b6 54%, #7c3aed 100%) !important;
    color: #facc15 !important;
    font-size: 15px !important;
    font-weight: 900 !important;
    letter-spacing: 0.25px;
    cursor: pointer !important;
    box-shadow: 0 12px 28px rgba(59, 7, 100, 0.30) !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease, filter 0.2s ease !important;
  }
  body.eli-luxury-auth .eli-auth-lux-card button[type="submit"]:hover,
  body.eli-luxury-auth .eli-auth-lux-card input[type="submit"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 16px 34px rgba(59, 7, 100, 0.42), 0 0 0 3px rgba(250, 204, 21, 0.22) !important;
    filter: brightness(1.06);
  }
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card button[type="submit"],
  html.dark body.eli-luxury-auth .eli-auth-lux-card button[type="submit"] {
    background: linear-gradient(135deg, #facc15 0%, #eab308 100%) !important;
    color: #2e1065 !important;
    border-color: #fde047 !important;
    box-shadow: 0 12px 30px rgba(250, 204, 21, 0.28) !important;
  }
  body.eli-luxury-auth .eli-auth-lux-card a:not(.btn):not(.button) {
    color: #5b21b6;
    font-weight: 700;
    text-decoration: none;
  }
  body.eli-luxury-auth .eli-auth-lux-card a:not(.btn):not(.button):hover {
    color: #3b0764;
    text-decoration: underline;
  }
  html[data-theme="dark"] body.eli-luxury-auth .eli-auth-lux-card a:not(.btn):not(.button),
  html.dark body.eli-luxury-auth .eli-auth-lux-card a:not(.btn):not(.button) {
    color: #facc15;
  }
  .eli-auth-trust {
    margin-top: 20px;
    padding-top: 14px;
    border-top: 1px solid rgba(109, 40, 217, 0.12);
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    font-size: 12px;
    font-weight: 700;
    color: #6b5b82;
  }
  html[data-theme="dark"] .eli-auth-trust,
  html.dark .eli-auth-trust {
    border-top-color: rgba(250, 204, 21, 0.16);
    color: rgba(243, 232, 255, 0.72);
  }
  .eli-auth-trust svg {
    width: 15px !important;
    height: 15px !important;
    stroke: #6d28d9 !important;
    fill: none !important;
    flex-shrink: 0;
  }
  html[data-theme="dark"] .eli-auth-trust svg,
  html.dark .eli-auth-trust svg { stroke: #facc15 !important; }
  @media (max-width: 560px) {
    body.eli-luxury-auth .eli-auth-lux-card {
      padding: 26px 20px 24px !important;
      border-radius: 22px !important;
    }
  }
</style>
<script>
(function(){
  if (window.__ELI_LUXURY_AUTH_V1) return;
  window.__ELI_LUXURY_AUTH_V1 = true;

  var p = (window.location.pathname || '/').toLowerCase().replace(/\/+$/, '') || '/';
  var loginPaths = [
    '/login', '/signin', '/admin/login', '/student/login',
    '/auth/login', '/forgot-password', '/reset-password'
  ];
  var regPaths = ['/register', '/signup', '/student/register'];
  var teachPaths = ['/teacher', '/teacher/login', '/teacher/register', '/teachers/apply'];

  var isLogin = loginPaths.indexOf(p) !== -1 || p.indexOf('/reset-password/') === 0;
  var isReg = regPaths.indexOf(p) !== -1;
  var isTeach = teachPaths.indexOf(p) !== -1;
  if (!isLogin && !isReg && !isTeach) return;

  function isAr() {
    var l = (document.documentElement.getAttribute('lang') || '').toLowerCase();
    var d = (document.documentElement.getAttribute('dir') || document.body.getAttribute('dir') || '').toLowerCase();
    return l.indexOf('ar') === 0 || d === 'rtl';
  }

  var EYE_O = '<svg viewBox="0 0 24 24" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    + '<path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z"/><circle cx="12" cy="12" r="3"/></svg>';
  var EYE_C = '<svg viewBox="0 0 24 24" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    + '<path d="M17.94 17.94A10.94 10.94 0 0 1 12 19c-7 0-11-7-11-7a21.8 21.8 0 0 1 5.06-5.94"/>'
    + '<path d="M9.9 4.24A10.94 10.94 0 0 1 12 5c7 0 11 7 11 7a21.8 21.8 0 0 1-3.17 4.35"/>'
    + '<path d="M14.12 14.12a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/></svg>';
  var CAP = '<svg viewBox="0 0 24 24" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
    + '<path d="M22 10L12 5 2 10l10 5 10-5z"/>'
    + '<path d="M6 12.5V17c0 1.4 2.7 2.5 6 2.5s6-1.1 6-2.5v-4.5"/><path d="M22 10v5"/></svg>';
  var SHD = '<svg viewBox="0 0 24 24" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    + '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'
    + '<polyline points="9 12 11 14 15 10"/></svg>';

  function addPwToggles(root) {
    root.querySelectorAll('input[type="password"]').forEach(function(inp) {
      if (inp.closest('.eli-pw-wrap') || inp.dataset.eliPwReady === '1') return;
      inp.dataset.eliPwReady = '1';
      var w = document.createElement('div');
      w.className = 'eli-pw-wrap';
      inp.parentNode.insertBefore(w, inp);
      w.appendChild(inp);
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'eli-pw-eye';
      b.setAttribute('aria-label', 'Toggle password');
      b.innerHTML = EYE_O;
      b.addEventListener('click', function() {
        var s = inp.type === 'text';
        inp.type = s ? 'password' : 'text';
        b.innerHTML = s ? EYE_O : EYE_C;
      });
      w.appendChild(b);
    });
  }

  function syncLbl() {
    var ar = isAr();
    document.querySelectorAll('.eli-auth-crest-pill').forEach(function(el) {
      if (isTeach) {
        el.textContent = ar ? 'معهد ELI · بوابة الأساتذة' : 'ELI Institute · Instructor Portal';
      } else if (isReg) {
        el.textContent = ar ? 'معهد ELI · إنشاء حساب' : 'ELI Institute · Student Registration';
      } else {
        el.textContent = ar ? 'معهد ELI · البوابة الموحّدة' : 'ELI Institute · Unified Portal';
      }
    });
    document.querySelectorAll('.eli-auth-trust-txt').forEach(function(el) {
      el.textContent = ar
        ? 'دخول آمن ومشفّر · معهد ELI بسكرة'
        : 'Secure Encrypted Access · ELI Institute Biskra';
    });
  }

  function run() {
    var allForms = Array.prototype.slice.call(document.querySelectorAll('form'));
    var forms = allForms.filter(function(f) {
      return !f.closest('header, nav, footer, #eliChatWidget');
    });
    if (!forms.length && isTeach) return;

    var wide = isReg || isTeach || forms.some(function(f) {
      var fields = f.querySelectorAll('input:not([type="hidden"]), select, textarea');
      return fields.length >= 5 || !!f.querySelector('input[type="file"]');
    });
    document.body.classList.add('eli-luxury-auth');
    document.body.classList.toggle('eli-auth-compact', !wide);
    document.body.classList.toggle('eli-auth-wide', wide);

    var cards = [];
    forms.forEach(function(f) {
      var sel = '.card, .auth-card, .login-card, .panel, .box, .form-card, .teacher-card, article';
      var c = f.closest(sel) || f;
      if (c === document.body || c === document.documentElement) c = f;
      if (cards.indexOf(c) === -1) {
        cards.push(c);
        c.classList.add('eli-auth-lux-card');
        addPwToggles(c);
      }
    });

    var mainCard = cards[0];
    if (mainCard && !mainCard.querySelector('.eli-auth-crest')) {
      var cr = document.createElement('div');
      cr.className = 'eli-auth-crest';
      cr.innerHTML =
        '<div class="eli-auth-crest-emblem" aria-hidden="true">' + CAP + '</div>' +
        '<span class="eli-auth-crest-pill">ELI Institute · Unified Portal</span>' +
        '<div class="eli-auth-crest-line" aria-hidden="true"></div>';
      mainCard.insertBefore(cr, mainCard.firstChild);

      var tr = document.createElement('div');
      tr.className = 'eli-auth-trust';
      tr.innerHTML = SHD + '<span class="eli-auth-trust-txt">Secure Encrypted Access · ELI Institute Biskra</span>';
      mainCard.appendChild(tr);
    }
    syncLbl();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run);
  else run();

  var tmr = null;
  new MutationObserver(function() {
    clearTimeout(tmr);
    tmr = setTimeout(syncLbl, 80);
  }).observe(document.documentElement, { attributes: true, attributeFilter: ['lang', 'dir'] });
})();
</script>
<!-- ELI_LUXURY_AUTH_END -->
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
