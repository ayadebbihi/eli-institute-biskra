"""HTTP routes for the ELI placement test.

Handlers use shared configuration and helpers from :mod:`eli_app.core`.
"""

import re
from .core import *  # noqa: F401,F403 - shared Flask app and helpers

@app.route("/listening-audio/<category>/<int:position>")
def listening_audio(category, position):
    if category not in CATEGORIES:
        abort(404)
    filename = get_listening_audio(category, position)
    if not filename:
        abort(404)
    os.makedirs(AUDIO_DIR, exist_ok=True)
    full_path = os.path.join(AUDIO_DIR, filename)
    if not os.path.isfile(full_path):
        abort(404)
    as_att = request.args.get("download") == "1"
    return send_from_directory(
        AUDIO_DIR,
        filename,
        conditional=True,
        as_attachment=as_att,
        download_name=filename if as_att else None,
    )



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


@app.route("/", methods=["GET"])
def home():
    with get_db() as conn:
        campaign = conn.execute("SELECT registration_start, discount_end FROM campaign_settings WHERE id = 1").fetchone()
        # Use the same category records edited in Manage Course Categories so
        # homepage What We Offer images stay in sync with the dashboard.
        homepage_category_cards = [dict(row) for row in conn.execute(
            "SELECT * FROM course_page_cards WHERE active=1 ORDER BY is_default DESC, position, id"
        ).fetchall()]
        homepage_blocks = conn.execute("SELECT * FROM homepage_blocks WHERE published = 1 ORDER BY position ASC, id DESC").fetchall()
        homepage_news = conn.execute("SELECT * FROM announcements WHERE published=1 ORDER BY COALESCE(event_date, '') DESC, created_at DESC LIMIT 3").fetchall()
        schedule_rows = conn.execute("""SELECT s.*, (SELECT COUNT(*) FROM course_bookings b WHERE b.schedule_id=s.id) AS booked
            FROM course_schedules s WHERE s.active=1 ORDER BY s.start_date, s.start_time, s.id""").fetchall()
        homepage_schedules = [dict(row) | {"places_left": max(0, int(row["capacity"]) - int(row["booked"]))} for row in schedule_rows if int(row["booked"]) < int(row["capacity"])][:3]
        homepage_instructors = []
        seen_inst_names = set()
        try:
            t_rows = conn.execute(
                """SELECT id, full_name, username, specialization, categories_taught, groups_taught, bio, avatar_image
                   FROM teacher_accounts
                   WHERE active=1
                   ORDER BY id DESC
                   LIMIT 250"""
            ).fetchall()
            for r in t_rows:
                av = (r["avatar_image"] or "").strip()
                if av and not av.startswith(("data:", "http://", "https://", "/")):
                    av_url = url_for("static", filename=av)
                else:
                    av_url = av
                role_txt = (r["categories_taught"] or r["specialization"] or "English Instructor").strip()
                bio_txt = (r["bio"] or "").strip() or f"ELI Institute instructor guiding learners in {role_txt}."
                nm = (r["full_name"] or r["username"] or "ELI Instructor").strip()
                seen_inst_names.add(nm.lower())
                homepage_instructors.append({
                    "id": r["id"],
                    "name": nm,
                    "username": (r["username"] or "").strip(),
                    "badge": (r["groups_taught"] or "ELI Instructor").strip(),
                    "role": role_txt,
                    "bio": bio_txt[:220],
                    "avatar": av_url,
                    "profile_url": url_for("public_teacher_profile", username=r["username"]) if r["username"] else "",
                })
        except Exception:
            pass
        try:
            if len(homepage_instructors) < 250:
                i_rows = conn.execute(
                    "SELECT id, name, experience, role, bio, image_url FROM instructors ORDER BY sort_order ASC, id DESC LIMIT ?",
                    (250 - len(homepage_instructors),),
                ).fetchall()
                for r in i_rows:
                    nm = (r["name"] or "").strip()
                    if not nm or nm.lower() in seen_inst_names:
                        continue
                    seen_inst_names.add(nm.lower())
                    homepage_instructors.append({
                        "id": f"inst_{r['id']}",
                        "name": nm,
                        "username": "",
                        "badge": (r["experience"] or "ELI Instructor").strip(),
                        "role": (r["role"] or "English Instructor").strip(),
                        "bio": ((r["bio"] or "").strip() or "Dedicated ELI Institute English educator.")[:220],
                        "avatar": (r["image_url"] or "").strip(),
                        "profile_url": "",
                    })
        except Exception:
            pass
    homepage_reviews_data = get_reviews_summary(limit=get_homepage_reviews_limit())
    review_challenge = get_human_security_challenge("review")
    content = render_template_string(
        HOME,
        education_levels=EDUCATION_LEVELS,
        campaign=campaign,
        homepage_blocks=homepage_blocks,
        homepage_category_cards=homepage_category_cards,
        homepage_news=homepage_news,
        homepage_schedules=homepage_schedules,
        homepage_instructors=homepage_instructors,
        homepage_reviews_data=homepage_reviews_data,
        review_challenge=review_challenge,
        site_pages_cfg=get_site_pages_settings(),
        contact_cfg=get_contact_settings(),
        category_names={key: value["name"] for key, value in CATEGORIES.items()},
        csrf_token_value=get_csrf_token(),
        selected_category=request.args.get("category", ""),
        selected_course_type=session.get("course_type", "in-class"),
        student_logged_in=bool(session.get("student_account_id")),
        student_name=get_student_display_name(),
        student_welcome_new=bool(session.get("student_welcome_new", False))
    )
    return page("Student Registration", content)


def get_student_display_name():
    student_id = session.get("student_account_id")
    if not student_id: return "Student"
    with get_db() as conn:
        row = conn.execute("SELECT full_name FROM student_accounts WHERE id=?", (student_id,)).fetchone()
    return row["full_name"] if row else "Student"


@app.route("/placement-test", methods=["GET"])
def placement_test_page():
    """Allow unlimited placement tests for Admin, and up to 2 attempts per age category for students."""
    wants_retake = request.args.get("retake") == "1"
    req_cat = (request.args.get("category") or "").strip().lower()
    if req_cat not in CATEGORIES:
        req_cat = ""

    if not is_admin_tester():
        with get_db() as conn:
            cat_attempts = get_user_test_attempts(conn, category=req_cat) if req_cat else []
            all_attempts = get_user_test_attempts(conn)

        # If a specific category was chosen (e.g. Teens or Kids), check attempts only for THAT category!
        if req_cat:
            if cat_attempts and (len(cat_attempts) >= MAX_TEST_ATTEMPTS or not wants_retake):
                latest = cat_attempts[-1]
                cat_key = latest.get("category") if latest.get("category") in CATEGORIES else req_cat
                score = int(latest.get("score") or 0)
                total = int(latest.get("total") or 0)
                level = latest.get("recommended_level") or calculate_level(cat_key, score, total)[0]
                description = calculate_level(cat_key, score, total)[1]
                display_name = get_student_display_name()
                if display_name == "Student" and latest.get("full_name"):
                    display_name = latest["full_name"]
                content = render_cambridge_result_content(
                    student_name=display_name,
                    category=cat_key,
                    level=level,
                    description=description,
                    score=score,
                    total=total,
                    result_id=latest.get("id"),
                    created_at=latest.get("created_at", ""),
                    attempts_used=len(cat_attempts),
                    max_attempts=MAX_TEST_ATTEMPTS,
                )
                return page("Your Placement Result", content)
        elif all_attempts and not wants_retake:
            latest = all_attempts[-1]
            cat_key = latest.get("category") if latest.get("category") in CATEGORIES else "adults"
            with get_db() as conn:
                same_cat_attempts = get_user_test_attempts(conn, category=cat_key)
            score = int(latest.get("score") or 0)
            total = int(latest.get("total") or 0)
            level = latest.get("recommended_level") or calculate_level(cat_key, score, total)[0]
            description = calculate_level(cat_key, score, total)[1]
            display_name = get_student_display_name()
            if display_name == "Student" and latest.get("full_name"):
                display_name = latest["full_name"]
            content = render_cambridge_result_content(
                student_name=display_name,
                category=cat_key,
                level=level,
                description=description,
                score=score,
                total=total,
                result_id=latest.get("id"),
                created_at=latest.get("created_at", ""),
                attempts_used=len(same_cat_attempts),
                max_attempts=MAX_TEST_ATTEMPTS,
            )
            return page("Your Placement Result", content)

    selected_category = req_cat or session.get("placement_test_category_key") or session.get("course_category", "")
    if selected_category not in CATEGORIES:
        selected_category = ""
    content = render_template_string("""
        <style>
      /* === ELI Placement Page Luxury Upgrade === */
      .placement-hero .eli-test-hero-orb {
        display: none !important;
      }
      .placement-hero {
        padding: 58px 24px 62px !important;
        text-align: center !important;
      }
      .placement-hero .eli-test-hero-pill {
        display: inline-flex !important;
        align-items: center !important;
        gap: 8px !important;
        padding: 8px 20px !important;
        border-radius: 999px !important;
        background: rgba(250, 204, 21, 0.16) !important;
        border: 1.5px solid rgba(250, 204, 21, 0.58) !important;
        color: #facc15 !important;
        font-size: 11.8px !important;
        font-weight: 900 !important;
        letter-spacing: 1.25px !important;
        text-transform: uppercase !important;
        backdrop-filter: blur(8px) !important;
        margin-bottom: 16px !important;
        box-shadow: 0 8px 22px rgba(0, 0, 0, 0.18) !important;
      }
      .placement-hero h1 {
        font-size: clamp(30px, 4.2vw, 48px) !important;
        font-weight: 900 !important;
        letter-spacing: -0.02em !important;
        margin: 0 auto 14px !important;
        max-width: 780px !important;
      }
      .placement-hero p {
        max-width: 640px !important;
        margin: 0 auto 22px !important;
        font-size: 16.5px !important;
        line-height: 1.65 !important;
        opacity: 0.94 !important;
      }
      .placement-hero .eli-test-hero-badges {
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        flex-wrap: wrap !important;
        gap: 10px !important;
        margin-top: 8px !important;
      }
      .placement-hero .eli-test-hero-badges span {
        display: inline-flex !important;
        align-items: center !important;
        gap: 7px !important;
        padding: 8px 16px !important;
        border-radius: 999px !important;
        background: rgba(255, 255, 255, 0.12) !important;
        border: 1px solid rgba(255, 255, 255, 0.24) !important;
        color: #ffffff !important;
        font-size: 13.2px !important;
        font-weight: 700 !important;
        backdrop-filter: blur(8px) !important;
      }

      /* قسم اختيار الفئة العمرية — عرض كامل للشاشة بدون بطاقة منفصلة */
      .placement-choice-wrap {
        width: 100vw !important;
        max-width: 100vw !important;
        margin: 0 calc(50% - 50vw) !important;
        padding: 54px clamp(20px, 4vw, 64px) 62px !important;
        border-radius: 0 !important;
        border: none !important;
        border-bottom: 1px solid rgba(109, 40, 217, 0.08) !important;
        box-shadow: none !important;
        background: linear-gradient(180deg, #ffffff 0%, #faf6ff 100%) !important;
      }
      .placement-choice-wrap form {
        max-width: 1320px !important;
        margin: 0 auto !important;
      }

      /* ترويسات الأقسام الموحّدة مع صفحة تفاصيل الدورات */
      .placement-choice-wrap .eli-section-heading,
      .eli-test-steps-section .eli-section-heading {
        text-align: center !important;
        max-width: 740px !important;
        margin: 0 auto 40px !important;
      }
      .placement-choice-wrap .eli-eyebrow,
      .eli-test-steps-section .eli-eyebrow {
        display: inline-flex !important;
        align-items: center !important;
        gap: 8px !important;
        padding: 7px 18px !important;
        border-radius: 999px !important;
        background: rgba(250, 204, 21, 0.16) !important;
        border: 1.5px solid rgba(250, 204, 21, 0.55) !important;
        color: #5b21b6 !important;
        font-size: 11.8px !important;
        font-weight: 900 !important;
        letter-spacing: 1.2px !important;
        text-transform: uppercase !important;
        margin-bottom: 14px !important;
      }
      .placement-choice-wrap .eli-section-heading h2,
      .eli-test-steps-section .eli-section-heading h2 {
        margin: 0 0 14px !important;
        font-size: clamp(28px, 3.4vw, 40px) !important;
        font-weight: 900 !important;
        color: #24084a !important;
        letter-spacing: -0.02em !important;
        line-height: 1.16 !important;
      }
      .placement-choice-wrap .eli-section-heading h2::after,
      .eli-test-steps-section .eli-section-heading h2::after {
        content: "" !important;
        display: block !important;
        width: 78px !important;
        height: 4px !important;
        border-radius: 999px !important;
        margin: 14px auto 0 !important;
        background: linear-gradient(90deg, #5b21b6 0%, #facc15 100%) !important;
      }
      .placement-choice-wrap .eli-section-heading p,
      .eli-test-steps-section .eli-section-heading p {
        margin: 0 !important;
        color: #61507a !important;
        font-size: 15.6px !important;
        line-height: 1.7 !important;
      }

      /* بطاقات الفئات الثلاث — UX واضح وتفاعلي */
      .placement-category-grid {
        display: grid !important;
        grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
        gap: 26px !important;
        margin-bottom: 36px !important;
      }
      .placement-category-grid label.category {
        position: relative !important;
        display: flex !important;
        flex-direction: column !important;
        padding: 0 !important;
        border-radius: 24px !important;
        overflow: hidden !important;
        background: #ffffff !important;
        border: 2px solid rgba(109, 40, 217, 0.12) !important;
        box-shadow: 0 14px 36px rgba(46, 16, 101, 0.06) !important;
        cursor: pointer !important;
        transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.35s ease, border-color 0.3s ease !important;
      }
      .placement-category-grid label.category:hover {
        transform: translateY(-7px) !important;
        border-color: rgba(109, 40, 217, 0.36) !important;
        box-shadow: 0 24px 52px rgba(46, 16, 101, 0.13) !important;
      }
      .placement-category-grid label.category:has(input:checked) {
        transform: translateY(-7px) !important;
        border-color: #facc15 !important;
        box-shadow:
          0 0 0 4px rgba(250, 204, 21, 0.30),
          0 26px 56px rgba(46, 16, 101, 0.18) !important;
      }
      .placement-category-grid label.category .category-photo {
        position: relative !important;
        display: block !important;
        height: 230px !important;
        overflow: hidden !important;
        background: #1e0b3a !important;
      }
      .placement-category-grid label.category .category-photo::after {
        content: "" !important;
        position: absolute !important;
        inset: 0 !important;
        background: linear-gradient(180deg, rgba(36, 8, 74, 0.04) 45%, rgba(36, 8, 74, 0.56) 100%) !important;
        pointer-events: none !important;
      }
      .placement-category-grid label.category .category-photo img {
        width: 100% !important;
        height: 100% !important;
        object-fit: cover !important;
        transition: transform 0.55s cubic-bezier(0.22, 1, 0.36, 1) !important;
      }
      .placement-category-grid label.category:hover .category-photo img {
        transform: scale(1.06) !important;
      }
      .placement-category-grid label.category .category-age-badge {
        position: absolute !important;
        bottom: 14px !important;
        inset-inline-start: 14px !important;
        z-index: 2 !important;
        padding: 6px 14px !important;
        border-radius: 999px !important;
        background: rgba(36, 8, 74, 0.86) !important;
        border: 1.5px solid rgba(250, 204, 21, 0.65) !important;
        color: #facc15 !important;
        font-size: 12.2px !important;
        font-weight: 900 !important;
        letter-spacing: 0.4px !important;
        backdrop-filter: blur(6px) !important;
      }
      .placement-category-grid label.category .category-copy {
        display: flex !important;
        flex-direction: column !important;
        gap: 6px !important;
        padding: 24px 24px 26px !important;
        flex: 1 !important;
      }
      .placement-category-grid label.category .category-copy strong {
        font-size: 21px !important;
        font-weight: 900 !important;
        color: #24084a !important;
        line-height: 1.25 !important;
      }
      .placement-category-grid label.category .category-copy small {
        display: inline-block !important;
        font-size: 13px !important;
        font-weight: 800 !important;
        color: #6d28d9 !important;
        margin-bottom: 4px !important;
      }
      .placement-category-grid label.category .category-copy .category-hint {
        font-size: 14.3px !important;
        line-height: 1.66 !important;
        color: #5d4d75 !important;
      }
      .placement-category-grid label.category .category-check {
        position: absolute !important;
        top: 14px !important;
        inset-inline-end: 14px !important;
        z-index: 3 !important;
        width: 36px !important;
        height: 36px !important;
        border-radius: 50% !important;
        display: grid !important;
        place-items: center !important;
        font-size: 16px !important;
        font-weight: 900 !important;
        background: rgba(255, 255, 255, 0.88) !important;
        color: transparent !important;
        border: 2px solid rgba(109, 40, 217, 0.24) !important;
        transition: all 0.25s ease !important;
      }
      .placement-category-grid label.category:has(input:checked) .category-check {
        background: linear-gradient(135deg, #facc15 0%, #eab308 100%) !important;
        color: #24084a !important;
        border-color: #ffffff !important;
        transform: scale(1.1) !important;
        box-shadow: 0 8px 20px rgba(234, 179, 8, 0.45) !important;
      }

      /* زر البدء الرئيسي */
      .placement-start-btn {
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        max-width: 460px !important;
        margin: 0 auto !important;
        padding: 17px 34px !important;
        border-radius: 16px !important;
        font-size: 17px !important;
        font-weight: 900 !important;
        background: linear-gradient(135deg, #facc15 0%, #f59e0b 100%) !important;
        color: #24084a !important;
        border: none !important;
        box-shadow: 0 16px 34px rgba(245, 158, 11, 0.34) !important;
        transition: transform 0.25s ease, box-shadow 0.25s ease !important;
      }
      .placement-start-btn:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 22px 44px rgba(245, 158, 11, 0.46) !important;
      }

      /* قسم How It Works — مطابق تماماً لتصميم What You'll Learn في صفحة التفاصيل */
      .eli-test-steps-section {
        width: 100vw !important;
        max-width: 100vw !important;
        margin: 0 calc(50% - 50vw) !important;
        padding: 62px clamp(20px, 4vw, 64px) 74px !important;
        background: linear-gradient(180deg, #faf6ff 0%, #ffffff 100%) !important;
      }
      .eli-test-steps-grid {
        max-width: 1320px !important;
        margin: 0 auto !important;
        display: grid !important;
        grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
        gap: 22px !important;
      }
      .eli-test-step-card {
        position: relative !important;
        overflow: hidden !important;
        padding: 28px 26px 26px !important;
        border-radius: 24px !important;
        background: linear-gradient(160deg, #ffffff 0%, #faf6ff 100%) !important;
        border: 1.5px solid rgba(109, 40, 217, 0.12) !important;
        box-shadow: 0 14px 36px rgba(46, 16, 101, 0.06) !important;
        transition: transform 0.4s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.35s ease, border-color 0.35s ease !important;
      }
      .eli-test-step-card::before {
        content: "" !important;
        position: absolute !important;
        top: 0 !important;
        left: 0 !important;
        right: 0 !important;
        height: 4px !important;
        background: linear-gradient(90deg, #5b21b6, #facc15) !important;
        transform: scaleX(0) !important;
        transform-origin: left !important;
        transition: transform 0.4s cubic-bezier(0.22, 1, 0.36, 1) !important;
      }
      .eli-test-step-card:hover {
        transform: translateY(-7px) !important;
        border-color: rgba(250, 204, 21, 0.65) !important;
        box-shadow: 0 24px 52px rgba(46, 16, 101, 0.13) !important;
      }
      .eli-test-step-card:hover::before {
        transform: scaleX(1) !important;
      }
      .eli-test-step-card .step-icon {
        width: 52px !important;
        height: 52px !important;
        border-radius: 16px !important;
        display: grid !important;
        place-items: center !important;
        background: linear-gradient(135deg, #2e1065 0%, #6d28d9 100%) !important;
        color: #facc15 !important;
        margin-bottom: 18px !important;
        box-shadow: 0 10px 22px rgba(91, 33, 182, 0.24) !important;
        transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1) !important;
      }
      .eli-test-step-card:hover .step-icon {
        transform: scale(1.08) rotate(-4deg) !important;
      }
      .eli-test-step-card .step-num {
        position: absolute !important;
        top: 24px !important;
        inset-inline-end: 24px !important;
        font-size: 26px !important;
        font-weight: 900 !important;
        letter-spacing: -0.04em !important;
        color: rgba(109, 40, 217, 0.16) !important;
        line-height: 1 !important;
        transition: color 0.3s ease !important;
      }
      .eli-test-step-card:hover .step-num {
        color: rgba(234, 179, 8, 0.55) !important;
      }
      .eli-test-step-card h3 {
        margin: 0 0 9px !important;
        color: #24084a !important;
        font-size: 18.5px !important;
        font-weight: 900 !important;
        line-height: 1.3 !important;
      }
      .eli-test-step-card p {
        margin: 0 !important;
        color: #5d4d75 !important;
        font-size: 14.3px !important;
        line-height: 1.68 !important;
      }

      /* دعم الوضع الداكن (Dark Mode) */
      html[data-theme="dark"] .placement-choice-wrap,
      html.dark .placement-choice-wrap {
        background: linear-gradient(180deg, #130627 0%, #190933 100%) !important;
        border-bottom-color: rgba(250, 204, 21, 0.12) !important;
      }
      html[data-theme="dark"] .eli-test-steps-section,
      html.dark .eli-test-steps-section {
        background: linear-gradient(180deg, #190933 0%, #110522 100%) !important;
      }
      html[data-theme="dark"] .placement-choice-wrap .eli-eyebrow,
      html.dark .placement-choice-wrap .eli-eyebrow,
      html[data-theme="dark"] .eli-test-steps-section .eli-eyebrow,
      html.dark .eli-test-steps-section .eli-eyebrow {
        color: #facc15 !important;
        background: rgba(250, 204, 21, 0.14) !important;
        border-color: rgba(250, 204, 21, 0.40) !important;
      }
      html[data-theme="dark"] .placement-choice-wrap .eli-section-heading h2,
      html.dark .placement-choice-wrap .eli-section-heading h2,
      html[data-theme="dark"] .eli-test-steps-section .eli-section-heading h2,
      html.dark .eli-test-steps-section .eli-section-heading h2,
      html[data-theme="dark"] .placement-category-grid label.category .category-copy strong,
      html.dark .placement-category-grid label.category .category-copy strong,
      html[data-theme="dark"] .eli-test-step-card h3,
      html.dark .eli-test-step-card h3 {
        color: #ffffff !important;
      }
      html[data-theme="dark"] .placement-choice-wrap .eli-section-heading p,
      html.dark .placement-choice-wrap .eli-section-heading p,
      html[data-theme="dark"] .eli-test-steps-section .eli-section-heading p,
      html.dark .eli-test-steps-section .eli-section-heading p,
      html[data-theme="dark"] .placement-category-grid label.category .category-copy .category-hint,
      html.dark .placement-category-grid label.category .category-copy .category-hint,
      html[data-theme="dark"] .eli-test-step-card p,
      html.dark .eli-test-step-card p {
        color: rgba(241, 236, 255, 0.78) !important;
      }
      html[data-theme="dark"] .placement-category-grid label.category,
      html.dark .placement-category-grid label.category,
      html[data-theme="dark"] .eli-test-step-card,
      html.dark .eli-test-step-card {
        background: linear-gradient(160deg, #1d0c3a 0%, #140728 100%) !important;
        border-color: rgba(250, 204, 21, 0.18) !important;
        box-shadow: 0 18px 40px rgba(0, 0, 0, 0.38) !important;
      }
      html[data-theme="dark"] .eli-test-step-card:hover,
      html.dark .eli-test-step-card:hover {
        border-color: rgba(250, 204, 21, 0.55) !important;
      }
      html[data-theme="dark"] .placement-category-grid label.category .category-copy small,
      html.dark .placement-category-grid label.category .category-copy small {
        color: #facc15 !important;
      }
      html[data-theme="dark"] .eli-test-step-card .step-num,
      html.dark .eli-test-step-card .step-num {
        color: rgba(250, 204, 21, 0.18) !important;
      }

      @media (max-width: 1024px) {
        .placement-category-grid { grid-template-columns: 1fr !important; }
        .eli-test-steps-grid { grid-template-columns: repeat(2, minmax(0, 1fr)) !important; }
      }
      @media (max-width: 600px) {
        .eli-test-steps-grid { grid-template-columns: 1fr !important; }
        .placement-choice-wrap, .eli-test-steps-section { padding-inline: 18px !important; }
      }
    </style>
    <section class="hero page-intro placement-hero">
      <div class="eli-test-hero-orb orb-1" aria-hidden="true"></div>
      <div class="eli-test-hero-orb orb-2" aria-hidden="true"></div>
      <span class="eli-test-hero-pill">✦ ELI INSTITUTE · ENGLISH LEVEL ASSESSMENT</span>
      <h1>Discover Your Exact English Level</h1>
      <p>Start at the right level from day one. Pick your age group and find out where you stand in minutes.</p>
      <div class="eli-test-hero-badges">
        <span>📖 Reading, Grammar &amp; Vocabulary</span>
        <span>🎧 Audio Listening Check</span>
        
        
      </div>
    </section>

    <section class="card placement-registration placement-choice-wrap">
      <div class="eli-section-heading">
        <span class="eli-eyebrow">✦ STEP 1 · SELECT YOUR AGE GROUP</span>
        <h2>Who Is Taking the Placement Test?</h2>
        <p>Click your age category card below, then press <strong>Start My Placement Test</strong> to begin right away.</p>
      </div>
      <form method="post" action="{{ url_for('start_test') }}">
        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
        <div class="grid placement-category-grid">
          <label class="category category-kids">
            <input type="radio" name="category" value="kids" {% if selected_category == 'kids' %}checked{% endif %} required>
            <span class="category-photo"><img src="{{ url_for('static', filename='test-kids.jpg') }}" alt="Illustration for kids learning"><span class="category-age-badge">{{ dyn_cats['kids'].age }}</span></span>
            <span class="category-copy">
              <strong>Kids Placement Test</strong>
              <small>Young Learners · Levels A0–C1</small>
              <span class="category-hint">Engaging picture-friendly vocabulary, short stories, listening &amp; speaking.</span>
            </span>
            <span class="category-check">✓</span>
          </label>
          <label class="category category-teens">
            <input type="radio" name="category" value="teens" {% if selected_category == 'teens' %}checked{% endif %} required>
            <span class="category-photo"><img src="{{ url_for('static', filename='test-teens.jpg') }}" alt="Learning skills for teens"><span class="category-age-badge">{{ dyn_cats['teens'].age }}</span></span>
            <span class="category-copy">
              <strong>Teens Placement Test</strong>
              <small>Middle School · Levels A0–C1</small>
              <span class="category-hint">School &amp; real-life English grammar, reading comprehension, audio &amp; speaking.</span>
            </span>
            <span class="category-check">✓</span>
          </label>
          <label class="category category-adults">
            <input type="radio" name="category" value="adults" {% if selected_category == 'adults' %}checked{% endif %} required>
            <span class="category-photo"><img src="{{ url_for('static', filename='test-adults.jpg') }}" alt="Adult English learner"><span class="category-age-badge">{{ dyn_cats['adults'].age }}</span></span>
            <span class="category-copy">
              <strong>Adults Placement Test</strong>
              <small>High School, University &amp; Adults · Levels A0–C1</small>
              <span class="category-hint">Practical communication, academic &amp; workplace English, listening &amp; speaking.</span>
            </span>
            <span class="category-check">✓</span>
          </label>
        </div>
        <button class="btn btn-yellow full placement-start-btn" type="submit">Start My Placement Test →</button>
      </form>
    </section>

    <section class="eli-test-steps-section" aria-label="How the placement test works">
      <div class="eli-section-heading" style="margin-bottom:16px">
        <span class="eli-eyebrow">✦ HOW IT WORKS</span>
        <h2>4 Simple Steps to Your English Course</h2>
        <p>Our placement test evaluates your real skills in about 10–15 minutes and recommends the exact course for your level.</p>
      </div>
      <div class="eli-test-steps-grid">
        <article class="eli-test-step-card">
          <span class="step-num">01</span>
          <div class="step-icon"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg></div>
          <h3>Reading &amp; Grammar</h3>
          <p>Answer multiple-choice questions covering essential vocabulary, grammar structures, and short reading passages.</p>
        </article>
        <article class="eli-test-step-card">
          <span class="step-num">02</span>
          <div class="step-icon"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"/></svg></div>
          <h3>Listening Comprehension</h3>
          <p>Listen to short audio recordings at your own pace and select the correct answer for each clip.</p>
        </article>
        <article class="eli-test-step-card">
          <span class="step-num">03</span>
          <div class="step-icon"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/></svg></div>
          <h3>Speaking Check</h3>
          <p>Use your microphone (or type your response) on the final question to complete your communication check.</p>
        </article>
        <article class="eli-test-step-card">
          <span class="step-num">04</span>
          <div class="step-icon"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg></div>
          <h3>Instant Level &amp; Schedules</h3>
          <p>Get your recommended ELI level (A0–C1) immediately and browse matching Online, Live, or In-Class schedules.</p>
        </article>
      </div>
    </section>

    <style>
    .placement-hero{position:relative;isolation:isolate;overflow:hidden;margin-bottom:28px;padding:clamp(38px,5vw,64px) clamp(22px,4vw,52px)!important;background:linear-gradient(125deg,#240d47 0%,#47257A 56%,#673ab7 100%);border-radius:28px;box-shadow:0 22px 54px rgba(40,16,79,.22)}
    .eli-test-hero-orb{position:absolute;border-radius:50%;filter:blur(52px);opacity:.36;pointer-events:none;z-index:-1;animation:eliTestOrb 9s ease-in-out infinite alternate}
    .eli-test-hero-orb.orb-1{width:260px;height:260px;top:-70px;left:-50px;background:radial-gradient(circle,#b388ff,transparent 70%)}
    .eli-test-hero-orb.orb-2{width:320px;height:320px;bottom:-100px;right:-50px;background:radial-gradient(circle,#9c64f7,#f20b59,transparent 70%);animation-delay:-4s}
    @keyframes eliTestOrb{0%{transform:translate3d(0,0,0) scale(1)}100%{transform:translate3d(24px,18px,0) scale(1.12)}}
    .eli-test-hero-pill{display:inline-flex;align-items:center;gap:8px;padding:7px 16px;border-radius:999px;background:rgba(255,255,255,.14);border:1px solid rgba(255,222,0,.45);color:#ffde00;font-size:11px;font-weight:900;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:16px;backdrop-filter:blur(8px)}
    .placement-hero h1{margin:0 0 14px;font-size:clamp(32px,4.5vw,54px);line-height:1.1}
    .placement-hero p{margin:0 auto 24px;max-width:680px;font-size:clamp(16px,1.3vw,19px);color:rgba(255,255,255,.92)}
    .eli-test-hero-badges{display:flex;justify-content:center;gap:10px;flex-wrap:wrap}
    .eli-test-hero-badges span{padding:8px 15px;border-radius:999px;background:rgba(255,255,255,.11);border:1px solid rgba(255,255,255,.22);color:#fff;font-size:12.5px;font-weight:750;backdrop-filter:blur(6px)}

    .placement-choice-wrap{max-width:1200px;margin:25px auto;text-align:center;padding:clamp(26px,4vw,44px);border-radius:26px;border:1px solid #e6daf5;background:linear-gradient(145deg,#ffffff 0%,#faf6ff 100%);box-shadow:0 16px 42px rgba(48,16,91,.08)}
    .placement-category-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;margin-top:28px}
    .placement-category-grid .category{position:relative;overflow:hidden;min-width:0;min-height:0;padding:0;display:flex;flex-direction:column;align-items:stretch;justify-content:flex-start;gap:0;border:2px solid #e7dbf5;border-radius:24px;background:#fff;cursor:pointer;text-align:left;box-shadow:0 10px 28px rgba(43,20,65,.07);transition:transform .28s cubic-bezier(.22,1,.36,1),box-shadow .28s ease,border-color .25s ease}
    .placement-category-grid .category:hover{transform:translateY(-8px);box-shadow:0 22px 42px rgba(43,20,65,.15);border-color:#8d5cd1}
    .placement-category-grid .category input{position:absolute;opacity:0;pointer-events:none}
    .placement-category-grid .category:focus-within{outline:3px solid #d9c3f2;outline-offset:3px}
    .placement-category-grid .category:has(input:checked){border-color:#4d2a87;box-shadow:0 18px 38px rgba(77,42,135,.24),0 0 0 3px rgba(77,42,135,.15);transform:translateY(-5px)}
    .category-photo{position:relative;display:block;height:205px;overflow:hidden;background:#f2ebf8}
    .category-photo img{display:block;width:100%;height:100%;object-fit:cover;object-position:center;transition:transform .55s cubic-bezier(.22,1,.36,1)}
    .category:hover .category-photo img{transform:scale(1.06)}
    .category-age-badge{position:absolute;bottom:12px;left:12px;padding:6px 12px;border-radius:999px;background:rgba(40,16,79,.88);color:#fff;font-size:11.5px;font-weight:850;backdrop-filter:blur(6px)}
    .category-copy{display:flex;flex-direction:column;gap:6px;padding:22px 22px 24px}
    .category-copy strong{font-family:Georgia,serif;font-size:24px;line-height:1.2;color:#28104f}
    .category-copy small{font-size:13.5px;font-weight:800;color:#6c3fb3}
    .category-hint{font-size:13.5px;color:#6e637a;margin-top:4px;line-height:1.55}
    .category-check{position:absolute;top:14px;right:14px;width:34px;height:34px;display:grid;place-items:center;border-radius:50%;background:var(--yellow);color:#28104f;font-weight:900;font-size:16px;opacity:0;transform:scale(.75);transition:.22s;box-shadow:0 6px 16px rgba(0,0,0,.22)}
    .category:has(input:checked) .category-check{opacity:1;transform:scale(1)}
    .placement-start-btn{max-width:400px;margin:32px auto 0;padding:16px 28px;font-size:16px;border-radius:15px}

    /* 4-Step Guide Section */
    .eli-test-steps-section{max-width:1200px;margin:34px auto 16px;padding:clamp(26px,4vw,42px);border-radius:26px;background:linear-gradient(135deg,#ffffff 0%,#faf6ff 100%);border:1px solid #e6daf5;box-shadow:0 14px 38px rgba(55,24,90,.07)}
    .eli-test-steps-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px;margin-top:20px}
    .eli-test-step-card{position:relative;padding:24px 20px;border-radius:20px;background:#fff;border:1px solid #e8ddf5;box-shadow:0 8px 24px rgba(48,16,91,.05);display:flex;flex-direction:column;gap:8px}
    .eli-test-step-card .step-num{position:absolute;top:16px;right:18px;font-size:12px;font-weight:900;letter-spacing:1px;color:#9d7bc9;background:#f4ecfc;padding:4px 9px;border-radius:999px}
    .eli-test-step-card .step-icon{width:46px;height:46px;border-radius:14px;display:grid;place-items:center;background:#f2eafa;font-size:22px;margin-bottom:4px}
    .eli-test-step-card h3{margin:0;color:#28104f;font-size:18px}
    .eli-test-step-card p{margin:0;color:var(--muted);font-size:13.5px;line-height:1.6}

    @media(max-width:920px){.eli-test-steps-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
    @media(max-width:760px){.placement-category-grid{gap:16px}.category-photo{height:165px}.category-copy{padding:16px}.category-copy strong{font-size:21px}}
    @media(max-width:560px){.placement-category-grid,.eli-test-steps-grid{grid-template-columns:1fr}.placement-start-btn{max-width:none}}
    @media(prefers-reduced-motion:reduce){.placement-category-grid .category,.category-photo img,.category-check{transition:none}}
    </style>
    """, selected_category=selected_category, csrf_token_value=get_csrf_token(), student_name=(get_student_display_name() or "Student"), student_logged_in=bool(session.get("student_account_id")), dyn_cats=get_all_categories())
    return page("Choose Test Category", content)


@app.route("/register", methods=["GET"])
def register_student():
    return redirect(url_for("placement_test_page", category=request.args.get("category", "")))


@app.route("/about")
def about_eli():
    site_cfg = get_site_pages_settings()
    content = render_template_string("""
    <style>
      .about-hero-pro {
        position: relative;
        overflow: hidden;
        padding: 44px 36px;
        border-radius: 26px;
        background: linear-gradient(135deg, var(--purple, #28104f) 0%, #3d1975 60%, #4e2294 100%);
        color: #ffffff;
        box-shadow: 0 20px 45px rgba(40, 16, 79, 0.22);
        border: 1.5px solid rgba(255, 222, 0, 0.35);
      }
      .about-hero-pro::after {
        content: "";
        position: absolute;
        width: 300px;
        height: 300px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(255, 222, 0, 0.18) 0%, transparent 70%);
        top: -80px;
        inset-inline-end: -60px;
        pointer-events: none;
      }
      .about-hero-pro .kicker {
        display: inline-block;
        background: rgba(255, 222, 0, 0.16);
        color: var(--yellow, #ffde00);
        border: 1px solid rgba(255, 222, 0, 0.45);
        padding: 6px 14px;
        border-radius: 999px;
        font-weight: 800;
        font-size: 0.82rem;
        margin-bottom: 14px;
      }
      .about-hero-pro h1 {
        color: #ffffff;
        font-size: clamp(1.9rem, 3.2vw, 2.65rem);
        margin-bottom: 12px;
      }
      .about-hero-pro p {
        color: #efe8fb;
        max-width: 720px;
        font-size: 1.05rem;
        line-height: 1.7;
      }
      .about-highlights {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 14px;
        margin: -18px 18px 22px;
        position: relative;
        z-index: 2;
      }
      .about-highlight-pill {
        background: #ffffff;
        border: 1.5px solid #e4d8f8;
        border-radius: 18px;
        padding: 16px 14px;
        text-align: center;
        box-shadow: 0 10px 26px rgba(40, 16, 79, 0.08);
      }
      .about-highlight-pill strong {
        display: block;
        color: var(--purple, #28104f);
        font-size: 1.02rem;
        font-weight: 900;
      }
      .about-highlight-pill span {
        display: block;
        color: #5b4d73;
        font-size: 0.84rem;
        margin-top: 3px;
      }
      .about-journey-card {
        border-radius: 24px;
        padding: 32px;
        border: 1.5px solid #e6dcf7;
        box-shadow: 0 12px 32px rgba(40, 16, 79, 0.06);
      }
      .about-journey-split {
        display: grid;
        grid-template-columns: 1.15fr 0.85fr;
        gap: 28px;
        align-items: center;
        margin-bottom: 22px;
      }
      .about-journey-split h2 {
        color: var(--purple, #28104f);
        font-size: clamp(1.55rem, 2.5vw, 2.1rem);
        margin-bottom: 12px;
      }
      .about-journey-split p {
        font-size: 1.02rem;
        line-height: 1.72;
        color: #4a3d61;
      }
      .about-art-frame {
        background: #faf7ff;
        border: 2px solid #e5d8fa;
        border-radius: 22px;
        padding: 14px;
        box-shadow: 0 12px 28px rgba(40, 16, 79, 0.08);
      }
      .about-art-frame img {
        width: 100%;
        height: auto;
        border-radius: 14px;
        display: block;
      }
      .about-skills-4 {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 16px;
        margin-top: 18px;
      }
      .about-skill-box {
        background: #fcfaff;
        border: 1.5px solid #e4d8f8;
        border-radius: 20px;
        padding: 22px 18px;
        transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
      }
      .about-skill-box:hover {
        transform: translateY(-4px);
        border-color: var(--purple, #28104f);
        box-shadow: 0 14px 28px rgba(40, 16, 79, 0.1);
      }
      .about-skill-box .info-icon {
        width: 48px;
        height: 48px;
        border-radius: 14px;
        background: #f2eaff;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.4rem;
        margin-bottom: 12px;
      }
      .about-skill-box h3 {
        color: var(--purple, #28104f);
        margin-bottom: 6px;
        font-size: 1.15rem;
      }
      .about-skill-box p {
        font-size: 0.93rem;
        line-height: 1.6;
        color: #4f4266;
        margin: 0;
      }
      .about-tracks-row {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 16px;
        margin-top: 22px;
      }
      .about-track-pill {
        background: linear-gradient(180deg, #faf7ff 0%, #ffffff 100%);
        border: 1.5px solid #e4d8f8;
        border-radius: 18px;
        padding: 18px 20px;
      }
      .about-track-pill h4 {
        color: var(--purple, #28104f);
        margin: 0 0 6px;
        font-size: 1.05rem;
      }
      .about-track-pill .lvl-badge {
        display: inline-block;
        direction: ltr;
        unicode-bidi: isolate;
        background: #fff8cc;
        color: #28104f;
        border: 1px solid #ffe45e;
        font-weight: 800;
        font-size: 0.8rem;
        padding: 3px 10px;
        border-radius: 999px;
        margin-bottom: 8px;
      }
      .about-cta-pro {
        background: linear-gradient(135deg, var(--purple, #28104f) 0%, #3d1975 100%);
        color: #ffffff;
        border-radius: 24px;
        padding: 34px 36px;
        border: 2px solid var(--yellow, #ffde00);
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
        box-shadow: 0 18px 40px rgba(40, 16, 79, 0.18);
      }
      .about-cta-pro h2 {
        color: var(--yellow, #ffde00);
        margin-bottom: 8px;
        font-size: clamp(1.5rem, 2.4vw, 2rem);
      }
      .about-cta-pro p {
        color: #efe8fb;
        max-width: 620px;
        margin: 0;
        line-height: 1.65;
      }
      @media (max-width: 960px) {
        .about-journey-split { grid-template-columns: 1fr; }
        .about-skills-4, .about-highlights { grid-template-columns: repeat(2, 1fr); }
        .about-tracks-row { grid-template-columns: 1fr; }
      }
      @media (max-width: 560px) {
        .about-skills-4, .about-highlights { grid-template-columns: 1fr; }
        .about-hero-pro, .about-cta-pro { padding: 26px 20px; }
      }
    </style>

    <section class="hero page-intro about-hero-pro">
      <div class="kicker">{{ site_cfg.about_kicker }}</div>
      <h1>{{ site_cfg.about_title }}</h1>
      <p>{{ site_cfg.about_subtitle }}</p>
      <div class="actions" style="margin-top:20px">
        <a class="btn btn-yellow" href="{{ url_for('placement_test_page') }}">Start the Test →</a>
        <a class="btn" style="background:rgba(255,255,255,0.14);color:#fff;border:1.5px solid rgba(255,255,255,0.35)" href="/courses">All Courses</a>
        {% if admin_logged_in %}
          <a class="btn btn-yellow" href="{{ url_for('admin_site_content') }}">✏️ Edit About Page in Admin →</a>
<a class="btn btn-yellow" href="/admin/chatbot">Chatbot Manager</a>
        {% endif %}
      </div>
    </section>

    {% if site_cfg.show_about_highlights is not defined or site_cfg.show_about_highlights %}
    <div class="about-highlights">
      <div class="about-highlight-pill"><strong>CEFR A0–C2</strong><span>Structured Level Progression</span></div>
      <div class="about-highlight-pill"><strong>3 Study Formats</strong><span>In-Class • Live Online • Online</span></div>
      <div class="about-highlight-pill"><strong>Kids, Teens &amp; Adults</strong><span>Age-Tailored Programs</span></div>
      <div class="about-highlight-pill"><strong>Official Certificates</strong><span>RC-Registered &amp; Verifiable</span></div>
    </div>
    {% endif %}

    <section class="card about-journey-card">
      <div class="about-journey-split">
        <div>
          <h2>{{ site_cfg.about_section_title }}</h2>
          <p>{{ site_cfg.about_section_text }}</p>
          <p class="muted" style="margin-top:12px">These are key areas of English learning; the online placement test itself may not assess every skill.</p>
        </div>
        {% if site_cfg.show_about_image is not defined or site_cfg.show_about_image %}
        <div class="about-art-frame">
          <img class="feature-image" src="{{ url_for('static', filename=site_cfg.about_image or 'eli-skills.png') }}" alt="ELI Institute English learning skills illustration" onerror="this.style.display='none'">
        </div>
        {% endif %}
      </div>

      {% if site_cfg.show_about_skills is not defined or site_cfg.show_about_skills %}
      <div class="about-skills-4">
        <article class="info-card about-skill-box"><div class="info-icon">📖</div><h3>{{ site_cfg.about_skill_1_title or 'Reading' }}</h3><p>{{ site_cfg.about_skill_1_desc or 'Understand texts, identify main ideas, and grow useful vocabulary.' }}</p></article>
        <article class="info-card about-skill-box"><div class="info-icon">✍️</div><h3>{{ site_cfg.about_skill_2_title or 'Writing' }}</h3><p>{{ site_cfg.about_skill_2_desc or 'Express information and ideas clearly in written English.' }}</p></article>
        <article class="info-card about-skill-box"><div class="info-icon">🎧</div><h3>{{ site_cfg.about_skill_3_title or 'Listening' }}</h3><p>{{ site_cfg.about_skill_3_desc or 'Practise understanding spoken English in different situations.' }}</p></article>
        <article class="info-card about-skill-box"><div class="info-icon">💬</div><h3>{{ site_cfg.about_skill_4_title or 'Speaking' }}</h3><p>{{ site_cfg.about_skill_4_desc or 'Build confidence communicating ideas and joining conversations.' }}</p></article>
      </div>
      {% endif %}

      {% if site_cfg.show_about_tracks is not defined or site_cfg.show_about_tracks %}
      <div class="about-tracks-row">
        <div class="about-track-pill">
          <h4>🧸 Kids Program</h4>
          <span class="lvl-badge">{{ site_cfg.about_kids_levels or 'A0 (Kids Starter) → C1 (Kids 5)' }}</span>
          <p class="muted" style="margin:0">{{ site_cfg.about_kids_desc or 'Interactive foundations building natural pronunciation and confidence early.' }}</p>
        </div>
        <div class="about-track-pill">
          <h4>🎒 Teens Program</h4>
          <span class="lvl-badge">{{ site_cfg.about_teens_levels or 'A0 (T1.1) → C1 (T4)' }}</span>
          <p class="muted" style="margin:0">{{ site_cfg.about_teens_desc or 'Structured speaking, listening, and grammar supporting school excellence.' }}</p>
        </div>
        <div class="about-track-pill">
          <h4>💼 Adults Program</h4>
          <span class="lvl-badge">{{ site_cfg.about_adults_levels or 'PreA1 (A0) → C2' }}</span>
          <p class="muted" style="margin:0">{{ site_cfg.about_adults_desc or 'General and intensive courses for university, career growth, and communication.' }}</p>
        </div>
      </div>
      {% endif %}
    </section>

    {% if site_cfg.show_about_cta is not defined or site_cfg.show_about_cta %}
    <section class="card about-cta-pro">
      <div>
        <h2>{{ site_cfg.about_cta_title or 'Find your starting point' }}</h2>
        <p>{{ site_cfg.about_cta_text or 'Take the placement test to receive a preliminary recommendation based on your selected age group and answers. Your result guides you to the right ELI starting level.' }}</p>
      </div>
      <div class="actions">
        <a class="btn btn-yellow" href="{{ url_for('placement_test_page') }}">Start the Test →</a>
        <a class="btn" style="background:rgba(255,255,255,0.14);color:#fff;border:1.5px solid rgba(255,255,255,0.4)" href="{{ url_for('contact') }}">Contact ELI</a>
      </div>
    </section>
    {% endif %}
    """, site_cfg=site_cfg, admin_logged_in=bool(session.get("admin_logged_in")))
    return page("About ELI", content)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    cfg = get_contact_settings()
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()[:120]
        phone = request.form.get("phone", "").strip()[:40]
        email = request.form.get("email", "").strip()[:160]
        program = request.form.get("program", "Adults").strip()[:60]
        study_format = request.form.get("study_format", "In-Class").strip()[:60]
        message = request.form.get("message", "").strip()[:2000]
        if not full_name or not phone or not message:
            flash("Please enter your full name, phone number, and message.", "error")
        else:
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with get_db() as conn:
                cur = conn.execute(
                    """INSERT INTO contact_inquiries
                       (full_name, phone, email, program, study_format, message, status, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, 'new', ?)""",
                    (full_name, phone, email, program, study_format, message, now_str),
                )
                inq_id = cur.lastrowid
                conn.execute(
                    """INSERT INTO admin_notifications
                       (message, student_name, course_type, course_name, source_table, record_id, is_read, created_at)
                       VALUES (?, ?, ?, ?, 'contact_inquiry', ?, 0, ?)""",
                    (
                        f"📩 Contact Inquiry from {full_name} ({phone}{(' · ' + email) if email else ''}) — [{program} · {study_format}]: {message[:110]}",
                        full_name,
                        study_format.lower(),
                        f"Contact Inquiry ({program})",
                        inq_id,
                        now_str,
                    ),
                )
                conn.commit()
            flash(f"Thank you, {full_name.split()[0]}!||Your inquiry has been sent directly to ELI Administration. We will contact you shortly.", "success")
            return redirect(url_for("contact") + "#contact-inquiry-card")

    with get_db() as conn:
        faqs = [dict(r) for r in conn.execute("SELECT * FROM contact_faqs WHERE active=1 ORDER BY position ASC, id ASC").fetchall()]

    content = render_template_string("""
    <section class="hero page-intro eli-contact-hero">
      <div class="eli-contact-hero-inner">
        <span class="eli-eyebrow">{{ cfg.hero_badge }}</span>
        <h1>{{ cfg.hero_title }}</h1>
        <p>{{ cfg.hero_subtitle }}</p>
        {% if admin_logged_in %}
        <div class="eli-contact-hero-actions">
          <a class="btn btn-yellow" href="{{ url_for('admin_contact_settings') }}">Manage Contact Us Page →</a>
        </div>
        {% endif %}
      </div>
    </section>

    <!-- Main UX Contact Card -->
    <section class="eli-cx-shell" id="contact-inquiry-card">
      <div class="eli-cx-card">
        <!-- Left: Direct Contact Info -->
        <aside class="eli-cx-sidebar">
          <div class="eli-cx-side-top">
            <div class="eli-cx-status">
              <span class="eli-cx-dot"></span>
              <span>ELI Institute · Biskra</span>
            </div>
            <h2>Get in Touch</h2>
            <p class="eli-cx-lead">Have a question about levels, schedules, or registration? Our team is here to help.</p>
          </div>

          <div class="eli-cx-channels">
            <a class="eli-cx-channel" href="{{ cfg.maps_url or 'https://www.google.com/maps/search/?api=1&query=Elibiskra' }}" target="_blank" rel="noopener noreferrer">
              <span class="eli-cx-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
              </span>
              <span class="eli-cx-ch-body">
                <strong>Campus Location</strong>
                <span>{% if cfg.address_line1 %}{{ cfg.address_line1 }}{% endif %}{% if cfg.address_line2 %}, {{ cfg.address_line2 }}{% endif %} · {{ cfg.city_country }}</span>
                <em class="eli-cx-action">Open in Google Maps ↗</em>
              </span>
            </a>

            <div class="eli-cx-channel">
              <span class="eli-cx-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
              </span>
              <span class="eli-cx-ch-body">
                <strong>Phone &amp; Email</strong>
                <div class="eli-cx-links">
                  {% if cfg.phone1 %}<a href="tel:{{ cfg.phone1|replace(' ', '') }}">{{ cfg.phone1 }}</a>{% endif %}
                  {% if cfg.phone2 %}<a href="tel:{{ cfg.phone2|replace(' ', '') }}">{{ cfg.phone2 }}</a>{% endif %}
                  {% if cfg.contact_email %}<a class="eli-cx-mail" href="mailto:{{ cfg.contact_email }}">{{ cfg.contact_email }}</a>{% endif %}
                </div>
              </span>
            </div>

            <div class="eli-cx-channel">
              <span class="eli-cx-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
              </span>
              <span class="eli-cx-ch-body">
                <strong>Reception Hours</strong>
                <span>{{ cfg.hours_days }} · {{ cfg.hours_time }}</span>
                {% if cfg.hours_note %}<em class="eli-cx-note">{{ cfg.hours_note }}</em>{% endif %}
              </span>
            </div>
          </div>

          <div class="eli-cx-socials">
            <a href="{{ cfg.instagram_url or 'https://www.instagram.com/elibiskra/' }}" target="_blank" rel="noopener noreferrer" aria-label="Instagram">
              <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="2" width="20" height="20" rx="5" ry="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><line x1="17.5" y1="6.5" x2="17.51" y2="6.5"/></svg>
              <span>Instagram</span>
            </a>
            <a href="{{ cfg.facebook_url or 'https://www.facebook.com/elibiskra' }}" target="_blank" rel="noopener noreferrer" aria-label="Facebook">
              <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg>
              <span>Facebook</span>
            </a>
          </div>
        </aside>

        <!-- Right: Clean Inquiry Form -->
        <div class="eli-cx-form-panel">
          <div class="eli-cx-form-head">
            <span class="eli-cx-kicker">SEND AN INQUIRY</span>
            <h2>Write Us a Message</h2>
            <p>Fill in your details below and we will get back to you shortly.</p>
          </div>

          <form id="eli-quick-contact-form" method="post" action="{{ url_for('contact') }}">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">

            <div class="eli-cx-grid-2">
              <div class="eli-cx-field">
                <label for="contact-name">Full Name <span>*</span></label>
                <input id="contact-name" name="full_name" type="text" maxlength="120" required placeholder="e.g. Aya Rahman">
              </div>
              <div class="eli-cx-field">
                <label for="contact-phone">Phone Number <span>*</span></label>
                <input id="contact-phone" name="phone" type="tel" maxlength="40" required placeholder="06 XX XX XX XX">
              </div>
            </div>

            <div class="eli-cx-grid-2">
              <div class="eli-cx-field">
                <label for="contact-email">Email <small>(optional)</small></label>
                <input id="contact-email" name="email" type="email" maxlength="160" placeholder="name@example.com">
              </div>
              <div class="eli-cx-field">
                <label for="contact-program">Program</label>
                <select id="contact-program" name="program">
                  {% for ck, cv in all_cats.items() %}
                  <option value="{{ cv.name }}">{{ cv.name }} ({{ cv.age }})</option>
                  {% endfor %}
                  <option value="Placement">Placement Test</option>
                </select>
              </div>
            </div>

            <div class="eli-cx-field">
              <label for="contact-format">Preferred Study Format</label>
              <select id="contact-format" name="study_format">
                <option value="In-Class">In-Class at ELI Biskra</option>
                <option value="Online">Self-Paced Online Course</option>
                <option value="Live">Live Interactive Online Class</option>
              </select>
            </div>

            <div class="eli-cx-field">
              <label for="contact-message">Message <span>*</span></label>
              <textarea id="contact-message" name="message" rows="4" maxlength="2000" required placeholder="Ask about schedules, fees, levels, or group vs. individual classes..."></textarea>
            </div>

            <button type="submit" class="eli-cx-submit">
              <span>Send Message</span>
              <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>
            </button>
          </form>
        </div>
      </div>
    </section>

    {% if faqs %}
    <section class="eli-cx-faq">
      <div class="eli-cx-faq-head">
        <span class="eli-cx-kicker">FAQ</span>
        <h2>Frequently Asked Questions</h2>
      </div>
      <div class="eli-cx-faq-list">
        {% for f in faqs %}
        <details class="eli-cx-faq-item">
          <summary>
            <span>{{ f.question }}</span>
            <span class="eli-cx-plus" aria-hidden="true"></span>
          </summary>
          <p>{{ f.answer }}</p>
        </details>
        {% endfor %}
      </div>
    </section>
    {% endif %}

    <style>
      .eli-contact-hero {
        background:
          linear-gradient(125deg, rgba(35, 14, 67, 0.93), rgba(78, 39, 127, 0.86) 58%, rgba(113, 77, 158, 0.78)),
          url("{{ url_for('static', filename='big-ben.jpg') }}") center 45% / cover;
      }
      .eli-contact-hero-inner { max-width: 720px; margin: 0 auto; text-align: center; }
      .eli-contact-hero-actions { margin-top: 12px; display: flex; justify-content: center; }

      /* Main UX Contact Container */
      .eli-cx-shell {
        max-width: 1080px;
        margin: 28px auto 52px;
        padding: 0 12px;
      }
      .eli-cx-card {
        display: grid;
        grid-template-columns: minmax(310px, 0.88fr) minmax(0, 1.18fr);
        border-radius: 26px;
        overflow: hidden;
        background: #ffffff;
        border: 1px solid rgba(109, 40, 217, 0.12);
        box-shadow: 0 24px 60px rgba(46, 16, 101, 0.09);
      }

      /* Left Sidebar: Luxury Royal Purple */
      .eli-cx-sidebar {
        position: relative;
        background: linear-gradient(160deg, #24084a 0%, #3f147c 58%, #541fa1 100%);
        color: #ffffff;
        padding: 40px 34px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        gap: 28px;
      }
      .eli-cx-status {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 5px 12px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.10);
        border: 1px solid rgba(250, 204, 21, 0.35);
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 0.7px;
        color: #facc15;
        margin-bottom: 14px;
      }
      .eli-cx-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #4ade80;
        box-shadow: 0 0 0 3px rgba(74, 222, 128, 0.25);
      }
      .eli-cx-side-top h2 {
        margin: 0 0 8px;
        font-size: 28px;
        font-weight: 900;
        letter-spacing: -0.02em;
        color: #ffffff;
      }
      .eli-cx-lead {
        margin: 0;
        font-size: 14px;
        line-height: 1.65;
        color: rgba(243, 236, 255, 0.82);
      }

      .eli-cx-channels {
        display: flex;
        flex-direction: column;
        gap: 14px;
      }
      .eli-cx-channel {
        display: flex;
        align-items: flex-start;
        gap: 14px;
        padding: 14px;
        border-radius: 16px;
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.10);
        color: inherit;
        text-decoration: none;
        transition: background 0.22s ease, border-color 0.22s ease, transform 0.22s ease;
      }
      a.eli-cx-channel:hover {
        background: rgba(255, 255, 255, 0.11);
        border-color: rgba(250, 204, 21, 0.45);
        transform: translateY(-2px);
      }
      .eli-cx-icon {
        width: 38px;
        height: 38px;
        border-radius: 11px;
        background: rgba(250, 204, 21, 0.14);
        border: 1px solid rgba(250, 204, 21, 0.38);
        color: #facc15;
        display: grid;
        place-items: center;
        flex-shrink: 0;
      }
      .eli-cx-ch-body {
        display: flex;
        flex-direction: column;
        gap: 3px;
        font-size: 13.5px;
        line-height: 1.55;
        color: rgba(255, 255, 255, 0.88);
      }
      .eli-cx-ch-body strong {
        font-size: 12.5px;
        font-weight: 850;
        letter-spacing: 0.3px;
        color: #facc15;
      }
      .eli-cx-action {
        font-style: normal;
        font-size: 12.5px;
        font-weight: 800;
        color: #fde047;
        margin-top: 2px;
      }
      .eli-cx-note {
        font-style: normal;
        font-size: 12px;
        color: rgba(243, 236, 255, 0.72);
      }
      .eli-cx-links {
        display: flex;
        flex-direction: column;
        gap: 2px;
      }
      .eli-cx-links a {
        color: #ffffff;
        font-weight: 800;
        font-size: 14.5px;
        text-decoration: none;
      }
      .eli-cx-links a.eli-cx-mail {
        font-size: 13px;
        font-weight: 500;
        color: rgba(243, 236, 255, 0.84);
      }
      .eli-cx-links a:hover { color: #facc15; text-decoration: underline; }

      .eli-cx-socials {
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
        padding-top: 16px;
        border-top: 1px solid rgba(255, 255, 255, 0.12);
      }
      .eli-cx-socials a {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 8px 15px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.10);
        border: 1px solid rgba(255, 255, 255, 0.18);
        color: #ffffff;
        font-size: 12.5px;
        font-weight: 750;
        text-decoration: none;
        transition: all 0.2s ease;
      }
      .eli-cx-socials a:hover {
        background: #facc15;
        color: #24084a;
        border-color: #facc15;
      }

      /* Right Form Panel */
      .eli-cx-form-panel {
        padding: 40px 42px;
      }
      .eli-cx-kicker {
        display: inline-block;
        font-size: 11px;
        font-weight: 900;
        letter-spacing: 1.5px;
        color: #6d28d9;
        margin-bottom: 6px;
      }
      .eli-cx-form-head h2 {
        margin: 0 0 6px;
        font-size: 26px;
        font-weight: 900;
        letter-spacing: -0.02em;
        color: #24084a;
      }
      .eli-cx-form-head p {
        margin: 0 0 24px;
        font-size: 14px;
        color: #64537c;
      }
      .eli-cx-grid-2 {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 16px;
      }
      .eli-cx-field {
        margin-bottom: 16px;
      }
      .eli-cx-field label {
        display: block;
        font-size: 12.8px;
        font-weight: 800;
        color: #2e1065;
        margin-bottom: 6px;
      }
      .eli-cx-field label span { color: #e11d48; }
      .eli-cx-field label small { font-weight: 500; color: #7c6b94; }
      .eli-cx-field input,
      .eli-cx-field select,
      .eli-cx-field textarea {
        width: 100%;
        padding: 12px 14px;
        border-radius: 12px;
        border: 1.5px solid rgba(109, 40, 217, 0.15);
        background: #faf8ff;
        font-size: 14px;
        color: #1f1135;
        box-sizing: border-box;
        transition: border-color 0.2s ease, box-shadow 0.2s ease, background 0.2s ease;
      }
      .eli-cx-field input:focus,
      .eli-cx-field select:focus,
      .eli-cx-field textarea:focus {
        outline: none;
        border-color: #6d28d9;
        background: #ffffff;
        box-shadow: 0 0 0 4px rgba(109, 40, 217, 0.11);
      }
      .eli-cx-submit {
        width: 100%;
        min-height: 50px;
        margin-top: 4px;
        border: 1.5px solid rgba(250, 204, 21, 0.65);
        border-radius: 14px;
        background: linear-gradient(135deg, #2e1065 0%, #5b21b6 60%, #6d28d9 100%);
        color: #facc15;
        font-size: 15px;
        font-weight: 850;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 10px;
        cursor: pointer;
        box-shadow: 0 12px 26px rgba(46, 16, 101, 0.22);
        transition: transform 0.22s ease, box-shadow 0.22s ease, filter 0.22s ease;
      }
      .eli-cx-submit:hover {
        transform: translateY(-2px);
        box-shadow: 0 16px 32px rgba(46, 16, 101, 0.34);
        filter: brightness(1.06);
      }

      /* Minimal Editorial FAQ */
      .eli-cx-faq {
        max-width: 820px;
        margin: 0 auto 56px;
        padding: 0 14px;
      }
      .eli-cx-faq-head {
        text-align: center;
        margin-bottom: 24px;
      }
      .eli-cx-faq-head h2 {
        margin: 0;
        font-size: 24px;
        font-weight: 900;
        color: #24084a;
      }
      .eli-cx-faq-list {
        border-top: 1px solid rgba(109, 40, 217, 0.14);
      }
      .eli-cx-faq-item {
        border-bottom: 1px solid rgba(109, 40, 217, 0.14);
        padding: 18px 4px;
      }
      .eli-cx-faq-item summary {
        font-weight: 800;
        font-size: 15px;
        color: #24084a;
        cursor: pointer;
        list-style: none;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
      }
      .eli-cx-faq-item summary::-webkit-details-marker { display: none; }
      .eli-cx-plus {
        position: relative;
        width: 24px;
        height: 24px;
        border-radius: 50%;
        background: rgba(109, 40, 217, 0.08);
        flex-shrink: 0;
        transition: background 0.2s ease, transform 0.25s ease;
      }
      .eli-cx-plus::before,
      .eli-cx-plus::after {
        content: "";
        position: absolute;
        top: 50%;
        left: 50%;
        width: 10px;
        height: 2px;
        background: #5b21b6;
        transform: translate(-50%, -50%);
        transition: transform 0.25s ease, opacity 0.2s ease;
      }
      .eli-cx-plus::after { transform: translate(-50%, -50%) rotate(90deg); }
      .eli-cx-faq-item[open] .eli-cx-plus { background: #facc15; }
      .eli-cx-faq-item[open] .eli-cx-plus::before { background: #24084a; }
      .eli-cx-faq-item[open] .eli-cx-plus::after { opacity: 0; }
      .eli-cx-faq-item p {
        margin: 12px 0 2px;
        font-size: 14px;
        line-height: 1.7;
        color: #5b4b73;
        padding-inline-end: 32px;
      }

      /* Dark Mode */
      html[data-theme="dark"] .eli-cx-card,
      html.dark .eli-cx-card {
        background: #180a2e;
        border-color: rgba(250, 204, 21, 0.22);
        box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
      }
      html[data-theme="dark"] .eli-cx-form-head h2,
      html.dark .eli-cx-form-head h2,
      html[data-theme="dark"] .eli-cx-field label,
      html.dark .eli-cx-field label,
      html[data-theme="dark"] .eli-cx-faq-head h2,
      html.dark .eli-cx-faq-head h2,
      html[data-theme="dark"] .eli-cx-faq-item summary,
      html.dark .eli-cx-faq-item summary {
        color: #ffffff;
      }
      html[data-theme="dark"] .eli-cx-form-head p,
      html.dark .eli-cx-form-head p,
      html[data-theme="dark"] .eli-cx-faq-item p,
      html.dark .eli-cx-faq-item p {
        color: rgba(241, 236, 255, 0.78);
      }
      html[data-theme="dark"] .eli-cx-kicker,
      html.dark .eli-cx-kicker { color: #facc15; }
      html[data-theme="dark"] .eli-cx-field input,
      html.dark .eli-cx-field input,
      html[data-theme="dark"] .eli-cx-field select,
      html.dark .eli-cx-field select,
      html[data-theme="dark"] .eli-cx-field textarea,
      html.dark .eli-cx-field textarea {
        background: rgba(12, 5, 25, 0.85);
        border-color: rgba(250, 204, 21, 0.24);
        color: #ffffff;
      }
      html[data-theme="dark"] .eli-cx-faq-list,
      html.dark .eli-cx-faq-list,
      html[data-theme="dark"] .eli-cx-faq-item,
      html.dark .eli-cx-faq-item {
        border-color: rgba(250, 204, 21, 0.18);
      }
      html[data-theme="dark"] .eli-cx-plus,
      html.dark .eli-cx-plus { background: rgba(250, 204, 21, 0.16); }
      html[data-theme="dark"] .eli-cx-plus::before,
      html.dark .eli-cx-plus::before,
      html[data-theme="dark"] .eli-cx-plus::after,
      html.dark .eli-cx-plus::after { background: #facc15; }

      @media (max-width: 880px) {
        .eli-cx-card { grid-template-columns: 1fr; }
        .eli-cx-sidebar, .eli-cx-form-panel { padding: 30px 22px; }
      }
      @media (max-width: 560px) {
        .eli-cx-grid-2 { grid-template-columns: 1fr; gap: 0; }
      }
    </style>
    """, cfg=cfg, faqs=faqs, all_cats=get_all_categories(), admin_logged_in=bool(session.get("admin_logged_in")), csrf_token_value=get_csrf_token())
    return page("Contact Us", content)

@app.route("/test-info")
def test_info():
    content = render_template_string("""
    <style>
      .tinfo-hero {
        position: relative;
        overflow: hidden;
        padding: 44px 36px;
        border-radius: 26px;
        background: linear-gradient(135deg, var(--purple, #28104f) 0%, #3d1975 60%, #4e2294 100%);
        color: #ffffff;
        box-shadow: 0 20px 45px rgba(40, 16, 79, 0.22);
        border: 1.5px solid rgba(255, 222, 0, 0.35);
      }
      .tinfo-hero::after {
        content: "";
        position: absolute;
        width: 280px;
        height: 280px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(255, 222, 0, 0.18) 0%, transparent 70%);
        top: -70px;
        inset-inline-end: -50px;
        pointer-events: none;
      }
      .tinfo-hero .kicker {
        display: inline-block;
        background: rgba(255, 222, 0, 0.16);
        color: var(--yellow, #ffde00);
        border: 1px solid rgba(255, 222, 0, 0.45);
        padding: 6px 14px;
        border-radius: 999px;
        font-weight: 800;
        font-size: 0.82rem;
        margin-bottom: 14px;
      }
      .tinfo-hero h1 {
        color: #ffffff;
        font-size: clamp(1.9rem, 3.2vw, 2.6rem);
        margin-bottom: 12px;
      }
      .tinfo-hero p {
        color: #efe8fb;
        max-width: 720px;
        font-size: 1.05rem;
        line-height: 1.7;
      }
      .tinfo-card {
        border-radius: 24px;
        padding: 32px;
        border: 1.5px solid #e6dcf7;
        box-shadow: 0 12px 32px rgba(40, 16, 79, 0.06);
      }
      .tinfo-card h2 {
        color: var(--purple, #28104f);
        font-size: clamp(1.45rem, 2.4vw, 1.95rem);
        margin-bottom: 18px;
      }
      .tinfo-steps-3 {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 18px;
      }
      .tinfo-step-box {
        background: #fcfaff;
        border: 1.5px solid #e4d8f8;
        border-radius: 20px;
        padding: 24px 20px;
        transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
      }
      .tinfo-step-box:hover {
        transform: translateY(-4px);
        border-color: var(--purple, #28104f);
        box-shadow: 0 14px 28px rgba(40, 16, 79, 0.1);
      }
      .tinfo-step-badge {
        width: 44px;
        height: 44px;
        border-radius: 14px;
        background: var(--purple, #28104f);
        color: var(--yellow, #ffde00);
        font-weight: 900;
        font-size: 1.15rem;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 14px;
      }
      .tinfo-step-box h3 {
        color: var(--purple, #28104f);
        margin-bottom: 8px;
        font-size: 1.15rem;
      }
      .tinfo-step-box p {
        color: #4f4266;
        font-size: 0.95rem;
        line-height: 1.62;
        margin: 0;
      }
      .tinfo-checklist {
        list-style: none;
        padding: 0;
        margin: 0 0 22px;
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 14px;
      }
      .tinfo-checklist li {
        background: #faf7ff;
        border: 1.5px solid #e6dcf7;
        border-radius: 16px;
        padding: 15px 18px;
        color: #36294d;
        font-size: 0.96rem;
        line-height: 1.6;
        display: flex;
        align-items: flex-start;
        gap: 10px;
      }
      .tinfo-checklist li::before {
        content: "✔";
        color: var(--purple, #28104f);
        background: var(--yellow, #ffde00);
        font-weight: 900;
        min-width: 24px;
        height: 24px;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 0.8rem;
        margin-top: 2px;
      }
      .tinfo-preview-2 {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 18px;
        margin-top: 18px;
      }
      .tinfo-cta-strip {
        background: linear-gradient(135deg, var(--purple, #28104f) 0%, #3d1975 100%);
        color: #ffffff;
        border-radius: 24px;
        padding: 32px 36px;
        border: 2px solid var(--yellow, #ffde00);
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
        box-shadow: 0 18px 40px rgba(40, 16, 79, 0.18);
      }
      .tinfo-cta-strip h2 {
        color: var(--yellow, #ffde00);
        margin-bottom: 6px;
      }
      .tinfo-cta-strip p {
        color: #efe8fb;
        margin: 0;
        max-width: 600px;
      }
      @media (max-width: 900px) {
        .tinfo-steps-3, .tinfo-checklist, .tinfo-preview-2 { grid-template-columns: 1fr; }
      }
      @media (max-width: 560px) {
        .tinfo-hero, .tinfo-card, .tinfo-cta-strip { padding: 24px 18px; }
      }
    </style>

    <section class="hero page-intro tinfo-hero">
      <div class="kicker">Know before you begin</div>
      <h1>About the Placement Test</h1>
      <p>A short online test that gives you a preliminary idea of the English level to start from.</p>
      <div class="actions" style="margin-top:20px">
        <a class="btn btn-yellow" href="{{ url_for('register_student') }}">Register and Start →</a>
        <a class="btn" style="background:rgba(255,255,255,0.14);color:#fff;border:1.5px solid rgba(255,255,255,0.35)" href="{{ url_for('about_eli') }}">About ELI Institute</a>
      </div>
    </section>

    <section class="card tinfo-card">
      <h2>What to expect</h2>
      <div class="tinfo-steps-3">
        <article class="info-card tinfo-step-box"><div class="tinfo-step-badge">1</div><h3>Register</h3><p>Enter your name, phone number, education level, and age group.</p></article>
        <article class="info-card tinfo-step-box"><div class="tinfo-step-badge">2</div><h3>Answer questions</h3><p>Answer 10 multiple-choice questions selected for Kids, Teens, or Adults.</p></article>
        <article class="info-card tinfo-step-box"><div class="tinfo-step-badge">3</div><h3>View your result</h3><p>After submitting all answers, see your score and suggested starting level.</p></article>
      </div>
    </section>

    <section class="card tinfo-card">
      <h2>Before you start</h2>
      <ul class="tinfo-checklist">
        <li>Choose the age group that applies to you.</li>
        <li>Answer every question; choose the best answer for each one.</li>
        <li>Try to complete the test independently and without looking up answers.</li>
        <li>Your result is a preliminary estimate based on this short multiple-choice test, designed to place you in the right ELI course level.</li>
      </ul>
      <a class="btn btn-yellow" href="{{ url_for('register_student') }}">Register and Start →</a>
    </section>

    <section class="card tinfo-card">
      <h2>How the test looks</h2>
      <p class="muted">The test opens after registration. It shows your selected age group, a progress bar, and one question at a time in a clear list. Choose an answer for every question and select “Submit My Answers” to see your result.</p>
      <div class="tinfo-preview-2">
        <article class="info-card tinfo-step-box"><div class="info-icon">📝</div><h3>Question page</h3><p>Questions and answer choices are displayed in a simple, mobile-friendly format.</p></article>
        <article class="info-card tinfo-step-box"><div class="info-icon">📊</div><h3>Result page</h3><p>Your score, percentage, and recommended starting level appear after submission.</p></article>
      </div>
    </section>

    <section class="card tinfo-cta-strip">
      <div>
        <h2>Find your starting point</h2>
        <p>Take the placement test to receive a preliminary recommendation based on your selected age group and answers. Your result guides you to the right ELI starting level.</p>
      </div>
      <div class="actions">
        <a class="btn btn-yellow" href="{{ url_for('register_student') }}">Start the Test →</a>
        <a class="btn" style="background:rgba(255,255,255,0.14);color:#fff;border:1.5px solid rgba(255,255,255,0.4)" href="{{ url_for('contact') }}">Contact ELI</a>
      </div>
    </section>
    """)
    return page("About the Test", content)





def _normalize_bilingual_search_query(raw_q):
    """Normalize Arabic & English search queries, strip Arabic definite article 'ال',
    unify Arabic letter forms (أ/إ/آ -> ا, ة -> ه, ى -> ي), and map common Arabic terms
    to their English database equivalents so searching in EITHER Arabic or English works seamlessly!
    """
    q = (raw_q or "").strip().lower()
    if not q:
        return [], []
    # Normalize Arabic characters
    q_norm = (
        q.replace("أ", "ا")
        .replace("إ", "ا")
        .replace("آ", "ا")
        .replace("ة", "ه")
        .replace("ى", "ي")
        .replace("ـ", "")
    )
    ar_to_en_synonyms = {
        "كبار": ["adults", "adult"],
        "بالغين": ["adults", "adult"],
        "مراهقين": ["teens", "teen"],
        "شباب": ["teens", "teen"],
        "اطفال": ["kids", "kid"],
        "صغار": ["kids", "kid"],
        "اونلاين": ["online"],
        "عن بعد": ["online"],
        "مسجل": ["online"],
        "مباشر": ["live", "google meet"],
        "بث": ["live"],
        "حضوري": ["in-class", "inclass", "biskra"],
        "معهد": ["eli", "biskra", "in-class"],
        "اختبار": ["test", "placement"],
        "امتحان": ["test", "placement"],
        "تحديد المستوى": ["test", "placement"],
        "مستوى": ["level", "a0", "a1", "a2", "b1", "b2", "c1"],
        "مواعيد": ["schedules", "schedule"],
        "جدول": ["schedules", "schedule"],
        "اوقات": ["schedules", "schedule"],
        "فوج": ["group"],
        "افواج": ["group", "schedules"],
        "مجموعه": ["group"],
        "مجموعات": ["group"],
        "اساتذه": ["teacher", "teachers"],
        "استاذ": ["teacher", "teachers"],
        "معلم": ["teacher", "teachers"],
        "فعاليات": ["events", "news"],
        "اخبار": ["news", "events"],
        "اتصل": ["contact"],
        "تواصل": ["contact"],
        "هاتف": ["contact", "06", "05"],
        "موقع": ["contact", "biskra", "maps"],
        "عنوان": ["contact", "biskra"],
        "من نحن": ["about"],
        "حول": ["about"],
        "شروط": ["terms", "privacy"],
        "خصوصيه": ["privacy", "terms"],
        "فردي": ["individual", "1-to-1", "vip"],
        "خاص": ["individual", "1-to-1", "vip"],
        "دوره": ["course"],
        "دورات": ["courses", "course"],
        "انجليزيه": ["english"],
        "انجليزي": ["english"],
    }
    raw_tokens = [t for t in re.split(r"[\s,،;._-]+", q_norm) if t]
    expanded_groups = []
    for tok in raw_tokens:
        variants = {tok}
        if tok.startswith("ال") and len(tok) > 3:
            variants.add(tok[2:])
        for v in list(variants):
            if v in ar_to_en_synonyms:
                variants.update(ar_to_en_synonyms[v])
        expanded_groups.append(variants)
    return raw_tokens, expanded_groups


def _matches_bilingual_groups(text, expanded_groups):
    if not expanded_groups:
        return True
    hay = (
        (text or "")
        .lower()
        .replace("أ", "ا")
        .replace("إ", "ا")
        .replace("آ", "ا")
        .replace("ة", "ه")
        .replace("ى", "ي")
    )
    return all(any(v in hay for v in grp) for grp in expanded_groups)


@app.route("/search")
def site_search():
    """Lightning-fast, crash-proof bilingual (English & Arabic) search across courses, schedules, categories, teachers, news, and FAQs."""
    try:
        return _render_site_search_impl()
    except Exception as _search_err:
        import traceback
        traceback.print_exc()
        q_safe = (request.args.get("q") or "").strip()
        fallback_html = render_template_string('''
        <section class="hero page-intro">
          <div class="kicker">ELI Institute · Search</div>
          <h1>Search Results{% if q %} for "{{ q }}"{% endif %}</h1>
          <form method="get" action="{{ url_for('site_search') }}" style="max-width:680px;margin:20px auto 0;display:flex;gap:10px;flex-wrap:wrap">
            <input type="search" name="q" value="{{ q }}" placeholder="Search courses, levels (A0, A1, B1...), schedules, teachers..." style="flex:1;min-width:220px;border-radius:999px;padding:14px 22px;border:0;font:inherit">
            <button class="btn btn-yellow" type="submit" style="border-radius:999px;padding:0 28px">Search</button>
          </form>
        </section>
        <section class="card" style="max-width:960px;margin:20px auto">
          <h2>Explore ELI Institute Programs</h2>
          <div class="info-grid">
            <article class="info-card"><h3>All Courses</h3><p>Adults, Teens &amp; Kids English courses (Online, In-Class &amp; Live).</p><a class="btn btn-yellow" href="{{ url_for('courses') }}">Browse Courses →</a></article>
            <article class="info-card"><h3>Class Schedules</h3><p>View available In-Class and Live group timetables.</p><a class="btn btn-purple" href="{{ url_for('schedules') }}">View Schedules →</a></article>
            <article class="info-card"><h3>Placement Test</h3><p>Discover your English level from A0 to C1.</p><a class="btn btn-purple" href="{{ url_for('placement_test_page') }}">Take Test →</a></article>
          </div>
        </section>
        ''', q=q_safe)
        return page("Search Results · ELI Institute", fallback_html)


def _render_site_search_impl():
    q = (request.args.get("q") or "").strip()
    _, expanded_groups = _normalize_bilingual_search_query(q)

    cards, courses_list, schedules_list, teachers_list, news_list, faqs_list = [], [], [], [], [], []
    with get_db() as conn:
        try:
            cards = [dict(r) for r in conn.execute("SELECT * FROM course_page_cards WHERE active=1 ORDER BY position, id").fetchall()]
        except Exception:
            cards = []
        try:
            courses_list = [dict(r) for r in conn.execute("SELECT * FROM managed_courses WHERE active=1 AND COALESCE(deleted, 0)=0 ORDER BY id DESC").fetchall()]
        except Exception:
            courses_list = []
        try:
            schedules_list = [dict(r) for r in conn.execute("SELECT * FROM course_schedules WHERE active=1 ORDER BY COALESCE(group_number, 1) ASC, start_date, start_time").fetchall()]
        except Exception:
            schedules_list = []
        try:
            teachers_list = [dict(r) for r in conn.execute("SELECT * FROM teacher_accounts WHERE active=1 ORDER BY full_name ASC").fetchall()]
        except Exception:
            teachers_list = []
        try:
            news_list = [dict(r) for r in conn.execute("SELECT * FROM announcements WHERE published=1 ORDER BY id DESC").fetchall()]
        except Exception:
            news_list = []
        try:
            faqs_list = [dict(r) for r in conn.execute("SELECT * FROM contact_faqs WHERE active=1 ORDER BY position, id").fetchall()]
        except Exception:
            faqs_list = []

    for _s in schedules_list:
        try:
            _s["group_number"] = int(re.sub(r"\D+", "", str(_s.get("group_number") or "1")) or "1")
        except Exception:
            _s["group_number"] = 1
    matched_cat_key = ""
    if expanded_groups:
        flat_terms = {t for grp in expanded_groups for t in grp}
        if "teens" in flat_terms or "teen" in flat_terms:
            matched_cat_key = "teens"
        elif "kids" in flat_terms or "kid" in flat_terms:
            matched_cat_key = "kids"
        elif "adults" in flat_terms or "adult" in flat_terms:
            matched_cat_key = "adults"

    if matched_cat_key:
        cat_stem = matched_cat_key.rstrip("s")
        cards = [c for c in cards if (c.get("card_key") or "").strip().lower() == matched_cat_key or cat_stem in (c.get("title") or "").lower()]
        courses_list = [c for c in courses_list if cat_stem in (c.get("category") or "").strip().lower()]
        schedules_list = [s for s in schedules_list if cat_stem in (s.get("category") or "").strip().lower()]
        teachers_list = [t for t in teachers_list if cat_stem in (t.get("categories_taught") or "").strip().lower()]
        news_list = [n for n in news_list if _matches_bilingual_groups(f"{n.get('title','')} {n.get('description','')} news events", expanded_groups)]
        faqs_list = [f for f in faqs_list if _matches_bilingual_groups(f"{f.get('question','')} {f.get('answer','')} faq help", expanded_groups)]
    elif expanded_groups:
        cards = [c for c in cards if _matches_bilingual_groups(f"{c.get('title','')} {c.get('subtitle','')} {c.get('description','')} {c.get('bullet_points','')} program category", expanded_groups)]
        courses_list = [c for c in courses_list if _matches_bilingual_groups(f"{c.get('title','')} {c.get('description','')} {c.get('category','')} {c.get('required_level','')} online course english", expanded_groups)]
        schedules_list = [s for s in schedules_list if _matches_bilingual_groups(f"group {s['group_number']:02d} group {s['group_number']} {s.get('course_title','')} {s.get('schedule_label','')} {s.get('category','')} {s.get('level','')} {s.get('course_type','')} {s.get('schedule_kind','')} {s.get('days','')} {s.get('teacher_name','')} schedules", expanded_groups)]
        teachers_list = [t for t in teachers_list if _matches_bilingual_groups(f"{t.get('full_name','')} {t.get('username','')} {t.get('categories_taught','')} {t.get('groups_taught','')} {t.get('levels_taught','')} {t.get('bio','')} teacher teachers instructor", expanded_groups)]
        news_list = [n for n in news_list if _matches_bilingual_groups(f"{n.get('title','')} {n.get('description','')} news events", expanded_groups)]
        faqs_list = [f for f in faqs_list if _matches_bilingual_groups(f"{f.get('question','')} {f.get('answer','')} faq help", expanded_groups)]

    if matched_cat_key:
        # When searching for Teens, Kids, or Adults, show ONLY the actual courses, schedules, and category details for that group!
        pages_list = []
    else:
        builtin_pages = [
            {"badge": "📝 PLACEMENT TEST", "title": "Placement Test (Levels A0–C1)", "description": "Discover your exact English level in 10–15 minutes across Reading, Grammar, Listening & Speaking.", "url": url_for("placement_test_page"), "kw": "placement test level assessment exam quiz a0 a1 a2 b1 b2 c1 start"},
            {"badge": "🎓 ALL COURSES", "title": "All ELI English Courses & Programs", "description": "Explore Adults, Teens & Kids English programs (Online, In-Class at Biskra, and Live via Google Meet).", "url": url_for("courses"), "kw": "courses all courses programs adults teens kids a0 a1 a2 b1 b2 c1 online in-class live"},
            {"badge": "📅 SCHEDULES", "title": "All Class Schedules & Groups", "description": "View available In-Class and Live group timetables, days, and seat availability.", "url": url_for("schedules"), "kw": "schedules timetable groups times hours class schedules a0 a1 a2 b1 b2 c1"},
            {"badge": "📣 EVENTS", "title": "News, Workshops & Institute Events", "description": "Latest ELI Institute Biskra announcements, speaking clubs, and workshops.", "url": url_for("news_events"), "kw": "news events workshops announcements"},
            {"badge": "📍 CONTACT", "title": "Contact ELI Institute Biskra", "description": "Campus address in Biskra, phone numbers, Google Maps location, and direct inquiries.", "url": url_for("contact"), "kw": "contact phone address location biskra map"},
            {"badge": "🏛️ ABOUT ELI", "title": "About ELI Institute Biskra", "description": "Learn about our 4 core skills (Reading, Writing, Listening, Speaking) and teaching methodology.", "url": url_for("about_eli"), "kw": "about eli institute biskra methodology"},
        ]
        pages_list = [p for p in builtin_pages if not expanded_groups or _matches_bilingual_groups(f"{p['title']} {p['description']} {p['kw']}", expanded_groups)]
        if not q:
            pages_list = builtin_pages[:4]

    content = render_template_string('''
    <section class="hero page-intro">
      <div class="kicker">ELI Institute · Search</div>
      <h1>Search Results{% if q %} for "{{ q }}"{% endif %}</h1>
      <form method="get" action="{{ url_for('site_search') }}" style="max-width:680px;margin:20px auto 0;display:flex;gap:10px;flex-wrap:wrap">
        <input type="search" name="q" value="{{ q }}" placeholder="Search courses, levels (A0, A1, B1...), schedules, teachers, FAQs..." style="flex:1;min-width:220px;border-radius:999px;padding:14px 22px;border:0;font:inherit" autofocus>
        <button class="btn btn-yellow" type="submit" style="border-radius:999px;padding:0 28px">Search</button>
      </form>
    </section>

    {% set total_found = pages_list|length + cards|length + courses_list|length + schedules_list|length + teachers_list|length + news_list|length + faqs_list|length %}
    <div style="max-width:1200px;margin:20px auto 10px;padding:0 10px">
      <span class="pill" style="background:#28104f;color:#ffde00;font-size:13px;font-weight:900">Found {{ total_found }} result{{ 's' if total_found != 1 else '' }}</span>
    </div>

    {% if pages_list %}
    <section class="card" style="max-width:1200px;margin:16px auto">
      <h2>Quick Pages &amp; Learning Paths ({{ pages_list|length }})</h2>
      <div class="info-grid">
        {% for p in pages_list %}
          <article class="info-card">
            <span class="pill" style="background:#28104f;color:#ffde00">{{ p.badge }}</span>
            <h3 style="margin-top:10px">{{ p.title }}</h3>
            <p>{{ p.description }}</p>
            <a class="btn btn-yellow" style="margin-top:14px;color:#28104f" href="{{ p.url }}">Open Page →</a>
          </article>
        {% endfor %}
      </div>
    </section>
    {% endif %}

    {% if courses_list %}
    <section class="card" style="max-width:1200px;margin:16px auto">
      <h2>Online Courses ({{ courses_list|length }})</h2>
      <div class="info-grid">
        {% for c in courses_list %}
          <article class="info-card">
            <span class="pill">{{ (c.category or 'General')|title }} · Level {{ (c.required_level or 'A0')|level_label(c.category) }}+</span>
            <h3 style="margin-top:10px">{{ c.title }}</h3>
            <p>{{ (c.description or '')[:140] }}</p>
            <a class="btn btn-yellow" style="margin-top:14px" href="{{ url_for('managed_course_detail', course_id=c.id) }}">Open Course →</a>
          </article>
        {% endfor %}
      </div>
    </section>
    {% endif %}

    {% if schedules_list %}
    <section class="card" style="max-width:1200px;margin:16px auto">
      <h2>Class Schedules &amp; Groups ({{ schedules_list|length }})</h2>
      <div class="info-grid">
        {% for s in schedules_list %}
          <article class="info-card">
            <span class="pill" style="background:#28104f;color:#ffde00">Group {{ '%02d'|format(s.group_number or 1) }}</span>
            <span class="pill">{{ (s.category or 'Adults')|title }} · Level {{ (s.level or 'A0')|level_label(s.category) }} · {{ (s.course_type or 'in-class')|title }}</span>
            <h3 style="margin-top:10px">{{ s.course_title or s.schedule_label }}</h3>
            <p>{{ s.schedule_label }} · {{ s.days }} · {{ s.start_time }} {% if s.teacher_name %}· 👩‍🏫 {{ s.teacher_name }}{% endif %}</p>
            <a class="btn btn-purple" style="margin-top:14px" href="{{ url_for('book_schedule', schedule_id=s.id) }}">Register →</a>
          </article>
        {% endfor %}
      </div>
    </section>
    {% endif %}

    {% if cards %}
    <section class="card" style="max-width:1200px;margin:16px auto">
      <h2>Program Categories ({{ cards|length }})</h2>
      <div class="info-grid">
        {% for c in cards %}
          <article class="info-card">
            <span class="pill">{{ c.subtitle }}</span>
            <h3 style="margin-top:10px">{{ c.title }}</h3>
            <p>{{ c.description }}</p>
            <a class="btn btn-purple" style="margin-top:14px" href="{{ url_for('category_details', card_id=c.id) }}">View Details →</a>
          </article>
        {% endfor %}
      </div>
    </section>
    {% endif %}

    {% if teachers_list %}
    <section class="card" style="max-width:1200px;margin:16px auto">
      <h2>ELI Instructors &amp; Teachers ({{ teachers_list|length }})</h2>
      <div class="info-grid">
        {% for t in teachers_list %}
          <article class="info-card">
            <span class="pill">👨‍🏫 {{ t.categories_taught or 'English Instructor' }}</span>
            <h3 style="margin-top:10px">{{ t.full_name }}</h3>
            <p>{{ t.groups_taught or '' }}{% if t.levels_taught %} · Levels: {{ t.levels_taught }}{% endif %}</p>
            <a class="btn btn-purple" style="margin-top:14px" href="{{ url_for('public_teacher_profile', username=t.username) }}">Open Instructor Hub →</a>
          </article>
        {% endfor %}
      </div>
    </section>
    {% endif %}

    {% if news_list %}
    <section class="card" style="max-width:1200px;margin:16px auto">
      <h2>News &amp; Events ({{ news_list|length }})</h2>
      <div class="info-grid">
        {% for n in news_list %}
          <article class="info-card">
            <span class="pill">📅 {{ n.event_date or 'Official Update' }}</span>
            <h3 style="margin-top:10px">{{ n.title }}</h3>
            <p>{{ (n.description or '')[:140] }}</p>
            <a class="btn btn-purple" style="margin-top:14px" href="{{ url_for('news_events') }}">View Event →</a>
          </article>
        {% endfor %}
      </div>
    </section>
    {% endif %}

    {% if faqs_list %}
    <section class="card" style="max-width:1200px;margin:16px auto">
      <h2>Frequently Asked Questions ({{ faqs_list|length }})</h2>
      <div style="display:grid;gap:12px">
        {% for f in faqs_list %}
          <details class="eli-faq-item" style="padding:14px 18px;border-radius:14px;border:1px solid #e7dcf3;background:#fcfaff">
            <summary style="font-weight:850;color:#28104f;cursor:pointer">{{ f.question }}</summary>
            <p style="margin:8px 0 0;color:var(--muted);font-size:14px;line-height:1.6">{{ f.answer }}</p>
          </details>
        {% endfor %}
      </div>
    </section>
    {% endif %}

    {% if total_found == 0 %}
    <section class="card" style="text-align:center;max-width:720px;margin:30px auto;padding:40px 20px">
      <div class="info-icon" style="margin:0 auto 12px">🔍</div>
      <h2>No results found for "{{ q }}"</h2>
      <p class="muted">Try searching with broader keywords (e.g. "Adults", "A0", "Kids", "Test", "Schedules").</p>
      <a class="btn btn-yellow" href="{{ url_for('home') }}" style="margin-top:14px">Back to Home →</a>
    </section>
    {% endif %}
    ''', q=q, pages_list=pages_list, cards=cards, courses_list=courses_list, schedules_list=schedules_list, teachers_list=teachers_list, news_list=news_list, faqs_list=faqs_list, total_found=total_found)
    return page("Search Results · ELI Institute", content)


@app.route("/world-of-eli/subscribe", methods=["POST"])
def world_of_eli_subscribe():
    """Handle footer program selections (Adults, Teens, Kids, or custom options added by Admin)."""
    full_name = (request.form.get("full_name") or "").strip()[:100] or "ELI Student"
    phone_number = (request.form.get("phone_number") or "").strip()[:40]
    email_address = (request.form.get("email_address") or "").strip()[:160]
    legacy_contact = (request.form.get("contact_value") or "").strip()[:160]

    if not phone_number and not email_address and legacy_contact:
        if "@" in legacy_contact:
            email_address = legacy_contact
        else:
            phone_number = legacy_contact

    if not phone_number and not email_address:
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return {"ok": False, "error": "Please enter your phone number or email address."}, 400
        flash("Please Check||Please enter your phone number or email address.", "error")
        return redirect(request.referrer or url_for("home"))

    interest_tag = (request.form.get("interest_tag") or "Adults Program (15+)").strip()[:100]
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    contact_summary = " | ".join(filter(None, [phone_number, email_address]))

    prog_opt = None
    with get_db() as conn:
        prog_opt = conn.execute("SELECT * FROM footer_program_options WHERE title=? AND active=1", (interest_tag,)).fetchone()
        if not prog_opt:
            prog_opt = conn.execute("SELECT * FROM footer_program_options WHERE active=1 ORDER BY position ASC, id ASC LIMIT 1").fetchone()

    email_subj = "Information Regarding Your ELI Program Request"
    email_body_template = (
        "Hello {student_name},\n\n"
        "Thank you for your interest in {program_title} at ELI Institute. "
        "Our team will contact you shortly at {phone} to guide you through placement and available schedules.\n\n"
        "Best regards,\nELI Institute Biskra"
    )
    if prog_opt:
        interest_tag = prog_opt["title"]
        if (prog_opt["email_subject"] or "").strip():
            email_subj = prog_opt["email_subject"].strip()
        if (prog_opt["email_body"] or "").strip():
            email_body_template = prog_opt["email_body"].strip()

    formatted_email_body = (
        email_body_template
        .replace("{student_name}", full_name)
        .replace("{phone}", phone_number or "your phone number")
        .replace("{email}", email_address or "")
        .replace("{program_title}", interest_tag)
    )

    if email_address and "@" in email_address:
        try:
            send_eli_email(
                to_email=email_address,
                subject=email_subj,
                html_body=formatted_email_body,
                plain_body=formatted_email_body,
                theme="celebration",
            )
        except Exception:
            pass

    with get_db() as conn:
        cur = conn.execute(
            """INSERT INTO world_of_eli_subscribers
               (full_name, contact_value, phone_number, email_address, interest_tag, offer_code, offer_title, status, created_at)
               VALUES (?, ?, ?, ?, ?, 'ELI-PRG', ?, 'new', ?)""",
            (full_name, contact_summary[:160], phone_number, email_address, interest_tag, interest_tag, now_str),
        )
        conn.execute(
            """INSERT INTO admin_notifications
               (message, student_name, course_type, course_name, source_table, record_id, is_read, created_at)
               VALUES (?, ?, 'program_inquiry', ?, 'world_of_eli', ?, 0, ?)""",
            (
                f"📩 Program Inquiry ({interest_tag}): {full_name} ({contact_summary}) requested program information.",
                full_name,
                interest_tag,
                cur.lastrowid,
                now_str,
            ),
        )
        conn.commit()

    first_name = full_name.split()[0]
    msg = (
        f"Thank you for selecting {interest_tag}! "
        + (f"We have sent the program details to {email_address}." if (email_address and "@" in email_address) else "Our team at ELI Institute Biskra will contact you shortly.")
    )
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return {"ok": True, "name": first_name, "message": msg}

    flash(f"Request Sent, {first_name}!||{msg}", "register")
    return redirect(request.referrer or url_for("home"))


@app.route("/api/live-search")
def api_live_search():
    """Instant, crash-proof bilingual (English & Arabic) JSON search endpoint."""
    q = (request.args.get("q") or "").strip()
    _, expanded_groups = _normalize_bilingual_search_query(q)
    if not expanded_groups:
        return {"ok": True, "items": [], "total": 0}

    results = []
    with get_db() as conn:
        # 1. Program Categories (Adults, Teens, Kids & Custom)
        try:
            for row in conn.execute("SELECT * FROM course_page_cards WHERE active=1 ORDER BY position, id").fetchall():
                card = dict(row)
                hay = f"{card.get('title','')} {card.get('subtitle','')} {card.get('description','')} {card.get('bullet_points','')} program category"
                if _matches_bilingual_groups(hay, expanded_groups):
                    results.append({
                        "badge": f"🎓 {card.get('subtitle') or 'PROGRAM'}",
                        "title": card.get("title") or "Program",
                        "subtitle": (card.get("description") or "")[:90],
                        "url": url_for("category_details", card_id=card["id"]),
                    })
        except Exception:
            pass

        # 2. Online Courses
        try:
            for row in conn.execute("SELECT * FROM managed_courses WHERE active=1 AND COALESCE(deleted, 0)=0 ORDER BY id DESC").fetchall():
                c = dict(row)
                hay = f"{c.get('title','')} {c.get('description','')} {c.get('category','')} {c.get('required_level','')} online course english"
                if _matches_bilingual_groups(hay, expanded_groups):
                    results.append({
                        "badge": f"💻 ONLINE · {format_level_label(c.get('required_level') or 'A0', c.get('category'))}+",
                        "title": c.get("title") or "Online Course",
                        "subtitle": f"{(c.get('category') or 'General').title()} · {(c.get('description') or '')[:80]}",
                        "url": url_for("managed_course_detail", course_id=c["id"]),
                    })
        except Exception:
            pass

        # 3. Class Schedules & Groups
        try:
            for row in conn.execute("SELECT * FROM course_schedules WHERE active=1 ORDER BY COALESCE(group_number, 1) ASC, start_date ASC").fetchall():
                s = dict(row)
                g_num = int(re.sub(r"\D+", "", str(s.get("group_number") or "1")) or "1")
                g_lbl = f"Group {g_num:02d}"
                hay = f"{g_lbl} group {g_num} {s.get('course_title','')} {s.get('schedule_label','')} {s.get('category','')} {s.get('level','')} {s.get('course_type','')} {s.get('schedule_kind','')} {s.get('days','')} {s.get('teacher_name','')} schedules"
                if _matches_bilingual_groups(hay, expanded_groups):
                    results.append({
                        "badge": f"🗓️ {g_lbl} · {format_level_label(s.get('level') or 'A0', s.get('category'))}",
                        "title": f"{g_lbl} — {s.get('schedule_label') or s.get('course_title') or ''}",
                        "subtitle": f"{(s.get('course_type') or 'in-class').title()} · {(s.get('category') or 'Adults').title()} · {s.get('days') or ''} {s.get('start_time') or ''}",
                        "url": url_for("book_schedule", schedule_id=s["id"]),
                    })
        except Exception:
            pass

        # 4. Active Teachers / Instructors
        try:
            for row in conn.execute("SELECT * FROM teacher_accounts WHERE active=1 ORDER BY full_name ASC").fetchall():
                t = dict(row)
                hay = f"{t.get('full_name','')} {t.get('username','')} {t.get('categories_taught','')} {t.get('groups_taught','')} {t.get('levels_taught','')} teacher teachers instructor"
                if _matches_bilingual_groups(hay, expanded_groups):
                    results.append({
                        "badge": "👨‍🏫 INSTRUCTOR",
                        "title": t.get("full_name") or t.get("username") or "Instructor",
                        "subtitle": f"{t.get('categories_taught') or 'English'} · {t.get('groups_taught') or ''}",
                        "url": url_for("public_teacher_profile", username=t["username"]),
                    })
        except Exception:
            pass

        # 5. Quick Built-in Pages (Category-aware for Teens / Kids / Adults!)
        flat_live = {t for grp in expanded_groups for t in grp}
        live_cat = "teens" if ("teens" in flat_live or "teen" in flat_live) else ("kids" if ("kids" in flat_live or "kid" in flat_live) else ("adults" if ("adults" in flat_live or "adult" in flat_live) else ""))
        if live_cat:
            builtin_pages = []
        else:
            builtin_pages = [
                ("🚀 START LEVEL A0", "Start from the Beginning (Level A0)", "No prior English knowledge required — begin from Level A0", url_for("courses"), "a0 beginner start from beginning level a0"),
                ("📝 PLACEMENT TEST", "Placement Test (Levels A0–C1)", "Discover your exact English level in 10–15 minutes", url_for("placement_test_page"), "placement test level assessment exam quiz a0 a1 a2 b1 b2 c1"),
                ("🎓 ALL COURSES", "Browse All ELI Courses & Programs", "Adults, Teens & Kids courses (Online, In-Class & Live)", url_for("courses"), "courses all courses programs adults teens kids"),
                ("📅 SCHEDULES", "All Class Schedules & Groups", "Browse available In-Class and Live group times", url_for("schedules"), "schedules timetable groups times hours"),
                ("📣 EVENTS", "News, Workshops & Institute Events", "Latest ELI Institute Biskra announcements and events", url_for("news_events"), "news events workshops announcements"),
                ("📍 CONTACT", "Contact ELI Institute Biskra", "Address, phone numbers, Google Maps & inquiries", url_for("contact"), "contact phone address location biskra map"),
                ("🏛️ ABOUT ELI", "About ELI Institute Biskra", "Learn about our 4 core skills & teaching methodology", url_for("about_eli"), "about eli institute biskra methodology"),
                ("⚖️ LEGAL", "Terms of Service & Privacy Policy", "Algerian Law 18-05 & 18-07 terms and personal data protection", url_for("terms_privacy"), "terms privacy policy legal law"),
            ]
        for b_badge, b_title, b_sub, b_url, b_kw in builtin_pages:
            if _matches_bilingual_groups(f"{b_title} {b_sub} {b_kw}", expanded_groups):
                results.append({"badge": b_badge, "title": b_title, "subtitle": b_sub, "url": b_url})

        # 6. News & Events
        try:
            for row in conn.execute("SELECT * FROM announcements WHERE published=1 ORDER BY id DESC").fetchall():
                n = dict(row)
                if _matches_bilingual_groups(f"{n.get('title','')} {n.get('description','')} news events", expanded_groups):
                    results.append({
                        "badge": f"📣 {n.get('event_date') or 'EVENT'}",
                        "title": n.get("title") or "Event",
                        "subtitle": (n.get("description") or "")[:85],
                        "url": url_for("news_events"),
                    })
        except Exception:
            pass

        # 7. FAQs
        try:
            for row in conn.execute("SELECT * FROM contact_faqs WHERE active=1 ORDER BY position, id").fetchall():
                f = dict(row)
                if _matches_bilingual_groups(f"{f.get('question','')} {f.get('answer','')} faq help", expanded_groups):
                    results.append({
                        "badge": "❓ FAQ",
                        "title": f.get("question") or "FAQ",
                        "subtitle": (f.get("answer") or "")[:85],
                        "url": url_for("contact") + "#eli-faq-section",
                    })
        except Exception:
            pass

    return {"ok": True, "items": results[:10], "total": len(results)}


@app.route("/reviews/submit", methods=["POST"])
def submit_course_review():
    """Save a 1-5 star rating and comment with 4-layer anti-robot protection."""
    return_url = (request.form.get("return_url") or "").strip()
    if not return_url.startswith("/") or return_url.startswith("//"):
        return_url = request.referrer or url_for("home")

    is_human, bot_error = verify_human_submission(prefix="review", min_seconds=2.2, max_attempts=4)
    if not is_human:
        flash("Anti-Robot Security Check||" + bot_error, "error")
        return redirect(return_url)

    student_name = (request.form.get("student_name") or "").strip()[:80]
    if not student_name and session.get("student_account_id"):
        student_name = get_student_display_name()[:80]
    if not student_name:
        student_name = "ELI Student"

    try:
        rating = int(request.form.get("rating", "5"))
    except ValueError:
        rating = 5
    rating = max(1, min(5, rating))

    comment = (request.form.get("comment") or "").strip()[:800]
    target_type = (request.form.get("target_type") or "general").strip().lower()
    if target_type not in {"general", "category", "online_course"}:
        target_type = "general"
    try:
        target_id = int(request.form.get("target_id", "0"))
    except ValueError:
        target_id = 0
    course_label = (request.form.get("course_label") or "ELI Institute").strip()[:120]

    if len(comment) < 5:
        flash("Please Check||Please write a short comment (at least 5 characters) along with your star rating.", "error")
        return redirect(return_url)

    # Layer 4b: Block automated link spam or script injection inside comments
    if re.search(r"(https?://|www\.|<script|href=)", comment + " " + student_name, re.IGNORECASE):
        flash("Security Filter||Links and HTML tags are not permitted in student reviews.", "error")
        return redirect(return_url)

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_db() as conn:
        next_order = conn.execute("SELECT COALESCE(MAX(display_order), 0) + 1 FROM course_reviews").fetchone()[0]
        cur = conn.execute(
            """INSERT INTO course_reviews
               (target_type, target_id, course_label, student_name, rating, comment, approved, display_order, created_at)
               VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?)""",
            (target_type, target_id, course_label, student_name, rating, comment, next_order, now_str),
        )
        conn.execute(
            """INSERT INTO admin_notifications
               (message, student_name, course_type, course_name, source_table, record_id, is_read, created_at)
               VALUES (?, ?, 'review', ?, 'course_reviews', ?, 0, ?)""",
            (
                f"New {rating}★ Review from {student_name} on '{course_label}': \"{comment[:90]}\"",
                student_name,
                course_label,
                cur.lastrowid,
                now_str,
            ),
        )
        conn.commit()

    flash(f"Thank You, {student_name.split()[0]}!||Your {rating}★ rating and review for {course_label} have been published.", "success")
    return redirect(return_url)




@app.route("/teacher", methods=["GET", "POST"])
def teacher_portal():
    """Teacher Portal & Workspace:
    - If not signed in as a Teacher: displays Login & Multi-Category/Multi-Group Registration form (NO Telegram fields during registration).
    - If signed in as a Teacher: displays:
      1. Teacher Profile Editor where the teacher can add/edit their Telegram link, QR code image, announcements, and resource links.
      2. Direct Chat Box with ELI Administration.
      3. Assigned Groups & Schedules + Enrolled Students Roster.
    """
    t_cfg = get_teacher_portal_settings()
    teacher = get_logged_in_teacher()
    teacher_upload_dir = os.path.join(BASE_DIR, "static", "teacher_uploads")
    os.makedirs(teacher_upload_dir, exist_ok=True)

    available_group_labels = get_dynamic_group_labels()
    all_cats = get_all_categories()

    if request.method == "POST":
        form_action = request.form.get("form_action", "login")
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if form_action == "login":
            identifier = (request.form.get("username") or "").strip()
            password = request.form.get("password", "")
            with get_db() as conn:
                t_row = conn.execute(
                    "SELECT * FROM teacher_accounts WHERE active=1 AND (LOWER(TRIM(username))=LOWER(?) OR (TRIM(email)!='' AND LOWER(TRIM(email))=LOWER(?)))",
                    (identifier, identifier),
                ).fetchone()
            if not t_row:
                flash(f"Incorrect Username!||No teacher account was found with the username or email '{identifier}'. Please check your username or register below.", "error")
                return redirect(url_for("teacher_portal"))
            elif not check_password_hash(t_row["password_hash"], password):
                flash(f"Incorrect Password!||The password you entered for teacher account '@{identifier}' is incorrect. Please try again.", "error")
                return redirect(url_for("teacher_portal"))
            else:
                session["teacher_account_id"] = t_row["id"]
                if not (t_row["avatar_image"] or "").strip():
                    flash(f"Welcome back, {t_row['full_name']}!||Please upload your Profile Photo below so your card appears automatically on the Homepage.", "warning")
                else:
                    flash(f"Welcome back, {t_row['full_name']}!||You are now signed in to the ELI Teacher Workspace.", "welcome")
                return redirect(url_for("teacher_portal"))

        elif form_action == "register":
            if not t_cfg.get("allow_teacher_registration", 1):
                flash("Teacher self-registration is currently disabled by ELI Administration.", "error")
                return redirect(url_for("teacher_portal"))
            full_name = request.form.get("full_name", "").strip()[:120]
            username = re.sub(r"[^a-zA-Z0-9_.-]", "", request.form.get("username", "").strip())[:80]
            email = request.form.get("email", "").strip()[:160]
            phone = request.form.get("phone", "").strip()[:40]
            selected_cats = request.form.getlist("categories_taught")
            categories_str = ", ".join(selected_cats) if selected_cats else "Adults"
            selected_grps = request.form.getlist("groups_taught")
            extra_grps = request.form.get("extra_groups", "").strip()[:120]
            if extra_grps:
                selected_grps.extend([g.strip() for g in extra_grps.split(",") if g.strip()])
            groups_str = ", ".join(dict.fromkeys(selected_grps)) if selected_grps else "Group 01"
            selected_lvls = request.form.getlist("levels_taught")
            levels_str = ", ".join(selected_lvls) if selected_lvls else "A0, A1, A2, B1, B2, C1"
            specialization = f"{categories_str} ({groups_str})"[:120]
            password = request.form.get("password", "")
            bio_reg = request.form.get("bio", "").strip()[:600]
            avatar_uri_reg, av_err_reg = _eli_encode_teacher_avatar(request.files.get("avatar_file"), required=True)

            if not full_name or not username or len(password) < 6:
                flash("Please enter your full name, a valid username, and a password (at least 6 characters).", "error")
                return redirect(url_for("teacher_portal"))
            if av_err_reg:
                flash(av_err_reg, "error")
                return redirect(url_for("teacher_portal"))

            with get_db() as conn:
                is_dup, dup_msg = check_duplicate_registration_identity(
                    conn, full_name=full_name, email=email, username=username
                )
                if is_dup:
                    flash(dup_msg, "error")
                    return redirect(url_for("teacher_portal"))

                cur = conn.execute(
                    """INSERT INTO teacher_accounts
                       (full_name, username, email, phone, specialization, password_hash, active,
                        perm_view_groups, perm_view_students, perm_manage_meet, perm_chat_students,
                        perm_manage_lessons, perm_view_tests, custom_permissions_note, created_at,
                        categories_taught, groups_taught, levels_taught, telegram_handle, telegram_group_url, bio, avatar_image)
                       VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, '', ?, ?, ?, ?, '', '', ?, ?)""",
                    (
                        full_name,
                        username,
                        email,
                        phone,
                        specialization,
                        generate_password_hash(password),
                        int(t_cfg.get("default_perm_view_groups", 1)),
                        int(t_cfg.get("default_perm_view_students", 1)),
                        int(t_cfg.get("default_perm_manage_meet", 1)),
                        int(t_cfg.get("default_perm_chat_students", 1)),
                        int(t_cfg.get("default_perm_manage_lessons", 0)),
                        int(t_cfg.get("default_perm_view_tests", 0)),
                        now_str,
                        categories_str,
                        groups_str,
                        levels_str,
                        bio_reg,
                        avatar_uri_reg,
                    ),
                )
                new_tid = cur.lastrowid
                site_url = request.host_url.rstrip("/")
                login_url = f"{site_url}{url_for('teacher_portal')}"
                hub_url = f"{site_url}{url_for('public_teacher_profile', username=username)}"
                tpl_t_reg = render_notification_template(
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
                    tpl_t_reg["chat_message"]
                    if (tpl_t_reg.get("send_chat") and tpl_t_reg.get("chat_message"))
                    else f"Welcome to ELI Institute, {full_name}! You can message ELI Administration directly here and customize your profile, Telegram links, and student announcements anytime."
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
                conn.execute(
                    """INSERT INTO admin_notifications
                       (message, student_name, course_type, course_name, source_table, record_id, is_read, created_at)
                       VALUES (?, ?, 'teacher', ?, 'teacher_account', ?, 0, ?)""",
                    (
                        f"👨‍🏫 New Teacher Registered: {full_name} (@{username} · Categories: {categories_str} · Groups: {groups_str}).",
                        full_name,
                        specialization,
                        new_tid,
                        now_str,
                    ),
                )
                conn.commit()

            if email and "@" in email and tpl_t_reg.get("send_email"):
                send_eli_email(
                    to_email=email,
                    subject=tpl_t_reg["email_subject"] or f"Welcome to ELI Institute, {full_name}! 👨‍🏫",
                    html_body=tpl_t_reg["email_html"],
                    plain_body=tpl_t_reg.get("email_plain", ""),
                )

            session["teacher_account_id"] = new_tid
            if email and "@" in email:
                flash(f"Welcome to ELI Institute, {full_name}!||Your Teacher Workspace is ready and a welcome email with your login details has been sent to {email}.", "register")
            else:
                flash(f"Welcome to ELI Institute, {full_name}!||Your Teacher Workspace & Public Student Hub are ready.", "register")
            return redirect(url_for("teacher_portal"))

        elif form_action == "save_profile" and teacher:
            tid = teacher["id"]
            full_name = request.form.get("full_name", "").strip()[:120] or teacher["full_name"]
            phone = request.form.get("phone", "").strip()[:40]
            email = request.form.get("email", "").strip()[:160]
            telegram_handle = request.form.get("telegram_handle", "").strip()[:120]
            telegram_group_url = request.form.get("telegram_group_url", "").strip()[:300]
            if telegram_group_url and not re.match(r"^https?://", telegram_group_url, re.IGNORECASE):
                telegram_group_url = "https://" + telegram_group_url
            selected_cats = request.form.getlist("categories_taught")
            categories_str = ", ".join(selected_cats) if selected_cats else (teacher.get("categories_taught") or "Adults")
            selected_grps = request.form.getlist("groups_taught")
            extra_grps = request.form.get("extra_groups", "").strip()[:120]
            if extra_grps:
                selected_grps.extend([g.strip() for g in extra_grps.split(",") if g.strip()])
            groups_str = ", ".join(dict.fromkeys(selected_grps)) if selected_grps else (teacher.get("groups_taught") or "Group 01")
            selected_lvls = request.form.getlist("levels_taught")
            levels_str = ", ".join(selected_lvls) if selected_lvls else (teacher.get("levels_taught") or "A0, A1, A2, B1, B2, C1")
            specialization = f"{categories_str} ({groups_str})"[:120]
            bio = request.form.get("bio", "").strip()[:1500]
            announcement_text = request.form.get("announcement_text", "").strip()[:2500]
            resource_links = request.form.get("resource_links", "").strip()[:2500]

            qr_path = teacher.get("telegram_qr_image") or ""
            if request.form.get("remove_qr_image") == "1":
                delete_local_static_file(qr_path)
                qr_path = ""
            up_qr = request.files.get("telegram_qr_file")
            if up_qr and up_qr.filename:
                ext = os.path.splitext(secure_filename(up_qr.filename))[1].lower()
                if ext in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
                    stored_qr = f"teacher_qr_{tid}_{uuid.uuid4().hex[:10]}{ext}"
                    up_qr.save(os.path.join(teacher_upload_dir, stored_qr))
                    if qr_path:
                        delete_local_static_file(qr_path)
                    qr_path = f"teacher_uploads/{stored_qr}"

            avatar_path = teacher.get("avatar_image") or ""
            up_av = request.files.get("avatar_file")
            if up_av and getattr(up_av, "filename", ""):
                new_av_uri, av_err = _eli_encode_teacher_avatar(up_av, required=True)
                if av_err:
                    flash(av_err, "error")
                    return redirect(url_for("teacher_portal"))
                if avatar_path and not avatar_path.startswith("data:"):
                    delete_local_static_file(avatar_path)
                avatar_path = new_av_uri
            if not (avatar_path or "").strip():
                flash("Profile Photo is required! Please upload your photo so your instructor card appears on the Homepage.", "error")
                return redirect(url_for("teacher_portal"))

            push_notif_on = 1 if request.form.get("push_notifications_enabled") == "1" else 0
            with get_db() as conn:
                conn.execute(
                    """UPDATE teacher_accounts
                       SET full_name=?, phone=?, email=?, specialization=?,
                           categories_taught=?, groups_taught=?, levels_taught=?,
                           telegram_handle=?, telegram_group_url=?, telegram_qr_image=?,
                           bio=?, announcement_text=?, resource_links=?, avatar_image=?,
                           push_notifications_enabled=?
                       WHERE id=?""",
                    (
                        full_name, phone, email, specialization,
                        categories_str, groups_str, levels_str,
                        telegram_handle, telegram_group_url, qr_path,
                        bio, announcement_text, resource_links, avatar_path,
                        push_notif_on,
                        tid,
                    ),
                )
                conn.commit()
            flash("✓ Your Teacher Profile, Telegram details, Announcements, and Groups have been updated!", "success")
            return redirect(url_for("teacher_portal"))

        elif form_action == "send_admin_chat" and teacher:
            msg_text = (request.form.get("message_text") or "").strip()[:1500]
            if msg_text:
                with get_db() as conn:
                    conn.execute(
                        """INSERT INTO teacher_admin_messages
                           (teacher_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_teacher, created_at)
                           VALUES (?, 'teacher', ?, ?, 0, 1, ?)""",
                        (teacher["id"], teacher["full_name"], msg_text, now_str),
                    )
                    conn.execute(
                        """INSERT INTO admin_notifications
                           (message, student_name, course_type, course_name, source_table, record_id, is_read, created_at)
                           VALUES (?, ?, 'teacher', ?, 'teacher_account', ?, 0, ?)""",
                        (
                            f"💬 Teacher Message from {teacher['full_name']} (@{teacher['username']}): '{msg_text[:90]}'",
                            teacher["full_name"],
                            teacher.get("specialization") or "Instructor",
                            teacher["id"],
                            now_str,
                        ),
                    )
                    conn.commit()
                flash("Message sent to ELI Administration!", "success")
            return redirect(url_for("teacher_portal") + "#teacher-admin-chat")

        elif form_action == "update_meet" and teacher and teacher.get("perm_manage_meet"):
            sched_id = request.form.get("schedule_id", type=int)
            meet_url = (request.form.get("meeting_url") or "").strip()[:500]
            if meet_url and not re.match(r"^https?://", meet_url, re.IGNORECASE):
                meet_url = "https://" + meet_url
            if sched_id:
                with get_db() as conn:
                    conn.execute("UPDATE course_schedules SET meeting_url=? WHERE id=?", (meet_url, sched_id))
                    conn.commit()
                flash("Google Meet link updated for the group!", "success")
            return redirect(url_for("teacher_portal"))

    if not teacher:
        auth_html = render_template_string("""
        <section class="hero page-intro" style="max-width:1120px;margin:0 auto 24px">
          <div class="kicker">👨‍🏫 ELI INSTITUTE · INSTRUCTOR ACCESS &amp; WORKSPACE</div>
          <h1>ELI Teacher Portal</h1>
          <p>Sign in with your instructor account or register below and choose the Categories, Groups, and Levels you teach.</p>
        </section>

        <div class="grid" style="max-width:1120px;margin:0 auto;grid-template-columns:{% if t_cfg.allow_teacher_registration %}minmax(320px,0.85fr) minmax(0,1.15fr){% else %}minmax(0,520px){% endif %};justify-content:center;gap:24px;align-items:start">
          <!-- Teacher Sign In Card -->
          <section class="card" style="margin:0;border:2px solid #e5d8f4">
            <span class="pill" style="background:#28104f;color:#ffde00;margin-bottom:10px">🔑 INSTRUCTOR SIGN IN</span>
            <h2 style="margin:0 0 8px">Sign In as a Teacher</h2>
            <p class="muted" style="margin:0 0 18px">Enter your username and password to open your Teacher Workspace, Profile &amp; Admin Chat.</p>
            <form method="post">
              <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
              <input type="hidden" name="form_action" value="login">
              <div class="field">
                <label>Username or Email *</label>
                <input type="text" name="username" required placeholder="Enter your teacher username">
              </div>
              <div class="field">
                <label>Password *</label>
                <input type="password" name="password" required placeholder="Enter your password">
              </div>
              <button type="submit" class="btn btn-yellow full" style="color:#28104f">Sign In to Teacher Workspace →</button>
            </form>
          </section>

          {% if t_cfg.allow_teacher_registration %}
          <!-- Teacher Registration Form Card (Multi-Category, Multi-Group, Multi-Level — NO Telegram in Registration!) -->
          <section class="card" style="margin:0;border:2px solid #dfd0f2;background:linear-gradient(155deg,#ffffff 0%,#faf6ff 100%)">
            <span class="pill" style="background:#f3ebfc;color:#47257A;margin-bottom:10px">✨ NEW INSTRUCTOR REGISTRATION</span>
            <h2 style="margin:0 0 8px">Register as an ELI Teacher</h2>
            <p class="muted" style="margin:0 0 16px">Select all categories, groups, and levels you teach. Once signed in, you can add extra details in your Teacher Profile.</p>
            <form method="post" enctype="multipart/form-data">
              <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
              <input type="hidden" name="form_action" value="register">
              <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:12px">
                <div class="field" style="margin:0">
                  <label>Full Name *</label>
                  <input type="text" name="full_name" required maxlength="120" placeholder="e.g. Ms. Ikram K.">
                </div>
                <div class="field" style="margin:0">
                  <label>Phone Number *</label>
                  <input type="tel" name="phone" required maxlength="40" placeholder="06 59...">
                </div>

                <!-- Multi-Category Selection (Dynamically includes all built-in + custom categories!) -->
                <div class="field" style="grid-column:1/-1;margin:0;padding:12px 14px;border-radius:14px;background:#fff;border:1.5px solid #e4d6f5">
                  <label style="color:#47257A;margin-bottom:6px">1. Categories You Teach (Select one, two, or more) *</label>
                  <div style="display:flex;gap:14px;flex-wrap:wrap">
                    {% for ck, cv in all_cats.items() %}
                    <label style="display:inline-flex;align-items:center;gap:6px;margin:0;font-weight:750;cursor:pointer">
                      <input type="checkbox" name="categories_taught" value="{{ cv.name }}" {% if loop.first %}checked{% endif %} style="width:17px;height:17px;accent-color:#47257A">
                      <span>{{ cv.name }} ({{ cv.age }})</span>
                    </label>
                    {% endfor %}
                  </div>
                </div>

                <!-- Multi-Group Selection (Dynamically includes all active Group numbers!) -->
                <div class="field" style="grid-column:1/-1;margin:0;padding:12px 14px;border-radius:14px;background:#fff;border:1.5px solid #e4d6f5">
                  <label style="color:#47257A;margin-bottom:6px">2. Groups You Teach (Select one or multiple Groups) *</label>
                  <div style="display:flex;gap:12px;flex-wrap:wrap;margin-bottom:8px">
                    {% for glbl in available_group_labels %}
                    <label style="display:inline-flex;align-items:center;gap:6px;margin:0;font-weight:750;cursor:pointer;padding:4px 10px;border-radius:8px;background:#f7f2fc;border:1px solid #dfd0f2">
                      <input type="checkbox" name="groups_taught" value="{{ glbl }}" {% if loop.first %}checked{% endif %} style="width:16px;height:16px;accent-color:#47257A">
                      <span>👥 {{ glbl }}</span>
                    </label>
                    {% endfor %}
                  </div>
                  <input type="text" name="extra_groups" placeholder="Or type additional group numbers separated by commas (e.g. Group 07, Group 08)" style="min-height:36px;padding:6px 11px;font-size:12.5px">
                </div>

                <!-- Multi-Level Selection -->
                <div class="field" style="grid-column:1/-1;margin:0;padding:12px 14px;border-radius:14px;background:#fff;border:1.5px solid #e4d6f5">
                  <label style="color:#47257A;margin-bottom:6px">3. Levels You Teach</label>
                  <div style="display:flex;gap:12px;flex-wrap:wrap">
                    {% for lv in ['A0', 'A1', 'A2', 'B1', 'B2', 'C1'] %}
                    <label style="display:inline-flex;align-items:center;gap:5px;margin:0;font-weight:750;cursor:pointer">
                      <input type="checkbox" name="levels_taught" value="{{ lv }}" checked style="width:16px;height:16px;accent-color:#47257A">
                      <span>{{ lv }}</span>
                    </label>
                    {% endfor %}
                  </div>
                </div>

                <div class="field" style="margin:0">
                  <label>Email Address (optional)</label>
                  <input type="email" name="email" maxlength="160" placeholder="teacher@gmail.com">
                </div>
                <div class="field" style="margin:0">
                  <label>Choose Username *</label>
                  <input type="text" name="username" required maxlength="80" placeholder="e.g. prof_ikram">
                </div>
                <div class="field" style="grid-column:1/-1;margin:0">
                  <label>Create Password *</label>
                  <input type="password" name="password" required minlength="6" maxlength="128" placeholder="Min 6 characters">
                </div>
                <div class="field" style="grid-column:1/-1;margin:0">
                  <label>Profile Photo * (Required — shown on your Profile &amp; Homepage Card)</label>
                  <input id="eli-reg-avatar-file" type="file" name="avatar_file" accept="image/png,image/jpeg,image/webp,image/gif" required style="background:#fff;padding:8px;border:1.5px solid #c4b5fd;border-radius:10px;width:100%">
                </div>
                <div class="field" style="grid-column:1/-1;margin:0">
                  <label>Short Teacher Bio (Optional — shown on Homepage Card)</label>
                  <textarea name="bio" rows="2" maxlength="600" placeholder="e.g. 6+ years teaching English speaking &amp; IELTS preparation..."></textarea>
                </div>
              </div>
              <button type="submit" class="btn btn-purple full" style="margin-top:16px">Create Teacher Account &amp; Enter →</button>
            </form>
          </section>
          {% endif %}
        </div>
        """, t_cfg=t_cfg, all_cats=all_cats, available_group_labels=available_group_labels, csrf_token_value=get_csrf_token())
        return page("ELI Teacher Portal", auth_html)

    # Teacher is logged in — load their messages with Admin, groups, and students
    with get_db() as conn:
        conn.execute("UPDATE teacher_admin_messages SET is_read_by_teacher=1 WHERE teacher_id=?", (teacher["id"],))
        conn.commit()
        admin_chat_messages = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM teacher_admin_messages WHERE teacher_id=? ORDER BY id ASC",
                (teacher["id"],),
            ).fetchall()
        ]
        groups = []
        if teacher.get("perm_view_groups") or teacher.get("perm_manage_meet"):
            groups = [
                dict(r)
                for r in conn.execute(
                    """SELECT s.*, (SELECT COUNT(*) FROM course_bookings b WHERE b.schedule_id=s.id) AS booked_count
                       FROM course_schedules s
                       WHERE s.active=1
                       ORDER BY s.category, s.level, COALESCE(s.group_number, 1) ASC"""
                ).fetchall()
            ]
        students = []
        if teacher.get("perm_view_students") or teacher.get("perm_chat_students"):
            students = [
                dict(r)
                for r in conn.execute(
                    """SELECT b.id, b.full_name, b.phone, b.email, b.payment_status, b.created_at,
                              s.group_number, s.schedule_label, s.category, s.level, s.course_type
                       FROM course_bookings b
                       JOIN course_schedules s ON s.id = b.schedule_id
                       ORDER BY b.id DESC LIMIT 300"""
                ).fetchall()
            ]
        test_results = []
        if teacher.get("perm_view_tests"):
            test_results = [
                dict(r)
                for r in conn.execute("SELECT * FROM results ORDER BY id DESC LIMIT 200").fetchall()
            ]
        online_courses = []
        if teacher.get("perm_manage_lessons"):
            online_courses = [
                dict(r)
                for r in conn.execute("SELECT * FROM managed_courses WHERE course_type='online' AND deleted=0 ORDER BY category, required_level").fetchall()
            ]

    public_profile_url = f"{request.host_url.rstrip('/')}{url_for('public_teacher_profile', username=teacher['username'])}"

    ws_html = render_template_string("""
    <section class="hero" style="background:linear-gradient(125deg,#1e1b4b 0%,#47257A 58%,#6a3ab2 100%)">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:16px;flex-wrap:wrap">
        <div style="display:flex;gap:16px;align-items:center;flex-wrap:wrap">
          {% if teacher.avatar_image %}
            <img src="{{ teacher.avatar_image if teacher.avatar_image.startswith(('data:', 'http://', 'https://', '/')) else url_for('static', filename=teacher.avatar_image) }}" alt="{{ teacher.full_name }}" style="width:74px;height:74px;border-radius:20px;object-fit:cover;border:2.5px solid #ffde00">
          {% else %}
            <div style="width:74px;height:74px;border-radius:20px;background:#ffde00;color:#28104f;display:grid;place-items:center;font-size:30px;font-weight:900">{{ (teacher.full_name or 'T')[0]|upper }}</div>
          {% endif %}
          <div>
            <div class="kicker">👨‍🏫 ELI INSTITUTE · TEACHER WORKSPACE &amp; PROFILE</div>
            <h1 style="margin:4px 0 6px">{{ teacher.full_name }}</h1>
            <p style="margin:0;font-size:14.5px">
              <strong>Categories:</strong> {{ teacher.categories_taught or 'Adults' }} ·
              <strong>Groups:</strong> {{ teacher.groups_taught or 'Group 01' }}{% if teacher.telegram_handle %} · <strong>Telegram:</strong> {{ teacher.telegram_handle }}{% endif %}
            </p>
          </div>
        </div>
        <div style="display:flex;gap:10px;flex-wrap:wrap">
          <a class="btn btn-yellow" href="#teacher-profile-editor" style="color:#28104f">👤 Edit My Profile &amp; Telegram ↓</a>
          <a class="btn" href="{{ url_for('public_teacher_profile', username=teacher.username) }}" target="_blank" style="background:rgba(255,255,255,.18);color:#fff;border:1px solid rgba(255,255,255,.35)">🌐 View My Public Student Page ↗</a>
          <a class="btn" href="{{ url_for('teacher_logout') }}" style="background:rgba(255,255,255,.15);color:#fff;border:1px solid rgba(255,255,255,.35)">🚪 Log Out</a>
        </div>
      </div>

      {% if teacher.custom_permissions_note %}
        <div style="margin-top:14px;padding:10px 14px;border-radius:12px;background:rgba(255,222,0,.16);border:1px solid rgba(255,222,0,.45);color:#ffde00;font-size:13.5px;font-weight:750">
          📌 Admin Note / Responsibilities: {{ teacher.custom_permissions_note }}
        </div>
      {% endif %}
    </section>

    <!-- SHAREABLE STUDENT HUB BAR (Clean, No Raw Localhost URL Shown) -->
    <section class="card" style="margin-top:20px;padding:16px 22px;background:linear-gradient(135deg,#faf5ff 0%,#fffdf2 100%);border:2px solid #dfd0f2;display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap">
      <div>
        <strong style="color:#28104f;font-size:15px;display:block">🌐 Your Public Student Hub &amp; QR Page (@{{ teacher.username }})</strong>
        <span style="font-size:13px;color:#5f5270">Students can view your Telegram group, QR code, class announcements, and study links on your public page.</span>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button type="button" class="btn btn-purple" style="padding:8px 14px;min-height:36px;font-size:12.5px" onclick="navigator.clipboard.writeText(window.location.origin + {{ url_for('public_teacher_profile', username=teacher.username)|tojson }}); this.textContent='✓ Page Link Copied!';">📋 Copy My Page Link</button>
        <a class="btn btn-yellow" href="{{ url_for('public_teacher_profile', username=teacher.username) }}" target="_blank" style="padding:8px 14px;min-height:36px;font-size:12.5px;color:#28104f">Open My Student Page ↗</a>
      </div>
    </section>

    <div class="grid" style="grid-template-columns:minmax(0,1.25fr) minmax(340px,0.85fr);gap:22px;margin-top:22px;align-items:start">
      <!-- LEFT: EDIT TEACHER PROFILE, CATEGORIES, GROUPS, TELEGRAM, QR CODE, ANNOUNCEMENTS & LINKS -->
      <section class="card" id="teacher-profile-editor" style="margin:0;border:2px solid #e5d8f4">
        <div class="kicker">👤 MY TEACHER PROFILE SETTINGS</div>
        <h2 style="margin:4px 0 6px">Edit My Profile, Telegram &amp; Class Announcements</h2>
        <p class="muted" style="margin:0 0 16px">Update your personal details, categories, groups, Telegram links, QR code image, announcements, and study resources below.</p>

        {% if not teacher.avatar_image %}
          <div style="margin:0 0 14px;padding:13px 16px;border-radius:14px;background:#fef9c3;border:1.5px solid #facc15;color:#2e1065;font-weight:700;font-size:13.5px">
            📸 <strong>Profile Photo Required:</strong> Please upload your profile photo below and save so your card appears automatically on the ELI Homepage.
          </div>
        {% endif %}
        <form method="post" enctype="multipart/form-data">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="form_action" value="save_profile">

          <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:12px">
            <div class="field" style="margin:0">
              <label>Full Name *</label>
              <input type="text" name="full_name" required value="{{ teacher.full_name }}">
            </div>
            <div class="field" style="margin:0">
              <label>Phone Number</label>
              <input type="tel" name="phone" value="{{ teacher.phone }}">
            </div>
            <div class="field" style="margin:0">
              <label>Personal Telegram Handle / Link (optional)</label>
              <input type="text" name="telegram_handle" value="{{ teacher.telegram_handle or '' }}" placeholder="@prof_username or https://t.me/...">
            </div>
            <div class="field" style="margin:0">
              <label>Telegram Group / Channel Link for Students (optional)</label>
              <input type="text" name="telegram_group_url" value="{{ teacher.telegram_group_url or '' }}" placeholder="https://t.me/+xxxx">
            </div>

            <!-- Upload Telegram QR Code Image (Clean Label — Removed the unwanted sentence!) -->
            <div class="field" style="grid-column:1/-1;margin:0;padding:14px;border-radius:14px;background:#faf7ff;border:1.5px solid #dfd0f2">
              <label style="color:#28104f;font-size:14px">📱 Telegram QR Code Image (optional)</label>
              <input type="file" name="telegram_qr_file" accept="image/png,image/jpeg,image/webp,image/gif" style="background:#fff;padding:8px;border:1px solid #d9d0e9;border-radius:10px;width:100%">
              <input type="hidden" name="remove_qr_image" id="remove-teacher-qr-flag" value="0">
              {% if teacher.telegram_qr_image %}
                <div class="eli-saved-file-notice" style="display:flex;align-items:center;gap:12px;margin-top:10px;padding:10px 12px;border-radius:12px;background:#f0fbf4;border:1.5px solid #bfe6ce">
                  <img src="{{ url_for('static', filename=teacher.telegram_qr_image) }}" alt="Telegram QR" style="width:64px;height:64px;object-fit:contain;border-radius:8px;background:#fff;padding:3px">
                  <div style="flex:1">
                    <strong style="color:#176b3a;font-size:13px;display:block">✓ QR Code Image Attached</strong>
                  </div>
                  <button type="button" class="btn" onclick="document.getElementById('remove-teacher-qr-flag').value='1'; this.closest('.eli-saved-file-notice').style.display='none';" style="padding:6px 10px;min-height:32px;font-size:11.5px;background:#fff0f2;color:#a20a3b">Remove QR</button>
                </div>
              {% endif %}
            </div>

            <!-- Categories Taught (Multi-select — dynamically includes all custom categories) -->
            <div class="field" style="grid-column:1/-1;margin:0;padding:12px 14px;border-radius:14px;background:#fff;border:1.5px solid #e4d6f5">
              <label style="color:#47257A;margin-bottom:6px">Categories You Teach (Select one, two, or more)</label>
              {% set cur_cats = (teacher.categories_taught or 'Adults').split(',') | map('trim') | list %}
              <div style="display:flex;gap:14px;flex-wrap:wrap">
                {% for ck, cv in all_cats.items() %}
                <label style="display:inline-flex;align-items:center;gap:6px;margin:0;font-weight:750;cursor:pointer">
                  <input type="checkbox" name="categories_taught" value="{{ cv.name }}" {% if cv.name in cur_cats or ck in cur_cats %}checked{% endif %} style="width:17px;height:17px;accent-color:#47257A">
                  <span>{{ cv.name }} ({{ cv.age }})</span>
                </label>
                {% endfor %}
              </div>
            </div>

            <!-- Groups Taught (Multi-select — dynamically includes all active Groups) -->
            <div class="field" style="grid-column:1/-1;margin:0;padding:12px 14px;border-radius:14px;background:#fff;border:1.5px solid #e4d6f5">
              <label style="color:#47257A;margin-bottom:6px">Groups You Teach (Select 1 or more Groups)</label>
              {% set cur_grps = (teacher.groups_taught or 'Group 01').split(',') | map('trim') | list %}
              <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:8px">
                {% for glbl in available_group_labels %}
                <label style="display:inline-flex;align-items:center;gap:6px;margin:0;font-weight:750;cursor:pointer;padding:4px 10px;border-radius:8px;background:#f7f2fc;border:1px solid #dfd0f2">
                  <input type="checkbox" name="groups_taught" value="{{ glbl }}" {% if glbl in cur_grps %}checked{% endif %} style="width:16px;height:16px;accent-color:#47257A">
                  <span>👥 {{ glbl }}</span>
                </label>
                {% endfor %}
              </div>
              <input type="text" name="extra_groups" placeholder="Additional groups (e.g. Group 07, Group 08)" style="min-height:36px;padding:6px 11px;font-size:12.5px">
            </div>

            <!-- Levels Taught (Multi-select) -->
            <div class="field" style="grid-column:1/-1;margin:0;padding:12px 14px;border-radius:14px;background:#fff;border:1.5px solid #e4d6f5">
              <label style="color:#47257A;margin-bottom:6px">Levels You Teach</label>
              {% set cur_lvls = (teacher.levels_taught or 'A0, A1, A2, B1, B2, C1').split(',') | map('trim') | list %}
              <div style="display:flex;gap:12px;flex-wrap:wrap">
                {% for lv in ['A0', 'A1', 'A2', 'B1', 'B2', 'C1'] %}
                <label style="display:inline-flex;align-items:center;gap:5px;margin:0;font-weight:750;cursor:pointer">
                  <input type="checkbox" name="levels_taught" value="{{ lv }}" {% if lv in cur_lvls %}checked{% endif %} style="width:16px;height:16px;accent-color:#47257A">
                  <span>{{ lv }}</span>
                </label>
                {% endfor %}
              </div>
            </div>

            <div class="field" style="grid-column:1/-1;margin:0">
              <label>Short Teacher Bio / Welcome Message for Your Students</label>
              <textarea name="bio" rows="2" placeholder="Welcome to my English class at ELI Institute Biskra!">{{ teacher.bio or '' }}</textarea>
            </div>

            <div class="field" style="grid-column:1/-1;margin:0">
              <label>📣 Class Announcement / Homework / Exam Notice for Students</label>
              <textarea name="announcement_text" rows="3" placeholder="Post announcements, homework instructions, or exam dates for your groups...">{{ teacher.announcement_text or '' }}</textarea>
            </div>

            <div class="field" style="grid-column:1/-1;margin:0">
              <label>🔗 Helpful Links &amp; Resources for Students (One link or title + URL per line)</label>
              <textarea name="resource_links" rows="3" placeholder="https://drive.google.com/...&#10;https://quizlet.com/...">{{ teacher.resource_links or '' }}</textarea>
            </div>

            <div class="field" style="margin:0">
              <label>Profile Photo / Avatar * (Required for Homepage Instructor Card)</label>
              <input type="file" name="avatar_file" accept="image/png,image/jpeg,image/webp,image/gif" {% if not teacher.avatar_image %}required{% endif %} style="background:#fff;padding:8px;border:1.5px solid #c4b5fd;border-radius:10px;width:100%">
            </div>
            <div class="field" style="margin:0">
              <label>Email Address</label>
              <input type="email" name="email" value="{{ teacher.email or '' }}">
            </div>
            <div class="field" style="grid-column:1/-1;margin:0;padding:12px 16px;border-radius:14px;background:#faf6ff;border:1.5px solid #dfd0f2">
              <label style="display:flex;align-items:center;gap:10px;margin:0;cursor:pointer;color:#28104f;font-weight:850">
                <input type="checkbox" name="push_notifications_enabled" value="1" {% if teacher.push_notifications_enabled is not defined or teacher.push_notifications_enabled != 0 %}checked{% endif %} style="width:18px;height:18px;accent-color:#47257A">
                <span>🔔 Receive Live Phone &amp; Computer Push Notifications (Messages from Admin, Group &amp; Student Updates)</span>
              </label>
            </div>
          </div>

          <button type="submit" class="btn btn-yellow full" style="margin-top:16px;color:#28104f">💾 Save My Profile Settings ✓</button>
        </form>
      </section>

      <!-- RIGHT: DIRECT CHAT BETWEEN TEACHER & ELI ADMINISTRATION + TELEGRAM SHORTCUT -->
      <section class="card" id="teacher-admin-chat" style="margin:0;padding:0;overflow:hidden;border:2px solid #e5d8f4;display:flex;flex-direction:column">
        <div style="padding:18px 20px;background:linear-gradient(125deg,#28104f,#47257A);color:#fff;display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
          <div>
            <strong style="font-size:16.5px;display:block;color:#fff">💬 Direct Chat with ELI Administration</strong>
            <small style="color:rgba(255,255,255,.85)">Coordinate schedules, rooms, or group updates with Admin</small>
          </div>
          {% if teacher.telegram_handle %}
            {% set tg_clean = teacher.telegram_handle.strip() %}
            {% set tg_href = tg_clean if tg_clean.startswith('http') else 'https://t.me/' ~ tg_clean.lstrip('@') %}
            <a href="{{ tg_href }}" target="_blank" rel="noopener" class="pill" style="background:#0088cc;color:#fff;text-decoration:none;font-weight:850">✈️ My Telegram ↗</a>
          {% endif %}
        </div>

        <div id="teacher-chat-scroll" style="padding:18px;max-height:430px;min-height:280px;overflow-y:auto;display:flex;flex-direction:column;gap:10px;background:#faf7ff">
          {% if admin_chat_messages %}
            {% for m in admin_chat_messages %}
              <div style="max-width:86%;padding:11px 15px;border-radius:16px;font-size:13.5px;line-height:1.5;{{ 'align-self:flex-end;background:linear-gradient(135deg,#47257A,#6a3ab2);color:#fff;border-bottom-right-radius:4px' if m.sender_role == 'teacher' else 'align-self:flex-start;background:#fff;color:#28104f;border:1px solid #dfd2f0;border-bottom-left-radius:4px' }}">
                <div style="font-size:10.5px;font-weight:800;opacity:.84;margin-bottom:3px">
                  {{ '👨‍🏫 You' if m.sender_role == 'teacher' else '🛡️ ELI Admin' }} · {{ m.created_at[5:16] }}
                </div>
                <div style="white-space:pre-line;overflow-wrap:anywhere">{{ m.message_text | eli_chat_format(0) }}</div>
              </div>
            {% endfor %}
          {% else %}
            <p class="muted" style="text-align:center;margin:auto">No messages yet. Send a message to ELI Administration below!</p>
          {% endif %}
        </div>

        <form method="post" style="padding:14px 16px;background:#fff;border-top:1px solid #eadff4;display:flex;gap:8px;align-items:flex-end">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="form_action" value="send_admin_chat">
          <textarea name="message_text" rows="2" required maxlength="1500" placeholder="Write a message to ELI Administration..." style="flex:1;padding:10px 12px;border-radius:12px;border:1.5px solid #dccbf0;font-size:13.5px"></textarea>
          <button type="submit" class="btn btn-yellow" style="min-height:48px;padding:0 18px;color:#28104f">Send ➤</button>
        </form>
      </section>
    </div>
    <script>
      (() => {
        const box = document.getElementById('teacher-chat-scroll');
        if (box) box.scrollTop = box.scrollHeight;
      })();
    </script>

    {% if teacher.perm_view_groups or teacher.perm_manage_meet %}
    <section class="card" style="margin-top:22px">
      <h2>📅 Active Groups &amp; Schedules ({{ groups|length }})</h2>
      {% if groups %}
      <div style="overflow-x:auto">
        <table>
          <thead><tr><th>Group #</th><th>Schedule</th><th>Category &amp; Level</th><th>Days &amp; Time</th><th>Seats</th><th>Google Meet Link (Live)</th></tr></thead>
          <tbody>
            {% for g in groups %}
            <tr>
              <td><span class="pill" style="background:#28104f;color:#ffde00">👥 Group {{ "%02d"|format(g.group_number or 1) }}</span></td>
              <td><strong>{{ g.schedule_label }}</strong><br><small class="muted">{{ g.course_title }}</small></td>
              <td><span class="pill">{{ all_cats[g.category].name if g.category in all_cats else g.category|title }} · {{ g.level }}</span></td>
              <td>{{ g.days }} · {{ g.start_time }}</td>
              <td><strong>{{ g.booked_count }} / {{ g.capacity }}</strong></td>
              <td>
                {% if g.course_type == 'live' and teacher.perm_manage_meet %}
                  <form method="post" style="margin:0;display:flex;gap:6px;align-items:center">
                    <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                    <input type="hidden" name="form_action" value="update_meet">
                    <input type="hidden" name="schedule_id" value="{{ g.id }}">
                    <input type="text" name="meeting_url" value="{{ g.meeting_url or '' }}" placeholder="https://meet.google.com/..." style="min-height:34px;padding:5px 10px;font-size:12.5px;max-width:220px">
                    <button type="submit" class="btn btn-yellow" style="padding:6px 11px;min-height:34px;font-size:12px;color:#28104f">Save</button>
                  </form>
                {% elif g.course_type == 'live' and g.meeting_url %}
                  <a href="{{ g.meeting_url }}" target="_blank" class="contact-link">Join Meet ↗</a>
                {% else %}
                  <span class="muted">In-Class</span>
                {% endif %}
              </td>
            </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
      {% endif %}
    </section>
    {% endif %}

    {% if teacher.perm_view_students or teacher.perm_chat_students %}
    <section class="card" style="margin-top:22px">
      <h2>👩‍🎓 Enrolled Students Roster ({{ students|length }})</h2>
      {% if students %}
      <div style="overflow-x:auto">
        <table>
          <thead><tr><th>Date</th><th>Student Name</th><th>Phone &amp; Email</th><th>Group &amp; Schedule</th><th>Category &amp; Level</th><th>Payment</th></tr></thead>
          <tbody>
            {% for st in students %}
            <tr>
              <td>{{ st.created_at[:10] }}</td>
              <td><strong>{{ st.full_name }}</strong></td>
              <td>{{ st.phone }}{% if st.email %}<br><small class="muted">{{ st.email }}</small>{% endif %}</td>
              <td><span class="pill" style="background:#28104f;color:#ffde00">Group {{ "%02d"|format(st.group_number or 1) }}</span> {{ st.schedule_label }}</td>
              <td>{{ all_cats[st.category].name if st.category in all_cats else st.category|title }} · {{ st.level }}</td>
              <td><span class="pill" style="{{ 'background:#e9f8ef;color:#176b3a' if st.payment_status in ('approved','paid') else 'background:#fff7d6;color:#785d00' }}">{{ 'Paid' if st.payment_status in ('approved','paid') else 'Pending' }}</span></td>
            </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
      {% endif %}
    </section>
    {% endif %}
    """, teacher=teacher, groups=groups, students=students, test_results=test_results, online_courses=online_courses,
       admin_chat_messages=admin_chat_messages, all_cats=all_cats, available_group_labels=available_group_labels,
       public_profile_url=public_profile_url, csrf_token_value=get_csrf_token())
    return page("Teacher Workspace", ws_html)


@app.route("/teacher/profile/<username>")
def public_teacher_profile(username):
    """Public Student-Facing Teacher Space:
    Displays the teacher's bio, categories & groups taught, Telegram Group QR Code,
    announcements, and resource links for their students.
    """
    with get_db() as conn:
        t_row = conn.execute(
            "SELECT * FROM teacher_accounts WHERE LOWER(TRIM(username))=LOWER(?) AND active=1",
            ((username or "").strip(),),
        ).fetchone()
    if not t_row:
        abort(404)
    t = dict(t_row)
    tg_url = (t.get("telegram_group_url") or "").strip()
    if not tg_url and t.get("telegram_handle"):
        th = t["telegram_handle"].strip()
        tg_url = th if th.startswith("http") else f"https://t.me/{th.lstrip('@')}"

    html = render_template_string("""
    <section class="hero" style="max-width:1040px;margin:0 auto 24px;background:linear-gradient(135deg,#28104f 0%,#47257A 58%,#6a3ab2 100%)">
      <div style="display:flex;align-items:center;gap:20px;flex-wrap:wrap">
        {% if t.avatar_image %}
          <img src="{{ t.avatar_image if t.avatar_image.startswith(('data:', 'http://', 'https://', '/')) else url_for('static', filename=t.avatar_image) }}" alt="{{ t.full_name }}" style="width:92px;height:92px;border-radius:24px;object-fit:cover;border:3px solid #ffde00;box-shadow:0 10px 26px rgba(0,0,0,.3)">
        {% else %}
          <div style="width:92px;height:92px;border-radius:24px;background:#ffde00;color:#28104f;display:grid;place-items:center;font-size:38px;font-weight:900;box-shadow:0 10px 26px rgba(0,0,0,.3)">{{ (t.full_name or 'T')[0]|upper }}</div>
        {% endif %}
        <div style="flex:1;min-width:240px">
          <div class="kicker">👨‍🏫 ELI INSTITUTE BISKRA · OFFICIAL INSTRUCTOR SPACE</div>
          <h1 style="margin:4px 0 8px">{{ t.full_name }}</h1>
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            <span class="pill" style="background:#ffde00;color:#28104f;font-weight:900">🎓 {{ t.categories_taught or 'Adults' }}</span>
            <span class="pill" style="background:rgba(255,255,255,.18);color:#fff;font-weight:850">👥 {{ t.groups_taught or 'Group 01' }}</span>
            {% if t.levels_taught %}<span class="pill" style="background:rgba(255,255,255,.14);color:#fff">📊 Levels: {{ t.levels_taught }}</span>{% endif %}
          </div>
          {% if t.bio %}
            <p style="margin:12px 0 0;color:rgba(255,255,255,.92);font-size:15.5px;line-height:1.6">{{ t.bio }}</p>
          {% endif %}
        </div>
      </div>
    </section>

    <div class="grid" style="max-width:1040px;margin:0 auto;grid-template-columns:minmax(280px,0.9fr) minmax(0,1.1fr);gap:24px;align-items:start">
      <!-- Left: Student Telegram Group & QR Code Card -->
      <section class="card" style="margin:0;text-align:center;border:2px solid #dfd0f2;background:linear-gradient(160deg,#ffffff 0%,#faf5ff 100%)">
        <span class="pill" style="background:#0088cc;color:#fff;font-weight:900;margin-bottom:10px">✈️ TELEGRAM CLASS GROUP &amp; QR CODE</span>
        <h2 style="margin:4px 0 8px">Join {{ t.full_name }}'s Telegram Space</h2>
        <p class="muted" style="margin:0 0 18px">Scan the QR code below with your phone camera or Telegram app, or click the button to join your class Telegram channel.</p>

        {% if t.telegram_qr_image %}
          <div style="padding:16px;border-radius:20px;background:#fff;border:2px solid #e5d8f4;display:inline-block;box-shadow:0 12px 30px rgba(40,16,79,.1);margin-bottom:16px">
            <img src="{{ url_for('static', filename=t.telegram_qr_image) }}" alt="Telegram QR Code" style="width:230px;height:230px;object-fit:contain;display:block">
          </div>
        {% else %}
          <div style="padding:28px;border-radius:18px;background:#f7f2fc;color:#6c5882;margin-bottom:14px">
            Your instructor will post the Telegram Group QR code here soon.
          </div>
        {% endif %}

        {% if tg_url %}
          <div>
            <a class="btn full" href="{{ tg_url }}" target="_blank" rel="noopener noreferrer" style="background:#0088cc;color:#fff;font-size:15px">✈️ Join Class on Telegram ↗</a>
          </div>
        {% endif %}
      </section>

      <!-- Right: Class Announcements & Study Links -->
      <div style="display:grid;gap:20px">
        <section class="card" style="margin:0;border:2px solid #e5d8f4">
          <span class="pill" style="background:#28104f;color:#ffde00;margin-bottom:10px">📣 INSTRUCTOR ANNOUNCEMENTS &amp; UPDATES</span>
          <h2 style="margin:4px 0 10px">Class Noticeboard</h2>
          {% if t.announcement_text %}
            <div style="padding:16px 18px;border-radius:16px;background:#faf7ff;border-left:5px solid #47257A;white-space:pre-line;font-size:15px;line-height:1.7;color:#28104f">{{ t.announcement_text | eli_chat_format(0) }}</div>
          {% else %}
            <p class="muted" style="margin:0">No announcements posted yet. Check back for homework, exam dates, and class notes.</p>
          {% endif %}
        </section>

        <section class="card" style="margin:0;border:2px solid #e5d8f4">
          <span class="pill" style="background:#f3ebfc;color:#47257A;margin-bottom:10px">🔗 STUDY RESOURCES &amp; LINKS</span>
          <h2 style="margin:4px 0 10px">Helpful Course Links</h2>
          {% if t.resource_links %}
            <div style="padding:16px 18px;border-radius:16px;background:#faf7ff;white-space:pre-line;font-size:14.5px;line-height:1.8">{{ t.resource_links | eli_chat_format(0) }}</div>
          {% else %}
            <p class="muted" style="margin:0">No external links shared yet.</p>
          {% endif %}
        </section>
      </div>
    </div>
    """, t=t, tg_url=tg_url)
    return page(f"{t['full_name']} · Instructor Hub", html)


@app.route("/teacher/logout")
def teacher_logout():
    session.pop("teacher_account_id", None)
    flash("See you soon!||You have been safely logged out of the Teacher Workspace.", "logout")
    return redirect(url_for("home"))



@app.route("/manifest.webmanifest")
def pwa_manifest_json():
    """Serve PWA Web App Manifest so mobile & desktop users can install ELI Institute and receive native OS notifications."""
    from flask import Response
    manifest = {
        "name": "ELI Institute Biskra — English Beyond Imagination",
        "short_name": "ELI Institute",
        "description": "Official English Courses, Placement Test, Live Google Meet Classes & Student Portal at ELI Institute Biskra.",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#28104f",
        "theme_color": "#28104f",
        "orientation": "portrait-primary",
        "icons": [
            {
                "src": url_for("static", filename="eli-logo.png"),
                "sizes": "192x192",
                "type": "image/png",
                "purpose": "any maskable",
            },
            {
                "src": url_for("static", filename="eli-logo.png"),
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "any maskable",
            },
        ],
    }
    return Response(json.dumps(manifest), mimetype="application/manifest+json")


@app.route("/sw.js")
def service_worker_js():
    """Serve the Service Worker at root scope (/) for native phone & desktop notifications and smooth mobile performance."""
    from flask import Response
    sw_code = """
self.addEventListener('install', event => {
  self.skipWaiting();
});

self.addEventListener('activate', event => {
  event.waitUntil(self.clients.claim());
});

self.addEventListener('notificationclick', event => {
  event.notification.close();
  const targetUrl = (event.notification.data && event.notification.data.url) ? event.notification.data.url : '/';
  event.waitUntil(
    self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(windowClients => {
      for (const client of windowClients) {
        if ('focus' in client) {
          client.navigate(targetUrl);
          return client.focus();
        }
      }
      if (self.clients.openWindow) {
        return self.clients.openWindow(targetUrl);
      }
    })
  );
});
"""
    resp = Response(sw_code.strip(), mimetype="application/javascript")
    resp.headers["Service-Worker-Allowed"] = "/"
    return resp


@app.route("/api/toggle-push-notifications", methods=["POST"])
def api_toggle_push_notifications():
    """Allow Admin, Teacher, or Student to toggle their Live Phone/Desktop Push Notifications ON or OFF with 1 click."""
    role = (request.form.get("role") or "").strip().lower()
    enabled_val = 1 if request.form.get("enabled") == "1" else 0
    scope = (request.form.get("scope") or "personal").strip().lower()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with get_db() as conn:
        if session.get("admin_logged_in") and (role == "admin" or scope == "global"):
            if scope == "global":
                conn.execute("UPDATE push_notification_settings SET global_push_enabled=?, updated_at=? WHERE id=1", (enabled_val, now_str))
            else:
                conn.execute("UPDATE push_notification_settings SET admin_push_enabled=?, updated_at=? WHERE id=1", (enabled_val, now_str))
            conn.commit()
            return {"ok": True, "role": "admin", "enabled": bool(enabled_val)}

        if session.get("teacher_account_id"):
            conn.execute("UPDATE teacher_accounts SET push_notifications_enabled=? WHERE id=?", (enabled_val, session["teacher_account_id"]))
            conn.commit()
            return {"ok": True, "role": "teacher", "enabled": bool(enabled_val)}

        if session.get("student_account_id"):
            conn.execute("UPDATE student_accounts SET push_notifications_enabled=? WHERE id=?", (enabled_val, session["student_account_id"]))
            conn.commit()
            return {"ok": True, "role": "student", "enabled": bool(enabled_val)}

    session["guest_push_enabled"] = enabled_val
    return {"ok": True, "role": "guest", "enabled": bool(enabled_val)}


@app.route("/api/live-notifications")
def api_live_notifications():
    """Real-time JSON feed of notifications for the currently logged-in Admin, Teacher, or Student.
    Powers both the top-of-screen Phone/Computer Push Banner & OS Notification API and the Header Notification Bell.
    """
    try:
        process_due_scheduled_campaigns()
    except Exception:
        pass
    p_cfg = get_push_notification_settings()
    global_on = bool(p_cfg.get("global_push_enabled", 1))
    play_sound = bool(p_cfg.get("play_sound", 1))

    items = []
    unread_count = 0
    role = "guest"
    user_push_on = bool(session.get("guest_push_enabled", 1))
    role_push_allowed = global_on

    with get_db() as conn:
        if session.get("admin_logged_in"):
            role = "admin"
            role_push_allowed = global_on and bool(p_cfg.get("admin_push_enabled", 1))
            user_push_on = role_push_allowed
            unread_count = conn.execute("SELECT COUNT(*) FROM admin_notifications WHERE is_read=0").fetchone()[0]
            rows = conn.execute(
                "SELECT id, message, student_name, course_type, source_table, record_id, is_read, created_at FROM admin_notifications ORDER BY id DESC LIMIT 12"
            ).fetchall()
            for r in rows:
                link_url = url_for("admin") + "#admin-notifications-center"
                if r["source_table"] in ("booking", "online_reg") and r["record_id"]:
                    link_url = url_for("admin_edit_student", source_table=r["source_table"], record_id=r["record_id"])
                elif r["source_table"] == "waiting_list":
                    link_url = url_for("admin") + "#admin-waiting-list"
                elif r["source_table"] == "teacher_account":
                    link_url = url_for("admin_teachers")
                elif r["source_table"] == "certificate_request":
                    link_url = url_for("admin_certificates", req_id=r["record_id"])
                elif r["source_table"] == "contact_inquiry":
                    link_url = url_for("admin_contact_settings") + "#admin-contact-inquiries"
                items.append({
                    "uid": f"adm_{r['id']}",
                    "title": f"🛡️ Admin Alert · {(r['course_type'] or 'ELI').upper()}",
                    "body": r["message"],
                    "url": link_url,
                    "is_unread": not bool(r["is_read"]),
                    "time": (r["created_at"] or "")[:16],
                })

        elif session.get("teacher_account_id"):
            role = "teacher"
            tid = session["teacher_account_id"]
            t_row = conn.execute("SELECT full_name, groups_taught, categories_taught, push_notifications_enabled FROM teacher_accounts WHERE id=?", (tid,)).fetchone()
            t_personal_on = True if (not t_row or t_row["push_notifications_enabled"] is None) else bool(t_row["push_notifications_enabled"])
            role_push_allowed = global_on and bool(p_cfg.get("teacher_push_enabled", 1))
            user_push_on = role_push_allowed and t_personal_on

            unread_msgs = conn.execute(
                "SELECT COUNT(*) FROM teacher_admin_messages WHERE teacher_id=? AND sender_role='admin' AND is_read_by_teacher=0",
                (tid,),
            ).fetchone()[0]
            unread_count = int(unread_msgs or 0)

            msg_rows = conn.execute(
                "SELECT id, sender_name, message_text, is_read_by_teacher, created_at FROM teacher_admin_messages WHERE teacher_id=? AND sender_role='admin' ORDER BY id DESC LIMIT 8",
                (tid,),
            ).fetchall()
            for m in msg_rows:
                items.append({
                    "uid": f"tmsg_{m['id']}",
                    "title": "💬 Message from ELI Administration",
                    "body": m["message_text"][:160],
                    "url": url_for("teacher_portal") + "#teacher-admin-chat",
                    "is_unread": not bool(m["is_read_by_teacher"]),
                    "time": (m["created_at"] or "")[:16],
                })

            # Also include recent student enrollments in the teacher's groups
            if t_row and t_row["groups_taught"]:
                grp_nums = [int(x) for x in re.findall(r"\d+", t_row["groups_taught"])]
                if grp_nums:
                    ph = ",".join("?" for _ in grp_nums)
                    b_rows = conn.execute(
                        f"""SELECT b.id, b.full_name, b.created_at, s.group_number, s.schedule_label, s.level
                            FROM course_bookings b
                            JOIN course_schedules s ON s.id = b.schedule_id
                            WHERE COALESCE(s.group_number, 1) IN ({ph})
                            ORDER BY b.id DESC LIMIT 5""",
                        tuple(grp_nums),
                    ).fetchall()
                    for b in b_rows:
                        items.append({
                            "uid": f"tbook_{b['id']}",
                            "title": f"👩‍🎓 New Student in Group {int(b['group_number'] or 1):02d} ({b['level']})",
                            "body": f"{b['full_name']} enrolled in {b['schedule_label']}.",
                            "url": url_for("teacher_portal"),
                            "is_unread": False,
                            "time": (b["created_at"] or "")[:16],
                        })

        elif session.get("student_account_id"):
            role = "student"
            sid = session["student_account_id"]
            s_row = conn.execute("SELECT full_name, push_notifications_enabled FROM student_accounts WHERE id=?", (sid,)).fetchone()
            s_personal_on = True if (not s_row or s_row["push_notifications_enabled"] is None) else bool(s_row["push_notifications_enabled"])
            role_push_allowed = global_on and bool(p_cfg.get("student_push_enabled", 1))
            user_push_on = role_push_allowed and s_personal_on

            unread_msgs = conn.execute(
                """SELECT COUNT(*) FROM student_messages
                   WHERE sender_role='admin' AND is_read_by_student=0
                     AND (student_account_id=?
                          OR booking_id IN (SELECT id FROM course_bookings WHERE student_account_id=?)
                          OR online_reg_id IN (SELECT id FROM online_course_registrations WHERE student_account_id=?))""",
                (sid, sid, sid),
            ).fetchone()[0]
            unread_count = int(unread_msgs or 0)

            msg_rows = conn.execute(
                """SELECT id, booking_id, online_reg_id, sender_name, message_text, is_read_by_student, created_at
                   FROM student_messages
                   WHERE sender_role='admin'
                     AND (student_account_id=?
                          OR booking_id IN (SELECT id FROM course_bookings WHERE student_account_id=?)
                          OR online_reg_id IN (SELECT id FROM online_course_registrations WHERE student_account_id=?))
                   ORDER BY id DESC LIMIT 10""",
                (sid, sid, sid),
            ).fetchall()
            for m in msg_rows:
                msg_low = (m["message_text"] or "").lower()
                is_approval_notice = any(k in msg_low for k in ("approved", "unlocked", "paid", "confirmed", "congratulations", "complete"))
                if m["booking_id"]:
                    if is_approval_notice:
                        target_u = url_for("registration_success_page", source_table="booking", record_id=m["booking_id"])
                    else:
                        target_u = url_for("student_booking_detail", booking_id=m["booking_id"]) + "#course-chat-box"
                elif m["online_reg_id"]:
                    if is_approval_notice:
                        target_u = url_for("registration_success_page", source_table="online_reg", record_id=m["online_reg_id"])
                    else:
                        reg_r = conn.execute("SELECT course_id FROM online_course_registrations WHERE id=?", (m["online_reg_id"],)).fetchone()
                        target_u = url_for("managed_course_detail", course_id=reg_r["course_id"]) if reg_r else url_for("student_account")
                else:
                    target_u = url_for("student_account")
                items.append({
                    "uid": f"smsg_{m['id']}",
                    "title": "💬 ELI Administration · Course Update",
                    "body": m["message_text"][:165],
                    "url": target_u,
                    "is_unread": not bool(m["is_read_by_student"]),
                    "time": (m["created_at"] or "")[:16],
                })

            # Also notify student when their teacher posts a class announcement on their Group
            stu_grps = [
                f"Group {int(r['gn'] or 1):02d}"
                for r in conn.execute(
                    """SELECT DISTINCT COALESCE(s.group_number, 1) AS gn
                       FROM course_bookings b
                       JOIN course_schedules s ON s.id = b.schedule_id
                       WHERE b.student_account_id=?""",
                    (sid,),
                ).fetchall()
            ]
            if stu_grps:
                t_anns = conn.execute(
                    "SELECT id, full_name, username, groups_taught, announcement_text FROM teacher_accounts WHERE active=1 AND TRIM(COALESCE(announcement_text, '')) != '' ORDER BY id DESC LIMIT 6"
                ).fetchall()
                for ta in t_anns:
                    if any(g.lower() in (ta["groups_taught"] or "").lower() for g in stu_grps):
                        items.append({
                            "uid": f"tann_{ta['id']}_{len(ta['announcement_text'])}",
                            "title": f"👨‍🏫 Class Notice from {ta['full_name']}",
                            "body": ta["announcement_text"][:150],
                            "url": url_for("public_teacher_profile", username=ta["username"]),
                            "is_unread": False,
                            "time": "Class Update",
                        })

    return {
        "ok": True,
        "role": role,
        "global_push_enabled": global_on,
        "role_push_allowed": role_push_allowed,
        "push_enabled": user_push_on,
        "play_sound": play_sound,
        "unread_count": unread_count,
        "items": items[:10],
    }


@app.route("/api/notifications/mark-read", methods=["POST"])
def api_mark_notification_read():
    """Mark a single notification as read when the user clicks the 'Read' button in the header bell dropdown."""
    uid = (request.form.get("uid") or "").strip()
    if not uid or "_" not in uid:
        return {"ok": False}, 400
    prefix, raw_id = uid.split("_", 1)
    if not raw_id.isdigit():
        return {"ok": False}, 400
    rec_id = int(raw_id)

    with get_db() as conn:
        if prefix == "adm" and session.get("admin_logged_in"):
            conn.execute("UPDATE admin_notifications SET is_read=1 WHERE id=?", (rec_id,))
            conn.commit()
            rem = conn.execute("SELECT COUNT(*) FROM admin_notifications WHERE is_read=0").fetchone()[0]
            return {"ok": True, "unread_count": int(rem or 0)}

        if prefix == "smsg" and session.get("student_account_id"):
            sid = session["student_account_id"]
            conn.execute(
                """UPDATE student_messages SET is_read_by_student=1
                   WHERE id=? AND (student_account_id=?
                     OR booking_id IN (SELECT id FROM course_bookings WHERE student_account_id=?)
                     OR online_reg_id IN (SELECT id FROM online_course_registrations WHERE student_account_id=?))""",
                (rec_id, sid, sid, sid),
            )
            conn.commit()
            return {"ok": True}

        if prefix == "tmsg" and session.get("teacher_account_id"):
            tid = session["teacher_account_id"]
            conn.execute(
                "UPDATE teacher_admin_messages SET is_read_by_teacher=1 WHERE id=? AND teacher_id=?",
                (rec_id, tid),
            )
            conn.commit()
            return {"ok": True}

    return {"ok": False}, 403


@app.route("/registration-success/<source_table>/<int:record_id>")
def registration_success_page(source_table, record_id):
    """Clean, classic English Congratulations & Registration Confirmation page for:
    - In-Class (Paid via Card vs. In-Person Pending -> Paid)
    - Online Courses (Paid via Card -> Direct Course Button vs. In-Person Pending -> Paid)
    - Live Courses (Paid via Card -> Direct Live Course Room Button vs. In-Person Pending -> Paid)
    """
    if source_table not in {"booking", "online_reg"}:
        abort(404)

    with get_db() as conn:
        if source_table == "booking":
            row = conn.execute(
                """SELECT b.*, s.group_number, s.course_title, s.schedule_label, s.level, s.days,
                          s.start_date, s.start_time, s.end_time, s.category, s.course_type,
                          s.schedule_kind, s.classroom, s.teacher_name,
                          a.contact_email AS acct_email
                   FROM course_bookings b
                   JOIN course_schedules s ON s.id = b.schedule_id
                   LEFT JOIN student_accounts a ON a.id = b.student_account_id
                   WHERE b.id = ?""",
                (record_id,),
            ).fetchone()
            if not row:
                abort(404)
            rec = dict(row)
            # Security: allow owner student, admin, or just-registered session token
            is_owner = (
                session.get("admin_logged_in")
                or (session.get("student_account_id") and rec.get("student_account_id") == session.get("student_account_id"))
                or (session.get("recent_reg_token") == f"booking:{record_id}")
            )
            if not is_owner:
                return redirect(url_for("student_login", next=url_for("registration_success_page", source_table=source_table, record_id=record_id)))

            raw_type = str(rec.get("course_type") or "in-class").strip().lower()
            track = "live" if raw_type == "live" else ("online" if raw_type == "online" else "in-class")
            student_name = rec.get("full_name") or "Student"
            first_name = student_name.strip().split()[0]
            student_email = (rec.get("email") or rec.get("acct_email") or "").strip()
            has_email = bool(student_email and "@" in student_email)
            is_paid = str(rec.get("payment_status") or "").strip().lower() in {"approved", "paid"}
            pay_method = str(rec.get("payment_method") or "in_person").strip().lower()
            is_in_person_pending = (not is_paid) and (pay_method == "in_person")
            course_name = f"Group {int(rec.get('group_number') or 1):02d} — {rec.get('schedule_label') or rec.get('course_title') or 'English Course'}"
            schedule_summary = f"Level {rec.get('level') or 'A0'} · {rec.get('days') or 'Flexible Days'} · {rec.get('start_time') or ''}"
            has_student_account = bool(rec.get("student_account_id"))

            dashboard_url = url_for("student_account") if has_student_account else url_for("home")
            chat_url = url_for("student_booking_detail", booking_id=record_id) + "#course-chat-box" if has_student_account else url_for("contact")
            course_url = url_for("student_booking_detail", booking_id=record_id) if track == "live" else ""

        else:
            row = conn.execute(
                """SELECT r.*, a.full_name, a.contact_email AS acct_email,
                          c.id AS mc_id, c.title AS course_title, c.required_level
                   FROM online_course_registrations r
                   JOIN student_accounts a ON a.id = r.student_account_id
                   JOIN managed_courses c ON c.id = r.course_id
                   WHERE r.id = ?""",
                (record_id,),
            ).fetchone()
            if not row:
                abort(404)
            rec = dict(row)
            is_owner = (
                session.get("admin_logged_in")
                or (session.get("student_account_id") and rec.get("student_account_id") == session.get("student_account_id"))
                or (session.get("recent_reg_token") == f"online_reg:{record_id}")
            )
            if not is_owner:
                return redirect(url_for("student_login", next=url_for("registration_success_page", source_table=source_table, record_id=record_id)))

            track = "online"
            student_name = rec.get("full_name") or "Student"
            first_name = student_name.strip().split()[0]
            student_email = (rec.get("contact_email") or rec.get("acct_email") or "").strip()
            has_email = bool(student_email and "@" in student_email)
            is_paid = str(rec.get("payment_status") or "").strip().lower() in {"approved", "paid"}
            pay_method = str(rec.get("payment_method") or "in_person").strip().lower()
            is_in_person_pending = (not is_paid) and (pay_method == "in_person")
            course_name = rec.get("course_title") or "Online English Course"
            schedule_summary = f"Level {rec.get('level') or rec.get('required_level') or 'A0'} · Self-Paced Online Course"
            has_student_account = True

            dashboard_url = url_for("student_account")
            chat_url = url_for("online_course_learn", course_id=rec["mc_id"]) if is_paid else url_for("managed_course_detail", course_id=rec["mc_id"])
            course_url = url_for("online_course_learn", course_id=rec["mc_id"]) if is_paid else ""

    content = render_template_string("""
    <style>
      .eli-congrats-shell {
        max-width: 740px;
        margin: 28px auto 48px;
        padding: clamp(28px, 4.5vw, 48px) clamp(22px, 4vw, 44px);
        border-radius: 28px;
        background: linear-gradient(155deg, #ffffff 0%, #faf6ff 100%);
        border: 2px solid #e6d8f6;
        box-shadow: 0 22px 54px rgba(40, 16, 79, 0.12);
        text-align: center;
        position: relative;
        overflow: hidden;
      }
      .eli-congrats-shell::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 6px;
        background: linear-gradient(90deg, #47257A, #ffde00, #47257A);
      }
      .eli-congrats-crest {
        width: 76px;
        height: 76px;
        margin: 0 auto 16px;
        border-radius: 22px;
        background: #ffffff;
        border: 2.5px solid #ffde00;
        padding: 8px;
        display: grid;
        place-items: center;
        box-shadow: 0 12px 28px rgba(40, 16, 79, 0.14);
      }
      .eli-congrats-crest img {
        width: 100%;
        height: 100%;
        object-fit: contain;
      }
      .eli-congrats-badge {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 6px 16px;
        border-radius: 999px;
        font-size: 11.5px;
        font-weight: 900;
        letter-spacing: 0.9px;
        text-transform: uppercase;
        margin-bottom: 14px;
      }
      .eli-congrats-badge.is-paid {
        background: #e9f8ef;
        color: #176b3a;
        border: 1px solid #bfe6ce;
      }
      .eli-congrats-badge.is-pending {
        background: #fff8db;
        color: #705300;
        border: 1px solid #f7dc79;
      }
      .eli-congrats-shell h1 {
        font-family: Georgia, serif;
        color: #28104f;
        font-size: clamp(26px, 3.6vw, 38px);
        line-height: 1.2;
        margin: 0 0 12px;
      }
      .eli-congrats-lead {
        font-size: 16px;
        line-height: 1.7;
        color: #4b3d5e;
        max-width: 580px;
        margin: 0 auto 20px;
      }
      .eli-congrats-course-pill {
        display: inline-block;
        padding: 12px 20px;
        border-radius: 16px;
        background: #f5effc;
        border: 1px solid #e2d4f3;
        margin-bottom: 20px;
      }
      .eli-congrats-course-pill strong {
        display: block;
        color: #28104f;
        font-size: 15.5px;
      }
      .eli-congrats-course-pill small {
        display: block;
        color: #6c5b80;
        font-size: 13px;
        margin-top: 3px;
      }
      .eli-congrats-note {
        max-width: 560px;
        margin: 0 auto 24px;
        padding: 14px 18px;
        border-radius: 15px;
        background: #fffdf4;
        border: 1.5px solid #f5df82;
        color: #422e00;
        font-size: 14px;
        line-height: 1.6;
      }
      .eli-congrats-actions {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 12px;
        flex-wrap: wrap;
        margin-top: 8px;
      }
      html[data-theme="dark"] .eli-congrats-shell {
        background: linear-gradient(155deg, #351b59 0%, #281245 100%) !important;
        border-color: #6b42a1 !important;
      }
      html[data-theme="dark"] .eli-congrats-shell h1,
      html[data-theme="dark"] .eli-congrats-course-pill strong {
        color: #ffffff !important;
      }
      html[data-theme="dark"] .eli-congrats-lead,
      html[data-theme="dark"] .eli-congrats-course-pill small {
        color: #e6daf8 !important;
      }
      html[data-theme="dark"] .eli-congrats-course-pill {
        background: rgba(255,255,255,0.08) !important;
        border-color: #6b42a1 !important;
      }
    </style>

    <section class="eli-congrats-shell">
      <div class="eli-congrats-crest">
        <img src="{{ url_for('static', filename='eli-logo.png') }}" alt="ELI Institute">
      </div>

      {% if is_paid %}
        <span class="eli-congrats-badge is-paid">✓ Registration &amp; Payment Confirmed</span>
        <h1>Congratulations, {{ first_name }}!</h1>
        <p class="eli-congrats-lead">
          You have successfully registered and confirmed your enrollment at <strong>ELI Institute</strong>. Your place is officially secured and ready!
        </p>
      {% else %}
        <span class="eli-congrats-badge is-pending">✦ Seat Reserved · In-Person Payment</span>
        <h1>Congratulations, {{ first_name }}!</h1>
        <p class="eli-congrats-lead">
          Your registration has been successfully recorded. Please visit <strong>ELI Institute</strong> as soon as possible to complete your registration and payment at reception.
        </p>
      {% endif %}

      <div class="eli-congrats-course-pill">
        <strong>{{ course_name }}</strong>
        <small>{{ schedule_summary }}</small>
      </div>

      {% if is_paid %}
        {% if has_email %}
          <div class="eli-congrats-note">
            ✉️ Please check your email inbox (<strong>{{ student_email }}</strong>) — we have sent your official confirmation message with your schedule details and next steps.
          </div>
        {% endif %}
      {% else %}
        <div class="eli-congrats-note">
          🏫 Visit <strong>ELI Institute (Biskra)</strong> soon to finalize your registration.
          {% if has_email %}
            As soon as your payment is completed at the institute, you will receive a confirmation email at <strong>{{ student_email }}</strong> and a notification right here on the website.
          {% else %}
            As soon as your payment is completed at the institute, your enrollment will be activated immediately.
          {% endif %}
        </div>
      {% endif %}

      <div class="eli-congrats-actions">
        {% if is_paid and track == 'online' and course_url %}
          <a class="btn btn-yellow" href="{{ course_url }}">Open My Online Course →</a>
        {% elif is_paid and track == 'live' and course_url %}
          <a class="btn btn-yellow" href="{{ course_url }}">Open Live Course Room →</a>
        {% endif %}

        {% if has_student_account %}
          <a class="btn {{ 'btn-purple' if (is_paid and course_url) else 'btn-yellow' }}" href="{{ dashboard_url }}">Go to My Dashboard</a>
          {% if track != 'online' %}
            <a class="btn btn-purple" href="{{ chat_url }}">Open Course &amp; Chat</a>
          {% endif %}
        {% else %}
          <a class="btn btn-yellow" href="{{ url_for('home') }}">Back to Home →</a>
          <a class="btn btn-purple" href="{{ url_for('contact') }}">Contact ELI Institute</a>
        {% endif %}
      </div>
    </section>
    """,
        first_name=first_name,
        student_email=student_email,
        has_email=has_email,
        is_paid=is_paid,
        is_in_person_pending=is_in_person_pending,
        track=track,
        course_name=course_name,
        schedule_summary=schedule_summary,
        has_student_account=has_student_account,
        dashboard_url=dashboard_url,
        chat_url=chat_url,
        course_url=course_url,
    )
    return page("Registration Confirmed · ELI Institute", content)


def _apply_dynamic_contact(text, cfg):
    """Replace hardcoded legacy contact details or placeholders with live Contact Settings from Admin."""
    if not text:
        return ""
    p1 = (cfg.get("phone1") or "").strip()
    p2 = (cfg.get("phone2") or "").strip()
    phones_en = f"{p1} / {p2}" if (p1 and p2) else (p1 or p2)
    phones_ar = f"{p1} / {p2}" if (p1 and p2) else (p1 or p2)
    email = (cfg.get("contact_email") or "contact@elibiskra.dz").strip()
    addr_parts = [cfg.get("address_line1") or "", cfg.get("address_line2") or "", cfg.get("city_country") or ""]
    addr = ", ".join([a.strip() for a in addr_parts if a and a.strip()])

    replacements = {
        "{phone1}": p1,
        "{phone2}": p2,
        "{phones}": phones_en,
        "{email}": email,
        "{address}": addr,
        "06 59 72 08 21 / 05 55 07 55 30": phones_en,
        "06 59 72 08 21": p1 or "06 59 72 08 21",
        "05 55 07 55 30": p2 or p1 or "05 55 07 55 30",
        "contact@elibiskra.dz": email,
        "Eldhalaa, Biskra, Algeria": addr or "Eldhalaa, Biskra, Algeria",
    }
    out = str(text)
    for k, v in replacements.items():
        if v:
            out = out.replace(k, v)
    return out


@app.route("/terms-and-privacy")
def terms_privacy():
    """Bilingual (English & Arabic) Terms of Service & Privacy Policy editable from Admin Dashboard."""
    cfg = get_contact_settings()
    raw_legal = dict(get_legal_pages_settings())
    for k in ("en_terms_body", "en_privacy_body", "ar_terms_body", "ar_privacy_body", "hero_subtitle"):
        raw_legal[k] = _apply_dynamic_contact(raw_legal.get(k, ""), cfg)
    legal = raw_legal
    content = render_template_string("""
    <style>
      .eli-legal-hero{position:relative;overflow:hidden;padding:clamp(34px,4.5vw,56px) clamp(22px,4vw,48px)!important;background:linear-gradient(125deg,#240d47 0%,#47257A 58%,#673ab7 100%);border-radius:26px;text-align:center;box-shadow:0 20px 50px rgba(40,16,79,.22)}
      .eli-legal-pill{display:inline-flex;align-items:center;gap:8px;padding:7px 16px;border-radius:999px;background:rgba(255,255,255,.14);border:1px solid rgba(255,222,0,.5);color:#ffde00;font-size:11px;font-weight:900;letter-spacing:1.3px;text-transform:uppercase;margin-bottom:12px}
      .eli-legal-tabs{display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin:22px auto 10px}
      .eli-legal-tab{padding:10px 20px;border-radius:999px;border:1.5px solid #dfd0f2;background:#fff;color:#47257A;font:inherit;font-size:13.5px;font-weight:850;cursor:pointer;transition:all .2s ease}
      .eli-legal-tab.is-active{background:linear-gradient(135deg,#47257A,#6a3ab2);color:#fff;border-color:transparent;box-shadow:0 6px 18px rgba(71,37,122,.24)}
      .eli-legal-grid{max-width:1120px;margin:18px auto 42px;display:grid;gap:22px}
      .eli-legal-card{padding:clamp(22px,3.5vw,36px);border-radius:24px;background:#fff;border:1.5px solid #e6daf5;box-shadow:0 12px 32px rgba(48,16,91,.06)}
      .eli-legal-card h2{margin:0 0 12px;color:#28104f;font-size:clamp(22px,2.5vw,28px)}
      .eli-legal-body{color:#4d415e;font-size:15px;line-height:1.85;white-space:pre-line}
      .eli-legal-ar{direction:rtl;text-align:right;font-family:'Segoe UI',Tahoma,Arial,sans-serif}
      .eli-legal-id-box{padding:16px 20px;border-radius:16px;background:#faf6ff;border:1.5px solid #e2d2f5;margin:12px 0 18px;font-size:14px;line-height:1.7;color:#28104f}
      html[data-theme="dark"] .eli-legal-card{background:linear-gradient(145deg,#371b5c 0%,#2d144d 100%)!important;border-color:#6e45a8!important}
      html[data-theme="dark"] .eli-legal-card h2,html[data-theme="dark"] .eli-legal-body{color:#f5eeff!important}
      html[data-theme="dark"] .eli-legal-id-box{background:#281144!important;border-color:#633b99!important;color:#fff!important}
    </style>

    <section class="hero page-intro eli-legal-hero">
      <span class="eli-legal-pill">{{ legal.hero_badge }}</span>
      <h1>{{ legal.hero_title }}</h1>
      <p>{{ legal.hero_subtitle }}</p>
      {% if admin_logged_in %}
        <div class="actions" style="margin-top:16px;justify-content:center">
          <a class="btn btn-yellow" href="{{ url_for('admin_legal_settings') }}" style="color:#28104f">✏️ Edit Terms &amp; Privacy Policy in Admin →</a>
          <a class="btn" href="/admin/contact" style="background:rgba(255,255,255,0.16);color:#fff;border:1.5px solid rgba(255,255,255,0.45)">📞 Edit Phone, Email &amp; Address →</a>
        </div>
      {% endif %}
    </section>

    <div class="eli-legal-tabs" role="tablist">
      <button type="button" class="eli-legal-tab is-active" onclick="window.setLegalView('both', this)">🌐 English &amp; العربية (Both)</button>
      <button type="button" class="eli-legal-tab" onclick="window.setLegalView('en', this)">🇬🇧 English Only</button>
      <button type="button" class="eli-legal-tab" onclick="window.setLegalView('ar', this)">🇩🇿 النسخة العربية فقط</button>
    </div>

    <div class="eli-legal-grid">
      <!-- ENGLISH VERSION -->
      {% if legal.show_legal_en is not defined or legal.show_legal_en %}
      <section class="eli-legal-card" id="legal-en-block">
        <h2>{{ legal.en_terms_heading }}</h2>
        {% if legal.show_legal_id_box is not defined or legal.show_legal_id_box %}
        <div class="eli-legal-id-box">
          <strong>Service Provider Identification:</strong><br>
          • <strong>Institution:</strong> {{ legal.en_id_institution or 'ELI Institute (English Language Institute — Elibiskra)' }}<br>
          • <strong>Address:</strong> {{ legal.en_id_address or (cfg.address_line1 ~ (', ' ~ cfg.address_line2 if cfg.address_line2 else '') ~ ', ' ~ cfg.city_country) }}<br>
          • <strong>Direct Phone:</strong> {{ legal.en_id_phones or (cfg.phone1 ~ (' / ' ~ cfg.phone2 if cfg.phone2 else '')) }}<br>
          • <strong>Official Email:</strong> {{ legal.en_id_email or cfg.contact_email or 'contact@elibiskra.dz' }}
        </div>
        {% endif %}
        <div class="eli-legal-body">{{ legal.en_terms_body }}</div>

        <hr style="border:0;border-top:1px solid #eadff4;margin:26px 0">

        <h2>{{ legal.en_privacy_heading }}</h2>
        <div class="eli-legal-body">{{ legal.en_privacy_body }}</div>
      </section>
      {% endif %}

      <!-- ARABIC VERSION -->
      {% if legal.show_legal_ar is not defined or legal.show_legal_ar %}
      <section class="eli-legal-card eli-legal-ar" id="legal-ar-block">
        <h2>{{ legal.ar_terms_heading }}</h2>
        {% if legal.show_legal_id_box is not defined or legal.show_legal_id_box %}
        <div class="eli-legal-id-box">
          <strong>التعريف بالمؤسسة المقدمة للخدمة:</strong><br>
          • <strong>المؤسسة:</strong> {{ legal.ar_id_institution or 'معهد إيلي لتعليم اللغة الإنجليزية (ELI Institute — Elibiskra)' }}<br>
          • <strong>العنوان:</strong> {{ legal.ar_id_address or (cfg.address_line1 ~ ('، ' ~ cfg.address_line2 if cfg.address_line2 else '') ~ '، ' ~ cfg.city_country) }}<br>
          • <strong>أرقام الهاتف المباشرة:</strong> {{ legal.ar_id_phones or (cfg.phone1 ~ (' / ' ~ cfg.phone2 if cfg.phone2 else '')) }}<br>
          • <strong>البريد الإلكتروني الرسمي:</strong> {{ legal.ar_id_email or cfg.contact_email or 'contact@elibiskra.dz' }}
        </div>
        {% endif %}
        <div class="eli-legal-body">{{ legal.ar_terms_body }}</div>

        <hr style="border:0;border-top:1px solid #eadff4;margin:26px 0">

        <h2>{{ legal.ar_privacy_heading }}</h2>
        <div class="eli-legal-body">{{ legal.ar_privacy_body }}</div>
      </section>
      {% endif %}
    </div>

    <div style="text-align:center;margin-bottom:32px">
      <a class="btn btn-purple" href="{{ url_for('home') }}">← Back to Home</a>
      <a class="btn btn-yellow" href="{{ url_for('contact') }}" style="margin-left:8px">Contact ELI Administration →</a>
    </div>

    <script>
      window.setLegalView = function(mode, btn) {
        document.querySelectorAll('.eli-legal-tab').forEach(b => b.classList.remove('is-active'));
        if (btn) btn.classList.add('is-active');
        const enB = document.getElementById('legal-en-block');
        const arB = document.getElementById('legal-ar-block');
        if (enB) enB.style.display = (mode === 'ar') ? 'none' : '';
        if (arB) arB.style.display = (mode === 'en') ? 'none' : '';
      };
    </script>
    """, cfg=cfg, legal=legal, admin_logged_in=bool(session.get("admin_logged_in")))
    return page("Terms of Service & Privacy Policy", content)


@app.route("/qr")
def site_qr_code():
    """Dynamically generate a branded PNG QR code for whichever deployment URL is serving the app."""
    import io
    import qrcode
    from flask import request, send_file

    target_url = (request.args.get("url") or request.host_url or "").strip()
    if not target_url.startswith(("http://", "https://")):
        target_url = request.host_url

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=2,
    )
    qr.add_data(target_url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="#28104f", back_color="#ffffff")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    as_attachment = request.args.get("download") == "1"
    return send_file(
        buf,
        mimetype="image/png",
        as_attachment=as_attachment,
        download_name="eli_institute_qr.png",
    )
