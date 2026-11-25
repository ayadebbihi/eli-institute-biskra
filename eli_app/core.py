              
import os
import sys
import sqlite3
import secrets
import json
import re
import uuid

import smtplib
import ssl
from email.message import EmailMessage
from datetime import datetime, timedelta
from functools import wraps

from flask import (
    Flask, request, redirect, url_for, session,
    render_template_string, flash as flask_flash, abort, send_from_directory
)
from werkzeug.utils import secure_filename
from getpass import getpass
from contextlib import contextmanager

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from .templates import BASE, HOME

# --------------------------------------------------
# Eli Institute Placement Test
# --------------------------------------------------

# Keep writable data and static assets beside app.py, not inside this package.
if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__, static_folder=os.path.join(BASE_DIR, "static"))

@app.before_request
def require_student_account_for_student_actions():
    """Keep ELI's public website visible; require an account only for student actions.

    Visitors can browse the homepage and public information pages without signing in.
    A student must sign in before opening courses, placement tests, bookings,
    registrations, or the student portal.
    """
    endpoint = request.endpoint or ""
    path = request.path or "/"

    # Maintenance Mode: When enabled by Admin, show the Maintenance page to visitors/students
    # while keeping /admin, /student/login (for admin login), /static, and /health accessible!
    if endpoint not in {"static", "student_login", "health"} and not path.startswith(("/admin", "/static")):
        if not session.get("admin_logged_in"):
            m_cfg = get_maintenance_settings()
            if m_cfg.get("enabled"):
                c_cfg = get_contact_settings()
                maint_html = render_template_string("""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=1160">
  <title>{{ m_cfg.title }} · ELI Institute</title>
  <style>
    *{box-sizing:border-box}
    body{margin:0;min-height:100vh;font-family:'Segoe UI',Tahoma,Arial,sans-serif;background:radial-gradient(circle at top right,#47257A,#1e0b3b 70%);color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:24px}
    .maint-card{max-width:1040px;width:100%;border-radius:28px;overflow:hidden;background:rgba(32,12,62,.88);border:2px solid rgba(255,222,0,.45);box-shadow:0 26px 70px rgba(0,0,0,.45);display:grid;grid-template-columns:minmax(0,1fr) minmax(300px,1.15fr);align-items:center}
    .maint-copy{padding:36px 40px}
    .maint-pill{display:inline-flex;align-items:center;gap:8px;padding:6px 14px;border-radius:999px;background:rgba(255,222,0,.16);border:1px solid rgba(255,222,0,.6);color:#ffde00;font-size:11.5px;font-weight:900;letter-spacing:1px;text-transform:uppercase;margin-bottom:14px}
    .maint-copy h1{margin:0 0 12px;font-size:clamp(26px,3.2vw,38px);line-height:1.15;color:#fff}
    .maint-copy p{margin:0 0 22px;font-size:16px;line-height:1.65;color:rgba(255,255,255,.9)}
    .maint-contact{padding:14px 16px;border-radius:16px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.16);font-size:13.5px;line-height:1.6;color:#e9d8fd}
    .maint-media{height:100%;min-height:320px;background:#240d47}
    .maint-media img{display:block;width:100%;height:100%;object-fit:cover}
    .maint-admin-link{margin-top:16px;font-size:12px;color:rgba(255,255,255,.45);text-decoration:none}
    .maint-admin-link:hover{color:#ffde00}
    @media(max-width:820px){.maint-card{grid-template-columns:1fr}.maint-media{order:-1;min-height:220px;max-height:260px}.maint-copy{padding:26px 24px}}
  </style>
</head>
<body>
  <div class="maint-card">
    <div class="maint-copy">
      <span class="maint-pill">🛠️ ELI INSTITUTE BISKRA</span>
      <h1>{{ m_cfg.title }}</h1>
      <p>{{ m_cfg.message }}</p>
      <div class="maint-contact">
        <strong>Need urgent assistance?</strong><br>
        📞 {{ c_cfg.phone1 }}{% if c_cfg.phone2 %} / {{ c_cfg.phone2 }}{% endif %}<br>
        📍 {{ c_cfg.address_line1 }}, {{ c_cfg.city_country }}
      </div>
    </div>
    <div class="maint-media">
      <img src="{{ url_for('static', filename=m_cfg.image) }}" alt="Website Under Maintenance">
    </div>
  </div>
  <a class="maint-admin-link" href="{{ url_for('student_login', next='/admin') }}">Staff / Admin Access →</a>
</body>
</html>""", m_cfg=m_cfg, c_cfg=c_cfg)
                return maint_html, 503

    # Public entry points and static assets must remain accessible to everyone.
    public_endpoints = {
        "home", "about_eli", "contact", "terms_privacy", "test_info", "news_events", "site_search", "api_live_search",
        "student_login", "student_signup", "student_logout", "static",
        "health",
        "courses", "category_details", "start_learning_choice",
        "begin_from_a0_kind", "begin_a0_format_selected", "schedules", "book_schedule", "student_booking_detail",
        "level_courses_after_test", "level_course_format_choice", "level_course_kind_choice", "online_courses", "managed_course_detail", "online_course_register",
        "placement_test_page", "register_student", "start_test", "test", "submit_test", "listening_audio",
        "world_of_eli_subscribe", "submit_course_review", "teacher_portal", "teacher_logout", "public_teacher_profile",
        "chargily_webhook", "chargily_return", "chargily_start_checkout", "chargily_test_simulator", "download_certificate_pdf",
        "service_worker_js", "pwa_manifest_json", "api_live_notifications", "api_toggle_push_notifications",
    }
    if endpoint in public_endpoints or path.startswith(("/admin", "/teacher")) or path == "/health":
        return None

    # Public browsing is allowed. Account creation is required only when a
    # visitor starts an assessment or accesses the student portal.
    protected_prefixes = (
        "/student/account", "/student/profile/",
    )
    needs_student_account = (path == "/register" or any(path.startswith(prefix) for prefix in protected_prefixes))
    if needs_student_account and not session.get("student_account_id"):
        target = request.full_path if request.query_string else path
        return redirect(url_for("student_signup", next=target))
    return None


def flash(message, category=None):
    """Unified notification helper across all public, student, and admin pages."""
    if category is None:
        value = str(message).lower()
        error_terms = ("incorrect", "invalid", "wrong", "failed", "expired", "must ",
                       "at least", "too many", "too long", "does not match",
                       "do not match", "not assigned", "not deleted", "please choose",
                       "please complete", "please enter", "please select", "cannot",
                       "could not", "already exists", "already taken", "already registered")
        logout_terms = ("logged out", "signed out", "see you soon")
        welcome_terms = ("welcome back", "welcome to eli")
        success_terms = ("success", "saved", "updated", "created", "published",
                         "deleted", "uploaded", "approved", "unlocked", "added")
        if any(term in value for term in error_terms):
            category = "error"
        elif any(term in value for term in logout_terms):
            category = "logout"
        elif any(term in value for term in welcome_terms):
            category = "welcome"
        elif any(term in value for term in success_terms):
            category = "success"
        else:
            category = "info"
    flask_flash(message, category)


DB_PATH = os.path.join(BASE_DIR, "eli_results.db")
AUDIO_DIR = os.path.join(BASE_DIR, "static", "listening_audio")
os.makedirs(AUDIO_DIR, exist_ok=True)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024 * 1024  # Support multi-gigabyte long course videos


def load_secret_key():
    # يمكن تحديد المفتاح من متغير بيئة عند الحاجة
    env_key = os.environ.get("ELI_SECRET_KEY")
    if env_key:
        return env_key

    # إنشاء مفتاح ثابت محليًا حتى لا تتعطل الجلسات
    # عند إعادة تشغيل التطبيق
    key_path = os.path.join(BASE_DIR, ".eli_secret_key")

    if os.path.exists(key_path):
        with open(key_path, "r", encoding="utf-8") as file:
            saved_key = file.read().strip()

        if saved_key:
            return saved_key

        raise RuntimeError(
            "The .eli_secret_key file is empty."
        )

    new_key = secrets.token_urlsafe(48)

    try:
        with open(
            key_path, "x", encoding="utf-8"
        ) as file:
            file.write(new_key)

    except FileExistsError:
        # التعامل مع احتمال إنشاء الملف بالتزامن
        with open(key_path, "r", encoding="utf-8") as file:
            saved_key = file.read().strip()

        if not saved_key:
            raise RuntimeError(
                "Unable to load the secret key."
            )

        return saved_key

    try:
        os.chmod(key_path, 0o600)
    except OSError:
        pass

    return new_key


app.secret_key = load_secret_key()

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=(
        os.environ.get("ELI_COOKIE_SECURE", "0") == "1"
    ),
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
    MAX_CONTENT_LENGTH=50 * 1024 * 1024 * 1024,
)


@app.after_request
def add_security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(self), microphone=(self), geolocation=()")
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self' https:; img-src 'self' data: blob: https:; media-src 'self' data: blob: https:; "
        "frame-src 'self' https://www.youtube.com https://youtube.com https://www.youtube-nocookie.com "
        "https://player.vimeo.com https://vimeo.com https:; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://www.gstatic.com; "
        "font-src 'self' data: https://fonts.gstatic.com https:; "
        "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://translate.google.com https://translate.googleapis.com https://www.gstatic.com; "
        "connect-src 'self' https://translate.googleapis.com https:; "
        "object-src 'none'; base-uri 'self'; frame-ancestors 'self'"
    )
    response.headers.setdefault("Cache-Control", "no-store")
    return response

from markupsafe import Markup, escape as html_escape

@app.template_filter("eli_chat_format")
def eli_chat_format(text, booking_id=0):
    """Turn URLs and Google Meet links inside chat messages into interactive clickable links."""
    if not text:
        return Markup("")
    escaped = str(html_escape(str(text)))
    url_pattern = re.compile(
        r'((?:https?://|www\.|meet\.google\.com/)[^\s<>&"\']+)',
        re.IGNORECASE,
    )

    def _replace_url(match):
        raw_url = match.group(1)
        trailing = ""
        while raw_url and raw_url[-1] in ".,!?;:)":
            trailing = raw_url[-1] + trailing
            raw_url = raw_url[:-1]
        href = raw_url if re.match(r"^https?://", raw_url, re.IGNORECASE) else f"https://{raw_url}"
        is_meet = "meet.google.com" in raw_url.lower()
        link_badge = "🎥 " if is_meet else "🔗 "
        return (
            f'<a href="{href}" target="_blank" rel="noopener noreferrer" class="eli-chat-link">'
            f'{link_badge}{raw_url} ↗</a>{trailing}'
        )

    return Markup(url_pattern.sub(_replace_url, escaped))

CATEGORY_LEVEL_DISPLAY = {
    "kids": {
        "A0": "A0 (Kids Starter)",
        "A1": "A1 (Kids 1)",
        "A2": "A2 (Kids 2)",
        "B1": "B1 (Kids 3)",
        "B2": "B2 (Kids 4)",
        "C1": "C1 (Kids 5)",
    },
    "teens": {
        "A0": "A0 (T1.1)",
        "A1": "A1 (T1)",
        "A2": "A2 (T2)",
        "B1": "B1 (T3)",
        "B2": "B2 (T4.1)",
        "C1": "C1 (T4)",
    },
    "adults": {
        "A0": "A0",
        "A1": "A1",
        "A2": "A2",
        "B1": "B1",
        "B2": "B2",
        "C1": "C1",
    },
}


def format_level_label(level, category=""):
    """Format CEFR level with official Kids/Teens sub-labels:
    - Kids:  A0 (Kids Starter), A1 (Kids 1), A2 (Kids 2), B1 (Kids 3), B2 (Kids 4), C1 (Kids 5)
    - Teens: A0 (T1.1), A1 (T1), A2 (T2), B1 (T3), B2 (T4.1), C1 (T4)
    - Adults: A0, A1, A2, B1, B2, C1
    """
    raw = (level or "").strip()
    if not raw:
        return ""
    up = raw.upper()
    cat_low = (category or "").strip().lower()
    if "kid" in cat_low:
        cat_key = "kids"
    elif "teen" in cat_low:
        cat_key = "teens"
    else:
        cat_key = "adults"
    mapping = CATEGORY_LEVEL_DISPLAY.get(cat_key, {})
    for code, full_lbl in mapping.items():
        if up == code or up.startswith(code + " "):
            return full_lbl
    return raw


app.jinja_env.filters["level_label"] = format_level_label


CATEGORIES = {
    "kids": {
        "name": "Kids",
        "age": "5–9 years",
        "levels": ["A0", "A1", "A2", "B1", "B2", "C1"],
        "level_labels": ["A0 (Kids Starter)", "A1 (Kids 1)", "A2 (Kids 2)", "B1 (Kids 3)", "B2 (Kids 4)", "C1 (Kids 5)"],
        "descriptions": ["Kids Starter (Pre-beginner)", "Kids 1 (Beginner)", "Kids 2 (Elementary)", "Kids 3 (Intermediate)", "Kids 4 (Upper Intermediate)", "Kids 5 (Advanced)"],
    },
    "teens": {
        "name": "Teens",
        "age": "10–14 years",
        "levels": ["A0", "A1", "A2", "B1", "B2", "C1"],
        "level_labels": ["A0 (T1.1)", "A1 (T1)", "A2 (T2)", "B1 (T3)", "B2 (T4.1)", "C1 (T4)"],
        "descriptions": ["T1.1 (Pre-beginner)", "T1 (Beginner)", "T2 (Elementary)", "T3 (Intermediate)", "T4.1 (Upper Intermediate)", "T4 (Advanced)"],
    },
    "adults": {
        "name": "Adults",
        "age": "15+ years",
        "levels": ["A0", "A1", "A2", "B1", "B2", "C1"],
        "descriptions": [
            "Pre-beginner", "Beginner", "Elementary",
            "Intermediate", "Upper-Intermediate", "Advanced"
        ],
    },
}




def get_dynamic_group_labels():
    """Return all active Group labels ('Group 01', 'Group 02'...) dynamically from course_schedules."""
    nums = {1, 2, 3, 4, 5, 6}
    try:
        with get_db() as conn:
            rows = conn.execute("SELECT DISTINCT COALESCE(group_number, 1) AS gn FROM course_schedules WHERE active=1").fetchall()
            for r in rows:
                if r["gn"] and int(r["gn"]) >= 1:
                    nums.add(int(r["gn"]))
    except Exception:
        pass
    return [f"Group {n:02d}" for n in sorted(nums)]


def check_duplicate_registration_identity(conn, full_name="", email="", username="", exclude_student_id=None, exclude_teacher_id=None):
    """Enforce strict account identity rules across Student & Teacher registrations:
    1. Username MUST ALWAYS be unique across both student_accounts and teacher_accounts.
    2. Full Name + Email CANNOT both be identical to an existing registered account
       (the same Full Name is allowed ONLY if the Email is different, and the same Email is allowed ONLY if the Full Name is different).
    Returns (is_duplicate: bool, error_banner_message: str).
    """
    fn_clean = " ".join((full_name or "").strip().split()).lower()
    em_clean = (email or "").strip().lower()
    un_clean = (username or "").strip().lower()

    # 1. Check Username uniqueness (must NEVER be the same as any previous student or teacher)
    if un_clean:
        stu_u = conn.execute(
            "SELECT id, full_name FROM student_accounts WHERE (LOWER(TRIM(username)) = ? OR LOWER(TRIM(email)) = ?)"
            + (" AND id != ?" if exclude_student_id else ""),
            ((un_clean, un_clean, exclude_student_id) if exclude_student_id else (un_clean, un_clean)),
        ).fetchone()
        if stu_u:
            return (
                True,
                f"Account Already Exists!||The username '@{username.strip()}' is already registered on the website. Please Log In to your existing account or choose a different username.",
            )
        tch_u = conn.execute(
            "SELECT id, full_name FROM teacher_accounts WHERE LOWER(TRIM(username)) = ?"
            + (" AND id != ?" if exclude_teacher_id else ""),
            ((un_clean, exclude_teacher_id) if exclude_teacher_id else (un_clean,)),
        ).fetchone()
        if tch_u:
            return (
                True,
                f"Account Already Exists!||The username '@{username.strip()}' is already taken by an instructor. Please Log In or choose a different username.",
            )

    # 2. Check Full Name + Email combination (cannot have both the same Full Name AND the same Email as an existing account)
    if fn_clean and em_clean and "@" in em_clean:
        stu_ne = conn.execute(
            """SELECT id, full_name, username, contact_email, email FROM student_accounts
               WHERE LOWER(TRIM(full_name)) = ?
                 AND (LOWER(TRIM(contact_email)) = ? OR LOWER(TRIM(email)) = ?)"""
            + (" AND id != ?" if exclude_student_id else ""),
            ((fn_clean, em_clean, em_clean, exclude_student_id) if exclude_student_id else (fn_clean, em_clean, em_clean)),
        ).fetchone()
        if stu_ne:
            return (
                True,
                f"Account Already Registered!||An account with the same Full Name ({full_name.strip()}) and Email ({email.strip()}) is already registered on the website. Please Log In instead of registering again, or use a different email/username.",
            )

        tch_ne = conn.execute(
            """SELECT id, full_name, username, email FROM teacher_accounts
               WHERE LOWER(TRIM(full_name)) = ? AND LOWER(TRIM(email)) = ?"""
            + (" AND id != ?" if exclude_teacher_id else ""),
            ((fn_clean, em_clean, exclude_teacher_id) if exclude_teacher_id else (fn_clean, em_clean)),
        ).fetchone()
        if tch_ne:
            return (
                True,
                f"Account Already Registered!||A teacher account with the same Full Name ({full_name.strip()}) and Email ({email.strip()}) already exists. Please Sign In to your Teacher Workspace or use a different username.",
            )

    return False, ""




def resolve_or_validate_student_account(
    conn,
    full_name="",
    phone="",
    email="",
    username="",
    password="",
    needs_account=False,
    logged_in_account=None,
):
    """
    Smart Single-Account Multi-Course Resolver:
    - Allows a student to register for unlimited courses (In-Class, Live, Online) under ONE single account
      using the same Email, same Full Name, and same Username.
    - Prevents duplicate accounts from being created for the same person.
    - If the student is not logged in but enters their existing Username & Password (or matching identity),
      automatically links the new course to their existing account!
    Returns: (ok: bool, error_banner_message: str, existing_account_dict_or_None)
    """
    if logged_in_account:
        return True, "", dict(logged_in_account)

    fn_clean = " ".join((full_name or "").strip().split()).lower()
    em_clean = (email or "").strip().lower()
    un_clean = (username or "").strip().lower()
    ph_digits = re.sub(r"\D+", "", phone or "")[-8:]

    # 1. Check if username is taken by a teacher account
    if un_clean:
        tch_u = conn.execute(
            "SELECT id, full_name FROM teacher_accounts WHERE LOWER(TRIM(username)) = ?",
            (un_clean,),
        ).fetchone()
        if tch_u:
            return (
                False,
                f"Username Already Taken!||The username '@{username.strip()}' is used by an instructor. Please choose a different username.",
                None,
            )

    # 2. Look up existing student account by Username or Email
    by_user = None
    if un_clean:
        by_user = conn.execute(
            "SELECT * FROM student_accounts WHERE LOWER(TRIM(username)) = ? OR LOWER(TRIM(email)) = ?",
            (un_clean, un_clean),
        ).fetchone()

    by_email = None
    if em_clean and "@" in em_clean:
        by_email = conn.execute(
            "SELECT * FROM student_accounts WHERE LOWER(TRIM(contact_email)) = ? OR LOWER(TRIM(email)) = ?",
            (em_clean, em_clean),
        ).fetchone()

    # If both Username and Email were provided, but they belong to two different existing accounts
    if by_user and by_email and by_user["id"] != by_email["id"]:
        return (
            False,
            f"Account Conflict Detected!||The username '@{username.strip()}' and email '{email.strip()}' belong to two different accounts. Please Log In with your existing account (@{by_email['username'] or by_email['email']}) first.",
            None,
        )

    target_acct = by_user or by_email
    if not target_acct and fn_clean and ph_digits:
        by_name = conn.execute(
            "SELECT * FROM student_accounts WHERE LOWER(TRIM(full_name)) = ?",
            (fn_clean,),
        ).fetchall()
        for r in by_name:
            r_digits = re.sub(r"\D+", "", r["phone"] or "")[-8:]
            if r_digits and r_digits == ph_digits:
                target_acct = r
                break

    if target_acct:
        target_dict = dict(target_acct)
        acct_user = (target_dict.get("username") or target_dict.get("email") or "").strip()
        acct_name_clean = " ".join((target_dict.get("full_name") or "").strip().split()).lower()
        acct_email_clean = (target_dict.get("contact_email") or target_dict.get("email") or "").strip().lower()

        if needs_account:
            # If the student entered the correct password for their existing account -> reuse it seamlessly!
            if password and check_password_hash(target_dict["password_hash"], password):
                if by_email and un_clean and un_clean != acct_user.lower():
                    # They entered their right password and email, we keep their original username so no duplicate is made
                    pass
                return True, "", target_dict

            # If they matched by username, but password was wrong:
            if by_user and not check_password_hash(target_dict["password_hash"], password):
                if fn_clean == acct_name_clean or (em_clean and em_clean == acct_email_clean):
                    return (
                        False,
                        f"Incorrect Password for Your Account!||You already have an ELI account (@{acct_user}). Please enter your correct password or Log In first to add this course to your account.",
                        None,
                    )
                return (
                    False,
                    f"Username Already Taken!||The username '@{username.strip()}' is already taken by another student. Please choose a different username.",
                    None,
                )

            # If they matched by email (or name+phone), but typed a different username or wrong password:
            if by_email:
                return (
                    False,
                    f"Account Already Exists for This Email!||Your email '{email.strip()}' is already linked to account '@{acct_user}'. Please Log In with '@{acct_user}' (or enter '@{acct_user}' and its password below) so all your courses stay in one single account.",
                    None,
                )

            return (
                False,
                f"Account Already Exists!||You already have an ELI account (@{acct_user}). Please Log In first or enter '@{acct_user}' and your correct password to add this course.",
                None,
            )

        # When needs_account is False (e.g. In-Class course registration):
        # If the email belongs to a completely different student name, warn them; otherwise link to the existing account!
        if by_email and fn_clean and acct_name_clean and fn_clean != acct_name_clean:
            return (
                False,
                f"Email Already Linked to Another Student!||The email '{email.strip()}' is registered under another student name ({target_dict.get('full_name')}). Please Log In to that account or enter your own email address.",
                None,
            )
        return True, "", target_dict

    return True, "", None


def check_already_enrolled_in_course(
    conn,
    student_account_id=None,
    full_name="",
    phone="",
    email="",
    schedule_id=None,
    online_course_id=None,
):
    """
    Prevent a student from registering twice in the EXACT SAME course (`online_course_id`)
    or the EXACT SAME group schedule (`schedule_id`), while allowing them to register in any other course!
    Returns: (is_already_enrolled: bool, unified_error_message: str)
    """
    fn_clean = " ".join((full_name or "").strip().split()).lower()
    em_clean = (email or "").strip().lower()
    ph_digits = re.sub(r"\D+", "", phone or "")[-8:]

    if online_course_id:
        c_row = conn.execute("SELECT title FROM managed_courses WHERE id=?", (online_course_id,)).fetchone()
        c_title = c_row["title"] if c_row else "this Online Course"

        if student_account_id:
            ex = conn.execute(
                "SELECT id FROM online_course_registrations WHERE student_account_id=? AND course_id=?",
                (student_account_id, online_course_id),
            ).fetchone()
            if ex:
                return (
                    True,
                    f"Already Registered in This Course!||Your account is already registered in '{c_title}'. You can open this course from your Student Dashboard or register for any other course!",
                )

        if em_clean and "@" in em_clean:
            ex_em = conn.execute(
                """SELECT r.id FROM online_course_registrations r
                   JOIN student_accounts a ON a.id = r.student_account_id
                   WHERE r.course_id = ?
                     AND (LOWER(TRIM(r.contact_email)) = ? OR LOWER(TRIM(a.contact_email)) = ? OR LOWER(TRIM(a.email)) = ?)""",
                (online_course_id, em_clean, em_clean, em_clean),
            ).fetchone()
            if ex_em:
                return (
                    True,
                    f"Already Registered in This Course!||An account with email '{email.strip()}' has already registered for '{c_title}'. Please Log In to access your course, or choose a different course.",
                )

        if fn_clean and ph_digits:
            ex_rows = conn.execute(
                """SELECT a.full_name, a.phone FROM online_course_registrations r
                   JOIN student_accounts a ON a.id = r.student_account_id
                   WHERE r.course_id = ?""",
                (online_course_id,),
            ).fetchall()
            for r in ex_rows:
                r_name = " ".join((r["full_name"] or "").strip().split()).lower()
                r_ph = re.sub(r"\D+", "", r["phone"] or "")[-8:]
                if r_name == fn_clean and r_ph and r_ph == ph_digits:
                    return (
                        True,
                        f"Already Registered in This Course!||'{full_name.strip()}' is already registered in '{c_title}'. You are welcome to register in any other course!",
                    )

    if schedule_id:
        s_row = conn.execute(
            "SELECT group_number, schedule_label, course_title FROM course_schedules WHERE id=?",
            (schedule_id,),
        ).fetchone()
        s_title = (
            f"Group {int(s_row['group_number'] or 1):02d} — {s_row['schedule_label']}"
            if s_row
            else "this Group Schedule"
        )

        if student_account_id:
            ex_b = conn.execute(
                "SELECT id FROM course_bookings WHERE schedule_id=? AND student_account_id=?",
                (schedule_id, student_account_id),
            ).fetchone()
            if ex_b:
                return (
                    True,
                    f"Already Registered in This Course!||Your account is already registered in '{s_title}'. You can register for any other course or group schedule using your same account!",
                )

        b_rows = conn.execute(
            "SELECT full_name, phone, email FROM course_bookings WHERE schedule_id=?",
            (schedule_id,),
        ).fetchall()
        for r in b_rows:
            r_name = " ".join((r["full_name"] or "").strip().split()).lower()
            r_em = (r["email"] or "").strip().lower()
            r_ph = re.sub(r"\D+", "", r["phone"] or "")[-8:]
            if (em_clean and "@" in em_clean and r_em == em_clean) or (
                fn_clean and r_name == fn_clean and ph_digits and r_ph == ph_digits
            ):
                return (
                    True,
                    f"Already Registered in This Course!||An account for '{full_name.strip() or email.strip()}' is already registered in '{s_title}'. You can register for any other course or schedule!",
                )

    return False, ""






def validate_real_email_address(email_str, required=True):
    """Verify email syntax and check that the email domain actually exists via DNS MX/A lookup."""
    import socket
    em = (email_str or "").strip()
    if not em:
        return (False, "Please enter a valid email address.") if required else (True, "")
    if not re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", em):
        return False, "Please enter a valid email address format (e.g. name@gmail.com)."
    domain = em.rsplit("@", 1)[1].lower()
    blocked_fake = {
        "example.com", "example.org", "example.net", "test.com", "fake.com",
        "invalid.com", "none.com", "noemail.com", "mailinator.com", "tempmail.com",
        "10minutemail.com", "guerrillamail.com", "yopmail.com"
    }
    if domain in blocked_fake:
        return False, f"The email domain '@{domain}' is not accepted. Please enter your real email address."
    try:
        socket.getaddrinfo(domain, None, socket.AF_INET)
    except socket.gaierror:
        return False, f"The email domain '@{domain}' does not exist. Please check your email address for typos."
    return True, ""



def get_maintenance_settings():
    """Return site maintenance mode settings from app_metadata."""
    defaults = {
        "enabled": False,
        "title": "Website is UNDER MAINTENANCE",
        "message": "We are upgrading our platform to serve you better. We will be back online shortly!",
        "image": "eli-maintenance.png",
    }
    try:
        with get_db() as conn:
            rows = conn.execute(
                "SELECT key, value FROM app_metadata WHERE key IN ('maintenance_enabled', 'maintenance_title', 'maintenance_message', 'maintenance_image')"
            ).fetchall()
            for r in rows:
                k, v = r["key"], r["value"]
                if k == "maintenance_enabled":
                    defaults["enabled"] = (str(v).strip() == "1")
                elif k == "maintenance_title" and (v or "").strip():
                    defaults["title"] = v.strip()
                elif k == "maintenance_message" and (v or "").strip():
                    defaults["message"] = v.strip()
                elif k == "maintenance_image" and (v or "").strip():
                    defaults["image"] = v.strip()
    except Exception:
        pass
    return defaults


def get_dynamic_age_map():
    """Return {category_key: {'name': ..., 'age': ...}} overridden from placement_age_groups if configured."""
    res = {k: {"name": v["name"], "age": v["age"]} for k, v in CATEGORIES.items()}
    try:
        with get_db() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS placement_age_groups (
                category TEXT PRIMARY KEY,
                display_name TEXT NOT NULL,
                age_range TEXT NOT NULL
            )""")
            for r in conn.execute("SELECT category, display_name, age_range FROM placement_age_groups").fetchall():
                ck = (r["category"] or "").strip().lower()
                if ck in res:
                    if (r["display_name"] or "").strip():
                        res[ck]["name"] = r["display_name"].strip()
                    if (r["age_range"] or "").strip():
                        res[ck]["age"] = r["age_range"].strip()
    except Exception:
        pass
    return res


def get_all_categories():
    """Return a dict of all active categories (built-in Adults/Teens/Kids + any custom categories added in Admin Dashboard)."""
    age_overrides = get_dynamic_age_map()
    cats = {k: dict(v) for k, v in CATEGORIES.items()}
    for k, ov in age_overrides.items():
        if k in cats:
            cats[k]["name"] = ov["name"]
            cats[k]["age"] = ov["age"]
    try:
        with get_db() as conn:
            rows = conn.execute(
                "SELECT card_key, title, subtitle, placement_test_category, is_default, image_path FROM course_page_cards WHERE active=1 ORDER BY is_default DESC, position, id"
            ).fetchall()
        for r in rows:
            key = (r["card_key"] or "").strip().lower()
            if not key:
                continue
            if key in cats:
                cats[key]["card_title"] = r["title"]
            else:
                test_cat = (r["placement_test_category"] or "adults").strip().lower()
                if test_cat not in CATEGORIES:
                    test_cat = "adults"
                cats[key] = {
                    "name": r["title"],
                    "age": r["subtitle"] or "Specialized Program",
                    "levels": ["A0", "A1", "A2", "B1", "B2", "C1"],
                    "descriptions": [
                        "Pre-beginner", "Beginner", "Elementary",
                        "Intermediate", "Upper-Intermediate", "Advanced"
                    ],
                    "test_category": test_cat,
                    "is_custom": True,
                    "image_path": r["image_path"] or "",
                }
    except Exception:
        pass
    return cats


def get_category_info(category_key):
    """Return category info dict for any built-in or custom category key."""
    key = (category_key or "").strip().lower()
    all_cats = get_all_categories()
    if key in all_cats:
        return all_cats[key]
    return all_cats.get("adults", CATEGORIES["adults"])


def get_visual_category_key(category_key):
    """Return 'adults', 'teens', or 'kids' for default visual asset fallbacks."""
    key = (category_key or "").strip().lower()
    if key in CATEGORIES:
        return key
    info = get_category_info(key)
    tc = info.get("test_category", "adults")
    return tc if tc in CATEGORIES else "adults"

EDUCATION_LEVELS = [
    "Primary School",
    "Middle School",
    "High School",
    "University",
    "Other / Not currently studying",
]

# Eli Institute placement question bank — version 6.
# 30 questions: 22 Reading/Grammar/Vocabulary, 7 Listening, and 1 Speaking.
QUESTION_BANK_VERSION = "6"
QUESTIONS = {
    "kids": [
        ('[Speaking] Tell us your name and how old you are.', ['Speaking response', 'Not applicable'], 0),
        ('[Vocabulary] [IMG:/static/test-kids.jpg] Look at the picture. What is this?', ['An apple', 'A banana', 'An orange'], 1),
        ('[Vocabulary] [IMG:/static/question_images/kids_q2_blue.png] Look at the picture. What colour is this?', ['Red', 'Green', 'Blue'], 2),
        ('[Vocabulary] [IMG:/static/test-kids.jpg] Look at the picture. What animal is this?', ['A cat', 'A dog', 'A bird'], 0),
        ('[Vocabulary] [IMG:/static/question_images/kids_q4_apple.png] Look at the picture. What is this?', ['A book', 'An apple', 'A pencil'], 1),
        ("[Reading] Read: 'Tom gets up at seven. He eats bread and drinks milk for breakfast.' What does Tom drink?", ['Juice', 'Water', 'Milk'], 2),
        ('[Grammar] Choose the correct greeting for the morning.', ['Good night.', 'Good morning.', 'Good bye.'], 1),
        ('[Vocabulary] Which word means a place where you learn?', ['School', 'Kitchen', 'Garden'], 0),
        ("[Reading] Read: 'It is rainy today. Sara takes her blue umbrella to school.' What is the weather like?", ['Sunny', 'Rainy', 'Windy'], 1),
        ("[Grammar] What is the plural of 'book'?", ['Bookes', 'Books', 'Bookies'], 1),
        ('[Vocabulary] Choose the correct colour: The grass is usually ___.', ['Green', 'Purple', 'Orange'], 0),
        ("[Reading] Read: 'There are four apples on the table. Ben eats one.' How many apples are left?", ['Three', 'Four', 'Five'], 0),
        ('[Grammar] Complete: She ___ happy today.', ['am', 'is', 'are'], 1),
        ('[Vocabulary] Which word is a fruit?', ['Carrot', 'Apple', 'Bread'], 1),
        ("[Reading] Read: 'Lily loves drawing flowers. Her favourite flower is a rose.' What does Lily love doing?", ['Singing', 'Drawing', 'Swimming'], 1),
        ("[Listening] Listen to the short message, then answer: What is the boy's name?", ["Adam", "Omar", "Ali"], 0),
        ('[Listening] Listen to the short message, then answer: What animal does the speaker have?', ["A cat", "A dog", "A fish"], 1),
        ('[Listening] Listen to the short message, then answer: What colour is the bag?', ["Red", "Green", "Blue"], 2),
        ('[Listening] Listen to the short message, then answer: What time does the lesson start?', ["Eight o'clock", "Nine o'clock", "Ten o'clock"], 1),
        ('[Listening] Listen to the short message, then answer: What does the speaker want?', ["An apple", "A sandwich", "A banana"], 0),
    ],
    "teens": [
        ('[Speaking] Describe your daily routine. Try to say at least three sentences.', ['Speaking response', 'Not applicable'], 0),
        ("[Vocabulary] Choose the closest meaning of 'reliable'.", ['Trustworthy', 'Temporary', 'Careless'], 0),
        ("[Reading] Read: 'Nadia joined the school photography club last year. At first she took pictures only with her phone, but now she borrows a camera from the club and helps photograph school events.' What does Nadia borrow?", ['A laptop', 'A camera', 'A bicycle'], 1),
        ("[Grammar] What is the past form of 'buy'?", ['Buyed', 'Bought', 'Buying'], 1),
        ('[Vocabulary] A person who designs buildings is an ___.', ['Architect', 'Accountant', 'Electrician'], 0),
        ("[Reading] Read: 'The town library will be closed on Monday for repairs. It will reopen on Tuesday at 9 a.m.' When will the library reopen?", ['Monday', 'Tuesday', 'Wednesday'], 1),
        ('[Grammar] Complete: I have known her ___ 2021.', ['for', 'since', 'from'], 1),
        ('[Vocabulary] Choose the word closest in meaning to “brief”.', ['Short', 'Noisy', 'Difficult'], 0),
        ("[Reading] Read: 'Although Karim was nervous before the presentation, he practised twice and delivered it clearly.' How did Karim prepare?", ['He practised twice', 'He cancelled it', 'He asked a friend to do it'], 0),
        ('[Grammar] If it rains tomorrow, we ___ at home.', ['stayed', 'would stayed', 'will stay'], 2),
        ('[Vocabulary] If you “avoid” something, you try to ___ it.', ['Stay away from', 'Look after', 'Depend on'], 0),
        ("[Reading] Read: 'The school started a recycling project to reduce waste. Students separate paper, plastic and metal into different bins.' Why did the school start the project?", ['To reduce waste', 'To sell books', 'To close the school'], 0),
        ('[Grammar] Choose the correct question.', ['Where you live?', 'Where do you live?', 'Where does you live?'], 1),
        ('[Vocabulary] The opposite of “generous” is ___.', ['Selfish', 'Patient', 'Polite'], 0),
        ("[Reading] Read: 'Maya prefers travelling by train because she can read during the journey and does not have to drive.' Why does Maya like trains?", ['They are always free', 'She can read while travelling', 'They are faster than planes'], 1),
        ('[Listening] Listen to the announcement, then answer: Where will the club meet?', ["In the library", "In the gym", "In Room 12"], 2),
        ('[Listening] Listen to the message, then answer: What time is the appointment?', ["2:15", "2:30", "3:00"], 1),
        ('[Listening] Listen to the conversation, then answer: Why is the speaker late?', ["The bus was delayed", "They overslept", "They forgot the date"], 0),
        ('[Listening] Listen to the announcement, then answer: What should students bring?', ["A notebook", "Sports shoes", "A passport"], 1),
        ('[Listening] Listen to the message, then answer: When is the deadline?', ["This Friday", "Next Monday", "Next month"], 0),
    ],
    "adults": [
        ('[Speaking] Do you think learning English is important for your future? Explain why.', ['Speaking response', 'Not applicable'], 0),
        ("[Vocabulary] Choose the closest meaning of 'reliable'.", ['Trustworthy', 'Temporary', 'Careless'], 0),
        ("[Reading] Read: 'The company introduced flexible working hours after staff reported difficulties balancing work and family responsibilities. After six months, employee satisfaction had improved.' Why were flexible hours introduced?", ['To reduce salaries', 'To help staff balance responsibilities', 'To increase office space'], 1),
        ('[Grammar] Choose the correct sentence.', ['She work in an office.', 'She works in an office.', 'She working in an office.'], 1),
        ('[Vocabulary] A “deadline” is the ___ time to finish something.', ['Latest allowed', 'Earliest possible', 'Most convenient'], 0),
        ("[Reading] Read: 'Although the first survey received few responses, the research team revised its questions and extended the deadline. The second survey produced a much larger sample.' What improved the response rate?", ['A shorter deadline', 'Revised questions and more time', 'Fewer questions about the topic'], 1),
        ('[Grammar] Complete: She has worked here ___ five years.', ['since', 'for', 'during'], 1),
        ('[Vocabulary] To “allocate” resources means to ___.', ['Distribute them for a purpose', 'Remove them permanently', 'Hide them from others'], 0),
        ("[Reading] Read: 'The proposal was rejected not because it was too expensive, but because its long-term benefits were unclear.' What was the main concern?", ['The benefits were unclear', 'The proposal was too cheap', 'The project had already started'], 0),
        ('[Grammar] If I ___ enough money, I would travel more.', ['have', 'had', 'will have'], 1),
        ('[Vocabulary] Choose the closest meaning of “mitigate”.', ['Make less severe', 'Make more complicated', 'Ignore completely'], 0),
        ("[Reading] Read: 'Remote work can reduce commuting time, but it may also make informal collaboration more difficult unless teams communicate deliberately.' What is the writer's main point?", ['Remote work has both benefits and challenges', 'Remote work should be banned', 'Commuting is always productive'], 0),
        ('[Grammar] Choose the best option: By the time we arrived, the meeting ___.', ['has started', 'had started', 'starts'], 1),
        ('[Vocabulary] An “ambiguous” statement is one that is ___.', ['Open to more than one interpretation', 'Easy to verify', 'Extremely detailed'], 0),
        ("[Reading] Read: 'The report distinguishes correlation from causation and warns that the observed trend alone cannot establish that one factor produced the other.' What warning does the report make?", ['A trend always proves causation', 'Correlation alone does not prove causation', 'The data contains no trend'], 1),
        ('[Listening] Listen to the message, then answer: When is the meeting scheduled?', ["Tuesday morning", "Wednesday afternoon", "Thursday evening"], 1),
        ('[Listening] Listen to the voicemail, then answer: Why has the delivery been postponed?', ["Bad weather", "A supplier delay", "An incorrect address"], 1),
        ('[Listening] Listen to the announcement, then answer: Where should visitors register?', ["At reception", "Online only", "In the car park"], 0),
        ('[Listening] Listen to the conversation, then answer: What is the customer asking for?', ["A refund", "A replacement", "A discount"], 1),
        ('[Listening] Listen to the update, then answer: What is the new deadline?', ["The 12th", "The 15th", "The 20th"], 2),
    ],
}


# Additional default questions for the 30-question placement test.
# Each category receives 8 Reading/Grammar/Vocabulary questions and 2 Listening questions.
EXTRA_QUESTIONS = {
    "kids": [
        ("[Reading] Read: 'Lena has two yellow pencils and one blue pencil.' How many pencils does Lena have?", ["Two", "Three", "Four"], 1),
        ("[Reading] Read: 'The library opens at eight o'clock and closes at four.' When does the library close?", ["At two o'clock", "At three o'clock", "At four o'clock"], 2),
        ("[Reading] Read: 'Omar puts his shoes by the door before going outside.' Where does Omar put his shoes?", ["Under the bed", "By the door", "In his school bag"], 1),
        ("[Reading] Read: 'Maya feeds her white rabbit every morning before breakfast.' When does Maya feed her rabbit?", ["Before breakfast", "After dinner", "At midnight"], 0),
        ("[Reading] Read: 'The school bus is yellow and stops near the green park.' Where does the school bus stop?", ["Inside the library", "Near the green park", "Behind the hospital"], 1),
        ("[Reading] Read: 'Amine drank a glass of cold orange juice after his football match.' What did Amine drink?", ["Hot tea", "Cold orange juice", "Warm milk"], 1),
        ("[Grammar] Complete: They ___ playing football now.", ["is", "are", "am"], 1),
        ("[Grammar] Complete: Yesterday, I ___ my grandmother.", ["visit", "visiting", "visited"], 2),
        ("[Grammar] Complete: There ___ three books on the desk.", ["is", "are", "am"], 1),
        ("[Grammar] Complete: She ___ to school every morning by bus.", ["go", "goes", "going"], 1),
        ("[Grammar] Complete: We ___ happy to see our cousins last weekend.", ["was", "were", "are"], 1),
        ("[Grammar] Choose the correct question: ___ you like strawberries?", ["Do", "Does", "Is"], 0),
        ("[Vocabulary] Choose the word closest in meaning to 'happy'.", ["Sad", "Glad", "Angry"], 1),
        ("[Vocabulary] Which word describes something very cold?", ["Freezing", "Boiling", "Dry"], 0),
        ("[Vocabulary] Which animal can fly in the sky?", ["Turtle", "Eagle", "Dolphin"], 1),
        ("[Vocabulary] You use an umbrella when it is ___.", ["Sunny and dry", "Raining outside", "Inside the classroom"], 1),
        ("[Listening] Listen to the message, then answer: What is Sara's favourite subject?", ["Maths", "Art", "Science"], 1),
        ("[Listening] Listen to the story, then answer: What did the children do at the park?", ["Played football", "Read books", "Rode bicycles"], 0),
        ("[Listening] Listen to the teacher, then answer: What colour notebook do students need today?", ["Red notebook", "Green notebook", "Blue notebook"], 1),
        ("[Listening] Listen to Sami, then answer: What pet does Sami have at home?", ["A small cat", "A yellow bird", "A brown puppy"], 0),
    ],
    "teens": [
        ("[Reading] Read: 'The school garden project began in March. Students planted vegetables and learned how to care for them. The first harvest will be shared with local families.' What will happen to the first harvest?", ["It will be sold online", "It will be shared with local families", "It will be sent to another school"], 1),
        ("[Reading] Read: 'Mariam usually studies in the library because it is quiet. When it is full, she works at home with her sister.' Why does Mariam prefer the library?", ["It is quiet", "It is closer to her home", "Her sister works there"], 0),
        ("[Reading] Read: 'The football match was postponed because the field was too wet after the storm. The new date will be announced on Friday.' Why was the match postponed?", ["The players were absent", "The field was too wet", "The referee was ill"], 1),
        ("[Reading] Read: 'During the summer camp, participants attended morning robotics workshops and afternoon outdoor sports.' When were the robotics workshops held?", ["In the morning", "In the afternoon", "Late at night"], 0),
        ("[Reading] Read: 'Although Youssef was nervous before his presentation, he spoke clearly and answered every question from the class.' How did Youssef perform during his presentation?", ["He forgot his notes", "He spoke clearly and answered every question", "He refused to answer questions"], 1),
        ("[Reading] Read: 'Students who register for the coding club before Thursday will receive a free starter kit.' Who receives a free starter kit?", ["Students who register before Thursday", "Only graduating seniors", "Students who miss the deadline"], 0),
        ("[Grammar] Complete: I ___ never visited London before.", ["has", "have", "am"], 1),
        ("[Grammar] Choose the correct comparison.", ["This book is more interesting than that one.", "This book is interestinger than that one.", "This book is most interesting than that one."], 0),
        ("[Grammar] Complete: If we finish early, we ___ the museum.", ["visited", "will visit", "would visited"], 1),
        ("[Grammar] Complete: While we ___ dinner, the phone rang.", ["were having", "have", "are having"], 0),
        ("[Grammar] Complete: She has been studying English ___ five years.", ["since", "for", "during"], 1),
        ("[Grammar] Choose the correct relative pronoun: The student ___ won the prize is in my class.", ["which", "who", "where"], 1),
        ("[Vocabulary] To 'improve' something means to ___.", ["Make it better", "Make it disappear", "Make it smaller every time"], 0),
        ("[Vocabulary] A 'crowded' place is ___.", ["Full of people", "Very quiet", "Far from town"], 0),
        ("[Vocabulary] If an explanation is 'clear', it is ___.", ["Easy to understand", "Impossible to read", "Completely false"], 0),
        ("[Vocabulary] To 'postpone' an event means to ___.", ["Move it to a later time", "Cancel it forever", "Start it early"], 0),
        ("[Listening] Listen to the announcement, then answer: Where will the school trip take place instead?", ["The science centre", "The sports hall", "The town library"], 1),
        ("[Listening] Listen to the reminder, then answer: What should students bring?", ["Their completed science project", "A signed permission form", "Their sports uniform"], 0),
        ("[Listening] Listen to the coach, then answer: What time does Saturday's training start?", ["At 8:30 a.m.", "At 9:00 a.m.", "At 10:15 a.m."], 1),
        ("[Listening] Listen to Nadia, then answer: How does Nadia travel to the language institute?", ["By tram", "On foot", "By bicycle"], 0),
    ],
    "adults": [
        ("[Reading] Read: 'The company introduced a four-day workweek for a three-month trial. Managers will compare productivity and employee feedback before making a final decision.' What will managers evaluate?", ["Office rental costs only", "Productivity and employee feedback", "The number of new customers"], 1),
        ("[Reading] Read: 'Customers can return unused items within fourteen days if they provide the receipt. Sale items are excluded from this policy.' Which items cannot be returned under this policy?", ["Unused regular-price items", "Items with a receipt", "Sale items"], 2),
        ("[Reading] Read: 'The training session was moved online because several employees were travelling. Participants will receive the access link one day before the session.' Why was the session moved online?", ["The trainer was unavailable", "Several employees were travelling", "The office was being renovated"], 1),
        ("[Reading] Read: 'To reduce energy consumption, all office computers automatically enter sleep mode after twenty minutes of inactivity.' When do the computers enter sleep mode?", ["Immediately at noon", "After twenty minutes of inactivity", "Only on weekends"], 1),
        ("[Reading] Read: 'Applicants for the senior analyst role must demonstrate strong data-interpretation skills as well as experience presenting findings to non-technical stakeholders.' What is required for the senior analyst role?", ["Data-interpretation and presentation skills", "Fluency in four languages", "A degree in civil engineering"], 0),
        ("[Reading] Read: 'Although initial sales were modest, customer retention rose steadily once the onboarding tutorials were simplified.' What led to the increase in customer retention?", ["Lower shipping fees", "Simplified onboarding tutorials", "A new store location"], 1),
        ("[Grammar] Choose the correct passive sentence.", ["The report was prepared by the team.", "The report prepared by the team.", "The report has prepare by the team."], 0),
        ("[Grammar] Complete: By next June, she ___ here for ten years.", ["will have worked", "has worked", "would work"], 0),
        ("[Grammar] Choose the correct reported-speech sentence.", ["He asked me where I lived.", "He asked me where did I live.", "He asked me where do I lived."], 0),
        ("[Grammar] Complete: Had we known about the delay earlier, we ___ alternative arrangements.", ["would have made", "will make", "had made"], 0),
        ("[Grammar] Complete: Neither the manager nor the team members ___ aware of the schedule change.", ["was", "were", "is"], 1),
        ("[Grammar] Choose the best connector: ___ the budget constraints, the department delivered the project on schedule.", ["Despite", "Although", "Because"], 0),
        ("[Vocabulary] An 'efficient' process is one that ___.", ["Uses time and resources well", "Always costs more money", "Avoids every decision"], 0),
        ("[Vocabulary] To 'negotiate' means to ___.", ["Discuss in order to reach an agreement", "Cancel a planned activity", "Record information secretly"], 0),
        ("[Vocabulary] A 'feasible' plan is one that is ___.", ["Practical and achievable", "Completely illegal", "Impossible to fund"], 0),
        ("[Vocabulary] To 'streamline' a workflow means to ___.", ["Make it simpler and faster", "Stop all operations", "Add unnecessary steps"], 0),
        ("[Listening] Listen to the phone message, then answer: What time is the interview now?", ["9:30 a.m.", "10:30 a.m.", "11:30 a.m."], 1),
        ("[Listening] Listen to the instructions, then answer: What must the applicant submit?", ["A copy of an ID document", "A medical report", "A university transcript"], 0),
        ("[Listening] Listen to the conference update, then answer: Which room will host the afternoon workshop?", ["Conference Hall B", "Executive Suite 4", "Main Auditorium"], 0),
        ("[Listening] Listen to the customer support call, then answer: How will the replacement device be delivered?", ["By express courier tomorrow", "By standard post next month", "Pickup at the airport"], 0),
    ],
}

# Speaking prompts are transcribed by the browser Speech Recognition API.
# The automatic score is deliberately a basic content-completion estimate; it does
# NOT assess pronunciation, accent, fluency, or grammar with exam-level reliability.
SPEAKING_PROMPTS = {
    "kids": "Tell us your name and how old you are.",
    "teens": "Describe your daily routine. Try to say at least three sentences.",
    "adults": "Do you think learning English is important for your future? Explain why.",
}

SPEAKING_KEYWORDS = {
    "kids": {"name", "years", "old", "i'm", "im", "my", "call", "age"},
    "teens": {"morning", "afternoon", "evening", "usually", "wake", "get", "go", "school", "work", "study", "eat", "have", "sleep", "routine", "then"},
    "adults": {"english", "important", "future", "because", "work", "job", "travel", "communicate", "communication", "study", "opportunity", "useful", "language", "learn"},
}

def score_speaking_transcript(category, transcript):
    """Basic keyword coverage score weighted by configured Speaking points."""
    settings = get_speaking_settings(category)
    words = set(re.findall(r"[a-z']+", (transcript or "").lower()))
    keywords = [str(k).strip().lower() for k in settings["keywords"] if str(k).strip()]
    if not transcript.strip() or not keywords: return 0
    found = sum(1 for keyword in keywords if keyword in words or (" " in keyword and keyword in transcript.lower()))
    required = max(1, min(len(keywords), settings["required_count"]))
    sp_pts = max(1, min(100, int(settings.get("points", 4))))
    return sp_pts if found >= required else 0

# the question text so students must listen instead of reading the transcript.
LISTENING_SCRIPTS = {
    "kids": [
        "Hello! My name is Adam. I am eight years old.",
        "I have a brown dog. His name is Rocky.",
        "My school bag is blue. I take it to school every day.",
        "Our English lesson starts at nine o'clock on Monday.",
        "I am hungry. I would like an apple, please.",
        "Hello, my name is Sara. I am nine years old, and my favourite subject is art.",
        "I went to the park with my brother on Saturday. We played football and ate sandwiches.",
        "Good morning, class! Please take out your green notebook and a pencil for today's drawing activity.",
        "Hi, I am Sami. I live in a big house and I have a small cat that likes to sleep on the sofa.",
    ],
    "teens": [
        "Attention, students. The photography club will meet in Room 12 after lunch.",
        "Your appointment is at half past two this afternoon. Please arrive ten minutes early.",
        "I am sorry I am late. The bus was delayed because of roadworks.",
        "Remember to bring your sports shoes for tomorrow's school tournament.",
        "Please submit your project by this Friday. Late projects may not be accepted.",
        "Because of the heavy rain, tomorrow's school trip will take place in the sports hall instead of the outdoor park.",
        "Please remember to bring your completed science project to class on Monday. You do not need to bring your textbook.",
        "Attention all team members: Saturday's football training will begin at nine o'clock in the morning instead of eight.",
        "Every morning I take the tram to the language institute because it is faster than walking.",
    ],
    "adults": [
        "The project meeting has been moved to Wednesday afternoon at two thirty.",
        "We are sorry to inform you that your delivery has been postponed because our supplier has not sent the parts yet.",
        "All visitors should register at reception and wear a visitor badge during their visit.",
        "The item is damaged. I would like a replacement, please, rather than a refund.",
        "The deadline for the final report has been extended to the twentieth of this month.",
        "This is a message from the recruitment team. Your interview has been moved from ten o'clock to half past ten tomorrow morning.",
        "To complete your application, please submit a copy of your identity document before Friday. You can send it by email.",
        "Please note that this afternoon's leadership workshop has been relocated to Conference Hall B on the second floor.",
        "Thank you for calling technical support. We have dispatched a replacement device via express courier, which will arrive tomorrow morning.",
    ],
}


class _PgDictRow(dict):
    """Row wrapper supporting both dict key lookup row['col'] and index lookup row[0]."""
    def __init__(self, cols, vals):
        super().__init__(zip(cols, vals))
        self._vals = tuple(vals)

    def __getitem__(self, key):
        if isinstance(key, int):
            return self._vals[key]
        return super().__getitem__(key)


class _PgCursorWrapper:
    def __init__(self, cur, lastrowid=None):
        self._cur = cur
        self.lastrowid = lastrowid
        self.rowcount = cur.rowcount

    def _wrap(self, row):
        if row is None:
            return None
        cols = [d[0] for d in (self._cur.description or [])]
        return _PgDictRow(cols, row)

    def fetchone(self):
        return self._wrap(self._cur.fetchone())

    def fetchall(self):
        if not self._cur.description:
            return []
        cols = [d[0] for d in self._cur.description]
        return [_PgDictRow(cols, r) for r in self._cur.fetchall()]

    def __iter__(self):
        return iter(self.fetchall())


def _translate_sql_for_pg(sql):
    s = sql.strip()
    # Replace ? placeholders outside single-quoted strings with %s
    out = []
    in_str = False
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "'":
            if in_str and i + 1 < len(s) and s[i + 1] == "'":
                out.append("''")
                i += 2
                continue
            in_str = not in_str
            out.append(ch)
        elif ch == "?" and not in_str:
            out.append("%s")
        else:
            out.append(ch)
        i += 1
    s = "".join(out)

    # Translate SQLite PRAGMA table_info(table_name) to PostgreSQL information_schema
    m_pragma = re.match(r"^PRAGMA\s+table_info\(\s*['\"]?([a-zA-Z0-9_]+)['\"]?\s*\)\s*;?$", s, flags=re.I)
    if m_pragma:
        tbl_name = m_pragma.group(1).lower()
        return (
            "SELECT ordinal_position - 1 AS cid, column_name AS name, data_type AS type, "
            "CASE WHEN is_nullable = 'NO' THEN 1 ELSE 0 END AS notnull, "
            "column_default AS dflt_value, 0 AS pk "
            f"FROM information_schema.columns WHERE table_schema = 'public' AND table_name = '{tbl_name}' "
            "ORDER BY ordinal_position"
        )

    # Translate SQLite printf('%02d', expr) -> PostgreSQL LPAD(CAST((expr) AS TEXT), 2, '0')
    s = re.sub(
        r"printf\(\s*'%02d'\s*,\s*([^()]+(?:\([^()]*\)[^()]*)*)\)",
        r"LPAD(CAST((\1) AS TEXT), 2, '0')",
        s,
        flags=re.I,
    )

    # Escape literal % signs (not followed by s) so psycopg2 does not treat e.g. "100%" as a placeholder
    s = re.sub(r"%(?!s)", "%%", s)

    # DDL & SQLite-specific syntax translations
    s = re.sub(r"INTEGER\s+PRIMARY\s+KEY\s+AUTOINCREMENT", "SERIAL PRIMARY KEY", s, flags=re.I)
    s = re.sub(r"AUTOINCREMENT", "", s, flags=re.I)
    s = re.sub(r"\bCOLLATE\s+NOCASE\b", "", s, flags=re.I)
    s = re.sub(r"^ALTER\s+TABLE\s+([a-zA-Z0-9_]+)\s+ADD\s+COLUMN\s+(?!IF\s+NOT\s+EXISTS)", r"ALTER TABLE \1 ADD COLUMN IF NOT EXISTS ", s, flags=re.I)
    if re.match(r"^INSERT\s+OR\s+IGNORE\s+INTO\s+", s, flags=re.I):
        s = re.sub(r"^INSERT\s+OR\s+IGNORE\s+INTO\s+", "INSERT INTO ", s, flags=re.I)
        if "ON CONFLICT" not in s.upper():
            s = s.rstrip(";") + " ON CONFLICT DO NOTHING"
    elif re.match(r"^INSERT\s+OR\s+REPLACE\s+INTO\s+app_metadata\s*", s, flags=re.I):
        s = re.sub(r"^INSERT\s+OR\s+REPLACE\s+INTO\s+", "INSERT INTO ", s, flags=re.I)
        if "ON CONFLICT" not in s.upper():
            s = s.rstrip(";") + " ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value"
    elif re.match(r"^INSERT\s+OR\s+REPLACE\s+INTO\s+", s, flags=re.I):
        s = re.sub(r"^INSERT\s+OR\s+REPLACE\s+INTO\s+", "INSERT INTO ", s, flags=re.I)
        if "ON CONFLICT" not in s.upper():
            s = s.rstrip(";") + " ON CONFLICT DO NOTHING"
    return s


class _PgConnectionWrapper:
    def __init__(self, raw_conn):
        self._conn = raw_conn

    def execute(self, sql, params=()):
        pg_sql = _translate_sql_for_pg(sql)
        cur = self._conn.cursor()
        is_insert = bool(re.match(r"^INSERT\s+INTO\s+", pg_sql.strip(), flags=re.I))
        has_returning = "RETURNING" in pg_sql.upper()
        lastrowid = None

        if is_insert and not has_returning and "ON CONFLICT" not in pg_sql.upper():
            try:
                cur.execute(pg_sql.rstrip(";") + " RETURNING id", tuple(params))
                row = cur.fetchone()
                if row:
                    lastrowid = row[0]
                return _PgCursorWrapper(cur, lastrowid=lastrowid)
            except Exception:
                self._conn.rollback()
                cur = self._conn.cursor()

        if params:
            cur.execute(pg_sql, tuple(params))
        else:
            cur.execute(pg_sql)
        return _PgCursorWrapper(cur, lastrowid=lastrowid)

    def executemany(self, sql, seq_of_params):
        pg_sql = _translate_sql_for_pg(sql)
        cur = self._conn.cursor()
        cur.executemany(pg_sql, [tuple(p) for p in seq_of_params])
        return _PgCursorWrapper(cur)

    def executescript(self, script_sql):
        for stmt in script_sql.split(";"):
            clean = stmt.strip()
            if clean:
                self.execute(clean)

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


def _apply_sqlite_tenant_scope(sql: str, inst_id: int) -> str:
    """Automatically inject institute_id on SQLite INSERTs when testing non-default tenants locally."""
    if inst_id == 1:
        return sql
    from .saas_migration import TENANT_TABLES
    m = re.match(r"^(\s*INSERT\s+(?:OR\s+\w+\s+)?INTO\s+)([a-zA-Z0-9_]+)\s*\(([^)]+)\)\s*VALUES\s*\(", sql, re.I)
    if m:
        tbl = m.group(2).lower()
        cols_str = m.group(3)
        if tbl in TENANT_TABLES and "institute_id" not in cols_str.lower():
            prefix = m.group(1) + m.group(2) + f" ({cols_str}, institute_id) VALUES ("
            rest = sql[m.end():]
            last_paren = rest.rfind(")")
            if last_paren != -1:
                return prefix + rest[:last_paren] + f", {int(inst_id)}" + rest[last_paren:]
    return sql


@contextmanager

def get_db():
    """Open, commit/rollback, and close a PostgreSQL (if DATABASE_URL set) or SQLite connection."""
    db_url = (os.environ.get("DATABASE_URL") or "").strip()
    if db_url.startswith(("postgres://", "postgresql://")):
        import psycopg2
        if db_url.startswith("postgres://"):
            db_url = "postgresql://" + db_url[len("postgres://"):]
        raw_conn = psycopg2.connect(db_url)
        conn = _PgConnectionWrapper(raw_conn)
        try:
            if conn.__class__.__name__ == "_PgConnectionWrapper":
                from .tenant_context import get_current_institute_id
                conn.execute("SELECT set_config('app.current_institute_id', %s, true)", (str(get_current_institute_id()),))
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
        return

    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        if conn.in_transaction:
            conn.commit()
    except Exception:
        if conn.in_transaction:
            conn.rollback()
        raise
    finally:
        conn.close()


def get_full_default_questions(category):
    """Return the complete 30-question default bank (22 Reading/Grammar/Vocab, 7 Listening, 1 Speaking) for a category."""
    base_list = list(QUESTIONS.get(category, []))
    extra_list = list(EXTRA_QUESTIONS.get(category, []))
    speaking = [q for q in base_list if q[0].startswith("[Speaking]")]
    reading_grammar_vocab = [
        q for q in (base_list + extra_list)
        if q[0].startswith(("[Grammar]", "[Vocabulary]", "[Reading]"))
    ]
    listening = [
        q for q in (base_list + extra_list)
        if q[0].startswith("[Listening]")
    ]
    return reading_grammar_vocab + listening + speaking


def seed_or_restore_category_questions(conn, category, force_reset=False):
    """Ensure a category has its full default questions if empty or if any section is empty."""
    category = (category or "adults").strip().lower()
    default_qs = get_full_default_questions(category)
    if not default_qs:
        return
    if force_reset:
        conn.execute("DELETE FROM question_bank WHERE LOWER(TRIM(category)) = ?", (category,))
        for pos, (q_text, opts, corr) in enumerate(default_qs):
            conn.execute(
                "INSERT INTO question_bank (category, position, question_text, options_json, correct_index) VALUES (?, ?, ?, ?, ?)",
                (category, pos, q_text, json.dumps(opts, ensure_ascii=False), int(corr)),
            )
        scripts = LISTENING_SCRIPTS.get(category, [])
        conn.execute("DELETE FROM listening_script_bank WHERE LOWER(TRIM(category)) = ?", (category,))
        for s_pos, s_txt in enumerate(scripts):
            conn.execute(
                "INSERT INTO listening_script_bank (category, position, script_text) VALUES (?, ?, ?)",
                (category, s_pos, s_txt),
            )
        conn.execute("DELETE FROM question_points WHERE LOWER(TRIM(category)) = ?", (category,))
        for q_text, _opts, _corr in default_qs:
            conn.execute(
                "INSERT INTO question_points (category, question_text, points) VALUES (?, ?, ?)",
                (category, q_text, _default_question_weight(q_text)),
            )
        prompt = SPEAKING_PROMPTS.get(category, "")
        kws = sorted(SPEAKING_KEYWORDS.get(category, set()))
        conn.execute(
            "INSERT OR REPLACE INTO speaking_settings (category, topic, keywords_json, required_count, points) VALUES (?, ?, ?, 3, 4)",
            (category, prompt, json.dumps(kws, ensure_ascii=False)),
        )
        return

    existing_rows = conn.execute(
        "SELECT id, position, question_text FROM question_bank WHERE LOWER(TRIM(category)) = ? ORDER BY position, id",
        (category,),
    ).fetchall()

    # Normalize any legacy rows that lost their [Section] prefix
    for r in existing_rows:
        qt = (r["question_text"] or "").strip()
        if qt and not re.match(r"^\[(Grammar|Vocabulary|Reading|Listening|Speaking)\]", qt, re.IGNORECASE):
            fixed_qt = "[Reading] " + qt
            conn.execute("UPDATE question_bank SET question_text = ? WHERE id = ?", (fixed_qt, r["id"]))

    existing_rows = conn.execute(
        "SELECT question_text FROM question_bank WHERE LOWER(TRIM(category)) = ? ORDER BY position, id",
        (category,),
    ).fetchall()

    def _is_reading_group(txt):
        t = (txt or "").strip().lower()
        return t.startswith(("[grammar]", "[vocabulary]", "[reading]"))

    def _is_listening_group(txt):
        return (txt or "").strip().lower().startswith("[listening]")

    def _is_speaking_group(txt):
        return (txt or "").strip().lower().startswith("[speaking]")

    if category == "kids" and existing_rows:
        has_kids_pics = any("[IMG:/static/question_images/" in (r["question_text"] or "") for r in existing_rows)
        if not has_kids_pics:
            kids_pic_qs = [q for q in default_qs if "[IMG:/static/question_images/" in q[0]][:4]
            kids_rv_rows = conn.execute(
                """SELECT id, position FROM question_bank
                   WHERE LOWER(TRIM(category)) = 'kids'
                     AND (question_text LIKE '[Grammar]%' OR question_text LIKE '[Vocabulary]%' OR question_text LIKE '[Reading]%')
                   ORDER BY position ASC, id ASC LIMIT 4"""
            ).fetchall()
            for r_row, (pq_text, pq_opts, pq_corr) in zip(kids_rv_rows, kids_pic_qs):
                conn.execute(
                    "UPDATE question_bank SET question_text=?, options_json=?, correct_index=? WHERE id=?",
                    (pq_text, json.dumps(pq_opts, ensure_ascii=False), int(pq_corr), r_row["id"]),
                )

    reading_cnt = sum(1 for r in existing_rows if _is_reading_group(r["question_text"]))
    listening_cnt = sum(1 for r in existing_rows if _is_listening_group(r["question_text"]))
    has_speaking = any(_is_speaking_group(r["question_text"]) for r in existing_rows)

    if not existing_rows:
        for pos, (q_text, opts, corr) in enumerate(default_qs):
            conn.execute(
                "INSERT INTO question_bank (category, position, question_text, options_json, correct_index) VALUES (?, ?, ?, ?, ?)",
                (category, pos, q_text, json.dumps(opts, ensure_ascii=False), int(corr)),
            )
        return

    next_pos = conn.execute("SELECT COALESCE(MAX(position), -1) + 1 FROM question_bank WHERE LOWER(TRIM(category)) = ?", (category,)).fetchone()[0]
    existing_texts = {(r["question_text"] or "").strip() for r in existing_rows}
    if reading_cnt < 30:
        for q_text, opts, corr in default_qs:
            if _is_reading_group(q_text) and q_text not in existing_texts and reading_cnt < 30:
                conn.execute(
                    "INSERT INTO question_bank (category, position, question_text, options_json, correct_index) VALUES (?, ?, ?, ?, ?)",
                    (category, next_pos, q_text, json.dumps(opts, ensure_ascii=False), int(corr)),
                )
                existing_texts.add(q_text)
                next_pos += 1
                reading_cnt += 1
    if listening_cnt < 9:
        for q_text, opts, corr in default_qs:
            if _is_listening_group(q_text) and q_text not in existing_texts and listening_cnt < 9:
                conn.execute(
                    "INSERT INTO question_bank (category, position, question_text, options_json, correct_index) VALUES (?, ?, ?, ?, ?)",
                    (category, next_pos, q_text, json.dumps(opts, ensure_ascii=False), int(corr)),
                )
                existing_texts.add(q_text)
                next_pos += 1
                listening_cnt += 1
    if not has_speaking:
        for q_text, opts, corr in default_qs:
            if _is_speaking_group(q_text) and q_text not in existing_texts:
                conn.execute(
                    "INSERT INTO question_bank (category, position, question_text, options_json, correct_index) VALUES (?, ?, ?, ?, ?)",
                    (category, next_pos, q_text, json.dumps(opts, ensure_ascii=False), int(corr)),
                )
                next_pos += 1


def init_db():
    """Create required tables without deleting existing student results."""
    with get_db() as conn:

        


        conn.execute("""CREATE TABLE IF NOT EXISTS managed_courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            category TEXT NOT NULL,
            course_type TEXT NOT NULL,
            required_level TEXT NOT NULL DEFAULT '',
            image_path TEXT NOT NULL DEFAULT '',
            active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL
        )""")
        

        conn.execute("""CREATE TABLE IF NOT EXISTS course_chapters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            position INTEGER NOT NULL DEFAULT 0,
            active INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY(course_id) REFERENCES managed_courses(id) ON DELETE CASCADE
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS course_lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chapter_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            video_url TEXT NOT NULL DEFAULT '',
            description TEXT NOT NULL DEFAULT '',
            duration_mins INTEGER NOT NULL DEFAULT 10,
            position INTEGER NOT NULL DEFAULT 0,
            active INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY(chapter_id) REFERENCES course_chapters(id) ON DELETE CASCADE
        )""")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                full_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                education_level TEXT NOT NULL,
                category TEXT NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                recommended_level TEXT NOT NULL
            )
        """)

        # Add writing response storage for the expanded placement test without
        # deleting or rewriting any existing student records.
        result_columns = {row[1] for row in conn.execute("PRAGMA table_info(results)").fetchall()}
        if "writing_response" not in result_columns:
            conn.execute("ALTER TABLE results ADD COLUMN writing_response TEXT NOT NULL DEFAULT ''")
        if "speaking_response" not in result_columns:
            conn.execute("ALTER TABLE results ADD COLUMN speaking_response TEXT NOT NULL DEFAULT ''")
        if "student_account_id" not in result_columns:
            conn.execute("ALTER TABLE results ADD COLUMN student_account_id INTEGER")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS admin_account (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                password_hash TEXT NOT NULL,
                session_version TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        # Personal data stays in SQLite rather than in the signed browser cookie.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS pending_students (
                token TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                education_level TEXT NOT NULL,
                category TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS admin_login_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                remote_addr TEXT NOT NULL,
                attempted_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_login_attempts_addr_time
            ON admin_login_attempts(remote_addr, attempted_at)
        """)
        pending_columns = {row[1] for row in conn.execute("PRAGMA table_info(pending_students)").fetchall()}
        if "student_account_id" not in pending_columns:
            conn.execute("ALTER TABLE pending_students ADD COLUMN student_account_id INTEGER")
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_pending_students_created
            ON pending_students(created_at)
        """)

        # Editable question bank. Existing results are not changed.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS question_bank (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                position INTEGER NOT NULL,
                question_text TEXT NOT NULL,
                options_json TEXT NOT NULL,
                correct_index INTEGER NOT NULL,
                UNIQUE(category, position)
            )
        """)

        # Admin-editable Listening audio scripts. Existing scripts are preserved.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS listening_script_bank (
                category TEXT NOT NULL,
                position INTEGER NOT NULL,
                script_text TEXT NOT NULL,
                PRIMARY KEY (category, position)
            )
        """)
        conn.execute("""CREATE TABLE IF NOT EXISTS question_points (category TEXT NOT NULL, question_text TEXT NOT NULL, points INTEGER NOT NULL DEFAULT 1, PRIMARY KEY(category, question_text))""")
        conn.execute("""CREATE TABLE IF NOT EXISTS speaking_settings (category TEXT PRIMARY KEY, topic TEXT NOT NULL DEFAULT '', keywords_json TEXT NOT NULL DEFAULT '[]', required_count INTEGER NOT NULL DEFAULT 3, points INTEGER NOT NULL DEFAULT 1)""")
        sp_cols = {r[1] for r in conn.execute("PRAGMA table_info(speaking_settings)").fetchall()}
        if "points" not in sp_cols:
            conn.execute("ALTER TABLE speaking_settings ADD COLUMN points INTEGER NOT NULL DEFAULT 4")
        for cat, prompt in SPEAKING_PROMPTS.items():
            conn.execute("INSERT OR IGNORE INTO speaking_settings(category, topic, keywords_json, required_count, points) VALUES (?, ?, ?, 3, 4)", (cat, prompt, json.dumps(sorted(SPEAKING_KEYWORDS.get(cat, set())), ensure_ascii=False)))
        conn.execute("""CREATE TABLE IF NOT EXISTS placement_age_groups (
            category TEXT PRIMARY KEY,
            display_name TEXT NOT NULL,
            age_range TEXT NOT NULL
        )""")
        for cat_k, cat_v in CATEGORIES.items():
            conn.execute(
                "INSERT OR IGNORE INTO placement_age_groups(category, display_name, age_range) VALUES (?, ?, ?)",
                (cat_k, cat_v["name"], cat_v["age"]),
            )
        conn.execute("""CREATE TABLE IF NOT EXISTS placement_level_thresholds (
            category TEXT NOT NULL,
            level_code TEXT NOT NULL,
            min_points INTEGER NOT NULL DEFAULT 0,
            max_points INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (category, level_code)
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS listening_audio_bank (category TEXT NOT NULL, position INTEGER NOT NULL, filename TEXT NOT NULL, PRIMARY KEY(category, position))""")
        for category_key, script_list in LISTENING_SCRIPTS.items():
            # Add missing default script positions without replacing scripts edited by an admin.
            for script_position, script_text in enumerate(script_list):
                conn.execute(
                    "INSERT OR IGNORE INTO listening_script_bank (category, position, script_text) VALUES (?, ?, ?)",
                    (category_key, script_position, script_text),
                )

        # Purge any synthetic chime placeholder rows so only genuine uploaded recordings appear
        conn.execute("DELETE FROM listening_audio_bank WHERE filename LIKE '%_default.wav'")

        # Admin-managed public announcements and events. Existing student data is untouched.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS announcements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                image_filename TEXT,
                external_url TEXT,
                event_date TEXT,
                published INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        # Add optional video and layout controls without touching existing announcements.
        announcement_columns = {row[1] for row in conn.execute("PRAGMA table_info(announcements)").fetchall()}
        for column_name, column_type in (
            ("video_url", "TEXT"),
            ("media_width", "INTEGER NOT NULL DEFAULT 100"),
            ("media_align", "TEXT NOT NULL DEFAULT 'center'"),
            ("event_category", "TEXT NOT NULL DEFAULT 'Scheduled Event'"),
            ("event_time", "TEXT NOT NULL DEFAULT ''"),
            ("event_location", "TEXT NOT NULL DEFAULT ''"),
            ("cta_label", "TEXT NOT NULL DEFAULT ''"),
            ("is_featured", "INTEGER NOT NULL DEFAULT 0"),
            ("schedule_publish_at", "TEXT NOT NULL DEFAULT ''"),
            ("event_organizer", "TEXT NOT NULL DEFAULT ''"),
            ("event_seats_info", "TEXT NOT NULL DEFAULT ''"),
            ("event_price_badge", "TEXT NOT NULL DEFAULT ''"),
            ("sort_order", "INTEGER NOT NULL DEFAULT 0"),
        ):
            if column_name not in announcement_columns:
                conn.execute(f"ALTER TABLE announcements ADD COLUMN {column_name} {column_type}")
        # Public registration and discount countdown settings, managed by the admin.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS campaign_settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                registration_start TEXT NOT NULL,
                discount_end TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            INSERT OR IGNORE INTO campaign_settings
                (id, registration_start, discount_end, updated_at)
            VALUES (1, '2026-12-01', '2026-12-30', CURRENT_TIMESTAMP)
        """)
        # Admin-managed homepage media/content blocks. Existing student data is untouched.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS homepage_blocks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                media_type TEXT NOT NULL DEFAULT 'video',
                media_url TEXT,
                image_filename TEXT,
                button_text TEXT,
                button_url TEXT,
                media_width INTEGER NOT NULL DEFAULT 100,
                media_align TEXT NOT NULL DEFAULT 'center',
                position INTEGER NOT NULL DEFAULT 0,
                published INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        homepage_block_columns = {row[1] for row in conn.execute("PRAGMA table_info(homepage_blocks)").fetchall()}
        if "auto_play_visible" not in homepage_block_columns:
            conn.execute("ALTER TABLE homepage_blocks ADD COLUMN auto_play_visible INTEGER NOT NULL DEFAULT 0")
        # Version the default question bank so the new questions are installed once.
        # This updates only question_bank; existing student results and admin data remain untouched.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS app_metadata (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        installed_version = conn.execute(
            "SELECT value FROM app_metadata WHERE key = 'question_bank_version'"
        ).fetchone()
        if not installed_version or installed_version["value"] != QUESTION_BANK_VERSION:
            # Non-destructive question-bank migration: preserve existing questions
            # except position 0, which is intentionally replaced by the Speaking item.
            # If a category has fewer than 20 questions, append missing default items.
            for category_key, question_list in QUESTIONS.items():
                existing = conn.execute(
                    "SELECT COUNT(*) AS n, MAX(position) AS max_position FROM question_bank WHERE category = ?",
                    (category_key,),
                ).fetchone()
                if existing["n"] == 0:
                    for position, (question_text, options, correct_index) in enumerate(question_list):
                        conn.execute("""
                            INSERT INTO question_bank
                                (category, position, question_text, options_json, correct_index)
                            VALUES (?, ?, ?, ?, ?)
                        """, (category_key, position, question_text,
                              json.dumps(options, ensure_ascii=False), correct_index))
                    continue

                speaking_text, speaking_options, speaking_correct = question_list[0]
                conn.execute("""
                    UPDATE question_bank
                    SET question_text = ?, options_json = ?, correct_index = ?
                    WHERE category = ? AND position = 0
                """, (speaking_text, json.dumps(speaking_options, ensure_ascii=False),
                      speaking_correct, category_key))
                if conn.execute(
                    "SELECT changes()"
                ).fetchone()[0] == 0:
                    conn.execute("""
                        INSERT INTO question_bank
                            (category, position, question_text, options_json, correct_index)
                        VALUES (?, 0, ?, ?, ?)
                    """, (category_key, speaking_text,
                          json.dumps(speaking_options, ensure_ascii=False), speaking_correct))

                existing_count = conn.execute(
                    "SELECT COUNT(*) FROM question_bank WHERE category = ?", (category_key,)
                ).fetchone()[0]
                if existing_count < 20:
                    used_positions = {row[0] for row in conn.execute(
                        "SELECT position FROM question_bank WHERE category = ?", (category_key,)
                    ).fetchall()}
                    for position, (question_text, options, correct_index) in enumerate(question_list):
                        if existing_count >= 20:
                            break
                        if position == 0 or position in used_positions:
                            continue
                        conn.execute("""
                            INSERT INTO question_bank
                                (category, position, question_text, options_json, correct_index)
                            VALUES (?, ?, ?, ?, ?)
                        """, (category_key, position, question_text,
                              json.dumps(options, ensure_ascii=False), correct_index))
                        used_positions.add(position)
                        existing_count += 1
            conn.execute("""
                INSERT INTO app_metadata (key, value)
                VALUES ('question_bank_version', ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """, (QUESTION_BANK_VERSION,))

        # Ensure all 3 categories (adults, teens, kids) have their full question banks (Reading/Grammar/Vocabulary, Listening, Speaking)
        full_30_marker = conn.execute(
            "SELECT value FROM app_metadata WHERE key = 'question_bank_full_30_restored_v1'"
        ).fetchone()
        for category_key in CATEGORIES:
            seed_or_restore_category_questions(conn, category_key, force_reset=False)
            if not full_30_marker:
                # Top up any missing default questions from EXTRA_QUESTIONS so all 30 questions are present
                existing_texts = {
                    row[0] for row in conn.execute(
                        "SELECT question_text FROM question_bank WHERE category = ?",
                        (category_key,),
                    ).fetchall()
                }
                next_pos = conn.execute(
                    "SELECT COALESCE(MAX(position), -1) + 1 FROM question_bank WHERE category = ?",
                    (category_key,),
                ).fetchone()[0]
                for q_text, opts, corr in get_full_default_questions(category_key):
                    if q_text not in existing_texts:
                        conn.execute(
                            "INSERT INTO question_bank (category, position, question_text, options_json, correct_index) VALUES (?, ?, ?, ?, ?)",
                            (category_key, next_pos, q_text, json.dumps(opts, ensure_ascii=False), int(corr)),
                        )
                        existing_texts.add(q_text)
                        next_pos += 1
        if not full_30_marker:
            conn.execute("INSERT OR REPLACE INTO app_metadata (key, value) VALUES ('question_bank_full_30_restored_v1', '1')")

        conn.execute("""CREATE TABLE IF NOT EXISTS course_schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            course_type TEXT NOT NULL,
            level TEXT NOT NULL,
            course_title TEXT NOT NULL DEFAULT '',
            schedule_label TEXT NOT NULL,
            start_date TEXT NOT NULL DEFAULT '',
            start_time TEXT NOT NULL DEFAULT '',
            capacity INTEGER NOT NULL DEFAULT 20,
            active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL
        )""")
        # Extend schedule details in-place so existing databases and bookings remain intact.
        schedule_columns = {row[1] for row in conn.execute("PRAGMA table_info(course_schedules)").fetchall()}
        schedule_additions = {
            "teacher_name": "TEXT NOT NULL DEFAULT ''",
            "classroom": "TEXT NOT NULL DEFAULT ''",
            "days": "TEXT NOT NULL DEFAULT ''",
            "end_date": "TEXT NOT NULL DEFAULT ''",
            "end_time": "TEXT NOT NULL DEFAULT ''",
            "schedule_kind": "TEXT NOT NULL DEFAULT 'group'",
            "meeting_url": "TEXT NOT NULL DEFAULT ''",
            "min_students": "INTEGER NOT NULL DEFAULT 5",
            "group_number": "INTEGER NOT NULL DEFAULT 1",
            "session_name": "TEXT NOT NULL DEFAULT ''",
            "custom_price_dzd": "INTEGER NOT NULL DEFAULT 0",
            "custom_original_price_dzd": "INTEGER NOT NULL DEFAULT 0",
            "custom_monthly_price_dzd": "INTEGER NOT NULL DEFAULT 0",
            "custom_session_price_dzd": "INTEGER NOT NULL DEFAULT 0",
            "custom_hours_text": "TEXT NOT NULL DEFAULT ''",
            "custom_price_note": "TEXT NOT NULL DEFAULT ''",
        }
        for column, definition in schedule_additions.items():
            if column not in schedule_columns:
                conn.execute(f"ALTER TABLE course_schedules ADD COLUMN {column} {definition}")
        # Optional link to a custom course-page category. Existing Kids/Teens/Adults
        # schedules keep NULL here and therefore retain their current behaviour.
        if "category_card_id" not in schedule_columns:
            conn.execute("ALTER TABLE course_schedules ADD COLUMN category_card_id INTEGER")

        schedules_seeded = conn.execute(
            "SELECT value FROM app_metadata WHERE key = 'default_example_schedules_seeded_v2'"
        ).fetchone()
        if not schedules_seeded:
            if True:
                now_sched = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                sample_teachers = {
                    "adults": ("Mr. Ramy B.", "Ms. Ikram K."),
                    "teens": ("Ms. Ikram K.", "Mr. Aymen S."),
                    "kids": ("Ms. Sara L.", "Ms. Ikram K."),
                }
                for cat_key, cat_info in CATEGORIES.items():
                    t_group, t_indiv = sample_teachers.get(cat_key, ("ELI Senior Instructor", "ELI Advisor"))
                    for lvl in ["A0", "A1", "A2", "B1", "B2", "C1"]:
                        # 1. In-Class Group (Morning/Afternoon + Evening options)
                        conn.execute(
                            """INSERT INTO course_schedules
                               (category, course_type, level, course_title, schedule_label, start_date, end_date,
                                start_time, end_time, capacity, active, created_at, teacher_name, classroom,
                                days, schedule_kind, meeting_url)
                               VALUES (?, 'in-class', ?, ?, ?, '2026-12-05', '2027-02-25',
                                       '17:30', '19:30', 16, 1, ?, ?, 'Room B2 · 2nd Floor (Biskra Campus)',
                                       'Saturday, Tuesday', 'group', '')""",
                            (
                                cat_key,
                                lvl,
                                f"{cat_info['name']} Communicative English — Level {lvl}",
                                f"{cat_info['name']} {lvl} · Evening Group A",
                                now_sched,
                                t_group,
                            ),
                        )
                        conn.execute(
                            """INSERT INTO course_schedules
                               (category, course_type, level, course_title, schedule_label, start_date, end_date,
                                start_time, end_time, capacity, active, created_at, teacher_name, classroom,
                                days, schedule_kind, meeting_url)
                               VALUES (?, 'in-class', ?, ?, ?, '2026-12-06', '2027-02-26',
                                       '14:00', '16:00', 14, 1, ?, ?, 'Room A1 · 2nd Floor (Biskra Campus)',
                                       'Sunday, Wednesday', 'group', '')""",
                            (
                                cat_key,
                                lvl,
                                f"{cat_info['name']} Intensive Speaking & Grammar — Level {lvl}",
                                f"{cat_info['name']} {lvl} · Afternoon Group B",
                                now_sched,
                                t_indiv,
                            ),
                        )
                        # 2. In-Class Individual (1-to-1 VIP Coaching)
                        conn.execute(
                            """INSERT INTO course_schedules
                               (category, course_type, level, course_title, schedule_label, start_date, end_date,
                                start_time, end_time, capacity, active, created_at, teacher_name, classroom,
                                days, schedule_kind, meeting_url)
                               VALUES (?, 'in-class', ?, ?, ?, '2026-12-07', '2027-02-20',
                                       '10:00', '11:30', 1, 1, ?, ?, 'VIP Coaching Suite · ELI Biskra',
                                       'Monday, Thursday', 'individual', '')""",
                            (
                                cat_key,
                                lvl,
                                f"{cat_info['name']} 1-to-1 Personalized English — Level {lvl}",
                                f"{cat_info['name']} {lvl} · VIP 1-to-1 Track",
                                now_sched,
                                t_group,
                            ),
                        )
                        # 3. Live Online Group
                        conn.execute(
                            """INSERT INTO course_schedules
                               (category, course_type, level, course_title, schedule_label, start_date, end_date,
                                start_time, end_time, capacity, active, created_at, teacher_name, classroom,
                                days, schedule_kind, meeting_url)
                               VALUES (?, 'live', ?, ?, ?, '2026-12-05', '2027-02-25',
                                       '19:00', '20:30', 18, 1, ?, ?, 'ELI Live Virtual Classroom (Zoom HD)',
                                       'Saturday, Wednesday', 'group', '')""",
                            (
                                cat_key,
                                lvl,
                                f"{cat_info['name']} Live Interactive English — Level {lvl}",
                                f"{cat_info['name']} {lvl} · Live Evening Cohort",
                                now_sched,
                                t_group,
                            ),
                        )
                        # 4. Live Online Individual (1-to-1)
                        conn.execute(
                            """INSERT INTO course_schedules
                               (category, course_type, level, course_title, schedule_label, start_date, end_date,
                                start_time, end_time, capacity, active, created_at, teacher_name, classroom,
                                days, schedule_kind, meeting_url)
                               VALUES (?, 'live', ?, ?, ?, '2026-12-06', '2027-02-24',
                                       '18:00', '19:15', 1, 1, ?, ?, 'Private Live 1-to-1 Room (Google Meet)',
                                       'Sunday, Tuesday', 'individual', '')""",
                            (
                                cat_key,
                                lvl,
                                f"{cat_info['name']} Private 1-to-1 Live Coaching — Level {lvl}",
                                f"{cat_info['name']} {lvl} · Private Live Mentor",
                                now_sched,
                                t_indiv,
                            ),
                        )
            conn.execute("INSERT OR REPLACE INTO app_metadata (key, value) VALUES ('default_example_schedules_seeded_v2', '1')")

        # Ensure every schedule has a sequential group_number within its (category, course_type, level, schedule_kind)
        group_num_seeded = conn.execute(
            "SELECT value FROM app_metadata WHERE key = 'schedule_group_numbers_seeded_v1'"
        ).fetchone()
        if not group_num_seeded:
            all_scheds = conn.execute(
                "SELECT id, category, course_type, level, schedule_kind, schedule_label FROM course_schedules ORDER BY category, course_type, level, schedule_kind, start_time, id"
            ).fetchall()
            counters = {}
            for s_row in all_scheds:
                k = (
                    (s_row["category"] or "").lower(),
                    (s_row["course_type"] or "").lower(),
                    (s_row["level"] or "").upper(),
                    (s_row["schedule_kind"] or "group").lower(),
                )
                counters[k] = counters.get(k, 0) + 1
                g_num = counters[k]
                lbl = s_row["schedule_label"] or ""
                lbl = lbl.replace("Group A", "Group 01").replace("Group B", "Group 02")
                conn.execute(
                    "UPDATE course_schedules SET group_number=?, schedule_label=? WHERE id=?",
                    (g_num, lbl, s_row["id"]),
                )
            conn.execute("INSERT OR REPLACE INTO app_metadata (key, value) VALUES ('schedule_group_numbers_seeded_v1', '1')")
        conn.execute("""CREATE TABLE IF NOT EXISTS journey_option_cards (
            card_key TEXT PRIMARY KEY,
            section_group TEXT NOT NULL DEFAULT 'format',
            badge_text TEXT NOT NULL DEFAULT '',
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            perks_text TEXT NOT NULL DEFAULT '',
            cta_text TEXT NOT NULL DEFAULT '',
            image_path TEXT NOT NULL DEFAULT '',
            adults_image TEXT NOT NULL DEFAULT '',
            teens_image TEXT NOT NULL DEFAULT '',
            kids_image TEXT NOT NULL DEFAULT '',
            active INTEGER NOT NULL DEFAULT 1,
            updated_at TEXT NOT NULL DEFAULT ''
        )""")
        default_journey_cards = [
            (
                "online", "format", "Study at Your Own Pace · 24/7 Access",
                "Online Courses",
                "Study structured video chapters and interactive exercises at your own pace, anytime and anywhere.",
                "On-demand HD video lessons & chapters\nReplay lessons as many times as you need",
                "Choose Online Format →",
                "course-options/adults-online.jpg",
                "course-options/adults-online.jpg",
                "course-options/teens-online.jpg",
                "course-options/kids-online.jpg",
            ),
            (
                "in-class", "format", "Face-to-Face at ELI Institute Biskra",
                "In-Class Courses",
                "Learn face-to-face with our teachers at ELI Institute Biskra in an inspiring, supportive classroom environment.",
                "Direct classroom speaking & pronunciation practice\nAvailable in Group cohorts or 1-to-1 VIP coaching",
                "Choose In-Class Format →",
                "course-options/adults-inclass.jpg",
                "course-options/adults-inclass.jpg",
                "course-options/teens-inclass.jpg",
                "course-options/kids-inclass.jpg",
            ),
            (
                "live", "format", "Live Interactive Classes with Teachers",
                "Live Courses",
                "Join scheduled real-time video classes with ELI teachers and fellow students from the comfort of home.",
                "Live teacher feedback & interactive speaking rooms\nChoose Group sessions or Private 1-to-1 mentoring",
                "Choose Live Format →",
                "course-options/adults-live.jpg",
                "course-options/adults-live.jpg",
                "course-options/teens-live.jpg",
                "course-options/kids-live.jpg",
            ),
            (
                "start_beginning", "start", "✦ LEVEL A0 · PRE-BEGINNER",
                "Start from the Beginning (A0)",
                "Ideal for learners who want to build a rock-solid foundation from scratch with step-by-step guidance from our teachers.",
                "No prior English knowledge or placement test required\nLearn core pronunciation, alphabet, phonics & daily phrases\nAvailable In-Class at Biskra, Live Online, or Self-Paced",
                "Start from the Beginning (A0) →",
                "course-options/start-from-beginning.jpg",
                "", "", "",
            ),
            (
                "take_test", "start", "🎯 LEVEL ASSESSMENT (A0–C1)",
                "Start by Taking a Placement Test",
                "Already know some English? Take our interactive assessment to discover your exact English level and unlock matching schedules.",
                "Evaluates Reading, Grammar, Vocabulary, Listening & Speaking\nInstant level recommendation (A0, A1, A2, B1, B2, or C1)\nAutomatically unlocks courses & schedules for your level",
                "Start by Taking a Test →",
                "course-options/take-a-test.jpg",
                "", "", "",
            ),
            (
                "inclass_individual", "kind", "Private 1-to-1 Personalized Coaching",
                "Individual Lessons (1-to-1)",
                "Private one-to-one in-class instruction tailored 100% to your learning speed, personal goals, and schedule.",
                "Dedicated teacher attention & customized pacing\nFlexible morning, afternoon, or evening slots",
                "Choose Individual →",
                "course-options/adults-inclass-individual.jpg",
                "course-options/adults-inclass-individual.jpg",
                "course-options/teens-inclass-individual.jpg",
                "course-options/kids-inclass-individual.jpg",
            ),
            (
                "inclass_group", "kind", "Interactive Small-Group Sessions",
                "Group Classes",
                "Learn English with other students in a friendly, interactive classroom at ELI Institute Biskra.",
                "Engaging pair-work, role-plays & team discussions\nStructured weekly sessions (14–18 students max)",
                "Choose Group →",
                "course-options/adults-inclass-group.jpg",
                "course-options/adults-inclass-group.jpg",
                "course-options/teens-inclass-group.jpg",
                "course-options/kids-inclass-group.jpg",
            ),
            (
                "live_individual", "kind", "Private 1-to-1 Live Mentoring",
                "Live Individual Lessons (1-to-1)",
                "One-to-one live online English sessions with focused teacher attention from anywhere.",
                "100% focused teacher feedback & custom pacing\nIdeal for accelerated progress & busy schedules",
                "Choose Individual →",
                "course-options/live-individual.jpg",
                "", "", "",
            ),
            (
                "live_group", "kind", "Interactive Live Group Classes",
                "Live Group Classes",
                "Join interactive live online English lessons with fellow students and an ELI teacher.",
                "Live real-time conversation & interactive speaking rooms\nAfternoon & Evening cohorts available",
                "Choose Group →",
                "course-options/live-group.jpg",
                "", "", "",
            ),
        ]
        for jc in default_journey_cards:
            conn.execute(
                """INSERT OR IGNORE INTO journey_option_cards
                   (card_key, section_group, badge_text, title, description, perks_text, cta_text, image_path, adults_image, teens_image, kids_image, active, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, CURRENT_TIMESTAMP)""",
                jc,
            )
        conn.execute(
            """UPDATE journey_option_cards
               SET image_path = CASE WHEN TRIM(image_path) IN ('', 'course-options/inclass-individual.jpg') THEN 'course-options/adults-inclass-individual.jpg' ELSE image_path END,
                   adults_image = CASE WHEN TRIM(adults_image) = '' THEN 'course-options/adults-inclass-individual.jpg' ELSE adults_image END,
                   teens_image = CASE WHEN TRIM(teens_image) = '' THEN 'course-options/teens-inclass-individual.jpg' ELSE teens_image END,
                   kids_image = CASE WHEN TRIM(kids_image) = '' THEN 'course-options/kids-inclass-individual.jpg' ELSE kids_image END
               WHERE card_key = 'inclass_individual'"""
        )
        conn.execute(
            """UPDATE journey_option_cards
               SET image_path = CASE WHEN TRIM(image_path) IN ('', 'course-options/inclass-group.jpg') THEN 'course-options/adults-inclass-group.jpg' ELSE image_path END,
                   adults_image = CASE WHEN TRIM(adults_image) = '' THEN 'course-options/adults-inclass-group.jpg' ELSE adults_image END,
                   teens_image = CASE WHEN TRIM(teens_image) = '' THEN 'course-options/teens-inclass-group.jpg' ELSE teens_image END,
                   kids_image = CASE WHEN TRIM(kids_image) = '' THEN 'course-options/kids-inclass-group.jpg' ELSE kids_image END
               WHERE card_key = 'inclass_group'"""
        )
        conn.execute("""CREATE TABLE IF NOT EXISTS course_page_cards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            card_key TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            subtitle TEXT NOT NULL DEFAULT '',
            description TEXT NOT NULL DEFAULT '',
            image_path TEXT NOT NULL DEFAULT '',
            destination TEXT NOT NULL DEFAULT '',
            is_default INTEGER NOT NULL DEFAULT 0,
            display_on_courses INTEGER NOT NULL DEFAULT 1,
            display_for_students INTEGER NOT NULL DEFAULT 0,
            active INTEGER NOT NULL DEFAULT 1,
            position INTEGER NOT NULL DEFAULT 0
        )""")
        course_card_columns = {row[1] for row in conn.execute("PRAGMA table_info(course_page_cards)").fetchall()}
        if "placement_test_category" not in course_card_columns:
            conn.execute("ALTER TABLE course_page_cards ADD COLUMN placement_test_category TEXT NOT NULL DEFAULT 'adults'")
        # Optional per-category images for custom In-Class Individual/Group choices.
        # Keep them empty by default so admins choose the right images themselves.
        for column in ("inclass_individual_image", "inclass_group_image", "bullet_points", "teaching_method"):
            if column not in course_card_columns:
                conn.execute(f"ALTER TABLE course_page_cards ADD COLUMN {column} TEXT NOT NULL DEFAULT ''")
        if "minimum_level" not in course_card_columns:
            conn.execute("ALTER TABLE course_page_cards ADD COLUMN minimum_level TEXT NOT NULL DEFAULT 'A0'")
        if "show_start_beginning" not in course_card_columns:
            conn.execute("ALTER TABLE course_page_cards ADD COLUMN show_start_beginning INTEGER NOT NULL DEFAULT 1")
        if "show_take_test" not in course_card_columns:
            conn.execute("ALTER TABLE course_page_cards ADD COLUMN show_take_test INTEGER NOT NULL DEFAULT 1")

        conn.execute("""CREATE TABLE IF NOT EXISTS course_category_resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_card_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            resource_type TEXT NOT NULL DEFAULT 'course',
            description TEXT NOT NULL DEFAULT '',
            url TEXT NOT NULL DEFAULT '',
            image_path TEXT NOT NULL DEFAULT '',
            active INTEGER NOT NULL DEFAULT 1,
            position INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT '',
            FOREIGN KEY(category_card_id) REFERENCES course_page_cards(id) ON DELETE CASCADE
        )""")
        resource_columns = {row[1] for row in conn.execute("PRAGMA table_info(course_category_resources)").fetchall()}
        resource_additions = {
            "minimum_level": "TEXT NOT NULL DEFAULT 'A0'",
            "course_type": "TEXT NOT NULL DEFAULT 'online'",
            "schedule_kind": "TEXT NOT NULL DEFAULT 'group'",
        }
        for column, definition in resource_additions.items():
            if column not in resource_columns:
                conn.execute(f"ALTER TABLE course_category_resources ADD COLUMN {column} {definition}")
        default_course_cards = [
            ('adults','Courses for Adults','15+ years','Build confidence for work, study, travel, and everyday communication.','student-man.jpg','/courses/adults',1,1,0,1,1),
            ('teens','Courses for Teens','10–14 years','Develop stronger English skills for school and beyond.','hero-banner-art.png','/courses/teens',1,1,0,1,2),
            ('kids','Courses for Kids','5–9 years','Discover English through engaging, age-appropriate learning.','eli-skills.png','/courses/kids',1,1,0,1,3),
        ]
        for card in default_course_cards:
            conn.execute("""INSERT OR IGNORE INTO course_page_cards
                (card_key,title,subtitle,description,image_path,destination,is_default,display_on_courses,display_for_students,active,position)
                VALUES(?,?,?,?,?,?,?,?,?,?,?)""", card)
        conn.execute("UPDATE course_page_cards SET placement_test_category='adults' WHERE card_key='adults'")
        conn.execute("UPDATE course_page_cards SET placement_test_category='teens' WHERE card_key='teens'")
        conn.execute("UPDATE course_page_cards SET placement_test_category='kids' WHERE card_key='kids'")
        default_details = {
            "adults": (
                "Speak confidently in real-life & workplace situations\n"
                "Develop listening, reading, writing & grammar step by step\n"
                "Flexible schedules for university students & professionals",
                "Interactive communicative approach combining real-world speaking practice, guided feedback, and structured ELI level progression (A0 to C1)."
            ),
            "teens": (
                "Strengthen school English & exam readiness\n"
                "Build vocabulary, grammar & confident speaking skills\n"
                "Engaging group projects and interactive discussions",
                "Dynamic, supportive classroom activities designed to motivate teens through collaborative projects and practical communication."
            ),
            "kids": (
                "Learn through stories, songs, games & visual activities\n"
                "Build natural pronunciation & early reading confidence\n"
                "Small, caring groups tailored for young learners",
                "Play-based, immersive learning method that makes English natural, joyful, and easy to remember for children."
            ),
        }
        for c_key, (b_points, t_method) in default_details.items():
            conn.execute(
                """UPDATE course_page_cards
                   SET bullet_points = CASE WHEN TRIM(bullet_points) = '' THEN ? ELSE bullet_points END,
                       teaching_method = CASE WHEN TRIM(teaching_method) = '' THEN ? ELSE teaching_method END
                   WHERE card_key = ?""",
                (b_points, t_method, c_key),
            )

        managed_columns = {row[1] for row in conn.execute("PRAGMA table_info(managed_courses)").fetchall()}
        if "video_url" not in managed_columns:
            conn.execute("ALTER TABLE managed_courses ADD COLUMN video_url TEXT NOT NULL DEFAULT ''")
        # Soft-delete online courses: hide them everywhere publicly while preserving
        # the parent row required by existing student registration foreign keys.
        if "deleted" not in managed_columns:
            conn.execute("ALTER TABLE managed_courses ADD COLUMN deleted INTEGER NOT NULL DEFAULT 0")
        for mc_col, mc_def in (
            ("price_dzd", "INTEGER NOT NULL DEFAULT 4500"),
            ("original_price_dzd", "INTEGER NOT NULL DEFAULT 0"),
            ("monthly_price_dzd", "INTEGER NOT NULL DEFAULT 0"),
            ("session_price_dzd", "INTEGER NOT NULL DEFAULT 0"),
            ("hours_text", "TEXT NOT NULL DEFAULT '40 Hours'"),
            ("price_note", "TEXT NOT NULL DEFAULT ''"),
        ):
            if mc_col not in managed_columns:
                conn.execute(f"ALTER TABLE managed_courses ADD COLUMN {mc_col} {mc_def}")
        online_seeded = conn.execute(
            "SELECT value FROM app_metadata WHERE key = 'default_online_courses_seeded'"
        ).fetchone()
        if not online_seeded:
            existing_online_count = conn.execute("SELECT COUNT(*) FROM managed_courses WHERE course_type='online'").fetchone()[0]
            if existing_online_count == 0:
                now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                for cat_key, cat_info in CATEGORIES.items():
                    for lvl in ["A0", "A1", "A2", "B1", "B2", "C1"]:
                        conn.execute(
                            """INSERT INTO managed_courses
                               (title, description, category, course_type, required_level, image_path, active, created_at, video_url, deleted)
                               VALUES (?, ?, ?, 'online', ?, ?, 1, ?, '', 0)""",
                            (
                                f"{cat_info['name']} Online English — Level {lvl}",
                                f"Complete online self-paced English course for {cat_info['name']} ({cat_info['age']}) at level {lvl}. Includes video lessons, vocabulary, grammar, and practical exercises.",
                                cat_key,
                                lvl,
                                f"course-options/{cat_key}-online.jpg",
                                now_str,
                            ),
                        )
            conn.execute("INSERT OR REPLACE INTO app_metadata (key, value) VALUES ('default_online_courses_seeded', '1')")
        # Ensure every online course has default chapters and lessons if empty
        online_courses_all = conn.execute("SELECT id, title, video_url FROM managed_courses WHERE course_type='online' AND deleted=0").fetchall()
        for oc in online_courses_all:
            chap_chk = conn.execute("SELECT COUNT(*) FROM course_chapters WHERE course_id=?", (oc["id"],)).fetchone()[0]
            if chap_chk == 0:
                c_cur = conn.execute("INSERT INTO course_chapters(course_id, title, position) VALUES(?, 'Chapter 1: Introduction & Fundamentals', 0)", (oc["id"],))
                c_id = c_cur.lastrowid
                default_v = oc["video_url"] or ""
                conn.execute("INSERT INTO course_lessons(chapter_id, title, video_url, description, duration_mins, position) VALUES(?, '1.1 Welcome & Overview', ?, 'Introduction to this course and learning objectives.', 8, 0)", (c_id, default_v))
                conn.execute("INSERT INTO course_lessons(chapter_id, title, video_url, description, duration_mins, position) VALUES(?, '1.2 Core Concepts & Practice', ?, 'Detailed walkthrough with interactive exercises and examples.', 15, 1)", (c_id, default_v))
                conn.commit()
            elif oc["video_url"]:
                # Sync course video_url into any lesson still holding the old placeholder or empty URL
                conn.execute(
                    """UPDATE course_lessons
                       SET video_url = ?
                       WHERE chapter_id IN (SELECT id FROM course_chapters WHERE course_id = ?)
                         AND (TRIM(video_url) = '' OR video_url LIKE '%dQw4w9WgXcQ%')""",
                    (oc["video_url"], oc["id"]),
                )
                conn.commit()
        conn.execute("""CREATE TABLE IF NOT EXISTS course_bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            schedule_id INTEGER NOT NULL,
            full_name TEXT NOT NULL,
            date_of_birth TEXT NOT NULL DEFAULT '',
            phone TEXT NOT NULL,
            email TEXT NOT NULL DEFAULT '',
            address TEXT NOT NULL DEFAULT '',
            notes TEXT NOT NULL DEFAULT '',
            payment_method TEXT NOT NULL,
            payment_status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL,
            FOREIGN KEY(schedule_id) REFERENCES course_schedules(id)
        )""")
        # Student accounts are separate from placement-test temporary registrations.
        conn.execute("""CREATE TABLE IF NOT EXISTS student_accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL COLLATE NOCASE UNIQUE,
            password_hash TEXT NOT NULL,
            phone TEXT NOT NULL DEFAULT '',
            date_of_birth TEXT NOT NULL DEFAULT '',
            address TEXT NOT NULL DEFAULT '',
            category TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL
        )""")
        student_columns = {row[1] for row in conn.execute("PRAGMA table_info(student_accounts)").fetchall()}
        if "username" not in student_columns:
            conn.execute("ALTER TABLE student_accounts ADD COLUMN username TEXT NOT NULL DEFAULT ''")
        if "active" not in student_columns:
            conn.execute("ALTER TABLE student_accounts ADD COLUMN active INTEGER NOT NULL DEFAULT 1")
        if "last_login_at" not in student_columns:
            conn.execute("ALTER TABLE student_accounts ADD COLUMN last_login_at TEXT NOT NULL DEFAULT ''")
        if "last_seen_at" not in student_columns:
            conn.execute("ALTER TABLE student_accounts ADD COLUMN last_seen_at TEXT NOT NULL DEFAULT ''")
        if "login_count" not in student_columns:
            conn.execute("ALTER TABLE student_accounts ADD COLUMN login_count INTEGER NOT NULL DEFAULT 0")
        conn.execute("UPDATE student_accounts SET username = email WHERE TRIM(username) = ''")
        if "email_verified" not in student_columns:
            conn.execute("ALTER TABLE student_accounts ADD COLUMN email_verified INTEGER NOT NULL DEFAULT 1")
        if "email_verification_token" not in student_columns:
            conn.execute("ALTER TABLE student_accounts ADD COLUMN email_verification_token TEXT NOT NULL DEFAULT ''")
        if "email_verification_sent_at" not in student_columns:
            conn.execute("ALTER TABLE student_accounts ADD COLUMN email_verification_sent_at TEXT NOT NULL DEFAULT ''")
        if "contact_email" not in student_columns:
            conn.execute("ALTER TABLE student_accounts ADD COLUMN contact_email TEXT NOT NULL DEFAULT ''")
            student_columns.add("contact_email")
        # Email confirmation is disabled: activate any accounts left pending by the previous flow.
        conn.execute("UPDATE student_accounts SET email_verified=1, email_verification_token='', email_verification_sent_at=''")
        booking_columns = {row[1] for row in conn.execute("PRAGMA table_info(course_bookings)").fetchall()}
        if "student_account_id" not in booking_columns:
            conn.execute("ALTER TABLE course_bookings ADD COLUMN student_account_id INTEGER")
        if "username" not in booking_columns:
            conn.execute("ALTER TABLE course_bookings ADD COLUMN username TEXT NOT NULL DEFAULT ''")
        if "session_name" not in booking_columns:
            conn.execute("ALTER TABLE course_bookings ADD COLUMN session_name TEXT NOT NULL DEFAULT ''")
        conn.execute("""
            UPDATE course_bookings
            SET student_account_id = (
                SELECT a.id FROM student_accounts a
                WHERE (TRIM(course_bookings.email) != '' AND (LOWER(TRIM(a.contact_email)) = LOWER(TRIM(course_bookings.email)) OR LOWER(TRIM(a.email)) = LOWER(TRIM(course_bookings.email))))
                   OR (LOWER(TRIM(a.full_name)) = LOWER(TRIM(course_bookings.full_name)) AND TRIM(a.phone) = TRIM(course_bookings.phone))
                ORDER BY a.id ASC LIMIT 1
            )
            WHERE student_account_id IS NULL
        """)

        conn.execute("""CREATE TABLE IF NOT EXISTS online_course_registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_account_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            level TEXT NOT NULL,
            created_at TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'registered',
            payment_method TEXT NOT NULL DEFAULT '',
            payment_status TEXT NOT NULL DEFAULT 'pending',
            UNIQUE(student_account_id, course_id),
            FOREIGN KEY(student_account_id) REFERENCES student_accounts(id),
            FOREIGN KEY(course_id) REFERENCES managed_courses(id)
        )""")
        online_reg_columns = {row[1] for row in conn.execute("PRAGMA table_info(online_course_registrations)").fetchall()}
        if "payment_method" not in online_reg_columns:
            conn.execute("ALTER TABLE online_course_registrations ADD COLUMN payment_method TEXT NOT NULL DEFAULT ''")
        if "payment_status" not in online_reg_columns:
            conn.execute("ALTER TABLE online_course_registrations ADD COLUMN payment_status TEXT NOT NULL DEFAULT 'pending'")
        if "session_name" not in online_reg_columns:
            conn.execute("ALTER TABLE online_course_registrations ADD COLUMN session_name TEXT NOT NULL DEFAULT ''")
        conn.execute("""CREATE TABLE IF NOT EXISTS study_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_name TEXT NOT NULL UNIQUE,
            is_current INTEGER NOT NULL DEFAULT 0,
            active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS student_lesson_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_account_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            lesson_id INTEGER NOT NULL,
            watched_seconds INTEGER NOT NULL DEFAULT 0,
            completed INTEGER NOT NULL DEFAULT 0,
            completed_at TEXT NOT NULL DEFAULT '',
            UNIQUE(student_account_id, lesson_id)
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS certificate_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_account_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL DEFAULT 0,
            booking_id INTEGER NOT NULL DEFAULT 0,
            online_reg_id INTEGER NOT NULL DEFAULT 0,
            student_english_name TEXT NOT NULL,
            student_email TEXT NOT NULL DEFAULT '',
            course_title TEXT NOT NULL DEFAULT '',
            level TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'pending',
            certificate_image_path TEXT NOT NULL DEFAULT '',
            verification_code TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            issued_at TEXT NOT NULL DEFAULT ''
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS certificate_template_settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            bg_image_path TEXT NOT NULL DEFAULT '',
            institute_title TEXT NOT NULL DEFAULT 'ELI INSTITUTE BISKRA',
            institute_subtitle TEXT NOT NULL DEFAULT 'English Beyond Imagination · Official Language Certification',
            cert_heading TEXT NOT NULL DEFAULT 'CERTIFICATE OF COMPLETION',
            presented_to_label TEXT NOT NULL DEFAULT 'This certificate is proudly presented to',
            completion_body_text TEXT NOT NULL DEFAULT 'for successfully completing the English Language Program with dedication and excellence at ELI Institute Biskra.',
            director_label TEXT NOT NULL DEFAULT 'Institute Director',
            director_name TEXT NOT NULL DEFAULT 'ELI Administration',
            instructor_label TEXT NOT NULL DEFAULT 'Lead Instructor',
            instructor_name TEXT NOT NULL DEFAULT 'ELI Academic Team',
            updated_at TEXT NOT NULL DEFAULT ''
        )""")
        cert_req_cols = {row[1] for row in conn.execute("PRAGMA table_info(certificate_requests)").fetchall()}
        for col_n, col_d in (
            ("serial_number", "TEXT NOT NULL DEFAULT ''"),
            ("rc_number", "TEXT NOT NULL DEFAULT '07 / 00 1266644 A 22'"),
            ("student_phone", "TEXT NOT NULL DEFAULT ''"),
            ("category", "TEXT NOT NULL DEFAULT ''"),
            ("course_type", "TEXT NOT NULL DEFAULT ''"),
            ("group_label", "TEXT NOT NULL DEFAULT ''"),
            ("issue_date", "TEXT NOT NULL DEFAULT ''"),
            ("notes", "TEXT NOT NULL DEFAULT ''"),
            ("signed_certificate_path", "TEXT NOT NULL DEFAULT ''"),
        ):
            if col_n not in cert_req_cols:
                conn.execute(f"ALTER TABLE certificate_requests ADD COLUMN {col_n} {col_d}")
        conn.execute("INSERT OR IGNORE INTO certificate_template_settings (id, updated_at) VALUES (1, CURRENT_TIMESTAMP)")
        cert_tpl_cols = {row[1] for row in conn.execute("PRAGMA table_info(certificate_template_settings)").fetchall()}
        if "fields_json" not in cert_tpl_cols:
            conn.execute("ALTER TABLE certificate_template_settings ADD COLUMN fields_json TEXT NOT NULL DEFAULT ''")
        if "show_qr" not in cert_tpl_cols:
            conn.execute("ALTER TABLE certificate_template_settings ADD COLUMN show_qr INTEGER NOT NULL DEFAULT 1")
        if "qr_x_pct" not in cert_tpl_cols:
            conn.execute("ALTER TABLE certificate_template_settings ADD COLUMN qr_x_pct REAL NOT NULL DEFAULT 50.0")
        if "qr_y_pct" not in cert_tpl_cols:
            conn.execute("ALTER TABLE certificate_template_settings ADD COLUMN qr_y_pct REAL NOT NULL DEFAULT 82.0")
        if "qr_size" not in cert_tpl_cols:
            conn.execute("ALTER TABLE certificate_template_settings ADD COLUMN qr_size INTEGER NOT NULL DEFAULT 140")
        conn.execute("""CREATE TABLE IF NOT EXISTS schedule_waiting_list (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            schedule_id INTEGER NOT NULL,
            first_name TEXT NOT NULL DEFAULT '',
            last_name TEXT NOT NULL DEFAULT '',
            full_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'waiting',
            enrolled_booking_id INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            notified_at TEXT NOT NULL DEFAULT '',
            FOREIGN KEY(schedule_id) REFERENCES course_schedules(id) ON DELETE CASCADE
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS admin_notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            student_name TEXT NOT NULL DEFAULT '',
            course_type TEXT NOT NULL DEFAULT '',
            course_name TEXT NOT NULL DEFAULT '',
            source_table TEXT NOT NULL DEFAULT '',
            record_id INTEGER NOT NULL DEFAULT 0,
            is_read INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS world_of_eli_subscribers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL DEFAULT '',
            contact_value TEXT NOT NULL,
            interest_tag TEXT NOT NULL DEFAULT 'General Updates & Discounts',
            status TEXT NOT NULL DEFAULT 'new',
            created_at TEXT NOT NULL
        )""")
        world_cols = {row[1] for row in conn.execute("PRAGMA table_info(world_of_eli_subscribers)").fetchall()}
        for col_name, col_def in (
            ("phone_number", "TEXT NOT NULL DEFAULT ''"),
            ("email_address", "TEXT NOT NULL DEFAULT ''"),
            ("offer_code", "TEXT NOT NULL DEFAULT ''"),
            ("offer_title", "TEXT NOT NULL DEFAULT ''"),
        ):
            if col_name not in world_cols:
                conn.execute(f"ALTER TABLE world_of_eli_subscribers ADD COLUMN {col_name} {col_def}")
        conn.execute("""UPDATE world_of_eli_subscribers
                        SET email_address = contact_value
                        WHERE TRIM(email_address) = '' AND contact_value LIKE '%@%'""")
        conn.execute("""UPDATE world_of_eli_subscribers
                        SET phone_number = contact_value
                        WHERE TRIM(phone_number) = '' AND contact_value NOT LIKE '%@%' AND TRIM(contact_value) != ''""")
        conn.execute("""CREATE TABLE IF NOT EXISTS course_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            target_type TEXT NOT NULL DEFAULT 'general',
            target_id INTEGER NOT NULL DEFAULT 0,
            course_label TEXT NOT NULL DEFAULT 'ELI Institute',
            student_name TEXT NOT NULL,
            rating INTEGER NOT NULL CHECK(rating >= 1 AND rating <= 5),
            comment TEXT NOT NULL,
            approved INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL
        )""")
        review_columns = {row[1] for row in conn.execute("PRAGMA table_info(course_reviews)").fetchall()}
        if "approved" not in review_columns:
            conn.execute("ALTER TABLE course_reviews ADD COLUMN approved INTEGER NOT NULL DEFAULT 1")
        if "display_order" not in review_columns:
            conn.execute("ALTER TABLE course_reviews ADD COLUMN display_order INTEGER NOT NULL DEFAULT 0")
            existing_revs = conn.execute("SELECT id FROM course_reviews ORDER BY id DESC").fetchall()
            for idx_pos, r_row in enumerate(existing_revs, start=1):
                conn.execute("UPDATE course_reviews SET display_order=? WHERE id=?", (idx_pos, r_row["id"]))
        conn.execute("INSERT OR IGNORE INTO app_metadata (key, value) VALUES ('homepage_reviews_limit', '3')")
        conn.execute("""CREATE TABLE IF NOT EXISTS anti_bot_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            remote_addr TEXT NOT NULL,
            action_key TEXT NOT NULL,
            attempted_at TEXT NOT NULL
        )""")
        conn.execute("""CREATE INDEX IF NOT EXISTS idx_anti_bot_addr_time
            ON anti_bot_attempts(remote_addr, action_key, attempted_at)""")
        reviews_seeded = conn.execute(
            "SELECT value FROM app_metadata WHERE key = 'default_reviews_seeded'"
        ).fetchone()
        if not reviews_seeded:
            existing_reviews_count = conn.execute("SELECT COUNT(*) FROM course_reviews").fetchone()[0]
            if existing_reviews_count == 0:
                now_seed = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                default_reviews = [
                    ("category", 1, "Courses for Adults", "Amine B.", 5, "The speaking sessions at ELI Biskra completely changed my confidence in English interviews. Highly recommended!", 1, now_seed),
                    ("category", 2, "Courses for Teens", "Lina M.", 5, "Interactive lessons, supportive teachers, and a great atmosphere. The placement test put me in the exact right level.", 1, now_seed),
                    ("category", 3, "Courses for Kids", "Yasmine K.", 5, "My son loves his Saturday English group at ELI Institute! He learned phonics and speaking so quickly.", 1, now_seed),
                ]
                conn.executemany(
                    """INSERT INTO course_reviews
                       (target_type, target_id, course_label, student_name, rating, comment, approved, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    default_reviews,
                )
            conn.execute("INSERT OR REPLACE INTO app_metadata (key, value) VALUES ('default_reviews_seeded', '1')")
        conn.execute("UPDATE course_schedules SET capacity=1, min_students=1 WHERE LOWER(TRIM(schedule_kind))='individual'")
        conn.execute("UPDATE course_schedules SET meeting_url='' WHERE TRIM(meeting_url) IN ('https://meet.google.com/', 'https://meet.google.com', 'http://meet.google.com/', 'http://meet.google.com')")
        conn.execute("UPDATE course_schedules SET meeting_url='' WHERE LOWER(TRIM(course_type)) != 'live'")
        if "contact_email" not in student_columns:
            conn.execute("ALTER TABLE student_accounts ADD COLUMN contact_email TEXT NOT NULL DEFAULT ''")
        if "contact_email" not in online_reg_columns:
            conn.execute("ALTER TABLE online_course_registrations ADD COLUMN contact_email TEXT NOT NULL DEFAULT ''")
        conn.execute("""CREATE TABLE IF NOT EXISTS student_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_id INTEGER NOT NULL DEFAULT 0,
            online_reg_id INTEGER NOT NULL DEFAULT 0,
            student_account_id INTEGER,
            sender_role TEXT NOT NULL,
            sender_name TEXT NOT NULL,
            message_text TEXT NOT NULL,
            is_read_by_admin INTEGER NOT NULL DEFAULT 0,
            is_read_by_student INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS email_settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            smtp_host TEXT NOT NULL DEFAULT 'smtp.gmail.com',
            smtp_port INTEGER NOT NULL DEFAULT 587,
            smtp_user TEXT NOT NULL DEFAULT '',
            smtp_password TEXT NOT NULL DEFAULT '',
            sender_name TEXT NOT NULL DEFAULT 'ELI Institute Biskra',
            sender_email TEXT NOT NULL DEFAULT '',
            enabled INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL DEFAULT ''
        )""")
        conn.execute("""INSERT OR IGNORE INTO email_settings
            (id, smtp_host, smtp_port, smtp_user, smtp_password, sender_name, sender_email, enabled, updated_at)
            VALUES (1, 'smtp.gmail.com', 587, '', '', 'ELI Institute Biskra', '', 0, CURRENT_TIMESTAMP)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS contact_settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            hero_badge TEXT NOT NULL DEFAULT 'ELI INSTITUTE BISKRA · GET IN TOUCH',
            hero_title TEXT NOT NULL DEFAULT 'Let’s Talk About Your English Goals.',
            hero_subtitle TEXT NOT NULL DEFAULT 'Whether you want to book a placement test, ask about class schedules, or visit our campus in Biskra, our friendly team is ready to guide you step by step.',
            address_line1 TEXT NOT NULL DEFAULT 'Above Royal Furniture – 2nd Floor',
            address_line2 TEXT NOT NULL DEFAULT 'Air Algérie Lines – Dhalaa Street',
            city_country TEXT NOT NULL DEFAULT 'Biskra, Algeria',
            maps_url TEXT NOT NULL DEFAULT 'https://www.google.com/maps/search/?api=1&query=Elibiskra',
            phone1 TEXT NOT NULL DEFAULT '06 59 72 08 21',
            phone2 TEXT NOT NULL DEFAULT '05 55 07 55 30',
            contact_email TEXT NOT NULL DEFAULT 'contact@elibiskra.dz',
            instagram_handle TEXT NOT NULL DEFAULT '@elibiskra',
            instagram_url TEXT NOT NULL DEFAULT 'https://www.instagram.com/elibiskra/',
            facebook_url TEXT NOT NULL DEFAULT '',
            whatsapp_number TEXT NOT NULL DEFAULT '0659720821',
            hours_days TEXT NOT NULL DEFAULT 'Saturday – Thursday:',
            hours_time TEXT NOT NULL DEFAULT '9:00 AM – 8:00 PM',
            hours_note TEXT NOT NULL DEFAULT 'In-person registration & level guidance',
            poster_badge TEXT NOT NULL DEFAULT 'ELI INSTITUTE · ENGLISH BEYOND IMAGINATION',
            poster_image TEXT NOT NULL DEFAULT 'eli-poster.png',
            map_card_title TEXT NOT NULL DEFAULT 'ELI Institute (Elibiskra)',
            map_card_status TEXT NOT NULL DEFAULT 'Open in Biskra',
            updated_at TEXT NOT NULL DEFAULT ''
        )""")
        conn.execute("""INSERT OR IGNORE INTO contact_settings (id, updated_at) VALUES (1, CURRENT_TIMESTAMP)""")
        contact_cols = {row[1] for row in conn.execute("PRAGMA table_info(contact_settings)").fetchall()}
        if "facebook_handle" not in contact_cols:
            conn.execute("ALTER TABLE contact_settings ADD COLUMN facebook_handle TEXT NOT NULL DEFAULT 'ELI Institute Biskra'")
        if "facebook_url" not in contact_cols:
            conn.execute("ALTER TABLE contact_settings ADD COLUMN facebook_url TEXT NOT NULL DEFAULT 'https://www.facebook.com/elibiskra'")
        conn.execute("UPDATE contact_settings SET facebook_handle = 'ELI Institute Biskra' WHERE TRIM(COALESCE(facebook_handle, '')) = ''")
        conn.execute("UPDATE contact_settings SET facebook_url = 'https://www.facebook.com/elibiskra' WHERE TRIM(COALESCE(facebook_url, '')) = ''")

        conn.execute("""CREATE TABLE IF NOT EXISTS contact_faqs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            position INTEGER NOT NULL DEFAULT 0,
            active INTEGER NOT NULL DEFAULT 1
        )""")
        faq_count = conn.execute("SELECT COUNT(*) FROM contact_faqs").fetchone()[0]
        if faq_count == 0:
            default_faqs = [
                ("How do I know which English level (A0 to C1) is right for me?", "You can take our online Placement Test directly on the website to receive an instant level recommendation, or start from the very beginning at Level A0 if you are a complete beginner.", 1, 1),
                ("What is the difference between Online, Live, and In-Class courses?", "In-Class courses take place face-to-face at our Biskra institute. Live courses are interactive real-time sessions with a teacher online. Online courses let you study video chapters and lessons at your own pace anytime.", 2, 1),
                ("How can I pay for my course registration?", "You can pay in person at ELI Institute reception in Biskra, or select Edahabia Card / CIB Card when registering online. Once our administration confirms your payment, your course access is unlocked automatically.", 3, 1),
                ("Do you offer both Group and Individual (1-to-1) lessons?", "Yes! Both In-Class and Live courses allow you to choose between interactive Group classes or personalized Individual 1-to-1 schedules tailored to your availability.", 4, 1),
            ]
            conn.executemany(
                "INSERT INTO contact_faqs (question, answer, position, active) VALUES (?, ?, ?, ?)",
                default_faqs,
            )

        conn.execute("""CREATE TABLE IF NOT EXISTS contact_inquiries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL DEFAULT '',
            program TEXT NOT NULL DEFAULT 'Adults',
            study_format TEXT NOT NULL DEFAULT 'In-Class',
            message TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'new',
            created_at TEXT NOT NULL
        )""")

        conn.execute("""CREATE TABLE IF NOT EXISTS events_page_settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            hero_pill TEXT NOT NULL DEFAULT 'ELI INSTITUTE · COMMUNITY & UPDATES',
            hero_title TEXT NOT NULL DEFAULT 'News, Workshops & Institute Events',
            hero_subtitle TEXT NOT NULL DEFAULT 'Stay connected with our latest course launches, speaking clubs, cultural workshops, and student celebrations at ELI Institute Biskra.',
            badge_1 TEXT NOT NULL DEFAULT '🎓 Academic Announcements',
            badge_2 TEXT NOT NULL DEFAULT '🗣️ Speaking Clubs & Workshops',
            badge_3 TEXT NOT NULL DEFAULT '🏆 Student Milestones',
            show_filter_tabs INTEGER NOT NULL DEFAULT 1,
            show_search_bar INTEGER NOT NULL DEFAULT 1,
            show_instagram_banner INTEGER NOT NULL DEFAULT 1,
            banner_kicker TEXT NOT NULL DEFAULT 'NEVER MISS A MOMENT',
            banner_title TEXT NOT NULL DEFAULT 'Follow ELI Institute on Instagram',
            banner_subtitle TEXT NOT NULL DEFAULT 'See daily classroom highlights, student stories, reels, and instant event reminders on our official page.',
            banner_cta_text TEXT NOT NULL DEFAULT 'Follow @elibiskra ↗',
            banner_cta_url TEXT NOT NULL DEFAULT 'https://www.instagram.com/elibiskra/'
        )""")
        conn.execute("INSERT OR IGNORE INTO events_page_settings (id) VALUES (1)")

        conn.execute("""CREATE TABLE IF NOT EXISTS site_pages_settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            hero_kicker TEXT NOT NULL DEFAULT 'Your English Journey Starts Here',
            hero_title TEXT NOT NULL DEFAULT 'Welcome to ELI Institute.',
            hero_subtitle TEXT NOT NULL DEFAULT 'Build your confidence, improve your communication, and find the English course that fits your goals.',
            hero_cta_text TEXT NOT NULL DEFAULT 'Register Now →',
            hero_image TEXT NOT NULL DEFAULT 'big-ben.jpg',
            about_kicker TEXT NOT NULL DEFAULT 'Learn · Grow · Belong',
            about_title TEXT NOT NULL DEFAULT 'About ELI Institute',
            about_subtitle TEXT NOT NULL DEFAULT 'ELI Institute supports learners as they build English skills and confidence. Our placement test helps students identify a suitable starting point for their learning journey.',
            about_section_title TEXT NOT NULL DEFAULT 'Four skills. One learning journey.',
            about_section_text TEXT NOT NULL DEFAULT 'At ELI Institute, learners build confidence and develop their English step by step through reading, writing, listening, and speaking practice.',
            footer_offer_badge TEXT NOT NULL DEFAULT '✦ EXCLUSIVE ELI OFFERS & INSTANT VOUCHER',
            footer_offer_title TEXT NOT NULL DEFAULT 'Get Your Special ELI Course Offer',
            footer_offer_subtitle TEXT NOT NULL DEFAULT 'Select your program below and enter your phone or email to receive your Instant Discount Voucher automatically.',
            footer_brand_tagline TEXT NOT NULL DEFAULT 'English Beyond Imagination',
            footer_brand_bio TEXT NOT NULL DEFAULT 'At ELI Institute, each course is designed with passion and expertise to help Kids, Teens, and Adults speak English with confidence.',
            footer_copyright TEXT NOT NULL DEFAULT '© 2026 ELI Institute (Elibiskra) · All rights reserved.',
            updated_at TEXT NOT NULL DEFAULT ''
        )""")
        conn.execute("""INSERT OR IGNORE INTO site_pages_settings (id, updated_at) VALUES (1, CURRENT_TIMESTAMP)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS legal_pages_settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            hero_badge TEXT NOT NULL DEFAULT '⚖️ ALGERIAN LAW 18-05 & 18-07 COMPLIANT',
            hero_title TEXT NOT NULL DEFAULT 'Terms of Service & Privacy Policy',
            hero_subtitle TEXT NOT NULL DEFAULT 'شروط الاستخدام وسياسة الخصوصية — ELI Institute Biskra (English Language Institute)',
            en_terms_heading TEXT NOT NULL DEFAULT '📜 1. Terms of Service & General Conditions (Law n° 18-05)',
            en_terms_body TEXT NOT NULL DEFAULT '',
            en_privacy_heading TEXT NOT NULL DEFAULT '🔒 2. Privacy Policy & Personal Data Protection (Law n° 18-07)',
            en_privacy_body TEXT NOT NULL DEFAULT '',
            ar_terms_heading TEXT NOT NULL DEFAULT '📜 1. شروط الاستخدام والأحكام العامة (طبقاً للقانون الجزائري رقم 18-05)',
            ar_terms_body TEXT NOT NULL DEFAULT '',
            ar_privacy_heading TEXT NOT NULL DEFAULT '🔒 2. سياسة الخصوصية وحماية البيانات الشخصية (طبقاً للقانون الجزائري رقم 18-07)',
            ar_privacy_body TEXT NOT NULL DEFAULT '',
            updated_at TEXT NOT NULL DEFAULT ''
        )""")
        conn.execute("""INSERT OR IGNORE INTO legal_pages_settings (
            id, en_terms_body, en_privacy_body, ar_terms_body, ar_privacy_body, updated_at
        ) VALUES (1, ?, ?, ?, ?, CURRENT_TIMESTAMP)""", (
            "1.1 Scope of Educational Services\nELI Institute provides English language training programs for Kids (5–9 years), Teens (10–14 years), and Adults (15+ years) across CEFR levels A0 to C1 in three formats: In-Class (at our Biskra campus), Live Interactive Online (via Google Meet), and Self-Paced Online Courses, as well as an interactive English Placement Test.\n\n1.2 Registration, Tuition Pricing & Online Payments (Chargily Pay / CIB / Edahabia)\n• All course prices are transparently displayed in Algerian Dinars (DZD) prior to confirmation (with international currency equivalents shown for guidance where applicable).\n• Students may pay in person at ELI Institute reception in Biskra or online via our authorized Algerian payment gateway partner Chargily Pay (supporting Edahabia, CIB, and bank cards).\n• For Online and Live courses paid electronically, course access is unlocked automatically when payment confirmation. For in-person cash reservations, seats are confirmed once payment is finalized at reception.\n\n1.3 Cancellation, Rescheduling & Refund Policy\n• Students may request a group/schedule transfer before the start of their cohort subject to seat availability.\n• Tuition refunds are granted if a scheduled group is cancelled by ELI Institute or if a formal withdrawal request is submitted at least 48 hours before the first session begins (or before accessing paid digital video lessons for self-paced online courses).\n\n1.4 Intellectual Property\nAll placement test questions, audio recordings, video lessons, course materials, and certificates issued by ELI Institute are protected intellectual property and may not be copied, resold, or redistributed without written authorization.",
            "In accordance with Algerian Law n° 18-07 of June 10, 2018 relating to the protection of individuals in the processing of personal data, ELI Institute is committed to safeguarding the privacy and security of all students and visitors.\n\n• Data Collected: Full name, phone number, email address, date of birth, city/address, placement test answers/level, enrollment records, and payment transaction status.\n• Purpose of Processing: Data is used strictly to evaluate your English level, manage course and group enrollments, deliver live Google Meet links and certificates, send academic notifications, and process tuition payments securely.\n• Data Security & Payment Confidentiality: ELI Institute never stores your CIB, Edahabia, or credit card numbers on its servers. All card transactions are processed directly on Chargily Pay’s encrypted payment page.\n• Your Rights (Access, Rectification & Deletion): Every student may view and update their profile directly from their Student Account or request rectification/deletion of their personal data by contacting ELI Administration.",
            "1.1 نطاق الخدمات التعليمية\nيقدم معهد ELI برامج تكوين في اللغة الإنجليزية للأطفال (5–9 سنوات)، والمراهقين (10–14 سنة)، والكبار (15 سنة فما فوق) عبر المستويات من A0 إلى C1 بثلاثة أنماط: الدراسة الحضورية بمقر المعهد في بسكرة، الحصص المباشرة أونلاين عبر Google Meet، والدورات الأونلاين المسجلة، بالإضافة إلى اختبار تحديد المستوى.\n\n1.2 التسجيل، الأسعار والدفع الإلكتروني (Chargily Pay / البطاقة الذهبية / CIB)\n• تُعرض جميع أسعار الدورات بوضوح وشفافية بـ الدينار الجزائري (DZD) قبل تأكيد التسجيل.\n• يمكن للطالب الدفع نقداً في مقر استقبال معهد ELI ببسكرة أو الدفع الإلكتروني عبر بوابة الدفع الجزائرية المعتمدة Chargily Pay (باستخدام البطاقة الذهبية أو بطاقة CIB أو البطاقات البنكية).\n• بالنسبة للدورات الأونلاين والمباشرة المدفوعة إلكترونياً، يتم تفعيل الوصول للدورة تلقائياً فور تأكيد عملية الدفع.\n\n1.3 سياسة الإلغاء وتغيير الفوج والاسترجاع\n• يمكن للطالب طلب تغيير الفوج أو التوقيت قبل انطلاق الدراسة حسب توفر المقاعد الشاغرة.\n• يحق للطالب استرجاع رسوم التسجيل في حال إلغاء الفوج من طرف المعهد، أو عند تقديم طلب انسحاب رسمي قبل 48 ساعة على الأقل من موعد الحصة الأولى (أو قبل فتح ومشاهدة دروس الفيديو المدفوعة في الدورات الأونلاين).\n\n1.4 حقوق الملكية الفكرية\nجميع أسئلة اختبار تحديد المستوى، التسجيلات الصوتية، دروس الفيديو، المحتوى التعليمي، والشهادات الصادرة عن معهد ELI محمية بموجب حقوق الملكية الفكرية ولا يجوز نسخها أو إعادة بيعها أو نشرها دون إذن كتابي مسبق.",
            "امتثالاً لأحكام القانون الجزائري رقم 18-07 المؤرخ في 10 يونيو 2018 المتعلق بحماية الأشخاص الطبيعيين في مجال معالجة المعطيات ذات الطابع الشخصي، يلتزم معهد ELI بحماية خصوصية وسرية بيانات جميع الطلاب والزوار.\n\n• البيانات التي يتم جمعها: الاسم الكامل، رقم الهاتف، البريد الإلكتروني، تاريخ الميلاد، العنوان، إجابات ونتيجة اختبار تحديد المستوى، سجل التسجيل في الدورات، وحالة الدفع.\n• الغرض من معالجة البيانات: تُستخدم البيانات حصرياً لتحديد مستواك اللغوي، تنظيم التسجيل في الأفواج والدورات، إرسال روابط الحصص المباشرة والشهادات، التواصل الإداري، وتأكيد عمليات الدفع.\n• أمان الدفع وسرية البطاقات البنكية: لا يقوم موقع معهد ELI بتخزين أي أرقام أو بيانات سرية لبطاقتك الذهبية أو CIB على خوادمه؛ حيث تتم جميع عمليات الدفع الإلكتروني عبر بوابة Chargily Pay المشفرة والمؤمنة بالكامل.\n• حقوق الطالب (الاطلاع، التصحيح والحذف): يحق لكل طالب الاطلاع على بياناته وتعديلها في أي وقت من خلال حسابه الشخصي في الموقع، أو طلب تصحيحها أو حذفها بالتواصل مع إدارة المعهد."
        ))

        site_pages_cols = {row[1] for row in conn.execute("PRAGMA table_info(site_pages_settings)").fetchall()}
        for col_name, col_def in (
            ("show_legal_id_box", "INTEGER NOT NULL DEFAULT 1"),
                ("show_legal_en", "INTEGER NOT NULL DEFAULT 1"),
                ("show_legal_ar", "INTEGER NOT NULL DEFAULT 1"),
                ("en_id_institution", "TEXT NOT NULL DEFAULT ''"),
                ("en_id_address", "TEXT NOT NULL DEFAULT ''"),
                ("en_id_phones", "TEXT NOT NULL DEFAULT ''"),
                ("en_id_email", "TEXT NOT NULL DEFAULT ''"),
                ("ar_id_institution", "TEXT NOT NULL DEFAULT ''"),
                ("ar_id_address", "TEXT NOT NULL DEFAULT ''"),
                ("ar_id_phones", "TEXT NOT NULL DEFAULT ''"),
                ("ar_id_email", "TEXT NOT NULL DEFAULT ''"),
                ("show_footer_offers", "INTEGER NOT NULL DEFAULT 1"),
            ("show_footer_columns", "INTEGER NOT NULL DEFAULT 1"),
            ("show_footer_socials", "INTEGER NOT NULL DEFAULT 1"),
        ):
            if col_name not in site_pages_cols:
                conn.execute(f"ALTER TABLE site_pages_settings ADD COLUMN {col_name} {col_def}")
        conn.execute("""CREATE TABLE IF NOT EXISTS notification_templates (
            event_key TEXT PRIMARY KEY,
            event_title TEXT NOT NULL,
            event_description TEXT NOT NULL DEFAULT '',
            send_email INTEGER NOT NULL DEFAULT 1,
            send_chat INTEGER NOT NULL DEFAULT 1,
            email_subject TEXT NOT NULL DEFAULT '',
            email_body TEXT NOT NULL DEFAULT '',
            chat_message TEXT NOT NULL DEFAULT '',
            updated_at TEXT NOT NULL DEFAULT ''
        )""")
        default_notif_templates = [
            (
                "schedule_registration",
                "1. Schedule Registration Confirmation (In-Class / Live)",
                "Sent automatically when a student registers for an In-Class or Live group/schedule.",
                1,
                1,
                "ELI Institute Registration Confirmed — {course_name}",
                "Welcome to ELI Institute, {student_name}!\n\nYour registration for {course_name} (Level {level}) has been received.\n• Format: {format}\n• Days & Time: {days} · {time}\n• Start Date: {start_date}\n\nOnce your payment is confirmed by ELI Administration, your course access and Google Meet live link (for Live courses) will be sent to this email and unlocked inside your Student Account.",
                "Welcome {student_name}! Thank you for registering for '{course_name}'. Once your payment is confirmed, your course registration will be unlocked.",
            ),
            (
                "online_registration",
                "2. Online Course Registration Confirmation",
                "Sent automatically when a student registers for a Self-Paced Online Course.",
                1,
                1,
                "ELI Institute Online Course Registration — {course_name}",
                "Welcome to ELI Institute, {student_name}!\n\nYour registration for the online course {course_name} (Level {level}) has been received.\nOnce your payment is confirmed by ELI Administration, all video chapters and lessons will be unlocked automatically in your Student Account.",
                "Welcome {student_name}! Thank you for registering for '{course_name}'. Once your payment is confirmed, all course video lessons will unlock automatically. Feel free to message us here anytime!",
            ),
            (
                "payment_approved_online",
                "3. Payment Approved & Online Course Unlocked",
                "Sent when Admin marks an Online Course registration as Paid (Approved).",
                1,
                1,
                "Course Unlocked — {course_name} | ELI Institute",
                "Hello {student_name},\n\nYour payment for {course_name} has been confirmed by ELI Administration!\nLog in to your Student Account anytime on the ELI website ({login_url}) to watch your video chapters and lessons.",
                "🔓 Your payment for '{course_name}' has been confirmed! All video chapters and lessons are now unlocked.",
            ),
            (
                "payment_approved_schedule",
                "4. Payment Approved & Group Schedule Unlocked",
                "Sent when Admin marks an In-Class or Live Group registration as Paid (Approved).",
                1,
                1,
                "Course Unlocked — {course_name} | ELI Institute",
                "Hello {student_name},\n\nYour payment for {course_name} ({days} · {time}) has been confirmed by ELI Administration and your registration is now unlocked!",
                "🔓 Payment confirmed for '{course_name}'! Your course access is now unlocked.",
            ),
            (
                "meet_link_ready",
                "5. Live Google Meet Link Ready / Updated",
                "Sent when Admin adds or updates the Google Meet link for a Live group or student.",
                1,
                1,
                "Google Meet Link Ready — {course_name} | ELI Institute",
                "Hello {student_name},\n\nYour Google Meet live class link for {course_name} ({days} · {time}) is now ready:\n{meet_url}\n\nYou can also find this link and chat with us anytime inside your Student Account on the ELI website.",
                "🎥 Google Meet Link Ready! Your live class link for '{course_name}' is now available: {meet_url}",
            ),
            (
                "waitlist_seat_opened",
                "6. Waiting List — Seat Available Notification (Complete Registration Online)",
                "Sent when Admin clicks 'Send Seat Available Email' for a student on the Waiting List.",
                1,
                0,
                "🎉 Seat Available Now in {group_name} — Complete Your Registration Online | ELI Institute",
                "Great News, {student_name}! A Seat Has Opened for You!\n\nA spot has just become available in the group you joined the Waiting List for at ELI Institute:\n👥 {group_name} (Level {level} · {days} · {time})\n\n✅ Since you originally applied through our website, please complete your registration directly online now using the link below to secure your seat before the group fills up again (as soon as you submit your registration on the website, you will receive your official Registration Confirmation Email):\n👉 Complete Your Registration Online: {direct_url}\n\n📍 Or, if you prefer, you can also visit ELI Institute Biskra in person:\n• Address: {institute_address}\n• Phone: {institute_phones}\n• Google Maps: {maps_url}",
                "🎉 Great news {student_name}! A seat opened in {group_name}. Complete your registration online at: {direct_url}",
            ),
            (
                "manual_student_registration",
                "7. Manual Reception Student Registration (With Email)",
                "Sent when Admin manually registers a walk-in student with an email address.",
                1,
                1,
                "Welcome to ELI Institute — Registration Confirmed ({course_name})",
                "Welcome to ELI Institute, {student_name}!\n\nYou have been officially registered at ELI Institute in: {course_name}.\n\nYour Student Portal Login Credentials:\n• Website Link: {site_url}\n• Login Page: {login_url}\n• Username: {username}\n• Password: {password}",
                "Welcome {student_name}! You have been registered in {course_name} by ELI Administration.",
            ),
            (
                "voucher_offer_claimed",
                "8. Instant Discount Voucher Claimed (Footer Offer)",
                "Sent when a visitor claims a discount voucher code from the footer offer box.",
                1,
                0,
                "Your ELI Institute Offer Voucher ({voucher_code}) 🎁",
                "Hello {student_name}! Here is Your ELI Offer Voucher 🎁\n\nPresent this voucher code at ELI Institute Biskra reception or when registering online:\nVoucher Code: {voucher_code}\nOffer: {offer_title}\n\nELI Institute Biskra · Above Royal Furniture – 2nd Floor, Dhalaa Street · 06 59 72 08 21",
                "",
            ),
            (
                "teacher_welcome_registration",
                "9. Teacher Welcome & Account Registration (Self-Registered or Added by Admin)",
                "Sent automatically when a teacher registers for the first time on /teacher or is added manually by Admin (if an email address is provided).",
                1,
                1,
                "Welcome to ELI Institute — Your Instructor Workspace is Ready! 👨‍🏫",
                "Welcome to the ELI Institute Academic Team, {teacher_name}!\n\nYour official ELI Instructor Account has been created.\n• Categories & Groups Taught: {course_name}\n\nYour Teacher Workspace & Login Details:\n• Website Link: {site_url}\n• Teacher Portal Login: {login_url}\n• Public Student Hub & QR Page: {hub_url}\n• Username: {username}\n• Password: {password}\n\nYou can sign in anytime to manage your groups, share your Telegram & QR code with students, and chat directly with ELI Administration.",
                "Welcome to ELI Institute, {teacher_name}! Your ELI Instructor account is ready for {course_name}. You can message ELI Administration directly here anytime.",
            ),
        ]
        for ev_k, ev_t, ev_d, s_em, s_ch, em_sub, em_b, ch_m in default_notif_templates:
            conn.execute(
                """INSERT OR IGNORE INTO notification_templates
                   (event_key, event_title, event_description, send_email, send_chat, email_subject, email_body, chat_message, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)""",
                (ev_k, ev_t, ev_d, s_em, s_ch, em_sub, em_b, ch_m),
            )

        conn.execute("""CREATE TABLE IF NOT EXISTS custom_email_campaigns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            trigger_type TEXT NOT NULL DEFAULT 'immediate',
            trigger_event TEXT NOT NULL DEFAULT '',
            scheduled_at TEXT NOT NULL DEFAULT '',
            target_audience TEXT NOT NULL DEFAULT 'all_students',
            target_category TEXT NOT NULL DEFAULT 'all',
            target_format TEXT NOT NULL DEFAULT 'all',
            target_level TEXT NOT NULL DEFAULT 'all',
            target_group TEXT NOT NULL DEFAULT 'all',
            custom_recipient_email TEXT NOT NULL DEFAULT '',
            email_theme TEXT NOT NULL DEFAULT 'celebration',
            email_subject TEXT NOT NULL,
            email_body TEXT NOT NULL,
            send_chat INTEGER NOT NULL DEFAULT 0,
            chat_message TEXT NOT NULL DEFAULT '',
            active INTEGER NOT NULL DEFAULT 1,
            status TEXT NOT NULL DEFAULT 'pending',
            sent_count INTEGER NOT NULL DEFAULT 0,
            last_sent_at TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL
        )""")

        conn.execute("""CREATE TABLE IF NOT EXISTS teacher_portal_settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            show_teacher_button INTEGER NOT NULL DEFAULT 1,
            allow_teacher_registration INTEGER NOT NULL DEFAULT 1,
            default_perm_view_groups INTEGER NOT NULL DEFAULT 1,
            default_perm_view_students INTEGER NOT NULL DEFAULT 1,
            default_perm_manage_meet INTEGER NOT NULL DEFAULT 1,
            default_perm_chat_students INTEGER NOT NULL DEFAULT 1,
            default_perm_manage_lessons INTEGER NOT NULL DEFAULT 0,
            default_perm_view_tests INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL DEFAULT ''
        )""")
        conn.execute("""INSERT OR IGNORE INTO teacher_portal_settings (id, updated_at) VALUES (1, CURRENT_TIMESTAMP)""")
        tp_cols = {row[1] for row in conn.execute("PRAGMA table_info(teacher_portal_settings)").fetchall()}
        if "teacher_button_text" not in tp_cols:
            conn.execute("ALTER TABLE teacher_portal_settings ADD COLUMN teacher_button_text TEXT NOT NULL DEFAULT 'Teacher'")

        conn.execute("""CREATE TABLE IF NOT EXISTS teacher_accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT NOT NULL COLLATE NOCASE UNIQUE,
            email TEXT NOT NULL DEFAULT '',
            phone TEXT NOT NULL DEFAULT '',
            specialization TEXT NOT NULL DEFAULT 'English Instructor',
            password_hash TEXT NOT NULL,
            active INTEGER NOT NULL DEFAULT 1,
            perm_view_groups INTEGER NOT NULL DEFAULT 1,
            perm_view_students INTEGER NOT NULL DEFAULT 1,
            perm_manage_meet INTEGER NOT NULL DEFAULT 1,
            perm_chat_students INTEGER NOT NULL DEFAULT 1,
            perm_manage_lessons INTEGER NOT NULL DEFAULT 0,
            perm_view_tests INTEGER NOT NULL DEFAULT 0,
            custom_permissions_note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL
        )""")
        teacher_cols = {row[1] for row in conn.execute("PRAGMA table_info(teacher_accounts)").fetchall()}
        teacher_additions = {
            "categories_taught": "TEXT NOT NULL DEFAULT 'Adults'",
            "groups_taught": "TEXT NOT NULL DEFAULT 'Group 01'",
            "levels_taught": "TEXT NOT NULL DEFAULT 'A0, A1, A2, B1, B2, C1'",
            "telegram_handle": "TEXT NOT NULL DEFAULT ''",
            "telegram_group_url": "TEXT NOT NULL DEFAULT ''",
            "telegram_qr_image": "TEXT NOT NULL DEFAULT ''",
            "bio": "TEXT NOT NULL DEFAULT ''",
            "announcement_text": "TEXT NOT NULL DEFAULT ''",
            "resource_links": "TEXT NOT NULL DEFAULT ''",
            "avatar_image": "TEXT NOT NULL DEFAULT ''",
        }
        for col_n, col_d in teacher_additions.items():
            if col_n not in teacher_cols:
                conn.execute(f"ALTER TABLE teacher_accounts ADD COLUMN {col_n} {col_d}")

        conn.execute("""CREATE TABLE IF NOT EXISTS teacher_admin_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            teacher_id INTEGER NOT NULL,
            sender_role TEXT NOT NULL,
            sender_name TEXT NOT NULL,
            message_text TEXT NOT NULL,
            is_read_by_admin INTEGER NOT NULL DEFAULT 0,
            is_read_by_teacher INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY(teacher_id) REFERENCES teacher_accounts(id) ON DELETE CASCADE
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS email_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipient_email TEXT NOT NULL,
            subject TEXT NOT NULL,
            body_preview TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'queued',
            created_at TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS chargily_settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            enabled INTEGER NOT NULL DEFAULT 0,
            mode TEXT NOT NULL DEFAULT 'test',
            public_key TEXT NOT NULL DEFAULT '',
            secret_key TEXT NOT NULL DEFAULT '',
            default_inclass_price INTEGER NOT NULL DEFAULT 6000,
            default_inclass_original_price INTEGER NOT NULL DEFAULT 0,
            default_inclass_monthly_price INTEGER NOT NULL DEFAULT 3000,
            inclass_hours_text TEXT NOT NULL DEFAULT '40 Hours · 2.5 Months',
            inclass_price_note TEXT NOT NULL DEFAULT 'Group Course',
            default_inclass_vip_price INTEGER NOT NULL DEFAULT 12000,
            default_inclass_vip_original_price INTEGER NOT NULL DEFAULT 0,
            default_inclass_vip_monthly_price INTEGER NOT NULL DEFAULT 0,
            inclass_vip_session_price INTEGER NOT NULL DEFAULT 1500,
            inclass_vip_hours_text TEXT NOT NULL DEFAULT 'Flexible Hours (Per Session or Package)',
            inclass_vip_price_note TEXT NOT NULL DEFAULT '20% OFF for 40+ Hours Package',
            default_live_price INTEGER NOT NULL DEFAULT 6000,
            default_live_original_price INTEGER NOT NULL DEFAULT 0,
            default_live_monthly_price INTEGER NOT NULL DEFAULT 3000,
            live_hours_text TEXT NOT NULL DEFAULT '40 Hours · 2.5 Months',
            live_price_note TEXT NOT NULL DEFAULT 'Live Interactive Group',
            default_live_vip_price INTEGER NOT NULL DEFAULT 10000,
            default_live_vip_original_price INTEGER NOT NULL DEFAULT 0,
            default_live_vip_monthly_price INTEGER NOT NULL DEFAULT 0,
            live_vip_session_price INTEGER NOT NULL DEFAULT 1200,
            live_vip_hours_text TEXT NOT NULL DEFAULT 'Flexible Hours (Per Session or Package)',
            live_vip_price_note TEXT NOT NULL DEFAULT '20% OFF for 40+ Hours Package',
            default_online_price INTEGER NOT NULL DEFAULT 4500,
            default_online_original_price INTEGER NOT NULL DEFAULT 0,
            usd_rate REAL NOT NULL DEFAULT 135.0,
            eur_rate REAL NOT NULL DEFAULT 145.0,
            currency TEXT NOT NULL DEFAULT 'dzd',
            updated_at TEXT NOT NULL DEFAULT ''
        )""")
        conn.execute("INSERT OR IGNORE INTO chargily_settings (id, enabled, mode, public_key, secret_key, updated_at) VALUES (1, 1, 'test', 'test_pk_gAh7Sxl5zwiu4JXZjvr8K26LCknO1RU9U2mAFbDR', 'test_sk_7xQxzoHgwVP6cJR4KhEkqRSaBpmpKyFlqp5Bf05r', CURRENT_TIMESTAMP)")
        conn.execute("UPDATE chargily_settings SET enabled=1, mode='test', public_key='test_pk_gAh7Sxl5zwiu4JXZjvr8K26LCknO1RU9U2mAFbDR', secret_key='test_sk_7xQxzoHgwVP6cJR4KhEkqRSaBpmpKyFlqp5Bf05r' WHERE id=1 AND (TRIM(secret_key)='' OR LOWER(TRIM(public_key))='admin')")
        ch_cols = {row[1] for row in conn.execute("PRAGMA table_info(chargily_settings)").fetchall()}
        for col_n, col_d in (
            ("default_inclass_original_price", "INTEGER NOT NULL DEFAULT 0"),
            ("default_inclass_monthly_price", "INTEGER NOT NULL DEFAULT 3000"),
            ("inclass_hours_text", "TEXT NOT NULL DEFAULT '40 Hours · 2.5 Months'"),
            ("inclass_price_note", "TEXT NOT NULL DEFAULT 'Group Course'"),
            ("default_inclass_vip_price", "INTEGER NOT NULL DEFAULT 12000"),
            ("default_inclass_vip_original_price", "INTEGER NOT NULL DEFAULT 0"),
            ("default_inclass_vip_monthly_price", "INTEGER NOT NULL DEFAULT 0"),
            ("inclass_vip_session_price", "INTEGER NOT NULL DEFAULT 1500"),
            ("inclass_vip_hours_text", "TEXT NOT NULL DEFAULT 'Flexible Hours (Per Session or Package)'"),
            ("inclass_vip_price_note", "TEXT NOT NULL DEFAULT '20% OFF for 40+ Hours Package'"),
            ("default_live_original_price", "INTEGER NOT NULL DEFAULT 0"),
            ("default_live_monthly_price", "INTEGER NOT NULL DEFAULT 3000"),
            ("live_hours_text", "TEXT NOT NULL DEFAULT '40 Hours · 2.5 Months'"),
            ("live_price_note", "TEXT NOT NULL DEFAULT 'Live Interactive Group'"),
            ("default_live_vip_price", "INTEGER NOT NULL DEFAULT 10000"),
            ("default_live_vip_original_price", "INTEGER NOT NULL DEFAULT 0"),
            ("default_live_vip_monthly_price", "INTEGER NOT NULL DEFAULT 0"),
            ("live_vip_session_price", "INTEGER NOT NULL DEFAULT 1200"),
            ("live_vip_hours_text", "TEXT NOT NULL DEFAULT 'Flexible Hours (Per Session or Package)'"),
            ("live_vip_price_note", "TEXT NOT NULL DEFAULT '20% OFF for 40+ Hours Package'"),
            ("default_online_original_price", "INTEGER NOT NULL DEFAULT 0"),
            ("usd_rate", "REAL NOT NULL DEFAULT 135.0"),
            ("eur_rate", "REAL NOT NULL DEFAULT 145.0"),
            ("show_visa_payment", "INTEGER NOT NULL DEFAULT 0"),
        ):
            if col_n not in ch_cols:
                conn.execute(f"ALTER TABLE chargily_settings ADD COLUMN {col_n} {col_d}")
        conn.execute("""CREATE TABLE IF NOT EXISTS push_notification_settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            global_push_enabled INTEGER NOT NULL DEFAULT 1,
            admin_push_enabled INTEGER NOT NULL DEFAULT 1,
            student_push_enabled INTEGER NOT NULL DEFAULT 1,
            teacher_push_enabled INTEGER NOT NULL DEFAULT 1,
            play_sound INTEGER NOT NULL DEFAULT 1,
            updated_at TEXT NOT NULL DEFAULT ''
        )""")
        conn.execute("INSERT OR IGNORE INTO push_notification_settings (id, updated_at) VALUES (1, CURRENT_TIMESTAMP)")
        stu_cols_now = {row[1] for row in conn.execute("PRAGMA table_info(student_accounts)").fetchall()}
        if "push_notifications_enabled" not in stu_cols_now:
            conn.execute("ALTER TABLE student_accounts ADD COLUMN push_notifications_enabled INTEGER NOT NULL DEFAULT 1")
        tch_cols_now = {row[1] for row in conn.execute("PRAGMA table_info(teacher_accounts)").fetchall()}
        if "push_notifications_enabled" not in tch_cols_now:
            conn.execute("ALTER TABLE teacher_accounts ADD COLUMN push_notifications_enabled INTEGER NOT NULL DEFAULT 1")
        conn.execute("""CREATE TABLE IF NOT EXISTS chargily_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            checkout_id TEXT NOT NULL DEFAULT '',
            source_table TEXT NOT NULL,
            record_id INTEGER NOT NULL,
            student_name TEXT NOT NULL DEFAULT '',
            payment_method TEXT NOT NULL DEFAULT 'edahabia',
            amount_dzd INTEGER NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'pending',
            checkout_url TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL DEFAULT ''
        )""")
        conn.execute(
            """UPDATE notification_templates
               SET event_title = '6. Waiting List — Seat Available Notification (Complete Registration Online)',
                   event_description = 'Sent when Admin clicks Send Seat Available Email for a student on the Waiting List.',
                   email_subject = '🎉 Seat Available Now in {group_name} — Complete Your Registration Online | ELI Institute',
                   email_body = ?
               WHERE event_key = 'waitlist_seat_opened'
                 AND (email_body LIKE '%we have reserved your place%' OR email_body NOT LIKE '%{institute_address}%')""",
            (
                "Great News, {student_name}! A Seat Has Opened for You!\n\nA spot has just become available in the group you joined the Waiting List for at ELI Institute:\n👥 {group_name} (Level {level} · {days} · {time})\n\n✅ Since you originally applied through our website, please complete your registration directly online now using the link below to secure your seat before the group fills up again (as soon as you submit your registration on the website, you will receive your official Registration Confirmation Email):\n👉 Complete Your Registration Online: {direct_url}\n\n📍 Or, if you prefer, you can also visit ELI Institute Biskra in person:\n• Address: {institute_address}\n• Phone: {institute_phones}\n• Google Maps: {maps_url}",
            ),
        )
        conn.execute("""CREATE TABLE IF NOT EXISTS search_quick_options (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            label TEXT NOT NULL,
            search_query TEXT NOT NULL DEFAULT '',
            target_url TEXT NOT NULL DEFAULT '',
            position INTEGER NOT NULL DEFAULT 0,
            active INTEGER NOT NULL DEFAULT 1
        )""")
        sq_cnt = conn.execute("SELECT COUNT(*) FROM search_quick_options").fetchone()[0]
        if sq_cnt == 0:
            default_sq = [
                ("Adults Courses", "Adults", "", 0, 1),
                ("Kids English", "Kids", "", 1, 1),
                ("Teens", "Teens", "", 2, 1),
                ("All Courses", "Courses", "/courses", 3, 1),
                ("Placement Test", "Test", "/placement-test", 4, 1),
                ("Class Schedules", "Schedules", "/schedules", 5, 1),
            ]
            for lbl, sq, turl, pos, act in default_sq:
                conn.execute(
                    "INSERT INTO search_quick_options (label, search_query, target_url, position, active) VALUES (?, ?, ?, ?, ?)",
                    (lbl, sq, turl, pos, act),
                )

        conn.execute("""CREATE TABLE IF NOT EXISTS footer_program_options (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            badge_text TEXT NOT NULL DEFAULT 'ELI PROGRAM',
            description TEXT NOT NULL DEFAULT '',
            email_subject TEXT NOT NULL DEFAULT 'Information Regarding Your ELI Program Request',
            email_body TEXT NOT NULL DEFAULT 'Thank you for your interest in ELI Institute. Our team will contact you shortly.',
            position INTEGER NOT NULL DEFAULT 0,
            active INTEGER NOT NULL DEFAULT 1
        )""")
        cnt = conn.execute("SELECT COUNT(*) FROM footer_program_options").fetchone()[0]
        if cnt == 0:
            conn.execute(
                "INSERT INTO footer_program_options (title, badge_text, description, email_subject, email_body, position, active) VALUES (?, ?, ?, ?, ?, ?, ?)",
                ("Adults Program (15+)", "🎓 ADULTS (15+)", "Build confidence for work, study, travel, and everyday communication with ELI Institute.", "Information Regarding Your ELI Adult Program Request", "Hello {student_name},\n\nThank you for your interest in ELI Adult English Programs (A0–C1). Our team will contact you shortly at {phone} to guide you through placement and available schedules.\n\nBest regards,\nELI Institute Biskra", 0, 1)
            )
            conn.execute(
                "INSERT INTO footer_program_options (title, badge_text, description, email_subject, email_body, position, active) VALUES (?, ?, ?, ?, ?, ?, ?)",
                ("Teens Program (10–14)", "🚀 TEENS (10–14)", "Develop stronger English skills for school, speaking, and academic success at ELI Institute.", "Information Regarding Your ELI Teen Program Request", "Hello {student_name},\n\nThank you for your interest in ELI Teen English Programs (10–14 years). Our team will contact you shortly at {phone} with program details and schedule availability.\n\nBest regards,\nELI Institute Biskra", 1, 1)
            )
            conn.execute(
                "INSERT INTO footer_program_options (title, badge_text, description, email_subject, email_body, position, active) VALUES (?, ?, ?, ?, ?, ?, ?)",
                ("Kids Program (5–9)", "🌟 KIDS (5–9)", "Discover English through engaging, age-appropriate learning, phonics, and stories at ELI Institute.", "Information Regarding Your ELI Kids Program Request", "Hello {student_name},\n\nThank you for your interest in ELI Kids English Programs (5–9 years). Our team will contact you shortly at {phone} to help your child start their English learning journey.\n\nBest regards,\nELI Institute Biskra", 2, 1)
            )
            conn.commit()
        conn.commit()


    from .saas_migration import ensure_multi_tenant_schema
    with get_db() as saas_conn:
        ensure_multi_tenant_schema(saas_conn, is_pg=(saas_conn.__class__.__name__ == "_PgConnectionWrapper"))

def check_and_notify_waitlist_seat_opened(conn, schedule_id):
    """If a schedule has open seats AND has waiting students in `schedule_waiting_list`,
    create an Admin Dashboard notification alerting Admin to go to the Waiting List and send the seat-available email.
    """
    if not schedule_id:
        return
    sched = conn.execute(
        """SELECT s.*,
                  (SELECT COUNT(*) FROM course_bookings b WHERE b.schedule_id = s.id) AS booked_count,
                  (SELECT COUNT(*) FROM schedule_waiting_list w WHERE w.schedule_id = s.id AND w.status = 'waiting') AS waiting_count
           FROM course_schedules s
           WHERE s.id = ?""",
        (schedule_id,),
    ).fetchone()
    if not sched:
        return
    seats_left = int(sched["capacity"] or 1) - int(sched["booked_count"] or 0)
    waiting_cnt = int(sched["waiting_count"] or 0)
    if seats_left > 0 and waiting_cnt > 0:
        grp_num = int(sched["group_number"] or 1)
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        msg = (
            f"🟢 Seat Available in Group {grp_num:02d} ({sched['schedule_label']} · Level {sched['level']})! "
            f"{seats_left} seat{'s' if seats_left != 1 else ''} open and {waiting_cnt} student{'s' if waiting_cnt != 1 else ''} waiting on the Waiting List — "
            f"open the Waiting List below to send them the registration link email."
        )
        conn.execute(
            """INSERT INTO admin_notifications
               (message, student_name, course_type, course_name, source_table, record_id, is_read, created_at)
               VALUES (?, ?, ?, ?, 'waiting_list', ?, 0, ?)""",
            (
                msg,
                f"Group {grp_num:02d} Waiting List",
                sched["course_type"],
                sched["schedule_label"],
                schedule_id,
                now_str,
            ),
        )


def get_questions(category):
    """Return the saved question bank for a category in test-compatible format, auto-restoring defaults if any section is missing."""
    if category not in CATEGORIES:
        return []
    with get_db() as conn:
        seed_or_restore_category_questions(conn, category, force_reset=False)
        conn.commit()
        rows = conn.execute("""
            SELECT question_text, options_json, correct_index
            FROM question_bank WHERE category = ? ORDER BY position
        """, (category,)).fetchall()
    questions = [
        (row["question_text"], json.loads(row["options_json"]), row["correct_index"])
        for row in rows
    ]
    if not questions:
        questions = get_full_default_questions(category)
    # Keep Speaking as the final question, regardless of its saved database position.
    speaking = [q for q in questions if q[0].startswith("[Speaking]")]
    others = [q for q in questions if not q[0].startswith("[Speaking]")]
    return others + speaking


def get_listening_scripts(category):
    """Return the saved Listening scripts, falling back to built-in defaults."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT script_text FROM listening_script_bank WHERE category = ? ORDER BY position",
            (category,),
        ).fetchall()
    if rows:
        return [row["script_text"] for row in rows]
    return list(LISTENING_SCRIPTS.get(category, []))


def _default_question_weight(question_text):
    qt = (question_text or "").strip()
    if qt.startswith("[Listening]"):
        return 4
    if qt.startswith("[Speaking]"):
        return 4
    return 2


def get_question_points_map(category):
    """Fetch all custom question points for `category` in a single fast query."""
    res = {}
    try:
        with get_db() as conn:
            for r in conn.execute("SELECT question_text, points FROM question_points WHERE category=?", (category,)).fetchall():
                res[r["question_text"]] = max(1, min(100, int(r["points"] or 1)))
    except Exception:
        pass
    return res


def get_question_points(category, question_text):
    with get_db() as conn:
        row = conn.execute("SELECT points FROM question_points WHERE category=? AND question_text=?", (category, question_text)).fetchone()
    return max(1, min(100, int(row[0]))) if row else _default_question_weight(question_text)

def get_speaking_settings(category):
    with get_db() as conn:
        sp_cols = {r[1] for r in conn.execute("PRAGMA table_info(speaking_settings)").fetchall()}
        if "points" not in sp_cols:
            conn.execute("ALTER TABLE speaking_settings ADD COLUMN points INTEGER NOT NULL DEFAULT 4")
            conn.commit()
        row = conn.execute("SELECT topic, keywords_json, required_count, COALESCE(points, 1) AS points FROM speaking_settings WHERE category=?", (category,)).fetchone()
    if not row:
        return {"topic": SPEAKING_PROMPTS.get(category, "Talk about a subject you know well."), "keywords": sorted(SPEAKING_KEYWORDS.get(category, set())), "required_count": 3, "points": 4}
    try: keywords = json.loads(row["keywords_json"])
    except Exception: keywords = []
    pts = max(1, min(100, int(row["points"] or 4)))
    return {"topic": row["topic"], "keywords": keywords, "required_count": int(row["required_count"]), "points": pts}


def get_category_total_max_points(category):
    all_bank_qs = get_questions(category) or get_full_default_questions(category)
    pts_map = get_question_points_map(category)
    reading_qs = [q for q in all_bank_qs if q[0].startswith(("[Grammar]", "[Vocabulary]", "[Reading]"))]
    listening_qs = [q for q in all_bank_qs if q[0].startswith("[Listening]")]
    speaking_qs = [q for q in all_bank_qs if q[0].startswith("[Speaking]")]
    sp_pts = get_speaking_settings(category).get("points", 4)
    r_tot = sum(pts_map.get(q[0], _default_question_weight(q[0])) for q in reading_qs)
    l_tot = sum(pts_map.get(q[0], _default_question_weight(q[0])) for q in listening_qs)
    s_tot = sum(sp_pts for _ in speaking_qs) if speaking_qs else sp_pts
    return r_tot + l_tot + s_tot


def get_level_thresholds(category, max_score=None):
    """Return ordered list of (level_code, min_pts, max_pts) for `category`, honoring custom DB thresholds if configured."""
    info = CATEGORIES.get(category, CATEGORIES["adults"])
    levels = info["levels"]
    grand_total = max_score if max_score is not None else max(1, get_category_total_max_points(category))
    default_bands = {}
    for idx_l, lv_name in enumerate(levels):
        low_pts = int((idx_l / len(levels)) * grand_total)
        high_pts = grand_total if idx_l == len(levels) - 1 else max(low_pts, int(((idx_l + 1) / len(levels)) * grand_total) - 1)
        default_bands[lv_name] = (low_pts, high_pts)

    custom_bands = {}
    try:
        with get_db() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS placement_level_thresholds (
                category TEXT NOT NULL,
                level_code TEXT NOT NULL,
                min_points INTEGER NOT NULL DEFAULT 0,
                max_points INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (category, level_code)
            )""")
            rows = conn.execute(
                "SELECT level_code, min_points, max_points FROM placement_level_thresholds WHERE category=?",
                (category,),
            ).fetchall()
            for r in rows:
                custom_bands[r["level_code"]] = (int(r["min_points"]), int(r["max_points"]))
    except Exception:
        pass

    result = []
    for lv_name in levels:
        if lv_name in custom_bands:
            lo, hi = custom_bands[lv_name]
            result.append((lv_name, lo, hi))
        else:
            lo, hi = default_bands[lv_name]
            result.append((lv_name, lo, hi))
    return result

def get_listening_audio(category, position):
    with get_db() as conn:
        row = conn.execute("SELECT filename FROM listening_audio_bank WHERE category=? AND position=?", (category, position)).fetchone()
    if not row or not row["filename"]:
        return ""
    full_path = os.path.join(AUDIO_DIR, row["filename"])
    return row["filename"] if os.path.isfile(full_path) else ""



def get_csrf_token():
    token = session.get("_csrf_token")

    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token

    return token


def csrf_request_is_valid():
    expected = session.get("_csrf_token")
    submitted = request.form.get("_csrf_token", "")

    return (
        isinstance(expected, str)
        and bool(submitted)
        and secrets.compare_digest(expected, submitted)
    )


@app.before_request
def enforce_csrf_for_post():
    if request.method == "POST":
        if request.endpoint == "chargily_webhook" or request.path == "/chargily/webhook":
            return None
        if not csrf_request_is_valid():
            abort(
                400,
                description="Invalid or missing CSRF token."
            )
def calculate_level(category, score, max_score=None):
    """Map weighted score to the configured level thresholds for `category`."""
    info = CATEGORIES[category]
    thresholds = get_level_thresholds(category, max_score)
    numeric_score = int(round(float(score or 0)))
    matched_idx = None
    for idx_t, (_lv, lo, hi) in enumerate(thresholds):
        if lo <= numeric_score <= hi:
            matched_idx = idx_t
    if matched_idx is None:
        if numeric_score < thresholds[0][1]:
            matched_idx = 0
        else:
            matched_idx = len(thresholds) - 1
    return info["levels"][matched_idx], info["descriptions"][matched_idx]

# --------------------------------------------------
# Shared page design
# --------------------------------------------------


def get_human_security_challenge(prefix="review"):
    """Generate or keep a lightweight math challenge in session for anti-robot protection."""
    q_key = f"_eli_human_q_{prefix}"
    a_key = f"_eli_human_a_{prefix}"
    if not session.get(q_key) or not session.get(a_key):
        a = (secrets.randbelow(6) + 2)
        b = (secrets.randbelow(5) + 1)
        session[q_key] = f"{a} + {b}"
        session[a_key] = str(a + b)
    return {
        "question": session[q_key],
        "ts": str(round(datetime.now().timestamp(), 2)),
    }


def rotate_human_security_challenge(prefix="review"):
    """Refresh the math challenge after a submission attempt."""
    a = (secrets.randbelow(6) + 2)
    b = (secrets.randbelow(5) + 1)
    session[f"_eli_human_q_{prefix}"] = f"{a} + {b}"
    session[f"_eli_human_a_{prefix}"] = str(a + b)


def verify_human_submission(prefix="review", min_seconds=0.3, max_attempts=30):
    """Smooth anti-robot check: blocks automated spam bots via honeypot & rate limit without annoying real students."""
    honeypot_val = (request.form.get("eli_hp_website") or "").strip()
    if honeypot_val:
        return False, "Spam robot detected."

    if "human_check" in request.form:
        expected_ans = str(session.get(f"_eli_human_a_{prefix}", "")).strip()
        submitted_ans = (request.form.get("human_check") or "").strip()
        rotate_human_security_challenge(prefix)
        if expected_ans and submitted_ans != expected_ans:
            return False, "Please enter the correct answer to the math check."

    remote_addr = (request.remote_addr or "127.0.0.1")[:60]
    cutoff = (datetime.now() - timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M:%S")
    old_cutoff = (datetime.now() - timedelta(hours=24)).strftime("%Y-%m-%d %H:%M:%S")
    with get_db() as conn:
        conn.execute("DELETE FROM anti_bot_attempts WHERE attempted_at < ?", (old_cutoff,))
        count_row = conn.execute(
            "SELECT COUNT(*) FROM anti_bot_attempts WHERE remote_addr=? AND action_key=? AND attempted_at >= ?",
            (remote_addr, prefix, cutoff),
        ).fetchone()
        if count_row and count_row[0] >= max_attempts:
            return False, "Too many submissions in a short time. Please wait a moment and try again."
        conn.execute(
            "INSERT INTO anti_bot_attempts(remote_addr, action_key, attempted_at) VALUES (?, ?, ?)",
            (remote_addr, prefix, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        conn.commit()

    return True, ""


def get_homepage_reviews_limit():
    """Return how many approved reviews should appear on the Homepage (default: 3)."""
    with get_db() as conn:
        row = conn.execute("SELECT value FROM app_metadata WHERE key = 'homepage_reviews_limit'").fetchone()
    try:
        val = int(row["value"]) if row else 3
        return max(1, min(30, val))
    except (ValueError, TypeError):
        return 3


def get_reviews_summary(target_type=None, target_id=None, limit=None):
    """Return reviews list ordered by custom display_order (1st, 2nd, 3rd...), average star rating, and total review count."""
    if limit is None:
        limit = get_homepage_reviews_limit() if not target_type else 12
    with get_db() as conn:
        if target_type and target_id is not None:
            rows = conn.execute(
                """SELECT * FROM course_reviews
                   WHERE approved=1 AND target_type=? AND target_id=?
                   ORDER BY CASE WHEN COALESCE(display_order, 0) > 0 THEN 0 ELSE 1 END ASC,
                            display_order ASC, id DESC LIMIT ?""",
                (target_type, int(target_id), limit),
            ).fetchall()
            stats = conn.execute(
                """SELECT COUNT(*) AS cnt, COALESCE(ROUND(AVG(rating), 1), 5.0) AS avg_rating
                   FROM course_reviews
                   WHERE approved=1 AND target_type=? AND target_id=?""",
                (target_type, int(target_id)),
            ).fetchone()
        else:
            rows = conn.execute(
                """SELECT * FROM course_reviews
                   WHERE approved=1
                   ORDER BY CASE WHEN COALESCE(display_order, 0) > 0 THEN 0 ELSE 1 END ASC,
                            display_order ASC, id DESC LIMIT ?""",
                (limit,),
            ).fetchall()
            stats = conn.execute(
                "SELECT COUNT(*) AS cnt, COALESCE(ROUND(AVG(rating), 1), 5.0) AS avg_rating FROM course_reviews WHERE approved=1"
            ).fetchone()
    return {
        "reviews": [dict(r) for r in rows],
        "count": int(stats["cnt"] or 0),
        "avg": float(stats["avg_rating"] or 5.0),
        "limit": limit,
    }



MAX_TEST_ATTEMPTS = 2

def is_admin_tester():
    """Return True when the logged-in administrator is taking/testing the placement test."""
    return bool(session.get("admin_logged_in"))


def get_user_test_attempts(conn, category=None):
    """Return completed placement test rows for the current account or browser session, optionally filtered by `category`."""
    student_id = session.get("student_account_id")
    session_ids = [int(x) for x in session.get("test_result_ids", []) if str(x).isdigit()]
    cat_filter = (category or "").strip().lower()
    rows = []
    if student_id:
        if cat_filter:
            rows = conn.execute(
                "SELECT * FROM results WHERE student_account_id=? AND LOWER(TRIM(category))=? ORDER BY id ASC",
                (student_id, cat_filter),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM results WHERE student_account_id=? ORDER BY id ASC",
                (student_id,),
            ).fetchall()
    if not rows and session_ids:
        placeholders = ",".join("?" for _ in session_ids)
        if cat_filter:
            rows = conn.execute(
                f"SELECT * FROM results WHERE id IN ({placeholders}) AND LOWER(TRIM(category))=? ORDER BY id ASC",
                tuple(session_ids) + (cat_filter,),
            ).fetchall()
        else:
            rows = conn.execute(
                f"SELECT * FROM results WHERE id IN ({placeholders}) ORDER BY id ASC",
                tuple(session_ids),
            ).fetchall()
    return [dict(r) for r in rows]


def render_cambridge_result_content(
    student_name,
    category,
    level,
    description,
    score,
    total,
    result_id,
    created_at,
    attempts_used,
    max_attempts=MAX_TEST_ATTEMPTS,
):
    """Render a compact, single-screen ELI Institute Level Scale & Result dashboard."""
    all_cats = get_all_categories()
    target_course_cat = (session.get("selected_course_category_key") or category or "adults").strip().lower()
    if target_course_cat not in all_cats:
        target_course_cat = category if category in all_cats else "adults"
    info = all_cats.get(target_course_cat, CATEGORIES.get(category, CATEGORIES["adults"]))
    percentage = round((score / total) * 100) if total else 0
    attempts_left = 999 if is_admin_tester() else max(0, max_attempts - attempts_used)
    next_url = url_for("level_courses_after_test", category=target_course_cat, level=level)

    scale_rows = [
        {
            "level": "C1",
            "group": "Advanced",
            "scale": "180",
            "stage_title": "C1 · Advanced",
            "skills": "Fluent, natural expression in academic & professional settings",
            "node_bg": "#381866",
            "bar_bg": "#47257A",
            "accent_bg": "#d9385a",
        },
        {
            "level": "B2",
            "group": "Independent",
            "scale": "160",
            "stage_title": "B2 · Upper-Intermediate",
            "skills": "Confident discussion, clear arguments & complex reading",
            "node_bg": "#47257A",
            "bar_bg": "#593096",
            "accent_bg": "#e86f2c",
        },
        {
            "level": "B1",
            "group": "Independent",
            "scale": "140",
            "stage_title": "B1 · Intermediate",
            "skills": "Independent communication for study, work & travel",
            "node_bg": "#593096",
            "bar_bg": "#6b3eb0",
            "accent_bg": "#f59e0b",
        },
        {
            "level": "A2",
            "group": "Basic",
            "scale": "120",
            "stage_title": "A2 · Elementary",
            "skills": "Everyday conversations, routine tasks & core grammar",
            "node_bg": "#00897b",
            "bar_bg": "#009688",
            "accent_bg": "#eab308",
        },
        {
            "level": "A1",
            "group": "Basic",
            "scale": "100",
            "stage_title": "A1 · Beginner",
            "skills": "Simple sentences, daily expressions & foundational listening",
            "node_bg": "#00a896",
            "bar_bg": "#12b5a6",
            "accent_bg": "#facc15",
        },
        {
            "level": "A0",
            "group": "Basic",
            "scale": "80",
            "stage_title": "A0 · Pre-Beginner",
            "skills": "First words, phonics, alphabet & basic greetings",
            "node_bg": "#26c6b8",
            "bar_bg": "#2ec4b6",
            "accent_bg": "#fde047",
        },
    ]

    return render_template_string(
        """
    <style>
      .eli-res-shell {
        max-width: 1340px;
        margin: 10px auto 22px;
        display: grid;
        grid-template-columns: minmax(300px, 0.82fr) minmax(0, 1.38fr);
        gap: 20px;
        align-items: stretch;
        animation: eliResShellIn 0.5s cubic-bezier(0.22, 1, 0.36, 1) both;
      }
      @keyframes eliResShellIn {
        from { opacity: 0; transform: translateY(14px); }
        to { opacity: 1; transform: translateY(0); }
      }

      /* Left Column: Clean Executive Result Summary */
      .eli-res-summary {
        position: relative;
        overflow: hidden;
        padding: 24px;
        border-radius: 24px;
        background: linear-gradient(145deg, #28104f 0%, #47257A 58%, #5e339e 100%);
        color: #ffffff;
        box-shadow: 0 18px 44px rgba(40, 16, 79, 0.24);
        border: 2px solid rgba(255, 222, 0, 0.38);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
      }
      .eli-res-top-tags {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        margin-bottom: 12px;
      }
      .eli-res-pill {
        padding: 5px 12px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.25);
        font-size: 11px;
        font-weight: 850;
        letter-spacing: 0.7px;
        text-transform: uppercase;
        color: var(--yellow, #ffde00);
      }
      .eli-res-summary h1 {
        margin: 0 0 6px;
        font-size: clamp(22px, 2.2vw, 28px);
        color: #ffffff !important;
        line-height: 1.18;
      }
      .eli-res-sub {
        margin: 0 0 16px;
        color: rgba(255, 255, 255, 0.86) !important;
        font-size: 13.5px;
        line-height: 1.5;
      }
      .eli-res-badge-Showcase {
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 16px;
        border-radius: 18px;
        background: rgba(255, 255, 255, 0.10);
        border: 1px solid rgba(255, 255, 255, 0.22);
        backdrop-filter: blur(8px);
        margin-bottom: 16px;
      }
      .eli-res-level-orb {
        width: 70px;
        height: 70px;
        flex: 0 0 70px;
        border-radius: 20px;
        background: var(--yellow, #ffde00);
        color: #28104f;
        display: grid;
        place-items: center;
        font-size: 29px;
        font-weight: 900;
        box-shadow: 0 10px 24px rgba(0, 0, 0, 0.28);
        animation: eliOrbPop 0.6s cubic-bezier(0.34, 1.56, 0.64, 1) 0.12s both;
      }
      @keyframes eliOrbPop {
        from { transform: scale(0.6) rotate(-8deg); opacity: 0; }
        to { transform: scale(1) rotate(0); opacity: 1; }
      }
      .eli-res-badge-copy small {
        display: block;
        font-size: 10.5px;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        color: var(--yellow, #ffde00);
        font-weight: 850;
      }
      .eli-res-badge-copy strong {
        display: block;
        font-size: 21px;
        color: #ffffff;
        margin-top: 2px;
      }
      .eli-res-badge-copy span {
        display: block;
        font-size: 12px;
        color: rgba(255, 255, 255, 0.82);
        margin-top: 3px;
      }
      .eli-res-meter-box {
        margin-bottom: 18px;
      }
      .eli-res-meter-labels {
        display: flex;
        justify-content: space-between;
        font-size: 13px;
        font-weight: 800;
        margin-bottom: 7px;
        color: #ffffff;
      }
      .eli-res-meter-track {
        height: 10px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.18);
        overflow: hidden;
      }
      .eli-res-meter-fill {
        height: 100%;
        width: 0;
        border-radius: 999px;
        background: linear-gradient(90deg, #ffde00, #22c55e);
        animation: eliFillBar 0.95s cubic-bezier(0.22, 1, 0.36, 1) 0.22s forwards;
      }
      @keyframes eliFillBar {
        to { width: {{ percentage }}%; }
      }
      .eli-res-actions {
        display: grid;
        gap: 9px;
      }
      .eli-res-actions .btn {
        width: 100%;
        min-height: 44px;
        padding: 11px 16px;
        font-size: 14.5px;
      }
      .eli-res-secondary-btns {
        display: flex;
        gap: 8px;
      }
      .eli-res-secondary-btns .btn {
        flex: 1;
        min-height: 39px;
        font-size: 12.5px;
        padding: 8px 12px;
      }

      /* Right Column: ELI Institute Level Scale Diagram */
      .eli-scale-card {
        padding: 20px 22px;
        border-radius: 24px;
        background: #ffffff;
        border: 1px solid #e5d8f4;
        box-shadow: 0 14px 36px rgba(45, 18, 82, 0.08);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
      }
      .eli-scale-head {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
        flex-wrap: wrap;
        margin-bottom: 12px;
        padding-bottom: 10px;
        border-bottom: 1px solid #eee5f8;
      }
      .eli-scale-head h2 {
        margin: 0;
        font-size: 20px;
        color: #28104f;
      }
      .eli-scale-head span {
        font-size: 12px;
        font-weight: 850;
        color: #47257A;
        background: #f3ebfc;
        padding: 5px 12px;
        border-radius: 999px;
      }

      /* Diagram Grid */
      .eli-diagram-grid {
        display: grid;
        gap: 7px;
      }
      .eli-diagram-header {
        display: grid;
        grid-template-columns: 92px 64px 58px minmax(150px, 0.85fr) minmax(0, 1.35fr);
        gap: 8px;
        padding: 0 8px 3px;
        font-size: 10.5px;
        font-weight: 900;
        text-transform: uppercase;
        letter-spacing: 0.7px;
        color: #776d86;
        text-align: center;
      }
      .eli-diagram-row {
        position: relative;
        display: grid;
        grid-template-columns: 92px 64px 58px minmax(150px, 0.85fr) minmax(0, 1.35fr);
        gap: 8px;
        align-items: center;
        padding: 6px 8px;
        border-radius: 14px;
        background: #f8fafb;
        border: 1.5px solid #edf2f4;
        opacity: 1;
        transform: none;
        transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
      }
      {% for r in scale_rows %}
      .eli-diagram-row:nth-child({{ loop.index + 1 }}) {
        animation-delay: {{ (loop.index0 * 0.06 + 0.10)|round(2) }}s;
      }
      {% endfor %}
      @keyframes eliDiagRowIn {
        to { opacity: 1; transform: translateX(0); }
      }
      .eli-diagram-row.is-active-level {
        background: linear-gradient(90deg, #fffdf0 0%, #f5eeff 65%, #fff9db 100%);
        border: 2px solid #47257A;
        box-shadow: 0 10px 26px rgba(71, 37, 122, 0.18);
        transform: scale(1.012);
        z-index: 2;
      }
      .eli-diag-stage-tag {
        font-size: 11px;
        font-weight: 850;
        color: #4f5b66;
        text-align: center;
        padding: 6px 4px;
        border-radius: 8px;
        background: #eef3f6;
        border-left: 3px solid #47257A;
      }
      .eli-diagram-row.is-active-level .eli-diag-stage-tag {
        background: #47257A;
        color: #ffde00;
        border-left-color: #ffde00;
      }
      /* Connected Circular Level Node */
      .eli-diag-node-wrap {
        position: relative;
        display: flex;
        justify-content: center;
        align-items: center;
      }
      .eli-diag-node-wrap::after {
        content: "";
        position: absolute;
        top: 100%;
        left: 50%;
        width: 2.5px;
        height: 14px;
        background: #cbd5e1;
        transform: translateX(-50%);
        z-index: 0;
      }
      .eli-diagram-row:last-child .eli-diag-node-wrap::after {
        display: none;
      }
      .eli-diag-circle {
        position: relative;
        z-index: 1;
        width: 42px;
        height: 42px;
        border-radius: 50%;
        display: grid;
        place-items: center;
        color: #ffffff;
        font-weight: 900;
        font-size: 14px;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.14);
      }
      .eli-diagram-row.is-active-level .eli-diag-circle {
        background: #28104f !important;
        color: #ffde00;
        box-shadow: 0 0 0 4px #ffde00, 0 6px 16px rgba(40, 16, 79, 0.35);
        animation: eliNodePulse 2s infinite;
      }
      @keyframes eliNodePulse {
        0%, 100% { box-shadow: 0 0 0 3px #ffde00, 0 6px 16px rgba(40, 16, 79, 0.35); }
        50% { box-shadow: 0 0 0 6px rgba(255, 222, 0, 0.65), 0 8px 22px rgba(40, 16, 79, 0.45); }
      }
      /* Ruler Scale Ticks */
      .eli-diag-ruler {
        position: relative;
        font-size: 12px;
        font-weight: 850;
        color: #64748b;
        text-align: center;
        padding: 8px 4px;
        border-right: 2px solid #cbd5e1;
        font-variant-numeric: tabular-nums;
      }
      .eli-diag-ruler::after {
        content: "";
        position: absolute;
        right: 0;
        top: 50%;
        width: 7px;
        height: 2px;
        background: #94a3b8;
      }
      .eli-diag-track-block {
        padding: 9px 12px;
        border-radius: 10px;
        color: #ffffff;
        font-size: 12.5px;
        font-weight: 850;
        line-height: 1.25;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
        min-height: 42px;
      }
      .eli-diag-skills-block {
        padding: 9px 12px;
        border-radius: 10px;
        color: #ffffff;
        font-size: 12px;
        font-weight: 750;
        line-height: 1.3;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        min-height: 42px;
      }
      .eli-diag-you-badge {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 4px 9px;
        border-radius: 999px;
        background: #ffde00;
        color: #28104f;
        font-size: 10px;
        font-weight: 900;
        letter-spacing: 0.5px;
        white-space: nowrap;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.24);
      }

      html[data-theme="dark"] .eli-scale-card {
        background: #331957 !important;
        border-color: #633c99 !important;
      }
      html[data-theme="dark"] .eli-scale-head h2 { color: #ffffff !important; }
      html[data-theme="dark"] .eli-diagram-row {
        background: rgba(40, 18, 70, 0.72) !important;
        border-color: #5b358c !important;
      }
      html[data-theme="dark"] .eli-diagram-row.is-active-level {
        background: linear-gradient(90deg, #4b287a 0%, #381b63 100%) !important;
        border-color: #ffde00 !important;
      }
      html[data-theme="dark"] .eli-diag-stage-tag,
      html[data-theme="dark"] .eli-diag-ruler {
        color: #dfd0f5 !important;
        background: rgba(255, 255, 255, 0.06);
      }

      @media (max-width: 1040px) {
        .eli-res-shell { grid-template-columns: 1fr; }
      }
      @media (max-width: 700px) {
        .eli-diagram-header { display: none; }
        .eli-diagram-row {
          grid-template-columns: 50px 1fr;
          gap: 8px;
          padding: 9px;
        }
        .eli-diag-stage-tag, .eli-diag-ruler, .eli-diag-track-block { display: none; }
      }
    </style>

    <section class="eli-res-shell" aria-label="ELI Placement Result & Level Scale">
      <!-- Left Column: Compact Result Summary -->
      <aside class="eli-res-summary">
        <div>
          <div class="eli-res-top-tags">
            <span class="eli-res-pill">ELI Institute · {{ info.name }} ({{ info.age }})</span>
          </div>

          <h1>Well done, {{ student_name }}!</h1>
          <p class="eli-res-sub">Your placement assessment is complete. Here is your recommended starting level at ELI Institute.</p>

          <div class="eli-res-badge-Showcase">
            <div class="eli-res-level-orb">{{ level }}</div>
            <div class="eli-res-badge-copy">
              <small>Your Current Level</small>
              <strong>{{ level }} — {{ description }}</strong>
              {% if created_at %}<span>{{ created_at[:10] }}</span>{% endif %}
            </div>
          </div>

          <div class="eli-res-meter-box">
            <div class="eli-res-meter-labels">
              <span>Test Score</span>
              <span>{{ score }} / {{ total }} ({{ percentage }}%)</span>
            </div>
            <div class="eli-res-meter-track">
              <div class="eli-res-meter-fill"></div>
            </div>
          </div>
        </div>

        <div class="eli-res-actions">
          <a class="btn btn-yellow" href="{{ next_url }}">Take Your Place (Level {{ level }}) →</a>
          <div class="eli-res-secondary-btns">
            {% if attempts_left > 0 %}
              <a class="btn btn-purple" href="{{ url_for('placement_test_page', retake='1', category=category) }}">Retake Test ↻</a>
            {% endif %}
            <a class="btn" style="background:rgba(255,255,255,.15);color:#fff;border:1px solid rgba(255,255,255,.3)" href="{{ url_for('home') }}">Finish</a>
          </div>
        </div>
      </aside>

      <!-- Right Column: ELI Institute Level Scale Diagram -->
      <div class="eli-scale-card">
        <div class="eli-scale-head">
          <h2>ELI Institute Level Progression Scale</h2>
          <span>Current Level: <strong>{{ level }} ({{ description }})</strong></span>
        </div>

        <div class="eli-diagram-grid" role="table" aria-label="ELI Institute English Levels A0 to C1">
          <div class="eli-diagram-header" role="row">
            <div>Stage</div>
            <div>Level</div>
            <div>Scale</div>
            <div>ELI Program Track</div>
            <div>What You Achieve at This Level</div>
          </div>

          {% for row in scale_rows %}
            {% set is_curr = (row.level == level) %}
            <div class="eli-diagram-row {{ 'is-active-level' if is_curr else '' }}" role="row">
              <div class="eli-diag-stage-tag">{{ row.group }}</div>
              <div class="eli-diag-node-wrap">
                <div class="eli-diag-circle" style="background:{{ row.node_bg }}">{{ row.level }}</div>
              </div>
              <div class="eli-diag-ruler">{{ row.scale }}</div>
              <div class="eli-diag-track-block" style="background:{{ row.bar_bg }}">
                <span>{{ row.stage_title }}</span>
              </div>
              <div class="eli-diag-skills-block" style="background:{{ '#28104f' if is_curr else row.bar_bg }}">
                <span>{{ row.skills }}</span>
                {% if is_curr %}
                  <span class="eli-diag-you-badge">★ YOUR LEVEL</span>
                {% endif %}
              </div>
            </div>
          {% endfor %}
        </div>
      </div>
    </section>
    """,
        student_name=student_name,
        info=info,
        category=category,
        level=level,
        description=description,
        score=score,
        total=total,
        percentage=percentage,
        result_id=result_id,
        created_at=created_at,
        attempts_left=attempts_left,
        next_url=next_url,
        scale_rows=scale_rows,
    )


def build_eli_unified_email_html(
    subject="",
    body_html_or_text="",
    theme="auto",
    badge_text="",
    headline="",
    cta_label="",
    cta_url="",
    secondary_cta_label="",
    secondary_cta_url="",
    use_cid_logo=True,
):
    """Build a unified, executive HTML email card with the exact website ELI Institute logo (`static/eli-logo.png`),
    consistent header/footer branding, and 3 distinct professional visual themes:
      1. 'celebration' (Welcome, Congratulations, Course Unlocked, Certificate Ready, Seat Opened)
      2. 'classroom'   (Live Google Meet Link, Direct Message from Admin/Teacher, Schedule Update)
      3. 'voucher'     (Special Offer Voucher, Payment & General Updates)
    """
    subj_low = (subject or "").lower()
    if theme == "auto":
        if any(w in subj_low for w in ("welcome", "congratulation", "certificate", "unlocked", "seat available", "confirmed")):
            theme = "celebration"
        elif any(w in subj_low for w in ("meet", "message", "chat", "instructor", "class", "schedule")):
            theme = "classroom"
        elif any(w in subj_low for w in ("voucher", "offer", "discount")):
            theme = "voucher"
        else:
            theme = "celebration"

    if theme == "classroom":
        header_bg = "linear-gradient(135deg, #1e1b4b 0%, #3b1c66 55%, #0369a1 100%)"
        accent_border = "#38bdf8"
        pill_bg = "#38bdf8"
        pill_color = "#0f172a"
        default_badge = "🎥 ELI LIVE CLASSROOM & ACADEMIC MESSAGE"
        card_tint = "#f8fafc"
    elif theme == "voucher":
        header_bg = "linear-gradient(135deg, #3b1564 0%, #6d28d9 55%, #be185d 100%)"
        accent_border = "#ffde00"
        pill_bg = "#ffde00"
        pill_color = "#28104f"
        default_badge = "🎁 EXCLUSIVE ELI OFFER & VOUCHER"
        card_tint = "#fdfaff"
    else:
        header_bg = "linear-gradient(135deg, #28104f 0%, #47257A 58%, #5e339e 100%)"
        accent_border = "#ffde00"
        pill_bg = "#ffde00"
        pill_color = "#28104f"
        default_badge = "🎓 OFFICIAL WELCOME & ACHIEVEMENT · ELI INSTITUTE"
        card_tint = "#faf7ff"

    final_badge = badge_text or default_badge
    logo_src = "cid:eli_logo_cid" if use_cid_logo else "/static/eli-logo.png"

    raw_b = (body_html_or_text or "").strip()
    if "<div" in raw_b or "<p" in raw_b or "<br" in raw_b or "<strong" in raw_b or "<a " in raw_b:
        formatted_body = raw_b
    else:
        lines = [str(html_escape(line)) for line in raw_b.splitlines()]
        formatted_body = "<br>".join(lines)
        formatted_body = re.sub(
            r"(https?://[^\s<>&]+)",
            r'<a href="\1" style="color:#47257A;font-weight:800;text-decoration:underline">\1</a>',
            formatted_body,
        )

    headline_block = (
        f'<h1 style="margin:0 0 14px;color:#28104f;font-family:Georgia,serif;font-size:23px;line-height:1.3">{html_escape(headline)}</h1>'
        if headline
        else ""
    )

    cta_block = ""
    if cta_url and cta_label:
        sec_btn = ""
        if secondary_cta_url and secondary_cta_label:
            sec_btn = (
                f'<a href="{secondary_cta_url}" download style="display:inline-block;margin:6px 6px 0;padding:13px 22px;'
                f'border-radius:12px;background:#f3ebfc;color:#47257A;border:1.5px solid #d8c4f2;font-weight:800;font-size:14px;text-decoration:none">'
                f'{secondary_cta_label}</a>'
            )
        cta_block = (
            f'<div style="margin:24px 0 10px;text-align:center">'
            f'<a href="{cta_url}" download style="display:inline-block;margin:6px 6px 0;padding:14px 26px;border-radius:12px;'
            f'background:#ffde00;color:#28104f;font-weight:900;font-size:14.5px;text-decoration:none;box-shadow:0 8px 20px rgba(40,16,79,0.16)">'
            f'{cta_label}</a>{sec_btn}</div>'
        )

    c_cfg = get_contact_settings()
    addr_str = ", ".join(filter(None, [c_cfg.get("address_line1"), c_cfg.get("city_country")])) or "Above Royal Furniture – 2nd Floor, Dhalaa Street, Biskra, Algeria"
    phones_str = " / ".join(filter(None, [c_cfg.get("phone1"), c_cfg.get("phone2")])) or "06 59 72 08 21 / 05 55 07 55 30"

    return f"""<!doctype html>
<html>
<body style="margin:0;padding:24px 12px;background:#f4effa;font-family:'Segoe UI',Tahoma,Arial,sans-serif;color:#241a34">
  <div data-eli-unified-email="1" style="max-width:620px;margin:0 auto;background:#ffffff;border-radius:24px;overflow:hidden;border:2px solid #e4d6f5;box-shadow:0 18px 46px rgba(40,16,79,0.12)">
    <!-- Unified Website-Matched Header with Official ELI Logo -->
    <div style="background:{header_bg};padding:22px 28px;border-bottom:4px solid {accent_border}">
      <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0">
        <tr>
          <td width="68" valign="middle" style="padding-right:14px">
            <img src="{logo_src}" alt="ELI Institute Logo" width="58" height="58" style="display:block;width:58px;height:58px;object-fit:contain;background:#ffffff;border-radius:12px;padding:3px">
          </td>
          <td valign="middle">
            <div style="color:#ffffff;font-size:21px;font-weight:900;letter-spacing:1px;line-height:1.15">ELI INSTITUTE</div>
            <div style="color:#e7dafa;font-size:11.5px;font-weight:800;letter-spacing:2px;margin-top:4px">LEARN · GROW · BELONG</div>
          </td>
        </tr>
      </table>
      <div style="margin-top:16px">
        <span style="display:inline-block;padding:5px 13px;border-radius:999px;background:{pill_bg};color:{pill_color};font-size:11px;font-weight:900;letter-spacing:0.8px;text-transform:uppercase">
          {final_badge}
        </span>
      </div>
    </div>

    <!-- Main Message Body -->
    <div style="padding:28px 30px;background:{card_tint}">
      {headline_block}
      <div style="font-size:15px;line-height:1.78;color:#28104f;background:#ffffff;padding:22px 24px;border-radius:18px;border:1.5px solid #eadff4;box-shadow:0 6px 18px rgba(40,16,79,0.04)">
        {formatted_body}
      </div>
      {cta_block}
    </div>

    <!-- Unified Professional Footer -->
    <div style="padding:18px 28px;background:#28104f;color:#e7dafa;font-size:12px;line-height:1.6;text-align:center;border-top:2px solid rgba(255,222,0,0.35)">
      <strong style="color:#ffde00;display:block;font-size:13px;margin-bottom:3px">ELI Institute Biskra — English Beyond Imagination</strong>
      <span>📍 {addr_str} &nbsp;|&nbsp; 📞 {phones_str}</span>
    </div>
  </div>
</body>
</html>"""


def send_eli_email(to_email, subject, html_body, plain_body="", theme="auto"):
    """Send an email via configured SMTP settings with the official ELI Institute logo embedded inline (CID),
    automatically wrapping any message in the unified ELI Institute executive email design.
    """
    to_email = (to_email or "").strip()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if not to_email or "@" not in to_email:
        return False, "No valid recipient email address provided."
    if not plain_body:
        plain_body = re.sub(r"<[^>]+>", "", html_body or "").strip()

    if 'data-eli-unified-email="1"' not in (html_body or ""):
        html_body = build_eli_unified_email_html(
            subject=subject,
            body_html_or_text=html_body,
            theme=theme,
            use_cid_logo=True,
        )

    with get_db() as conn:
        cfg = conn.execute("SELECT * FROM email_settings WHERE id = 1").fetchone()

    smtp_host = (cfg["smtp_host"] if cfg and cfg["smtp_host"] else os.environ.get("ELI_SMTP_HOST", "smtp.gmail.com")).strip()
    smtp_port = int(cfg["smtp_port"] if cfg and cfg["smtp_port"] else os.environ.get("ELI_SMTP_PORT", "587"))
    smtp_user = (cfg["smtp_user"] if cfg and cfg["smtp_user"] else os.environ.get("ELI_SMTP_USER", "")).strip()
    smtp_pass = (cfg["smtp_password"] if cfg and cfg["smtp_password"] else os.environ.get("ELI_SMTP_PASSWORD", "")).strip()
    sender_name = (cfg["sender_name"] if cfg and cfg["sender_name"] else "ELI Institute Biskra").strip()
    sender_email = (cfg["sender_email"] if cfg and cfg["sender_email"] else smtp_user or "noreply@elibiskra.dz").strip()
    enabled = bool((cfg and cfg["enabled"] and smtp_user and smtp_pass) or (os.environ.get("ELI_SMTP_USER") and os.environ.get("ELI_SMTP_PASSWORD")))

    status_label = "saved_in_outbox"
    if enabled and smtp_host and smtp_user and smtp_pass:
        try:
            msg = EmailMessage()
            msg["Subject"] = subject
            msg["From"] = f"{sender_name} <{sender_email}>"
            msg["To"] = to_email
            msg.set_content(plain_body)
            msg.add_alternative(html_body, subtype="html")

            logo_path = os.path.join(BASE_DIR, "static", "eli-logo.png")
            if os.path.isfile(logo_path) and "cid:eli_logo_cid" in html_body:
                try:
                    with open(logo_path, "rb") as lf:
                        logo_bytes = lf.read()
                    html_part = msg.get_body(preferencelist=("html",))
                    if html_part:
                        html_part.add_related(
                            logo_bytes,
                            maintype="image",
                            subtype="png",
                            cid="<eli_logo_cid>",
                            filename="eli-logo.png",
                        )
                except Exception:
                    pass

            context = ssl.create_default_context()
            if smtp_port == 465:
                with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=10, context=context) as server:
                    server.login(smtp_user, smtp_pass)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
                    server.ehlo()
                    server.starttls(context=context)
                    server.login(smtp_user, smtp_pass)
                    server.send_message(msg)
            status_label = "sent"
        except Exception as exc:
            status_label = f"error: {str(exc)[:120]}"

    with get_db() as conn:
        conn.execute(
            "INSERT INTO email_logs (recipient_email, subject, body_preview, status, created_at) VALUES (?, ?, ?, ?, ?)",
            (to_email[:160], subject[:200], plain_body[:500], status_label, now_str),
        )
        conn.commit()
    return status_label == "sent", status_label




def get_contact_settings():
    """Return the editable Contact Us & Institute Information settings dict."""
    try:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM contact_settings WHERE id = 1").fetchone()
            if row:
                return dict(row)
    except Exception:
        pass
    return {
        "hero_badge": "ELI INSTITUTE BISKRA · GET IN TOUCH",
        "hero_title": "Let’s Talk About Your English Goals.",
        "hero_subtitle": "Whether you want to book a placement test, ask about class schedules, or visit our campus in Biskra, our friendly team is ready to guide you step by step.",
        "address_line1": "Above Royal Furniture – 2nd Floor",
        "address_line2": "Air Algérie Lines – Dhalaa Street",
        "city_country": "Biskra, Algeria",
        "maps_url": "https://www.google.com/maps/search/?api=1&query=Elibiskra",
        "phone1": "06 59 72 08 21",
        "phone2": "05 55 07 55 30",
        "contact_email": "contact@elibiskra.dz",
        "instagram_handle": "@elibiskra",
        "instagram_url": "https://www.instagram.com/elibiskra/",
        "facebook_handle": "ELI Institute Biskra",
        "facebook_url": "https://www.facebook.com/elibiskra",
        "whatsapp_number": "0659720821",
        "hours_days": "Saturday – Thursday:",
        "hours_time": "9:00 AM – 8:00 PM",
        "hours_note": "In-person registration & level guidance",
        "poster_badge": "ELI INSTITUTE · ENGLISH BEYOND IMAGINATION",
        "poster_image": "eli-poster.png",
        "map_card_title": "ELI Institute (Elibiskra)",
        "map_card_status": "Open in Biskra",
    }



def get_search_quick_options(include_inactive=False):
    """Return Search Modal quick-access options configured in Admin Dashboard."""
    try:
        with get_db() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS search_quick_options (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                label TEXT NOT NULL,
                search_query TEXT NOT NULL DEFAULT '',
                target_url TEXT NOT NULL DEFAULT '',
                position INTEGER NOT NULL DEFAULT 0,
                active INTEGER NOT NULL DEFAULT 1
            )""")
            sql = "SELECT * FROM search_quick_options" + ("" if include_inactive else " WHERE active=1") + " ORDER BY position ASC, id ASC"
            rows = conn.execute(sql).fetchall()
            if rows or include_inactive:
                return [dict(r) for r in rows]
    except Exception:
        pass
    return [
        {"id": 1, "label": "Adults Courses", "search_query": "Adults", "target_url": "", "position": 0, "active": 1},
        {"id": 2, "label": "Kids English", "search_query": "Kids", "target_url": "", "position": 1, "active": 1},
        {"id": 3, "label": "Teens", "search_query": "Teens", "target_url": "", "position": 2, "active": 1},
        {"id": 4, "label": "All Courses", "search_query": "Courses", "target_url": "/courses", "position": 3, "active": 1},
        {"id": 5, "label": "Placement Test", "search_query": "Test", "target_url": "/placement-test", "position": 4, "active": 1},
        {"id": 6, "label": "Class Schedules", "search_query": "Schedules", "target_url": "/schedules", "position": 5, "active": 1},
    ]


def get_footer_program_options():
    """Return active program options for the footer section (Adults, Teens, Kids, and any custom options added by Admin)."""
    try:
        with get_db() as conn:
            rows = conn.execute("SELECT * FROM footer_program_options WHERE active=1 ORDER BY position ASC, id ASC").fetchall()
            if rows:
                return [dict(r) for r in rows]
    except Exception:
        pass
    return [
        {"id": 1, "title": "Adults Program (15+)", "badge_text": "🎓 Adults (15+)", "description": "", "email_subject": "Information Regarding Your ELI Adult Program Request", "email_body": "Hello {student_name},\n\nThank you for your interest in ELI Adult English Programs (A0–C1). Our team will contact you shortly at {phone} to guide you through placement and available schedules.\n\nBest regards,\nELI Institute Biskra", "position": 0, "active": 1},
        {"id": 2, "title": "Teens Program (10–14)", "badge_text": "🚀 Teens (10–14)", "description": "", "email_subject": "Information Regarding Your ELI Teen Program Request", "email_body": "Hello {student_name},\n\nThank you for your interest in ELI Teen English Programs (10–14 years). Our team will contact you shortly at {phone} with program details and schedule availability.\n\nBest regards,\nELI Institute Biskra", "position": 1, "active": 1},
        {"id": 3, "title": "Kids Program (5–9)", "badge_text": "🌟 Kids (5–9)", "description": "", "email_subject": "Information Regarding Your ELI Kids Program Request", "email_body": "Hello {student_name},\n\nThank you for your interest in ELI Kids English Programs (5–9 years). Our team will contact you shortly at {phone} to help your child start their English learning journey.\n\nBest regards,\nELI Institute Biskra", "position": 2, "active": 1},
    ]



def get_legal_pages_settings():
    """Return editable Terms of Service & Privacy Policy content (English & Arabic)."""
    try:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM legal_pages_settings WHERE id = 1").fetchone()
            if row:
                return dict(row)
    except Exception:
        pass
    return {
        "hero_badge": "⚖️ ALGERIAN LAW 18-05 & 18-07 COMPLIANT",
        "hero_title": "Terms of Service & Privacy Policy",
        "hero_subtitle": "شروط الاستخدام وسياسة الخصوصية — ELI Institute Biskra (English Language Institute)",
        "show_legal_id_box": 1,
        "show_legal_en": 1,
        "show_legal_ar": 1,
        "en_id_institution": "",
        "en_id_address": "",
        "en_id_phones": "",
        "en_id_email": "",
        "ar_id_institution": "",
        "ar_id_address": "",
        "ar_id_phones": "",
        "ar_id_email": "",
        "en_terms_heading": "📜 1. Terms of Service & General Conditions (Law n° 18-05)",
        "en_terms_body": "",
        "en_privacy_heading": "🔒 2. Privacy Policy & Personal Data Protection (Law n° 18-07)",
        "en_privacy_body": "",
        "ar_terms_heading": "📜 1. شروط الاستخدام والأحكام العامة (طبقاً للقانون الجزائري رقم 18-05)",
        "ar_terms_body": "",
        "ar_privacy_heading": "🔒 2. سياسة الخصوصية وحماية البيانات الشخصية (طبقاً للقانون الجزائري رقم 18-07)",
        "ar_privacy_body": "",
    }


def get_site_pages_settings():
    """Return the editable Hero, About ELI, and Footer Offer/Brand settings dict."""
    try:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM site_pages_settings WHERE id = 1").fetchone()
            if row:
                return dict(row)
    except Exception:
        pass
    return {
        "hero_kicker": "Your English Journey Starts Here",
        "hero_title": "Welcome to ELI Institute.",
        "hero_subtitle": "Build your confidence, improve your communication, and find the English course that fits your goals.",
        "hero_cta_text": "Register Now →",
        "hero_image": "big-ben.jpg",
        "about_kicker": "Learn · Grow · Belong",
        "about_title": "About ELI Institute",
        "about_subtitle": "ELI Institute supports learners as they build English skills and confidence. Our placement test helps students identify a suitable starting point for their learning journey.",
        "about_image": "eli-skills.png",
        "show_about_highlights": 1,
        "show_about_image": 1,
        "show_about_skills": 1,
        "show_about_tracks": 1,
        "show_about_cta": 1,
        "about_kids_desc": "Interactive foundations building natural pronunciation and confidence early.",
        "about_teens_desc": "Structured speaking, listening, and grammar supporting school excellence.",
        "about_adults_desc": "General and intensive courses for university, career growth, and communication.",
        "about_cta_title": "Find your starting point",
        "about_cta_text": "Take the placement test to receive a preliminary recommendation based on your selected age group and answers. Your result guides you to the right ELI starting level.",
        "about_skill_1_title": "Reading",
        "about_skill_1_desc": "Understand texts, identify main ideas, and grow useful vocabulary.",
        "about_skill_2_title": "Writing",
        "about_skill_2_desc": "Express information and ideas clearly in written English.",
        "about_skill_3_title": "Listening",
        "about_skill_3_desc": "Practise understanding spoken English in different situations.",
        "about_skill_4_title": "Speaking",
        "about_skill_4_desc": "Build confidence communicating ideas and joining conversations.",
        "about_kids_levels": "A0 (Kids Starter) → C1 (Kids 5)",
        "about_teens_levels": "A0 (T1.1) → C1 (T4)",
        "about_adults_levels": "PreA1 (A0) → C2",
        "about_section_title": "Four skills. One learning journey.",
        "about_section_text": "At ELI Institute, learners build confidence and develop their English step by step through reading, writing, listening, and speaking practice.",
        "footer_offer_badge": "✦ EXPLORE ELI INSTITUTE PROGRAMS",
        "footer_offer_title": "Choose Your English Program at ELI",
        "footer_offer_subtitle": "Select your program below and enter your contact details to receive full program information and schedule guidance.",
        "footer_brand_tagline": "English Beyond Imagination",
        "footer_brand_bio": "At ELI Institute, each course is designed with passion and expertise to help Kids, Teens, and Adults speak English with confidence.",
        "footer_copyright": "© 2026 ELI Institute (Elibiskra) · All rights reserved.",
        "show_footer_offers": 1,
        "show_footer_columns": 1,
        "show_footer_socials": 1,
    }





def get_journey_cards_map(category_key="adults"):
    """Return all editable Study Format (Online, In-Class, Live), Starting Point (Start from Beginning, Take a Test),
    and Class Style (Individual, Group) cards from `journey_option_cards`, resolving category-specific photos when set.
    """
    cat = (category_key or "adults").strip().lower()
    if cat not in {"adults", "teens", "kids"}:
        cat = get_visual_category_key(cat)
    defaults = {
        "online": {
            "card_key": "online", "section_group": "format",
            "badge_text": "Study at Your Own Pace · 24/7 Access",
            "title": "Online Courses",
            "description": "Study structured video chapters and interactive exercises at your own pace, anytime and anywhere.",
            "perks_list": ["On-demand HD video lessons & chapters", "Replay lessons as many times as you need"],
            "cta_text": "Choose Online Format →",
            "resolved_image": f"course-options/{cat}-online.jpg",
        },
        "in-class": {
            "card_key": "in-class", "section_group": "format",
            "badge_text": "Face-to-Face at ELI Institute Biskra",
            "title": "In-Class Courses",
            "description": "Learn face-to-face with our teachers at ELI Institute Biskra in an inspiring, supportive classroom environment.",
            "perks_list": ["Direct classroom speaking & pronunciation practice", "Available in Group cohorts or 1-to-1 VIP coaching"],
            "cta_text": "Choose In-Class Format →",
            "resolved_image": f"course-options/{cat}-inclass.jpg",
        },
        "live": {
            "card_key": "live", "section_group": "format",
            "badge_text": "Live Interactive Classes with Teachers",
            "title": "Live Courses",
            "description": "Join scheduled real-time video classes with ELI teachers and fellow students from the comfort of home.",
            "perks_list": ["Live teacher feedback & interactive speaking rooms", "Choose Group sessions or Private 1-to-1 mentoring"],
            "cta_text": "Choose Live Format →",
            "resolved_image": f"course-options/{cat}-live.jpg",
        },
        "start_beginning": {
            "card_key": "start_beginning", "section_group": "start",
            "badge_text": "✦ LEVEL A0 · PRE-BEGINNER",
            "title": "Start from the Beginning (A0)",
            "description": "Ideal for learners who want to build a rock-solid foundation from scratch with step-by-step guidance from our teachers.",
            "perks_list": [
                "No prior English knowledge or placement test required",
                "Learn core pronunciation, alphabet, phonics & daily phrases",
                "Available In-Class at Biskra, Live Online, or Self-Paced",
            ],
            "cta_text": "Start from the Beginning (A0) →",
            "resolved_image": "course-options/start-from-beginning.jpg",
        },
        "take_test": {
            "card_key": "take_test", "section_group": "start",
            "badge_text": "🎯 LEVEL ASSESSMENT (A0–C1)",
            "title": "Start by Taking a Placement Test",
            "description": "Already know some English? Take our interactive assessment to discover your exact English level and unlock matching schedules.",
            "perks_list": [
                "Evaluates Reading, Grammar, Vocabulary, Listening & Speaking",
                "Instant level recommendation (A0, A1, A2, B1, B2, or C1)",
                "Automatically unlocks courses & schedules for your level",
            ],
            "cta_text": "Start by Taking a Test →",
            "resolved_image": "course-options/take-a-test.jpg",
        },
        "inclass_individual": {
            "card_key": "inclass_individual", "section_group": "kind",
            "badge_text": "Private 1-to-1 Personalized Coaching",
            "title": "Individual Lessons (1-to-1)",
            "description": "Private one-to-one in-class instruction tailored 100% to your learning speed, personal goals, and schedule.",
            "perks_list": ["Dedicated teacher attention & customized pacing", "Flexible morning, afternoon, or evening slots"],
            "cta_text": "Choose Individual →",
            "resolved_image": f"course-options/{cat}-inclass-individual.jpg",
        },
        "inclass_group": {
            "card_key": "inclass_group", "section_group": "kind",
            "badge_text": "Interactive Small-Group Sessions",
            "title": "Group Classes",
            "description": "Learn English with other students in a friendly, interactive classroom at ELI Institute Biskra.",
            "perks_list": ["Engaging pair-work, role-plays & team discussions", "Structured weekly sessions (14–18 students max)"],
            "cta_text": "Choose Group →",
            "resolved_image": f"course-options/{cat}-inclass-group.jpg",
        },
        "live_individual": {
            "card_key": "live_individual", "section_group": "kind",
            "badge_text": "Private 1-to-1 Live Mentoring",
            "title": "Live Individual Lessons (1-to-1)",
            "description": "One-to-one live online English sessions with focused teacher attention from anywhere.",
            "perks_list": ["100% focused teacher feedback & custom pacing", "Ideal for accelerated progress & busy schedules"],
            "cta_text": "Choose Individual →",
            "resolved_image": "course-options/live-individual.jpg",
        },
        "live_group": {
            "card_key": "live_group", "section_group": "kind",
            "badge_text": "Interactive Live Group Classes",
            "title": "Live Group Classes",
            "description": "Join interactive live online English lessons with fellow students and an ELI teacher.",
            "perks_list": ["Live real-time conversation & interactive speaking rooms", "Afternoon & Evening cohorts available"],
            "cta_text": "Choose Group →",
            "resolved_image": "course-options/live-group.jpg",
        },
    }
    try:
        with get_db() as conn:
            rows = conn.execute("SELECT * FROM journey_option_cards").fetchall()
        for r in rows:
            d = dict(r)
            k = d["card_key"]
            if k in defaults:
                merged = dict(defaults[k])
                merged.update({col: val for col, val in d.items() if val is not None})
                perks_raw = (d.get("perks_text") or "").splitlines()
                merged["perks_list"] = [p.strip() for p in perks_raw if p.strip()] or defaults[k]["perks_list"]
                # Resolve image: category-specific image (adults/teens/kids) for format and kind cards, else image_path
                img = ""
                if k in {"online", "in-class", "live", "inclass_individual", "inclass_group", "live_individual", "live_group"}:
                    cat_col = f"{cat}_image"
                    img = (d.get(cat_col) or "").strip() or (d.get("image_path") or "").strip()
                else:
                    img = (d.get("image_path") or "").strip()
                if img:
                    merged["resolved_image"] = img
                defaults[k] = merged
    except Exception:
        pass
    return defaults


def get_notification_template(event_key):
    """Fetch a customizable email/chat notification template by its event_key."""
    try:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM notification_templates WHERE event_key = ?", (event_key,)).fetchone()
            if row:
                return dict(row)
    except Exception:
        pass
    return None


def render_notification_template(event_key, context_vars=None):
    """Format the customizable email subject, HTML body, and chat message for `event_key` using `context_vars`."""
    context_vars = context_vars or {}
    tpl = get_notification_template(event_key)
    if not tpl:
        return {"send_email": True, "send_chat": True, "email_subject": "", "email_html": "", "chat_message": ""}

    def _safe_replace(text):
        res = str(text or "")
        for k, v in context_vars.items():
            res = res.replace("{" + str(k) + "}", str(v if v is not None else ""))
        return res

    subj = _safe_replace(tpl.get("email_subject", ""))
    raw_body = _safe_replace(tpl.get("email_body", ""))
    chat_msg = _safe_replace(tpl.get("chat_message", ""))

    event_theme_map = {
        "schedule_registration": ("celebration", "🎉 WELCOME TO ELI INSTITUTE · REGISTRATION CONFIRMED"),
        "online_registration": ("celebration", "🎉 WELCOME TO ELI INSTITUTE · ONLINE COURSE REGISTERED"),
        "payment_approved_online": ("celebration", "🔓 PAYMENT CONFIRMED · ONLINE COURSE UNLOCKED"),
        "payment_approved_schedule": ("celebration", "🔓 PAYMENT CONFIRMED · GROUP SCHEDULE UNLOCKED"),
        "meet_link_ready": ("classroom", "🎥 LIVE GOOGLE MEET CLASSROOM LINK READY"),
        "waitlist_seat_opened": ("celebration", "🎉 SEAT AVAILABLE NOW · PRIORITY WAITING LIST"),
        "manual_student_registration": ("celebration", "🎓 OFFICIAL STUDENT ENROLLMENT & LOGIN CREDENTIALS"),
        "voucher_offer_claimed": ("voucher", "🎁 EXCLUSIVE ELI INSTITUTE DISCOUNT VOUCHER"),
        "teacher_welcome_registration": ("classroom", "👨‍🏫 WELCOME TO THE ELI ACADEMIC TEAM · INSTRUCTOR WORKSPACE"),
    }
    ev_theme, ev_badge = event_theme_map.get(event_key, ("auto", ""))
    email_html = build_eli_unified_email_html(
        subject=subj,
        body_html_or_text=raw_body,
        theme=ev_theme,
        badge_text=ev_badge,
        use_cid_logo=True,
    )
    return {
        "send_email": bool(tpl.get("send_email", 1)),
        "send_chat": bool(tpl.get("send_chat", 1)),
        "email_subject": subj,
        "email_html": email_html,
        "email_plain": raw_body,
        "chat_message": chat_msg,
    }


def format_custom_campaign_text(template_text, context_vars=None):
    """Safely replace {placeholders} in a custom email subject, body, or chat message."""
    context_vars = context_vars or {}
    res = str(template_text or "")
    defaults = {
        "student_name": context_vars.get("student_name") or "Student",
        "teacher_name": context_vars.get("teacher_name") or context_vars.get("student_name") or "Instructor",
        "course_name": context_vars.get("course_name") or "ELI English Program",
        "level": context_vars.get("level") or "A0",
        "format": context_vars.get("format") or "In-Class / Online",
        "group_name": context_vars.get("group_name") or "Group 01",
        "days": context_vars.get("days") or "",
        "time": context_vars.get("time") or "",
        "start_date": context_vars.get("start_date") or "",
        "meet_url": context_vars.get("meet_url") or "",
        "login_url": context_vars.get("login_url") or "/student/login",
        "site_url": context_vars.get("site_url") or "",
        "hub_url": context_vars.get("hub_url") or "",
        "username": context_vars.get("username") or "",
        "password": context_vars.get("password") or "",
        "voucher_code": context_vars.get("voucher_code") or "ELI-OFFER",
        "offer_title": context_vars.get("offer_title") or "Special ELI Offer",
    }
    merged = {**defaults, **{k: (v if v is not None else "") for k, v in context_vars.items()}}
    for k, v in merged.items():
        res = res.replace("{" + str(k) + "}", str(v))
    return res


def resolve_campaign_recipients(conn, campaign):
    """Fetch matching recipients (email, student_name, course_name, level, group_name, days, time, booking_id, online_reg_id) based on campaign filters."""
    aud = (campaign.get("target_audience") or "all_students").strip()
    cat = (campaign.get("target_category") or "all").strip().lower()
    fmt = (campaign.get("target_format") or "all").strip().lower()
    lvl = (campaign.get("target_level") or "all").strip().upper()
    grp = (campaign.get("target_group") or "all").strip()
    custom_em = (campaign.get("custom_recipient_email") or "").strip()

    recipients = []
    seen_targets = set()

    if aud == "custom_email":
        for raw_em in re.split(r"[,;\s]+", custom_em):
            em = raw_em.strip()
            if em and "@" in em and em.lower() not in seen_targets:
                seen_targets.add(em.lower())
                # Check if this email belongs to a known student so we can populate their name & chat box
                st_row = conn.execute(
                    """SELECT id, full_name FROM student_accounts WHERE LOWER(TRIM(contact_email))=LOWER(?) OR LOWER(TRIM(email))=LOWER(?) LIMIT 1""",
                    (em, em),
                ).fetchone()
                recipients.append({
                    "email": em,
                    "student_name": st_row["full_name"] if st_row else "Student",
                    "course_name": "ELI English Course",
                    "level": "A0",
                    "format": "ELI Program",
                    "group_name": "",
                    "days": "",
                    "time": "",
                    "start_date": "",
                    "meet_url": "",
                    "booking_id": None,
                    "online_reg_id": None,
                    "student_account_id": st_row["id"] if st_row else None,
                })
        return recipients

    if aud == "teachers":
        rows = conn.execute("SELECT id, full_name, email, categories_taught, groups_taught, levels_taught, username FROM teacher_accounts WHERE active=1").fetchall()
        for r in rows:
            em = (r["email"] or "").strip()
            if em and "@" in em:
                recipients.append({
                    "email": em,
                    "student_name": r["full_name"],
                    "teacher_name": r["full_name"],
                    "course_name": r["categories_taught"] or "English Program",
                    "level": r["levels_taught"] or "A0–C1",
                    "format": "Instructor",
                    "group_name": r["groups_taught"] or "Group 01",
                    "days": "",
                    "time": "",
                    "start_date": "",
                    "meet_url": "",
                    "booking_id": None,
                    "online_reg_id": None,
                    "teacher_id": r["id"],
                })
        return recipients

    if aud == "waiting_list":
        rows = conn.execute(
            """SELECT w.*, s.group_number, s.schedule_label, s.course_title, s.category, s.level, s.course_type, s.days, s.start_time, s.end_time
               FROM schedule_waiting_list w
               JOIN course_schedules s ON s.id = w.schedule_id
               WHERE w.status = 'waiting'"""
        ).fetchall()
        for r in rows:
            em = (r["email"] or "").strip()
            if not em or "@" not in em:
                continue
            if cat != "all" and (r["category"] or "").lower() != cat:
                continue
            if lvl != "ALL" and (r["level"] or "").upper() != lvl:
                continue
            g_label = f"Group {int(r['group_number'] or 1):02d}"
            if grp != "all" and g_label != grp:
                continue
            recipients.append({
                "email": em,
                "student_name": r["full_name"],
                "course_name": r["course_title"] or r["schedule_label"] or "English Course",
                "level": r["level"] or "A0",
                "format": r["course_type"] or "In-Class",
                "group_name": g_label,
                "days": r["days"] or "",
                "time": f"{r['start_time'] or ''}{('–' + r['end_time']) if r['end_time'] else ''}",
                "start_date": "",
                "meet_url": "",
                "booking_id": None,
                "online_reg_id": None,
            })
        return recipients

    # Students in In-Class / Live schedules (course_bookings)
    if fmt in ("all", "in-class", "live"):
        q = """SELECT b.id AS booking_id, b.student_account_id, b.full_name,
                      COALESCE(NULLIF(TRIM(b.email),''), a.contact_email) AS email,
                      b.payment_status, s.category, s.level, s.course_type, s.course_title, s.schedule_label,
                      s.group_number, s.days, s.start_time, s.end_time, s.start_date, s.meet_link
               FROM course_bookings b
               JOIN course_schedules s ON s.id = b.schedule_id
               LEFT JOIN student_accounts a ON a.id = b.student_account_id"""
        for r in conn.execute(q).fetchall():
            em = (r["email"] or "").strip()
            r_fmt = (r["course_type"] or "in-class").strip().lower()
            if fmt != "all" and r_fmt != fmt:
                continue
            if cat != "all" and (r["category"] or "").strip().lower() != cat:
                continue
            if lvl != "ALL" and (r["level"] or "").strip().upper() != lvl:
                continue
            g_label = f"Group {int(r['group_number'] or 1):02d}"
            if grp != "all" and g_label != grp:
                continue
            is_paid = (r["payment_status"] or "").strip().lower() in ("paid", "approved")
            if aud == "unpaid_students" and is_paid:
                continue
            if aud == "paid_students" and not is_paid:
                continue
            recipients.append({
                "email": em,
                "student_name": r["full_name"],
                "course_name": r["course_title"] or r["schedule_label"] or "English Course",
                "level": r["level"] or "A0",
                "format": "Live Online" if r_fmt == "live" else "In-Class",
                "group_name": g_label,
                "days": r["days"] or "",
                "time": f"{r['start_time'] or ''}{('–' + r['end_time']) if r['end_time'] else ''}",
                "start_date": r["start_date"] or "",
                "meet_url": r["meet_link"] or "",
                "booking_id": r["booking_id"],
                "online_reg_id": None,
                "student_account_id": r["student_account_id"],
            })

    # Students in Self-Paced Online courses (online_course_registrations)
    if fmt in ("all", "online") and grp == "all":
        q_on = """SELECT r.id AS online_reg_id, r.student_account_id, a.full_name,
                         COALESCE(NULLIF(TRIM(r.contact_email),''), a.contact_email) AS email,
                         r.payment_status, r.category, r.level, c.title AS course_title
                  FROM online_course_registrations r
                  JOIN student_accounts a ON a.id = r.student_account_id
                  JOIN managed_courses c ON c.id = r.course_id"""
        for r in conn.execute(q_on).fetchall():
            em = (r["email"] or "").strip()
            if cat != "all" and (r["category"] or "").strip().lower() != cat:
                continue
            if lvl != "ALL" and (r["level"] or "").strip().upper() != lvl:
                continue
            is_paid = (r["payment_status"] or "").strip().lower() in ("paid", "approved")
            if aud == "unpaid_students" and is_paid:
                continue
            if aud == "paid_students" and not is_paid:
                continue
            recipients.append({
                "email": em,
                "student_name": r["full_name"],
                "course_name": r["course_title"] or "Online English Course",
                "level": r["level"] or "A0",
                "format": "Online Course",
                "group_name": "Self-Paced Online",
                "days": "Flexible",
                "time": "24/7 Access",
                "start_date": "",
                "meet_url": "",
                "booking_id": None,
                "online_reg_id": r["online_reg_id"],
                "student_account_id": r["student_account_id"],
            })

    return recipients


def execute_custom_email_campaign(campaign_id):
    """Execute a custom email campaign immediately or when its scheduled time arrives, sending emails & optional chat messages."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_db() as conn:
        row = conn.execute("SELECT * FROM custom_email_campaigns WHERE id = ?", (int(campaign_id),)).fetchone()
        if not row:
            return 0, 0
        camp = dict(row)
        recipients = resolve_campaign_recipients(conn, camp)
        email_queue = []
        chat_sent = 0
        for rec in recipients:
            subj = format_custom_campaign_text(camp.get("email_subject", ""), rec)
            raw_body = format_custom_campaign_text(camp.get("email_body", ""), rec)
            chat_txt = format_custom_campaign_text(camp.get("chat_message", "") or camp.get("email_body", ""), rec)
            if rec.get("email") and "@" in rec.get("email", ""):
                html_body = build_eli_unified_email_html(
                    subject=subj,
                    body_html_or_text=raw_body,
                    theme=camp.get("email_theme") or "celebration",
                    badge_text=f"✦ ELI INSTITUTE · {(camp.get('title') or 'OFFICIAL MESSAGE').upper()[:50]}",
                    use_cid_logo=True,
                )
                email_queue.append((rec["email"], subj, html_body, raw_body))

            if camp.get("send_chat") and chat_txt.strip():
                if rec.get("booking_id") or rec.get("online_reg_id"):
                    conn.execute(
                        """INSERT INTO student_messages
                           (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                           VALUES (?, ?, ?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                        (rec.get("booking_id"), rec.get("online_reg_id"), rec.get("student_account_id"), chat_txt.strip()[:2000], now_str),
                    )
                    chat_sent += 1
                elif rec.get("teacher_id"):
                    conn.execute(
                        """INSERT INTO teacher_admin_messages
                           (teacher_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_teacher, created_at)
                           VALUES (?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                        (rec.get("teacher_id"), chat_txt.strip()[:2000], now_str),
                    )
                    chat_sent += 1

        new_sent_total = int(camp.get("sent_count") or 0) + max(len(email_queue), chat_sent)
        new_status = "active_rule" if camp.get("trigger_type") == "event" else "sent"
        conn.execute(
            """UPDATE custom_email_campaigns
               SET status=?, sent_count=?, last_sent_at=?
               WHERE id=?""",
            (new_status, new_sent_total, now_str, int(campaign_id)),
        )
        conn.commit()

    emails_sent = 0
    for em_to, em_subj, em_html, em_plain in email_queue:
        send_eli_email(to_email=em_to, subject=em_subj, html_body=em_html, plain_body=em_plain, theme=camp.get("email_theme") or "celebration")
        emails_sent += 1

    return emails_sent, chat_sent


def process_due_scheduled_campaigns():
    """Check if any scheduled custom email campaigns have reached their scheduled_at timestamp and send them automatically."""
    now_iso_min = datetime.now().strftime("%Y-%m-%dT%H:%M")
    now_space_min = datetime.now().strftime("%Y-%m-%d %H:%M")
    due_ids = []
    try:
        with get_db() as conn:
            rows = conn.execute(
                """SELECT id, scheduled_at FROM custom_email_campaigns
                   WHERE active = 1 AND trigger_type = 'scheduled' AND status = 'scheduled' AND scheduled_at != ''"""
            ).fetchall()
            for r in rows:
                sched_val = (r["scheduled_at"] or "").strip().replace(" ", "T")[:16]
                if sched_val and sched_val <= now_iso_min:
                    due_ids.append(r["id"])
    except Exception:
        return 0
    count = 0
    for cid in due_ids:
        try:
            execute_custom_email_campaign(cid)
            count += 1
        except Exception:
            pass
    return count


def get_matching_custom_event_campaigns(event_key, context_vars=None):
    """Return rendered custom event rules configured by Admin for `event_key` matching the student's category/format/level/group."""
    context_vars = context_vars or {}
    results = []
    try:
        with get_db() as conn:
            rows = conn.execute(
                """SELECT * FROM custom_email_campaigns
                   WHERE active = 1 AND trigger_type = 'event' AND trigger_event = ?""",
                (event_key,),
            ).fetchall()
            for r in rows:
                c = dict(r)
                cat_filter = (c.get("target_category") or "all").strip().lower()
                fmt_filter = (c.get("target_format") or "all").strip().lower()
                lvl_filter = (c.get("target_level") or "all").strip().upper()
                grp_filter = (c.get("target_group") or "all").strip()

                ctx_cat = str(context_vars.get("category") or "").strip().lower()
                ctx_fmt = str(context_vars.get("format") or "").strip().lower()
                ctx_lvl = str(context_vars.get("level") or "").strip().upper()
                ctx_grp = str(context_vars.get("group_name") or "").strip()

                if cat_filter != "all" and ctx_cat and cat_filter not in ctx_cat:
                    continue
                if fmt_filter != "all" and ctx_fmt and fmt_filter not in ctx_fmt:
                    continue
                if lvl_filter != "ALL" and ctx_lvl and lvl_filter != ctx_lvl:
                    continue
                if grp_filter != "all" and ctx_grp and grp_filter not in ctx_grp:
                    continue

                subj = format_custom_campaign_text(c.get("email_subject", ""), context_vars)
                raw_body = format_custom_campaign_text(c.get("email_body", ""), context_vars)
                chat_txt = format_custom_campaign_text(c.get("chat_message", "") or c.get("email_body", ""), context_vars)
                html_body = build_eli_unified_email_html(
                    subject=subj,
                    body_html_or_text=raw_body,
                    theme=c.get("email_theme") or "celebration",
                    badge_text=f"✦ ELI INSTITUTE · {(c.get('title') or 'NOTIFICATION').upper()[:50]}",
                    use_cid_logo=True,
                )
                results.append({
                    "id": c["id"],
                    "title": c["title"],
                    "email_subject": subj,
                    "email_html": html_body,
                    "email_plain": raw_body,
                    "send_chat": bool(c.get("send_chat", 0)),
                    "chat_message": chat_txt,
                })
                conn.execute(
                    "UPDATE custom_email_campaigns SET sent_count = COALESCE(sent_count, 0) + 1, last_sent_at = ? WHERE id = ?",
                    (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), c["id"]),
                )
            if results:
                conn.commit()
    except Exception:
        pass
    return results


def get_teacher_portal_settings():
    """Return the Teacher Portal settings (visibility of Teacher button in header, self-registration toggle, default permissions)."""
    try:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM teacher_portal_settings WHERE id = 1").fetchone()
            if row:
                return dict(row)
    except Exception:
        pass
    return {
        "show_teacher_button": 1,
        "teacher_button_text": "Teacher",
        "allow_teacher_registration": 1,
        "default_perm_view_groups": 1,
        "default_perm_view_students": 1,
        "default_perm_manage_meet": 1,
        "default_perm_chat_students": 1,
        "default_perm_manage_lessons": 0,
        "default_perm_view_tests": 0,
    }


def get_chargily_settings():
    """Return Chargily Pay V2 settings & flexible pricing configuration."""
    defaults = {
        "enabled": 1,
        "mode": "test",
        "public_key": "test_pk_gAh7Sxl5zwiu4JXZjvr8K26LCknO1RU9U2mAFbDR",
        "secret_key": "test_sk_7xQxzoHgwVP6cJR4KhEkqRSaBpmpKyFlqp5Bf05r",
        "default_inclass_price": 6000,
        "default_inclass_original_price": 0,
        "default_inclass_monthly_price": 3000,
        "inclass_hours_text": "40 Hours · 2.5 Months",
        "inclass_price_note": "Group Course",
        "default_inclass_vip_price": 12000,
        "default_inclass_vip_original_price": 0,
        "default_inclass_vip_monthly_price": 0,
        "inclass_vip_session_price": 1500,
        "inclass_vip_hours_text": "Flexible Hours (Per Session or Package)",
        "inclass_vip_price_note": "20% OFF for 40+ Hours Package",
        "default_live_price": 6000,
        "default_live_original_price": 0,
        "default_live_monthly_price": 3000,
        "live_hours_text": "40 Hours · 2.5 Months",
        "live_price_note": "Live Interactive Group",
        "default_live_vip_price": 10000,
        "default_live_vip_original_price": 0,
        "default_live_vip_monthly_price": 0,
        "live_vip_session_price": 1200,
        "live_vip_hours_text": "Flexible Hours (Per Session or Package)",
        "live_vip_price_note": "20% OFF for 40+ Hours Package",
        "default_online_price": 4500,
        "default_online_original_price": 0,
        "usd_rate": 135.0,
        "eur_rate": 145.0,
        "show_visa_payment": 0,
        "currency": "dzd",
    }
    try:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM chargily_settings WHERE id = 1").fetchone()
            if row:
                d = dict(defaults)
                d.update({k: v for k, v in dict(row).items() if v is not None})
                return d
    except Exception:
        pass
    return defaults


def get_schedule_pricing_details(schedule):
    """Compute flexible pricing breakdown for an In-Class or Live schedule:
    - When a discount is active (original_price_dzd > price_dzd), BOTH the Original Price (e.g. 2.5 months) AND the Monthly Price (in parentheses) are crossed out together, and the new discounted price is highlighted!
    - Supports Per-Session price (for VIP 1-to-1), Study Hours / Duration text (e.g. '40 Hours · 2.5 Months'), and Promo/Discount notes (e.g. '20% OFF for 40+ Hours').
    """
    cfg = get_chargily_settings()
    is_live = str(schedule.get("course_type") or "").strip().lower() == "live"
    is_vip = str(schedule.get("schedule_kind") or "group").strip().lower() == "individual"

    if is_live and is_vip:
        base_price = int(cfg.get("default_live_vip_price") or 10000)
        orig_price = int(cfg.get("default_live_vip_original_price") or 0)
        monthly_price = int(cfg.get("default_live_vip_monthly_price") or 0)
        session_price = int(cfg.get("live_vip_session_price") or 0)
        hours_text = (cfg.get("live_vip_hours_text") or "Flexible Hours").strip()
        note = (cfg.get("live_vip_price_note") or "").strip()
        track_label = "Live VIP 1-to-1"
    elif is_live:
        base_price = int(cfg.get("default_live_price") or 6000)
        orig_price = int(cfg.get("default_live_original_price") or 0)
        monthly_price = int(cfg.get("default_live_monthly_price") or 0)
        session_price = 0
        hours_text = (cfg.get("live_hours_text") or "40 Hours · 2.5 Months").strip()
        note = (cfg.get("live_price_note") or "").strip()
        track_label = "Live Group"
    elif is_vip:
        base_price = int(cfg.get("default_inclass_vip_price") or 12000)
        orig_price = int(cfg.get("default_inclass_vip_original_price") or 0)
        monthly_price = int(cfg.get("default_inclass_vip_monthly_price") or 0)
        session_price = int(cfg.get("inclass_vip_session_price") or 0)
        hours_text = (cfg.get("inclass_vip_hours_text") or "Flexible Hours").strip()
        note = (cfg.get("inclass_vip_price_note") or "").strip()
        track_label = "In-Class VIP 1-to-1"
    else:
        base_price = int(cfg.get("default_inclass_price") or 6000)
        orig_price = int(cfg.get("default_inclass_original_price") or 0)
        monthly_price = int(cfg.get("default_inclass_monthly_price") or 0)
        session_price = 0
        hours_text = (cfg.get("inclass_hours_text") or "40 Hours · 2.5 Months").strip()
        note = (cfg.get("inclass_price_note") or "").strip()
        track_label = "In-Class Group"

    # Allow optional per-schedule custom overrides if set
    if int(schedule.get("custom_price_dzd") or 0) > 0:
        base_price = int(schedule["custom_price_dzd"])
    if int(schedule.get("custom_original_price_dzd") or 0) > 0:
        orig_price = int(schedule["custom_original_price_dzd"])
    if int(schedule.get("custom_monthly_price_dzd") or 0) > 0:
        monthly_price = int(schedule["custom_monthly_price_dzd"])
    if int(schedule.get("custom_session_price_dzd") or 0) > 0:
        session_price = int(schedule["custom_session_price_dzd"])
    if (schedule.get("custom_hours_text") or "").strip():
        hours_text = schedule["custom_hours_text"].strip()
    if (schedule.get("custom_price_note") or "").strip():
        note = schedule["custom_price_note"].strip()

    usd_rate = max(1.0, float(cfg.get("usd_rate") or 135.0))
    eur_rate = max(1.0, float(cfg.get("eur_rate") or 145.0))
    has_discount = orig_price > base_price
    discount_pct = round(((orig_price - base_price) / orig_price) * 100) if has_discount else 0

    return {
        "price_dzd": base_price,
        "original_price_dzd": orig_price if has_discount else 0,
        "monthly_price_dzd": monthly_price if monthly_price > 0 else 0,
        "session_price_dzd": session_price if session_price > 0 else 0,
        "hours_text": hours_text,
        "has_discount": has_discount,
        "discount_pct": discount_pct,
        "note": note,
        "track_label": track_label,
        "price_usd": round(base_price / usd_rate, 2),
        "original_usd": round(orig_price / usd_rate, 2) if has_discount else 0,
        "monthly_usd": round(monthly_price / usd_rate, 2) if monthly_price > 0 else 0,
        "session_usd": round(session_price / usd_rate, 2) if session_price > 0 else 0,
        "price_eur": round(base_price / eur_rate, 2),
        "original_eur": round(orig_price / eur_rate, 2) if has_discount else 0,
        "monthly_eur": round(monthly_price / eur_rate, 2) if monthly_price > 0 else 0,
        "session_eur": round(session_price / eur_rate, 2) if session_price > 0 else 0,
    }


def get_online_course_pricing_details(course):
    """Compute flexible pricing breakdown for an Online Course (supports strikethrough original + monthly price, per-session price, hours text, and USD/EUR)."""
    cfg = get_chargily_settings()
    base_price = int(course.get("price_dzd") or cfg.get("default_online_price") or 4500)
    orig_price = int(course.get("original_price_dzd") or cfg.get("default_online_original_price") or 0)
    monthly_price = int(course.get("monthly_price_dzd") or 0)
    session_price = int(course.get("session_price_dzd") or 0)
    hours_text = (course.get("hours_text") or "40 Hours").strip()
    note = (course.get("price_note") or "").strip()

    usd_rate = max(1.0, float(cfg.get("usd_rate") or 135.0))
    eur_rate = max(1.0, float(cfg.get("eur_rate") or 145.0))
    has_discount = orig_price > base_price
    discount_pct = round(((orig_price - base_price) / orig_price) * 100) if has_discount else 0

    return {
        "price_dzd": base_price,
        "original_price_dzd": orig_price if has_discount else 0,
        "monthly_price_dzd": monthly_price if monthly_price > 0 else 0,
        "session_price_dzd": session_price if session_price > 0 else 0,
        "hours_text": hours_text,
        "has_discount": has_discount,
        "discount_pct": discount_pct,
        "note": note,
        "price_usd": round(base_price / usd_rate, 2),
        "original_usd": round(orig_price / usd_rate, 2) if has_discount else 0,
        "monthly_usd": round(monthly_price / usd_rate, 2) if monthly_price > 0 else 0,
        "session_usd": round(session_price / usd_rate, 2) if session_price > 0 else 0,
        "price_eur": round(base_price / eur_rate, 2),
        "original_eur": round(orig_price / eur_rate, 2) if has_discount else 0,
        "monthly_eur": round(monthly_price / eur_rate, 2) if monthly_price > 0 else 0,
        "session_eur": round(session_price / eur_rate, 2) if session_price > 0 else 0,
    }


def create_chargily_v2_checkout(source_table, record_id, student_name, student_email, student_phone, course_title, payment_method, amount_dzd, host_url):
    """Create a Chargily Pay V2 Checkout session for Edahabia/CIB or Visa/Mastercard.
    Returns (ok: bool, checkout_url_or_error: str, checkout_id: str).
    """
    import urllib.request
    import urllib.error
    cfg = get_chargily_settings()
    secret_key = (cfg.get("secret_key") or "").strip()
    if not cfg.get("enabled") or not secret_key:
        return False, "Chargily Pay is not enabled or Secret Key is not configured yet.", ""

    mode = (cfg.get("mode") or "test").strip().lower()
    base_api = "https://pay.chargily.net/test/api/v2" if mode == "test" else "https://pay.chargily.net/api/v2"
    endpoint = f"{base_api}/checkouts"

    # Chargily Pay V2 payment_method: 'edahabia' (Edahabia / CIB) or 'cib' or 'chargily_app'
    # Note: In Chargily Pay V2, 'edahabia' or 'cib' are standard; if Visa is enabled on the merchant account, omitting or passing the method works seamlessly.
    chargily_pm = "edahabia" if payment_method == "edahabia" else ("cib" if payment_method == "cib" else "cib")
    amount_int = max(100, int(amount_dzd or 4500))

    clean_host = host_url.rstrip("/")
    success_url = f"{clean_host}/chargily/return?status=success&source_table={source_table}&record_id={record_id}"
    failure_url = f"{clean_host}/chargily/return?status=failed&source_table={source_table}&record_id={record_id}"
    webhook_url = f"{clean_host}/chargily/webhook"

    payload = {
        "amount": amount_int,
        "currency": "dzd",
        "success_url": success_url,
        "failure_url": failure_url,
        "webhook_endpoint": webhook_url,
        "description": f"ELI Institute — {course_title} ({student_name})"[:240],
        "locale": "en",
        "metadata": {
            "source_table": str(source_table),
            "record_id": str(record_id),
            "student_name": str(student_name)[:100],
            "payment_method": str(payment_method),
        },
    }
    if payment_method in {"edahabia", "cib"}:
        payload["payment_method"] = payment_method

    req_data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=req_data,
        headers={
            "Authorization": f"Bearer {secret_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "ELI-Institute-Biskra/2.0",
        },
        method="POST",
    )
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            resp_body = resp.read().decode("utf-8")
            data = json.loads(resp_body)
            checkout_url = data.get("checkout_url") or ""
            checkout_id = str(data.get("id") or "")
            if checkout_url:
                with get_db() as conn:
                    conn.execute(
                        """INSERT INTO chargily_transactions
                           (checkout_id, source_table, record_id, student_name, payment_method, amount_dzd, status, checkout_url, created_at, updated_at)
                           VALUES (?, ?, ?, ?, ?, ?, 'pending', ?, ?, ?)""",
                        (checkout_id, source_table, int(record_id), student_name[:120], payment_method, amount_int, checkout_url, now_str, now_str),
                    )
                    conn.commit()
                return True, checkout_url, checkout_id
            return False, "No checkout_url returned by Chargily API.", ""
    except urllib.error.HTTPError as e:
        try:
            err_txt = e.read().decode("utf-8")[:300]
        except Exception:
            err_txt = str(e)
        return False, f"Chargily API Error ({e.code}): {err_txt}", ""
    except Exception as e:
        return False, f"Connection error: {str(e)[:200]}", ""



def get_events_page_settings():
    """Return all Admin-editable settings for the public News & Events page."""
    defaults = {
        "hero_pill": "ELI INSTITUTE · COMMUNITY & UPDATES",
        "hero_title": "News, Workshops & Institute Events",
        "hero_subtitle": "Stay connected with our latest course launches, speaking clubs, cultural workshops, and student celebrations at ELI Institute Biskra.",
        "badge_1": "🎓 Academic Announcements",
        "badge_2": "🗣️ Speaking Clubs & Workshops",
        "badge_3": "🏆 Student Milestones",
        "show_filter_tabs": 1,
        "show_search_bar": 1,
        "show_instagram_banner": 1,
        "banner_kicker": "NEVER MISS A MOMENT",
        "banner_title": "Follow ELI Institute on Instagram",
        "banner_subtitle": "See daily classroom highlights, student stories, reels, and instant event reminders on our official page.",
        "banner_cta_text": "Follow @elibiskra ↗",
        "banner_cta_url": "https://www.instagram.com/elibiskra/",
    }
    try:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM events_page_settings WHERE id = 1").fetchone()
            if row:
                d = dict(defaults)
                d.update({k: v for k, v in dict(row).items() if v is not None})
                return d
    except Exception:
        pass
    return defaults


def get_push_notification_settings():
    """Return global and role-based web/phone push notification settings controlled by Admin."""
    defaults = {
        "global_push_enabled": 1,
        "admin_push_enabled": 1,
        "student_push_enabled": 1,
        "teacher_push_enabled": 1,
        "play_sound": 1,
    }
    try:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM push_notification_settings WHERE id = 1").fetchone()
            if row:
                d = dict(defaults)
                d.update({k: v for k, v in dict(row).items() if v is not None})
                return d
    except Exception:
        pass
    return defaults


def get_logged_in_student():
    """Return the currently signed-in active student dict (or Admin impersonation preview)."""
    sid = session.get("student_account_id")
    if not sid:
        return None
    try:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM student_accounts WHERE id = ?", (sid,)).fetchone()
            if row:
                st = dict(row)
                if int(st.get("active", 1) or 0) == 0 and not session.get("admin_impersonating_student"):
                    session.pop("student_account_id", None)
                    return None
                if not session.get("admin_impersonating_student"):
                    now_s = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    conn.execute("UPDATE student_accounts SET last_seen_at=? WHERE id=?", (now_s, sid))
                    conn.commit()
                return st
    except Exception:
        pass
    return None


def get_logged_in_teacher():
    """Return the currently signed-in teacher dict if any."""
    tid = session.get("teacher_account_id")
    if not tid:
        return None
    try:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM teacher_accounts WHERE id = ? AND active = 1", (tid,)).fetchone()
            if row:
                return dict(row)
    except Exception:
        pass
    return None



PROTECTED_DEFAULT_STATIC_FILES = {
    "big-ben.jpg",
    "eli-logo.png",
    "eli-poster.png",
    "eli-skills.png",
    "hero-banner-art.png",
    "student-man.jpg",
    "test-adults.jpg",
    "test-teens.jpg",
    "test-kids.jpg",
    "course-options/adults-inclass.jpg",
    "course-options/adults-live.jpg",
    "course-options/adults-online.jpg",
    "course-options/teens-inclass.jpg",
    "course-options/teens-live.jpg",
    "course-options/teens-online.jpg",
    "course-options/kids-inclass.jpg",
    "course-options/kids-live.jpg",
    "course-options/kids-online.jpg",
    "course-options/adults-inclass-group.jpg",
    "course-options/adults-inclass-individual.jpg",
    "course-options/teens-inclass-group.jpg",
    "course-options/teens-inclass-individual.jpg",
    "course-options/kids-inclass-group.jpg",
    "course-options/kids-inclass-individual.jpg",
    "course-options/inclass-group.jpg",
    "course-options/inclass-individual.jpg",
    "course-options/live-group.jpg",
    "course-options/live-individual.jpg",
    "course-options/start-from-beginning.jpg",
    "course-options/take-a-test.jpg",
}


def delete_local_static_file(path_or_url):
    """Safely delete an uploaded media file from disk under static/ when its record is deleted or replaced.
    Built-in default theme images are protected and never deleted from disk.
    """
    if not path_or_url:
        return False
    raw = str(path_or_url).strip()
    if not raw or raw.startswith(("http://", "https://", "//")):
        return False
    if raw.startswith("/static/"):
        rel = raw[len("/static/"):]
    else:
        rel = raw.lstrip("/")
    rel = rel.split("?", 1)[0].split("#", 1)[0].strip().replace("\\", "/")
    if not rel or rel in PROTECTED_DEFAULT_STATIC_FILES:
        return False
    static_root = os.path.realpath(os.path.join(BASE_DIR, "static"))
    target_path = os.path.realpath(os.path.join(static_root, rel))
    if not target_path.startswith(static_root + os.sep):
        return False
    if os.path.isfile(target_path):
        try:
            os.remove(target_path)
            return True
        except OSError:
            return False
    return False



def compute_inclass_session_from_date(date_str=None):
    """Automatically compute the In-Class Session name in English from a registration date.
    ELI opens In-Class registration every 2 months:
      - Registered in Jan or Feb -> 'February <Year> Session'
      - Registered in Mar or Apr -> 'April <Year> Session'
      - Registered in May or Jun -> 'June <Year> Session'
      - Registered in Jul or Aug -> 'August <Year> Session'
      - Registered in Sep or Oct -> 'October <Year> Session'
      - Registered in Nov or Dec -> 'December <Year> Session'
    """
    dt = None
    if date_str:
        s = str(date_str).strip()
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y/%m/%d"):
            try:
                dt = datetime.strptime(s[:len(fmt) if fmt != "%Y-%m-%d %H:%M:%S" else 19], fmt)
                break
            except Exception:
                continue
    if dt is None:
        dt = datetime.now()
    month = dt.month
    year = dt.year
    bimonthly_map = {
        1: "February", 2: "February",
        3: "April",    4: "April",
        5: "June",     6: "June",
        7: "August",   8: "August",
        9: "October",  10: "October",
        11: "December", 12: "December",
    }
    session_month = bimonthly_map.get(month, "October")
    return f"{session_month} {year} Session"


def get_active_study_session():
    """Return the active In-Class Session name: checks if Admin set a custom current session in `study_sessions`, otherwise uses today's bimonthly session."""
    try:
        with get_db() as conn:
            row = conn.execute(
                "SELECT session_name FROM study_sessions WHERE active=1 AND is_current=1 ORDER BY id DESC LIMIT 1"
            ).fetchone()
            if row and (row["session_name"] or "").strip():
                return row["session_name"].strip()
    except Exception:
        pass
    return compute_inclass_session_from_date()


def get_hidden_study_sessions():
    """Return set of session names deleted/hidden by Admin."""
    try:
        with get_db() as conn:
            row = conn.execute("SELECT value FROM app_metadata WHERE key = 'hidden_study_sessions'").fetchone()
            if row and row["value"]:
                return {s.strip() for s in json.loads(row["value"]) if s.strip()}
    except Exception:
        pass
    return set()


def get_all_study_sessions():
    """Return all In-Class Session names (custom + booking + standard bimonthly), excluding any session deleted by Admin."""
    hidden_set = get_hidden_study_sessions()
    sessions_set = set()
    ordered = []
    try:
        with get_db() as conn:
            # 1. Custom sessions added by Admin in study_sessions table
            custom_rows = conn.execute(
                "SELECT session_name FROM study_sessions WHERE active=1 ORDER BY is_current DESC, id DESC"
            ).fetchall()
            for cr in custom_rows:
                sn = (cr["session_name"] or "").strip()
                if sn and sn not in hidden_set and sn not in sessions_set:
                    sessions_set.add(sn)
                    ordered.append(sn)

            # 2. Sessions from existing In-Class student bookings (either explicit session_name or computed from created_at)
            rows = conn.execute(
                """SELECT b.session_name, b.created_at
                   FROM course_bookings b
                   JOIN course_schedules s ON s.id = b.schedule_id
                   WHERE LOWER(TRIM(s.course_type)) = 'in-class'
                   ORDER BY b.created_at DESC"""
            ).fetchall()
            for r in rows:
                sname = (r["session_name"] or "").strip() or compute_inclass_session_from_date(r["created_at"])
                if sname and sname not in hidden_set and sname not in sessions_set:
                    sessions_set.add(sname)
                    ordered.append(sname)
    except Exception:
        pass
    # 3. Also include standard bimonthly sessions around the current year (unless deleted by Admin)
    curr_year = datetime.now().year
    for m_name in ("February", "April", "June", "August", "October", "December"):
        label = f"{m_name} {curr_year} Session"
        if label not in hidden_set and label not in sessions_set:
            sessions_set.add(label)
            ordered.append(label)
    return ordered


def page(title, content):
    # Keep one consistent admin navigation bar while swapping only the page content.
    admin_titles = {"Admin Dashboard", "Student Results", "Change Password", "Manage Questions", "Question Manager", "Manage News & Events", "Homepage Content Manager", "Why Choose ELI Video", "Course Schedules", "Manage Courses", "Manage Online Courses", "Manage Course Categories", "Manage Study Format & Starting Cards", "Manage Category Content", "Manage Schedules", "Course Payment Approvals", "Edit Student Information", "Course Curriculum", "Manage Contact Us & Inquiries", "Manage About & Site Content", "Manage Terms & Privacy Policy", "Manage Automated Messages & Emails", "Manage Teachers & Permissions", "Certificate Maker", "Chargily Payment Gateway"}
    if title in admin_titles or title.endswith("· Curriculum"):
        import re
        # Admin sub-pages historically embedded their own navigation. Remove it so the
        # shared navigation stays in one place and only the content panel changes.
        content = re.sub(r'<nav class="eli-admin-nav"[\s\S]*?</nav>', '', content, count=1)
        active = {
            "Admin Dashboard": "dashboard",
            "Student Results": "dashboard",
            "Edit Student Information": "dashboard",
            "Change Password": "password",
            "Manage Questions": "questions",
            "Question Manager": "questions",
            "Manage News & Events": "homepage",
            "Homepage Content Manager": "homepage",
            "Why Choose ELI Video": "homepage",
            "Course Schedules": "homepage",
            "Manage Schedules": "homepage",
            "Manage Courses": "homepage",
            "Manage Online Courses": "homepage",
            "Manage Course Categories": "homepage",
            "Manage Category Content": "homepage",
            "Course Payment Approvals": "homepage",
            "Course Curriculum": "homepage",
            "Manage Contact Us & Inquiries": "homepage",
            "Manage About & Site Content": "homepage",
            "Manage Terms & Privacy Policy": "homepage",
            "Manage Automated Messages & Emails": "homepage",
            "Manage Teachers & Permissions": "homepage",
            "Certificate Maker": "homepage",
            "Chargily Payment Gateway": "homepage",
        }.get(title, "homepage" if title.endswith("· Curriculum") else "dashboard")
        nav = render_template_string(r'''        <nav class="admin-workspace-nav" aria-label="Admin navigation">
          <a class="admin-workspace-tab {{ 'is-active' if active == 'dashboard' else '' }}" href="{{ url_for('admin') }}">👥 Students &amp; Dashboard</a>
          <a class="admin-workspace-tab {{ 'is-active' if active == 'homepage' else '' }}" href="{{ url_for('admin_homepage') }}">🎛️ Site, Courses &amp; Contact Manager</a>
          <a class="admin-workspace-tab {{ 'is-active' if active == 'questions' else '' }}" href="{{ url_for('admin_questions') }}">📝 Placement Questions</a>
          <a class="admin-workspace-tab {{ 'is-active' if active == 'password' else '' }}" href="{{ url_for('admin_change_password') }}">🔐 Change Password</a>
          <form method="post" action="{{ url_for('admin_logout') }}" class="admin-workspace-logout-form"><input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}"><button class="admin-workspace-tab admin-workspace-logout" type="submit">🚪 Log Out</button></form>
        </nav>
        <style>
          .admin-workspace-nav{position:sticky;top:0;z-index:500;display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding:14px 18px;margin:0 0 22px;border-radius:0 0 24px 24px;background:linear-gradient(110deg,#35145e,#512b88);box-shadow:0 12px 30px rgba(50,20,85,.24);backdrop-filter:blur(12px)}
          .admin-workspace-tab{display:inline-flex;align-items:center;justify-content:center;gap:7px;min-height:48px;padding:0 18px;border:1px solid transparent;border-radius:17px;background:rgba(117,73,165,.32);color:#fff;text-decoration:none;font:inherit;font-size:14px;font-weight:850;cursor:pointer;transition:background .16s ease,transform .16s ease,box-shadow .16s ease;white-space:nowrap}
          .admin-workspace-tab:hover{background:rgba(155,112,204,.45);transform:translateY(-1px)}
          .admin-workspace-tab.is-active{background:#ffdc00;color:#25103f;box-shadow:0 8px 18px rgba(255,220,0,.2)}
          .admin-workspace-logout-form{margin:0;margin-left:auto}.admin-workspace-logout{background:rgba(255,255,255,.1);border-color:rgba(255,255,255,.3)}
          .admin-workspace-logout:hover{background:rgba(255,255,255,.18)}
          @media(max-width:760px){.admin-workspace-nav{border-radius:0 0 18px 18px;padding:12px;gap:7px}.admin-workspace-tab{flex:1;min-height:42px;padding:0 10px;font-size:12px;white-space:normal}.admin-workspace-logout-form{margin-left:0;display:flex;flex:1}.admin-workspace-logout-form button{width:100%}}
        </style>
        ''', active=active, csrf_token_value=get_csrf_token())
        admin_confirm_modal = render_template_string(r"""
        <div id="admin-confirm-overlay" class="admin-confirm-overlay" aria-hidden="true">
          <div class="admin-confirm-dialog" role="dialog" aria-modal="true" aria-labelledby="admin-confirm-title" aria-describedby="admin-confirm-message">
            <button type="button" class="admin-confirm-close" id="admin-confirm-close" aria-label="Close confirmation">×</button>
            <div class="admin-confirm-brand">
              <div class="admin-confirm-icon"><span aria-hidden="true">🗑</span></div>
              <span class="admin-confirm-eyebrow">ELI ADMINISTRATION · SECURITY CHECK</span>
            </div>
            <h2 id="admin-confirm-title">Delete this item?</h2>
            <p id="admin-confirm-message">Are you sure you want to delete this item? This action will take effect immediately.</p>
            <div class="admin-confirm-note">
              <span class="admin-confirm-note-dot"></span>
              <span id="admin-confirm-note-text">Please verify that you selected the right item before confirming.</span>
            </div>
            <div class="admin-confirm-actions">
              <button type="button" class="btn confirm-cancel" id="admin-confirm-cancel">Keep item</button>
              <button type="button" class="btn confirm-delete" id="admin-confirm-yes"><span aria-hidden="true">🗑</span> <span id="admin-confirm-yes-label">Yes, delete</span></button>
            </div>
          </div>
        </div>
        <style>
          .admin-confirm-overlay{position:fixed;inset:0;background:rgba(28,13,44,.66);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);display:none;align-items:center;justify-content:center;padding:20px;z-index:999999}
          .admin-confirm-overlay.is-open{display:flex;animation:eliModalFade .22s ease-out}
          .admin-confirm-dialog{position:relative;width:min(100%,450px);overflow:hidden;background:linear-gradient(180deg,#ffffff 0%,#fdfaff 100%);border:1.5px solid #e7daf5;border-radius:28px;padding:32px 28px 26px;text-align:center;box-shadow:0 30px 95px rgba(28,10,50,.38);animation:eliModalPop .26s cubic-bezier(.2,.8,.2,1);font-family:inherit}
          .admin-confirm-dialog:before{content:"";position:absolute;left:0;right:0;top:0;height:6px;background:linear-gradient(90deg,#47257A,#a20a3b,#ffde00)}
          .admin-confirm-close{position:absolute;right:15px;top:14px;width:36px;height:36px;border:1px solid #eadff4;border-radius:12px;background:#f6f0fc;color:#5d2d86;font-size:22px;line-height:1;cursor:pointer;display:grid;place-items:center;transition:all .18s ease}
          .admin-confirm-close:hover{background:#47257A;color:#fff;transform:rotate(90deg)}
          .admin-confirm-brand{display:flex;flex-direction:column;align-items:center;gap:10px;margin:4px 0 16px}
          .admin-confirm-icon{width:64px;height:64px;border-radius:22px;background:linear-gradient(145deg,#fff0f2,#ffe0e7);border:1.5px solid #ffd0dc;color:#a20a3b;display:grid;place-items:center;font-size:28px;font-weight:900;box-shadow:0 10px 24px rgba(162,10,59,.15)}
          .admin-confirm-eyebrow{font-size:10.5px;letter-spacing:1.7px;font-weight:900;color:#7a569e;text-transform:uppercase}
          .admin-confirm-dialog h2{margin:0 0 10px;color:#28104f !important;font-size:clamp(21px,3.8vw,25px);letter-spacing:-.4px;line-height:1.25}
          .admin-confirm-dialog p{max-width:360px;margin:0 auto;color:#665a75 !important;font-size:14.5px;line-height:1.72;overflow-wrap:anywhere}
          .admin-confirm-note{display:flex;align-items:center;justify-content:center;gap:8px;margin:18px auto 0;padding:11px 14px;border:1px solid #ebe0f7;border-radius:14px;background:#faf6ff;color:#6c5882;font-size:12px;line-height:1.5;font-weight:650}
          .admin-confirm-note-dot{width:8px;height:8px;flex:0 0 8px;border-radius:50%;background:#ffde00;box-shadow:0 0 0 3px rgba(255,222,0,.35)}
          .admin-confirm-actions{display:flex;justify-content:center;gap:12px;margin-top:24px}
          .admin-confirm-actions .btn{flex:1;min-height:48px;border-radius:14px;font:inherit;font-size:14px;font-weight:850;cursor:pointer;transition:transform .16s ease,box-shadow .16s ease,background .16s ease}
          .admin-confirm-actions .btn:hover{transform:translateY(-2px)}
          .confirm-cancel{background:#f3ebfc !important;color:#47257A !important;border:1.5px solid #e2d2f4 !important;box-shadow:none !important}
          .confirm-cancel:hover{background:#e7d8f8 !important}
          .confirm-delete{background:linear-gradient(135deg,#a20a3b,#c92654) !important;color:#fff !important;border:1px solid #a20a3b !important;box-shadow:0 10px 22px rgba(162,10,59,.26) !important}
          .confirm-delete:hover{background:linear-gradient(135deg,#880731,#a20a3b) !important;box-shadow:0 14px 28px rgba(162,10,59,.34) !important}
          html[data-theme="dark"] .admin-confirm-dialog{background:linear-gradient(180deg,#361c5c 0%,#2b1449 100%) !important;border-color:#68409e !important}
          html[data-theme="dark"] .admin-confirm-dialog h2{color:#ffffff !important}
          html[data-theme="dark"] .admin-confirm-dialog p{color:#dfd0f5 !important}
          html[data-theme="dark"] .admin-confirm-note{background:#24103e !important;border-color:#5b358c !important;color:#e4d7f7 !important}
          html[data-theme="dark"] .confirm-cancel{background:#462575 !important;color:#ffffff !important;border-color:#6d44a6 !important}
          @keyframes eliModalFade{from{opacity:0}to{opacity:1}}
          @keyframes eliModalPop{from{opacity:0;transform:translateY(14px) scale(.96)}to{opacity:1;transform:translateY(0) scale(1)}}
          @media(max-width:650px){.admin-confirm-dialog{padding:26px 20px 22px}.admin-confirm-actions{flex-direction:column-reverse}.admin-confirm-actions .btn{width:100%}}
        </style>
        <script>
          (() => {
            const overlay = document.getElementById('admin-confirm-overlay');
            if (!overlay) return;
            const titleEl = document.getElementById('admin-confirm-title');
            const messageEl = document.getElementById('admin-confirm-message');
            const noteEl = document.getElementById('admin-confirm-note-text');
            const yesBtn = document.getElementById('admin-confirm-yes');
            const yesLabel = document.getElementById('admin-confirm-yes-label');
            const cancelBtn = document.getElementById('admin-confirm-cancel');
            const closeBtn = document.getElementById('admin-confirm-close');
            let pendingForm = null;
            let pendingActionInput = null;
            let pendingSubmitter = null;

            const openModal = ({ title, message, note, btnLabel, form, actionValue, submitter }) => {
              pendingForm = form || null;
              pendingActionInput = actionValue || null;
              pendingSubmitter = submitter || null;
              titleEl.textContent = title || 'Delete this item?';
              messageEl.textContent = message || 'Are you sure you want to delete this item? This action cannot be undone.';
              noteEl.textContent = note || 'Please make sure you selected the right item before confirming.';
              yesLabel.textContent = btnLabel || 'Yes, delete';
              overlay.classList.add('is-open');
              overlay.setAttribute('aria-hidden', 'false');
              yesBtn.focus();
            };

            const closeModal = () => {
              overlay.classList.remove('is-open');
              overlay.setAttribute('aria-hidden', 'true');
              pendingForm = null;
              pendingActionInput = null;
              pendingSubmitter = null;
            };

            // 1. Intercept all forms with data-confirm-title
            document.querySelectorAll('form[data-confirm-title]').forEach(form => {
              form.removeAttribute('onsubmit');
              form.addEventListener('submit', event => {
                if (form.dataset.confirmed === 'yes') return;
                event.preventDefault();
                openModal({
                  title: form.dataset.confirmTitle,
                  message: form.dataset.confirmMessage,
                  note: form.dataset.confirmNote,
                  btnLabel: form.dataset.confirmBtn || 'Yes, delete',
                  form: form,
                  submitter: event.submitter || form.querySelector('button[type="submit"]')
                });
              });
            });

            // 2. Intercept any button with data-action (.eli-remove-question, .eli-remove-option, or [data-confirm-action])
            document.querySelectorAll('.eli-remove-question, .eli-remove-option, button[data-confirm-action]').forEach(btn => {
              btn.addEventListener('click', event => {
                event.preventDefault();
                const targetForm = btn.closest('form') || document.getElementById('question-form');
                if (!targetForm) return;
                openModal({
                  title: btn.dataset.confirmTitle || 'Remove this item?',
                  message: btn.dataset.confirmMessage || 'Are you sure you want to remove this item?',
                  note: btn.dataset.confirmNote || 'You can apply and save your changes afterward.',
                  btnLabel: btn.dataset.confirmBtn || 'Yes, remove',
                  form: targetForm,
                  actionValue: btn.dataset.action || btn.dataset.confirmAction
                });
              });
            });

            cancelBtn.addEventListener('click', closeModal);
            if (closeBtn) closeBtn.addEventListener('click', closeModal);
            overlay.addEventListener('click', e => { if (e.target === overlay) closeModal(); });
            document.addEventListener('keydown', e => {
              if (e.key === 'Escape' && overlay.classList.contains('is-open')) closeModal();
            });

            // 3. Universal File / Image / Audio / Video Input Status & Remove Helper across Admin Dashboard
            document.querySelectorAll('input[type="file"]').forEach(fileInput => {
              if (fileInput.dataset.eliFileBadgeReady === '1') return;
              fileInput.dataset.eliFileBadgeReady = '1';

              const statusBar = document.createElement('div');
              statusBar.className = 'eli-live-file-indicator';
              statusBar.hidden = true;
              statusBar.style.cssText = 'display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-top:8px;padding:9px 13px;border-radius:12px;background:#eefbf3;border:1.5px solid #b7e4c7;color:#176b3a;font-size:12.5px;font-weight:800;';

              const msgSpan = document.createElement('span');
              const clearBtn = document.createElement('button');
              clearBtn.type = 'button';
              clearBtn.textContent = '✕ Remove selected file';
              clearBtn.style.cssText = 'border:1px solid #f5c2c7;background:#fff0f2;color:#a20a3b;border-radius:8px;padding:4px 10px;font-size:11.5px;font-weight:800;cursor:pointer;';

              statusBar.appendChild(msgSpan);
              statusBar.appendChild(clearBtn);
              fileInput.insertAdjacentElement('afterend', statusBar);

              const updateIndicator = () => {
                const f = fileInput.files && fileInput.files[0];
                if (f) {
                  const sizeMB = (f.size / (1024 * 1024)).toFixed(2);
                  const accept = (fileInput.getAttribute('accept') || '').toLowerCase();
                  let kindLabel = 'File selected and ready to upload';
                  if (accept.includes('image') || accept.includes('.jpg') || accept.includes('.png')) {
                    kindLabel = '🖼️ Image selected';
                  } else if (accept.includes('audio') || accept.includes('.mp3') || accept.includes('.wav')) {
                    kindLabel = 'Audio file selected';
                  } else if (accept.includes('video') || accept.includes('.mp4') || accept.includes('.webm')) {
                    kindLabel = 'Video file selected';
                  }
                  msgSpan.textContent = `✓ ${kindLabel}: ${f.name} (${sizeMB} MB)`;
                  statusBar.hidden = false;
                  statusBar.style.display = 'flex';
                } else {
                  msgSpan.textContent = '';
                  statusBar.hidden = true;
                  statusBar.style.display = 'none';
                }
              };

              fileInput.addEventListener('change', updateIndicator);
              clearBtn.addEventListener('click', () => {
                fileInput.value = '';
                updateIndicator();
                fileInput.dispatchEvent(new Event('change', { bubbles: true }));
              });
            });

            // 3b. Universal YouTube / Vimeo / Video Link Live Status Badge & Instant Preview across all Admin forms
            function eliParseVideoEmbedUrl(raw) {
              let v = (raw || '').trim();
              if (!v) return null;
              if (v.startsWith('/static/')) return { type: 'file', embed: v, label: 'Uploaded Video File' };
              const iframeM = v.match(/src=["']([^"']+)["']/i);
              if (iframeM) v = iframeM[1].trim();
              if (!/^https?:\/\//i.test(v)) v = 'https://' + v.replace(/^\/+/, '');
              const ytMatch = v.match(/(?:youtube\.com\/(?:watch\?.*v=|embed\/|shorts\/|live\/|v\/)|youtu\.be\/)([A-Za-z0-9_-]{6,20})/i);
              if (ytMatch) {
                return { type: 'youtube', embed: 'https://www.youtube.com/embed/' + ytMatch[1] + '?rel=0', label: 'YouTube Video Link Attached (ID: ' + ytMatch[1] + ')' };
              }
              const vimeoUnlisted = v.match(/vimeo\.com\/(?:video\/)?(\d{5,})\/([A-Za-z0-9]+)/i);
              if (vimeoUnlisted) {
                return { type: 'vimeo', embed: 'https://player.vimeo.com/video/' + vimeoUnlisted[1] + '?h=' + vimeoUnlisted[2], label: 'Vimeo Video Link Attached (ID: ' + vimeoUnlisted[1] + ')' };
              }
              const vimeoMatch = v.match(/vimeo\.com\/(?:video\/|channels\/[^\/]+\/)?(\d{5,})/i);
              if (vimeoMatch) {
                return { type: 'vimeo', embed: 'https://player.vimeo.com/video/' + vimeoMatch[1], label: 'Vimeo Video Link Attached (ID: ' + vimeoMatch[1] + ')' };
              }
              if (/\.(mp4|webm|ogg|mov|m4v)(\?.*)?$/i.test(v)) {
                return { type: 'file', embed: v, label: 'Direct Video File Link Attached' };
              }
              return { type: 'embed', embed: v, label: 'Video Link Attached' };
            }

            document.querySelectorAll('input[name="video_url"], input[name="media_url"], input#why-video-url, input#news-video').forEach(vInput => {
              if (vInput.dataset.eliVideoUrlReady === '1') return;
              vInput.dataset.eliVideoUrlReady = '1';

              const vBox = document.createElement('div');
              vBox.className = 'eli-live-video-url-status';
              vBox.hidden = true;
              vBox.style.cssText = 'margin-top:8px;padding:11px 14px;border-radius:12px;background:#eefbf3;border:1.5px solid #b7e4c7;color:#176b3a;font-size:13px;';

              const topRow = document.createElement('div');
              topRow.style.cssText = 'display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;';
              const statusTxt = document.createElement('strong');
              const btnGroup = document.createElement('div');
              btnGroup.style.cssText = 'display:flex;gap:6px;align-items:center;';

              const previewToggleBtn = document.createElement('button');
              previewToggleBtn.type = 'button';
              previewToggleBtn.textContent = '▶ Preview Video';
              previewToggleBtn.style.cssText = 'border:1px solid #47257A;background:#47257A;color:#fff;border-radius:8px;padding:5px 11px;font-size:11.5px;font-weight:800;cursor:pointer;';

              const clearUrlBtn = document.createElement('button');
              clearUrlBtn.type = 'button';
              clearUrlBtn.textContent = '✕ Clear Link';
              clearUrlBtn.style.cssText = 'border:1px solid #f5c2c7;background:#fff0f2;color:#a20a3b;border-radius:8px;padding:5px 10px;font-size:11.5px;font-weight:800;cursor:pointer;';

              btnGroup.appendChild(previewToggleBtn);
              btnGroup.appendChild(clearUrlBtn);
              topRow.appendChild(statusTxt);
              topRow.appendChild(btnGroup);

              const playerWrap = document.createElement('div');
              playerWrap.hidden = true;
              playerWrap.style.cssText = 'margin-top:10px;width:100%;max-width:520px;aspect-ratio:16/9;border-radius:12px;overflow:hidden;background:#140926;border:1px solid #d4c2ec;';

              vBox.appendChild(topRow);
              vBox.appendChild(playerWrap);
              vInput.insertAdjacentElement('afterend', vBox);

              const refreshVideoUrlStatus = () => {
                const info = eliParseVideoEmbedUrl(vInput.value);
                if (info) {
                  statusTxt.textContent = '✓ ' + info.label;
                  vBox.hidden = false;
                  if (!playerWrap.hidden) {
                    renderPreviewPlayer(info);
                  }
                } else {
                  vBox.hidden = true;
                  playerWrap.hidden = true;
                  playerWrap.innerHTML = '';
                }
              };

              const renderPreviewPlayer = (info) => {
                if (info.type === 'file') {
                  playerWrap.innerHTML = `<video controls playsinline preload="metadata" style="width:100%;height:100%;display:block" src="${info.embed}"></video>`;
                } else {
                  playerWrap.innerHTML = `<iframe src="${info.embed}" style="width:100%;height:100%;border:0;display:block" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>`;
                }
              };

              previewToggleBtn.addEventListener('click', () => {
                const info = eliParseVideoEmbedUrl(vInput.value);
                if (!info) return;
                playerWrap.hidden = !playerWrap.hidden;
                if (!playerWrap.hidden) {
                  renderPreviewPlayer(info);
                  previewToggleBtn.textContent = '▲ Hide Preview';
                } else {
                  playerWrap.innerHTML = '';
                  previewToggleBtn.textContent = '▶ Preview Video';
                }
              });

              clearUrlBtn.addEventListener('click', () => {
                vInput.value = '';
                refreshVideoUrlStatus();
              });

              vInput.addEventListener('input', refreshVideoUrlStatus);
              vInput.addEventListener('change', refreshVideoUrlStatus);
              refreshVideoUrlStatus();
            });

            // 4. Saved Image/File/Video Delete Toggle: when Admin clicks "Delete / Remove current image/file", hide the saved notice immediately and mark hidden input
            document.querySelectorAll('[data-eli-remove-saved]').forEach(btn => {
              btn.addEventListener('click', () => {
                const targetInputId = btn.dataset.eliRemoveSaved;
                const hiddenFlag = document.getElementById(targetInputId);
                if (hiddenFlag) hiddenFlag.value = '1';
                const clearPathId = btn.dataset.eliClearPath;
                if (clearPathId) {
                  const pathInput = document.getElementById(clearPathId);
                  if (pathInput) pathInput.value = '';
                }
                const box = btn.closest('.eli-saved-file-notice');
                if (box) {
                  box.style.display = 'none';
                  box.hidden = true;
                }
              });
            });

            // 5. Smooth Zero-Jump Admin Action Engine: preserve exact scroll & active filter state, and animate row removal / save in-place!
            const saveAdminScrollAndState = () => {
              try {
                sessionStorage.setItem('eli_admin_scroll_y', String(window.scrollY || 0));
                sessionStorage.setItem('eli_admin_scroll_path', window.location.pathname);
              } catch (e) {}
            };

            // Restore scroll position seamlessly on admin page load without any jump or shake
            try {
              const savedPath = sessionStorage.getItem('eli_admin_scroll_path');
              const savedY = sessionStorage.getItem('eli_admin_scroll_y');
              if (savedPath === window.location.pathname && savedY !== null) {
                const yVal = parseInt(savedY, 10);
                if (!isNaN(yVal) && yVal > 0) {
                  window.scrollTo({ top: yVal, behavior: 'instant' });
                  requestAnimationFrame(() => window.scrollTo({ top: yVal, behavior: 'instant' }));
                }
                sessionStorage.removeItem('eli_admin_scroll_y');
              }
            } catch (e) {}

            // Show floating smooth toast in Admin without jumping the page
            window.eliShowSmoothAdminToast = (msg, kind = 'success') => {
              let toast = document.getElementById('eli-smooth-admin-toast');
              if (!toast) {
                toast = document.createElement('div');
                toast.id = 'eli-smooth-admin-toast';
                toast.style.cssText = 'position:fixed;bottom:24px;right:24px;z-index:999998;display:flex;align-items:center;gap:10px;padding:13px 20px;border-radius:16px;background:linear-gradient(135deg,#28104f,#47257A);color:#fff;border:2px solid #ffde00;box-shadow:0 18px 42px rgba(24,8,48,.32);font-weight:850;font-size:14px;opacity:0;transform:translateY(16px) scale(.96);transition:opacity .28s cubic-bezier(.22,1,.36,1),transform .28s cubic-bezier(.22,1,.36,1);pointer-events:none;';
                document.body.appendChild(toast);
              }
              const icon = kind === 'delete' ? '🗑️' : '✓';
              toast.innerHTML = `<span style="display:inline-grid;place-items:center;width:26px;height:26px;border-radius:8px;background:#ffde00;color:#28104f;font-weight:900">${icon}</span><span>${msg}</span>`;
              requestAnimationFrame(() => {
                toast.style.opacity = '1';
                toast.style.transform = 'translateY(0) scale(1)';
              });
              clearTimeout(window._eliToastTimer);
              window._eliToastTimer = setTimeout(() => {
                toast.style.opacity = '0';
                toast.style.transform = 'translateY(16px) scale(.96)';
              }, 2900);
            };

            // Seamless In-Place DOM Swap Helper (Zero Page Reload, Zero Scroll Jump, Zero Shaking!)
            window.eliSeamlessSwapMain = async (url, fd, toastMsg = 'Saved smoothly ✓', toastKind = 'success') => {
              const lockY = window.scrollY || window.pageYOffset || 0;
              if (window.eliSaveDashboardFilterState) window.eliSaveDashboardFilterState();
              try {
                const res = await fetch(url, {
                  method: 'POST',
                  body: fd,
                  credentials: 'same-origin'
                });
                if (res.ok) {
                  const htmlText = await res.text();
                  const parser = new DOMParser();
                  const doc = parser.parseFromString(htmlText, 'text/html');
                  const newMain = doc.querySelector('main');
                  const curMain = document.querySelector('main');
                  if (newMain && curMain) {
                    // Disable entrance animations during in-place update so nothing shakes or flashes
                    curMain.style.animation = 'none';
                    curMain.innerHTML = newMain.innerHTML;
                    // Re-execute inline scripts inside the updated main container
                    curMain.querySelectorAll('script').forEach(oldScript => {
                      const newScript = document.createElement('script');
                      if (oldScript.src) newScript.src = oldScript.src;
                      else newScript.textContent = oldScript.textContent;
                      oldScript.parentNode.replaceChild(newScript, oldScript);
                    });
                    if (window.eliEnhanceAllSiteTables) window.eliEnhanceAllSiteTables();
                    if (window.eliApplySavedLanguage) window.eliApplySavedLanguage();
                    window.scrollTo({ top: lockY, behavior: 'instant' });
                    requestAnimationFrame(() => window.scrollTo({ top: lockY, behavior: 'instant' }));
                    window.eliShowSmoothAdminToast(toastMsg, toastKind);
                    return true;
                  }
                }
              } catch (e) {}
              return false;
            };

            // Save scroll position before any normal form submission in Admin
            document.querySelectorAll('form').forEach(f => {
              f.addEventListener('submit', () => saveAdminScrollAndState());
            });

            // Intercept inline status/visibility/payment/group/session forms in Admin so they update smoothly in-place without page jump or shaking
            document.addEventListener('submit', async (ev) => {
              const form = ev.target;
              if (!form || form.tagName !== 'FORM') return;
              if (form.hasAttribute('data-confirm-title')) return;
              const actUrl = form.getAttribute('action') || window.location.pathname;
              const submitter = ev.submitter;
              const subVal = submitter ? String(submitter.value || '') : '';
              const hasFileInputs = Array.from(form.querySelectorAll('input[type="file"]')).some(fi => fi.files && fi.files.length > 0);
              const isExcludedRedirect = (
                actUrl.includes('/logout') ||
                actUrl.includes('/impersonate/') ||
                subVal === 'add_question' ||
                subVal === 'add_listening_audio' ||
                hasFileInputs
              );
              const isAdminPostForm = (form.method || '').toLowerCase() === 'post' && !isExcludedRedirect;
              if (!isAdminPostForm) return;
              ev.preventDefault();
              saveAdminScrollAndState();
              const fd = new FormData(form);
              if (submitter && submitter.name) {
                fd.set(submitter.name, submitter.value);
              }
              const rowEl = form.closest('tr, .eli-notif-item');
              if (rowEl) {
                rowEl.style.transition = 'opacity 0.2s ease';
                rowEl.style.opacity = '0.65';
              }
              const ok = await window.eliSeamlessSwapMain(actUrl, fd, 'Updated smoothly ✓', 'success');
              if (!ok) form.submit();
            });

            yesBtn.addEventListener('click', async () => {
              if (!pendingForm) return;
              const formToSubmit = pendingForm;
              const actVal = pendingActionInput;
              const subBtn = pendingSubmitter;
              saveAdminScrollAndState();
              if (window.eliSaveDashboardFilterState) window.eliSaveDashboardFilterState();

              const fd = new FormData(formToSubmit);
              if (actVal) fd.set('action', actVal);
              if (subBtn && subBtn.name) fd.set(subBtn.name, subBtn.value);

              const rowOrCard = formToSubmit.closest('tr, .eli-notif-item, .curr-lesson-card, .curr-chapter-box, .cat-admin-item, .admin-news-item, [data-session-pill-wrap]');
              closeModal();

              if (rowOrCard) {
                rowOrCard.style.transition = 'opacity 0.26s ease, transform 0.26s ease';
                rowOrCard.style.opacity = '0';
                rowOrCard.style.transform = 'scale(0.97)';
              }

              const targetUrl = formToSubmit.getAttribute('action') || window.location.href;
              const swapped = await window.eliSeamlessSwapMain(targetUrl, fd, 'Deleted smoothly ✓', 'delete');
              if (swapped) return;

              formToSubmit.dataset.confirmed = 'yes';
              if (actVal) {
                const hidden = document.createElement('input');
                hidden.type = 'hidden';
                hidden.name = 'action';
                hidden.value = actVal;
                formToSubmit.appendChild(hidden);
                formToSubmit.submit();
              } else if (subBtn && typeof formToSubmit.requestSubmit === 'function') {
                formToSubmit.requestSubmit(subBtn);
              } else {
                formToSubmit.submit();
              }
            });
          })();
        </script>
        """)
        content = nav + content + admin_confirm_modal
    vip_challenge = get_human_security_challenge("vip")
    return render_template_string(
        BASE,
        title=title,
        content=content,
        student_logged_in=bool(session.get("student_account_id")),
        student_user=get_logged_in_student(),
        admin_logged_in=bool(session.get("admin_logged_in")),
        vip_challenge=vip_challenge,
        contact_cfg=get_contact_settings(),
        site_pages_cfg=get_site_pages_settings(),
        teacher_portal_cfg=get_teacher_portal_settings(),
        teacher_logged_in=bool(get_logged_in_teacher()),
        teacher_user=get_logged_in_teacher(),
        push_settings_cfg=get_push_notification_settings(),
        chargily_cfg=get_chargily_settings(),
        footer_program_options=get_footer_program_options(),
        search_quick_options=get_search_quick_options(),
    )

# --------------------------------------------------
# Registration page
# --------------------------------------------------



# --------------------------------------------------
# Public information pages
# --------------------------------------------------





# --------------------------------------------------
# Test page
# --------------------------------------------------





# --------------------------------------------------
# Save results
# --------------------------------------------------


# --------------------------------------------------
# Admin security and results dashboard
# --------------------------------------------------

def is_local_request():
    """Permit first-time setup only from the server computer itself."""
    return request.remote_addr in ("127.0.0.1", "::1")


def login_is_rate_limited(remote_addr):
    cutoff = (datetime.now() - timedelta(minutes=15)).strftime(
        "%Y-%m-%d %H:%M:%S"
    )
    with get_db() as conn:
        conn.execute(
            "DELETE FROM admin_login_attempts WHERE attempted_at < ?",
            ((datetime.now() - timedelta(hours=24)).strftime(
                "%Y-%m-%d %H:%M:%S"
            ),)
        )
        row = conn.execute("""
            SELECT COUNT(*) AS attempts
            FROM admin_login_attempts
            WHERE remote_addr = ? AND attempted_at >= ?
        """, (remote_addr, cutoff)).fetchone()
    return row["attempts"] >= 5


def record_failed_login(remote_addr):
    with get_db() as conn:
        conn.execute("""
            INSERT INTO admin_login_attempts (remote_addr, attempted_at)
            VALUES (?, ?)
        """, (
            remote_addr,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.commit()


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("student_login", next=request.path))

        saved_version = session.get("admin_session_version", "")
        with get_db() as conn:
            account = conn.execute("""
                SELECT session_version FROM admin_account WHERE id = 1
            """).fetchone()

        if (
            not account
            or not saved_version
            or not secrets.compare_digest(
                saved_version, account["session_version"]
            )
        ):
            session.clear()
            flash("Your session expired. Please sign in again.")
            return redirect(url_for("student_login", next=request.path))

        return view(*args, **kwargs)
    return wrapped














def render_question_sections_menu(category):
    dyn_cats = get_all_categories()
    active_cats = {k: dyn_cats[k] for k in ("kids", "teens", "adults") if k in dyn_cats}
    counts = {}
    all_lvl_bands = {}
    all_totals = {}
    for cat_key in active_cats:
        all_qs = get_questions(cat_key) or get_full_default_questions(cat_key)
        counts[cat_key] = {
            "Reading": sum(1 for q in all_qs if q[0].startswith(("[Grammar]", "[Vocabulary]", "[Reading]"))),
            "Listening": sum(1 for q in all_qs if q[0].startswith("[Listening]")),
            "Speaking": sum(1 for q in all_qs if q[0].startswith("[Speaking]")),
            "total": len(all_qs),
        }
        tot_pts = get_category_total_max_points(cat_key)
        all_totals[cat_key] = tot_pts
        all_lvl_bands[cat_key] = get_level_thresholds(cat_key, tot_pts)
    content = render_template_string(r"""
      <style>
        .eli-section-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px}
        .eli-section-card{display:flex;flex-direction:column;justify-content:space-between;text-decoration:none!important;color:inherit!important;border:1.5px solid #e7def3;border-radius:20px;padding:24px;background:#fff;box-shadow:0 8px 24px #30105b0a;transition:transform .2s,box-shadow .2s,border-color .2s}
        .eli-section-card:hover{transform:translateY(-4px);box-shadow:0 16px 34px #30105b16;border-color:var(--yellow,#ffde00)}
        .eli-section-icon{width:48px;height:48px;display:grid;place-items:center;border-radius:14px;background:#f3eafa;color:#5d2d86;font-size:22px;margin-bottom:14px}
        .eli-section-card h3{margin:0 0 8px;color:#4d2a87;font-size:21px}
        .eli-section-card p{margin:0 0 16px;color:#71677d;font-size:14px;line-height:1.6}
        .eli-section-count{display:inline-flex;align-items:center;gap:6px;background:#f7f2fc;color:#5d2d86;border-radius:999px;padding:7px 13px;font-size:12.5px;font-weight:850}
        .eli-cat-tabs{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:18px}
        .eli-cat-tab{display:inline-flex;align-items:center;gap:8px;padding:12px 20px;border-radius:14px;border:1.5px solid #e4d7f5;background:#faf7ff;color:#47257A;font-weight:850;text-decoration:none;transition:all .2s}
        .eli-cat-tab:hover{background:#efe5fb;transform:translateY(-1px)}
        .eli-cat-tab.is-active{background:linear-gradient(135deg,#47257A,#6a3ab2);color:#fff!important;border-color:transparent;box-shadow:0 8px 20px rgba(71,37,122,.24)}
      </style>
      <section class="hero">
        <div class="kicker">ELI Institute · Placement Test Bank</div>
        <h1>Manage Placement Test Questions</h1>
        <p>Select the student age group (Adults, Teens, or Kids), then open Reading/Grammar/Vocabulary, Listening, or Speaking to edit, add, or remove questions.</p>
      </section>

      <section class="card" style="margin-bottom:22px">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap">
          <div>
            <div class="kicker" style="color:var(--purple)">STEP 1 · CHOOSE AGE GROUP</div>
            <div class="eli-cat-tabs" style="margin-top:10px;margin-bottom:0">
              {% for key, item in categories.items() %}
                <a class="eli-cat-tab {{ 'is-active' if key == selected_category else '' }}" href="{{ url_for('admin_questions', category=key) }}">
                  
                  <span>{{ item.name }} ({{ item.age }})</span>
                  <span class="pill" style="background:rgba(255,255,255,.22);color:inherit;padding:3px 9px">{{ counts[key]['total'] }} Qs</span>
                </a>
              {% endfor %}
            </div>
          </div>

          <form method="post" action="{{ url_for('admin_questions', category=selected_category) }}" data-confirm-title="Restore default {{ categories[selected_category].name }} questions?" data-confirm-message="This will replace the current {{ categories[selected_category].name }} placement test bank with the original 30 default questions." data-confirm-note="Student test results and records will remain untouched." data-confirm-btn="↻ Restore Defaults">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
            <input type="hidden" name="category" value="{{ selected_category }}">
            <input type="hidden" name="section" value="Reading">
            <input type="hidden" name="action" value="restore_default_questions">
            <button type="submit" class="btn btn-purple" style="font-size:13px">↻ Restore Default {{ categories[selected_category].name }} Questions (30 Reading + 9 Listening + 1 Speaking)</button>
          </form>
        </div>
      </section>

      <section class="card">
        <div class="kicker">STEP 2 · CHOOSE SECTION TO EDIT ({{ categories[selected_category].name|upper }})</div>
        <h2 style="color:#4d2a87;margin-top:6px">{{ categories[selected_category].name }} Placement Test Sections</h2>
        <p class="muted" style="margin-bottom:20px">Click any section below to view, edit, add, or remove questions for <strong>{{ categories[selected_category].name }}</strong>.</p>
        <div class="eli-section-grid">
          {% for key,title,desc,icon in [
            ('Reading','Reading, Grammar & Vocabulary','Edit reading passages, grammar questions, and vocabulary multiple-choice items — or add new questions.','📖'),
            ('Listening','Listening Audio & Questions','Edit listening comprehension questions, answer choices, and upload/replace MP3 or WAV audio recordings.','🎧'),
            ('Speaking','Speaking Prompt & Keywords','Edit the speaking prompt shown to students and the keywords used for automatic evaluation.','🎙️')
          ] %}
          <a class="eli-section-card" href="{{ url_for('admin_questions', category=selected_category, section=key) }}">
            <div>
              <div class="eli-section-icon">{{ icon }}</div>
              <h3>{{ title }}</h3>
              <p>{{ desc }}</p>
            </div>
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:8px">
              <span class="eli-section-count">{{ counts[selected_category][key] }} question{% if counts[selected_category][key] != 1 %}s{% endif %}</span>
              <span style="color:var(--purple);font-weight:850;font-size:13.5px">Open &amp; Edit →</span>
            </div>
          </a>
          {% endfor %}
        </div>
      </section>

      <section class="card" style="margin-top:22px;border:2px solid #dfd0f2;background:linear-gradient(145deg,#ffffff 0%,#faf7ff 100%)">
        <div class="kicker" style="color:var(--purple)">⚙️ PLACEMENT TEST AGE RANGES &amp; LEVEL THRESHOLDS</div>
        <h2 style="color:#28104f;margin:6px 0 4px">Customize Age Groups &amp; Level Point Ranges (All Categories)</h2>
        <p class="muted" style="margin:0 0 16px">Configure the age ranges for Kids, Teens, and Adults across the entire website, and set the exact minimum &amp; maximum points required for each CEFR level (A0–C1) in every category.</p>

        <form method="post" action="{{ url_for('admin_questions') }}?category={{ selected_category }}&section=menu" style="padding:16px;border-radius:16px;background:#fff;border:1.5px solid #e5d8f4;margin-bottom:18px">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="category" value="{{ selected_category }}">
          <input type="hidden" name="section" value="menu">
          <input type="hidden" name="action" value="save_age_groups">
          <strong style="display:block;color:#28104f;font-size:15px;margin-bottom:10px">1. Dynamic Age Groups (Kids · Teens · Adults)</strong>
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px">
            {% for ck in ['kids', 'teens', 'adults'] %}
              {% set citem = categories[ck] %}
              <div style="padding:12px;border-radius:13px;background:#faf7ff;border:1px solid #e5d8f4">
                <label style="font-size:12px;font-weight:850;color:#47257A;display:block;margin-bottom:4px">{{ ck|title }} Name</label>
                <input type="text" name="age_name_{{ ck }}" value="{{ citem.name }}" maxlength="40" required style="width:100%;padding:8px 10px;border-radius:9px;border:1px solid #d5c2ee;margin-bottom:8px">
                <label style="font-size:12px;font-weight:850;color:#47257A;display:block;margin-bottom:4px">{{ ck|title }} Age Range</label>
                <input type="text" name="age_range_{{ ck }}" value="{{ citem.age }}" maxlength="40" required style="width:100%;padding:8px 10px;border-radius:9px;border:1px solid #d5c2ee">
              </div>
            {% endfor %}
          </div>
          <div style="margin-top:12px"><button type="submit" class="btn btn-purple" style="padding:9px 18px;min-height:38px;font-size:13px">Save Age Ranges Across Website ✓</button></div>
        </form>

        <div style="display:grid;gap:14px">
          {% for ck in ['kids', 'teens', 'adults'] %}
            {% set citem = categories[ck] %}
            {% set cbands = all_lvl_bands[ck] %}
            <form method="post" action="{{ url_for('admin_questions') }}?category={{ ck }}&section=menu" style="padding:16px;border-radius:16px;background:#fff;border:1.5px solid #e5d8f4">
              <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
              <input type="hidden" name="category" value="{{ ck }}">
              <input type="hidden" name="section" value="menu">
              <input type="hidden" name="action" value="save_level_thresholds">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px">
                <strong style="color:#28104f;font-size:15px">2. Level Point Thresholds — {{ citem.name }} ({{ citem.age }})</strong>
                <span class="pill" style="background:#f3ebfc;color:#47257A;font-size:12px;font-weight:850">Total Exam Max: {{ all_totals[ck] }} pts</span>
              </div>
              <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px">
                {% for lv_name, low_p, high_p in cbands %}
                  <div style="padding:10px 12px;border-radius:12px;background:#faf7ff;border:1px solid #e5d8f4">
                    <strong style="display:block;color:#28104f;font-size:13px;margin-bottom:6px">Level {{ lv_name }}</strong>
                    <div style="display:flex;align-items:center;gap:6px">
                      <input type="number" name="thresh_min_{{ lv_name }}" min="0" max="9999" value="{{ low_p }}" required style="width:100%;padding:7px 8px;border-radius:8px;border:1px solid #d5c2ee;font-size:13px">
                      <span style="font-weight:800;color:#71677d">to</span>
                      <input type="number" name="thresh_max_{{ lv_name }}" min="0" max="9999" value="{{ high_p }}" required style="width:100%;padding:7px 8px;border-radius:8px;border:1px solid #d5c2ee;font-size:13px">
                    </div>
                  </div>
                {% endfor %}
              </div>
              <div style="margin-top:12px"><button type="submit" class="btn btn-yellow" style="padding:8px 16px;min-height:36px;font-size:12.5px">Save {{ citem.name }} Level Thresholds ✓</button></div>
            </form>
          {% endfor %}
        </div>
      </section>
    """, categories=active_cats, selected_category=category, counts=counts, all_lvl_bands=all_lvl_bands, all_totals=all_totals, csrf_token_value=get_csrf_token())
    return page("Manage Questions", content)



QUESTION_IMG_DIR = os.path.join(BASE_DIR, "static", "question_images")
os.makedirs(QUESTION_IMG_DIR, exist_ok=True)

def extract_question_image_and_text(raw_q):
    """Extract optional `[IMG:/static/...]` tag from a question string and return `(clean_text, img_url)`."""
    s = str(raw_q or "")
    m = re.search(r"\[IMG:([^\]]+)\]", s)
    if not m:
        return s.strip(), ""
    img_url = m.group(1).strip()
    clean_s = re.sub(r"\s*\[IMG:[^\]]+\]\s*", " ", s).strip()
    return clean_s, img_url


def render_question_editor(category, questions, listening_scripts, saved_scroll=0, section_filter="Reading"):
    dyn_cats = get_all_categories()
    active_cats = {k: dyn_cats[k] for k in ("kids", "teens", "adults") if k in dyn_cats}
    listening_question_count = sum(1 for q in questions if q[0].startswith("[Listening]"))
    listening_scripts = list(listening_scripts[:listening_question_count])
    if len(listening_scripts) < listening_question_count:
        listening_scripts.extend([""] * (listening_question_count - len(listening_scripts)))

    all_bank_qs = get_questions(category) or get_full_default_questions(category)
    reading_qs_all = [q for q in all_bank_qs if q[0].startswith(("[Grammar]", "[Vocabulary]", "[Reading]"))]
    listening_qs_all = [q for q in all_bank_qs if q[0].startswith("[Listening]")]
    speaking_qs_all = [q for q in all_bank_qs if q[0].startswith("[Speaking]")]
    sp_cfg = get_speaking_settings(category)

    pts_map = get_question_points_map(category)
    _fast_get_pts = lambda _cat, qt: pts_map.get(qt, _default_question_weight(qt))
    reading_pts_total = sum(_fast_get_pts(category, q[0]) for q in reading_qs_all)
    listening_pts_total = sum(_fast_get_pts(category, q[0]) for q in listening_qs_all)
    speaking_pts_total = sum(sp_cfg.get("points", 4) for _ in speaking_qs_all) if speaking_qs_all else sp_cfg.get("points", 4)
    grand_total_pts = reading_pts_total + listening_pts_total + speaking_pts_total
    lvl_bands = get_level_thresholds(category, grand_total_pts)

    content = render_template_string(r"""
        <style>
          /* Ensure the Question Editor card and all question items are 100% visible immediately and never hidden by scroll animations */
          main > section.card, .eli-question-editor-card, #question-form, #question-form article, .eli-audio-item {
            opacity: 1 !important;
            transform: none !important;
            visibility: visible !important;
          }
        </style>
        <section class="hero">
            <div class="kicker">ELI Institute · Placement Test Question Editor</div>
            <h1>{{ categories[selected_category].name }} ({{ categories[selected_category].age }}) — {% if section_filter == 'Reading' %}Reading, Grammar &amp; Vocabulary{% elif section_filter == 'Listening' %}Listening Audio &amp; Questions{% else %}Speaking Prompt &amp; Keywords{% endif %}</h1>
            <p>{% if section_filter == 'Reading' %}Edit reading, grammar, and vocabulary questions below, add new options, add new questions, or remove questions, then click Save Changes.{% elif section_filter == 'Listening' %}Edit listening questions, answer choices, and upload or replace MP3/WAV audio recordings.{% else %}Update the speaking topic and keyword criteria for {{ categories[selected_category].name }}.{% endif %}</p>

            <!-- Age Group Switcher + Section Switcher + Restore Defaults -->
            <div style="display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;margin-top:18px;padding-top:16px;border-top:1px solid rgba(255,255,255,.22)">
              <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
                <span style="font-size:11.5px;font-weight:900;color:var(--yellow);letter-spacing:.8px;margin-right:4px">AGE GROUP:</span>
                {% for cat_k, cat_v in categories.items() %}
                  <a class="btn {{ 'btn-yellow' if cat_k == selected_category else '' }}" style="{{ 'padding:9px 16px;min-height:38px;font-size:13.5px' if cat_k == selected_category else 'padding:9px 16px;min-height:38px;font-size:13.5px;background:rgba(255,255,255,.15);color:#fff;border:1px solid rgba(255,255,255,.3)' }}" href="{{ url_for('admin_questions', category=cat_k, section=section_filter) }}">
                    {{ cat_v.name }}
                  </a>
                {% endfor %}
              </div>

              <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
                <span style="font-size:11.5px;font-weight:900;color:var(--yellow);letter-spacing:.8px;margin-right:4px">SECTION:</span>
                <a class="btn {{ 'btn-yellow' if section_filter == 'Reading' else '' }}" style="{{ 'padding:9px 15px;min-height:38px;font-size:13px' if section_filter == 'Reading' else 'padding:9px 15px;min-height:38px;font-size:13px;background:rgba(255,255,255,.15);color:#fff;border:1px solid rgba(255,255,255,.3)' }}" href="{{ url_for('admin_questions', category=selected_category, section='Reading') }}">Reading, Grammar &amp; Vocab</a>
                <a class="btn {{ 'btn-yellow' if section_filter == 'Listening' else '' }}" style="{{ 'padding:9px 15px;min-height:38px;font-size:13px' if section_filter == 'Listening' else 'padding:9px 15px;min-height:38px;font-size:13px;background:rgba(255,255,255,.15);color:#fff;border:1px solid rgba(255,255,255,.3)' }}" href="{{ url_for('admin_questions', category=selected_category, section='Listening') }}">Listening Audio</a>
                <a class="btn {{ 'btn-yellow' if section_filter == 'Speaking' else '' }}" style="{{ 'padding:9px 15px;min-height:38px;font-size:13px' if section_filter == 'Speaking' else 'padding:9px 15px;min-height:38px;font-size:13px;background:rgba(255,255,255,.15);color:#fff;border:1px solid rgba(255,255,255,.3)' }}" href="{{ url_for('admin_questions', category=selected_category, section='Speaking') }}">Speaking</a>
                <a class="btn" style="padding:9px 14px;min-height:38px;font-size:13px;background:rgba(255,255,255,.12);color:#fff;border:1px solid rgba(255,255,255,.28)" href="{{ url_for('admin_questions', category=selected_category, section='menu') }}">Overview</a>
              </div>
            </div>

            <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-top:14px">
              <span class="pill" style="background:#e8f7ee;color:#176b3a;font-size:13px">✓ Showing {{ questions|length }} editable question{% if questions|length != 1 %}s{% endif %} in {{ section_filter }} ({{ categories[selected_category].name }})</span>
              <form method="post" action="{{ url_for('admin_questions', category=selected_category, section=section_filter) }}" style="margin:0" data-confirm-title="Restore default {{ categories[selected_category].name }} questions?" data-confirm-message="This will replace the current {{ categories[selected_category].name }} placement test bank with the original 30 default questions." data-confirm-note="Student test results and records will remain untouched." data-confirm-btn="↻ Restore Defaults">
                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                <input type="hidden" name="category" value="{{ selected_category }}">
                <input type="hidden" name="section" value="{{ section_filter }}">
                <input type="hidden" name="action" value="restore_default_questions">
                <button type="submit" class="btn" style="padding:8px 14px;min-height:36px;font-size:12.5px;background:rgba(255,222,0,.2);color:#ffde00;border:1px solid rgba(255,222,0,.5)">↻ Restore Default {{ categories[selected_category].name }} Questions (30 Qs)</button>
              </form>
            </div>
        </section>
        
        <!-- Clear Placement Test Scoring Breakdown & Point Distribution Card -->
        <section class="card" style="margin-top:20px;border:1.5px solid #dfd0f2;background:linear-gradient(145deg,#ffffff 0%,#faf7ff 100%)">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:14px">
            <div>
              <div class="kicker" style="color:var(--purple)">🎯 PLACEMENT TEST SCORING &amp; POINTS SYSTEM</div>
              <h2 style="margin:4px 0 2px;color:#28104f">Total Score: Out of <span id="eli-grand-total-pts">{{ grand_total_pts }}</span> Points ({{ categories[selected_category].name }})</h2>
            </div>
            {% if section_filter in ['Reading', 'Listening'] %}
            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:10px 14px;border-radius:14px;background:#f3ebfc;border:1px solid #d5c2ee">
              <strong style="font-size:12.5px;color:#28104f">⚡ Set all {{ section_filter }} questions to:</strong>
              {% for p_val in [1, 2, 3, 4, 5] %}
                <button type="button" class="btn btn-purple eli-preset-pt-btn" data-pt="{{ p_val }}" style="padding:5px 11px;min-height:30px;font-size:12px;box-shadow:none" onclick="const box=document.getElementById('eli-custom-bulk-pts'); if(box) box.value='{{ p_val }}'; window.eliApplyBulkQuestionPoints && window.eliApplyBulkQuestionPoints({{ p_val }}, true);">{{ p_val }} pt{{ 's' if p_val > 1 else '' }}</button>
              {% endfor %}
              <div style="display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap;margin-left:4px">
                <input type="number" id="eli-custom-bulk-pts" min="1" max="50" value="{{ (listening_pts_total // listening_qs_count) if (section_filter == 'Listening' and listening_qs_count) else ((reading_pts_total // reading_qs_count) if (section_filter == 'Reading' and reading_qs_count) else 2) }}" style="width:62px;min-height:30px;padding:4px 8px;border-radius:8px;border:1.5px solid #cbb6e8;font-size:12.5px;font-weight:800;text-align:center" aria-label="Custom points for all questions">
                <button type="button" class="btn btn-yellow" style="padding:5px 12px;min-height:30px;font-size:12px;box-shadow:none" onclick="const v=Math.max(1,Math.min(50,parseInt(document.getElementById('eli-custom-bulk-pts').value||'1',10)||1)); window.eliApplyBulkQuestionPoints && window.eliApplyBulkQuestionPoints(v, true);">Apply ✓</button>
              </div>
            </div>
            {% endif %}
          </div>

          <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-bottom:14px">
            <div style="padding:14px 16px;border-radius:15px;background:#ffffff;border:1.5px solid #e5d8f4">
              <small style="font-weight:850;color:#71677d;display:block">📖 READING, GRAMMAR &amp; VOCAB</small>
              <strong style="font-size:22px;color:#28104f"><span id="eli-reading-pts-display">{{ reading_pts_total }}</span> pts</strong>
              <span class="muted" style="font-size:12px;display:block">Across {{ reading_qs_count }} questions</span>
            </div>
            <div style="padding:14px 16px;border-radius:15px;background:#ffffff;border:1.5px solid #e5d8f4">
              <small style="font-weight:850;color:#71677d;display:block">🎧 LISTENING AUDIO</small>
              <strong style="font-size:22px;color:#28104f"><span id="eli-listening-pts-display">{{ listening_pts_total }}</span> pts</strong>
              <span class="muted" style="font-size:12px;display:block">Across {{ listening_qs_count }} audio questions</span>
            </div>
            <div style="padding:14px 16px;border-radius:15px;background:#ffffff;border:1.5px solid #e5d8f4">
              <small style="font-weight:850;color:#71677d;display:block">🎙️ SPEAKING ASSESSMENT</small>
              <strong style="font-size:22px;color:#28104f"><span id="eli-speaking-pts-display">{{ speaking_pts_total }}</span> pt{{ 's' if speaking_pts_total != 1 else '' }}</strong>
              <span class="muted" style="font-size:12px;display:block">Keyword &amp; transcript check</span>
            </div>
            <div style="padding:14px 16px;border-radius:15px;background:#28104f;color:#ffffff">
              <small style="font-weight:850;color:#ffde00;display:block">🏆 FULL EXAM TOTAL</small>
              <strong style="font-size:22px;color:#ffde00"><span id="eli-grand-total-pts-box">{{ grand_total_pts }}</span> Points</strong>
              <span style="font-size:12px;color:rgba(255,255,255,0.85);display:block">{{ reading_qs_count + listening_qs_count + speaking_qs_count }} total questions</span>
            </div>
          </div>

          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding-top:10px;border-top:1px solid #ede3f8">
            <span style="font-size:12px;font-weight:900;color:#47257A">📊 Level Thresholds:</span>
            {% for lv_name, low_p, high_p in lvl_bands %}
              <span class="pill" style="background:#f3ebfc;color:#28104f;font-size:11.5px;font-weight:850">{{ lv_name }}: {{ low_p }}–{{ high_p }} pts</span>
            {% endfor %}
          </div>

          <!-- Dynamic Age Group Ranges & Level Thresholds Settings -->
          <details open style="margin-top:16px;padding:16px 18px;border-radius:16px;background:#faf7ff;border:2px solid #cbb6e8">
            <summary style="cursor:pointer;font-weight:900;color:#28104f;font-size:14px;display:flex;align-items:center;justify-content:space-between;gap:10px">
              <span>⚙️ Customize Age Group Ranges (Kids / Teens / Adults) &amp; Level Point Thresholds (A0–C1)</span>
              <span class="pill" style="background:#ffde00;color:#28104f;font-size:11.5px;font-weight:900">Editable Settings ▾</span>
            </summary>
            <div style="margin-top:16px;display:grid;gap:18px">
              <form method="post" action="{{ url_for('admin_questions') }}?category={{ selected_category }}&section={{ section_filter }}" style="padding:14px;border-radius:14px;background:#fff;border:1px solid #e5d8f4">
                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                <input type="hidden" name="category" value="{{ selected_category }}">
                <input type="hidden" name="section" value="{{ section_filter }}">
                <input type="hidden" name="action" value="save_age_groups">
                <strong style="display:block;color:#28104f;margin-bottom:4px">1. Dynamic Age Groups (Updates Across Entire Website)</strong>
                <p class="muted" style="margin:0 0 12px;font-size:12.5px">Customize the age range labels for Kids, Teens, and Adults (e.g., <code>5–9 years</code>, <code>10–14 years</code>, <code>15+ years</code> or any custom range).</p>
                <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px">
                  {% for ck in ['kids', 'teens', 'adults'] %}
                    {% set citem = categories[ck] %}
                    <div style="padding:10px 12px;border-radius:12px;background:#faf7ff;border:1px solid #e5d8f4">
                      <label style="font-size:12px;font-weight:850;color:#47257A;display:block;margin-bottom:4px">{{ ck|title }} Display Name</label>
                      <input type="text" name="age_name_{{ ck }}" value="{{ citem.name }}" maxlength="40" required style="width:100%;padding:8px 10px;border-radius:9px;border:1px solid #d5c2ee;margin-bottom:8px">
                      <label style="font-size:12px;font-weight:850;color:#47257A;display:block;margin-bottom:4px">{{ ck|title }} Age Range</label>
                      <input type="text" name="age_range_{{ ck }}" value="{{ citem.age }}" maxlength="40" required placeholder="e.g. 10–14 years or 15+ years" style="width:100%;padding:8px 10px;border-radius:9px;border:1px solid #d5c2ee">
                    </div>
                  {% endfor %}
                </div>
                <div style="margin-top:12px"><button type="submit" class="btn btn-purple" style="padding:8px 16px;min-height:36px;font-size:12.5px">Save Age Ranges ✓</button></div>
              </form>

              <form method="post" action="{{ url_for('admin_questions') }}?category={{ selected_category }}&section={{ section_filter }}" style="padding:14px;border-radius:14px;background:#fff;border:1px solid #e5d8f4">
                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                <input type="hidden" name="category" value="{{ selected_category }}">
                <input type="hidden" name="section" value="{{ section_filter }}">
                <input type="hidden" name="action" value="save_level_thresholds">
                <strong style="display:block;color:#28104f;margin-bottom:4px">2. Level Point Thresholds for {{ categories[selected_category].name }} (A0 – C1)</strong>
                <p class="muted" style="margin:0 0 12px;font-size:12.5px">Define the exact minimum and maximum points required for each CEFR level (e.g., A0: 0–13 pts, A1: 14–26 pts, etc.).</p>
                <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:10px">
                  {% for lv_name, low_p, high_p in lvl_bands %}
                    <div style="padding:10px 12px;border-radius:12px;background:#faf7ff;border:1px solid #e5d8f4">
                      <strong style="display:block;color:#28104f;font-size:13px;margin-bottom:6px">Level {{ lv_name }}</strong>
                      <div style="display:flex;align-items:center;gap:6px">
                        <input type="number" name="thresh_min_{{ lv_name }}" min="0" max="9999" value="{{ low_p }}" required style="width:100%;padding:7px 8px;border-radius:8px;border:1px solid #d5c2ee;font-size:13px" aria-label="{{ lv_name }} min points">
                        <span style="font-weight:800;color:#71677d">to</span>
                        <input type="number" name="thresh_max_{{ lv_name }}" min="0" max="9999" value="{{ high_p }}" required style="width:100%;padding:7px 8px;border-radius:8px;border:1px solid #d5c2ee;font-size:13px" aria-label="{{ lv_name }} max points">
                      </div>
                    </div>
                  {% endfor %}
                </div>
                <div style="margin-top:12px;display:flex;gap:10px;flex-wrap:wrap">
                  <button type="submit" class="btn btn-yellow" style="padding:8px 16px;min-height:36px;font-size:12.5px">Save Level Thresholds ✓</button>
                </div>
              </form>
            </div>
          </details>
        </section>

        {% if section_filter not in ['Speaking', 'Listening'] %}
        <section class="card">
            <form method="get" action="{{ url_for('admin_questions') }}" style="display:flex;gap:12px;align-items:end;flex-wrap:wrap;margin-bottom:18px">
                <input type="hidden" name="section" value="{{ section_filter }}">
                <div class="field" style="margin:0;min-width:220px;flex:1">
                    <label for="category">Choose question group</label>
                    <select id="category" name="category" onchange="this.form.submit()">
                        {% for key, item in categories.items() %}
                        <option value="{{ key }}" {% if key == selected_category %}selected{% endif %}>{{ item.name }} · {{ item.age }}</option>
                        {% endfor %}
                    </select>
                </div>
                <noscript><button class="btn btn-purple" type="submit">Open Group</button></noscript>
            </form>
            <div style="background:#f7f2ff;border:1px solid #e7def3;padding:12px 15px;border-radius:12px;margin-bottom:18px;color:#60447d;font-size:13px">Tip: edit the question and answers, then select <strong>Save Changes</strong>. You do not need to change technical settings.</div>
            <form method="post" enctype="multipart/form-data" action="{{ url_for('admin_questions') }}?category={{ selected_category }}&section={{ section_filter }}" id="question-form">
                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                <input type="hidden" name="category" value="{{ selected_category }}">
                <input type="hidden" name="section" value="{{ section_filter }}">
                <input type="hidden" name="question_count" value="{{ questions|length }}">
                <input type="hidden" name="editor_scroll_y" id="editor-scroll-y" value="{{ saved_scroll|int }}">
                {% for q in questions %}
                {% set i = loop.index0 %}
                {% set clean_q_full, q_img_url = extract_q_img(q[0]) %}
                {% set ns = namespace(section='Grammar', text=clean_q_full) %}
                {% for section_name in ['Grammar', 'Vocabulary', 'Reading', 'Listening', 'Speaking'] %}
                  {% if clean_q_full.startswith('[' ~ section_name ~ ']') %}
                    {% set ns.section = section_name %}
                    {% set ns.text = clean_q_full[(section_name|length + 2):]|trim %}
                  {% endif %}
                {% endfor %}
                <article {% if loop.last %}id="eli-newest-question-card"{% endif %} style="border:1px solid #e7def3;border-radius:18px;padding:20px;margin:18px 0;background:#fff;box-shadow:0 6px 20px #30105b0a">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:16px">
                      <div><h3 style="margin:0;color:#4d2a87">Question {{ loop.index }}</h3>
                      <span style="display:inline-block;margin-top:5px;padding:4px 9px;border-radius:999px;background:#f3eafa;color:#5d2d86;font-size:11px;font-weight:800">{{ ns.section|upper }}{% if ns.section == 'Speaking' %} · SPEAKING PROMPT{% endif %}</span></div>
                      <button class="btn eli-remove-question" style="background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df;box-shadow:none;padding:9px 13px" type="button" data-action="delete_question_{{ i }}" data-confirm-title="Remove Question {{ loop.index }}?" data-confirm-message="This question will be removed from the editor list. Click Save Changes afterward to apply your update." data-confirm-note="You can review the remaining questions before saving." data-confirm-btn="🗑 Remove Question">Remove question</button>
                    </div>
                    {% if section_filter == 'Reading' %}
                    <div class="field" style="max-width:260px;margin-bottom:12px">
                      <label for="question_type_{{ i }}">Question type</label>
                      <select id="question_type_{{ i }}" name="question_type_{{ i }}">
                        <option value="Reading" {% if ns.section == 'Reading' %}selected{% endif %}>Reading</option>
                        <option value="Grammar" {% if ns.section == 'Grammar' %}selected{% endif %}>Grammar</option>
                        <option value="Vocabulary" {% if ns.section == 'Vocabulary' %}selected{% endif %}>Vocabulary</option>
                      </select>
                    </div>
                    {% else %}<input type="hidden" name="question_type_{{ i }}" value="{{ section_filter }}">{% endif %}
                    <input type="hidden" name="section_{{ i }}" value="{{ section_filter }}">
                    <div class="field">
                        <label for="question_{{ i }}">Question text</label>
                        <textarea id="question_{{ i }}" name="question_{{ i }}" rows="2" maxlength="1000" required style="width:100%;padding:12px;border:1px solid #d9d0e6;border-radius:10px;font:inherit">{{ ns.text }}</textarea>
                        <input type="hidden" name="question_img_url_{{ i }}" id="q-img-url-{{ i }}" value="{{ q_img_url }}">
                        <div style="margin-top:10px;padding:12px 14px;border-radius:12px;background:#faf7ff;border:1px solid #e3d5f4;display:flex;align-items:center;gap:14px;flex-wrap:wrap">
                          {% if q_img_url %}
                            <img src="{{ q_img_url }}" alt="Question illustration" style="width:110px;height:72px;object-fit:contain;border-radius:10px;background:#fff;border:1px solid #dfd0f2;padding:4px">
                          {% endif %}
                          <div style="flex:1;min-width:200px">
                            <label for="q_img_file_{{ i }}" style="font-size:12px;font-weight:800;color:#47257A;display:block;margin-bottom:4px">🖼️ Question Picture (Optional — ideal for Kids visual questions)</label>
                            <input type="file" id="q_img_file_{{ i }}" name="question_img_file_{{ i }}" accept="image/png,image/jpeg,image/webp,image/gif" style="font-size:12px;padding:6px;background:#fff;border:1px solid #d9d0e6;border-radius:8px;width:100%">
                          </div>
                          {% if q_img_url %}
                            <button type="button" class="btn" onclick="document.getElementById('q-img-url-{{ i }}').value=''; this.closest('div').style.opacity='0.45';" style="padding:6px 11px;min-height:32px;font-size:11.5px;background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df">Remove Image</button>
                          {% endif %}
                        </div>
                        {% if section_filter in ['Reading', 'Listening'] %}
                        <label for="points_{{ i }}" style="margin-top:12px">Points</label><input type="number" id="points_{{ i }}" name="points_{{ i }}" min="1" max="50" value="{{ get_points(selected_category, q[0]) }}" style="max-width:140px;margin-bottom:4px">
                        {% else %}<input type="hidden" name="points_{{ i }}" value="1">{% endif %}
                    </div>
                    {% if ns.section != 'Speaking' %}
                    <input type="hidden" name="option_count_{{ i }}" value="{{ q[1]|length }}">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
                      <strong style="color:#4d2a87">Answer options</strong>
                      <button class="btn btn-purple" style="padding:9px 13px;box-shadow:none" type="submit" name="action" value="add_option_{{ i }}" formnovalidate>+ Add option</button>
                    </div>
                    {% for option in q[1] %}
                    <div class="field" style="display:flex;gap:8px;align-items:end;margin-top:12px">
                        <div style="flex:1">
                          <label for="option_{{ i }}_{{ loop.index0 }}">Option {{ loop.index }}</label>
                          <input id="option_{{ i }}_{{ loop.index0 }}" name="option_{{ i }}_{{ loop.index0 }}" value="{{ option }}" maxlength="500" required>
                        </div>
                        {% if q[1]|length > 2 %}<button class="btn eli-remove-option" style="background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df;box-shadow:none;padding:12px" type="button" data-action="remove_option_{{ i }}_{{ loop.index0 }}" data-confirm-title="Remove Option {{ loop.index }}?" data-confirm-message="Option {{ loop.index }} will be removed from Question {{ i + 1 }}." data-confirm-note="Click Save Changes afterward to finalize the updated options." data-confirm-btn="🗑 Remove Option" title="Remove option">✕</button>{% endif %}
                    </div>
                    {% endfor %}
                    <div class="field" style="margin-top:18px">
                        <label for="correct_{{ i }}">Correct answer</label>
                        <select id="correct_{{ i }}" name="correct_{{ i }}" required>
                            {% for option in q[1] %}
                            <option value="{{ loop.index0 }}" {% if loop.index0 == q[2] %}selected{% endif %}>Option {{ loop.index }}: {{ option or '(empty option)' }}</option>
                            {% endfor %}
                        </select>
                    </div>
                    {% else %}
                    <div style="margin-top:14px;padding:13px 15px;border-radius:12px;background:#f7f2fc;color:#60447d;font-size:13px;line-height:1.65">
                      <strong>Speaking prompt</strong><br>
                      This text is shown to the student as the speaking task. It does not need multiple-choice options. The current automatic score checks transcript length and topic keywords; it does not assess pronunciation or fluency.
                    </div>
                    {% endif %}
                </article>
                {% endfor %}
                <div id="question-editor-actions" style="position:sticky;bottom:10px;z-index:100;display:flex;gap:12px;flex-wrap:wrap;margin-top:24px;padding:12px;background:rgba(255,255,255,.97);border:1px solid #e7def3;border-radius:16px;box-shadow:0 8px 28px #30105b1c;backdrop-filter:blur(8px)">
                  <button class="btn btn-purple" type="submit" name="action" value="add_question" formnovalidate>＋ Add Question</button>
                  <button class="btn btn-yellow" type="submit" name="action" value="save">Save Changes ✓</button>
                </div>
            </form>
        </section>

        {% endif %}
        {% if section_filter == 'Listening' %}
        <section class="card" style="margin-top:24px">
          <div class="kicker">Listening · Audio library</div>
          <h2 style="color:#4d2a87;margin-top:6px">Upload Listening Audio</h2>
          <p class="muted" style="line-height:1.7">Each audio has exactly one question. Edit its question and answer choices, choose the correct answer, then upload or replace the recording. Add as many audio/question pairs as your test needs.</p>
          <form method="post" action="{{ url_for('admin_questions') }}?category={{ selected_category }}&section=Listening" style="margin:16px 0 20px">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}"><input type="hidden" name="category" value="{{ selected_category }}"><input type="hidden" name="section" value="Listening"><button class="btn btn-purple" type="submit" name="action" value="add_listening_audio">＋ Add Audio</button>
          </form>
          <div style="display:flex;justify-content:flex-end;margin:0 0 14px">
            <button type="button" class="btn btn-yellow" id="eli-save-all-listening">Save All Listening Questions ✓</button>
          </div>
          {% set audio_ns = namespace(pos=0) %}
          {% for q in questions %}{% if q[0].startswith('[Listening]') %}
            <article id="{{ 'eli-newest-audio-card' if (audio_ns.pos + 1 == listening_question_count and request.args.get('focus_new') == '1') else ('listening-audio-card-' ~ audio_ns.pos) }}" class="eli-audio-item" style="border:1px solid #e7def3;border-radius:16px;padding:18px;margin:16px 0;background:#fdfbff">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:12px">
                <h3 style="margin:0;color:#4d2a87">Listening audio {{ audio_ns.pos + 1 }}</h3>
                {% if get_audio(selected_category, audio_ns.pos) %}<span style="background:#e8f7ee;color:#176b3a;padding:5px 10px;border-radius:100px;font-size:12px;font-weight:750">✓ Real Audio File Uploaded</span>{% else %}<span class="muted" style="font-size:12px">No audio saved yet</span>{% endif %}
              </div>

              <form method="post" action="{{ url_for('admin_questions') }}?category={{ selected_category }}&section=Listening" style="display:grid;gap:12px;margin:12px 0 18px;padding:16px;border-radius:14px;background:#fff;border:1px solid #e7def3">
                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}"><input type="hidden" name="category" value="{{ selected_category }}"><input type="hidden" name="section" value="Listening"><input type="hidden" name="action" value="save_listening_question"><input type="hidden" name="listening_position" value="{{ audio_ns.pos }}">
                
                <label for="listen_q_{{ audio_ns.pos }}">Question for this audio</label><input id="listen_q_{{ audio_ns.pos }}" name="question_text" required maxlength="1000" value="{{ q[0][11:]|trim }}" style="width:100%;padding:11px;border:1px solid #d9d0e6;border-radius:10px">
                {% set option_data = q[1] %}
                <p class="muted" style="margin:0;font-size:13px">Three answer options are required. The fourth option is optional; leave it blank if you only need three choices.</p>
                {% for option_index in range(4) %}<div><label for="listen_opt_{{ audio_ns.pos }}_{{ option_index }}">Answer option {{ option_index + 1 }}{% if option_index == 3 %} <span class="muted">(optional)</span>{% else %} <span aria-hidden="true">*</span>{% endif %}</label><input id="listen_opt_{{ audio_ns.pos }}_{{ option_index }}" name="option_{{ option_index }}" {% if option_index < 3 %}required{% endif %} maxlength="500" value="{{ option_data[option_index] if option_data|length > option_index else '' }}" placeholder="{% if option_index == 3 %}Add a fourth option (optional){% else %}Enter answer option {{ option_index + 1 }}{% endif %}" style="width:100%;padding:11px;border:1px solid #d9d0e6;border-radius:10px"></div>{% endfor %}
                <div><label for="listen_correct_{{ audio_ns.pos }}">Correct answer</label><select id="listen_correct_{{ audio_ns.pos }}" name="correct_index">{% for option_index in range(option_data|length if option_data|length >= 3 else 3) %}<option value="{{ option_index }}" {% if option_index == q[2] %}selected{% endif %}>Option {{ option_index + 1 }}</option>{% endfor %}</select></div>
                <div><label for="listen_points_{{ audio_ns.pos }}">Points</label><input id="listen_points_{{ audio_ns.pos }}" type="number" name="points" min="1" max="50" value="{{ get_points(selected_category, q[0]) }}" style="max-width:120px"></div>
                <button class="btn btn-yellow" type="submit">Save Question ✓</button>
              </form>
              {% set saved_audio_file = get_audio(selected_category, audio_ns.pos) %}
              <form class="eli-audio-upload-form" method="post" enctype="multipart/form-data" action="{{ url_for('upload_listening_audio', category=selected_category, position=audio_ns.pos) }}" style="display:grid;gap:12px">
                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                <label for="audio_file_{{ audio_ns.pos }}" style="font-weight:750;color:#4d2a87">{% if saved_audio_file %}Replace audio recording (MP3 / WAV / M4A / OGG){% else %}Choose audio file (MP3 / WAV / M4A / OGG){% endif %}</label>
                <input id="audio_file_{{ audio_ns.pos }}" type="file" name="audio_file" accept=".mp3,.wav,.ogg,.m4a,.aac,.webm,audio/*" required style="width:100%;padding:11px;border:1px solid #d9d0e6;border-radius:10px;background:#fff">
                <div class="eli-new-audio-preview" hidden style="display:none;padding:14px 16px;border:2px solid #ffde00;border-radius:14px;background:linear-gradient(135deg,#28104f 0%,#47257A 100%);color:#fff;box-shadow:0 10px 24px rgba(40,16,79,0.18)">
                  <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:10px">
                    <span style="font-size:13px;color:#ffde00;font-weight:900">🎧 Instant Audio Preview — Listen Before Saving</span>
                    <span class="eli-preview-file-meta" style="font-size:11.5px;background:rgba(255,255,255,0.14);padding:3px 10px;border-radius:999px;color:#fff;font-weight:750"></span>
                  </div>
                  <audio controls preload="auto" style="width:100%;border-radius:10px;background:#fff"></audio>
                </div>
                <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
                  <button class="btn btn-yellow eli-save-audio" type="submit" disabled>Save Audio ✓</button>
                  <span class="muted eli-audio-status" aria-live="polite" style="font-size:12px">Choose an MP3 or WAV file to preview it first.</span>
                </div>
              </form>
              {% if saved_audio_file %}
              <div class="eli-saved-file-notice" style="margin:10px 0 14px;padding:12px 15px;border:1.5px solid #bfe6ce;border-radius:14px;background:#f0fbf4">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:8px">
                  <span style="font-size:13px;font-weight:850;color:#176b3a">Audio file attached: <code style="font-size:12px;color:#28104f">{{ saved_audio_file }}</code></span>
                  <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                    <a class="btn btn-purple" style="padding:6px 12px;min-height:32px;font-size:12px" href="{{ url_for('listening_audio', category=selected_category, position=audio_ns.pos, download=1) }}" download="{{ saved_audio_file }}">⬇ Download Audio</a>
                    <form method="post" action="{{ url_for('upload_listening_audio', category=selected_category, position=audio_ns.pos) }}" style="margin:0" data-confirm-title="Delete this audio recording?" data-confirm-message="This removes only the audio file so you can upload another one. The Listening question and its answer options will remain.">
                      <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                      <input type="hidden" name="action" value="delete">
                      <button class="btn" type="submit" style="padding:6px 12px;min-height:32px;font-size:12px;background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df">Delete Audio</button>
                    </form>
                  </div>
                </div>
                <audio controls preload="metadata" style="width:100%" src="{{ url_for('listening_audio', category=selected_category, position=audio_ns.pos) }}">Your browser does not support audio playback.</audio>
              </div>
              {% endif %}
              <form method="post" action="{{ url_for('admin_questions', category=selected_category, section='Listening') }}" style="margin-top:12px" data-confirm-title="Delete this Listening question?" data-confirm-message="This will permanently delete this question, its answer options, scoring points, related script, and its audio recording if one has been uploaded. Other Listening questions will remain unchanged.">
                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}"><input type="hidden" name="category" value="{{ selected_category }}"><input type="hidden" name="section" value="Listening"><input type="hidden" name="listening_position" value="{{ audio_ns.pos }}">
                <button class="btn" type="submit" name="action" value="delete_listening_audio_question" style="background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df">Delete this question{% if get_audio(selected_category, audio_ns.pos) %} + audio{% endif %}</button>
              </form>
            </article>
            {% set audio_ns.pos = audio_ns.pos + 1 %}
          {% endif %}{% endfor %}
          {% if audio_ns.pos == 0 %}
            <div class="admin-empty-state"><div class="empty-state-icon">♫</div><h3>No listening questions found</h3><p>There are no listening question slots for this student group yet, so there is nowhere to attach an audio recording.</p></div>
          {% else %}
            <div style="position:sticky;bottom:10px;z-index:100;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-top:22px;padding:12px 16px;background:rgba(255,255,255,.97);border:1.5px solid #d5c2ee;border-radius:16px;box-shadow:0 8px 28px #30105b1c;backdrop-filter:blur(8px)">
              <span style="font-size:13px;font-weight:800;color:#47257A">🎧 {{ audio_ns.pos }} Listening Question{{ 's' if audio_ns.pos != 1 else '' }} Ready</span>
              <button type="button" class="btn btn-yellow" onclick="window.eliSubmitAllListeningQuestions && window.eliSubmitAllListeningQuestions()">Save All Listening Questions ✓</button>
            </div>
          {% endif %}
        </section>
        <script>
          (() => {
            window.eliSubmitAllListeningQuestions = function() {
              const saveAll = document.getElementById('eli-save-all-listening');
              const forms = Array.from(document.querySelectorAll('.eli-audio-item form')).filter(form =>
                form.querySelector('input[name="action"][value="save_listening_question"]')
              );
              if (!forms.length) {
                if (window.eliShowSmoothAdminToast) window.eliShowSmoothAdminToast('There are no Listening questions to save.', 'delete');
                return;
              }
              for (let idx = 0; idx < forms.length; idx++) {
                const f = forms[idx];
                const qVal = (f.querySelector('input[name="question_text"]')?.value || '').trim();
                const o0 = (f.querySelector('input[name="option_0"]')?.value || '').trim();
                const o1 = (f.querySelector('input[name="option_1"]')?.value || '').trim();
                const o2 = (f.querySelector('input[name="option_2"]')?.value || '').trim();
                if (!qVal || !o0 || !o1 || !o2) {
                  f.scrollIntoView({ behavior: 'smooth', block: 'center' });
                  if (window.eliShowSmoothAdminToast) {
                    window.eliShowSmoothAdminToast(`Please fill in the question and first 3 options for Listening audio ${idx + 1}.`, 'delete');
                  }
                  return;
                }
              }
              saveAll.disabled = true;
              saveAll.textContent = 'Saving all listening questions…';
              const bulkForm = document.createElement('form');
              bulkForm.method = 'POST';
              bulkForm.action = forms[0].getAttribute('action') || window.location.href;
              const addHidden = (n, v) => {
                const inp = document.createElement('input');
                inp.type = 'hidden';
                inp.name = n;
                inp.value = v;
                bulkForm.appendChild(inp);
              };
              addHidden('_csrf_token', {{ csrf_token_value|tojson }});
              addHidden('category', {{ selected_category|tojson }});
              addHidden('section', 'Listening');
              addHidden('action', 'save_all_listening');
              addHidden('listening_count', String(forms.length));
              forms.forEach((f, idx) => {
                addHidden(`question_text_${idx}`, f.querySelector('input[name="question_text"]')?.value || '');
                for (let oi = 0; oi < 4; oi++) {
                  addHidden(`option_${idx}_${oi}`, f.querySelector(`input[name="option_${oi}"]`)?.value || '');
                }
                addHidden(`correct_index_${idx}`, f.querySelector('select[name="correct_index"]')?.value || '0');
                addHidden(`points_${idx}`, f.querySelector('input[name="points"]')?.value || '1');
              });
              document.body.appendChild(bulkForm);
              bulkForm.submit();
            };
            const saveAll = document.getElementById('eli-save-all-listening');
            if (saveAll) saveAll.addEventListener('click', window.eliSubmitAllListeningQuestions);
            
            if (!window._eliAudioPreviewDelegated) {
              window._eliAudioPreviewDelegated = true;
              const activeObjectUrls = new WeakMap();

              const syncAudioFormPreview = (input) => {
                const form = input && input.closest('.eli-audio-upload-form');
                if (!form) return;
                const previewWrap = form.querySelector('.eli-new-audio-preview');
                const previewMeta = previewWrap ? previewWrap.querySelector('.eli-preview-file-meta') : null;
                const preview = previewWrap ? previewWrap.querySelector('audio') : null;
                const save = form.querySelector('.eli-save-audio');
                const status = form.querySelector('.eli-audio-status');

                const prevUrl = activeObjectUrls.get(form);
                if (prevUrl) {
                  URL.revokeObjectURL(prevUrl);
                  activeObjectUrls.delete(form);
                }
                if (preview) {
                  preview.pause();
                  preview.removeAttribute('src');
                  preview.load();
                }
                if (previewWrap) {
                  previewWrap.hidden = true;
                  previewWrap.style.display = 'none';
                }
                if (previewMeta) previewMeta.textContent = '';
                if (save) save.disabled = true;

                const file = input.files && input.files[0];
                if (!file) {
                  if (status) status.textContent = 'Choose an audio file (MP3 / WAV / M4A / OGG) to preview it before saving.';
                  return;
                }
                const ext = (file.name.split('.').pop() || '').toLowerCase();
                const isAudioMime = (file.type || '').startsWith('audio/');
                if (!isAudioMime && !['mp3', 'wav', 'ogg', 'm4a', 'aac', 'webm'].includes(ext)) {
                  input.value = '';
                  if (status) status.textContent = 'Please select a valid audio file (MP3, WAV, M4A, OGG).';
                  return;
                }

                const objUrl = URL.createObjectURL(file);
                activeObjectUrls.set(form, objUrl);
                if (preview) {
                  preview.src = objUrl;
                  preview.load();
                }
                if (previewWrap) {
                  previewWrap.hidden = false;
                  previewWrap.style.display = 'block';
                }
                const sizeText = (file.size / (1024 * 1024)).toFixed(2) + ' MB';
                if (previewMeta) previewMeta.textContent = file.name + ' (' + sizeText + ')';
                if (status) status.textContent = '✓ Ready! Press Play above to listen before clicking Save Audio ✓.';
                if (save) {
                  save.disabled = false;
                  save.removeAttribute('disabled');
                }
              };

              document.addEventListener('change', (ev) => {
                const target = ev.target;
                if (target && target.matches('.eli-audio-upload-form input[type="file"]')) {
                  syncAudioFormPreview(target);
                }
              });

              document.addEventListener('submit', (ev) => {
                const form = ev.target;
                if (!form || !form.matches('.eli-audio-upload-form')) return;
                const input = form.querySelector('input[type="file"]');
                const status = form.querySelector('.eli-audio-status');
                if (!input || !input.files || !input.files.length) {
                  ev.preventDefault();
                  if (status) status.textContent = 'Choose and preview an audio file before saving.';
                }
              });
            }
          })();
        </script>
        {% endif %}
        {% if section_filter == 'Speaking' %}
        <section class="card" style="margin-top:24px">
          <div class="kicker">Speaking · Keyword assessment</div><h2 style="color:#4d2a87">Speaking Topic & Keywords</h2>
          <p class="muted">The topic appears to students. The score checks whether the transcript includes enough configured keywords; it does not assess pronunciation, fluency, or grammar reliably.</p>
          <form method="post" action="{{ url_for('admin_questions') }}?category={{ selected_category }}&section=Speaking">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}"><input type="hidden" name="category" value="{{ selected_category }}"><input type="hidden" name="section" value="Speaking"><input type="hidden" name="action" value="save_speaking_settings">
            <label for="speaking_topic">Speaking topic / prompt</label><textarea id="speaking_topic" name="speaking_topic" rows="3" required style="width:100%;padding:12px;border:1px solid #d9d0e6;border-radius:10px;font:inherit">{{ speaking_settings.topic }}</textarea>
            <label for="speaking_keywords" style="display:block;margin-top:12px">Keywords (comma-separated)</label><textarea id="speaking_keywords" name="speaking_keywords" rows="3" required style="width:100%;padding:12px;border:1px solid #d9d0e6;border-radius:10px;font:inherit">{{ speaking_settings.keywords|join(', ') }}</textarea>
            <div style="margin-top:14px;max-width:220px">
              <label for="speaking_points" style="display:block;font-weight:850;color:#28104f;margin-bottom:4px">Speaking Points (1–10 pts)</label>
              <input id="speaking_points" type="number" name="speaking_points" min="1" max="50" value="{{ speaking_settings.points or 1 }}" required style="width:100%;padding:10px;border:1px solid #d9d0e6;border-radius:10px">
            </div>
            <details style="margin-top:12px"><summary style="cursor:pointer;color:#4d2a87;font-weight:750">Advanced scoring (optional)</summary><label for="speaking_required" style="display:block;margin-top:10px">Minimum matching keywords</label><input id="speaking_required" type="number" name="speaking_required" min="1" max="40" value="{{ speaking_settings.required_count }}" required style="max-width:150px"><p class="muted" style="font-size:12px">Leave the default value if you're unsure.</p></details>
            <div style="margin-top:14px"><button class="btn btn-yellow" type="submit">Save Changes ✓</button></div>
          </form>
        </section>

        {% endif %}
                <script>
          (() => {
            
            window.eliGetSectionPointInputs = function() {
              const sec = {{ section_filter|tojson }};
              if (sec === 'Reading') {
                return Array.from(document.querySelectorAll('#question-form input[name^="points_"]'));
              }
              if (sec === 'Listening') {
                return Array.from(document.querySelectorAll('.eli-audio-item input[name="points"]'));
              }
              return Array.from(document.querySelectorAll('input[name="speaking_points"]'));
            };
            window.eliRecalculateTestPoints = function() {
              const sec = {{ section_filter|tojson }};
              const otherPts = {{ (listening_pts_total + speaking_pts_total) if section_filter == 'Reading' else ((reading_pts_total + speaking_pts_total) if section_filter == 'Listening' else (reading_pts_total + listening_pts_total)) }};
              const inputs = window.eliGetSectionPointInputs();
              let secSum = 0;
              inputs.forEach(inp => {
                const v = Math.max(1, Math.min(50, parseInt(inp.value || '1', 10) || 1));
                secSum += v;
              });
              const grand = otherPts + secSum;
              const dispId = sec === 'Reading' ? 'eli-reading-pts-display' : (sec === 'Listening' ? 'eli-listening-pts-display' : 'eli-speaking-pts-display');
              const secDisp = document.getElementById(dispId);
              if (secDisp) secDisp.textContent = String(secSum);
              const g1 = document.getElementById('eli-grand-total-pts');
              const g2 = document.getElementById('eli-grand-total-pts-box');
              if (g1) g1.textContent = String(grand);
              if (g2) g2.textContent = String(grand);
            };
            let _eliPointsSaveTimer = null;
            window.eliQuickSaveSectionPoints = async function(silentToast = false) {
              const sec = {{ section_filter|tojson }};
              const cat = {{ selected_category|tojson }};
              const csrf = {{ csrf_token_value|tojson }};
              const fd = new FormData();
              fd.append('_csrf_token', csrf);
              fd.append('category', cat);
              fd.append('section', sec);
              if (sec === 'Speaking') {
                const spInp = document.querySelector('input[name="speaking_points"]');
                fd.append('speaking_points', spInp ? spInp.value : '4');
              } else {
                const inputs = window.eliGetSectionPointInputs();
                fd.append('count', String(inputs.length));
                inputs.forEach((inp, idx) => {
                  fd.append(`pt_${idx}`, inp.value || '1');
                });
              }
              try {
                const res = await fetch('/admin/questions/quick-save-points', {
                  method: 'POST',
                  body: fd,
                  credentials: 'same-origin'
                });
                const data = await res.json();
                if (data && data.ok) {
                  if (typeof data.grand_total === 'number') {
                    const g1 = document.getElementById('eli-grand-total-pts');
                    const g2 = document.getElementById('eli-grand-total-pts-box');
                    if (g1) g1.textContent = String(data.grand_total);
                    if (g2) g2.textContent = String(data.grand_total);
                  }
                  if (!silentToast && window.eliShowSmoothAdminToast) {
                    window.eliShowSmoothAdminToast(data.message || 'Points saved!', 'success');
                  }
                }
              } catch (err) {}
            };

            window.eliApplyBulkQuestionPoints = function(val, autoSaveNow = true) {
              const cleanVal = Math.max(1, Math.min(50, parseInt(val || '1', 10) || 1));
              const bulkBox = document.getElementById('eli-custom-bulk-pts');
              if (bulkBox) bulkBox.value = String(cleanVal);
              document.querySelectorAll('.eli-preset-pt-btn').forEach(btn => {
                const isMatch = Number(btn.dataset.pt) === cleanVal;
                btn.style.background = isMatch ? '#ffde00' : '';
                btn.style.color = isMatch ? '#28104f' : '';
              });
              const inputs = window.eliGetSectionPointInputs();
              inputs.forEach(inp => {
                inp.value = String(cleanVal);
                inp.setAttribute('value', String(cleanVal));
              });
              window.eliRecalculateTestPoints();
              if (autoSaveNow) {
                clearTimeout(_eliPointsSaveTimer);
                window.eliQuickSaveSectionPoints(false);
              }
            };

            document.addEventListener('input', (ev) => {
              if (ev.target && (ev.target.name === 'points' || ev.target.name === 'speaking_points' || (ev.target.name || '').startsWith('points_'))) {
                window.eliRecalculateTestPoints();
                clearTimeout(_eliPointsSaveTimer);
                _eliPointsSaveTimer = setTimeout(() => {
                  window.eliQuickSaveSectionPoints(false);
                }, 550);
              }
            });

            // Smooth AJAX save for individual Listening question forms (no page reload, no scroll jump!)
            document.querySelectorAll('.eli-audio-item form').forEach(form => {
              if (!form.querySelector('input[name="action"][value="save_listening_question"]')) return;
              form.addEventListener('submit', async (ev) => {
                ev.preventDefault();
                const btn = form.querySelector('button[type="submit"]');
                const origTxt = btn ? btn.textContent : 'Save Question ✓';
                if (btn) { btn.disabled = true; btn.textContent = 'Saving…'; }
                try {
                  const res = await fetch(form.getAttribute('action') || window.location.href, {
                    method: 'POST',
                    body: new FormData(form),
                    headers: { 'X-Requested-With': 'XMLHttpRequest' },
                    credentials: 'same-origin'
                  });
                  const data = await res.json();
                  if (data && data.ok) {
                    window.eliRecalculateTestPoints();
                    if (window.eliShowSmoothAdminToast) window.eliShowSmoothAdminToast(data.message || 'Listening question saved!', 'success');
                  } else if (window.eliShowSmoothAdminToast) {
                    window.eliShowSmoothAdminToast((data && data.error) || 'Please fill in all required fields.', 'delete');
                  }
                } catch (e) {
                  form.submit();
                  return;
                } finally {
                  if (btn) { btn.disabled = false; btn.textContent = origTxt; }
                }
              });
            });

            const editorForm = document.getElementById('question-form');
            const scrollField = document.getElementById('editor-scroll-y');
            const params = new URLSearchParams(window.location.search);
            const newestCard = document.getElementById('eli-newest-question-card') || document.getElementById('eli-newest-audio-card');
            if (params.get('focus_new') === '1' && newestCard) {
              requestAnimationFrame(() => {
                newestCard.scrollIntoView({ behavior: 'smooth', block: 'center' });
                newestCard.style.transition = 'border-color 0.3s ease, box-shadow 0.3s ease';
                newestCard.style.borderColor = '#ffde00';
                newestCard.style.boxShadow = '0 0 0 4px rgba(255, 222, 0, 0.36), 0 16px 38px rgba(40, 16, 79, 0.16)';
                const firstInput = newestCard.querySelector('textarea, input[type="text"]');
                if (firstInput) setTimeout(() => firstInput.focus(), 240);
              });
            } else if (editorForm && scrollField) {
              const savedScroll = Number(scrollField.value || 0);
              if (savedScroll > 0) requestAnimationFrame(() => window.scrollTo(0, savedScroll));
            }
            if (editorForm && scrollField) {
              editorForm.addEventListener('submit', () => { scrollField.value = String(window.scrollY || 0); });
            }
          })();
        </script>
    """, categories=active_cats, selected_category=category,
       questions=questions, listening_scripts=listening_scripts,
       saved_scroll=saved_scroll, csrf_token_value=get_csrf_token(), get_points=_fast_get_pts, extract_q_img=extract_question_image_and_text, get_audio=get_listening_audio, speaking_settings=sp_cfg, section_filter=section_filter, reading_qs_count=len(reading_qs_all), listening_qs_count=len(listening_qs_all), speaking_qs_count=max(1, len(speaking_qs_all)), reading_pts_total=reading_pts_total, listening_pts_total=listening_pts_total, speaking_pts_total=speaking_pts_total, grand_total_pts=grand_total_pts, lvl_bands=lvl_bands)
    return page("Question Manager", content)



# --------------------------------------------------
# Homepage media/content manager: all changes are handled from the admin dashboard.


# Public news/events and admin announcement manager
# --------------------------------------------------

NEWS_UPLOAD_DIR = os.path.join(BASE_DIR, "static", "news_uploads")
WHY_VIDEO_UPLOAD_DIR = os.path.join(BASE_DIR, "static", "why_choose_videos")
os.makedirs(WHY_VIDEO_UPLOAD_DIR, exist_ok=True)
ALLOWED_WHY_VIDEO_EXTENSIONS = {"mp4", "webm", "ogg", "mov", "m4v"}
ALLOWED_NEWS_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
DIRECT_VIDEO_EXTENSIONS = (".mp4", ".webm", ".ogg", ".mov", ".m4v")

def safe_video_url(value):
    """Normalize ANY YouTube, Vimeo, or direct video link into a working embed/playback URL."""
    value = (value or "").strip()
    if not value:
        return None
    if value.startswith("/static/"):
        return value
    # If the user pasted a full <iframe ... src="..."> snippet, extract the src attribute automatically
    iframe_match = re.search(r'src=["\']([^"\']+)["\']', value, re.IGNORECASE)
    if iframe_match:
        value = iframe_match.group(1).strip()
    if not re.match(r"^https?://", value, re.IGNORECASE):
        value = "https://" + value.lstrip("/")
    from urllib.parse import urlparse, parse_qs
    parsed = urlparse(value)
    host = (parsed.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]

    # 1. Any YouTube domain (youtube.com, youtu.be, m.youtube.com, music.youtube.com, youtube-nocookie.com)
    if host in {"youtu.be", "youtube.com", "m.youtube.com", "music.youtube.com", "youtube-nocookie.com"} or host.endswith(".youtube.com"):
        qs = parse_qs(parsed.query)
        video_id = ""
        if host == "youtu.be":
            video_id = parsed.path.strip("/").split("/")[0]
        elif "v" in qs and qs["v"]:
            video_id = qs["v"][0]
        else:
            parts = [p for p in parsed.path.strip("/").split("/") if p]
            if len(parts) >= 2 and parts[0] in {"embed", "shorts", "live", "v", "e", "watch"}:
                video_id = parts[1]
            elif len(parts) == 1 and re.fullmatch(r"[A-Za-z0-9_-]{11}", parts[0]):
                video_id = parts[0]
        if not video_id:
            yt_regex = re.search(r"(?:v=|/embed/|/shorts/|/live/|youtu\.be/)([A-Za-z0-9_-]{6,20})", value)
            if yt_regex:
                video_id = yt_regex.group(1)
        video_id = (video_id or "").split("?")[0].split("&")[0].strip()
        if not re.fullmatch(r"[A-Za-z0-9_-]{6,20}", video_id):
            raise ValueError("Please enter a valid YouTube video link.")
        return f"https://www.youtube.com/embed/{video_id}?rel=0"

    # 2. Any Vimeo domain (vimeo.com, player.vimeo.com, vimeo.com/channels/..., unlisted vimeo.com/123456/abcdef)
    if host in {"vimeo.com", "player.vimeo.com"} or host.endswith(".vimeo.com"):
        qs = parse_qs(parsed.query)
        h_param = qs.get("h", [""])[0]
        unlisted_match = re.search(r"/(?:video/|videos/)?(\d{5,})/([A-Za-z0-9]{6,})", parsed.path)
        if unlisted_match:
            vid_id, h_code = unlisted_match.group(1), unlisted_match.group(2)
            return f"https://player.vimeo.com/video/{vid_id}?h={h_code}"
        match = re.search(r"(\d{5,})", parsed.path)
        if not match:
            raise ValueError("Please enter a valid Vimeo video link.")
        vid_id = match.group(1)
        if h_param:
            return f"https://player.vimeo.com/video/{vid_id}?h={h_param}"
        return f"https://player.vimeo.com/video/{vid_id}"

    # 3. Direct video file URL or any valid https embed link
    if parsed.path.lower().endswith(DIRECT_VIDEO_EXTENSIONS):
        return value
    return value

def save_news_image(file_storage):
    """Save a supported image with a generated filename; return its stored name."""
    if not file_storage or not file_storage.filename:
        return None
    original = secure_filename(file_storage.filename)
    if "." not in original:
        raise ValueError("Please upload a PNG, JPG, WEBP, or GIF image.")
    extension = original.rsplit(".", 1)[1].lower()
    if extension not in ALLOWED_NEWS_IMAGE_EXTENSIONS:
        raise ValueError("Supported image formats: PNG, JPG, WEBP, and GIF.")
    os.makedirs(NEWS_UPLOAD_DIR, exist_ok=True)
    stored_name = secrets.token_hex(16) + "." + extension
    file_storage.save(os.path.join(NEWS_UPLOAD_DIR, stored_name))
    return stored_name

def validate_external_url(value):
    value = (value or "").strip()
    if not value:
        return None
    if not re.match(r"^https?://", value, re.IGNORECASE):
        value = "https://" + value
    return value







def reset_admin_password_from_terminal():
    """Secure local recovery path; leaves student results untouched."""
    print("Reset Admin Password — student results will not be deleted.")
    first = getpass("Enter a new password (at least 14 characters): ")
    second = getpass("Confirm the new password: ")
    if len(first) < 14 or len(first) > 256:
        print("Password must be between 14 and 256 characters.")
        raise SystemExit(2)
    if first != second:
        print("Passwords do not match.")
        raise SystemExit(2)

    password_hash = generate_password_hash(first)
    version = secrets.token_urlsafe(32)
    with get_db() as conn:
        conn.execute("""
            INSERT INTO admin_account (id, password_hash, session_version, updated_at)
            VALUES (1, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                password_hash = excluded.password_hash,
                session_version = excluded.session_version,
                updated_at = excluded.updated_at
        """, (
            password_hash,
            version,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.execute("DELETE FROM admin_login_attempts")
        conn.commit()
    print("Admin password updated. Existing admin sessions are invalidated.")


# --------------------------------------------------
# Start server
# --------------------------------------------------


