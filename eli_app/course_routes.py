"""Course discovery, schedule filtering, and student booking routes."""
from .core import *  # noqa: F401,F403

COURSE_TYPES = {
    "online": "Online Courses",
    "live": "Live Courses",
    "in-class": "In-Class Courses",
}
START_LEVELS = {"adults": "A0", "teens": "A0", "kids": "A0"}
CEFR_LEVELS = ["A0", "A1", "A2", "B1", "B2", "C1"]

JOURNEY_LUXURY_CSS = """
<style>
  /* ELI Luxury Step Progress Stepper */
  .eli-journey-stepper {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    margin: 0 auto 24px;
    max-width: 880px;
  }
  .eli-step-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 16px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 850;
    letter-spacing: 0.5px;
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.24);
    color: rgba(255, 255, 255, 0.82);
    backdrop-filter: blur(8px);
  }
  .eli-step-pill.is-done {
    background: rgba(34, 197, 94, 0.22);
    border-color: rgba(134, 239, 172, 0.55);
    color: #dcfce7;
  }
  .eli-step-pill.is-current {
    background: var(--yellow, #ffde00);
    border-color: var(--yellow, #ffde00);
    color: #28104f;
    box-shadow: 0 6px 20px rgba(255, 222, 0, 0.35);
    transform: translateY(-1px);
  }
  .eli-step-num-dot {
    width: 22px;
    height: 22px;
    border-radius: 50%;
    display: inline-grid;
    place-items: center;
    background: rgba(40, 16, 79, 0.22);
    font-size: 11px;
    font-weight: 900;
  }
  .eli-step-pill.is-current .eli-step-num-dot {
    background: #28104f;
    color: var(--yellow, #ffde00);
  }
  .eli-step-connector {
    width: 24px;
    height: 2px;
    background: rgba(255, 255, 255, 0.28);
    border-radius: 99px;
  }

  /* Upgraded Compact Hero Banner for Journey Pages */
  .eli-journey-hero {
    position: relative;
    isolation: isolate;
    overflow: hidden;
    padding: clamp(22px, 3vw, 34px) clamp(18px, 3vw, 38px) !important;
    background: linear-gradient(125deg, #220b42 0%, #47257A 54%, #6a3ab2 100%);
    border-radius: 24px;
    box-shadow: 0 18px 44px rgba(40, 16, 79, 0.22);
    text-align: center;
  }
  .eli-journey-hero h1 {
    font-size: clamp(26px, 3.2vw, 40px) !important;
    margin: 6px 0 8px !important;
  }
  .eli-journey-hero p {
    font-size: clamp(14.5px, 1.15vw, 17px) !important;
    margin: 0 auto !important;
    max-width: 680px;
    line-height: 1.55 !important;
  }
  .eli-journey-stepper {
    margin: 0 auto 14px !important;
    gap: 8px !important;
  }
  .eli-journey-orb {
    position: absolute;
    border-radius: 50%;
    filter: blur(54px);
    opacity: 0.38;
    pointer-events: none;
    z-index: -1;
    animation: eliJourneyOrbFloat 9s ease-in-out infinite alternate;
  }
  .eli-journey-orb.orb-1 {
    width: 240px;
    height: 240px;
    top: -80px;
    left: -60px;
    background: radial-gradient(circle, #ffde00, transparent 70%);
  }
  .eli-journey-orb.orb-2 {
    width: 280px;
    height: 280px;
    bottom: -100px;
    right: -50px;
    background: radial-gradient(circle, #f20b59, #a569ff, transparent 70%);
    animation-delay: -4s;
  }
  @keyframes eliJourneyOrbFloat {
    0% { transform: translate3d(0, 0, 0) scale(1); }
    100% { transform: translate3d(24px, 18px, 0) scale(1.12); }
  }

  /* 1. Starting Point Luxury Compact Cards (Fits on Screen Without Scrolling) */
  .eli-pro-start-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 22px;
    max-width: 1080px;
    margin: 18px auto 14px;
    align-items: stretch;
  }
  .eli-pro-start-card {
    position: relative;
    overflow: hidden;
    border-radius: 22px;
    background: linear-gradient(155deg, #ffffff 0%, #faf6ff 100%);
    border: 2px solid #e6daf5;
    box-shadow: 0 12px 32px rgba(45, 18, 82, 0.08);
    display: flex;
    flex-direction: column;
    transition: transform 0.34s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.34s ease, border-color 0.3s ease;
  }
  .eli-pro-start-card:hover {
    transform: translateY(-6px);
    border-color: #6b3fa0;
    box-shadow: 0 22px 46px rgba(45, 18, 82, 0.16);
  }
  .eli-pro-start-card.is-featured-test {
    border-color: rgba(71, 37, 122, 0.38);
  }
  .eli-pro-start-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    flex-wrap: wrap;
    padding: 11px 18px 9px;
    background: linear-gradient(135deg, #f6f0fd 0%, #fffdf2 100%);
    border-bottom: 1px solid #ede3f8;
  }
  .eli-pro-start-media {
    position: relative;
    height: 116px;
    background: linear-gradient(180deg, #ffffff 0%, #fcfaff 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 8px 18px;
    overflow: hidden;
    border-bottom: 1px solid #f0e8fa;
  }
  .eli-pro-start-media img {
    width: auto;
    height: 100%;
    max-width: 175px;
    object-fit: contain;
    filter: drop-shadow(0 6px 14px rgba(45, 18, 82, 0.10));
    transition: transform 0.5s cubic-bezier(0.22, 1, 0.36, 1);
  }
  .eli-pro-start-card:hover .eli-pro-start-media img {
    transform: scale(1.07) translateY(-2px);
  }
  .eli-pro-start-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 5px 12px;
    border-radius: 999px;
    background: #28104f;
    color: var(--yellow, #ffde00);
    font-size: 10.5px;
    font-weight: 900;
    letter-spacing: 0.7px;
    text-transform: uppercase;
    box-shadow: 0 3px 10px rgba(40, 16, 79, 0.14);
  }
  .eli-pro-start-time {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 4px 11px;
    border-radius: 999px;
    background: #ffffff;
    border: 1px solid #e5d8f4;
    color: #47257A;
    font-size: 11px;
    font-weight: 850;
    box-shadow: 0 2px 8px rgba(40, 16, 79, 0.06);
  }
  .eli-pro-start-body {
    padding: 16px 22px 18px;
    display: flex;
    flex-direction: column;
    flex: 1;
  }
  .eli-pro-start-body h2 {
    margin: 0 0 6px;
    color: #28104f;
    font-size: clamp(20px, 2vw, 24px);
    line-height: 1.22;
  }
  .eli-pro-start-body p {
    margin: 0 0 12px;
    color: var(--muted);
    font-size: 13.8px;
    line-height: 1.52;
  }
  .eli-pro-feature-list {
    list-style: none;
    padding: 0;
    margin: 0 0 14px;
    display: grid;
    gap: 7px;
    flex: 1;
  }
  .eli-pro-feature-list li {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;
    font-weight: 700;
    color: #351c57;
  }
  .eli-pro-feature-list li i {
    flex: 0 0 20px;
    width: 20px;
    height: 20px;
    border-radius: 6px;
    background: #efe5fb;
    color: #4d2a87;
    display: inline-grid;
    place-items: center;
    font-style: normal;
    font-weight: 900;
    font-size: 11.5px;
  }
  .eli-pro-start-body .btn {
    padding: 11px 18px;
    min-height: 42px;
    font-size: 14px;
    border-radius: 12px;
  }

  /* 2 & 3. Study Format & Individual/Group Cards — Clean Default + Soft Hover Reveal */
  .eli-pro-format-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 24px;
    max-width: 1420px;
    margin: 32px auto;
    align-items: stretch;
  }
  .eli-pro-kind-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 28px;
    max-width: 1200px;
    margin: 32px auto;
  }
  .eli-pro-format-card,
  .eli-pro-kind-card {
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    min-height: 450px;
    overflow: hidden;
    border-radius: 26px;
    text-decoration: none;
    color: #ffffff;
    background: #2c1250;
    border: 2px solid rgba(255, 255, 255, 0.16);
    box-shadow: 0 16px 38px rgba(35, 12, 66, 0.18);
    isolation: isolate;
    transition:
      transform 0.45s cubic-bezier(0.22, 1, 0.36, 1),
      box-shadow 0.45s cubic-bezier(0.22, 1, 0.36, 1),
      border-color 0.35s ease;
  }
  .eli-pro-format-card:hover,
  .eli-pro-kind-card:hover,
  .eli-pro-format-card:focus-visible,
  .eli-pro-kind-card:focus-visible {
    transform: translateY(-10px) scale(1.018);
    border-color: var(--yellow, #ffde00);
    box-shadow: 0 28px 60px rgba(35, 12, 66, 0.36);
  }
  .eli-pro-format-card img,
  .eli-pro-kind-card img {
    position: absolute;
    inset: 0;
    z-index: -2;
    width: 100%;
    height: 100%;
    object-fit: cover;
    transform: scale(1);
    transition: transform 0.75s cubic-bezier(0.22, 1, 0.36, 1), filter 0.5s ease;
  }
  .eli-pro-format-card:hover img,
  .eli-pro-kind-card:hover img,
  .eli-pro-format-card:focus-visible img,
  .eli-pro-kind-card:focus-visible img {
    transform: scale(1.10);
    filter: brightness(0.92);
  }
  /* Lighter overlay by default so the photo shines; deepens softly on hover for text readability */
  .eli-pro-format-card::after,
  .eli-pro-kind-card::after {
    content: "";
    position: absolute;
    inset: 0;
    z-index: -1;
    background: linear-gradient(
      180deg,
      rgba(24, 8, 46, 0.08) 0%,
      rgba(33, 12, 62, 0.35) 55%,
      rgba(22, 7, 44, 0.92) 100%
    );
    transition: background 0.45s ease;
  }
  .eli-pro-format-card:hover::after,
  .eli-pro-kind-card:hover::after,
  .eli-pro-format-card:focus-visible::after,
  .eli-pro-kind-card:focus-visible::after {
    background: linear-gradient(
      180deg,
      rgba(24, 8, 46, 0.32) 0%,
      rgba(33, 12, 62, 0.84) 42%,
      rgba(20, 6, 40, 0.98) 100%
    );
  }
  .eli-pro-format-top-badge {
    position: absolute;
    top: 20px;
    left: 20px;
    right: 20px;
    display: flex;
    justify-content: flex-start;
    align-items: center;
    z-index: 2;
  }
  .eli-pro-format-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 16px;
    border-radius: 999px;
    background: rgba(40, 16, 79, 0.86);
    border: 1.5px solid rgba(255, 222, 0, 0.75);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    color: var(--yellow, #ffde00);
    font-size: 11.5px;
    font-weight: 900;
    letter-spacing: 0.9px;
    text-transform: uppercase;
    box-shadow: 0 8px 22px rgba(20, 6, 44, 0.38);
    transition: transform 0.35s ease, background 0.35s ease, color 0.35s ease, box-shadow 0.35s ease;
  }
  .eli-pro-format-pill::before {
    content: "";
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--yellow, #ffde00);
    box-shadow: 0 0 8px var(--yellow, #ffde00);
    flex-shrink: 0;
  }
  .eli-pro-format-card:hover .eli-pro-format-pill,
  .eli-pro-kind-card:hover .eli-pro-format-pill {
    background: var(--yellow, #ffde00);
    color: #28104f;
    transform: translateY(-2px);
    box-shadow: 0 10px 26px rgba(255, 222, 0, 0.35);
  }
  .eli-pro-format-card:hover .eli-pro-format-pill::before,
  .eli-pro-kind-card:hover .eli-pro-format-pill::before {
    background: #28104f;
    box-shadow: none;
  }
  .eli-pro-format-content {
    padding: 28px;
    display: flex;
    flex-direction: column;
    gap: 0;
    transform: translateY(6px);
    transition: transform 0.45s cubic-bezier(0.22, 1, 0.36, 1);
  }
  .eli-pro-format-card:hover .eli-pro-format-content,
  .eli-pro-kind-card:hover .eli-pro-format-content,
  .eli-pro-format-card:focus-visible .eli-pro-format-content,
  .eli-pro-kind-card:focus-visible .eli-pro-format-content {
    transform: translateY(0);
  }
  .eli-pro-format-content h2 {
    margin: 0 0 6px;
    color: #ffffff !important;
    font-size: clamp(24px, 2.3vw, 31px);
    line-height: 1.18;
    text-shadow: 0 4px 16px rgba(0, 0, 0, 0.35);
  }

  /* Hidden by default; softly zooms & slides open when the mouse hovers on the card */
  .eli-pro-format-content p,
  .eli-pro-format-perks {
    max-height: 0;
    opacity: 0;
    overflow: hidden;
    margin: 0;
    padding-top: 0;
    border-top: 0 solid rgba(255, 255, 255, 0);
    transform: translateY(14px) scale(0.96);
    transform-origin: bottom left;
    transition:
      max-height 0.48s cubic-bezier(0.22, 1, 0.36, 1),
      opacity 0.38s ease,
      transform 0.45s cubic-bezier(0.22, 1, 0.36, 1),
      margin 0.38s ease,
      padding 0.38s ease,
      border-color 0.38s ease;
    pointer-events: none;
  }
  .eli-pro-format-content p {
    color: rgba(255, 255, 255, 0.94) !important;
    font-size: 14.8px;
    line-height: 1.62;
  }
  .eli-pro-format-perks {
    list-style: none;
    padding-left: 0;
    display: grid;
    gap: 7px;
    font-size: 13px;
    color: rgba(255, 255, 255, 0.95);
    font-weight: 650;
  }
  .eli-pro-format-perks li::before {
    content: "✦ ";
    color: var(--yellow, #ffde00);
    font-weight: 900;
  }
  .eli-pro-format-card:hover .eli-pro-format-content p,
  .eli-pro-kind-card:hover .eli-pro-format-content p,
  .eli-pro-format-card:focus-visible .eli-pro-format-content p,
  .eli-pro-kind-card:focus-visible .eli-pro-format-content p {
    max-height: 140px;
    opacity: 1;
    margin: 6px 0 10px;
    transform: translateY(0) scale(1);
  }
  .eli-pro-format-card:hover .eli-pro-format-perks,
  .eli-pro-kind-card:hover .eli-pro-format-perks,
  .eli-pro-format-card:focus-visible .eli-pro-format-perks,
  .eli-pro-kind-card:focus-visible .eli-pro-format-perks {
    max-height: 130px;
    opacity: 1;
    padding-top: 12px;
    margin: 2px 0 14px;
    border-top: 1px solid rgba(255, 255, 255, 0.22);
    transform: translateY(0) scale(1);
    transition-delay: 0.05s;
  }

  .eli-pro-format-cta {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 13px 18px;
    border-radius: 13px;
    background: var(--yellow, #ffde00);
    color: #28104f !important;
    font-weight: 850;
    font-size: 14.5px;
    margin-top: 8px;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.24);
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), background 0.25s ease;
  }
  .eli-pro-format-card:hover .eli-pro-format-cta,
  .eli-pro-kind-card:hover .eli-pro-format-cta {
    background: #ffffff;
    transform: translateY(-2px);
  }

  /* On touchscreens (phones/tablets without a mouse cursor), keep details visible */
  @media (hover: none) {
    .eli-pro-format-content p,
    .eli-pro-format-perks {
      max-height: none;
      opacity: 1;
      transform: none;
      margin: 6px 0 10px;
    }
    .eli-pro-format-perks {
      padding-top: 10px;
      border-top: 1px solid rgba(255, 255, 255, 0.2);
    }
  }

  /* 4. Schedules Page Filter Bar, Animated Capacity Bar & Cards */
  .eli-sched-filter-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    flex-wrap: wrap;
    padding: 16px 22px;
    margin: 24px 0;
    border-radius: 20px;
    background: #ffffff;
    border: 1px solid #e6daf5;
    box-shadow: 0 10px 28px rgba(48, 16, 91, 0.06);
  }
  .eli-sched-filter-pills {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    align-items: center;
  }
  .eli-sched-tab {
    padding: 9px 16px;
    border-radius: 999px;
    border: 1px solid #e4d7f5;
    background: #faf7ff;
    color: #4d2a87;
    font-size: 13px;
    font-weight: 800;
    text-decoration: none;
    cursor: pointer;
    transition: all 0.2s ease;
  }
  .eli-sched-tab:hover {
    background: #efe5fb;
    transform: translateY(-1px);
  }
  .eli-sched-tab.is-active {
    background: linear-gradient(135deg, #47257A, #6c3fb3);
    color: #ffffff !important;
    border-color: transparent;
    box-shadow: 0 6px 16px rgba(71, 37, 122, 0.24);
  }
  .eli-schedule-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
    gap: 24px;
    margin-top: 22px;
  }
  .eli-schedule-card {
    position: relative;
    border: 2px solid #e7dbf5;
    border-radius: 24px;
    padding: 26px;
    background: linear-gradient(160deg, #ffffff 0%, #fcf9ff 100%);
    box-shadow: 0 14px 34px rgba(48, 16, 91, 0.07);
    display: flex;
    flex-direction: column;
    gap: 14px;
    transition: transform 0.32s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.3s ease, box-shadow 0.32s ease;
  }
  .eli-schedule-card::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 5px;
    background: linear-gradient(90deg, #47257A, #ffde00, #7b4bb0);
  }
  .eli-schedule-card:hover {
    transform: translateY(-7px);
    border-color: #5d2d86;
    box-shadow: 0 22px 48px rgba(48, 16, 91, 0.15);
  }
  .eli-sched-day-chips {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
    margin: 2px 0;
  }
  .eli-sched-day-chip {
    padding: 5px 11px;
    border-radius: 999px;
    background: #f1e8fb;
    color: #47257A;
    font-size: 12px;
    font-weight: 850;
  }
  .eli-schedule-meta {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
    padding: 14px;
    border-radius: 16px;
    background: #faf6ff;
    border: 1px solid #ece2f8;
    font-size: 13.5px;
    color: var(--ink);
  }
  .eli-schedule-meta > div {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .eli-schedule-meta small {
    font-size: 10.5px;
    font-weight: 850;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    color: var(--muted);
  }
  .eli-schedule-meta strong {
    font-size: 13.5px;
    color: var(--purple-dark);
  }
  .eli-seat-meter {
    display: grid;
    gap: 6px;
    margin-top: 2px;
  }
  .eli-seat-meter-labels {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    font-weight: 800;
    color: #47257A;
  }
  .eli-seat-track {
    height: 8px;
    border-radius: 999px;
    background: #ece3f6;
    overflow: hidden;
  }
  .eli-seat-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #22c55e, #47257A);
    transition: width 0.6s ease;
  }

  html[data-theme="dark"] .eli-pro-start-card,
  html[data-theme="dark"] .eli-sched-filter-bar,
  html[data-theme="dark"] .eli-schedule-card {
    background: linear-gradient(145deg, #3b1f63 0%, #301752 100%) !important;
    border-color: #663e9c !important;
    color: #f8f4ff !important;
  }
  html[data-theme="dark"] .eli-pro-start-top {
    background: linear-gradient(135deg, #2b1449 0%, #3d2066 100%) !important;
    border-color: #5b358c !important;
  }
  html[data-theme="dark"] .eli-pro-start-media {
    background: linear-gradient(135deg, #2b1449 0%, #3d2066 100%) !important;
    border-color: #5b358c !important;
  }
  html[data-theme="dark"] .eli-pro-feature-list li,
  html[data-theme="dark"] .eli-schedule-meta strong,
  html[data-theme="dark"] .eli-seat-meter-labels {
    color: #ffffff !important;
  }
  html[data-theme="dark"] .eli-sched-day-chip {
    background: #522d84 !important;
    color: #ffde00 !important;
  }

  @media (max-width: 920px) {
    .eli-pro-format-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  }
  @media (max-width: 720px) {
    .eli-pro-start-grid,
    .eli-pro-format-grid,
    .eli-pro-kind-grid,
    .eli-schedule-meta { grid-template-columns: 1fr; }
    .eli-pro-format-card, .eli-pro-kind-card { min-height: 390px; }
  }
</style>
"""



def course_level_choices(category):
    return CEFR_LEVELS


@app.route("/courses")
def courses():
    """Minimal, luxury Courses page with elevated 3D animations and optional category filtering (?category=teens|kids|adults)."""
    filter_cat = (request.args.get("category") or "").strip().lower()
    with get_db() as conn:
        if filter_cat in {"kids", "teens", "adults"}:
            category_cards = [
                dict(r) for r in conn.execute(
                    "SELECT * FROM course_page_cards WHERE active=1 AND LOWER(TRIM(card_key))=LOWER(?) ORDER BY position, id",
                    (filter_cat,),
                ).fetchall()
            ]
            if not category_cards:
                category_cards = [
                    dict(r) for r in conn.execute(
                        "SELECT * FROM course_page_cards WHERE active=1 AND LOWER(TRIM(title)) LIKE ? ORDER BY position, id",
                        (f"%{filter_cat}%",),
                    ).fetchall()
                ]
        else:
            category_cards = [dict(r) for r in conn.execute("SELECT * FROM course_page_cards WHERE active=1 AND display_on_courses=1 ORDER BY position,id").fetchall()]
    content = render_template_string("""
    <style>
      .eli-courses-hero {
        position: relative;
        isolation: isolate;
        overflow: hidden;
        padding: clamp(36px, 4.5vw, 56px) clamp(24px, 4vw, 50px) !important;
        background: linear-gradient(125deg, #220b42 0%, #47257A 56%, #6a3ab2 100%);
        border-radius: 28px;
        box-shadow: 0 22px 54px rgba(40, 16, 79, 0.24);
        text-align: center;
        animation: eliCourseHeroIn 0.75s cubic-bezier(0.22, 1, 0.36, 1) both;
      }
      @keyframes eliCourseHeroIn {
        from { opacity: 0; transform: translateY(16px) scale(0.985); }
        to { opacity: 1; transform: translateY(0) scale(1); }
      }
      .eli-courses-hero-orb {
        position: absolute;
        border-radius: 50%;
        filter: blur(54px);
        opacity: 0.38;
        pointer-events: none;
        z-index: -1;
        animation: eliCourseOrb 9s ease-in-out infinite alternate;
      }
      .eli-courses-hero-orb.orb-1 {
        width: 260px;
        height: 260px;
        top: -80px;
        left: -50px;
        background: radial-gradient(circle, #ffde00, transparent 70%);
      }
      .eli-courses-hero-orb.orb-2 {
        width: 310px;
        height: 310px;
        bottom: -100px;
        right: -50px;
        background: radial-gradient(circle, #f20b59, #a569ff, transparent 70%);
        animation-delay: -4s;
      }
      @keyframes eliCourseOrb {
        0% { transform: translate3d(0, 0, 0) scale(1); }
        100% { transform: translate3d(24px, 18px, 0) scale(1.12); }
      }
      .eli-courses-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 7px 16px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.12);
        border: 1px solid rgba(255, 222, 0, 0.48);
        color: var(--yellow, #ffde00);
        font-size: 11px;
        font-weight: 900;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 14px;
        backdrop-filter: blur(8px);
      }
      .eli-courses-hero h1 {
        margin: 0 0 10px;
        font-size: clamp(32px, 4.4vw, 52px);
        line-height: 1.1;
        color: #ffffff;
      }
      .eli-courses-hero p {
        margin: 0 auto;
        max-width: 620px;
        font-size: clamp(16px, 1.25vw, 18.5px);
        color: rgba(255, 255, 255, 0.92);
      }

      /* Luxury Interactive Category Grid */
      .course-category-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 26px;
        margin: 30px 0 18px;
      }
      .course-category-card {
        position: relative;
        display: flex;
        flex-direction: column;
        justify-content: flex-end;
        min-height: 455px;
        overflow: hidden;
        padding: 28px;
        border-radius: 26px;
        color: #ffffff;
        text-decoration: none;
        background: #2c1250;
        isolation: isolate;
        border: 2px solid rgba(255, 255, 255, 0.16);
        box-shadow: 0 18px 42px rgba(35, 12, 66, 0.18);
        opacity: 1;
        transform: none;
        transition:
          transform 0.42s cubic-bezier(0.22, 1, 0.36, 1),
          box-shadow 0.42s cubic-bezier(0.22, 1, 0.36, 1),
          border-color 0.32s ease;
      }
      {% for c in category_cards %}
      .course-category-card:nth-child({{ loop.index }}) {
        animation-delay: {{ (loop.index0 * 0.12 + 0.10)|round(2) }}s;
      }
      {% endfor %}
      @keyframes eliCourseCardEnter {
        to { opacity: 1; transform: translateY(0) scale(1); }
      }
      .course-category-card:hover,
      .course-category-card:focus-visible {
        transform: translateY(-10px) scale(1.018);
        border-color: var(--yellow, #ffde00);
        box-shadow: 0 28px 60px rgba(35, 12, 66, 0.34), 0 0 26px rgba(255, 222, 0, 0.22);
      }

      /* Background Image with Smooth Zoom */
      .course-category-card::before {
        content: "";
        position: absolute;
        inset: 0;
        z-index: -2;
        background-image: var(--card-image);
        background-size: cover;
        background-position: center 22%;
        transform: scale(1);
        transition: transform 0.75s cubic-bezier(0.22, 1, 0.36, 1), filter 0.45s ease;
      }
      .course-category-card:hover::before,
      .course-category-card:focus-visible::before {
        transform: scale(1.09);
        filter: brightness(0.94);
      }

      /* Gradient Scrim that Deepens Softly on Hover */
      .course-category-card::after {
        content: "";
        position: absolute;
        inset: 0;
        z-index: -1;
        background: linear-gradient(
          180deg,
          rgba(24, 8, 46, 0.08) 0%,
          rgba(36, 14, 68, 0.38) 54%,
          rgba(22, 7, 44, 0.94) 100%
        );
        transition: background 0.45s ease;
      }
      .course-category-card:hover::after,
      .course-category-card:focus-visible::after {
        background: linear-gradient(
          180deg,
          rgba(24, 8, 46, 0.26) 0%,
          rgba(36, 14, 68, 0.78) 46%,
          rgba(18, 5, 38, 0.98) 100%
        );
      }

      /* Interactive Cursor Spotlight */
      .course-category-card .eli-course-spotlight {
        position: absolute;
        inset: 0;
        z-index: -1;
        background: radial-gradient(
          360px circle at var(--mx, 50%) var(--my, 50%),
          rgba(255, 222, 0, 0.22),
          transparent 65%
        );
        opacity: 0;
        transition: opacity 0.35s ease;
        pointer-events: none;
      }
      .course-category-card:hover .eli-course-spotlight {
        opacity: 1;
      }

      /* Top Floating Age Badge */
      .course-category-top {
        position: absolute;
        top: 20px;
        left: 20px;
        right: 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        z-index: 2;
      }
      .course-category-card .category-tag {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 7px 15px;
        border-radius: 999px;
        background: rgba(40, 16, 79, 0.86);
        border: 1.5px solid rgba(255, 222, 0, 0.72);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        color: var(--yellow, #ffde00);
        font-size: 11.5px;
        font-weight: 900;
        letter-spacing: 0.8px;
        text-transform: uppercase;
        box-shadow: 0 8px 20px rgba(20, 6, 44, 0.34);
        transition: transform 0.32s ease, background 0.32s ease, color 0.32s ease;
      }
      .course-category-card .category-tag::before {
        content: "";
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: var(--yellow, #ffde00);
        box-shadow: 0 0 8px var(--yellow, #ffde00);
      }
      .course-category-card:hover .category-tag {
        background: var(--yellow, #ffde00);
        color: #28104f;
        transform: translateY(-2px);
      }
      .course-category-card:hover .category-tag::before {
        background: #28104f;
        box-shadow: none;
      }

      /* Bottom Card Copy & Soft Hover Reveal */
      .course-category-card .category-content {
        width: 100%;
        transform: translateY(6px);
        transition: transform 0.42s cubic-bezier(0.22, 1, 0.36, 1);
      }
      .course-category-card:hover .category-content,
      .course-category-card:focus-visible .category-content {
        transform: translateY(0);
      }
      .course-category-card h2 {
        margin: 0 0 8px;
        color: #ffffff !important;
        font-size: clamp(24px, 2.3vw, 31px);
        line-height: 1.18;
        text-shadow: 0 4px 16px rgba(0, 0, 0, 0.38);
      }
      .course-category-card p {
        margin: 0 0 18px;
        color: rgba(255, 255, 255, 0.92) !important;
        line-height: 1.62;
        font-size: 15px;
      }
      .course-category-card .category-cta {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        width: 100%;
        padding: 13px 18px;
        border-radius: 14px;
        background: var(--yellow, #ffde00);
        color: #28104f !important;
        font-weight: 850;
        font-size: 14.5px;
        box-shadow: 0 8px 22px rgba(0, 0, 0, 0.26);
        transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1), background 0.25s ease;
      }
      .course-category-card .category-cta span {
        transition: transform 0.28s ease;
      }
      .course-category-card:hover .category-cta {
        background: #ffffff;
        transform: translateY(-2px);
      }
      .course-category-card:hover .category-cta span {
        transform: translateX(5px);
      }

      @media (max-width: 900px) {
        .course-category-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .course-category-card { min-height: 390px; }
      }
      @media (max-width: 600px) {
        .course-category-grid { grid-template-columns: 1fr; }
        .course-category-card { min-height: 350px; padding: 22px; }
      }
    </style>

    <section class="hero page-intro eli-courses-hero">
      <div class="eli-courses-hero-orb orb-1" aria-hidden="true"></div>
      <div class="eli-courses-hero-orb orb-2" aria-hidden="true"></div>
      <span class="eli-courses-pill">✦ ELI INSTITUTE · ENGLISH PROGRAMS</span>
      <h1>Choose Your English Learning Path</h1>
      <p>Select your program below to view details and start your course.</p>
    </section>

    <section id="choose-category">
      <div class="course-category-grid">
        {% for card in category_cards %}
        <a class="course-category-card" style="--card-image:url('{{ url_for('static', filename=card.image_path) if card.image_path else '' }}')" href="{{ url_for('category_details', card_id=card.id) }}">
          <span class="eli-course-spotlight" aria-hidden="true"></span>
          <div class="course-category-top">
            <span class="category-tag">{{ card.subtitle }}</span>
          </div>
          <div class="category-content">
            <h2>{{ card.title }}</h2>
            <p>{{ card.description }}</p>
            <span class="category-cta">View Details <span aria-hidden="true">→</span></span>
          </div>
        </a>
        {% endfor %}
      </div>
    </section>

    <script>
    (() => {
      if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
      document.querySelectorAll('.course-category-card').forEach(card => {
        card.addEventListener('mousemove', e => {
          const rect = card.getBoundingClientRect();
          const x = e.clientX - rect.left;
          const y = e.clientY - rect.top;
          card.style.setProperty('--mx', x + 'px');
          card.style.setProperty('--my', y + 'px');
          const rotateY = ((x / rect.width) - 0.5) * 7;
          const rotateX = ((y / rect.height) - 0.5) * -7;
          card.style.transform = `perspective(1100px) rotateX(${rotateX.toFixed(2)}deg) rotateY(${rotateY.toFixed(2)}deg) translateY(-10px) scale(1.018)`;
        });
        card.addEventListener('mouseleave', () => {
          card.style.transform = '';
        });
      });
    })();
    </script>
    """, category_cards=category_cards)
    return page("Courses", content)

@app.route("/course/<int:course_id>")
def managed_course_detail(course_id):
    """Show public course information to signed-in students, but never expose its video here."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM managed_courses WHERE id=? AND active=1 AND deleted=0 AND course_type='online'", (course_id,)).fetchone()
        registration = None
        if session.get("student_account_id"):
            registration = conn.execute("SELECT * FROM online_course_registrations WHERE course_id=? AND student_account_id=?", (course_id, session["student_account_id"])).fetchone()
        ch_rows = conn.execute("SELECT * FROM course_chapters WHERE course_id=? AND active=1 ORDER BY position, id", (course_id,)).fetchall()
        syllabus_chapters = []
        total_syllabus_lessons = 0
        for ch_r in ch_rows:
            l_rows = conn.execute("SELECT * FROM course_lessons WHERE chapter_id=? AND active=1 ORDER BY position, id", (ch_r["id"],)).fetchall()
            l_list = []
            for lr in l_rows:
                ld = dict(lr)
                raw_v = (ld.get("video_url") or "").strip()
                if raw_v and not raw_v.startswith("/static/"):
                    try:
                        raw_v = safe_video_url(raw_v) or raw_v
                    except Exception:
                        pass
                ld["clean_video_url"] = raw_v
                ld["video_source_label"] = (
                    "Vimeo HD" if "vimeo.com" in raw_v.lower()
                    else ("YouTube" if ("youtube.com" in raw_v.lower() or "youtu.be" in raw_v.lower())
                    else ("Uploaded Video" if raw_v else "Lesson"))
                )
                l_list.append(ld)
                total_syllabus_lessons += 1
            syllabus_chapters.append({"chapter": dict(ch_r), "lessons": l_list})
    if not row:
        abort(404)
    course = dict(row)
    promo_video_url = (course.get("video_url") or "").strip()
    if promo_video_url and "dQw4w9WgXcQ" in promo_video_url:
        promo_video_url = ""
    if promo_video_url and not promo_video_url.startswith("/static/"):
        try:
            promo_video_url = safe_video_url(promo_video_url) or promo_video_url
        except Exception:
            pass
    all_cats = get_all_categories()
    student_level = session.get("placement_level") or session.get("result_level") or session.get("level")
    active_cat = session.get("selected_course_category_key") or session.get("course_category")
    if active_cat and active_cat != course["category"]:
        session["course_category"] = course["category"]
        session["selected_course_category_key"] = course["category"]
    # Level eligibility is checked when the student clicks Register, not while browsing course details.
    session["course_category"] = course["category"]
    session["selected_course_category_key"] = course["category"]
    session["course_type"] = "online"
    approved = bool(registration and str(registration["payment_status"] or "").strip().lower() in {"approved", "paid"})
    reviews_data = get_reviews_summary("online_course", course["id"], limit=10)
    review_challenge = get_human_security_challenge("review")
    default_student_name = ""
    if session.get("student_account_id"):
        with get_db() as conn:
            s_row = conn.execute("SELECT full_name FROM student_accounts WHERE id=?", (session["student_account_id"],)).fetchone()
            if s_row:
                default_student_name = s_row["full_name"]
    content = render_template_string("""
    <style>
      .course-detail-wrap{max-width:1180px;margin:0 auto}
      .eli-oc-split-hero{
        position:relative;
        overflow:hidden;
        display:grid;
        grid-template-columns:minmax(0,1.22fr) minmax(280px,0.88fr);
        gap:28px;
        align-items:center;
        padding:28px 34px;
        border-radius:26px;
        background:linear-gradient(130deg,#230b44 0%,#47257A 56%,#5e339e 100%);
        color:#ffffff;
        border:2px solid rgba(255,222,0,.42);
        box-shadow:0 20px 48px rgba(40,16,79,.24);
      }
      .eli-oc-split-left{display:flex;flex-direction:column;gap:10px;min-width:0}
      .eli-oc-badges-row{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
      .eli-oc-split-left h1{margin:2px 0 4px;font-size:clamp(24px,2.8vw,35px);line-height:1.15;color:#ffffff}
      .eli-oc-split-desc{margin:0;color:rgba(255,255,255,.92);font-size:15px;line-height:1.58;max-width:620px}
      .eli-oc-price-bar{
        display:inline-flex;align-items:center;gap:10px;flex-wrap:wrap;
        padding:9px 15px;border-radius:14px;
        background:rgba(255,255,255,.12);border:1.5px solid rgba(255,222,0,.75);
        width:fit-content;max-width:100%;margin-top:2px;
      }
      .eli-oc-hero-cta-row{
        display:flex;align-items:center;gap:12px;flex-wrap:wrap;
        margin-top:8px;padding-top:12px;border-top:1px solid rgba(255,255,255,.18);
      }
      .eli-oc-hero-cta-row .btn{min-height:46px;padding:12px 24px;font-size:15px;border-radius:13px}
      .eli-oc-split-right{
        position:relative;
        border-radius:20px;
        overflow:hidden;
        background:rgba(255,255,255,.08);
        border:2px solid rgba(255,255,255,.22);
        box-shadow:0 16px 36px rgba(16,5,36,.35);
      }
      .eli-oc-split-right img{
        display:block;width:100%;height:255px;object-fit:cover;object-position:center;
      }
      .eli-oc-split-fallback{
        height:255px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;
        background:linear-gradient(145deg,#341560,#582c96);color:#ffde00;font-weight:900;font-size:18px;
      }
      .course-access-panel{max-width:1180px;margin:20px auto;padding:24px 28px;border:1px solid #e7dcf2;border-radius:22px;background:#fff;box-shadow:0 12px 30px rgba(47,22,72,.07)}
      .course-access-status{display:flex;gap:12px;align-items:flex-start;padding:15px;border-radius:14px;background:#f7f2fc;color:#4c286d}
      .course-access-status strong{display:block;margin-bottom:4px}
      @media(max-width:860px){
        .eli-oc-split-hero{grid-template-columns:1fr;padding:22px 20px}
        .eli-oc-split-right img,.eli-oc-split-fallback{height:200px}
      }
    </style>
    {% set pr = course_pricing %}
    <section class="eli-oc-split-hero course-detail-wrap">
      <div class="eli-oc-split-left">
        <div class="eli-oc-badges-row">
          <span class="pill" style="background:#ffde00;color:#28104f;font-weight:900">{{ CATEGORIES.get(course.category, {"name": course.category|title}).name }} · ONLINE COURSE</span>
          <span class="pill" style="background:rgba(255,255,255,.16);color:#fff">🎓 Minimum Level: {{ course.required_level }}+</span>
          {% if pr.hours_text %}<span class="pill" style="background:rgba(255,255,255,.16);color:#fff">⏱ {{ pr.hours_text }}</span>{% endif %}
        </div>
        <h1>{{ course.title }}</h1>
        <p class="eli-oc-split-desc">{{ course.description }}</p>

        <div class="eli-oc-price-bar">
          {% if pr.has_discount %}
            <span style="padding:3px 9px;border-radius:999px;background:#f20b59;color:#fff;font-size:11px;font-weight:900">🔥 -{{ pr.discount_pct }}% OFF</span>
            <s style="color:#fda4af;font-size:14.5px;font-weight:750">{{ pr.original_price_dzd }} DZD{% if pr.monthly_price_dzd %} ({{ pr.monthly_price_dzd }} DZD / Month){% endif %}</s>
          {% endif %}
          <strong style="color:#ffde00;font-size:21px;font-weight:900">{{ pr.price_dzd }} DZD</strong>
          {% if not pr.has_discount and pr.monthly_price_dzd %}<span style="color:#dcfce7;font-size:13px;font-weight:800">({{ pr.monthly_price_dzd }} DZD / Month)</span>{% endif %}
          {% if pr.session_price_dzd %}<span style="color:#fff;font-size:12.5px;font-weight:800">· 🎯 {{ pr.session_price_dzd }} DZD / Session</span>{% endif %}
          {% if chargily_cfg.show_visa_payment %}<span style="color:rgba(255,255,255,.9);font-size:12.5px">· 🌍 <strong>${{ pr.price_usd }} USD</strong> / <strong>€{{ pr.price_eur }} EUR</strong></span>{% endif %}
        </div>

        <div class="eli-oc-hero-cta-row">
          {% if approved %}
            <a class="btn btn-yellow" href="{{ url_for('online_course_learn', course_id=course.id) }}">🔓 Open Course Videos →</a>
          {% elif registration %}
            <a class="btn btn-yellow" href="{{ url_for('chargily_start_checkout', source_table='online_reg', record_id=registration.id) }}">💳 Complete Payment Online →</a>
            <a class="btn" style="background:rgba(255,255,255,.15);color:#fff;border:1px solid rgba(255,255,255,.32)" href="{{ url_for('student_account') }}">My Student Account</a>
          {% else %}
            <a class="btn btn-yellow" href="{{ url_for('online_course_register', course_id=course.id) }}">Register &amp; Choose Payment →</a>
          {% endif %}
          <a href="{{ url_for('online_courses', category=course.category, level=course.required_level) }}" style="color:#ffde00;font-weight:800;font-size:13.5px;text-decoration:none">← Back to online courses</a>
        </div>
      </div>

      <div class="eli-oc-split-right">
        {% if promo_video_url %}
          {% if promo_video_url.split('?')[0].lower().endswith(('.mp4', '.webm', '.ogg', '.mov', '.m4v')) %}
            <video controls playsinline preload="metadata" poster="{{ url_for('static', filename=course.image_path) if course.image_path else '' }}" style="display:block;width:100%;height:265px;object-fit:cover;background:#140926" src="{{ promo_video_url }}">Your browser does not support video playback.</video>
          {% else %}
            <div style="position:relative;width:100%;aspect-ratio:16/9;background:#140926">
              <iframe src="{{ promo_video_url }}" title="{{ course.title }} Video Preview" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen referrerpolicy="strict-origin-when-cross-origin" style="position:absolute;inset:0;width:100%;height:100%;border:0;display:block"></iframe>
            </div>
          {% endif %}
        {% elif course.image_path %}
          <img src="{{ url_for('static', filename=course.image_path) }}" alt="{{ course.title }}">
        {% else %}
          <div class="eli-oc-split-fallback">
            <span style="font-size:38px">💻</span>
            <span>{{ course.title }}</span>
          </div>
        {% endif %}
      </div>
    </section>

    <section class="course-access-panel">
      {% if approved %}
        <div class="course-access-status" style="background:#e9f8ef;color:#176b3a"><span>🔓</span><div><strong>Paid — Course Unlocked</strong>Your payment has been confirmed. You now have full access to the course lessons and videos.</div></div>
      {% elif registration %}
        <div class="course-access-status" style="background:#fff0f2;color:#a20a3b"><span>🔒</span><div><strong>Not Paid — Course Locked</strong>Your registration is saved, but this course remains locked until your payment is confirmed.</div></div>
        <p style="margin:12px 0 0">Payment method: <strong>{{ {'edahabia': 'Edahabia Card', 'cib': 'CIB Bank Card', 'visa': 'Visa / Mastercard', 'in_person': 'Pay in person at ELI Institute'}.get(registration.payment_method, 'Not specified') }}</strong> · Payment Status: <strong>{{ 'Paid' if registration.payment_status in ('approved', 'paid') else 'Not Paid' }}</strong></p>
      {% else %}
        <div class="course-access-status"><span>✨</span><div><strong>Instant Enrollment · 24/7 Self-Paced Access</strong>Click <strong>Register &amp; Choose Payment</strong> above to enroll with Edahabia, CIB Card, or In-Person payment at ELI Institute.</div></div>
      {% endif %}
    </section>

    
    {% if syllabus_chapters %}
    <section class="course-access-panel" id="course-syllabus-overview" style="max-width:1180px">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:16px">
        <div>
          <span class="pill" style="background:#f3ebfc;color:#47257A;font-weight:900">📚 COURSE CURRICULUM &amp; VIDEOS</span>
          <h2 style="margin:8px 0 2px;color:#28104f">Course Chapters &amp; Video Lessons ({{ syllabus_chapters|length }} Chapter{{ 's' if syllabus_chapters|length != 1 else '' }} · {{ total_syllabus_lessons }} Lesson{{ 's' if total_syllabus_lessons != 1 else '' }})</h2>
          <p class="muted" style="margin:0">Structured video chapters supporting YouTube, Vimeo HD, and full-length uploaded lessons.</p>
        </div>
        {% if approved %}
          <a class="btn btn-yellow" href="{{ url_for('online_course_learn', course_id=course.id) }}" style="color:#28104f">▶ Enter Full Learning Room →</a>
        {% endif %}
      </div>

      <div style="display:grid;gap:14px">
        {% for item in syllabus_chapters %}
          <details open style="border:1.5px solid #e5d8f4;border-radius:18px;background:#fcfaff;overflow:hidden">
            <summary style="padding:14px 18px;font-weight:900;color:#28104f;cursor:pointer;display:flex;justify-content:space-between;align-items:center;gap:10px;background:#f7f1fe">
              <span>📖 Chapter {{ loop.index }}: {{ item.chapter.title }}</span>
              <span class="pill" style="background:#28104f;color:#ffde00;font-size:11.5px">{{ item.lessons|length }} Lesson{{ 's' if item.lessons|length != 1 else '' }}</span>
            </summary>
            <div style="padding:12px 16px;display:grid;gap:10px">
              {% for l in item.lessons %}
                <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:12px 14px;border-radius:14px;background:#ffffff;border:1px solid #eadff5">
                  <div style="min-width:0;flex:1">
                    <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
                      <strong style="color:#28104f;font-size:14.5px">{{ '🔓' if approved else '🔒' }} {{ l.title }}</strong>
                      <span class="pill" style="font-size:11px;background:#f3ebfc;color:#47257A">🎬 {{ l.video_source_label }}</span>
                      <span class="pill" style="font-size:11px">⏱ {{ l.duration_mins or 10 }} min</span>
                    </div>
                    {% if l.description %}<p class="muted" style="margin:4px 0 0;font-size:13px">{{ l.description }}</p>{% endif %}
                  </div>
                  {% if approved %}
                    <a class="btn btn-purple" style="padding:7px 14px;min-height:34px;font-size:12.5px" href="{{ url_for('online_course_learn', course_id=course.id, lesson=l.id) }}">▶ Watch Lesson →</a>
                  {% else %}
                    <span class="pill" style="background:#fff7d6;color:#785d00;font-size:11.5px">Enroll to Unlock</span>
                  {% endif %}
                </div>
              {% else %}
                <p class="muted" style="margin:4px">Lessons will be published soon.</p>
              {% endfor %}
            </div>
          </details>
        {% endfor %}
      </div>
    </section>
    {% endif %}

    <section class="course-access-panel eli-reviews-showcase" id="course-reviews" style="max-width:1180px">
      <div class="eli-reviews-header">
        <div>
          <span class="pill">★ STUDENT REVIEWS</span>
          <h2 style="margin:8px 0 4px">{{ course.title }} — Ratings &amp; Comments</h2>
          <p class="muted" style="margin:0">Share your experience or see how other learners rated this online course.</p>
        </div>
        <div class="eli-rating-badge-box">
          <div class="eli-rating-big-score">{{ "%.1f"|format(reviews_data.avg) }} <span>★</span></div>
          <small>{{ reviews_data.count }} Review{{ 's' if reviews_data.count != 1 else '' }}</small>
        </div>
      </div>

      <div class="eli-reviews-split">
        <form class="eli-review-form-card" method="post" action="{{ url_for('submit_course_review') }}">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="target_type" value="online_course">
          <input type="hidden" name="target_id" value="{{ course.id }}">
          <input type="hidden" name="course_label" value="{{ course.title }}">
          <input type="hidden" name="return_url" value="{{ url_for('managed_course_detail', course_id=course.id) }}#course-reviews">
          <input type="hidden" name="eli_form_ts" value="{{ review_challenge.ts }}">
          <div style="position:absolute;left:-9999px;top:auto;width:1px;height:1px;overflow:hidden" aria-hidden="true">
            <label for="eli_hp_website_oc">Leave this field blank</label>
            <input type="text" id="eli_hp_website_oc" name="eli_hp_website" tabindex="-1" autocomplete="off">
          </div>

          <h3 style="margin:0 0 6px;color:var(--purple)">Rate This Course</h3>
          <div class="eli-star-picker" role="radiogroup" aria-label="Choose star rating from 1 to 5">
            {% for s in [5, 4, 3, 2, 1] %}
              <input type="radio" id="oc-star-{{ s }}" name="rating" value="{{ s }}" {% if s == 5 %}checked{% endif %}>
              <label for="oc-star-{{ s }}" title="{{ s }} stars">★</label>
            {% endfor %}
          </div>
          <div class="field" style="margin-bottom:12px">
            <label for="oc-rev-name">Your Name *</label>
            <input id="oc-rev-name" type="text" name="student_name" required maxlength="80" value="{{ default_student_name }}" placeholder="Your name">
          </div>
          <div class="field" style="margin-bottom:12px">
            <label for="oc-rev-comment">Your Comment *</label>
            <textarea id="oc-rev-comment" name="comment" rows="3" required minlength="5" maxlength="800" placeholder="Write your review of this online course..."></textarea>
          </div>
          <div class="eli-human-check-box">
            <label for="oc-human-check">🛡️ Anti-Robot Check: What is <strong>{{ review_challenge.question }}</strong>? *</label>
            <input id="oc-human-check" type="text" name="human_check" inputmode="numeric" required maxlength="10" placeholder="Answer">
          </div>
          <button type="submit" class="btn btn-yellow full" style="margin-top:14px">Submit Course Review ★</button>
        </form>

        <div class="eli-reviews-list">
          {% if reviews_data.reviews %}
            {% for rev in reviews_data.reviews %}
              <article class="eli-review-item">
                <div class="eli-review-top">
                  <div class="eli-reviewer-id">
                    <span class="eli-reviewer-avatar">{{ (rev.student_name or 'S')[0]|upper }}</span>
                    <div>
                      <strong>{{ rev.student_name }}</strong>
                      <small>{{ rev.course_label }} · {{ rev.created_at[:10] }}</small>
                    </div>
                  </div>
                  <div class="eli-review-stars">{{ '★' * rev.rating }}{{ '☆' * (5 - rev.rating) }}</div>
                </div>
                <p>{{ rev.comment }}</p>
              </article>
            {% endfor %}
          {% else %}
            <div class="eli-review-empty">
              <div style="font-size:32px;margin-bottom:8px">⭐</div>
              <strong>No reviews for this course yet</strong>
              <p class="muted" style="margin:6px 0 0">Be the first student to rate {{ course.title }}!</p>
            </div>
          {% endif %}
        </div>
      </div>
    </section>
    """, course=course, promo_video_url=promo_video_url, syllabus_chapters=syllabus_chapters, total_syllabus_lessons=total_syllabus_lessons, registration=registration, approved=approved, CATEGORIES=all_cats,
       reviews_data=reviews_data, review_challenge=review_challenge,
       default_student_name=default_student_name, course_pricing=get_online_course_pricing_details(course), chargily_cfg=get_chargily_settings(), csrf_token_value=get_csrf_token())
    return page(course["title"], content)


@app.route("/course/<int:course_id>/lesson/<int:lesson_id>/complete", methods=["POST"])
def mark_online_lesson_complete(course_id, lesson_id):
    """Record that the signed-in student watched 100% of `lesson_id` in `course_id`."""
    student_id = session.get("student_account_id")
    if not student_id:
        return {"ok": False, "error": "Not signed in"}, 401
    watched_sec = request.form.get("watched_seconds", type=int) or 0
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_db() as conn:
        conn.execute(
            """INSERT INTO student_lesson_progress
               (student_account_id, course_id, lesson_id, watched_seconds, completed, completed_at)
               VALUES (?, ?, ?, ?, 1, ?)
               ON CONFLICT(student_account_id, lesson_id)
               DO UPDATE SET watched_seconds=MAX(student_lesson_progress.watched_seconds, excluded.watched_seconds),
                             completed=1,
                             completed_at=excluded.completed_at""",
            (student_id, course_id, lesson_id, watched_sec, now_str),
        )
        conn.commit()
    return {"ok": True, "lesson_id": lesson_id}


@app.route("/course/<int:course_id>/request-certificate", methods=["POST"])
def request_online_course_certificate(course_id):
    """Submit a student's official Certificate Request after 100% completion of all course videos."""
    student_id = session.get("student_account_id")
    if not student_id:
        return redirect(url_for("student_login"))
    english_name = (request.form.get("student_english_name") or "").strip()[:120]
    student_email = (request.form.get("student_email") or "").strip()[:160]
    if not english_name:
        flash("Please enter your full name in English as you want it printed on your certificate.", "error")
        return redirect(url_for("online_course_learn", course_id=course_id))

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_db() as conn:
        course = conn.execute("SELECT * FROM managed_courses WHERE id=? AND course_type='online' AND deleted=0", (course_id,)).fetchone()
        reg = conn.execute("SELECT * FROM online_course_registrations WHERE course_id=? AND student_account_id=?", (course_id, student_id)).fetchone()
        acct = conn.execute("SELECT * FROM student_accounts WHERE id=?", (student_id,)).fetchone()
        if not course or not reg:
            abort(404)

        # Verify all active lessons are completed
        all_lesson_ids = [
            r["id"] for r in conn.execute(
                """SELECT l.id FROM course_lessons l
                   JOIN course_chapters ch ON ch.id = l.chapter_id
                   WHERE ch.course_id=? AND ch.active=1 AND l.active=1""",
                (course_id,),
            ).fetchall()
        ]
        if all_lesson_ids:
            placeholders = ",".join("?" for _ in all_lesson_ids)
            done_cnt = conn.execute(
                f"SELECT COUNT(*) FROM student_lesson_progress WHERE student_account_id=? AND completed=1 AND lesson_id IN ({placeholders})",
                (student_id, *all_lesson_ids),
            ).fetchone()[0]
            if done_cnt < len(all_lesson_ids):
                flash("Please complete watching 100% of all course video lessons before requesting your certificate.", "error")
                return redirect(url_for("online_course_learn", course_id=course_id))

        final_email = student_email or (reg["contact_email"] if reg else "") or (acct["contact_email"] if acct else "") or ""
        if final_email and acct:
            conn.execute("UPDATE student_accounts SET contact_email=? WHERE id=?", (final_email, student_id))
            conn.execute("UPDATE online_course_registrations SET contact_email=? WHERE id=?", (final_email, reg["id"]))

        existing_req = conn.execute(
            "SELECT * FROM certificate_requests WHERE student_account_id=? AND course_id=?",
            (student_id, course_id),
        ).fetchone()
        ver_code = f"ELI-{course['required_level'] or 'EN'}-{student_id:03d}{course_id:02d}"
        if existing_req:
            req_id = existing_req["id"]
            conn.execute(
                "UPDATE certificate_requests SET student_english_name=?, student_email=?, created_at=? WHERE id=?",
                (english_name, final_email, now_str, req_id),
            )
        else:
            cur = conn.execute(
                """INSERT INTO certificate_requests
                   (student_account_id, course_id, booking_id, online_reg_id, student_english_name,
                    student_email, course_title, level, status, verification_code, created_at)
                   VALUES (?, ?, 0, ?, ?, ?, ?, ?, 'pending', ?, ?)""",
                (
                    student_id,
                    course_id,
                    reg["id"],
                    english_name,
                    final_email,
                    course["title"],
                    course["required_level"] or "A0",
                    ver_code,
                    now_str,
                ),
            )
            req_id = cur.lastrowid

        # Send notification to Admin Dashboard AND record in Student-Admin Chat
        conn.execute(
            """INSERT INTO admin_notifications
               (message, student_name, course_type, course_name, source_table, record_id, is_read, created_at)
               VALUES (?, ?, 'online', ?, 'certificate_request', ?, 0, ?)""",
            (
                f"🎓 Certificate Request: {english_name} completed 100% of '{course['title']}' (Level {course['required_level']}) and requested their official certificate (Email: {final_email or 'In-App Chat'}).",
                english_name,
                course["title"],
                req_id,
                now_str,
            ),
        )
        conn.execute(
            """INSERT INTO student_messages
               (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
               VALUES (0, ?, ?, 'student', ?, ?, 0, 1, ?)""",
            (
                reg["id"],
                student_id,
                english_name,
                f"🎓 I have completed 100% of all video lessons in '{course['title']}'! Please issue my official certificate under the English name: {english_name} (Email: {final_email or 'Not provided'}).",
                now_str,
            ),
        )
        conn.commit()

    flash(f"Congratulations, {english_name}!||Your Certificate Request has been sent to ELI Administration. You will receive your certificate by Email and in your Student Chat soon!", "success")
    return redirect(url_for("online_course_learn", course_id=course_id))


@app.route("/course/<int:course_id>/learn")
def online_course_learn(course_id):
    """Sequential Online Learning Room:
    - Each lesson video must be watched 100% for its full duration before the next lesson unlocks.
    - Once 100% of all lessons are completed, the student can click 'Complete Course ✓' to open the Congratulations & Certificate Request modal (entering their Full Name in English).
    """
    student_id = session.get("student_account_id")
    if not student_id:
        return redirect(url_for("student_signup", next=url_for("online_course_learn", course_id=course_id)))
    with get_db() as conn:
        row = conn.execute("""SELECT c.*, r.id AS reg_id, r.payment_status, r.contact_email AS reg_email,
                                     a.full_name AS student_full_name, a.contact_email AS acct_email
            FROM managed_courses c
            JOIN online_course_registrations r ON r.course_id=c.id
            JOIN student_accounts a ON a.id=r.student_account_id
            WHERE c.id=? AND c.active=1 AND c.deleted=0 AND c.course_type='online' AND r.student_account_id=?""", (course_id, student_id)).fetchone()
    if not row:
        flash("Please register for this course and complete payment first.", "error")
        return redirect(url_for("managed_course_detail", course_id=course_id))
    course = dict(row)
    if str(course["payment_status"] or "").strip().lower() not in {"approved", "paid"}:
        flash("Your course is locked until your payment status is marked as Paid by the administration.", "info")
        return redirect(url_for("managed_course_detail", course_id=course_id))

    course_fallback_video = ""
    if course.get("video_url"):
        try:
            course_fallback_video = safe_video_url(course["video_url"]) or course["video_url"]
        except Exception:
            course_fallback_video = course["video_url"]

    with get_db() as conn:
        completed_rows = conn.execute(
            "SELECT lesson_id FROM student_lesson_progress WHERE student_account_id=? AND course_id=? AND completed=1",
            (student_id, course_id),
        ).fetchall()
        completed_lesson_ids = {r["lesson_id"] for r in completed_rows}

        cert_request = conn.execute(
            "SELECT * FROM certificate_requests WHERE student_account_id=? AND course_id=? ORDER BY id DESC LIMIT 1",
            (student_id, course_id),
        ).fetchone()
        cert_request = dict(cert_request) if cert_request else None

        chat_messages = [
            dict(r) for r in conn.execute(
                "SELECT * FROM student_messages WHERE online_reg_id=? ORDER BY id ASC",
                (course["reg_id"],),
            ).fetchall()
        ]

        chapters = conn.execute("SELECT * FROM course_chapters WHERE course_id=? AND active=1 ORDER BY position, id", (course_id,)).fetchall()
        chapters_data = []
        all_lessons = []
        for ch in chapters:
            lessons = conn.execute("SELECT * FROM course_lessons WHERE chapter_id=? AND active=1 ORDER BY position, id", (ch["id"],)).fetchall()
            cleaned_lessons = []
            for l in lessons:
                ld = dict(l)
                raw_lv = (ld.get("video_url") or "").strip()
                if (not raw_lv or "dQw4w9WgXcQ" in raw_lv) and course_fallback_video:
                    raw_lv = course_fallback_video
                elif "dQw4w9WgXcQ" in raw_lv and not course_fallback_video:
                    raw_lv = ""
                if raw_lv and not raw_lv.startswith("/static/"):
                    try:
                        raw_lv = safe_video_url(raw_lv) or raw_lv
                    except Exception:
                        pass
                ld["video_url"] = raw_lv
                ld["is_completed"] = ld["id"] in completed_lesson_ids
                cleaned_lessons.append(ld)
                all_lessons.append(ld)
            chapters_data.append({"chapter": dict(ch), "lessons": cleaned_lessons})

    # Determine sequential unlock state for each lesson:
    # Lesson 0 is always unlocked; Lesson i is unlocked only if Lesson i-1 is completed!
    for idx, l in enumerate(all_lessons):
        if idx == 0:
            l["is_unlocked"] = True
        else:
            l["is_unlocked"] = bool(all_lessons[idx - 1]["is_completed"])

    total_lessons_count = len(all_lessons)
    completed_count = sum(1 for l in all_lessons if l["is_completed"])
    course_100_percent = (total_lessons_count > 0 and completed_count >= total_lessons_count)
    progress_pct = round((completed_count / total_lessons_count) * 100) if total_lessons_count else 100

    requested_lesson_id = request.args.get("lesson", type=int)
    active_lesson = None
    if requested_lesson_id:
        candidate = next((l for l in all_lessons if l["id"] == requested_lesson_id), None)
        if candidate and candidate.get("is_unlocked"):
            active_lesson = candidate
        elif candidate and not candidate.get("is_unlocked"):
            flash("🔒 Please complete watching the current lesson 100% before moving to the next lesson.", "info")

    if not active_lesson and all_lessons:
        # Default to first unlocked & uncompleted lesson, or last lesson if all completed
        active_lesson = next((l for l in all_lessons if l["is_unlocked"] and not l["is_completed"]), all_lessons[-1])

    content = render_template_string("""
    <style>
      .udemy-room{display:grid;grid-template-columns:340px minmax(0,1fr);gap:24px;max-width:1520px;margin:15px auto 40px;align-items:start}
      .udemy-sidebar{background:#fff;border:1px solid #e7dcf2;border-radius:24px;padding:22px;box-shadow:0 12px 36px rgba(47,22,72,.07);position:sticky;top:90px;max-height:calc(100vh - 120px);overflow:auto}
      .udemy-sidebar h2{margin:0 0 6px;color:#402064;font-size:20px}
      .udemy-chapter-title{font-size:13px;font-weight:900;color:#6c3a9b;margin:18px 0 8px;text-transform:uppercase;letter-spacing:.5px}
      .udemy-lesson-list{list-style:none;padding:0;margin:0;display:grid;gap:6px}
      .udemy-lesson-item{display:flex;align-items:center;gap:10px;padding:11px 14px;border-radius:14px;background:#f9f6fc;color:#332244;text-decoration:none;font-size:14px;font-weight:750;transition:background .15s,transform .15s}
      .udemy-lesson-item:hover:not(.is-locked){background:#f1e8fb;transform:translateX(2px)}
      .udemy-lesson-item.is-active{background:linear-gradient(135deg,#5d2d86,#7642a5);color:#fff;box-shadow:0 6px 16px rgba(93,45,134,.22)}
      .udemy-lesson-item.is-active small{color:rgba(255,255,255,.85)}
      .udemy-lesson-item.is-locked{opacity:.52;cursor:not-allowed;background:#f3eef8}
      .udemy-lesson-item small{display:block;font-size:11px;color:#7e6d92;margin-top:2px;font-weight:600}
      .udemy-main{background:#fff;border:1px solid #e7dcf2;border-radius:26px;padding:28px;box-shadow:0 14px 40px rgba(47,22,72,.08)}
      .udemy-video-frame{width:100%;aspect-ratio:16/9;border-radius:18px;overflow:hidden;background:#160d20;box-shadow:0 12px 34px rgba(35,12,55,.2);margin-bottom:18px}
      .udemy-video-frame iframe,.udemy-video-frame video{width:100%;height:100%;border:0;display:block}
      .udemy-lesson-head{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:14px}
      .udemy-lesson-head h1{margin:0;color:#35145e;font-size:clamp(24px,2.5vw,32px)}
      .udemy-lesson-desc{font-size:16px;line-height:1.8;color:#655a70;white-space:pre-line;margin:0 0 24px}
      .udemy-nav-actions{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding-top:20px;border-top:1px solid #eee5f7}
      .watch-progress-banner{padding:14px 18px;border-radius:16px;background:linear-gradient(135deg,#faf6ff,#fffdf2);border:1.5px solid #dfd0f2;margin-bottom:20px;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
      .watch-progress-bar-track{flex:1;min-width:180px;height:10px;border-radius:999px;background:#e8dcf5;overflow:hidden}
      .watch-progress-bar-fill{height:100%;width:0%;border-radius:999px;background:linear-gradient(90deg,#47257A,#22c55e);transition:width .3s ease}
      @media(max-width:980px){.udemy-room{grid-template-columns:1fr}.udemy-sidebar{position:static;max-height:none}}
    </style>

    <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;max-width:1520px;margin:0 auto 16px">
      <a class="contact-link" href="{{ url_for('student_account') }}">← Back to My Student Account</a>
      <div style="display:flex;align-items:center;gap:10px">
        <span class="pill" style="background:#28104f;color:#ffde00;font-weight:900">📊 Course Progress: {{ completed_count }} / {{ total_lessons_count }} Lessons ({{ progress_pct }}%)</span>
        {% if course_100_percent %}
          <span class="pill" style="background:#e9f8ef;color:#176b3a;font-weight:900">🎓 100% Completed!</span>
        {% endif %}
      </div>
    </div>

    <div class="udemy-room">
      <aside class="udemy-sidebar">
        <h2>Course Syllabus</h2>
        <p class="muted" style="margin:0 0 10px;font-size:13px">{{ course.title }}</p>
        <div style="height:8px;border-radius:999px;background:#ece3f6;overflow:hidden;margin-bottom:16px">
          <div style="height:100%;width:{{ progress_pct }}%;background:linear-gradient(90deg,#47257A,#22c55e)"></div>
        </div>
        {% for ch in chapters_data %}
          <div class="udemy-chapter-title">{{ ch.chapter.title }}</div>
          <ul class="udemy-lesson-list">
            {% for l in ch.lessons %}
              <li>
                {% if l.is_unlocked %}
                  <a class="udemy-lesson-item {% if active_lesson and active_lesson.id == l.id %}is-active{% endif %}" href="{{ url_for('online_course_learn', course_id=course.id, lesson=l.id) }}">
                    <span>{% if l.is_completed %}✅{% else %}▶{% endif %}</span>
                    <div style="flex:1;min-width:0">
                      <div>{{ l.title }}</div>
                      <small>{{ l.duration_mins }} mins · {% if l.is_completed %}Completed 100%{% else %}In Progress{% endif %}</small>
                    </div>
                  </a>
                {% else %}
                  <div class="udemy-lesson-item is-locked" title="Complete the previous lesson 100% to unlock this lesson">
                    <span>🔒</span>
                    <div style="flex:1;min-width:0">
                      <div>{{ l.title }}</div>
                      <small>{{ l.duration_mins }} mins · Locked (Finish previous first)</small>
                    </div>
                  </div>
                {% endif %}
              </li>
            {% endfor %}
          </ul>
        {% endfor %}
      </aside>

      <main class="udemy-main">
        {% if active_lesson %}
          {% set is_direct_video = active_lesson.video_url and active_lesson.video_url.split('?')[0].lower().endswith(('.mp4','.webm','.ogg','.mov','.m4v')) %}
          <div class="udemy-video-frame">
            {% if is_direct_video %}
              <video id="eli-lesson-video-player" controls playsinline preload="metadata" src="{{ active_lesson.video_url }}"></video>
            {% elif active_lesson.video_url %}
              <iframe id="eli-lesson-iframe-player" src="{{ active_lesson.video_url }}" title="{{ active_lesson.title }}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>
            {% else %}
              <div style="display:grid;place-items:center;height:100%;color:#fff">No video added for this lesson yet.</div>
            {% endif %}
          </div>

          <!-- Sequential 100% Watch Progress Tracker Bar -->
          <div class="watch-progress-banner">
            <div style="min-width:220px">
              <strong id="lesson-watch-status-title" style="display:block;color:#28104f;font-size:14px">
                {% if active_lesson.is_completed %}
                  ✅ Lesson Completed (100% Watched)
                {% else %}
                  ⏱ Mandatory Lesson Watch Progress ({{ active_lesson.duration_mins }} mins required)
                {% endif %}
              </strong>
              <small id="lesson-watch-status-sub" class="muted">
                {% if active_lesson.is_completed %}
                  You have completed this lesson and unlocked the next step!
                {% else %}
                  Watch this lesson until the end (100%) to unlock the next lesson.
                {% endif %}
              </small>
            </div>
            <div class="watch-progress-bar-track">
              <div id="lesson-watch-bar-fill" class="watch-progress-bar-fill" style="width:{{ '100%' if active_lesson.is_completed else '0%' }}"></div>
            </div>
            <span id="lesson-watch-pct-badge" class="pill" style="background:#28104f;color:#ffde00;font-weight:900">
              {{ '100%' if active_lesson.is_completed else '0%' }}
            </span>
          </div>

          <div class="udemy-lesson-head">
            <h1>{{ active_lesson.title }}</h1>
            <span class="pill">⏱ {{ active_lesson.duration_mins }} mins</span>
          </div>
          <p class="udemy-lesson-desc">{{ active_lesson.description or 'Watch the full lesson video above to unlock the next lesson in your course.' }}</p>

          <div class="udemy-nav-actions">
            {% set prev_l = None %}
            {% set next_l = None %}
            {% for l in all_lessons %}
              {% if loop.previtem and all_lessons[loop.index0 - 1].id == active_lesson.id %}{% set next_l = l %}{% endif %}
              {% if l.id == active_lesson.id and loop.index0 > 0 %}{% set prev_l = all_lessons[loop.index0 - 1] %}{% endif %}
            {% endfor %}

            {% if prev_l %}
              <a class="btn btn-purple" href="{{ url_for('online_course_learn', course_id=course.id, lesson=prev_l.id) }}">← Previous Lesson</a>
            {% else %}
              <div></div>
            {% endif %}

            {% if next_l %}
              <a id="eli-next-lesson-btn"
                 class="btn btn-yellow"
                 href="{{ url_for('online_course_learn', course_id=course.id, lesson=next_l.id) }}"
                 style="{{ '' if active_lesson.is_completed else 'opacity:0.48;pointer-events:none;cursor:not-allowed' }}">
                {% if active_lesson.is_completed %}Next Lesson →{% else %}🔒 Watch 100% to Unlock Next Lesson{% endif %}
              </a>
            {% else %}
              <button type="button"
                      id="eli-complete-course-btn"
                      class="btn btn-yellow"
                      onclick="document.getElementById('eli-certificate-modal').hidden=false;"
                      {% if not active_lesson.is_completed %}disabled style="opacity:0.48;cursor:not-allowed"{% endif %}>
                {% if active_lesson.is_completed %}🎓 Complete Course &amp; Claim Certificate ✓{% else %}🔒 Watch 100% to Complete Course{% endif %}
              </button>
            {% endif %}
          </div>

          <!-- CONGRATULATIONS & OFFICIAL CERTIFICATE REQUEST MODAL (When 100% Completed) -->
          <div id="eli-certificate-modal" {% if not (course_100_percent and not cert_request) %}hidden{% endif %} style="margin-top:28px;padding:28px;border-radius:24px;background:linear-gradient(145deg,#28104f 0%,#47257A 60%,#5e339e 100%);color:#fff;border:2px solid #ffde00;box-shadow:0 20px 50px rgba(40,16,79,.28)">
            {% if cert_request %}
              <div style="display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap">
                <div>
                  <span class="pill" style="background:#22c55e;color:#fff;font-weight:900;margin-bottom:8px">🎓 CERTIFICATE REQUEST SUBMITTED</span>
                  <h2 style="color:#fff;margin:4px 0 6px">Congratulations, {{ cert_request.student_english_name }}!</h2>
                  <p style="color:rgba(255,255,255,.9);margin:0">You have completed 100% of <strong>{{ course.title }}</strong>! Your certificate request (Code: <strong>{{ cert_request.verification_code }}</strong>) has been sent to ELI Administration.</p>
                </div>
                {% if cert_request.status == 'issued' and cert_request.certificate_image_path %}
                  <div style="display:flex;gap:8px;flex-wrap:wrap">
                    <a class="btn btn-yellow" href="{{ url_for('download_certificate_pdf', cert_id=cert_request.id) }}" download style="color:#28104f">📄 Download Official Certificate (PDF — Ready to Print) 🎓</a>
                    <a class="btn btn-purple" href="{{ url_for('static', filename=cert_request.certificate_image_path) }}" download="ELI_Certificate_{{ cert_request.student_english_name|replace(' ', '_') }}.png" style="border:1px solid rgba(255,255,255,.35)">🖼️ Download Image (PNG)</a>
                  </div>
                {% else %}
                  <span class="pill" style="background:rgba(255,222,0,.22);color:#ffde00;border:1px solid #ffde00">⏳ Being Prepared by ELI Administration</span>
                {% endif %}
              </div>
              {% if cert_request.status == 'issued' and cert_request.certificate_image_path %}
                <div style="margin-top:18px;padding:14px;border-radius:16px;background:rgba(255,255,255,.1)">
                  <img src="{{ url_for('static', filename=cert_request.certificate_image_path) }}" alt="Your Official ELI Certificate" style="width:100%;max-width:680px;border-radius:12px;display:block;margin:0 auto;box-shadow:0 12px 32px rgba(0,0,0,.35)">
                </div>
              {% endif %}
            {% else %}
              <span class="pill" style="background:#ffde00;color:#28104f;font-weight:900;margin-bottom:10px">🎉 CONGRATULATIONS · 100% COURSE COMPLETED!</span>
              <h2 style="color:#fff;margin:4px 0 8px">You Have Completed {{ course.title }}!</h2>
              <p style="color:rgba(255,255,255,.9);margin:0 0 18px;line-height:1.6">Please enter your <strong>Full Name (First Name &amp; Last Name) in English</strong> exactly as you want it printed on your official ELI Institute Certificate, along with your email address. Once submitted, ELI Administration will prepare and send your certificate directly to your Email and Course Chat!</p>

              <form method="post" action="{{ url_for('request_online_course_certificate', course_id=course.id) }}" style="background:rgba(255,255,255,.1);padding:20px;border-radius:18px;border:1px solid rgba(255,255,255,.22)">
                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:14px">
                  <div class="field" style="margin:0">
                    <label style="color:#ffde00;font-weight:850">Full Name in English (First &amp; Last Name for Certificate) *</label>
                    <input type="text" name="student_english_name" required maxlength="120" value="{{ course.student_full_name }}" placeholder="e.g. Aya Rehman Dehbi" style="background:#fff;color:#28104f;font-weight:800">
                  </div>
                  <div class="field" style="margin:0">
                    <label style="color:#ffde00;font-weight:850">Email Address (to receive your Certificate) *</label>
                    <input type="email" name="student_email" required maxlength="160" value="{{ course.reg_email or course.acct_email or '' }}" placeholder="yourname@gmail.com" style="background:#fff;color:#28104f">
                  </div>
                </div>
                <button type="submit" class="btn btn-yellow full" style="margin-top:16px;color:#28104f;font-size:15px">🎓 Request My Official Certificate Now →</button>
              </form>
            {% endif %}
          </div>

          {% if chat_messages %}
          <div style="margin-top:26px;padding:20px;border-radius:20px;background:#faf7ff;border:1.5px solid #e5d8f4">
            <h3 style="margin:0 0 12px;color:#47257A">💬 Course Messages &amp; Certificate Delivery from ELI Administration</h3>
            <div style="display:grid;gap:10px;max-height:320px;overflow-y:auto">
              {% for m in chat_messages %}
                <div style="padding:11px 15px;border-radius:14px;background:{{ '#fff' if m.sender_role == 'admin' else '#f1e8fb' }};border:1px solid #dfd2f0">
                  <small style="font-weight:800;color:#47257A;display:block;margin-bottom:4px">{{ '🛡️ ELI Administration' if m.sender_role == 'admin' else '👤 You' }} · {{ m.created_at[:16] }}</small>
                  <div style="white-space:pre-line;font-size:14px">{{ m.message_text | eli_chat_format(0) }}</div>
                </div>
              {% endfor %}
            </div>
          </div>
          {% endif %}
        {% else %}
          <div class="card"><p>No lessons have been added to this course yet.</p></div>
        {% endif %}
      </main>
    </div>

    {% if active_lesson and not active_lesson.is_completed %}
    <script>
      (() => {
        const courseId = {{ course.id }};
        const lessonId = {{ active_lesson.id }};
        const csrfToken = {{ csrf_token_value|tojson }};
        const requiredSeconds = Math.max(10, ({{ active_lesson.duration_mins or 1 }} * 60));
        const fillBar = document.getElementById('lesson-watch-bar-fill');
        const pctBadge = document.getElementById('lesson-watch-pct-badge');
        const titleEl = document.getElementById('lesson-watch-status-title');
        const subEl = document.getElementById('lesson-watch-status-sub');
        const nextBtn = document.getElementById('eli-next-lesson-btn');
        const completeBtn = document.getElementById('eli-complete-course-btn');
        const videoEl = document.getElementById('eli-lesson-video-player');
        let isCompleted = false;
        let maxWatchedTime = 0;

        async function markLessonCompletedOnServer(watchedSec) {
          if (isCompleted) return;
          isCompleted = true;
          if (fillBar) fillBar.style.width = '100%';
          if (pctBadge) pctBadge.textContent = '100%';
          if (titleEl) titleEl.textContent = '✅ Lesson Completed (100% Watched)!';
          if (subEl) subEl.textContent = 'Great job! The next lesson is now unlocked.';
          try {
            const fd = new FormData();
            fd.append('_csrf_token', csrfToken);
            fd.append('watched_seconds', String(Math.round(watchedSec || requiredSeconds)));
            const res = await fetch(`/course/${courseId}/lesson/${lessonId}/complete`, {
              method: 'POST',
              body: fd,
              credentials: 'same-origin'
            });
            if (res.ok) {
              if (nextBtn) {
                nextBtn.style.opacity = '1';
                nextBtn.style.pointerEvents = 'auto';
                nextBtn.style.cursor = 'pointer';
                nextBtn.textContent = 'Next Lesson →';
              }
              if (completeBtn) {
                completeBtn.disabled = false;
                completeBtn.style.opacity = '1';
                completeBtn.style.cursor = 'pointer';
                completeBtn.textContent = '🎓 Complete Course & Claim Certificate ✓';
                const certModal = document.getElementById('eli-certificate-modal');
                if (certModal) certModal.hidden = false;
              }
            }
          } catch (e) {}
        }

        if (videoEl) {
          // Prevent skipping forward past what the student has actually watched
          videoEl.addEventListener('timeupdate', () => {
            if (!videoEl.seeking && videoEl.currentTime > maxWatchedTime) {
              maxWatchedTime = videoEl.currentTime;
            }
            const totalDur = (videoEl.duration && isFinite(videoEl.duration) && videoEl.duration > 0)
              ? videoEl.duration
              : requiredSeconds;
            const pct = Math.min(100, Math.floor((maxWatchedTime / totalDur) * 100));
            if (fillBar) fillBar.style.width = pct + '%';
            if (pctBadge) pctBadge.textContent = pct + '%';
            if (pct >= 98) {
              markLessonCompletedOnServer(totalDur);
            }
          });
          videoEl.addEventListener('seeking', () => {
            if (!isCompleted && videoEl.currentTime > maxWatchedTime + 3) {
              videoEl.currentTime = maxWatchedTime;
            }
          });
          videoEl.addEventListener('ended', () => {
            markLessonCompletedOnServer(videoEl.duration || requiredSeconds);
          });
        } else {
          // For embedded YouTube/Vimeo lessons: track active watch time on the page up to the lesson's duration
          let activeSeconds = 0;
          const timer = setInterval(() => {
            if (document.hidden || isCompleted) return;
            activeSeconds += 1;
            const pct = Math.min(100, Math.floor((activeSeconds / requiredSeconds) * 100));
            if (fillBar) fillBar.style.width = pct + '%';
            if (pctBadge) pctBadge.textContent = pct + '%';
            if (activeSeconds >= requiredSeconds) {
              clearInterval(timer);
              markLessonCompletedOnServer(requiredSeconds);
            }
          }, 1000);
        }
      })();
    </script>
    {% endif %}
    """, course=course, chapters_data=chapters_data, active_lesson=active_lesson, all_lessons=all_lessons,
       completed_count=completed_count, total_lessons_count=total_lessons_count, progress_pct=progress_pct,
       course_100_percent=course_100_percent, cert_request=cert_request, chat_messages=chat_messages,
       csrf_token_value=get_csrf_token())
    return page(f"{course['title']} · Learning Room", content)


@app.route("/admin/courses", methods=["GET", "POST"])
@admin_required
def admin_managed_courses():
    upload_dir = os.path.join(BASE_DIR, "static", "course_covers")
    os.makedirs(upload_dir, exist_ok=True)
    edit_id = request.args.get("edit", type=int)
    editing = None
    with get_db() as conn:
        # Be defensive with older production databases: add the soft-delete flag
        # here as well as during normal startup, without changing any course rows.
        managed_columns = {row[1] for row in conn.execute("PRAGMA table_info(managed_courses)").fetchall()}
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
        if edit_id:
            editing = conn.execute("SELECT * FROM managed_courses WHERE id=? AND course_type='online' AND deleted=0", (edit_id,)).fetchone()
            if not editing: abort(404)
    if request.method == "POST":
        action = request.form.get("action", "add")
        course_id = request.form.get("course_id", type=int)
        with get_db() as conn:
            if action in {"hide", "show"}:
                conn.execute("UPDATE managed_courses SET active=? WHERE id=? AND course_type='online'", (1 if action == "show" else 0, course_id))
                conn.commit(); flash("Course visibility updated.")
            elif action == "delete":
                if course_id:
                    target = conn.execute("SELECT id, image_path, video_url FROM managed_courses WHERE id=? AND course_type='online'", (course_id,)).fetchone()
                    if target:
                        lesson_vids = conn.execute(
                            """SELECT l.video_url FROM course_lessons l
                               JOIN course_chapters ch ON ch.id = l.chapter_id
                               WHERE ch.course_id = ?""",
                            (course_id,),
                        ).fetchall()
                        for lv in lesson_vids:
                            delete_local_static_file(lv["video_url"])
                        delete_local_static_file(target["image_path"])
                        delete_local_static_file(target["video_url"])
                        conn.execute("DELETE FROM course_lessons WHERE chapter_id IN (SELECT id FROM course_chapters WHERE course_id=?)", (course_id,))
                        conn.execute("DELETE FROM course_chapters WHERE course_id=?", (course_id,))
                        conn.execute("DELETE FROM online_course_registrations WHERE course_id=?", (course_id,))
                        conn.execute("DELETE FROM managed_courses WHERE id=?", (course_id,))
                        conn.commit()
                        flash("Course and all its uploaded images/videos have been permanently deleted from the database and server files.", "success")
                    else:
                        flash("This course was not found or has already been deleted.", "info")
            elif action in {"add", "edit"}:
                title=request.form.get("title", "").strip(); category=request.form.get("category", ""); required=request.form.get("required_level", "").strip()
                description=request.form.get("description", "").strip()
                image_path = (request.form.get("image_path") or request.form.get("existing_image") or "").strip()[:250]
                if request.form.get("remove_image") == "1":
                    image_path = ""
                uploaded_img = request.files.get("course_image")
                if uploaded_img and uploaded_img.filename:
                    ext = os.path.splitext(secure_filename(uploaded_img.filename))[1].lower()
                    if ext not in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
                        flash("Please upload a JPG, PNG, WEBP, or GIF image for the course cover.", "error")
                        return redirect(url_for("admin_managed_courses", edit=course_id if action == "edit" else None))
                    stored_name = f"course_{uuid.uuid4().hex[:16]}{ext}"
                    uploaded_img.save(os.path.join(upload_dir, stored_name))
                    image_path = f"course_covers/{stored_name}"

                video_upload_dir = os.path.join(BASE_DIR, "static", "course_videos")
                os.makedirs(video_upload_dir, exist_ok=True)
                uploaded_course_vid = request.files.get("course_video_file")
                if uploaded_course_vid and uploaded_course_vid.filename:
                    v_ext = os.path.splitext(secure_filename(uploaded_course_vid.filename))[1].lower()
                    if v_ext not in {".mp4", ".webm", ".ogg", ".mov", ".m4v"}:
                        flash("Supported video file formats: MP4, WEBM, OGG, MOV, M4V.", "error")
                        return redirect(url_for("admin_managed_courses", edit=course_id if action == "edit" else None))
                    stored_vname = f"course_main_{uuid.uuid4().hex[:14]}{v_ext}"
                    uploaded_course_vid.save(os.path.join(video_upload_dir, stored_vname))
                    video_url = url_for("static", filename=f"course_videos/{stored_vname}")
                elif request.form.get("remove_course_video") == "1":
                    video_url = ""
                else:
                    try:
                        video_url = safe_video_url(request.form.get("video_url", "")) or ""
                    except ValueError as exc:
                        video_url = None
                        flash(str(exc), "error")
                price_dzd = max(100, request.form.get("price_dzd", type=int) or 4500)
                original_price_dzd = max(0, request.form.get("original_price_dzd", type=int) or 0)
                monthly_price_dzd = max(0, request.form.get("monthly_price_dzd", type=int) or 0)
                session_price_dzd = max(0, request.form.get("session_price_dzd", type=int) or 0)
                hours_text = (request.form.get("hours_text") or "").strip()[:120]
                price_note = (request.form.get("price_note") or "").strip()[:140]
                all_cats = get_all_categories()
                if title and category in all_cats and required in CEFR_LEVELS and video_url is not None:
                    vals=(title[:120],description[:3000],category,required,image_path[:250],video_url,price_dzd,original_price_dzd,monthly_price_dzd,session_price_dzd,hours_text,price_note)
                    if action == "edit":
                        old_c = conn.execute("SELECT image_path, video_url FROM managed_courses WHERE id=?", (course_id,)).fetchone()
                        old_img = (old_c["image_path"] or "").strip() if old_c else ""
                        old_v = (old_c["video_url"] or "").strip() if old_c else ""
                        if old_img and old_img != image_path[:250]:
                            delete_local_static_file(old_img)
                        if old_v and old_v != video_url:
                            delete_local_static_file(old_v)
                        conn.execute("UPDATE managed_courses SET title=?,description=?,category=?,required_level=?,image_path=?,video_url=?,price_dzd=?,original_price_dzd=?,monthly_price_dzd=?,session_price_dzd=?,hours_text=?,price_note=? WHERE id=? AND course_type='online'", (*vals,course_id))
                        # Also sync the updated course video_url into its default/empty lessons so the video plays immediately in the course room!
                        if video_url:
                            conn.execute(
                                """UPDATE course_lessons
                                   SET video_url = ?
                                   WHERE chapter_id IN (SELECT id FROM course_chapters WHERE course_id = ?)
                                     AND (TRIM(video_url) = '' OR video_url = ? OR video_url LIKE '%dQw4w9WgXcQ%')""",
                                (video_url, course_id, old_v),
                            )
                        flash("Course, price, and video updated successfully.", "success")
                    else:
                        cur = conn.execute("INSERT INTO managed_courses(title,description,category,course_type,required_level,image_path,active,created_at,video_url,price_dzd,original_price_dzd,monthly_price_dzd,session_price_dzd,hours_text,price_note) VALUES(?,?,?,'online',?,?,1,?,?,?,?,?,?,?,?)",(title[:120],description[:3000],category,required,image_path[:250],datetime.now().strftime("%Y-%m-%d %H:%M:%S"),video_url,price_dzd,original_price_dzd,monthly_price_dzd,session_price_dzd,hours_text,price_note))
                        new_cid = cur.lastrowid
                        c_cur = conn.execute("INSERT INTO course_chapters(course_id, title, position) VALUES(?, 'Chapter 1: Introduction & Fundamentals', 0)", (new_cid,))
                        default_v = video_url or ""
                        conn.execute("INSERT INTO course_lessons(chapter_id, title, video_url, description, duration_mins, position) VALUES(?, '1.1 Welcome & Overview', ?, 'Introduction to this course and learning objectives.', 10, 0)", (c_cur.lastrowid, default_v))
                        flash("Online course published! Click 'Chapters & Videos' anytime to add or edit more lessons.", "success")
                    conn.commit()
                elif video_url is not None: flash("Please complete the title, category, and minimum level.")
        return redirect(url_for("admin_managed_courses"))
    with get_db() as conn:
        rows=conn.execute("SELECT c.*, (SELECT COUNT(*) FROM online_course_registrations r WHERE r.course_id=c.id) AS registrations, (SELECT COUNT(*) FROM course_chapters ch WHERE ch.course_id=c.id AND ch.active=1) AS chapters_count, (SELECT COUNT(*) FROM course_lessons l JOIN course_chapters ch ON ch.id=l.chapter_id WHERE ch.course_id=c.id AND ch.active=1 AND l.active=1) AS lessons_count FROM managed_courses c WHERE c.course_type='online' AND c.deleted=0 ORDER BY c.active DESC,c.category,c.required_level,c.id DESC").fetchall()
        legacy_count=conn.execute("SELECT COUNT(*) FROM managed_courses WHERE course_type!='online'").fetchone()[0]
    content=render_template_string("""
    <style>
      .course-admin-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.course-admin-help{background:#f6f0fc;border:1px solid #e8dcf5;border-radius:14px;padding:16px;color:#402064}.course-admin-table td{vertical-align:middle}.course-actions{display:flex;gap:7px;flex-wrap:wrap}.danger-action{background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df}
      .course-cover-thumb{width:84px;height:56px;object-fit:cover;border-radius:10px;border:1px solid #e4d7f5;display:block;background:#f7f2fc}
      .admin-confirm-overlay{position:fixed;inset:0;background:rgba(28,13,44,.62);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);display:none;align-items:center;justify-content:center;padding:20px;z-index:99999}.admin-confirm-overlay.is-open{display:flex;animation:eliModalFade .22s ease-out}.admin-confirm-dialog{position:relative;width:min(100%,440px);overflow:hidden;background:linear-gradient(180deg,#fff 0%,#fdfbff 100%);border:1px solid #e9def5;border-radius:26px;padding:30px 28px 25px;text-align:center;box-shadow:0 28px 90px rgba(32,13,54,.32);animation:eliModalPop .26s cubic-bezier(.2,.8,.2,1);font-family:inherit}.admin-confirm-dialog:before{content:"";position:absolute;left:0;right:0;top:0;height:5px;background:linear-gradient(90deg,#6c3a9b,#b18add,#ffd84d)}.admin-confirm-close{position:absolute;right:15px;top:13px;width:34px;height:34px;border:0;border-radius:11px;background:#f4eefb;color:#6b4b87;font-size:24px;line-height:1;cursor:pointer}.admin-confirm-brand{display:flex;flex-direction:column;align-items:center;gap:10px;margin:4px 0 17px}.admin-confirm-icon{width:62px;height:62px;border-radius:21px;background:linear-gradient(145deg,#fff0f2,#ffe4ea);border:1px solid #ffd8e0;color:#a20a3b;display:grid;place-items:center;font-size:29px;font-weight:900;box-shadow:0 8px 20px #a20a3b12}.admin-confirm-eyebrow{font-size:10px;letter-spacing:1.8px;font-weight:900;color:#8a6aa8}.admin-confirm-dialog h2{margin:0 0 10px;color:var(--purple,#5d2d86);font-size:clamp(21px,4vw,25px);letter-spacing:-.4px;line-height:1.25}.admin-confirm-dialog p{max-width:340px;margin:0 auto;color:var(--muted,#71677c);font-size:14px;line-height:1.75;overflow-wrap:anywhere}.admin-confirm-note{display:flex;align-items:center;justify-content:center;gap:8px;margin:18px auto 0;padding:10px 12px;border:1px solid #eee5f7;border-radius:12px;background:#faf7fe;color:#7a688c;font-size:11px;line-height:1.5}.admin-confirm-note-dot{width:7px;height:7px;flex:0 0 7px;border-radius:50%;background:#a58ac5}.admin-confirm-actions{display:flex;justify-content:center;gap:11px;margin-top:23px}.admin-confirm-actions .btn{flex:1;min-height:46px;border-radius:13px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;transition:transform .16s ease,box-shadow .16s ease,background .16s ease}.admin-confirm-actions .btn:hover{transform:translateY(-1px)}.confirm-cancel{background:#f1eafa;color:#5d2d86;border:1px solid #e7daf5}.confirm-cancel:hover{background:#e9def6}.confirm-delete{background:linear-gradient(135deg,#a20a3b,#c32c55);color:#fff;border:1px solid #a20a3b;box-shadow:0 7px 16px #a20a3b24}.confirm-delete:hover{background:linear-gradient(135deg,#870832,#a20a3b);box-shadow:0 9px 20px #a20a3b30}.confirm-delete span{margin-right:5px}@keyframes eliModalFade{from{opacity:0}to{opacity:1}}@keyframes eliModalPop{from{opacity:0;transform:translateY(12px) scale(.97)}to{opacity:1;transform:translateY(0) scale(1)}}@media(prefers-reduced-motion:reduce){.admin-confirm-overlay.is-open,.admin-confirm-dialog{animation:none}.admin-confirm-actions .btn{transition:none}}@media(max-width:650px){.course-admin-grid{grid-template-columns:1fr}.admin-confirm-dialog{padding:24px 18px 20px}.admin-confirm-actions{flex-direction:column-reverse}.admin-confirm-actions .btn{width:100%}}
    </style>
    <section class="hero"><div class="kicker">Admin · Online learning library</div><h1>Manage Online Courses</h1><p>Add, edit, hide, or delete courses, upload or download course card images, and manage all chapters and video lessons.</p><a class="btn btn-yellow" href="{{url_for('admin_course_page_cards')}}">Manage Courses Page Categories & Images →</a></section>
    <section class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">
        <h2 style="margin:0">{{ 'Edit Online Course' if editing else 'Add Online Course' }}</h2>
        {% if editing %}
          <a class="btn btn-yellow" href="{{ url_for('admin_course_curriculum', course_id=editing.id) }}" style="color:#25103f">Edit Chapters &amp; Video Lessons →</a>
        {% endif %}
      </div>
      <div class="course-admin-help" style="margin-top:14px"><strong>Course visibility &amp; cover image</strong><p style="margin:6px 0 0">Each course is assigned to one student category and a <strong>minimum English level</strong> (from that level and above). You can upload a cover photo directly from your device (JPG, PNG, WEBP, GIF) and download it anytime.</p></div>
      <form method="post" enctype="multipart/form-data" style="margin-top:18px"><input type="hidden" name="_csrf_token" value="{{csrf_token_value}}"><input type="hidden" name="action" value="{{'edit' if editing else 'add'}}">{% if editing %}<input type="hidden" name="course_id" value="{{editing.id}}">{% endif %}
      <div class="course-admin-grid">
        <div class="field"><label>Course title *</label><input name="title" required maxlength="120" value="{{editing.title if editing else ''}}" placeholder="e.g. English Grammar — A1"></div>
        <div class="field"><label>Student category *</label><select name="category" required><option value="">Choose category</option>{% for k,v in CATEGORIES.items() %}<option value="{{k}}" {% if editing and editing.category==k %}selected{% endif %}>{{v.name}}</option>{% endfor %}</select></div>
        <div class="field"><label>Minimum course level (from this level &amp; above) *</label><select name="required_level" required><option value="">Choose minimum level</option>{% for l in LEVELS %}<option value="{{l}}" {% if (editing and editing.required_level==l) or (not editing and l=='A0') %}selected{% endif %}>{{l}} and above ({{l}}+)</option>{% endfor %}</select></div>
        <div class="field">
          <label>Upload Course Card Cover Image (JPG, PNG, WEBP)</label>
          <input type="file" name="course_image" accept=".jpg,.jpeg,.png,.webp,.gif" style="padding:10px;border:1px solid #d9d0e9;border-radius:12px;background:#fff;width:100%">
          <input type="hidden" name="existing_image" id="mc-existing-image" value="{{editing.image_path if editing else ''}}">
          <input type="hidden" name="remove_image" id="mc-remove-image-flag" value="0">
          <small class="muted" style="display:block;margin-top:4px">Or enter an existing static path (optional): <input id="mc-manual-image-path" name="image_path" maxlength="250" value="{{editing.image_path if editing else ''}}" placeholder="e.g. course-options/adults-online.jpg" style="margin-top:4px;padding:8px 11px;min-height:36px;font-size:13px"></small>
          {% if editing and editing.image_path %}
            <div class="eli-saved-file-notice" style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin-top:10px;padding:11px 14px;border:1.5px solid #bfe6ce;border-radius:12px;background:#f0fbf4">
              <img src="{{ url_for('static', filename=editing.image_path) }}" alt="" style="width:78px;height:52px;object-fit:cover;border-radius:8px;border:1px solid #b7e4c7">
              <div style="flex:1;min-width:140px">
                <strong style="font-size:13px;color:#176b3a;display:block">Image attached</strong>
                <small class="muted">{{ editing.image_path }}</small>
              </div>
              <a class="btn btn-purple" style="padding:7px 12px;min-height:34px;font-size:12px" href="{{ url_for('static', filename=editing.image_path) }}" download>Download Image</a>
              <button type="button" class="btn" data-eli-remove-saved="mc-remove-image-flag" data-eli-clear-path="mc-manual-image-path" style="padding:7px 12px;min-height:34px;font-size:12px;background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df">Delete Image</button>
            </div>
          {% endif %}
        </div>
        <div class="field" style="grid-column:1/-1;padding:16px;border-radius:16px;background:#faf7ff;border:1.5px solid #dfd0f2">
          <strong style="display:block;color:#28104f;font-size:15px;margin-bottom:8px">💳 Course Pricing, Hours &amp; Discount (DZD)</strong>
          <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:12px">
            <div class="field" style="margin:0">
              <label>Current Price (DZD) *</label>
              <input type="number" name="price_dzd" min="100" step="100" required value="{{ editing.price_dzd if editing and editing.price_dzd else 4500 }}">
            </div>
            <div class="field" style="margin:0">
              <label>Original Price (Before Discount DZD)</label>
              <input type="number" name="original_price_dzd" min="0" step="100" value="{{ editing.original_price_dzd if editing and editing.original_price_dzd else 0 }}" placeholder="0 = No discount">
            </div>
            <div class="field" style="margin:0">
              <label>Monthly Price (In Parentheses DZD)</label>
              <input type="number" name="monthly_price_dzd" min="0" step="100" value="{{ editing.monthly_price_dzd if editing and editing.monthly_price_dzd else 0 }}" placeholder="0 = Hide monthly">
            </div>
            <div class="field" style="margin:0">
              <label>Price Per Session (For VIP / Optional DZD)</label>
              <input type="number" name="session_price_dzd" min="0" step="100" value="{{ editing.session_price_dzd if editing and editing.session_price_dzd else 0 }}" placeholder="0 = Hide per-session">
            </div>
            <div class="field" style="margin:0">
              <label>Study Hours / Duration</label>
              <input type="text" name="hours_text" maxlength="120" value="{{ editing.hours_text if editing and editing.hours_text is not none else '40 Hours' }}" placeholder="e.g. 40 Hours">
            </div>
            <div class="field" style="margin:0">
              <label>Offer / Discount Note</label>
              <input type="text" name="price_note" maxlength="140" value="{{ editing.price_note if editing and editing.price_note else '' }}" placeholder="e.g. 20% OFF for 40+ Hours">
            </div>
          </div>
          <small class="muted" style="display:block;margin-top:6px">When Original Price is higher than Current Price, both the Original Price and Monthly Price <code>(in parentheses)</code> are crossed out together.</small>
        </div>
        <div class="field" style="grid-column:1/-1"><label>Description</label><textarea name="description" rows="4" maxlength="3000">{{editing.description if editing else ''}}</textarea></div>
        <div class="field" style="grid-column:1/-1;padding:16px;border:1.5px solid #e4d6f5;border-radius:16px;background:#faf7ff">
          <label style="color:var(--purple);font-size:15px">Course Video — Paste a YouTube / Vimeo Link OR Upload a Video File (Any Size)</label>
          <input type="text" id="mc-video-url-input" name="video_url" value="{{editing.video_url if editing else ''}}" placeholder="Paste YouTube link (e.g. https://www.youtube.com/watch?v=... or https://youtu.be/...) or Vimeo link" style="background:#fff;margin-bottom:10px">
          <label style="font-size:13px;color:#47257A">Or Upload Video File Directly from Computer (MP4, WebM, MOV — Any Size)</label>
          <input type="file" name="course_video_file" accept="video/mp4,video/webm,video/ogg,video/quicktime,.mp4,.webm,.ogg,.mov,.m4v" style="padding:10px;border:1px solid #d9d0e9;border-radius:12px;background:#fff;width:100%">
          <input type="hidden" name="remove_course_video" id="mc-remove-video-flag" value="0">
          {% if editing and editing.video_url %}
            <div class="eli-saved-file-notice" style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-top:12px;padding:11px 14px;border:1.5px solid #bfe6ce;border-radius:12px;background:#f0fbf4">
              <div style="flex:1;min-width:180px">
                <strong style="font-size:13px;color:#176b3a;display:block">✓ Course Video Attached &amp; Active</strong>
                <small class="muted" style="word-break:break-all">{{ editing.video_url }}</small>
              </div>
              <button type="button" class="btn" data-eli-remove-saved="mc-remove-video-flag" data-eli-clear-path="mc-video-url-input" style="padding:7px 12px;min-height:34px;font-size:12px;background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df">Remove Video</button>
            </div>
          {% endif %}
        </div>
      </div>
      <div class="course-actions" style="margin-top:18px"><button class="btn btn-yellow" type="submit">{{'Save Changes' if editing else 'Publish Online Course'}} →</button>{% if editing %}<a class="btn" href="{{url_for('admin_managed_courses')}}">Cancel</a>{% endif %}</div></form></section>
    <section class="card"><h2>All online courses ({{ rows|length }})</h2>{% if rows %}<div style="overflow-x:auto"><table class="course-admin-table"><thead><tr><th>Card Image</th><th>Course</th><th>Category</th><th>Minimum Level</th><th>Curriculum</th><th>Students</th><th>Status</th><th>Actions</th></tr></thead><tbody>{% for c in rows %}<tr>
      <td>
        {% if c.image_path %}
          <div style="display:flex;flex-direction:column;gap:5px;align-items:flex-start">
            <img class="course-cover-thumb" src="{{ url_for('static', filename=c.image_path) }}" alt="{{ c.title }}">
            <a href="{{ url_for('static', filename=c.image_path) }}" download style="font-size:11px;font-weight:800;color:var(--purple);text-decoration:none">Download</a>
          </div>
        {% else %}
          <span class="muted">No image</span>
        {% endif %}
      </td>
      <td><strong>{{c.title}}</strong><br><small>{{c.description[:100]}}</small></td>
      <td>{{CATEGORIES[c.category].name if c.category in CATEGORIES else c.category}}</td>
      <td>
        <span class="pill">{{c.required_level}} &amp; above</span><br>
        <strong style="color:#28104f;font-size:13px">{{ c.price_dzd or 4500 }} DZD</strong>
        {% if c.original_price_dzd and c.original_price_dzd > (c.price_dzd or 4500) %}
          <small style="text-decoration:line-through;color:#a20a3b;margin-left:4px">{{ c.original_price_dzd }} DZD</small>
        {% endif %}
      </td>
      <td><span class="pill" style="background:#f2ebfb;color:#47257A">{{ c.chapters_count }} Ch · {{ c.lessons_count }} Lessons</span></td>
      <td>{{c.registrations}}</td>
      <td>{{'Published' if c.active else 'Hidden'}}</td>
      <td><div class="course-actions"><a class="btn btn-purple" href="{{url_for('admin_managed_courses',edit=c.id)}}">Edit Course</a><a class="btn btn-yellow" href="{{url_for('admin_course_curriculum',course_id=c.id)}}" style="color:#25103f">Chapters &amp; Videos</a><form method="post"><input type="hidden" name="_csrf_token" value="{{csrf_token_value}}"><input type="hidden" name="action" value="{{'hide' if c.active else 'show'}}"><input type="hidden" name="course_id" value="{{c.id}}"><button class="btn" type="submit">{{'Hide' if c.active else 'Show'}}</button></form><form method="post" class="course-delete-form" data-confirm-title="Delete this course?" data-confirm-message="{{ c.title }} will be removed from the ELI website. Student names, registrations, and payment records will remain saved."><input type="hidden" name="_csrf_token" value="{{csrf_token_value}}"><input type="hidden" name="action" value="delete"><input type="hidden" name="course_id" value="{{c.id}}"><button class="btn danger-action" type="submit">Delete</button></form></div></td></tr>{% endfor %}</tbody></table></div>{% else %}<p class="muted">No online courses have been added yet.</p>{% endif %}</section>
    
    <script>
      (() => { const overlay=document.getElementById('admin-confirm-overlay'); if(!overlay)return; let pendingForm=null; const title=overlay.querySelector('#admin-confirm-title'); const message=overlay.querySelector('#admin-confirm-message'); const yes=overlay.querySelector('#admin-confirm-yes'); const cancel=overlay.querySelector('#admin-confirm-cancel'); const closeButton=overlay.querySelector('#admin-confirm-close');
        document.querySelectorAll('form[data-confirm-title]').forEach(form=>form.addEventListener('submit',event=>{if(form.dataset.confirmed==='yes')return;event.preventDefault();pendingForm=form;title.textContent=form.dataset.confirmTitle||'Are you sure?';message.textContent=form.dataset.confirmMessage||'This action cannot be undone.';overlay.classList.add('is-open');overlay.setAttribute('aria-hidden','false');yes.focus();}));
        const close=()=>{overlay.classList.remove('is-open');overlay.setAttribute('aria-hidden','true');pendingForm=null;}; cancel.addEventListener('click',close); if(closeButton)closeButton.addEventListener('click',close); overlay.addEventListener('click',e=>{if(e.target===overlay)close()}); document.addEventListener('keydown',e=>{if(e.key==='Escape'&&overlay.classList.contains('is-open'))close()}); yes.addEventListener('click',()=>{if(pendingForm){pendingForm.dataset.confirmed='yes';pendingForm.requestSubmit(pendingForm.querySelector('button[type="submit"]'));}});
      })();
    </script>
    <section class="card"><h2>In-Class & Live topics</h2><p>Manage these through schedules. Live schedules can include Zoom or Google Meet links.</p><a class="btn btn-purple" href="{{url_for('admin_schedules')}}">Open Manage Schedules →</a>{% if legacy_count %}<p class="muted">{{legacy_count}} older non-online entries are retained safely.</p>{% endif %}</section>
    """,rows=rows,legacy_count=legacy_count,editing=editing,CATEGORIES=get_all_categories(),LEVELS=CEFR_LEVELS,csrf_token_value=get_csrf_token())
    return page("Manage Online Courses",content)


@app.route("/admin/course-page", methods=["GET", "POST"])
@admin_required
def admin_course_page_cards():
    upload_dir = os.path.join(BASE_DIR, "static", "course_categories")
    os.makedirs(upload_dir, exist_ok=True)
    if request.method == "POST":
        action = request.form.get("action", "save")
        card_id = request.form.get("card_id", type=int)
        with get_db() as conn:
            if action == "delete" and card_id:
                old_card = conn.execute("SELECT image_path, inclass_individual_image, inclass_group_image FROM course_page_cards WHERE id=? AND is_default=0", (card_id,)).fetchone()
                if old_card:
                    delete_local_static_file(old_card["image_path"])
                    delete_local_static_file(old_card["inclass_individual_image"])
                    delete_local_static_file(old_card["inclass_group_image"])
                conn.execute("DELETE FROM course_page_cards WHERE id=? AND is_default=0", (card_id,))
                conn.commit(); flash("Custom course category and its uploaded images removed from database and files.", "success")
            elif action == "save":
                title = request.form.get("title", "").strip()[:100]
                subtitle = request.form.get("subtitle", "").strip()[:100]
                description = request.form.get("description", "").strip()[:1200]
                bullet_points = request.form.get("bullet_points", "").strip()[:2000]
                teaching_method = request.form.get("teaching_method", "").strip()[:1000]
                what_you_learn_title = request.form.get("what_you_learn_title", "").strip()[:120] or "What You'll Learn"
                what_you_learn = request.form.get("what_you_learn", "").strip()[:4000]
                destination = request.form.get("destination", "/courses").strip()
                if not destination.startswith("/") or destination.startswith("//"):
                    destination = "/courses"
                display_on = 1 if request.form.get("display_on_courses") else 0
                display_students = 1 if request.form.get("display_for_students") else 0
                placement_test_category = request.form.get("placement_test_category", "adults").strip().lower()
                if placement_test_category not in CATEGORIES:
                    placement_test_category = "adults"
                minimum_level = request.form.get("minimum_level", "A0").strip().upper()
                if minimum_level not in CEFR_LEVELS:
                    minimum_level = "A0"
                show_start_beginning = 1 if request.form.get("show_start_beginning") else 0
                show_take_test = 1 if request.form.get("show_take_test") else 0
                if not show_start_beginning and not show_take_test:
                    show_take_test = 1
                uploaded = request.files.get("image")
                image_path = "" if request.form.get("remove_cat_image") == "1" else request.form.get("existing_image", "").strip()[:250]
                if uploaded and uploaded.filename:
                    ext = os.path.splitext(secure_filename(uploaded.filename))[1].lower()
                    if ext not in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
                        flash("Please upload a JPG, PNG, WEBP, or GIF image.", "error")
                        return redirect(url_for("admin_course_page_cards"))
                    stored = f"category_{uuid.uuid4().hex}{ext}"
                    uploaded.save(os.path.join(upload_dir, stored))
                    image_path = f"course_categories/{stored}"

                inclass_images = {}
                for field_name in ("inclass_individual_image", "inclass_group_image"):
                    if request.form.get("remove_" + field_name) == "1":
                        path_value = ""
                    else:
                        path_value = request.form.get("existing_" + field_name, "").strip()[:250]
                    image_upload = request.files.get(field_name)
                    if image_upload and image_upload.filename:
                        ext = os.path.splitext(secure_filename(image_upload.filename))[1].lower()
                        if ext not in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
                            flash("Please upload JPG, PNG, WEBP, or GIF images.", "error")
                            return redirect(url_for("admin_course_page_cards"))
                        stored = f"category_{uuid.uuid4().hex}{ext}"
                        image_upload.save(os.path.join(upload_dir, stored))
                        path_value = f"course_categories/{stored}"
                    inclass_images[field_name] = path_value
                if not title:
                    flash("Please enter a category title.", "error")
                else:
                    if card_id:
                        prev_card = conn.execute("SELECT image_path, inclass_individual_image, inclass_group_image FROM course_page_cards WHERE id=?", (card_id,)).fetchone()
                        if prev_card:
                            if prev_card["image_path"] and prev_card["image_path"] != image_path:
                                delete_local_static_file(prev_card["image_path"])
                            if prev_card["inclass_individual_image"] and prev_card["inclass_individual_image"] != inclass_images["inclass_individual_image"]:
                                delete_local_static_file(prev_card["inclass_individual_image"])
                            if prev_card["inclass_group_image"] and prev_card["inclass_group_image"] != inclass_images["inclass_group_image"]:
                                delete_local_static_file(prev_card["inclass_group_image"])
                        conn.execute(
                            """UPDATE course_page_cards
                               SET title=?, subtitle=?, description=?, bullet_points=?, teaching_method=?, what_you_learn_title=?, what_you_learn=?,
                                   image_path=?, destination=?, display_on_courses=?, display_for_students=?,
                                   placement_test_category=?, inclass_individual_image=?, inclass_group_image=?,
                                   minimum_level=?, show_start_beginning=?, show_take_test=?
                               WHERE id=?""",
                            (title, subtitle, description, bullet_points, teaching_method, what_you_learn_title, what_you_learn,
                             image_path, destination, display_on, display_students,
                             placement_test_category, inclass_images["inclass_individual_image"],
                             inclass_images["inclass_group_image"],
                             minimum_level, show_start_beginning, show_take_test, card_id)
                        )
                    else:
                        key = "custom_" + uuid.uuid4().hex[:12]
                        conn.execute(
                            """INSERT INTO course_page_cards
                               (card_key, title, subtitle, description, bullet_points, teaching_method, what_you_learn_title, what_you_learn,
                                image_path, destination, is_default, display_on_courses, display_for_students,
                                active, position, placement_test_category, inclass_individual_image, inclass_group_image,
                                minimum_level, show_start_beginning, show_take_test)
                               VALUES(?,?,?,?,?,?,?,?,?,?,0,?,?,1,50,?,?,?,?,?,?)""",
                            (key, title, subtitle, description, bullet_points, teaching_method, what_you_learn_title, what_you_learn,
                             image_path, destination, display_on, display_students,
                             placement_test_category, inclass_images["inclass_individual_image"],
                             inclass_images["inclass_group_image"],
                             minimum_level, show_start_beginning, show_take_test)
                        )
                    conn.commit()
                    flash("Course category, minimum level, and starting options saved successfully.", "success")
        return redirect(url_for("admin_course_page_cards"))
    edit_id = request.args.get("edit", type=int)
    with get_db() as conn:
        cards = conn.execute("SELECT * FROM course_page_cards ORDER BY is_default DESC,position,id").fetchall()
        editing = conn.execute("SELECT * FROM course_page_cards WHERE id=?", (edit_id,)).fetchone() if edit_id else None
    content = render_template_string("""
    <section class="hero"><div class="kicker">Admin · Courses &amp; Details Page Manager</div><h1>Manage Course Categories</h1><p>Edit the three age-group cards or add custom categories. Control the <strong>Minimum Required Level</strong> (e.g. A0 vs. A1/B1+) and choose whether to show or hide <em>Start from the beginning</em> and <em>Start by Taking a Test</em>.</p></section>
    <style>.cat-admin-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:15px}.cat-admin-item{border:1px solid #eadff2;border-radius:16px;padding:16px;background:#fff}.cat-admin-actions{display:flex;gap:8px;flex-wrap:wrap}.cat-admin-item img{width:100%;height:145px;object-fit:cover;border-radius:12px}@media(max-width:650px){.cat-admin-grid{grid-template-columns:1fr}}</style>
    <section class="card"><h2>{{'Edit category & details page' if editing else 'Add a custom category & details page'}}</h2>
    <form method="post" enctype="multipart/form-data"><input type="hidden" name="_csrf_token" value="{{csrf_token_value}}"><input type="hidden" name="action" value="save">{% if editing %}<input type="hidden" name="card_id" value="{{editing.id}}">{% endif %}
    <div class="cat-admin-grid">
      <div class="field"><label>Card title *</label><input name="title" required maxlength="100" value="{{editing.title if editing else ''}}" placeholder="e.g. Exam Preparation"></div>
      <div class="field"><label>Subtitle</label><input name="subtitle" maxlength="100" value="{{editing.subtitle if editing else ''}}" placeholder="e.g. IELTS · TOEFL"></div>
      <div class="field" style="grid-column:1/-1"><label>Details about course or category (Description)</label><textarea name="description" rows="3" maxlength="1200">{{editing.description if editing else ''}}</textarea></div>
      <div class="field" style="grid-column:1/-1"><label>Checkmark Points (✓) — one point per line</label><textarea name="bullet_points" rows="4" maxlength="2000" placeholder="Speak confidently in everyday situations&#10;Build grammar and vocabulary step by step&#10;Small interactive groups">{{editing.bullet_points if editing else ''}}</textarea></div>
      <div class="field" style="grid-column:1/-1"><label>Our Teaching Method (short explanation)</label><textarea name="teaching_method" rows="2" maxlength="1000" placeholder="Short summary of our teaching method for this category...">{{editing.teaching_method if editing else ''}}</textarea></div>
      <div class="field" style="grid-column:1/-1"><label>What You'll Learn — Section Title</label><input type="text" name="what_you_learn_title" maxlength="120" placeholder="What You'll Learn" value="{{editing.what_you_learn_title if editing and editing.what_you_learn_title else "What You'll Learn"}}"></div>
      <div class="field" style="grid-column:1/-1"><label>What You'll Learn — Items (one per line, use Title | Description)</label><textarea name="what_you_learn" rows="6" maxlength="4000" placeholder="Real-Life Fluency | Speak naturally in daily and workplace situations&#10;Pronunciation Clarity | Master clear accent and intonation&#10;Practical Grammar | Use grammar naturally in speaking and writing">{{editing.what_you_learn if editing else ''}}</textarea></div>
      <div class="field">
        <label>Category / Details Photo (JPG, PNG, WEBP)</label>
        <input type="file" name="image" accept=".jpg,.jpeg,.png,.webp,.gif">
        <input type="hidden" name="existing_image" id="cat-existing-img" value="{{editing.image_path if editing else ''}}">
        <input type="hidden" name="remove_cat_image" id="remove-cat-image-flag" value="0">
        {% if editing and editing.image_path %}
          <div class="eli-saved-file-notice" style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:8px;padding:10px 12px;border:1.5px solid #bfe6ce;border-radius:12px;background:#f0fbf4">
            <img src="{{ url_for('static', filename=editing.image_path) }}" alt="" style="width:68px;height:46px;object-fit:cover;border-radius:8px">
            <div style="flex:1;min-width:120px">
              <strong style="display:block;font-size:12.5px;color:#176b3a">Image attached</strong>
              <small class="muted">{{editing.image_path}}</small>
            </div>
            <a class="btn btn-purple" style="padding:6px 10px;min-height:32px;font-size:11.5px" href="{{ url_for('static', filename=editing.image_path) }}" download>Download</a>
            <button type="button" class="btn" data-eli-remove-saved="remove-cat-image-flag" style="padding:6px 10px;min-height:32px;font-size:11.5px;background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df">Delete Image</button>
          </div>
        {% endif %}
      </div>
      <div class="field"><label>Destination (internal path)</label><input name="destination" value="{{editing.destination if editing else '/courses'}}" placeholder="/courses"></div>
      <div class="field"><label>Placement Test for this Category</label><select name="placement_test_category"><option value="adults" {% if not editing or editing.placement_test_category == 'adults' %}selected{% endif %}>Adults Test</option><option value="teens" {% if editing and editing.placement_test_category == 'teens' %}selected{% endif %}>Teens Test</option><option value="kids" {% if editing and editing.placement_test_category == 'kids' %}selected{% endif %}>Kids Test</option></select><small>Students choosing Start by Taking a Test in this category will receive this test.</small></div>
      <div class="field"><label>Minimum Required Level (from this level &amp; above) *</label><select name="minimum_level" id="cat-min-level-select">{% for l in LEVELS %}<option value="{{l}}" {% if (editing and (editing.minimum_level or 'A0') == l) or (not editing and l == 'A0') %}selected{% endif %}>{{l}} and above ({{l}}+)</option>{% endfor %}</select><small class="muted">If set to <strong>A0</strong>, students see both <em>Start from the beginning</em> and <em>Take a Test</em>. If set above A0 (e.g. A1, B1...), only <em>Take a Test</em> is shown automatically.</small></div>

      <div class="field" style="grid-column:1/-1;padding:16px 18px;border:1.5px solid #e4d6f5;border-radius:16px;background:#faf7ff">
        <label style="color:var(--purple);font-size:15px;margin-bottom:8px">Starting Page Options Control (After clicking "Start Now")</label>
        <p class="muted" style="margin:0 0 12px;font-size:13px">Control which starting cards appear to students for this category. When Minimum Level is higher than A0, <em>Start from the Beginning (A0)</em> is hidden automatically.</p>
        <div style="display:flex;gap:22px;flex-wrap:wrap">
          <label style="display:flex;align-items:center;gap:8px;font-weight:750;cursor:pointer">
            <input type="checkbox" name="show_start_beginning" id="chk-show-begin" value="1" {% if not editing or editing.show_start_beginning != 0 %}checked{% endif %} style="width:18px;height:18px;accent-color:var(--purple)">
            <span>Show "Start from the Beginning (A0)" option (when Minimum Level is A0)</span>
          </label>
          <label style="display:flex;align-items:center;gap:8px;font-weight:750;cursor:pointer">
            <input type="checkbox" name="show_take_test" id="chk-show-test" value="1" {% if not editing or editing.show_take_test != 0 %}checked{% endif %} style="width:18px;height:18px;accent-color:var(--purple)">
            <span>Show "Start by Taking a Placement Test" option</span>
          </label>
        </div>
      </div>

      <div class="field">
        <label>In-Class · Individual image (optional)</label>
        <input type="file" name="inclass_individual_image" accept=".jpg,.jpeg,.png,.webp,.gif">
        <input type="hidden" name="existing_inclass_individual_image" value="{{editing.inclass_individual_image if editing else ''}}">
        <input type="hidden" name="remove_inclass_individual_image" id="remove-inclass-indiv-flag" value="0">
        {% if editing and editing.inclass_individual_image %}
          <div class="eli-saved-file-notice" style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:8px;padding:10px 12px;border:1.5px solid #bfe6ce;border-radius:12px;background:#f0fbf4">
            <img src="{{ url_for('static', filename=editing.inclass_individual_image) }}" alt="" style="width:68px;height:46px;object-fit:cover;border-radius:8px">
            <div style="flex:1;min-width:120px">
              <strong style="display:block;font-size:12.5px;color:#176b3a">Image attached</strong>
              <small class="muted">{{editing.inclass_individual_image}}</small>
            </div>
            <a class="btn btn-purple" style="padding:6px 10px;min-height:32px;font-size:11.5px" href="{{ url_for('static', filename=editing.inclass_individual_image) }}" download>Download</a>
            <button type="button" class="btn" data-eli-remove-saved="remove-inclass-indiv-flag" style="padding:6px 10px;min-height:32px;font-size:11.5px;background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df">Delete Image</button>
          </div>
        {% else %}
          <small class="muted">Empty by default. Upload your own image when ready.</small>
        {% endif %}
      </div>
      <div class="field">
        <label>In-Class · Group image (optional)</label>
        <input type="file" name="inclass_group_image" accept=".jpg,.jpeg,.png,.webp,.gif">
        <input type="hidden" name="existing_inclass_group_image" value="{{editing.inclass_group_image if editing else ''}}">
        <input type="hidden" name="remove_inclass_group_image" id="remove-inclass-group-flag" value="0">
        {% if editing and editing.inclass_group_image %}
          <div class="eli-saved-file-notice" style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:8px;padding:10px 12px;border:1.5px solid #bfe6ce;border-radius:12px;background:#f0fbf4">
            <img src="{{ url_for('static', filename=editing.inclass_group_image) }}" alt="" style="width:68px;height:46px;object-fit:cover;border-radius:8px">
            <div style="flex:1;min-width:120px">
              <strong style="display:block;font-size:12.5px;color:#176b3a">Image attached</strong>
              <small class="muted">{{editing.inclass_group_image}}</small>
            </div>
            <a class="btn btn-purple" style="padding:6px 10px;min-height:32px;font-size:11.5px" href="{{ url_for('static', filename=editing.inclass_group_image) }}" download>Download</a>
            <button type="button" class="btn" data-eli-remove-saved="remove-inclass-group-flag" style="padding:6px 10px;min-height:32px;font-size:11.5px;background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df">Delete Image</button>
          </div>
        {% else %}
          <small class="muted">Empty by default. Upload your own image when ready.</small>
        {% endif %}
      </div>
    </div>
    <div style="display:flex;gap:18px;flex-wrap:wrap;margin:18px 0"><label><input type="checkbox" name="display_on_courses" {% if not editing or editing.display_on_courses %}checked{% endif %}> Show on the Courses page when visitors click Courses in the Header</label></div>
    <div class="cat-admin-actions"><button class="btn btn-yellow" type="submit">{{'Save Changes' if editing else 'Add Category'}}</button>{% if editing %}<a class="btn" href="{{url_for('admin_course_page_cards')}}">Cancel</a>{% endif %}</div></form></section>
    <script>
      (() => {
        const minSel = document.getElementById('cat-min-level-select');
        const chkBegin = document.getElementById('chk-show-begin');
        const chkTest = document.getElementById('chk-show-test');
        if (minSel && chkBegin && chkTest) {
          minSel.addEventListener('change', () => {
            if (minSel.value !== 'A0') {
              chkBegin.checked = false;
              chkTest.checked = true;
            } else {
              chkBegin.checked = true;
            }
          });
        }
      })();
    </script>
    <section class="card"><h2>Existing category cards</h2><div class="cat-admin-grid">{% for c in cards %}<article class="cat-admin-item">{% if c.image_path %}<img src="{{url_for('static',filename=c.image_path)}}" alt="">{% endif %}<h3>{{c.title}}</h3><p>{{c.description}}</p><small>{{'Default age group' if c.is_default else 'Custom category'}} · Min Level: <strong>{{c.minimum_level or 'A0'}}+</strong> · Test: {{c.placement_test_category|title}} · Options: {% if (c.minimum_level or 'A0') == 'A0' and c.show_start_beginning != 0 %}Start A0{% endif %}{% if (c.minimum_level or 'A0') == 'A0' and c.show_start_beginning != 0 and c.show_take_test != 0 %} + {% endif %}{% if c.show_take_test != 0 or (c.minimum_level or 'A0') != 'A0' %}Take Test{% endif %} · {{'Visible on Courses page' if c.display_on_courses else 'Hidden from Courses page'}}</small><div class="cat-admin-actions" style="margin-top:12px"><a class="btn btn-purple" href="{{url_for('admin_course_page_cards',edit=c.id)}}">Edit</a><a class="btn btn-yellow" href="{{url_for('category_details',card_id=c.id)}}" target="_blank">View Details Page ↗</a>{% if not c.is_default %}<form method="post" data-confirm-title="Delete this category?" data-confirm-message="This custom category card ({{ c.title }}) will be permanently removed." data-confirm-note="Default age-group categories are never deleted."><input type="hidden" name="_csrf_token" value="{{csrf_token_value}}"><input type="hidden" name="action" value="delete"><input type="hidden" name="card_id" value="{{c.id}}"><button class="btn" type="submit">Delete</button></form>{% endif %}</div></article>{% endfor %}</div></section>
    """,cards=cards,editing=editing,LEVELS=CEFR_LEVELS,csrf_token_value=get_csrf_token())
    return page("Manage Course Categories",content)


@app.route("/category-details/<int:card_id>")
def category_details(card_id):
    """View Details page for Adults, Teens, Kids, or any custom category added from Admin Dashboard."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM course_page_cards WHERE id=? AND active=1", (card_id,)).fetchone()
    if not row:
        abort(404)
    card = dict(row)
    raw_points = (card.get("bullet_points") or "").splitlines()
    points = [p.strip().lstrip("✓•-* ").strip() for p in raw_points if p.strip()]
    if not points:
        points = [
            "Build practical speaking, listening, reading, and writing skills",
            "Structured ELI levels from A0 beginner to C1 advanced",
            "Supportive teachers and interactive lessons tailored to your goals",
        ]
    teaching_method = (card.get("teaching_method") or "").strip() or (
        "Communicative, student-centered lessons with practical speaking activities and continuous teacher guidance."
    )
    what_you_learn_title = (card.get("what_you_learn_title") or "").strip() or "What You'll Learn"
    raw_wyl = (card.get("what_you_learn") or "").strip()
    if not raw_wyl:
        _ck = (card.get("card_key") or "").lower()
        if "kid" in _ck:
            raw_wyl = (
                "Phonics & Early Reading | Connect letters and sounds naturally to read stories aloud with joy and confidence.\n"
                "Playful Speaking & Songs | Practice everyday English phrases through songs, role-play, and interactive games.\n"
                "Core Everyday Vocabulary | Learn colors, numbers, family, school, and daily themes through visual flashcards.\n"
                "Natural Pronunciation | Pick up clear, accurate English pronunciation early through guided repetition and listening.\n"
                "Creative Mini-Dialogues | Build simple sentences and answer questions comfortably in small, caring groups.\n"
                "Love for Learning English | Develop lasting curiosity and positive confidence from the very first class."
            )
        elif "teen" in _ck:
            raw_wyl = (
                "Confident Everyday Speaking | Express opinions, tell stories, and hold lively conversations with peers and teachers.\n"
                "School & Exam Excellence | Strengthen reading comprehension, essay writing, and grammar to excel in school exams.\n"
                "Expanded Modern Vocabulary | Build rich vocabulary for technology, culture, presentations, and real-world topics.\n"
                "Clear Pronunciation & Listening | Train your ear on authentic English dialogues while refining natural pronunciation.\n"
                "Team Projects & Presentations | Develop public speaking and critical thinking through creative group challenges.\n"
                "Structured Level Growth | Progress smoothly across CEFR levels in an energetic, supportive classroom environment."
            )
        else:
            raw_wyl = (
                "Real-Life Fluency & Confidence | Speak naturally in meetings, interviews, travel, and daily conversations without hesitation.\n"
                "Pronunciation & Accent Clarity | Master clear articulation, stress patterns, and natural intonation for effortless communication.\n"
                "Practical Grammar in Action | Apply core and advanced grammar directly in speaking and writing instead of memorizing dry rules.\n"
                "Active Listening Comprehension | Understand fast native and international English accents across podcasts, videos, and discussions.\n"
                "Professional Writing & Emails | Craft clear emails, summaries, reports, and structured paragraphs with confidence.\n"
                "Guided CEFR Progression | Advance step by step from A0 to C1 with continuous teacher feedback and milestone assessments."
            )
    learn_items = []
    for _idx, _line in enumerate([ln.strip() for ln in raw_wyl.splitlines() if ln.strip()]):
        if "|" in _line:
            _t, _d = _line.split("|", 1)
            learn_items.append({"num": f"{_idx+1:02d}", "title": _t.strip(), "desc": _d.strip(), "icon_idx": _idx % 6})
        else:
            learn_items.append({"num": f"{_idx+1:02d}", "title": _line, "desc": "", "icon_idx": _idx % 6})

    reviews_data = get_reviews_summary("category", card["id"], limit=10)
    review_challenge = get_human_security_challenge("review")
    default_student_name = ""
    if session.get("student_account_id"):
        with get_db() as conn:
            s_row = conn.execute("SELECT full_name FROM student_accounts WHERE id=?", (session["student_account_id"],)).fetchone()
            if s_row:
                default_student_name = s_row["full_name"]
    content = render_template_string("""
    <style>
      @keyframes eliCatFadeUp {
        from { opacity: 0; transform: translateY(18px); }
        to { opacity: 1; transform: translateY(0); }
      }
      @keyframes eliCatPhotoIn {
        from { opacity: 0; transform: scale(0.97); }
        to { opacity: 1; transform: scale(1); }
      }

      /* منع أي تمرير أفقي بسبب العرض الكامل */
      body { overflow-x: clip; }

      /* القسم الرئيسي بكامل عرض وطول الشاشة (بدون شكل البطاقة) */
      .eli-cat-fullhero {
        position: relative;
        width: 100vw;
        margin-left: calc(50% - 50vw);
        margin-right: calc(50% - 50vw);
        margin-top: -12px;
        margin-bottom: 48px;
        min-height: calc(100vh - 82px);
        display: flex;
        align-items: center;
        padding: clamp(40px, 6vh, 72px) clamp(20px, 4.5vw, 64px);
        box-sizing: border-box;
        background:
          radial-gradient(circle at 12% 18%, rgba(124, 58, 237, 0.08) 0%, transparent 45%),
          radial-gradient(circle at 88% 82%, rgba(250, 204, 21, 0.11) 0%, transparent 46%),
          linear-gradient(135deg, #fbf9ff 0%, #ffffff 52%, #fdfaf0 100%);
        border-bottom: 1.5px solid rgba(109, 40, 217, 0.12);
      }

      .eli-cat-inner {
        width: 100%;
        max-width: 1280px;
        margin: 0 auto;
        display: grid;
        grid-template-columns: minmax(0, 1.04fr) minmax(320px, 0.96fr);
        gap: clamp(34px, 5vw, 76px);
        align-items: center;
      }

      /* عمود المحتوى (يسار) */
      .eli-cat-copy {
        animation: eliCatFadeUp 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
      }
      .eli-detail-badges {
        display: flex;
        align-items: center;
        gap: 10px;
        flex-wrap: wrap;
        margin-bottom: 16px;
      }
      .eli-detail-tag {
        display: inline-flex;
        align-items: center;
        padding: 7px 16px;
        border-radius: 999px;
        background: linear-gradient(135deg, #2e1065, #6d28d9);
        color: #facc15;
        font-size: 11.5px;
        font-weight: 900;
        letter-spacing: 1.1px;
        text-transform: uppercase;
        border: 1px solid rgba(250, 204, 21, 0.45);
        box-shadow: 0 6px 18px rgba(46, 16, 101, 0.16);
      }
      .eli-detail-format-pill {
        display: inline-flex;
        align-items: center;
        padding: 7px 14px;
        border-radius: 999px;
        background: rgba(109, 40, 217, 0.06);
        color: #4c1d95;
        font-size: 12px;
        font-weight: 800;
        border: 1px solid rgba(109, 40, 217, 0.14);
      }

      .eli-cat-copy h1 {
        margin: 0 0 14px;
        color: #24084a;
        font-size: clamp(34px, 4.4vw, 54px);
        font-weight: 900;
        letter-spacing: -0.025em;
        line-height: 1.1;
        text-shadow: 0 4px 18px rgba(91, 33, 182, 0.12);
      }
      .eli-detail-desc {
        font-size: clamp(15.5px, 1.25vw, 17.5px);
        line-height: 1.75;
        color: #5b4b73;
        margin: 0 0 26px;
        max-width: 580px;
        white-space: pre-line;
      }

      /* شريط مؤشرات أنيق بفواصل رفيعة بدون صناديق ثقيلة */
      .eli-cat-metrics {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 20px;
        padding: 16px 0;
        margin: 0 0 26px;
        border-top: 1px solid rgba(109, 40, 217, 0.12);
        border-bottom: 1px solid rgba(109, 40, 217, 0.12);
      }
      .eli-cat-metric {
        display: flex;
        flex-direction: column;
        gap: 2px;
        padding-inline-end: 20px;
        border-inline-end: 1px solid rgba(109, 40, 217, 0.14);
      }
      .eli-cat-metric:last-child {
        padding-inline-end: 0;
        border-inline-end: none;
      }
      .eli-cat-metric strong {
        font-size: 14px;
        font-weight: 900;
        color: #2e1065;
      }
      .eli-cat-metric span {
        font-size: 12px;
        font-weight: 650;
        color: #74638c;
      }

      /* قائمة النقاط */
      .eli-detail-points {
        list-style: none;
        padding: 0;
        margin: 0 0 26px;
        display: grid;
        gap: 13px;
      }
      .eli-detail-points li {
        display: flex;
        align-items: flex-start;
        gap: 12px;
        font-size: 15.5px;
        font-weight: 700;
        color: #24084a;
        line-height: 1.55;
      }
      .eli-detail-points li .check-icon {
        flex: 0 0 26px;
        width: 26px;
        height: 26px;
        border-radius: 50%;
        background: linear-gradient(135deg, #efe6ff, #ffffff);
        border: 1.5px solid rgba(109, 40, 217, 0.28);
        color: #5b21b6;
        display: grid;
        place-items: center;
        margin-top: 2px;
        box-shadow: 0 4px 10px rgba(109, 40, 217, 0.10);
      }

      /* أسلوب التدريس */
      .eli-method-box {
        padding: 18px 22px;
        border-inline-start: 4px solid #facc15;
        border-radius: 16px;
        background: rgba(255, 255, 255, 0.78);
        backdrop-filter: blur(8px);
        border-top: 1px solid rgba(109, 40, 217, 0.10);
        border-right: 1px solid rgba(109, 40, 217, 0.10);
        border-bottom: 1px solid rgba(109, 40, 217, 0.10);
        box-shadow: 0 10px 26px rgba(46, 16, 101, 0.05);
        margin: 0 0 30px;
      }
      .eli-method-head {
        display: flex;
        align-items: center;
        gap: 8px;
        color: #5b21b6;
        font-size: 11.8px;
        font-weight: 900;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 6px;
      }
      .eli-method-box p {
        margin: 0;
        color: #36254f;
        font-size: 14.5px;
        line-height: 1.65;
      }

      /* أزرار الإجراء */
      .eli-detail-actions {
        display: flex;
        gap: 14px;
        flex-wrap: wrap;
        align-items: center;
      }
      .eli-detail-cta-primary {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        min-height: 52px;
        padding: 0 34px;
        border-radius: 15px;
        background: linear-gradient(135deg, #facc15 0%, #fde047 100%);
        color: #24084a !important;
        font-size: 15.5px;
        font-weight: 900;
        text-decoration: none;
        box-shadow: 0 12px 28px rgba(250, 204, 21, 0.42);
        transition: transform 0.22s ease, box-shadow 0.22s ease, filter 0.22s ease;
      }
      .eli-detail-cta-primary:hover {
        transform: translateY(-2px);
        box-shadow: 0 16px 34px rgba(250, 204, 21, 0.56);
        filter: brightness(1.03);
      }
      .eli-detail-cta-secondary {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        min-height: 52px;
        padding: 0 26px;
        border-radius: 15px;
        background: rgba(255, 255, 255, 0.85);
        color: #4c1d95 !important;
        border: 1.5px solid rgba(109, 40, 217, 0.28);
        font-size: 14.8px;
        font-weight: 850;
        text-decoration: none;
        transition: all 0.22s ease;
      }
      .eli-detail-cta-secondary:hover {
        background: #4c1d95;
        color: #ffffff !important;
        border-color: #4c1d95;
        transform: translateY(-2px);
      }

      /* عمود الصورة (يمين) — نظيف تماماً بدون أي شارات فوق الصورة */
      .eli-cat-media {
        position: relative;
        animation: eliCatPhotoIn 0.65s cubic-bezier(0.22, 1, 0.36, 1) 0.08s both;
      }
      .eli-cat-photo-shell {
        position: relative;
        border-radius: 28px;
        overflow: hidden;
        box-shadow:
          0 28px 64px rgba(46, 16, 101, 0.16),
          0 0 0 1.5px rgba(109, 40, 217, 0.12);
        background: #ffffff;
      }
      .eli-cat-photo-shell img {
        display: block;
        width: 100%;
        height: clamp(360px, 58vh, 560px);
        object-fit: cover;
        transition: transform 0.6s cubic-bezier(0.22, 1, 0.36, 1);
      }
      .eli-cat-photo-shell:hover img {
        transform: scale(1.035);
      }

      /* الحفاظ على تنسيق قسم التقييمات أسفل الصفحة */
      .eli-detail-showcase {
        max-width: 1180px;
        margin: 0 auto 44px;
        padding: clamp(26px, 4vw, 46px);
        border: 1.5px solid rgba(109, 40, 217, 0.14);
        border-radius: 28px;
        background: linear-gradient(155deg, #ffffff 0%, #faf6ff 100%);
        box-shadow: 0 20px 50px rgba(46, 16, 101, 0.08);
      }

      /* الوضع الداكن (Dark Mode) */
      html[data-theme="dark"] .eli-cat-fullhero,
      html.dark .eli-cat-fullhero {
        background:
          radial-gradient(circle at 12% 18%, rgba(124, 58, 237, 0.22) 0%, transparent 45%),
          radial-gradient(circle at 88% 82%, rgba(250, 204, 21, 0.10) 0%, transparent 45%),
          linear-gradient(145deg, #16072b 0%, #200a3f 54%, #120524 100%) !important;
        border-bottom-color: rgba(250, 204, 21, 0.22) !important;
      }
      html[data-theme="dark"] .eli-detail-format-pill,
      html.dark .eli-detail-format-pill {
        background: rgba(255, 255, 255, 0.08);
        border-color: rgba(255, 255, 255, 0.18);
        color: #f3ecff;
      }
      html[data-theme="dark"] .eli-cat-copy h1,
      html.dark .eli-cat-copy h1,
      html[data-theme="dark"] .eli-cat-metric strong,
      html.dark .eli-cat-metric strong,
      html[data-theme="dark"] .eli-detail-points li,
      html.dark .eli-detail-points li {
        color: #ffffff !important;
        text-shadow: none;
      }
      html[data-theme="dark"] .eli-detail-desc,
      html.dark .eli-detail-desc,
      html[data-theme="dark"] .eli-cat-metric span,
      html.dark .eli-cat-metric span,
      html[data-theme="dark"] .eli-method-box p,
      html.dark .eli-method-box p {
        color: rgba(241, 236, 255, 0.80) !important;
      }
      html[data-theme="dark"] .eli-cat-metrics,
      html.dark .eli-cat-metrics,
      html[data-theme="dark"] .eli-cat-metric,
      html.dark .eli-cat-metric {
        border-color: rgba(250, 204, 21, 0.18);
      }
      html[data-theme="dark"] .eli-detail-points li .check-icon,
      html.dark .eli-detail-points li .check-icon {
        background: rgba(250, 204, 21, 0.15);
        border-color: rgba(250, 204, 21, 0.45);
        color: #facc15;
      }
      html[data-theme="dark"] .eli-method-box,
      html.dark .eli-method-box {
        background: rgba(255, 255, 255, 0.05);
        border-color: rgba(250, 204, 21, 0.20);
        border-inline-start-color: #facc15;
      }
      html[data-theme="dark"] .eli-method-head,
      html.dark .eli-method-head {
        color: #facc15;
      }
      html[data-theme="dark"] .eli-detail-cta-secondary,
      html.dark .eli-detail-cta-secondary {
        background: rgba(255, 255, 255, 0.06);
        color: #facc15 !important;
        border-color: rgba(250, 204, 21, 0.42);
      }
      html[data-theme="dark"] .eli-detail-cta-secondary:hover,
      html.dark .eli-detail-cta-secondary:hover {
        background: rgba(250, 204, 21, 0.16);
        color: #ffffff !important;
      }
      html[data-theme="dark"] .eli-cat-photo-shell,
      html.dark .eli-cat-photo-shell {
        box-shadow: 0 28px 64px rgba(0, 0, 0, 0.55), 0 0 0 1.5px rgba(250, 204, 21, 0.26);
      }
      html[data-theme="dark"] .eli-detail-showcase,
      html.dark .eli-detail-showcase {
        background: linear-gradient(155deg, #1b0b36 0%, #130626 100%) !important;
        border-color: rgba(250, 204, 21, 0.22) !important;
      }

      @media (max-width: 920px) {
        .eli-cat-fullhero {
          min-height: auto;
          padding: 34px 18px 44px;
        }
        .eli-cat-inner {
          grid-template-columns: 1fr;
          gap: 30px;
        }
        .eli-cat-media {
          order: -1;
        }
        .eli-cat-photo-shell img {
          height: clamp(260px, 52vw, 380px);
        }
      }
      @media (max-width: 560px) {
        .eli-cat-metrics {
          gap: 14px;
        }
        .eli-cat-metric {
          padding-inline-end: 14px;
        }
        .eli-detail-actions {
          flex-direction: column;
          align-items: stretch;
        }
      }
    </style>
    <div class="eli-cat-fullhero">
      <div class="eli-cat-inner">
        <div class="eli-cat-copy">
          <div class="eli-detail-badges">
            <span class="eli-detail-tag">{{ card.subtitle or 'ELI Program' }}</span>
            <span class="eli-detail-format-pill">In-Class · Live · Online</span>
          </div>
          <h1>{{ card.title }}</h1>
          <p class="eli-detail-desc">{{ card.description }}</p>

          <div class="eli-cat-metrics">
            <div class="eli-cat-metric">
              <strong>CEFR {{ card.minimum_level or 'A0' }}–C1</strong>
              <span>Structured Levels</span>
            </div>
            <div class="eli-cat-metric">
              <strong>Groups &amp; 1-on-1</strong>
              <span>Flexible Classes</span>
            </div>
            <div class="eli-cat-metric">
              <strong>Certified Teachers</strong>
              <span>Interactive Practice</span>
            </div>
          </div>

          <ul class="eli-detail-points">
            {% for pt in points %}
            <li>
              <span class="check-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
              </span>
              <span>{{ pt }}</span>
            </li>
            {% endfor %}
          </ul>

          <div class="eli-method-box">
            <div class="eli-method-head">
              <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>
              <span>Our Teaching Method</span>
            </div>
            <p>{{ teaching_method }}</p>
          </div>

          <div class="eli-detail-actions">
            <a class="eli-detail-cta-primary" href="{{ url_for('start_learning_choice', card_id=card.id) }}">Start Now →</a>
            <a class="eli-detail-cta-secondary" href="{{ url_for('placement_test_page') }}">Take Placement Test</a>
          </div>
        </div>

        <div class="eli-cat-media">
          <div class="eli-cat-photo-shell">
            {% if card.image_path %}
              <img src="{{ url_for('static', filename=card.image_path) }}" alt="{{ card.title }}">
            {% else %}
              <img src="{{ url_for('static', filename='big-ben.jpg') }}" alt="{{ card.title }}">
            {% endif %}
          </div>
        </div>
      </div>
    </div>

    
    <!-- What You'll Learn Luxury Section -->
    <style>
      .eli-wyl-section {
        position: relative;
        max-width: 1220px;
        margin: 12px auto 64px;
        padding: 0 20px;
      }
      .eli-wyl-header {
        text-align: center;
        max-width: 720px;
        margin: 0 auto 40px;
      }
      .eli-wyl-kicker {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 7px 18px;
        border-radius: 999px;
        background: rgba(250, 204, 21, 0.16);
        color: #5b21b6;
        border: 1.5px solid rgba(250, 204, 21, 0.55);
        font-size: 11.8px;
        font-weight: 900;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        margin-bottom: 14px;
      }
      .eli-wyl-header h2 {
        margin: 0 0 12px;
        color: #24084a;
        font-size: clamp(28px, 3.6vw, 42px);
        font-weight: 900;
        letter-spacing: -0.02em;
        line-height: 1.15;
      }
      .eli-wyl-accent {
        width: 78px;
        height: 4px;
        border-radius: 999px;
        margin: 0 auto 14px;
        background: linear-gradient(90deg, #5b21b6 0%, #facc15 100%);
      }
      .eli-wyl-sub {
        margin: 0;
        color: #61507a;
        font-size: 15.5px;
        line-height: 1.7;
      }

      .eli-wyl-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 22px;
      }
      .eli-wyl-card {
        position: relative;
        overflow: hidden;
        padding: 28px 26px 26px;
        border-radius: 24px;
        background: linear-gradient(160deg, #ffffff 0%, #faf6ff 100%);
        border: 1.5px solid rgba(109, 40, 217, 0.12);
        box-shadow: 0 14px 36px rgba(46, 16, 101, 0.06);
        opacity: 0;
        transform: translateY(24px);
        transition:
          opacity 0.6s cubic-bezier(0.22, 1, 0.36, 1),
          transform 0.45s cubic-bezier(0.22, 1, 0.36, 1),
          box-shadow 0.35s ease,
          border-color 0.35s ease;
      }
      .eli-wyl-card.is-visible {
        opacity: 1;
        transform: translateY(0);
      }
      .eli-wyl-card::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #5b21b6, #facc15);
        transform: scaleX(0);
        transform-origin: left;
        transition: transform 0.4s cubic-bezier(0.22, 1, 0.36, 1);
      }
      .eli-wyl-card:hover {
        transform: translateY(-7px);
        border-color: rgba(250, 204, 21, 0.65);
        box-shadow: 0 24px 52px rgba(46, 16, 101, 0.13);
      }
      .eli-wyl-card:hover::before {
        transform: scaleX(1);
      }

      .eli-wyl-card-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 18px;
      }
      .eli-wyl-icon {
        width: 52px;
        height: 52px;
        border-radius: 16px;
        display: grid;
        place-items: center;
        background: linear-gradient(135deg, #2e1065 0%, #6d28d9 100%);
        color: #facc15;
        box-shadow: 0 10px 22px rgba(91, 33, 182, 0.24);
        transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1);
      }
      .eli-wyl-card:hover .eli-wyl-icon {
        transform: scale(1.08) rotate(-4deg);
      }
      .eli-wyl-num {
        font-size: 26px;
        font-weight: 900;
        letter-spacing: -0.04em;
        color: rgba(109, 40, 217, 0.16);
        line-height: 1;
        transition: color 0.3s ease;
      }
      .eli-wyl-card:hover .eli-wyl-num {
        color: rgba(234, 179, 8, 0.55);
      }
      .eli-wyl-card h3 {
        margin: 0 0 9px;
        color: #24084a;
        font-size: 18.5px;
        font-weight: 900;
        line-height: 1.3;
      }
      .eli-wyl-card p {
        margin: 0;
        color: #5d4d75;
        font-size: 14.3px;
        line-height: 1.68;
      }

      /* شريط مسار المستويات CEFR التفاعلي أسفل المهارات */
      .eli-wyl-roadmap {
        margin-top: 34px;
        padding: 24px 28px;
        border-radius: 24px;
        background: linear-gradient(135deg, #24084a 0%, #3b1278 58%, #2e1065 100%);
        border: 1.5px solid rgba(250, 204, 21, 0.38);
        box-shadow: 0 20px 48px rgba(36, 8, 74, 0.22);
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 24px;
        flex-wrap: wrap;
        color: #ffffff;
      }
      .eli-wyl-road-copy {
        flex: 1 1 260px;
      }
      .eli-wyl-road-copy strong {
        display: block;
        color: #facc15;
        font-size: 12px;
        font-weight: 900;
        letter-spacing: 1.1px;
        text-transform: uppercase;
        margin-bottom: 5px;
      }
      .eli-wyl-road-copy h4 {
        margin: 0 0 4px;
        font-size: 20px;
        font-weight: 900;
        color: #ffffff;
      }
      .eli-wyl-road-copy span {
        font-size: 13.8px;
        color: rgba(243, 236, 255, 0.84);
      }
      .eli-wyl-levels {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-wrap: wrap;
      }
      .eli-wyl-lvl-pill {
        padding: 8px 14px;
        border-radius: 12px;
        background: rgba(255, 255, 255, 0.10);
        border: 1px solid rgba(250, 204, 21, 0.30);
        color: #ffffff;
        font-size: 13px;
        font-weight: 900;
        letter-spacing: 0.4px;
        transition: transform 0.22s ease, background 0.22s ease, color 0.22s ease;
      }
      .eli-wyl-lvl-pill:hover {
        transform: translateY(-3px);
        background: #facc15;
        color: #24084a;
      }

      /* الوضع الداكن */
      html[data-theme="dark"] .eli-wyl-kicker,
      html.dark .eli-wyl-kicker {
        background: rgba(250, 204, 21, 0.14);
        color: #facc15;
        border-color: rgba(250, 204, 21, 0.40);
      }
      html[data-theme="dark"] .eli-wyl-header h2,
      html.dark .eli-wyl-header h2,
      html[data-theme="dark"] .eli-wyl-card h3,
      html.dark .eli-wyl-card h3 {
        color: #ffffff !important;
      }
      html[data-theme="dark"] .eli-wyl-sub,
      html.dark .eli-wyl-sub,
      html[data-theme="dark"] .eli-wyl-card p,
      html.dark .eli-wyl-card p {
        color: rgba(241, 236, 255, 0.78) !important;
      }
      html[data-theme="dark"] .eli-wyl-card,
      html.dark .eli-wyl-card {
        background: linear-gradient(160deg, #1d0c3a 0%, #140728 100%) !important;
        border-color: rgba(250, 204, 21, 0.18) !important;
        box-shadow: 0 18px 40px rgba(0, 0, 0, 0.38) !important;
      }
      html[data-theme="dark"] .eli-wyl-card:hover,
      html.dark .eli-wyl-card:hover {
        border-color: rgba(250, 204, 21, 0.55) !important;
      }
      html[data-theme="dark"] .eli-wyl-num,
      html.dark .eli-wyl-num {
        color: rgba(250, 204, 21, 0.18);
      }

      @media (max-width: 960px) {
        .eli-wyl-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      }
      @media (max-width: 620px) {
        .eli-wyl-grid { grid-template-columns: 1fr; }
        .eli-wyl-roadmap { padding: 20px; }
      }
    </style>

    <section class="eli-wyl-section" aria-label="{{ what_you_learn_title }}">
      <div class="eli-wyl-header">
        <span class="eli-wyl-kicker">✦ Curriculum &amp; Key Outcomes</span>
        <h2>{{ what_you_learn_title }}</h2>
        <div class="eli-wyl-accent" aria-hidden="true"></div>
        <p class="eli-wyl-sub">Practical skills, real confidence, and measurable progress designed specifically for every stage of your English journey.</p>
      </div>

      <div class="eli-wyl-grid">
        {% for item in learn_items %}
        <article class="eli-wyl-card" style="transition-delay: {{ loop.index0 * 75 }}ms">
          <div class="eli-wyl-card-top">
            <div class="eli-wyl-icon" aria-hidden="true">
              {% if item.icon_idx == 0 %}
                <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
              {% elif item.icon_idx == 1 %}
                <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>
              {% elif item.icon_idx == 2 %}
                <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>
              {% elif item.icon_idx == 3 %}
                <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"/></svg>
              {% elif item.icon_idx == 4 %}
                <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
              {% else %}
                <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/></svg>
              {% endif %}
            </div>
            <span class="eli-wyl-num">{{ item.num }}</span>
          </div>
          <h3>{{ item.title }}</h3>
          {% if item.desc %}<p>{{ item.desc }}</p>{% endif %}
        </article>
        {% endfor %}
      </div>

      <div class="eli-wyl-roadmap">
        <div class="eli-wyl-road-copy">
          <strong>CEFR Progression Path</strong>
          <h4>Step-by-Step Mastery from {{ card.minimum_level or 'A0' }} to C1</h4>
          <span>Every level ends with a clear milestone evaluation so you can see your real progress.</span>
        </div>
        <div class="eli-wyl-levels" aria-label="CEFR Levels">
          <span class="eli-wyl-lvl-pill">A0</span>
          <span class="eli-wyl-lvl-pill">A1</span>
          <span class="eli-wyl-lvl-pill">A2</span>
          <span class="eli-wyl-lvl-pill">B1</span>
          <span class="eli-wyl-lvl-pill">B2</span>
          <span class="eli-wyl-lvl-pill">C1</span>
        </div>
      </div>
    </section>

    <script>
      (function () {
        var cards = document.querySelectorAll('.eli-wyl-card');
        if (!cards.length) return;
        if ('IntersectionObserver' in window) {
          var io = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
              if (entry.isIntersecting) {
                entry.target.classList.add('is-visible');
                io.unobserve(entry.target);
              }
            });
          }, { threshold: 0.12 });
          cards.forEach(function (c) { io.observe(c); });
        } else {
          cards.forEach(function (c) { c.classList.add('is-visible'); });
        }
      })();
    </script>

    <!-- Course Star Ratings & Student Reviews Section (Protected Against Robots) -->
    <section class="eli-detail-showcase eli-reviews-showcase" id="course-reviews">
      <div class="eli-reviews-header">
        <div>
          <span class="eli-detail-tag">★ VERIFIED STUDENT FEEDBACK</span>
          <h2 style="margin:4px 0 6px;color:var(--purple-dark);font-size:clamp(24px,3vw,34px)">Student Ratings &amp; Reviews for {{ card.title }}</h2>
          <p class="muted" style="margin:0">Read what learners think about {{ card.title }} or leave your own star rating and comment below.</p>
        </div>
        <div class="eli-rating-badge-box">
          <div class="eli-rating-big-score">{{ "%.1f"|format(reviews_data.avg) }} <span>★</span></div>
          <small>{{ reviews_data.count }} Student Review{{ 's' if reviews_data.count != 1 else '' }}</small>
        </div>
      </div>

      <div class="eli-reviews-split">
        <!-- Left: Interactive Star Rating & Anti-Robot Comment Form -->
        <form class="eli-review-form-card" method="post" action="{{ url_for('submit_course_review') }}">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <input type="hidden" name="target_type" value="category">
          <input type="hidden" name="target_id" value="{{ card.id }}">
          <input type="hidden" name="course_label" value="{{ card.title }}">
          <input type="hidden" name="return_url" value="{{ url_for('category_details', card_id=card.id) }}#course-reviews">
          <input type="hidden" name="eli_form_ts" value="{{ review_challenge.ts }}">
          <!-- Invisible Honeypot for Anti-Robot Security -->
          <div style="position:absolute;left:-9999px;top:auto;width:1px;height:1px;overflow:hidden" aria-hidden="true">
            <label for="eli_hp_website_cat">Leave this field blank</label>
            <input type="text" id="eli_hp_website_cat" name="eli_hp_website" tabindex="-1" autocomplete="off">
          </div>

          <h3 style="margin:0 0 6px;color:var(--purple)">Rate This Program</h3>
          <p class="muted" style="margin:0 0 14px;font-size:13px">Select 1 to 5 stars and share your experience with ELI Institute.</p>

          <div class="eli-star-picker" role="radiogroup" aria-label="Choose star rating from 1 to 5">
            {% for s in [5, 4, 3, 2, 1] %}
              <input type="radio" id="cat-star-{{ s }}" name="rating" value="{{ s }}" {% if s == 5 %}checked{% endif %}>
              <label for="cat-star-{{ s }}" title="{{ s }} stars">★</label>
            {% endfor %}
          </div>

          <div class="field" style="margin-bottom:14px">
            <label for="rev-student-name">Your Name *</label>
            <input id="rev-student-name" type="text" name="student_name" required maxlength="80" value="{{ default_student_name }}" placeholder="e.g. Amine B.">
          </div>

          <div class="field" style="margin-bottom:14px">
            <label for="rev-comment">Your Comment *</label>
            <textarea id="rev-comment" name="comment" rows="3" required minlength="5" maxlength="800" placeholder="Share what you liked about the teachers, lessons, or schedule..."></textarea>
          </div>

          <div class="eli-human-check-box">
            <label for="rev-human-check">🛡️ Anti-Robot Check: What is <strong>{{ review_challenge.question }}</strong>? *</label>
            <input id="rev-human-check" type="text" name="human_check" inputmode="numeric" required maxlength="10" placeholder="Answer">
          </div>

          <button type="submit" class="btn btn-yellow full" style="margin-top:14px">Publish My Rating &amp; Comment ★</button>
        </form>

        <!-- Right: Published Reviews List -->
        <div class="eli-reviews-list">
          {% if reviews_data.reviews %}
            {% for rev in reviews_data.reviews %}
              <article class="eli-review-item">
                <div class="eli-review-top">
                  <div class="eli-reviewer-id">
                    <span class="eli-reviewer-avatar">{{ (rev.student_name or 'S')[0]|upper }}</span>
                    <div>
                      <strong>{{ rev.student_name }}</strong>
                      <small>{{ rev.course_label }} · {{ rev.created_at[:10] }}</small>
                    </div>
                  </div>
                  <div class="eli-review-stars" aria-label="{{ rev.rating }} out of 5 stars">
                    {{ '★' * rev.rating }}{{ '☆' * (5 - rev.rating) }}
                  </div>
                </div>
                <p>{{ rev.comment }}</p>
              </article>
            {% endfor %}
          {% else %}
            <div class="eli-review-empty">
              <div style="font-size:32px;margin-bottom:8px">⭐</div>
              <strong>Be the first to rate {{ card.title }}!</strong>
              <p class="muted" style="margin:6px 0 0">Use the form on the left to leave the first star rating and comment for this program.</p>
            </div>
          {% endif %}
        </div>
      </div>
    </section>
    """, card=card, points=points, teaching_method=teaching_method, what_you_learn_title=what_you_learn_title, learn_items=learn_items,
       reviews_data=reviews_data, review_challenge=review_challenge,
       default_student_name=default_student_name, csrf_token_value=get_csrf_token())
    return page(card["title"], content)


@app.route("/start-learning/<int:card_id>")
def start_learning_choice(card_id):
    """Clicking 'Start Now' shows 'Start from the beginning (A0)' and/or 'Start by Taking a Test' based on category minimum_level and visibility controls."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM course_page_cards WHERE id=? AND active=1", (card_id,)).fetchone()
    if not row:
        abort(404)
    card = dict(row)
    course_cat_key = (card["card_key"] or "adults").strip().lower()
    test_cat = card["card_key"] if card["is_default"] and card["card_key"] in CATEGORIES else (card.get("placement_test_category") or "adults")
    if test_cat not in CATEGORIES:
        test_cat = "adults"
    session["course_category"] = course_cat_key
    session["selected_course_category_key"] = course_cat_key
    session["placement_test_category_key"] = test_cat
    if not card["is_default"]:
        session["custom_course_card_id"] = card["id"]
    else:
        session.pop("custom_course_card_id", None)

    min_level = (card.get("minimum_level") or "A0").strip().upper()
    if min_level not in CEFR_LEVELS:
        min_level = "A0"
    session["category_minimum_level"] = min_level

    # Rule: If minimum_level > A0, "Start from the beginning (A0)" is automatically hidden and only "Start by Taking a Test" is shown.
    # Also respect the admin's explicit checkboxes (show_start_beginning / show_take_test).
    allow_begin = (min_level == "A0") and (card.get("show_start_beginning", 1) != 0)
    allow_test = (card.get("show_take_test", 1) != 0)
    if not allow_begin and not allow_test:
        allow_test = True

    jcards = get_journey_cards_map(course_cat_key)
    sb_card = jcards["start_beginning"]
    tt_card = jcards["take_test"]

    content = render_template_string(JOURNEY_LUXURY_CSS + """
    <style>
      /* === ELI Start Media Upgrade === */
      @keyframes eliStartFloat {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-6px); }
      }

      .eli-pro-start-media {
        position: relative !important;
        height: 205px !important;
        margin: 14px 20px 6px !important;
        border-radius: 22px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        overflow: hidden !important;
        background:
          radial-gradient(circle at 20% 25%, rgba(250, 204, 21, 0.24) 0%, transparent 55%),
          radial-gradient(circle at 82% 80%, rgba(124, 58, 237, 0.16) 0%, transparent 58%),
          linear-gradient(145deg, #f8f3ff 0%, #fffdf5 100%) !important;
        border: 1.5px solid rgba(109, 40, 217, 0.12) !important;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.85) !important;
      }

      .eli-pro-start-card.is-featured-test .eli-pro-start-media {
        background:
          radial-gradient(circle at 80% 22%, rgba(250, 204, 21, 0.22) 0%, transparent 52%),
          radial-gradient(circle at 18% 82%, rgba(91, 33, 182, 0.22) 0%, transparent 58%),
          linear-gradient(145deg, #f3ebff 0%, #faf6ff 100%) !important;
        border-color: rgba(109, 40, 217, 0.18) !important;
      }

      /* شبكة نقاط خفيفة جداً تعطي عمقاً عصرياً */
      .eli-pro-start-media::before {
        content: "" !important;
        position: absolute !important;
        inset: 0 !important;
        background-image: radial-gradient(rgba(91, 33, 182, 0.14) 1px, transparent 1px) !important;
        background-size: 18px 18px !important;
        opacity: 0.55 !important;
        pointer-events: none !important;
      }

      /* هالة دائرية ناعمة خلف الصورة */
      .eli-pro-start-media::after {
        content: "" !important;
        position: absolute !important;
        width: 158px !important;
        height: 158px !important;
        border-radius: 50% !important;
        background: radial-gradient(circle, rgba(250, 204, 21, 0.22) 0%, rgba(124, 58, 237, 0.08) 65%, transparent 75%) !important;
        pointer-events: none !important;
      }

      .eli-pro-start-media img {
        position: relative !important;
        z-index: 2 !important;
        width: 136px !important;
        height: 136px !important;
        max-width: 136px !important;
        max-height: 136px !important;
        object-fit: contain !important;
        padding: 14px !important;
        border-radius: 26px !important;
        background: #ffffff !important;
        border: 2px solid rgba(250, 204, 21, 0.55) !important;
        box-shadow:
          0 16px 34px rgba(46, 16, 101, 0.14),
          0 4px 12px rgba(250, 204, 21, 0.18) !important;
        animation: eliStartFloat 4.2s ease-in-out infinite !important;
        transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.35s ease !important;
      }

      .eli-pro-start-card:hover .eli-pro-start-media img {
        animation-play-state: paused !important;
        transform: translateY(-4px) scale(1.06) !important;
        box-shadow:
          0 22px 42px rgba(46, 16, 101, 0.20),
          0 6px 16px rgba(250, 204, 21, 0.28) !important;
      }

      /* دعم الوضع الداكن (Dark Mode) */
      html[data-theme="dark"] .eli-pro-start-media,
      html.dark .eli-pro-start-media {
        background:
          radial-gradient(circle at 20% 25%, rgba(250, 204, 21, 0.16) 0%, transparent 55%),
          radial-gradient(circle at 82% 80%, rgba(124, 58, 237, 0.28) 0%, transparent 60%),
          linear-gradient(145deg, #210d42 0%, #16072d 100%) !important;
        border-color: rgba(250, 204, 21, 0.22) !important;
        box-shadow: none !important;
      }
      html[data-theme="dark"] .eli-pro-start-media::before,
      html.dark .eli-pro-start-media::before {
        background-image: radial-gradient(rgba(250, 204, 21, 0.18) 1px, transparent 1px) !important;
        opacity: 0.4 !important;
      }
      html[data-theme="dark"] .eli-pro-start-media img,
      html.dark .eli-pro-start-media img {
        background: #ffffff !important;
        border-color: rgba(250, 204, 21, 0.72) !important;
        box-shadow: 0 18px 38px rgba(0, 0, 0, 0.45) !important;
      }
    </style>
    <section class="hero page-intro eli-journey-hero">
      <div class="eli-journey-orb orb-1" aria-hidden="true"></div>
      <div class="eli-journey-orb orb-2" aria-hidden="true"></div>
      <div class="eli-journey-stepper" aria-label="Enrollment steps">
        <span class="eli-step-pill is-current"><span class="eli-step-num-dot">1</span> Starting Point</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill"><span class="eli-step-num-dot">2</span> Study Format</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill"><span class="eli-step-num-dot">3</span> Class Style</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill"><span class="eli-step-num-dot">4</span> Select Schedule</span>
      </div>
      <div class="kicker">ELI Institute · {{ card.title }}{% if min_level != 'A0' %} · Minimum Level {{ min_level }}+{% endif %}</div>
      <h1>{% if allow_begin and allow_test %}Choose Your Starting Point{% elif allow_test %}Placement Assessment Required{% else %}Start Your Learning Journey{% endif %}</h1>
      <p>
        {% if min_level != 'A0' %}
          This program requires a minimum English level of <strong>{{ min_level }} and above</strong>. Please take our placement test below to verify your level and unlock your course.
        {% elif allow_begin and allow_test %}
          Whether you are a complete beginner or already have some English experience, choose how you would like to begin your learning journey at ELI Institute.
        {% elif allow_test %}
          Take our interactive placement test below to discover your exact English level and unlock matching schedules.
        {% else %}
          Begin your English learning journey from Level A0 step by step with our teachers.
        {% endif %}
      </p>
    </section>

    <section class="eli-pro-start-grid" style="{% if not (allow_begin and allow_test) %}grid-template-columns:minmax(0,640px);justify-content:center{% endif %}">
      {% if allow_begin %}
      <article class="eli-pro-start-card">
        <div class="eli-pro-start-top">
          <span class="eli-pro-start-badge">{{ sb_card.badge_text or '✦ LEVEL A0 · PRE-BEGINNER' }}</span>
          <span class="eli-pro-start-time">⚡ Instant Enrollment</span>
        </div>
        <div class="eli-pro-start-media">
          <img src="{{ url_for('static', filename=sb_card.resolved_image) }}" alt="{{ sb_card.title }}">
        </div>
        <div class="eli-pro-start-body">
          <h2>{{ sb_card.title }}</h2>
          <p>{{ sb_card.description }}</p>
          <ul class="eli-pro-feature-list">
            {% for perk in sb_card.perks_list %}
            <li><i>✓</i><span>{{ perk }}</span></li>
            {% endfor %}
          </ul>
          <a class="btn btn-yellow full" href="{{ url_for('begin_from_a0_kind', card_id=card.id) }}">{{ sb_card.cta_text or 'Start from the Beginning (A0) →' }}</a>
        </div>
      </article>
      {% endif %}

      {% if allow_test %}
      <article class="eli-pro-start-card is-featured-test">
        <div class="eli-pro-start-top">
          <span class="eli-pro-start-badge" style="background:linear-gradient(135deg,#47257A,#7b4bb0);color:#fff">{{ tt_card.badge_text or ('🎯 LEVEL ASSESSMENT (' ~ ('MIN. ' ~ min_level ~ '+' if min_level != 'A0' else 'A0–C1') ~ ')') }}</span>
          <span class="eli-pro-start-time">⏱ 10–15 Mins · Free</span>
        </div>
        <div class="eli-pro-start-media">
          <img src="{{ url_for('static', filename=tt_card.resolved_image) }}" alt="{{ tt_card.title }}">
        </div>
        <div class="eli-pro-start-body">
          <h2>{{ tt_card.title }}</h2>
          <p>{% if min_level != 'A0' %}Complete our interactive placement test to confirm you meet the <strong>{{ min_level }}+</strong> requirement for <strong>{{ card.title }}</strong> and unlock your schedules.{% else %}{{ tt_card.description }}{% endif %}</p>
          <ul class="eli-pro-feature-list">
            {% for perk in tt_card.perks_list %}
            <li><i>✓</i><span>{{ perk }}</span></li>
            {% endfor %}
          </ul>
          <a class="btn btn-purple full" href="{{ url_for('placement_test_page', category=test_cat) }}">{{ tt_card.cta_text or 'Start by Taking a Test →' }}</a>
        </div>
      </article>
      {% endif %}
    </section>

    <p style="text-align:center;margin-top:18px"><a class="contact-link" href="{{ url_for('category_details', card_id=card.id) }}">← Back to {{ card.title }} details</a></p>
    """, card=card, test_cat=test_cat, min_level=min_level, allow_begin=allow_begin, allow_test=allow_test, sb_card=sb_card, tt_card=tt_card)
    return page("Choose Your Starting Point", content)


@app.route("/begin-a0/<int:card_id>")
def begin_from_a0_kind(card_id):
    """Start from the beginning (A0) -> Online, In-Class, or Live with executive design & animations."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM course_page_cards WHERE id=? AND active=1", (card_id,)).fetchone()
    if not row:
        abort(404)
    card = dict(row)
    category = (card["card_key"] or "adults").strip().lower()
    visual_cat = get_visual_category_key(category)
    session["course_category"] = category
    session["selected_course_category_key"] = category
    session["placement_level"] = "A0"

    jcards = get_journey_cards_map(category)
    f_online = jcards["online"]
    f_inclass = jcards["in-class"]
    f_live = jcards["live"]

    content = render_template_string(JOURNEY_LUXURY_CSS + """
    <section class="hero page-intro eli-journey-hero">
      <div class="eli-journey-orb orb-1" aria-hidden="true"></div>
      <div class="eli-journey-orb orb-2" aria-hidden="true"></div>
      <div class="eli-journey-stepper" aria-label="Enrollment steps">
        <span class="eli-step-pill is-done"><span class="eli-step-num-dot">✓</span> Level A0 Selected</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill is-current"><span class="eli-step-num-dot">2</span> Study Format</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill"><span class="eli-step-num-dot">3</span> Class Style</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill"><span class="eli-step-num-dot">4</span> Select Schedule</span>
      </div>
      <div class="kicker">{{ card.title }} · Level A0 Pre-Beginner</div>
      <h1>Choose Your Study Format</h1>
      <p>Select how you prefer to study Level A0 — in our 24/7 Online Learning Room, face-to-face at ELI Institute Biskra, or in Live Interactive Online classes.</p>
    </section>

    <section class="eli-pro-format-grid">
      <a class="eli-pro-format-card" href="{{ url_for('begin_a0_format_selected', card_id=card.id, format_type='online') }}">
        <img src="{{ url_for('static', filename=f_online.resolved_image) }}" alt="{{ f_online.title }}">
        <div class="eli-pro-format-top-badge">
          <span class="eli-pro-format-pill">{{ f_online.badge_text }}</span>
        </div>
        <div class="eli-pro-format-content">
          <h2>{{ f_online.title }}</h2>
          <p>{{ f_online.description }}</p>
          <ul class="eli-pro-format-perks">
            {% for perk in f_online.perks_list %}<li>{{ perk }}</li>{% endfor %}
          </ul>
          <span class="eli-pro-format-cta">{{ f_online.cta_text }}</span>
        </div>
      </a>

      <a class="eli-pro-format-card" href="{{ url_for('begin_a0_format_selected', card_id=card.id, format_type='in-class') }}">
        <img src="{{ url_for('static', filename=f_inclass.resolved_image) }}" alt="{{ f_inclass.title }}">
        <div class="eli-pro-format-top-badge">
          <span class="eli-pro-format-pill">{{ f_inclass.badge_text }}</span>
        </div>
        <div class="eli-pro-format-content">
          <h2>{{ f_inclass.title }}</h2>
          <p>{{ f_inclass.description }}</p>
          <ul class="eli-pro-format-perks">
            {% for perk in f_inclass.perks_list %}<li>{{ perk }}</li>{% endfor %}
          </ul>
          <span class="eli-pro-format-cta">{{ f_inclass.cta_text }}</span>
        </div>
      </a>

      <a class="eli-pro-format-card" href="{{ url_for('begin_a0_format_selected', card_id=card.id, format_type='live') }}">
        <img src="{{ url_for('static', filename=f_live.resolved_image) }}" alt="{{ f_live.title }}">
        <div class="eli-pro-format-top-badge">
          <span class="eli-pro-format-pill">{{ f_live.badge_text }}</span>
        </div>
        <div class="eli-pro-format-content">
          <h2>{{ f_live.title }}</h2>
          <p>{{ f_live.description }}</p>
          <ul class="eli-pro-format-perks">
            {% for perk in f_live.perks_list %}<li>{{ perk }}</li>{% endfor %}
          </ul>
          <span class="eli-pro-format-cta">{{ f_live.cta_text }}</span>
        </div>
      </a>
    </section>

    <p style="text-align:center;margin-top:20px"><a class="contact-link" href="{{ url_for('start_learning_choice', card_id=card.id) }}">← Back to starting options</a></p>
    """, card=card, category=category, visual_cat=visual_cat, f_online=f_online, f_inclass=f_inclass, f_live=f_live)
    return page("Choose Study Format · Level A0", content)


@app.route("/begin-a0-format/<int:card_id>/<format_type>")
def begin_a0_format_selected(card_id, format_type):
    """If Online -> goes straight to A0 courses. If In-Class or Live -> goes to Individual or Group with executive comparison cards."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM course_page_cards WHERE id=? AND active=1", (card_id,)).fetchone()
    if not row or format_type not in {"online", "in-class", "live"}:
        abort(404)
    card = dict(row)
    category = (card["card_key"] or "adults").strip().lower()
    session["course_category"] = category
    session["selected_course_category_key"] = category
    session["placement_level"] = "A0"
    session["course_type"] = format_type

    if format_type == "online":
        return redirect(url_for('online_courses', category=category, level='A0'))

    course_name = COURSE_TYPES[format_type]
    jcards = get_journey_cards_map(category)
    k_indiv = jcards["inclass_individual" if format_type == "in-class" else "live_individual"]
    k_group = jcards["inclass_group" if format_type == "in-class" else "live_group"]

    content = render_template_string(JOURNEY_LUXURY_CSS + """
    <section class="hero page-intro eli-journey-hero">
      <div class="eli-journey-orb orb-1" aria-hidden="true"></div>
      <div class="eli-journey-orb orb-2" aria-hidden="true"></div>
      <div class="eli-journey-stepper" aria-label="Enrollment steps">
        <span class="eli-step-pill is-done"><span class="eli-step-num-dot">✓</span> Level A0</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill is-done"><span class="eli-step-num-dot">✓</span> {{ course_name }}</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill is-current"><span class="eli-step-num-dot">3</span> Individual or Group</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill"><span class="eli-step-num-dot">4</span> Select Schedule</span>
      </div>
      <div class="kicker">{{ card.title }} · Level A0 · {{ course_name }}</div>
      <h1>Choose Individual or Group</h1>
      <p>Select your preferred class style below to unlock available Level A0 schedules and time slots.</p>
    </section>

    <section class="eli-pro-kind-grid">
      <a class="eli-pro-kind-card" href="{{ url_for('schedules', category=category, level='A0', course_type=format_type, schedule_kind='individual') }}">
        <img src="{{ url_for('static', filename=k_indiv.resolved_image) }}" alt="{{ k_indiv.title }}">
        <div class="eli-pro-format-top-badge">
          <span class="eli-pro-format-pill">{{ k_indiv.badge_text }}</span>
        </div>
        <div class="eli-pro-format-content">
          <h2>{{ k_indiv.title }}</h2>
          <p>{{ k_indiv.description }}</p>
          <ul class="eli-pro-format-perks">
            {% for perk in k_indiv.perks_list %}<li>{{ perk }}</li>{% endfor %}
          </ul>
          <span class="eli-pro-format-cta">{{ k_indiv.cta_text }}</span>
        </div>
      </a>

      <a class="eli-pro-kind-card" href="{{ url_for('schedules', category=category, level='A0', course_type=format_type, schedule_kind='group') }}">
        <img src="{{ url_for('static', filename=k_group.resolved_image) }}" alt="{{ k_group.title }}">
        <div class="eli-pro-format-top-badge">
          <span class="eli-pro-format-pill">{{ k_group.badge_text }}</span>
        </div>
        <div class="eli-pro-format-content">
          <h2>{{ k_group.title }}</h2>
          <p>{{ k_group.description }}</p>
          <ul class="eli-pro-format-perks">
            {% for perk in k_group.perks_list %}<li>{{ perk }}</li>{% endfor %}
          </ul>
          <span class="eli-pro-format-cta">{{ k_group.cta_text }}</span>
        </div>
      </a>
    </section>

    <p style="text-align:center;margin-top:20px"><a class="contact-link" href="{{ url_for('begin_from_a0_kind', card_id=card.id) }}">← Back to study formats</a></p>
    """, card=card, category=category, format_type=format_type, course_name=course_name, k_indiv=k_indiv, k_group=k_group)
    return page("Choose Individual or Group · Level A0", content)


@app.route("/level-courses/<category>/<level>")
def level_courses_after_test(category, level):
    """After Test Result + 'Take Your Place' -> Go directly to Choose Study Format (Online / In-Class / Live) for the student's selected category."""
    all_cats = get_all_categories()
    category = (session.get("selected_course_category_key") or category or "adults").strip().lower()
    level = (level or "A0").strip().upper()
    if category not in all_cats:
        category = "adults"
    if level not in CEFR_LEVELS:
        level = "A0"
    session["course_category"] = category
    session["selected_course_category_key"] = category
    session["placement_level"] = level
    return redirect(url_for("level_course_format_choice", category=category, level=level))


@app.route("/level-courses/<category>/<level>/format")
def level_course_format_choice(category, level):
    """Choose Online / In-Class / Live with executive design & animations."""
    all_cats = get_all_categories()
    category = (category or "adults").strip().lower()
    level = (level or "A0").strip().upper()
    course_title = request.args.get("course_title", "").strip()
    if category not in all_cats or level not in CEFR_LEVELS:
        abort(404)
    session["course_category"] = category
    session["selected_course_category_key"] = category
    session["selected_course_title"] = course_title
    info = all_cats[category]
    visual_cat = get_visual_category_key(category)

    jcards = get_journey_cards_map(category)
    f_online = jcards["online"]
    f_inclass = jcards["in-class"]
    f_live = jcards["live"]

    content = render_template_string(JOURNEY_LUXURY_CSS + """
    <section class="hero page-intro eli-journey-hero">
      <div class="eli-journey-orb orb-1" aria-hidden="true"></div>
      <div class="eli-journey-orb orb-2" aria-hidden="true"></div>
      <div class="eli-journey-stepper" aria-label="Enrollment steps">
        <span class="eli-step-pill is-done"><span class="eli-step-num-dot">✓</span> Level {{ level|level_label(category) }} Confirmed</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill is-current"><span class="eli-step-num-dot">2</span> Study Format</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill"><span class="eli-step-num-dot">3</span> Class Style</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill"><span class="eli-step-num-dot">4</span> Select Schedule</span>
      </div>
      <div class="kicker">{{ info.name }} · Recommended Level {{ level|level_label(category) }}</div>
      <h1>Choose Your Study Format</h1>
      <p>Select how you want to study your Level {{ level|level_label(category) }} program — Online Self-Paced, In-Class at ELI Biskra, or Live Interactive Online.</p>
    </section>

    <section class="eli-pro-format-grid">
      <a class="eli-pro-format-card" href="{{ url_for('level_course_kind_choice', category=category, level=level, course_type='online', course_title=course_title) }}">
        <img src="{{ url_for('static', filename=f_online.resolved_image) }}" alt="{{ f_online.title }}">
        <div class="eli-pro-format-top-badge">
          <span class="eli-pro-format-pill">{{ f_online.badge_text }}</span>
        </div>
        <div class="eli-pro-format-content">
          <h2>{{ f_online.title }}</h2>
          <p>{{ f_online.description }}</p>
          <ul class="eli-pro-format-perks">
            {% for perk in f_online.perks_list %}<li>{{ perk }}</li>{% endfor %}
          </ul>
          <span class="eli-pro-format-cta">{{ f_online.cta_text }}</span>
        </div>
      </a>

      <a class="eli-pro-format-card" href="{{ url_for('level_course_kind_choice', category=category, level=level, course_type='in-class', course_title=course_title) }}">
        <img src="{{ url_for('static', filename=f_inclass.resolved_image) }}" alt="{{ f_inclass.title }}">
        <div class="eli-pro-format-top-badge">
          <span class="eli-pro-format-pill">{{ f_inclass.badge_text }}</span>
        </div>
        <div class="eli-pro-format-content">
          <h2>{{ f_inclass.title }}</h2>
          <p>{{ f_inclass.description }}</p>
          <ul class="eli-pro-format-perks">
            {% for perk in f_inclass.perks_list %}<li>{{ perk }}</li>{% endfor %}
          </ul>
          <span class="eli-pro-format-cta">{{ f_inclass.cta_text }}</span>
        </div>
      </a>

      <a class="eli-pro-format-card" href="{{ url_for('level_course_kind_choice', category=category, level=level, course_type='live', course_title=course_title) }}">
        <img src="{{ url_for('static', filename=f_live.resolved_image) }}" alt="{{ f_live.title }}">
        <div class="eli-pro-format-top-badge">
          <span class="eli-pro-format-pill">{{ f_live.badge_text }}</span>
        </div>
        <div class="eli-pro-format-content">
          <h2>{{ f_live.title }}</h2>
          <p>{{ f_live.description }}</p>
          <ul class="eli-pro-format-perks">
            {% for perk in f_live.perks_list %}<li>{{ perk }}</li>{% endfor %}
          </ul>
          <span class="eli-pro-format-cta">{{ f_live.cta_text }}</span>
        </div>
      </a>
    </section>
    """, info=info, category=category, visual_cat=visual_cat, level=level, course_title=course_title, f_online=f_online, f_inclass=f_inclass, f_live=f_live)
    return page("Choose Study Format", content)


@app.route("/level-courses/<category>/<level>/<course_type>/kind")
def level_course_kind_choice(category, level, course_type):
    """If Online -> straight to courses. If In-Class or Live -> Choose Individual or Group -> Schedules."""
    all_cats = get_all_categories()
    category = (category or "adults").strip().lower()
    level = (level or "A0").strip().upper()
    course_type = (course_type or "in-class").strip().lower()
    course_title = request.args.get("course_title", "").strip()
    if category not in all_cats or level not in CEFR_LEVELS or course_type not in {"online", "in-class", "live"}:
        abort(404)
    session["course_category"] = category
    session["selected_course_category_key"] = category
    session["placement_level"] = level
    session["course_type"] = course_type

    if course_type == "online":
        return redirect(url_for("online_courses", category=category, level=level))

    info = all_cats[category]
    course_name = COURSE_TYPES[course_type]

    jcards = get_journey_cards_map(category)
    k_indiv = jcards["inclass_individual" if course_type == "in-class" else "live_individual"]
    k_group = jcards["inclass_group" if course_type == "in-class" else "live_group"]

    content = render_template_string(JOURNEY_LUXURY_CSS + """
    <section class="hero page-intro eli-journey-hero">
      <div class="eli-journey-orb orb-1" aria-hidden="true"></div>
      <div class="eli-journey-orb orb-2" aria-hidden="true"></div>
      <div class="eli-journey-stepper" aria-label="Enrollment steps">
        <span class="eli-step-pill is-done"><span class="eli-step-num-dot">✓</span> Level {{ level|level_label(category) }}</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill is-done"><span class="eli-step-num-dot">✓</span> {{ course_name }}</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill is-current"><span class="eli-step-num-dot">3</span> Individual or Group</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill"><span class="eli-step-num-dot">4</span> Select Schedule</span>
      </div>
      <div class="kicker">{{ info.name }} · Level {{ level|level_label(category) }} · {{ course_name }}</div>
      <h1>Choose Individual or Group</h1>
      <p>Select Individual (1-to-1) or Group classes to view available times, teachers, and schedules for Level {{ level|level_label(category) }}.</p>
    </section>

    <section class="eli-pro-kind-grid">
      <a class="eli-pro-kind-card" href="{{ url_for('schedules', category=category, level=level, course_type=course_type, schedule_kind='individual', course_title=course_title) }}">
        <img src="{{ url_for('static', filename=k_indiv.resolved_image) }}" alt="{{ k_indiv.title }}">
        <div class="eli-pro-format-top-badge">
          <span class="eli-pro-format-pill">{{ k_indiv.badge_text }}</span>
        </div>
        <div class="eli-pro-format-content">
          <h2>{{ k_indiv.title }}</h2>
          <p>{{ k_indiv.description }}</p>
          <ul class="eli-pro-format-perks">
            {% for perk in k_indiv.perks_list %}<li>{{ perk }}</li>{% endfor %}
          </ul>
          <span class="eli-pro-format-cta">{{ k_indiv.cta_text }}</span>
        </div>
      </a>

      <a class="eli-pro-kind-card" href="{{ url_for('schedules', category=category, level=level, course_type=course_type, schedule_kind='group', course_title=course_title) }}">
        <img src="{{ url_for('static', filename=k_group.resolved_image) }}" alt="{{ k_group.title }}">
        <div class="eli-pro-format-top-badge">
          <span class="eli-pro-format-pill">{{ k_group.badge_text }}</span>
        </div>
        <div class="eli-pro-format-content">
          <h2>{{ k_group.title }}</h2>
          <p>{{ k_group.description }}</p>
          <ul class="eli-pro-format-perks">
            {% for perk in k_group.perks_list %}<li>{{ perk }}</li>{% endfor %}
          </ul>
          <span class="eli-pro-format-cta">{{ k_group.cta_text }}</span>
        </div>
      </a>
    </section>

    <p style="text-align:center;margin-top:20px"><a class="contact-link" href="{{ url_for('level_course_format_choice', category=category, level=level) }}">← Back to study formats</a></p>
    """, info=info, category=category, level=level, course_type=course_type, course_name=course_name, course_title=course_title, k_indiv=k_indiv, k_group=k_group)
    return page("Choose Individual or Group", content)



@app.route("/category/<int:card_id>")
def custom_course_category(card_id):
    """Learning paths for custom categories only; default age-group pages are untouched."""
    with get_db() as conn:
        card = conn.execute("SELECT * FROM course_page_cards WHERE id=? AND active=1 AND is_default=0", (card_id,)).fetchone()
    if not card:
        abort(404)
    content = render_template_string("""
    <style>
      .custom-path-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;margin:32px auto;max-width:1450px}
      .custom-path-card{position:relative;display:flex;min-height:350px;align-items:flex-end;overflow:hidden;padding:28px;border-radius:24px;color:#fff;text-decoration:none;background:linear-gradient(145deg,#674092,#321650);box-shadow:0 14px 34px rgba(43,20,65,.15);isolation:isolate;transition:transform .25s,box-shadow .25s}
      .custom-path-card:hover{transform:translateY(-6px);box-shadow:0 20px 40px rgba(43,20,65,.22)}
      .custom-path-card:before{content:"";position:absolute;inset:0;z-index:-2;background:var(--path-image) center/cover no-repeat}
      .custom-path-card:after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(0deg,rgba(25,10,43,.94),rgba(43,18,69,.08) 82%)}
      .custom-path-card h2{color:white;font-size:clamp(24px,2.4vw,31px);margin:0 0 10px}.custom-path-card p{color:rgba(255,255,255,.92);line-height:1.6}.custom-path-card strong{color:#ffdf58}
      .custom-category-hero{max-width:1120px;margin:0 auto}
      @media(max-width:850px){.custom-path-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.custom-path-card{min-height:300px}}
      @media(max-width:580px){.custom-path-grid{grid-template-columns:1fr}.custom-path-card{min-height:260px}}
    </style>
    <section class="hero page-intro custom-category-hero"><div class="kicker">ELI Institute · {{card.subtitle or 'Explore our learning paths'}}</div><h1>{{card.title}}</h1><p>{{card.description}}</p>{% if card.image_path %}<img src="{{url_for('static',filename=card.image_path)}}" alt="{{card.title}}" style="width:100%;max-height:280px;object-fit:cover;border-radius:20px;margin-top:18px">{% endif %}</section>
    <section class="custom-path-grid">
      {% for key,title,desc,img in options %}<a class="custom-path-card" href="{{url_for('custom_category_option',card_id=card.id,course_type=key)}}" style="--path-image:url('{{url_for('static',filename=img)}}')"><div><h2>{{title}}</h2><p>{{desc}}</p><strong>Explore {{title}} →</strong></div></a>{% endfor %}
    </section>
    """, card=card, options=[("online","Online Courses","Learn online and explore digital learning resources.","course-options/adults-online.jpg"),("in-class","In-Class Courses","Learn face-to-face with teachers at ELI Institute.","course-options/adults-inclass.jpg"),("live","Live Courses","Join interactive live English lessons from anywhere.","course-options/adults-live.jpg")])
    return page(card["title"], content)


@app.route("/category/<int:card_id>/placement-test")
def custom_category_placement_test(card_id):
    """Start the existing placement test for a custom category's selected test profile."""
    with get_db() as conn:
        card = conn.execute("SELECT * FROM course_page_cards WHERE id=? AND active=1 AND is_default=0", (card_id,)).fetchone()
    if not card:
        abort(404)
    test_category = card["placement_test_category"] if card["placement_test_category"] in CATEGORIES else "adults"
    session["custom_course_card_id"] = card_id
    session["course_category"] = test_category
    session["course_type"] = session.get("custom_course_type", "online")
    session["schedule_kind"] = session.get("custom_schedule_kind", "group")
    return redirect(url_for("placement_test_page", category=test_category))


@app.route("/category/<int:card_id>/<course_type>")
def custom_category_option(card_id, course_type):
    if course_type not in {"online", "in-class", "live"}:
        abort(404)
    with get_db() as conn:
        card = conn.execute("SELECT * FROM course_page_cards WHERE id=? AND active=1 AND is_default=0", (card_id,)).fetchone()
    if not card:
        abort(404)
    session["custom_course_card_id"] = card_id
    session["custom_course_type"] = course_type

    # Online custom categories use the same two illustrated starting-point cards
    # as the standard Adults / Teens / Kids pages.
    if course_type == "online":
        with get_db() as conn:
            rows = conn.execute("SELECT minimum_level FROM course_category_resources WHERE category_card_id=? AND active=1 AND course_type='online' AND (resource_type='course' OR resource_type='schedule') ORDER BY position,id", (card_id,)).fetchall()
        levels = [r["minimum_level"] or "A0" for r in rows if (r["minimum_level"] or "A0") in CEFR_LEVELS]
        start_level = min(levels, key=lambda value: CEFR_LEVELS.index(value)) if levels else "A0"
        has_start_content = bool(levels)
        cat_min_lvl = (card["minimum_level"] or "A0").strip().upper() if "minimum_level" in card.keys() else "A0"
        allow_begin = (cat_min_lvl == "A0") and (card["show_start_beginning"] != 0 if "show_start_beginning" in card.keys() else True)
        allow_test = (card["show_take_test"] != 0 if "show_take_test" in card.keys() else True)
        if not allow_begin and not allow_test:
            allow_test = True
        content = render_template_string("""
          <style>
            .custom-start-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px;max-width:1080px;margin:18px auto}
            .custom-start-card{display:flex;flex-direction:column;overflow:hidden;padding:0;text-decoration:none;color:inherit;border-radius:22px}
            .custom-start-image{display:block;width:100%;height:125px;object-fit:contain;background:#fff;padding:10px 18px;box-sizing:border-box}
            .custom-start-body{padding:18px 22px 20px}.custom-start-body h2{margin:0 0 8px;color:#432260;font-size:clamp(20px,2vw,25px)}
            .custom-start-body p{font-size:14.5px;line-height:1.55;margin:0 0 16px}.custom-start-body .btn{display:inline-flex}
            @media(max-width:700px){.custom-start-grid{grid-template-columns:1fr;gap:18px}.custom-start-image{height:230px}.custom-start-body{padding:22px}}
          </style>
          <section class="hero page-intro"><div class="kicker">{{card.title}} · Online Courses</div><h1>Choose your starting point</h1><p>{% if cat_min_lvl != 'A0' %}Minimum required level: <strong>{{cat_min_lvl}}+</strong>. Please take the placement test below.{% else %}Start learning from the beginning, or take a placement test to find the level that suits you.{% endif %}</p></section>
          <section class="custom-start-grid" style="{% if not (allow_begin and allow_test) %}grid-template-columns:minmax(0,640px);justify-content:center{% endif %}">
            {% if allow_begin %}<article class="info-card custom-start-card"><img class="custom-start-image" src="{{url_for('static',filename='course-options/start-from-beginning.jpg')}}" alt="Open book and paper airplane"><div class="custom-start-body"><h2>Start from the beginning</h2><p>{% if has_start_content %}Start from the first course level currently available: <strong>{{start_level}}</strong>.{% else %}Start your learning journey from A0. Courses will appear here as soon as the administrator adds them.{% endif %}</p><a class="btn btn-yellow" href="{{url_for('custom_category_content',card_id=card.id,course_type='online',schedule_kind='group',level=start_level)}}">Start from {{start_level}} →</a></div></article>{% endif %}
            {% if allow_test %}<article class="info-card custom-start-card"><img class="custom-start-image" src="{{url_for('static',filename='course-options/take-a-test.jpg')}}" alt="Placement test checklist and pencil"><div class="custom-start-body"><h2>Start by Taking a Test</h2><p>Complete the ELI placement test and see the courses available for your recommended level.</p><a class="btn btn-purple" href="{{url_for('custom_category_test_start',card_id=card.id,course_type='online',schedule_kind='group')}}">Start by Taking a Test →</a></div></article>{% endif %}
          </section>
          <p style="text-align:center"><a class="contact-link" href="{{url_for('custom_course_category',card_id=card.id)}}">← Change study format</a></p>
        """, card=card, start_level=start_level, has_start_content=has_start_content, cat_min_lvl=cat_min_lvl, allow_begin=allow_begin, allow_test=allow_test)
        return page(f"{card['title']} · Online Courses", content)

    content = render_template_string("""
      <style>
        .custom-study-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px;max-width:1500px;margin:28px auto}
        .custom-study-card{display:flex;flex-direction:column;overflow:hidden;padding:0;text-decoration:none;color:inherit;border-radius:28px}
        .custom-study-card .study-card-image{width:100%;height:300px;object-fit:cover;display:block}
        .custom-study-card .study-card-placeholder{height:300px;background:#fff;display:flex;align-items:center;justify-content:center;color:#fff}
        .custom-study-card .study-card-body{padding:26px 30px 30px}.custom-study-card .study-card-body h2{margin:0 0 12px;color:#432260;font-size:clamp(25px,2.6vw,36px)}
        .custom-study-card .study-card-body p{font-size:18px;line-height:1.65;margin:0 0 24px}.custom-study-card .btn{display:inline-flex}
        @media(max-width:700px){.custom-study-grid{grid-template-columns:1fr;gap:18px}.custom-study-card .study-card-image,.custom-study-card .study-card-placeholder{height:230px}.custom-study-card .study-card-body{padding:22px}}
      </style>
      <section class="hero page-intro"><div class="kicker">{{card.title}} · {{course_name}}</div><h1>Choose your learning style</h1><p>Select individual lessons or learn together in a group.</p></section>
      <section class="custom-study-grid">
        <a class="info-card custom-study-card" href="{{url_for('custom_category_learning_path',card_id=card.id,course_type=course_type,schedule_kind='individual')}}">{% if course_type == 'in-class' %}{% if card.inclass_individual_image %}<img class="study-card-image" src="{{url_for('static',filename=card.inclass_individual_image)}}" alt="In-Class Individual lessons">{% else %}<div class="study-card-placeholder" aria-label="No Individual image uploaded"></div>{% endif %}{% else %}<img class="study-card-image" src="{{url_for('static',filename='course-options/live-individual.jpg')}}" alt="Live Individual lessons">{% endif %}<div class="study-card-body"><h2>Individual</h2><p>{% if course_type == 'in-class' %}Personal lessons with focused attention and a schedule designed for one learner.{% else %}Personal live lessons with focused teacher attention from anywhere.{% endif %}</p><span class="btn btn-yellow">Choose Individual →</span></div></a>
        <a class="info-card custom-study-card" href="{{url_for('custom_category_learning_path',card_id=card.id,course_type=course_type,schedule_kind='group')}}">{% if course_type == 'in-class' %}{% if card.inclass_group_image %}<img class="study-card-image" src="{{url_for('static',filename=card.inclass_group_image)}}" alt="In-Class Group lessons">{% else %}<div class="study-card-placeholder" aria-label="No Group image uploaded"></div>{% endif %}{% else %}<img class="study-card-image" src="{{url_for('static',filename='course-options/live-group.jpg')}}" alt="Live Group lessons">{% endif %}<div class="study-card-body"><h2>Group</h2><p>{% if course_type == 'in-class' %}Learn English with other students in a friendly, interactive classroom.{% else %}Join interactive live English lessons with other students from anywhere.{% endif %}</p><span class="btn btn-purple">Choose Group →</span></div></a>
      </section>
      <p style="text-align:center"><a class="contact-link" href="{{url_for('custom_course_category',card_id=card.id)}}">← Change study format</a></p>
    """, card=card, course_type=course_type, course_name="In-Class Courses" if course_type=="in-class" else "Live Courses")
    return page(f"{card['title']} · {course_type}", content)


@app.route("/category/<int:card_id>/<course_type>/<schedule_kind>")
def custom_category_learning_path(card_id, course_type, schedule_kind):
    if course_type not in {"online", "in-class", "live"} or schedule_kind not in {"individual", "group"}:
        abort(404)
    with get_db() as conn:
        card = conn.execute("SELECT * FROM course_page_cards WHERE id=? AND active=1 AND is_default=0", (card_id,)).fetchone()
        if not card:
            abort(404)
        rows = conn.execute("SELECT minimum_level FROM course_category_resources WHERE category_card_id=? AND active=1 AND course_type=? AND (course_type='online' OR schedule_kind=?) AND (resource_type='course' OR resource_type='schedule') ORDER BY position,id", (card_id, course_type, schedule_kind)).fetchall()
    levels = [r["minimum_level"] or "A0" for r in rows if (r["minimum_level"] or "A0") in CEFR_LEVELS]
    start_level = min(levels, key=lambda value: CEFR_LEVELS.index(value)) if levels else "A0"
    has_start_content = bool(levels)
    session["custom_course_card_id"] = card_id
    session["custom_course_type"] = course_type
    session["custom_schedule_kind"] = schedule_kind
    session.pop("custom_test_completed", None)
    course_name = COURSE_TYPES[course_type]
    cat_min_lvl = (card["minimum_level"] or "A0").strip().upper() if "minimum_level" in card.keys() else "A0"
    allow_begin = (cat_min_lvl == "A0") and (card["show_start_beginning"] != 0 if "show_start_beginning" in card.keys() else True)
    allow_test = (card["show_take_test"] != 0 if "show_take_test" in card.keys() else True)
    if not allow_begin and not allow_test:
        allow_test = True
    content = render_template_string("""
      <section class="hero page-intro"><div class="kicker">{{card.title}} · {{course_name}}{% if course_type != 'online' %} · {{schedule_kind|title}}{% endif %}</div><h1>Choose how you want to start</h1><p>{% if cat_min_lvl != 'A0' %}Minimum required level: <strong>{{cat_min_lvl}}+</strong>. Please take the placement test below.{% else %}Take a placement test to find your level, or begin with the first level available in this category.{% endif %}</p></section>
      <section class="info-grid" style="max-width:1000px;margin:28px auto;{% if not (allow_begin and allow_test) %}grid-template-columns:minmax(0,540px);justify-content:center{% endif %}">
        {% if allow_test %}<article class="info-card"><div class="info-icon">📝</div><h2>Start by Taking a Test</h2><p>Find your current level and see the courses or schedules available for you.</p><a class="btn btn-purple" href="{{url_for('custom_category_test_start',card_id=card.id,course_type=course_type,schedule_kind=schedule_kind)}}">Take the Test →</a></article>{% endif %}
        {% if allow_begin %}<article class="info-card"><div class="info-icon">📘</div><h2>Start From the Beginning</h2>{% if has_start_content %}<p>Start from the first level currently available: <strong>{{start_level}}</strong>.</p>{% else %}<p>Start your learning journey from A0. Available courses or schedules will appear here when the administrator adds them.</p>{% endif %}<a class="btn btn-yellow" href="{{url_for('custom_category_content',card_id=card.id,course_type=course_type,schedule_kind=schedule_kind,level=start_level)}}">Start from {{start_level}} →</a></article>{% endif %}
      </section>
      <p style="text-align:center"><a class="contact-link" href="{{url_for('custom_category_option',card_id=card.id,course_type=course_type)}}">← Back</a></p>
    """, card=card, course_type=course_type, schedule_kind=schedule_kind, course_name=course_name, start_level=start_level, has_start_content=has_start_content, cat_min_lvl=cat_min_lvl, allow_begin=allow_begin, allow_test=allow_test)
    return page(f"{card['title']} · Starting options", content)


@app.route("/category/<int:card_id>/<course_type>/<schedule_kind>/test")
def custom_category_test_start(card_id, course_type, schedule_kind):
    if course_type not in {"online", "in-class", "live"} or schedule_kind not in {"individual", "group"}:
        abort(404)
    session["custom_course_card_id"] = card_id
    session["custom_course_type"] = course_type
    session["custom_schedule_kind"] = schedule_kind
    session.pop("custom_test_completed", None)
    return redirect(url_for("custom_category_placement_test", card_id=card_id))


@app.route("/category/<int:card_id>/<course_type>/<schedule_kind>/content")
def custom_category_content(card_id, course_type, schedule_kind):
    if course_type not in {"online", "in-class", "live"} or schedule_kind not in {"individual", "group"}:
        abort(404)
    with get_db() as conn:
        card = conn.execute("SELECT * FROM course_page_cards WHERE id=? AND active=1 AND is_default=0", (card_id,)).fetchone()
        if not card:
            abort(404)
        rows = conn.execute("SELECT * FROM course_category_resources WHERE category_card_id=? AND active=1 AND course_type=? AND (course_type='online' OR (schedule_kind=? AND resource_type='schedule')) ORDER BY position,id", (card_id, course_type, schedule_kind)).fetchall()
    level = (request.args.get("level") or session.get("placement_level") or session.get("custom_course_level") or "").strip().upper()
    if level not in CEFR_LEVELS:
        level = min([r["minimum_level"] or "A0" for r in rows if (r["minimum_level"] or "A0") in CEFR_LEVELS], key=lambda x: CEFR_LEVELS.index(x), default="A0")
    order = {name: index for index, name in enumerate(CEFR_LEVELS)}
    # Show all configured options; higher-level items remain visible but locked by the
    # resource-open route until the student's level meets the administrator's minimum.
    visible = [dict(r) for r in rows]
    session["custom_course_card_id"] = card_id
    session["custom_course_type"] = course_type
    session["custom_schedule_kind"] = schedule_kind
    session["custom_course_level"] = level
    content = render_template_string("""
      <section class="hero page-intro"><div class="kicker">{{card.title}} · {{course_name}}{% if course_type != 'online' %} · {{schedule_kind|title}}{% endif %}</div><h1>{% if course_type == 'online' %}Available Courses{% else %}Available Schedules{% endif %}</h1><p>Showing options available at <strong>{{level}}</strong> level. Higher-level options remain restricted until you reach their required level.</p></section>
      {% if visible %}<section class="info-grid" style="margin-top:24px">{% for item in visible %}<article class="info-card">{% if item.image_path %}<img src="{{url_for('static',filename=item.image_path)}}" alt="{{item.title}}" style="width:100%;height:170px;object-fit:cover;border-radius:12px;margin-bottom:12px">{% endif %}<span class="pill">{{'Minimum ' ~ (item.minimum_level or 'A0')}}{% if item.resource_type == 'schedule' %} · {{schedule_kind|title}}{% endif %}</span><h2>{{item.title}}</h2>{% if item.description %}<p>{{item.description}}</p>{% endif %}{% if order.get(level,0) < order.get(item.minimum_level or 'A0',0) %}<p class="pill">Your level is below the required level ({{item.minimum_level or 'A0'}}).</p><a class="btn btn-purple" href="{{url_for('custom_category_placement_test',card_id=card.id)}}">Take the Test →</a>{% elif item.url %}<a class="btn btn-yellow" href="{{url_for('custom_category_resource_open',card_id=card.id,resource_id=item.id)}}">{{'View Schedule' if item.resource_type == 'schedule' else ('Open Website' if item.resource_type == 'website' else ('Open Resource' if item.resource_type == 'resource' else 'Explore Course'))}} →</a>{% else %}<span class="pill">Contact ELI for details</span>{% endif %}</article>{% endfor %}</section>{% else %}<section class="card" style="text-align:center;margin:28px auto;max-width:760px"><h2>No matching options yet</h2><p>The administrator has not added any options for this level and learning path.</p></section>{% endif %}
      <p style="text-align:center"><a class="btn btn-purple" href="{{url_for('custom_category_learning_path',card_id=card.id,course_type=course_type,schedule_kind=schedule_kind)}}">← Back to starting options</a></p>
    """, card=card, course_type=course_type, schedule_kind=schedule_kind, course_name=COURSE_TYPES[course_type], level=level, visible=visible, order=order)
    return page(f"{card['title']} · {course_type}", content)


@app.route("/admin/course-page/<int:card_id>/resources", methods=["GET", "POST"])
@admin_required
def admin_category_resources(card_id):
    return redirect(url_for("admin_course_page_cards"))


@app.route("/category/<int:card_id>/resource/<int:resource_id>/open")
def custom_category_resource_open(card_id, resource_id):
    with get_db() as conn:
        card = conn.execute("SELECT * FROM course_page_cards WHERE id=? AND active=1", (card_id,)).fetchone()
        item = conn.execute("SELECT * FROM course_category_resources WHERE id=? AND category_card_id=? AND active=1", (resource_id, card_id)).fetchone()
        suggestions = conn.execute("SELECT id,title,minimum_level FROM course_category_resources WHERE category_card_id=? AND active=1 ORDER BY position,id", (card_id,)).fetchall()
    if not card or not item:
        abort(404)
    minimum = item["minimum_level"] or "A0"
    if session.get("custom_course_card_id") == card_id:
        if session.get("custom_test_completed"):
            student_level = session.get("placement_level") or session.get("result_level")
        else:
            student_level = session.get("custom_course_level")
    else:
        student_level = session.get("placement_level") or session.get("result_level") or session.get("level")
    order = {level: index for index, level in enumerate(CEFR_LEVELS)}
    allowed = minimum == "A0" or (student_level in order and order[student_level] >= order.get(minimum, 0))
    if allowed:
        if item["url"]:
            return redirect(item["url"])
        flash("This course does not have a learning link yet.", "info")
        if card["is_default"]:
            return redirect(url_for("course_category", category=card["card_key"]))
        return redirect(url_for("custom_category_content", card_id=card_id,
                                course_type=session.get("custom_course_type", "online"),
                                schedule_kind=session.get("custom_schedule_kind", "group"),
                                level=student_level or "A0"))
    content = render_template_string("""
      <section class="hero page-intro" style="max-width:850px;margin:auto;text-align:center">
        <div class="kicker">{{card.title}} · Course level</div><h1>This course is designed for {{minimum}} level and above.</h1>
        {% if student_level %}<p>Your current placement level is <strong>{{student_level}}</strong>. This course requires a higher level.</p>{% else %}<p>Please take the placement test to find your current English level before opening this course.</p>{% endif %}
        <div style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:22px"><a class="btn btn-purple" href="{{url_for('custom_category_test_start',card_id=card.id,course_type=session_course_type,schedule_kind=session_schedule_kind)}}">Take Placement Test →</a><a class="btn" href="{{url_for('custom_category_learning_path',card_id=card.id,course_type=session_course_type,schedule_kind=session_schedule_kind)}}">Back to learning options</a></div>
        {% if suggestions %}<section class="info-grid" style="margin-top:28px;text-align:left">{% for suggestion in suggestions %}{% if order.get(student_level,-1) >= order.get(suggestion.minimum_level or 'A0',0) or (not student_level and (suggestion.minimum_level or 'A0') == 'A0') %}<article class="info-card"><span class="pill">Minimum {{suggestion.minimum_level or 'A0'}}</span><h3>{{suggestion.title}}</h3><p>This option may be suitable for your current level.</p></article>{% endif %}{% endfor %}</section>{% endif %}
      </section>
    """, card=card, item=item, minimum=minimum, student_level=student_level, suggestions=suggestions, order=order,
       session_course_type=session.get("custom_course_type", "online"),
       session_schedule_kind=session.get("custom_schedule_kind", "group"))
    return page("Course Level Guidance", content)


@app.route("/courses/<category>")
def course_category(category):
    if category not in CATEGORIES:
        abort(404)

    jcards = get_journey_cards_map(category)
    f_online = jcards["online"]
    f_inclass = jcards["in-class"]
    f_live = jcards["live"]

    content = render_template_string("""
    <style>
    .study-format-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 26px;
        width: 100%;
        max-width: 1500px;
        margin: 35px auto;
        align-items: stretch;
    }
    .study-format-card {
        position: relative;
        display: flex;
        flex-direction: column;
        justify-content: flex-end;
        min-width: 0;
        min-height: 430px;
        overflow: hidden;
        border-radius: 26px;
        text-decoration: none;
        color: white;
        background: #35165e;
        box-shadow: 0 12px 35px rgba(43, 20, 65, .13);
        isolation: isolate;
        transition: transform .4s ease, box-shadow .4s ease;
    }
    .study-format-card img {
        position: absolute;
        inset: 0;
        z-index: -2;
        width: 100%;
        height: 100%;
        object-fit: cover;
        object-position: center;
        transform: scale(1);
        transition: transform .75s cubic-bezier(.2,.8,.2,1);
    }
    .study-format-card::after {
        content: "";
        position: absolute;
        inset: 0;
        z-index: -1;
        background: linear-gradient(to top, rgba(35, 13, 57, .96) 0%, rgba(45, 20, 69, .72) 38%, rgba(40, 18, 60, .12) 100%);
    }
    .study-format-card:hover { transform: translateY(-9px); box-shadow: 0 22px 45px rgba(43, 20, 65, .25); }
    .study-format-card:hover img { transform: scale(1.09); }
    .study-format-content { padding: 30px; width: 100%; box-sizing: border-box; }
    .study-format-content h2 { color: #ffffff; font-size: clamp(23px, 2.2vw, 30px); line-height: 1.2; font-weight: 800; margin: 0 0 14px; }
    .study-format-content p { color: rgba(255,255,255,.96); font-size: 16px; line-height: 1.7; margin: 0 0 22px; }
    .study-format-content strong { display: inline-block; color: #ffde00; font-size: 16px; line-height: 1.5; font-weight: 800; transition: transform .3s ease; }
    .study-format-card:hover .study-format-content strong { transform: translateX(5px); }
    @media (max-width: 900px) { .study-format-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    @media (max-width: 600px) { .study-format-grid { grid-template-columns: 1fr; gap: 20px; padding: 0 5px; } .study-format-card { min-height: 380px; } }
    </style>

    <section class="hero page-intro">
        <div class="kicker">ELI Institute · {{ info.name }}</div>
        <h1>Choose how you want to learn</h1>
        <p>Select a study format to explore the available learning options.</p>
    </section>

    <section class="study-format-grid">
        <a class="study-format-card" href="{{ url_for('course_options', category=category, course_type='online') }}">
            <img src="{{ url_for('static', filename=f_online.resolved_image) }}" alt="{{ f_online.title }}">
            <div class="study-format-content">
                <h2>{{ f_online.title }}</h2>
                <p>{{ f_online.description }}</p>
                <strong>{{ f_online.cta_text }}</strong>
            </div>
        </a>
        <a class="study-format-card" href="{{ url_for('course_options', category=category, course_type='in-class') }}">
            <img src="{{ url_for('static', filename=f_inclass.resolved_image) }}" alt="{{ f_inclass.title }}">
            <div class="study-format-content">
                <h2>{{ f_inclass.title }}</h2>
                <p>{{ f_inclass.description }}</p>
                <strong>{{ f_inclass.cta_text }}</strong>
            </div>
        </a>
        <a class="study-format-card" href="{{ url_for('course_options', category=category, course_type='live') }}">
            <img src="{{ url_for('static', filename=f_live.resolved_image) }}" alt="{{ f_live.title }}">
            <div class="study-format-content">
                <h2>{{ f_live.title }}</h2>
                <p>{{ f_live.description }}</p>
                <strong>{{ f_live.cta_text }}</strong>
            </div>
        </a>
    </section>
    """, info=CATEGORIES[category], category=category, f_online=f_online, f_inclass=f_inclass, f_live=f_live)
    return page("Courses", content)

@app.route("/courses/<category>/<course_type>")
def course_options(category, course_type):
    if category not in CATEGORIES or course_type not in {"online", "in-class", "live"}:
        abort(404)
    session["course_type"] = course_type
    session["course_category"] = category
    start_level = START_LEVELS[category]

    # If this signed-in student has already completed a placement test for the
    # selected age group, do not show the redundant "Start from the beginning /
    # Take a Test" screen again. Online students go straight to matching courses.
    student_id = session.get("student_account_id")
    saved_level = None
    if student_id:
        with get_db() as conn:
            saved_result = conn.execute(
                """SELECT recommended_level FROM results
                   WHERE student_account_id=? AND LOWER(TRIM(category))=LOWER(?)
                   ORDER BY id DESC LIMIT 1""",
                (student_id, category),
            ).fetchone()
        if saved_result and (saved_result["recommended_level"] or "").strip().upper() in CEFR_LEVELS:
            saved_level = saved_result["recommended_level"].strip().upper()
            session["placement_level"] = saved_level
            session["result_level"] = saved_level

    if course_type == "online" and saved_level:
        return redirect(url_for("online_courses", category=category, level=saved_level))

    if course_type in {"in-class", "live"}:
        jcards = get_journey_cards_map(category)
        k_indiv = jcards["inclass_individual" if course_type == "in-class" else "live_individual"]
        k_group = jcards["inclass_group" if course_type == "in-class" else "live_group"]
        content = render_template_string("""
        <style>
          .eli-class-type-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px;margin:28px 0 12px}
          .eli-class-type-card{overflow:hidden;padding:0!important;border:1px solid #e8dcf5;border-radius:22px;background:#fff;box-shadow:0 12px 32px rgba(55,24,83,.09);transition:transform .2s,box-shadow .2s}
          .eli-class-type-card:hover{transform:translateY(-4px);box-shadow:0 18px 38px rgba(55,24,83,.15)}
          .eli-class-type-image{display:block;width:100%;height:270px;object-fit:cover;object-position:center}
          .eli-class-type-body{padding:22px 24px 26px}.eli-class-type-body h2{margin:0 0 8px;color:#43216b}.eli-class-type-body p{min-height:48px;color:#6c6278;line-height:1.6}
          .eli-class-type-body .btn{display:inline-flex;margin-top:8px}
          @media(max-width:650px){.eli-class-type-grid{grid-template-columns:1fr;gap:18px}.eli-class-type-image{height:230px}}
        </style>
        <section class="hero page-intro"><div class="kicker">{{ info.name }} · {{ course_name }}</div><h1>Choose Your Class Type</h1><p>Choose the learning arrangement that suits you. Individual and Group options have separate schedules.</p></section>
        <section class="eli-class-type-grid">
          <article class="info-card eli-class-type-card">
            <img class="eli-class-type-image" src="{{ url_for('static', filename=k_indiv.resolved_image) }}" alt="{{ k_indiv.title }}">
            <div class="eli-class-type-body"><h2>{{ k_indiv.title }}</h2><p>{{ k_indiv.description }}</p><a class="btn btn-yellow" href="{{ url_for('course_kind_options', category=category, course_type=course_type, schedule_kind='individual') }}">{{ k_indiv.cta_text }}</a></div>
          </article>
          <article class="info-card eli-class-type-card">
            <img class="eli-class-type-image" src="{{ url_for('static', filename=k_group.resolved_image) }}" alt="{{ k_group.title }}">
            <div class="eli-class-type-body"><h2>{{ k_group.title }}</h2><p>{{ k_group.description }}</p><a class="btn btn-purple" href="{{ url_for('course_kind_options', category=category, course_type=course_type, schedule_kind='group') }}">{{ k_group.cta_text }}</a></div>
          </article>
        </section><p style="margin-top:24px"><a class="contact-link" href="{{ url_for('course_category', category=category) }}">← Back to study formats</a></p>
        """, info=CATEGORIES[category], category=category, course_type=course_type, course_name=COURSE_TYPES[course_type], k_indiv=k_indiv, k_group=k_group)
    else:
        content = render_template_string(JOURNEY_LUXURY_CSS + """
        <section class="hero page-intro eli-journey-hero">
          <div class="eli-journey-orb orb-1" aria-hidden="true"></div>
          <div class="eli-journey-orb orb-2" aria-hidden="true"></div>
          <div class="kicker">{{ info.name }} · {{ course_name }}</div>
          <h1>Choose Your Starting Point</h1>
          <p>Start learning from the beginning (Level {{ start_level }}), or take our placement test to discover the exact level that suits you.</p>
        </section>
        <section class="eli-pro-start-grid">
          <article class="eli-pro-start-card">
            <div class="eli-pro-start-top">
              <span class="eli-pro-start-badge">✦ LEVEL {{ start_level }} · PRE-BEGINNER</span>
              <span class="eli-pro-start-time">⚡ Instant Enrollment</span>
            </div>
            <div class="eli-pro-start-media">
              <img src="{{ url_for('static', filename='course-options/start-from-beginning.jpg') }}" alt="Start from the beginning">
            </div>
            <div class="eli-pro-start-body">
              <h2>Start from the Beginning ({{ start_level }})</h2>
              <p>Start learning from {{ start_level }} with no previous English knowledge required.</p>
              <ul class="eli-pro-feature-list">
                <li><i>✓</i><span>Designed for complete beginners starting at Level {{ start_level }}</span></li>
                <li><i>✓</i><span>Step-by-step video chapters &amp; guided exercises</span></li>
              </ul>
              <a class="btn btn-yellow full" href="{{ url_for('online_courses', category=category, level='A0') }}">Start from the Beginning (A0) →</a>
            </div>
          </article>
          <article class="eli-pro-start-card is-featured-test">
            <div class="eli-pro-start-top">
              <span class="eli-pro-start-badge" style="background:linear-gradient(135deg,#47257A,#7b4bb0);color:#fff">🎯 LEVEL ASSESSMENT (A0–C1)</span>
              <span class="eli-pro-start-time">⏱ 10–15 Mins · Free</span>
            </div>
            <div class="eli-pro-start-media">
              <img src="{{ url_for('static', filename='course-options/take-a-test.jpg') }}" alt="Start by Taking a Test">
            </div>
            <div class="eli-pro-start-body">
              <h2>Start by Taking a Placement Test</h2>
              <p>Complete the ELI placement test and unlock the courses available for your recommended level.</p>
              <ul class="eli-pro-feature-list">
                <li><i>✓</i><span>Assesses Reading, Grammar, Listening &amp; Speaking</span></li>
                <li><i>✓</i><span>Instant English level result (A0 to C1)</span></li>
              </ul>
              <a class="btn btn-purple full" href="{{ url_for('course_test_start', category=category, course_type=course_type) }}">Start by Taking a Test →</a>
            </div>
          </article>
        </section><p style="margin-top:24px;text-align:center"><a class="contact-link" href="{{ url_for('course_category', category=category) }}">← Change study format</a></p>
        """, info=CATEGORIES[category], category=category, course_type=course_type, course_name=COURSE_TYPES[course_type], start_level=start_level)
    return page("Choose Your Course Options", content)


@app.route("/courses/<category>/<course_type>/<schedule_kind>")
def course_kind_options(category, course_type, schedule_kind):
    if category not in CATEGORIES or course_type not in {"in-class", "live"} or schedule_kind not in {"individual", "group"}:
        abort(404)
    session["course_category"] = category
    session["course_type"] = course_type
    session["schedule_kind"] = schedule_kind

    # For students with a saved placement result, skip the starting-point page
    # and show schedules matching their assessed level and chosen Individual/Group
    # class type directly.
    student_id = session.get("student_account_id")
    if student_id:
        with get_db() as conn:
            saved_result = conn.execute(
                """SELECT recommended_level FROM results
                   WHERE student_account_id=? AND LOWER(TRIM(category))=LOWER(?)
                   ORDER BY id DESC LIMIT 1""",
                (student_id, category),
            ).fetchone()
        saved_level = (saved_result["recommended_level"] or "").strip().upper() if saved_result else ""
        if saved_level in CEFR_LEVELS:
            session["placement_level"] = saved_level
            session["result_level"] = saved_level
            return redirect(url_for("schedules", category=category, level=saved_level,
                                    course_type=course_type, schedule_kind=schedule_kind))

    start_level = START_LEVELS[category]
    content = render_template_string(JOURNEY_LUXURY_CSS + """
    <section class="hero page-intro eli-journey-hero">
      <div class="eli-journey-orb orb-1" aria-hidden="true"></div>
      <div class="eli-journey-orb orb-2" aria-hidden="true"></div>
      <div class="kicker">{{ info.name }} · {{ course_name }} · {{ kind_name }}</div>
      <h1>Choose Your Starting Point</h1>
      <p>Start from Level {{ start_level }} or take the placement test to unlock matching {{ kind_name|lower }} schedules.</p>
    </section>
    <section class="eli-pro-start-grid">
      <article class="eli-pro-start-card">
        <div class="eli-pro-start-top">
          <span class="eli-pro-start-badge">✦ LEVEL {{ start_level }} · PRE-BEGINNER</span>
          <span class="eli-pro-start-time">⚡ Instant Enrollment</span>
        </div>
        <div class="eli-pro-start-media">
          <img src="{{ url_for('static', filename='course-options/start-from-beginning.jpg') }}" alt="Start from the beginning">
        </div>
        <div class="eli-pro-start-body">
          <h2>Start from the Beginning ({{ start_level }})</h2>
          <p>Begin your {{ kind_name|lower }} English journey at Level {{ start_level }} right away.</p>
          <ul class="eli-pro-feature-list">
            <li><i>✓</i><span>No prior English knowledge or test required</span></li>
            <li><i>✓</i><span>View available Level {{ start_level }} {{ kind_name|lower }} schedules</span></li>
          </ul>
          <a class="btn btn-yellow full" href="{{ url_for('schedules', category=category, level=start_level, course_type=course_type, schedule_kind=schedule_kind) }}">Start from {{ start_level }} →</a>
        </div>
      </article>
      <article class="eli-pro-start-card is-featured-test">
        <div class="eli-pro-start-top">
          <span class="eli-pro-start-badge" style="background:linear-gradient(135deg,#47257A,#7b4bb0);color:#fff">🎯 LEVEL ASSESSMENT (A0–C1)</span>
          <span class="eli-pro-start-time">⏱ 10–15 Mins · Free</span>
        </div>
        <div class="eli-pro-start-media">
          <img src="{{ url_for('static', filename='course-options/take-a-test.jpg') }}" alt="Start by Taking a Test">
        </div>
        <div class="eli-pro-start-body">
          <h2>Start by Taking a Placement Test</h2>
          <p>Find the exact English level that is right for you, then see matching {{ kind_name|lower }} schedules.</p>
          <ul class="eli-pro-feature-list">
            <li><i>✓</i><span>Evaluates Reading, Grammar, Listening &amp; Speaking</span></li>
            <li><i>✓</i><span>Recommends your exact level from A0 to C1</span></li>
          </ul>
          <a class="btn btn-purple full" href="{{ url_for('course_test_start', category=category, course_type=course_type, schedule_kind=schedule_kind) }}">Start by Taking a Test →</a>
        </div>
      </article>
    </section><p style="margin-top:24px;text-align:center"><a class="contact-link" href="{{ url_for('course_options', category=category, course_type=course_type) }}">← Change class type</a></p>
    """, info=CATEGORIES[category], category=category, course_type=course_type, schedule_kind=schedule_kind, course_name=COURSE_TYPES[course_type], kind_name=schedule_kind.title(), start_level=start_level)
    return page("Choose Your Starting Point", content)

@app.route("/courses/<category>/<course_type>/test")
def course_test_start(category, course_type):
    if category not in CATEGORIES or course_type not in COURSE_TYPES: abort(404)
    session["course_type"] = course_type
    session["course_category"] = category
    schedule_kind = (request.args.get("schedule_kind") or "").strip().lower()
    # Never carry an old Individual/Group choice into a new test pathway.
    session["schedule_kind"] = schedule_kind if schedule_kind in {"individual", "group"} else "group"
    session.pop("placement_level", None)
    return redirect(url_for("register_student", category=category))


@app.route("/online-courses/<category>/<level>")
def online_courses(category, level):
    all_cats = get_all_categories()
    category = (category or "").strip().lower()
    level = (level or "A0").strip().upper()
    if category not in all_cats or level not in CEFR_LEVELS:
        abort(404)
    session["course_category"] = category
    session["selected_course_category_key"] = category
    session["course_type"] = "online"
    session["placement_level"] = level
    student_lvl_idx = CEFR_LEVELS.index(level)
    allowed_min_levels = CEFR_LEVELS[:student_lvl_idx + 1]
    placeholders = ",".join("?" for _ in allowed_min_levels)
    with get_db() as conn:
        rows = conn.execute(f"""SELECT * FROM managed_courses
            WHERE LOWER(TRIM(category))=LOWER(?) AND course_type='online' AND active=1 AND deleted=0
            AND UPPER(TRIM(required_level)) IN ({placeholders})
            ORDER BY CASE UPPER(TRIM(required_level))
                WHEN ? THEN 0
                ELSE 1
            END, id DESC""", (category, *allowed_min_levels, level)).fetchall()
    courses = []
    for r in rows:
        cd = dict(r)
        cd["pricing"] = get_online_course_pricing_details(cd)
        courses.append(cd)
    content = render_template_string("""
    <section class="hero page-intro">
      <div class="kicker">{{ info.name }} · Online Courses · Level {{ level|level_label(category) }}</div>
      <h1>Online Courses Available for Level {{ level|level_label(category) }}</h1>
      <p>Explore our online courses unlocked for {{ info.name }} at level <strong>{{ level }}</strong>{% if chargily_cfg.show_visa_payment %}. Switch currency below to view prices in Algerian Dinar (DZD), US Dollar ($ USD), or Euro (€ EUR) for Visa Card payments{% endif %}.</p>
      {% if chargily_cfg.show_visa_payment %}
      <div style="display:inline-flex;align-items:center;gap:8px;margin-top:14px;padding:7px 14px;border-radius:999px;background:rgba(255,255,255,.14);border:1px solid rgba(255,222,0,.45)">
        <span style="font-size:12px;font-weight:850;color:#ffde00">💳 Display Currency:</span>
        <button type="button" class="eli-curr-switch-btn is-active" onclick="window.setOnlineCardCurrency('DZD', this)" style="padding:5px 12px;border-radius:999px;border:0;background:#ffde00;color:#28104f;font-size:12px;font-weight:900;cursor:pointer">DZD (د.ج)</button>
        <button type="button" class="eli-curr-switch-btn" onclick="window.setOnlineCardCurrency('USD', this)" style="padding:5px 12px;border-radius:999px;border:0;background:rgba(255,255,255,.18);color:#fff;font-size:12px;font-weight:850;cursor:pointer">$ USD (Visa)</button>
        <button type="button" class="eli-curr-switch-btn" onclick="window.setOnlineCardCurrency('EUR', this)" style="padding:5px 12px;border-radius:999px;border:0;background:rgba(255,255,255,.18);color:#fff;font-size:12px;font-weight:850;cursor:pointer">€ EUR (Visa)</button>
      </div>
      {% endif %}
    </section>
    {% if courses %}
      <section class="info-grid" style="margin-top:24px">
        {% for c in courses %}
          {% set pr = c.pricing %}
          <article class="info-card" style="display:flex;flex-direction:column;position:relative">
            {% if pr.has_discount %}
              <span style="position:absolute;top:16px;right:16px;z-index:2;padding:5px 12px;border-radius:999px;background:#f20b59;color:#fff;font-size:11.5px;font-weight:900;box-shadow:0 6px 16px rgba(242,11,89,.35)">🔥 -{{ pr.discount_pct }}% OFF</span>
            {% endif %}
            {% if c.image_path %}
              <img src="{{ url_for('static', filename=c.image_path) }}" alt="{{ c.title }}" loading="lazy" style="width:100%;height:180px;object-fit:cover;border-radius:14px;margin-bottom:14px">
            {% else %}
              <div class="info-icon">💻</div>
            {% endif %}
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px">
              <span class="pill">{{ info.name }} · Level {{ c.required_level or level }}+</span>
              {% if pr.note %}<span class="pill" style="background:#f3ebfc;color:#47257A;font-size:11px">{{ pr.note }}</span>{% endif %}
            </div>
            <h2>{{ c.title }}</h2>
            <p style="flex:1">{{ c.description or 'Build your English skills with this online course.' }}</p>

            <!-- Course Card Price Banner (Original + Monthly in Parentheses Strikethrough Together when Discount is Active) -->
            <div class="eli-online-card-price-box"
                 data-dzd="{{ pr.price_dzd }} DZD"
                 data-orig-dzd="{% if pr.has_discount %}{{ pr.original_price_dzd }} DZD{% if pr.monthly_price_dzd %} ({{ pr.monthly_price_dzd }} DZD / Month){% endif %}{% endif %}"
                 data-mo-dzd="{% if not pr.has_discount and pr.monthly_price_dzd %}({{ pr.monthly_price_dzd }} DZD / Month){% endif %}"
                 data-sess-dzd="{% if pr.session_price_dzd %}{{ pr.session_price_dzd }} DZD / Session{% endif %}"
                 data-usd="${{ pr.price_usd }} USD"
                 data-orig-usd="{% if pr.has_discount %}${{ pr.original_usd }} USD{% if pr.monthly_usd %} (${{ pr.monthly_usd }} USD / Month){% endif %}{% endif %}"
                 data-mo-usd="{% if not pr.has_discount and pr.monthly_usd %}(${{ pr.monthly_usd }} USD / Month){% endif %}"
                 data-sess-usd="{% if pr.session_usd %}${{ pr.session_usd }} USD / Session{% endif %}"
                 data-eur="€{{ pr.price_eur }} EUR"
                 data-orig-eur="{% if pr.has_discount %}€{{ pr.original_eur }} EUR{% if pr.monthly_eur %} (€{{ pr.monthly_eur }} EUR / Month){% endif %}{% endif %}"
                 data-mo-eur="{% if not pr.has_discount and pr.monthly_eur %}(€{{ pr.monthly_eur }} EUR / Month){% endif %}"
                 data-sess-eur="{% if pr.session_eur %}€{{ pr.session_eur }} EUR / Session{% endif %}"
                 style="margin-top:14px;padding:12px 15px;border-radius:14px;background:linear-gradient(135deg,#28104f,#47257A);color:#fff;border:1.5px solid rgba(255,222,0,.55)">
              {% if pr. has_discount %}
                <div style="text-align:right;margin-bottom:2px">
                  <s class="eli-card-orig-val" style="color:#fda4af;font-size:12.5px;font-weight:750">
                    {{ pr.original_price_dzd }} DZD{% if pr.monthly_price_dzd %} ({{ pr.monthly_price_dzd }} DZD / Month){% endif %}
                  </s>
                </div>
              {% endif %}
              <div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px;flex-wrap:wrap">
                <span style="font-size:11.5px;color:rgba(255,255,255,.9);font-weight:800">
                  {% if pr.hours_text %}⏱ {{ pr.hours_text }}{% else %}Course Price{% endif %}
                </span>
                <div style="text-align:right">
                  <strong class="eli-card-main-val" style="color:#ffde00;font-size:20px;font-weight:900">{{ pr.price_dzd }} DZD</strong>
                  {% if not pr.has_discount and pr.monthly_price_dzd %}
                    <span class="eli-card-mo-val" style="font-size:12px;color:#dcfce7;font-weight:800;margin-left:4px">({{ pr.monthly_price_dzd }} DZD / Month)</span>
                  {% endif %}
                </div>
              </div>
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-top:4px;font-size:11.5px;color:rgba(255,255,255,.88)">
                <span class="eli-card-sess-val">{% if pr.session_price_dzd %}🎯 {{ pr.session_price_dzd }} DZD / Session{% else %}🔓 Full Access{% endif %}</span>
                {% if chargily_cfg.show_visa_payment %}<span>🌍 ${{ pr.price_usd }} · €{{ pr.price_eur }}</span>{% else %}<span>🇩🇿 Algerian Dinar (DZD)</span>{% endif %}
              </div>
            </div>

            <a class="btn btn-yellow" style="margin-top:14px" href="{{ url_for('managed_course_detail', course_id=c.id) }}">View Course &amp; Enroll →</a>
          </article>
        {% endfor %}
      </section>
      <script>
        window.setOnlineCardCurrency = function(curr, btn) {
          document.querySelectorAll('.eli-curr-switch-btn').forEach(b => {
            b.style.background = 'rgba(255,255,255,.18)';
            b.style.color = '#fff';
          });
          if (btn) {
            btn.style.background = '#ffde00';
            btn.style.color = '#28104f';
          }
          const key = curr.toLowerCase();
          document.querySelectorAll('.eli-online-card-price-box').forEach(box => {
            const mainEl = box.querySelector('.eli-card-main-val');
            const origEl = box.querySelector('.eli-card-orig-val');
            const moEl = box.querySelector('.eli-card-mo-val');
            const sessEl = box.querySelector('.eli-card-sess-val');
            if (mainEl) mainEl.textContent = box.getAttribute('data-' + key) || '';
            if (origEl) origEl.textContent = box.getAttribute('data-orig-' + key) || '';
            if (moEl) moEl.textContent = box.getAttribute('data-mo-' + key) || '';
            if (sessEl) {
              const sv = box.getAttribute('data-sess-' + key);
              if (sv) sessEl.textContent = '🎯 ' + sv;
            }
          });
        };
      </script>
    {% else %}
      <section class="card" style="text-align:center;margin:28px auto;max-width:760px"><div class="info-icon" style="margin:0 auto 12px">📚</div><h2>Online courses are being prepared</h2><p>There are no published online courses for {{ info.name }} at level {{ level }} yet. Please check again soon or contact ELI Institute.</p><a class="btn btn-purple" href="{{ url_for('contact') }}">Contact ELI Institute</a></section>
    {% endif %}
    <p style="margin-top:24px;text-align:center"><a class="contact-link" href="{{ url_for('level_course_format_choice', category=category, level=level) }}">← Back to study formats</a></p>
    """, info=all_cats[category], category=category, level=level, courses=courses, chargily_cfg=get_chargily_settings())
    return page("Online Courses", content)


@app.route("/schedules")
def schedules():
    all_cats = get_all_categories()
    category = (request.args.get("category") or session.get("selected_course_category_key") or session.get("course_category") or "adults").strip().lower()
    course_type = (request.args.get("course_type") or session.get("course_type") or "in-class").strip().lower()
    schedule_kind = (request.args.get("schedule_kind") or session.get("schedule_kind") or "group").strip().lower()
    raw_level_arg = (request.args.get("level") or "").strip().upper()
    show_all_levels = (raw_level_arg == "ALL")
    level = "ALL" if show_all_levels else (raw_level_arg or session.get("placement_level") or session.get("result_level") or START_LEVELS.get(category, "A0")).strip().upper()
    course_title = (request.args.get("course_title") or "").strip()
    if category not in all_cats or course_type not in {"online", "in-class", "live", "all"} or schedule_kind not in {"individual", "group"}:
        abort(404)
    if not show_all_levels and level not in CEFR_LEVELS:
        level = START_LEVELS.get(category, "A0")
    session["course_category"] = category
    if course_type != "all":
        session["course_type"] = course_type
    session["schedule_kind"] = schedule_kind
    if not show_all_levels:
        session["placement_level"] = level
    with get_db() as conn:
        cat_prefix = category.rstrip("s") if category in {"adults", "teens", "kids"} else category
        if course_type == "all" and show_all_levels:
            rows = conn.execute("""SELECT s.*,
              (SELECT COUNT(*) FROM course_bookings b WHERE b.schedule_id=s.id) AS booked
              FROM course_schedules s
              WHERE (LOWER(TRIM(s.category))=LOWER(?) OR LOWER(TRIM(s.category)) LIKE LOWER(?))
                AND s.active=1
              ORDER BY COALESCE(s.group_number, 1) ASC, s.level ASC, s.start_date, s.start_time, s.id""", (category, f"{cat_prefix}%")).fetchall()
        elif course_type == "all":
            rows = conn.execute("""SELECT s.*,
              (SELECT COUNT(*) FROM course_bookings b WHERE b.schedule_id=s.id) AS booked
              FROM course_schedules s
              WHERE LOWER(TRIM(s.category))=LOWER(?)
                AND UPPER(TRIM(s.level))=UPPER(?)
                AND LOWER(TRIM(COALESCE(s.schedule_kind, 'group')))=LOWER(?)
                AND s.active=1
              ORDER BY COALESCE(s.group_number, 1) ASC, s.start_date, s.start_time, s.id""", (category, level, schedule_kind)).fetchall()
        elif course_type == "online":
            rows = conn.execute("""SELECT s.*,
              (SELECT COUNT(*) FROM course_bookings b WHERE b.schedule_id=s.id) AS booked
              FROM course_schedules s
              WHERE LOWER(TRIM(s.category))=LOWER(?)
                AND LOWER(TRIM(s.course_type))='online'
                AND UPPER(TRIM(s.level))=UPPER(?)
                AND s.active=1
              ORDER BY COALESCE(s.group_number, 1) ASC, s.start_date, s.start_time, s.id""", (category, level)).fetchall()
        else:
            rows = conn.execute("""SELECT s.*,
              (SELECT COUNT(*) FROM course_bookings b WHERE b.schedule_id=s.id) AS booked
              FROM course_schedules s
              WHERE LOWER(TRIM(s.category))=LOWER(?)
                AND LOWER(TRIM(s.course_type))=LOWER(?)
                AND UPPER(TRIM(s.level))=UPPER(?)
                AND LOWER(TRIM(COALESCE(s.schedule_kind, 'group')))=LOWER(?)
                AND s.active=1
              ORDER BY COALESCE(s.group_number, 1) ASC, s.start_date, s.start_time, s.id""", (category, course_type, level, schedule_kind)).fetchall()
            if course_title:
                matched = [r for r in rows if (r["course_title"] or "").strip().lower() == course_title.lower()]
                if matched:
                    rows = matched
    available = [dict(r) for r in rows]
    course_name = "All Formats" if course_type == "all" else COURSE_TYPES[course_type]
    content = render_template_string(JOURNEY_LUXURY_CSS + """
    <style>
      /* Horizontal Full-Width Compact Schedule Rows */
      .eli-horizontal-sched-list {
        display: flex;
        flex-direction: column;
        gap: 14px;
        max-width: 1420px;
        margin: 26px auto 18px;
      }
      .eli-horizontal-sched-row {
        position: relative;
        display: grid;
        grid-template-columns: minmax(220px, 1.45fr) minmax(150px, 1fr) minmax(130px, 0.85fr) minmax(130px, 0.85fr) minmax(170px, 1.05fr) auto;
        align-items: center;
        gap: 18px;
        width: 100%;
        padding: 16px 24px;
        border-radius: 20px;
        background: linear-gradient(145deg, #ffffff 0%, #fcf9ff 100%);
        border: 1.5px solid #e5d8f4;
        border-left: 6px solid #47257A;
        box-shadow: 0 10px 26px rgba(45, 18, 82, 0.06);
        transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.28s ease, border-color 0.25s ease;
      }
      .eli-horizontal-sched-row:hover {
        transform: translateY(-3px);
        border-color: var(--yellow, #ffde00);
        border-left-color: var(--yellow, #ffde00);
        box-shadow: 0 18px 38px rgba(45, 18, 82, 0.13);
      }
      .eli-h-col-main {
        min-width: 0;
      }
      .eli-h-badges {
        display: flex;
        align-items: center;
        gap: 6px;
        flex-wrap: wrap;
        margin-bottom: 5px;
      }
      .eli-h-badge {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 3px 10px;
        border-radius: 999px;
        background: #f1e8fb;
        color: #47257A;
        font-size: 11px;
        font-weight: 850;
      }
      .eli-h-badge.is-live {
        background: #e0f2fe;
        color: #0369a1;
      }
      .eli-h-badge.is-indiv {
        background: #fff7d6;
        color: #6e5200;
      }
      .eli-h-col-main h2 {
        margin: 0;
        font-size: 18.5px;
        line-height: 1.25;
        color: #28104f;
      }
      .eli-h-col-main small {
        display: block;
        margin-top: 2px;
        color: var(--muted);
        font-size: 12.5px;
        font-weight: 700;
      }
      .eli-h-cell {
        display: flex;
        flex-direction: column;
        gap: 3px;
        min-width: 0;
      }
      .eli-h-cell-label {
        font-size: 10.5px;
        font-weight: 850;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        color: var(--muted);
      }
      .eli-h-cell-val {
        font-size: 14px;
        font-weight: 800;
        color: #28104f;
        line-height: 1.35;
      }
      .eli-h-cell-sub {
        font-size: 12px;
        color: #6b5e7a;
        font-weight: 650;
      }
      .eli-h-days-wrap {
        display: flex;
        gap: 5px;
        flex-wrap: wrap;
      }
      .eli-h-day-pill {
        padding: 4px 9px;
        border-radius: 8px;
        background: #f3ebfc;
        color: #47257A;
        font-size: 12px;
        font-weight: 850;
      }
      .eli-h-action {
        display: flex;
        align-items: center;
        justify-content: flex-end;
      }
      .eli-h-action .btn {
        min-height: 42px;
        padding: 10px 20px;
        font-size: 13.5px;
        border-radius: 12px;
        white-space: nowrap;
      }
      html[data-theme="dark"] .eli-horizontal-sched-row {
        background: linear-gradient(145deg, #3b1f63 0%, #301752 100%) !important;
        border-color: #663e9c !important;
        border-left-color: #ffde00 !important;
      }
      html[data-theme="dark"] .eli-h-col-main h2,
      html[data-theme="dark"] .eli-h-cell-val {
        color: #ffffff !important;
      }
      html[data-theme="dark"] .eli-h-cell-sub,
      html[data-theme="dark"] .eli-h-col-main small {
        color: #dfd0f5 !important;
      }
      html[data-theme="dark"] .eli-h-day-pill,
      html[data-theme="dark"] .eli-h-badge {
        background: #522d84 !important;
        color: #ffde00 !important;
      }
      @media (max-width: 1120px) {
        .eli-horizontal-sched-row {
          grid-template-columns: repeat(3, minmax(0, 1fr));
          gap: 14px;
        }
        .eli-h-action {
          grid-column: 1 / -1;
          justify-content: stretch;
        }
        .eli-h-action .btn {
          width: 100%;
        }
      }
      @media (max-width: 640px) {
        .eli-horizontal-sched-row {
          grid-template-columns: 1fr 1fr;
          padding: 16px;
        }
        .eli-h-col-main {
          grid-column: 1 / -1;
        }
      }
    </style>

    <section class="hero page-intro eli-journey-hero">
      <div class="eli-journey-orb orb-1" aria-hidden="true"></div>
      <div class="eli-journey-orb orb-2" aria-hidden="true"></div>
      <div class="eli-journey-stepper" aria-label="Enrollment steps">
        <span class="eli-step-pill is-done"><span class="eli-step-num-dot">✓</span> Level {{ level|level_label(category) }}</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill is-done"><span class="eli-step-num-dot">✓</span> {{ course_name }}</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill is-done"><span class="eli-step-num-dot">✓</span> {{ kind_name }}</span>
        <span class="eli-step-connector" aria-hidden="true"></span>
        <span class="eli-step-pill is-current"><span class="eli-step-num-dot">4</span> Select Schedule</span>
      </div>
      <div class="kicker">{{ info.name }} · {{ course_name }} · {{ kind_name }} · Level {{ level|level_label(category) }}</div>
      <h1>Select Your Class Schedule</h1>
      <p>Choose your preferred schedule below to complete your registration.</p>
    </section>

    {% if available %}
      <section class="eli-horizontal-sched-list" aria-label="Available class schedules">
        {% for item in available %}
          {% set is_indiv = (item.schedule_kind == 'individual') %}
          {% set places_left = item.capacity - item.booked %}
          <article class="eli-horizontal-sched-row">
            <!-- 1. Schedule Title & Core Badges (Every Schedule is a Numbered Group) -->
            <div class="eli-h-col-main">
              <div class="eli-h-badges">
                <span class="eli-h-badge" style="background:#28104f;color:#ffde00;font-weight:900">
                  👥 Group {{ "%02d"|format(item.group_number or loop.index) }}
                </span>
                <span class="eli-h-badge">🎓 Level {{ item.level|level_label(item.category) }}</span>
                <span class="eli-h-badge {{ 'is-indiv' if is_indiv else '' }}">
                  {{ '👤 1-to-1 Individual' if is_indiv else '👥 Group Class' }}
                </span>
                {% if item.course_type == 'live' %}
                  <span class="eli-h-badge is-live">🎥 Live via Google Meet</span>
                {% else %}
                  <span class="eli-h-badge">🏫 In-Class · Biskra</span>
                {% endif %}
              </div>
              <h2>Group {{ "%02d"|format(item.group_number or loop.index) }} — {{ item.schedule_label }}</h2>
              <small>{{ item.course_title or (info.name ~ ' English Course') }}</small>
            </div>

            <!-- 2. Days -->
            <div class="eli-h-cell">
              <span class="eli-h-cell-label">📅 Days</span>
              {% if item.days %}
                <div class="eli-h-days-wrap">
                  {% for d in item.days.split(',') %}
                    <span class="eli-h-day-pill">{{ d.strip() }}</span>
                  {% endfor %}
                </div>
              {% else %}
                <span class="eli-h-cell-val">Flexible Days</span>
              {% endif %}
            </div>

            <!-- 3. Time -->
            <div class="eli-h-cell">
              <span class="eli-h-cell-label">⏰ Time</span>
              <span class="eli-h-cell-val">{{ item.start_time or 'TBD' }}{% if item.end_time %} – {{ item.end_time }}{% endif %}</span>
            </div>

            <!-- 4. Start Date & Instructor -->
            <div class="eli-h-cell">
              <span class="eli-h-cell-label">🗓️ Starts · Teacher</span>
              <span class="eli-h-cell-val">{{ item.start_date or 'Upcoming' }}</span>
              <span class="eli-h-cell-sub">👩‍🏫 {{ item.teacher_name or 'ELI Instructor' }}</span>
            </div>

            <!-- 5. Location / Meet Info & Places -->
            <div class="eli-h-cell">
              <span class="eli-h-cell-label">
                {% if item.course_type == 'live' %}🎥 Platform{% else %}📍 Classroom{% endif %}
              </span>
              <span class="eli-h-cell-val">
                {% if item.course_type == 'live' %}
                  Google Meet Live
                {% else %}
                  {{ item.classroom or 'ELI Campus Biskra' }}
                {% endif %}
              </span>
              <span class="eli-h-cell-sub">
                {% if places_left <= 0 %}
                  <strong style="color:#a20a3b">🔴 Group Full ({{ item.booked }} / {{ item.capacity }} seats — Max Reached)</strong>
                {% elif is_indiv %}
                  🟢 Private 1-to-1 Slot Available
                {% else %}
                  🟢 {{ places_left }} / {{ item.capacity }} seats left (Min {{ item.min_students or 5 }})
                {% endif %}
              </span>
            </div>

            <!-- 6. Action Button -->
            <div class="eli-h-action">
              {% if places_left <= 0 %}
                <a class="btn btn-purple" style="background:linear-gradient(135deg,#a20a3b,#6a3ab2);color:#fff" href="{{ url_for('book_schedule', schedule_id=item.id) }}">⏳ Full · Join Waiting List →</a>
              {% else %}
                <a class="btn btn-yellow" href="{{ url_for('book_schedule', schedule_id=item.id) }}">Reserve Seat →</a>
              {% endif %}
            </div>
          </article>
        {% endfor %}
      </section>
    {% else %}
      <section class="card" style="text-align:center;margin:28px auto;max-width:760px">
        <div class="info-icon" style="margin:0 auto 12px">🗓️</div>
        <h2>No available schedules for this selection yet</h2>
        <p>There are currently no active {{ kind_name|lower }} schedules for {{ info.name }} at level {{ level }}. Please contact ELI Institute or check back soon.</p>
        <a class="btn btn-purple" href="{{ url_for('contact') }}">Contact ELI Institute</a>
      </section>
    {% endif %}

    <p style="text-align:center;margin-top:20px"><a class="contact-link" href="{{ url_for('level_course_kind_choice', category=category, level=(level if level in ('A0','A1','A2','B1','B2','C1') else 'A0'), course_type=course_type if course_type in ('in-class','live') else 'in-class') }}">← Back to previous step</a></p>
    """, info=all_cats[category], category=category, level=level, available=available, course_type=course_type, schedule_kind=schedule_kind, course_name=course_name, COURSE_TYPES=COURSE_TYPES, kind_name=schedule_kind.title())
    return page("Available Course Schedules", content)


@app.route("/book/<int:schedule_id>", methods=["GET", "POST"])
def book_schedule(schedule_id):
    """
    Course schedule registration:
    - Live / Online schedules: requires Full Name, Phone Number, Email Address (for Meet link & notifications), Username, Password, and payment method; automatically creates a student account.
    - In-Class schedules: collects Full Name, Phone Number, optional Email Address, and payment method.
    """
    with get_db() as conn:
        row = conn.execute("""SELECT s.*,
          (SELECT COUNT(*) FROM course_bookings b WHERE b.schedule_id=s.id) AS booked
          FROM course_schedules s WHERE s.id=? AND s.active=1""", (schedule_id,)).fetchone()
    if not row:
        abort(404)
    schedule = dict(row)
    student_level = (session.get("placement_level") or session.get("result_level") or session.get("level") or "").strip().upper()
    req_lvl = (schedule.get("level") or "A0").strip().upper()
    if student_level and student_level in CEFR_LEVELS and req_lvl in CEFR_LEVELS:
        if CEFR_LEVELS.index(student_level) < CEFR_LEVELS.index(req_lvl):
            req_disp = format_level_label(req_lvl, schedule.get("category"))
            cur_disp = format_level_label(student_level, schedule.get("category"))
            flash(
                f"Placement Level Requirement ({req_disp})||This class schedule requires a minimum level of {req_disp} (your current level is {cur_disp}). Take the Placement Test or choose a schedule matching your level.",
                "level_warning",
            )
            return redirect(url_for("schedules", category=schedule["category"], course_type=schedule["course_type"], schedule_kind=schedule.get("schedule_kind") or "group", level=student_level))
    if schedule["booked"] >= schedule["capacity"]:
        if request.method == "POST" and request.form.get("form_mode") == "waiting_list":
            first_name = request.form.get("first_name", "").strip()[:60]
            last_name = request.form.get("last_name", "").strip()[:60]
            full_name = f"{first_name} {last_name}".strip()[:120] or request.form.get("full_name", "").strip()[:120]
            phone = request.form.get("phone", "").strip()[:40]
            email = request.form.get("email", "").strip()[:160]
            if not first_name or not last_name or not phone or not email or "@" not in email:
                flash("Please enter your first name, last name, phone number, and a valid email address to join the waiting list.", "error")
            else:
                now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                grp_label = f"Group {int(schedule.get('group_number') or 1):02d} — {schedule['schedule_label']}"
                with get_db() as conn:
                    cur = conn.execute(
                        """INSERT INTO schedule_waiting_list
                           (schedule_id, first_name, last_name, full_name, phone, email, status, created_at)
                           VALUES (?, ?, ?, ?, ?, ?, 'waiting', ?)""",
                        (schedule_id, first_name, last_name, full_name, phone, email, now_str),
                    )
                    wl_id = cur.lastrowid
                    conn.execute(
                        """INSERT INTO admin_notifications
                           (message, student_name, course_type, course_name, source_table, record_id, is_read, created_at)
                           VALUES (?, ?, ?, ?, 'waiting_list', ?, 0, ?)""",
                        (
                            f"⏳ Waiting List: {full_name} ({phone} · {email}) joined the waiting list for full {grp_label} ({schedule['category'].title()} · Level {schedule['level']}).",
                            full_name,
                            schedule["course_type"],
                            grp_label,
                            wl_id,
                            now_str,
                        ),
                    )
                    conn.commit()
                flash(f"You are on the Waiting List, {first_name}!||We will notify you by email as soon as a seat opens in {grp_label}.", "success")
                done_html = render_template_string("""
                <section class="hero page-intro">
                  <div class="kicker">⏳ WAITING LIST CONFIRMED</div>
                  <h1>You Are on the Waiting List, {{ first_name }}!</h1>
                  <p>We have saved your place on the waiting list for <strong>Group {{ '%02d'|format(schedule.group_number or 1) }} — {{ schedule.schedule_label }}</strong> (Level {{ schedule.level }}).</p>
                </section>
                <section class="card" style="text-align:center;max-width:720px;margin:24px auto">
                  <div class="result-mark" style="background:#f3ebfc;color:#47257A">⏳</div>
                  <h2>We Will Email You as Soon as a Seat Opens!</h2>
                  <p>As soon as a spot becomes available in <strong>Group {{ '%02d'|format(schedule.group_number or 1) }}</strong>, ELI Administration will add you and send an instant email to <strong>{{ email }}</strong> with a direct link to complete your registration.</p>
                  <p><strong>Name:</strong> {{ full_name }} · <strong>Phone:</strong> {{ phone }} · <strong>Email:</strong> {{ email }}</p>
                  <div class="actions" style="justify-content:center;gap:12px;flex-wrap:wrap;margin-top:20px">
                    <a class="btn btn-yellow" href="{{ url_for('schedules', category=schedule.category, level=schedule.level, course_type=schedule.course_type, schedule_kind=schedule.schedule_kind) }}">← View Other Available Groups</a>
                    <a class="btn btn-purple" href="{{ url_for('home') }}">Back to Home →</a>
                  </div>
                </section>
                """, first_name=first_name, full_name=full_name, phone=phone, email=email, schedule=schedule)
                return page("Waiting List Confirmed", done_html)

        waitlist_html = render_template_string("""
        <section class="hero page-intro" style="background:linear-gradient(125deg,#3b1564 0%,#7a1c4b 100%)">
          <div class="kicker">🔴 GROUP FULL · MAXIMUM SEATS REACHED ({{ schedule.booked }} / {{ schedule.capacity }})</div>
          <h1>Group {{ '%02d'|format(schedule.group_number or 1) }} Is Currently Full</h1>
          <p><strong>{{ schedule.schedule_label }}</strong> ({{ schedule.days }} · {{ schedule.start_time }}{% if schedule.end_time %}–{{ schedule.end_time }}{% endif %}) has reached its maximum number of students ({{ schedule.capacity }} seats).</p>
        </section>

        <section class="card" style="max-width:780px;margin:24px auto;border:2px solid #e4d6f5">
          <div style="display:flex;align-items:center;gap:12px;padding:14px 18px;border-radius:16px;background:#fff0f2;border:1.5px solid #ffd8df;color:#a20a3b;margin-bottom:20px">
            <span style="font-size:24px">⏳</span>
            <div>
              <strong style="display:block;font-size:15px">This Group &amp; Time Slot Is Full — Join the Priority Waiting List!</strong>
              <span style="font-size:13.5px">Enter your First Name, Last Name, Phone Number, and Email below. You will be added automatically to our Waiting List in the Admin Dashboard, and as soon as a seat opens, we will enroll you and email you a direct link!</span>
            </div>
          </div>

          <h2>📋 Join the Waiting List for Group {{ '%02d'|format(schedule.group_number or 1) }}</h2>
          <p class="muted">{{ schedule.course_title or info.name ~ ' English' }} · Level {{ schedule.level }} · {{ schedule.days }} ({{ schedule.start_time }})</p>

          <form method="post">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
            <input type="hidden" name="form_mode" value="waiting_list">
            <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
              <div class="field">
                <label for="wl_first_name">First Name *</label>
                <input id="wl_first_name" name="first_name" type="text" maxlength="60" required placeholder="Enter your first name">
              </div>
              <div class="field">
                <label for="wl_last_name">Last Name *</label>
                <input id="wl_last_name" name="last_name" type="text" maxlength="60" required placeholder="Enter your last name">
              </div>
              <div class="field">
                <label for="wl_phone">Phone Number *</label>
                <input id="wl_phone" name="phone" type="tel" maxlength="40" required placeholder="e.g. 06 59 72 08 21">
              </div>
              <div class="field">
                <label for="wl_email">Email Address *</label>
                <input id="wl_email" name="email" type="email" maxlength="160" required placeholder="yourname@gmail.com">
              </div>
            </div>
            <button class="btn btn-yellow full" style="margin-top:10px" type="submit">⏳ Join Waiting List &amp; Notify Me When a Seat Opens →</button>
          </form>
          <p style="text-align:center;margin-top:16px"><a class="contact-link" href="{{ url_for('schedules', category=schedule.category, level=schedule.level, course_type=schedule.course_type, schedule_kind=schedule.schedule_kind) }}">← Choose Another Group / Time Slot</a></p>
        </section>
        """, schedule=schedule, info=get_category_info(schedule["category"]), csrf_token_value=get_csrf_token())
        return page("Group Full · Join Waiting List", waitlist_html)

    needs_account = True
    account = None
    if session.get("student_account_id"):
        with get_db() as conn:
            account_row = conn.execute("SELECT * FROM student_accounts WHERE id=?", (session["student_account_id"],)).fetchone()
        account = dict(account_row) if account_row else None

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        contact_email = request.form.get("contact_email", "").strip()[:160]
        date_of_birth = request.form.get("date_of_birth", "").strip()[:20]
        address = request.form.get("address", "").strip()[:300]
        notes = request.form.get("notes", "").strip()[:1000]
        payment = request.form.get("payment_method", "")
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        ok_em, em_err = validate_real_email_address(contact_email, required=(needs_account and not account))

        if not full_name or not phone or payment not in {"in_person", "card", "edahabia", "cib", "visa"}:
            flash("Please complete your full name, phone number, and payment method.", "error")
        elif not ok_em:
            flash(em_err, "error")
        elif needs_account and not account and (not username or len(password) < 6):
            flash("Please choose a username and a password (at least 6 characters) to create your student account.", "error")
        elif needs_account and not account and password != confirm_password:
            flash("Password and Confirm Password do not match. Please enter the same password twice.", "error")
        else:
            with get_db() as conn:
                if conn.__class__.__name__ != "_PgConnectionWrapper": conn.execute("BEGIN IMMEDIATE")
                current = conn.execute("SELECT COUNT(*) FROM course_bookings WHERE schedule_id=?", (schedule_id,)).fetchone()[0]
                if current >= schedule["capacity"]:
                    conn.rollback()
                    flash("This group just reached maximum capacity! You can join the Waiting List below.", "info")
                    return redirect(url_for("book_schedule", schedule_id=schedule_id))

                final_email = contact_email or (account.get("contact_email") if account else "") or ""

                ok_acct, acct_err, matched_acct = resolve_or_validate_student_account(
                    conn,
                    full_name=full_name,
                    phone=phone,
                    email=final_email,
                    username=(username if needs_account else ""),
                    password=(password if needs_account else ""),
                    needs_account=needs_account,
                    logged_in_account=account,
                )
                if not ok_acct:
                    conn.rollback()
                    flash(acct_err, "error")
                    return redirect(url_for("book_schedule", schedule_id=schedule_id))

                active_acct = matched_acct or account
                student_id = active_acct["id"] if active_acct else None

                already_in, dup_course_msg = check_already_enrolled_in_course(
                    conn,
                    student_account_id=student_id,
                    full_name=full_name,
                    phone=phone,
                    email=final_email,
                    schedule_id=schedule_id,
                )
                if already_in:
                    conn.rollback()
                    flash(dup_course_msg, "error")
                    return redirect(url_for("book_schedule", schedule_id=schedule_id))

                saved_username = (active_acct.get("username") or active_acct.get("email") or "") if active_acct else ""

                if needs_account and not active_acct:
                    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    cursor = conn.execute(
                        """INSERT INTO student_accounts
                           (full_name, email, username, contact_email, password_hash, phone, date_of_birth, address, category, created_at, email_verified)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
                        (
                            full_name[:120],
                            username[:160],
                            username[:120],
                            final_email[:160],
                            generate_password_hash(password),
                            phone[:40],
                            date_of_birth,
                            address,
                            schedule["category"],
                            now_str,
                        ),
                    )
                    student_id = getattr(cursor, "lastrowid", None) or (conn.execute("SELECT id FROM student_accounts WHERE username=? ORDER BY id DESC LIMIT 1", (username[:120],)).fetchone() or [None])[0]
                    saved_username = username[:120]
                    account = {"id": student_id, "full_name": full_name[:120], "username": saved_username}
                    was_existing_account = False
                elif active_acct:
                    was_existing_account = True
                    account = active_acct
                    conn.execute(
                        """UPDATE student_accounts
                           SET phone = COALESCE(NULLIF(?, ''), phone),
                               contact_email = COALESCE(NULLIF(?, ''), contact_email),
                               date_of_birth = COALESCE(NULLIF(?, ''), date_of_birth),
                               address = COALESCE(NULLIF(?, ''), address)
                           WHERE id = ?""",
                        (phone[:40], final_email[:160], date_of_birth, address, student_id),
                    )
                else:
                    was_existing_account = False

                now_booking_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                sched_session_name = compute_inclass_session_from_date(now_booking_str) if str(schedule.get("course_type") or "").strip().lower() == "in-class" else ""
                booking_cursor = conn.execute(
                    """INSERT INTO course_bookings
                       (schedule_id, full_name, date_of_birth, phone, email, username, address, notes,
                        payment_method, payment_status, created_at, student_account_id, session_name)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        schedule_id,
                        full_name[:120],
                        date_of_birth,
                        phone[:40],
                        final_email[:160],
                        saved_username,
                        address,
                        notes,
                        payment,
                        "pending",
                        now_booking_str,
                        student_id,
                        sched_session_name,
                    ),
                )
                new_booking_id = getattr(booking_cursor, "lastrowid", None) or (conn.execute("SELECT id FROM course_bookings WHERE schedule_id=? AND phone=? ORDER BY id DESC LIMIT 1", (schedule_id, phone[:40])).fetchone() or [None])[0]

                # Create automatic welcome message in the built-in course chat box (controlled by Admin Notification Templates)
                tpl_sched = render_notification_template(
                    "schedule_registration",
                    {
                        "student_name": full_name[:60],
                        "course_name": schedule["schedule_label"],
                        "level": schedule["level"],
                        "format": COURSE_TYPES.get(schedule["course_type"], schedule["course_type"]),
                        "days": schedule["days"],
                        "time": schedule["start_time"],
                        "start_date": schedule["start_date"],
                    },
                )
                if tpl_sched["send_chat"] and tpl_sched["chat_message"]:
                    conn.execute(
                        """INSERT INTO student_messages
                           (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                           VALUES (?, 0, ?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                        (
                            new_booking_id,
                            student_id or 0,
                            tpl_sched["chat_message"],
                            now_booking_str,
                        ),
                    )

                sc_pr = get_schedule_pricing_details(schedule)
                sc_pm_map = {
                    "edahabia": f"Edahabia Card ({sc_pr['price_dzd']} DZD — Online Card Checkout)",
                    "cib": f"CIB Bank Card ({sc_pr['price_dzd']} DZD — Online Card Checkout)",
                    "visa": f"Visa / Mastercard (${sc_pr['price_usd']} USD / €{sc_pr['price_eur']} EUR — International Card)",
                    "card": f"Online Card ({sc_pr['price_dzd']} DZD)",
                    "in_person": f"Pay in Person at ELI Institute ({sc_pr['price_dzd']} DZD — Cash at Reception)",
                }
                sc_pm_str = sc_pm_map.get(payment, payment)
                conn.execute(
                    """INSERT INTO admin_notifications
                       (message, student_name, course_type, course_name, source_table, record_id, is_read, created_at)
                       VALUES (?, ?, ?, ?, 'booking', ?, 0, ?)""",
                    (
                        f"New registration: {full_name[:120]} ({final_email or phone[:40]}) registered for {schedule.get('course_title') or schedule['schedule_label']} ({COURSE_TYPES.get(schedule['course_type'], schedule['course_type'])}) · Payment Method: {sc_pm_str} · Status: Awaiting Payment.",
                        full_name[:120],
                        schedule["course_type"],
                        schedule.get("course_title") or schedule["schedule_label"],
                        new_booking_id,
                        now_booking_str,
                    ),
                )
                if session.get("last_result_id"):
                    conn.execute(
                        "UPDATE results SET full_name=?, phone=?, student_account_id=COALESCE(?, student_account_id) WHERE id=?",
                        (full_name[:120], phone[:40], student_id, session["last_result_id"]),
                    )
                conn.commit()

            # Send automatic confirmation email if email is provided and enabled in Admin Notification Templates
            if final_email and "@" in final_email and tpl_sched["send_email"]:
                send_eli_email(
                    to_email=final_email,
                    subject=tpl_sched["email_subject"],
                    html_body=tpl_sched["email_html"],
                    plain_body=tpl_sched["email_plain"],
                )
            for c_ev in get_matching_custom_event_campaigns(
                "schedule_registration",
                {
                    "student_name": full_name[:60],
                    "course_name": schedule["schedule_label"],
                    "category": schedule["category"],
                    "level": schedule["level"],
                    "format": schedule["course_type"],
                    "group_name": f"Group {int(schedule['group_number'] or 1):02d}",
                    "days": schedule["days"],
                    "time": schedule["start_time"],
                    "start_date": schedule["start_date"],
                },
            ):
                if final_email and "@" in final_email:
                    send_eli_email(to_email=final_email, subject=c_ev["email_subject"], html_body=c_ev["email_html"], plain_body=c_ev["email_plain"])

            first_name = (full_name or "Student").strip().split()[0]
            if student_id:
                session["student_account_id"] = student_id
                from .tenant_context import get_current_institute_id
                session["student_institute_id"] = get_current_institute_id()
            session["recent_reg_token"] = f"booking:{new_booking_id}"

            if not was_existing_account and student_id:
                session["student_welcome_new"] = True
            else:
                session.pop("student_welcome_new", None)

            # If student selected Edahabia or Visa Card AND Chargily Pay is enabled in Admin Settings, redirect straight to Chargily Checkout!
            ch_cfg = get_chargily_settings()
            if payment in {"edahabia", "cib", "visa"} and ch_cfg.get("enabled") and (ch_cfg.get("secret_key") or "").strip():
                return redirect(url_for("chargily_start_checkout", source_table="booking", record_id=new_booking_id))

            if not was_existing_account and student_id:
                flash(f"Welcome to ELI Institute, {first_name}!||Your new account is ready and your registration was submitted.", "register")
            else:
                flash(f"Congratulations, {first_name}!||Your registration has been submitted successfully.", "success")
            return redirect(url_for("registration_success_page", source_table="booking", record_id=new_booking_id))

            content = render_template_string("""
            <section class="hero page-intro">
              <div class="kicker">Registration received ✓</div>
              <h1>Welcome to ELI, {{ name }}!</h1>
              <p>Your registration for <strong>{{ schedule.schedule_label }}</strong> ({{ COURSE_TYPES.get(schedule.course_type, schedule.course_type|title) }}) has been submitted successfully.</p>
            </section>
            <section class="card" style="text-align:center;max-width:720px;margin:24px auto">
              <div class="result-mark">✓</div>
              <h2>Group {{ '%02d'|format(schedule.group_number or 1) }} — {{ schedule.schedule_label }}</h2>
              <p>{{ schedule.course_title or info.name ~ ' English' }} · Level {{ schedule.level }}</p>
              <p><strong>Phone:</strong> {{ phone }}{% if final_email %} · <strong>Email:</strong> {{ final_email }}{% endif %}</p>
              <div class="actions" style="justify-content:center;gap:12px;flex-wrap:wrap;margin-top:20px">
                <a class="btn btn-purple" href="{{ url_for('home') }}">Back to Home →</a>
              </div>
            </section>
            """, name=full_name, phone=phone, final_email=final_email, payment=payment, schedule=schedule, info=get_category_info(schedule["category"]), COURSE_TYPES=COURSE_TYPES)
            return page("Registration Submitted", content)

    content = render_template_string("""
    <section class="hero page-intro">
      <div class="kicker">{{ COURSE_TYPES.get(schedule.course_type, schedule.course_type|title) }} Registration</div>
      <h1>Register for Your {{ 'Live Course' if schedule.course_type == 'live' else ('Online Course' if schedule.course_type == 'online' else 'In-Class Course') }}</h1>
      <p>{{ schedule.course_title or info.name ~ ' English' }} · Level {{ schedule.level }} · {{ '1-to-1 Individual' if schedule.schedule_kind == 'individual' else 'Group Class' }}</p>
      <p><span class='pill' style='background:#ffde00;color:#28104f;margin-right:6px'>👥 Group {{ '%02d'|format(schedule.group_number or 1) }}</span> {{ schedule.schedule_label }} · {{ schedule.days }} · {{ schedule.start_time }}{% if schedule.end_time %}–{{ schedule.end_time }}{% endif %}</p>
    </section>
    <section class="card" style="max-width:850px;margin:24px auto">
      <h2>{{ 'Student Account & Course Registration' if needs_account else 'In-Class Student Registration Form' }}</h2>
      <p class="muted">
        {% if needs_account %}
          Complete your details, email address, and login credentials below. Once your payment is confirmed, your <strong>Google Meet Live Link</strong> will appear inside your Course Details page (with direct Admin Chat) and will also be sent to your email.
        {% else %}
          Enter your personal information, email address, and payment method below to reserve your place in this class.
        {% endif %}
      </p>
      <form method="post">
        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
        <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
          <div class="field">
            <label for="full_name">Full name *</label>
            <input id="full_name" name="full_name" type="text" maxlength="120" required value="{{ account.full_name if account else '' }}" placeholder="Enter your full name">
          </div>
          <div class="field">
            <label for="phone">Phone number *</label>
            <input id="phone" name="phone" type="tel" maxlength="40" required value="{{ account.phone if account else '' }}" placeholder="e.g. 06 59 72 08 21">
          </div>
        </div>
        <div class="field">
          <label for="contact_email">Email address (optional)</label>
          <input id="contact_email" name="contact_email" type="email" maxlength="160" value="{{ account.contact_email if account and account.contact_email else '' }}" placeholder="yourname@gmail.com">
          <small class="muted">{% if schedule.course_type == 'live' %}We use your email to send your Google Meet link, schedule updates, and messages from ELI Administration.{% else %}We use your email to send your course confirmation, schedule updates, and direct messages from ELI Administration.{% endif %}</small>
        </div>
        {% if needs_account %}
          {% if account %}
            <div class="field">
              <label>Account Username</label>
              <input type="text" value="{{ account.username or account.email }}" readonly>
              <small class="muted">You are currently signed in to your student account.</small>
            </div>
          {% else %}
            <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
              <div class="field">
                <label for="username">Username *</label>
                <input id="username" name="username" type="text" maxlength="120" required autocomplete="username" placeholder="Choose a username">
              </div>
              <div class="field">
                <label for="password">Password *</label>
                <input id="password" name="password" type="password" minlength="6" maxlength="128" required autocomplete="new-password" placeholder="Min 6 characters">
              </div>
              <div class="field">
                <label for="confirm_password">Confirm Password *</label>
                <input id="confirm_password" name="confirm_password" type="password" minlength="6" maxlength="128" required autocomplete="new-password" placeholder="Re-enter password">
              </div>
            </div>
          {% endif %}
        {% endif %}
        <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
          <div class="field">
            <label for="date_of_birth">Date of birth</label>
            <input id="date_of_birth" name="date_of_birth" type="date" value="{{ account.date_of_birth if account else '' }}">
          </div>
          <div class="field">
            <label for="address">Address</label>
            <input id="address" name="address" type="text" maxlength="300" value="{{ account.address if account else '' }}" placeholder="Your city / address">
          </div>
        </div>
        <div class="field">
          <label for="notes">Notes (optional)</label>
          <textarea id="notes" name="notes" rows="2" maxlength="1000" placeholder="Any learning preferences or questions"></textarea>
        </div>
        {% set pr = schedule_pricing %}
        <div style="margin:20px 0 16px;padding:18px 22px;border-radius:20px;background:linear-gradient(135deg,#28104f 0%,#47257A 100%);color:#fff;border:2px solid #ffde00;display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;box-shadow:0 14px 32px rgba(40,16,79,.18)">
          <div>
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:6px">
              <span class="pill" style="background:#ffde00;color:#28104f;font-size:11px;font-weight:900">💳 {{ pr.track_label }}</span>
              {% if pr.hours_text %}
                <span class="pill" style="background:rgba(255,255,255,.18);color:#fff;font-size:11px;font-weight:850">⏱ {{ pr.hours_text }}</span>
              {% endif %}
              {% if pr.has_discount %}
                <span class="pill" style="background:#f20b59;color:#fff;font-size:11px;font-weight:900">🔥 -{{ pr.discount_pct }}% OFF</span>
              {% endif %}
              {% if pr.note %}
                <span class="pill" style="background:#dcfce7;color:#166534;font-size:11px;font-weight:900">✨ {{ pr.note }}</span>
              {% endif %}
            </div>
            <h3 style="margin:0;color:#fff;font-size:19px">Group {{ '%02d'|format(schedule.group_number or 1) }} — {{ schedule.schedule_label }} (Level {{ schedule.level }})</h3>
            <small style="color:rgba(255,255,255,.86);display:block;margin-top:3px">{% if chargily_cfg.show_visa_payment %}View tuition in DZD, US Dollar ($ USD), or Euro (€ EUR){% else %}Official tuition in Algerian Dinar (DZD){% endif %}</small>
          </div>

          <div style="text-align:right">
            {% if pr.has_discount %}
              <div style="margin-bottom:4px">
                <s id="sched-orig-price" style="color:#fda4af;font-size:15px;font-weight:750">
                  {{ pr.original_price_dzd }} DZD{% if pr.monthly_price_dzd %} ({{ pr.monthly_price_dzd }} DZD / Month){% endif %}
                </s>
              </div>
            {% endif %}
            <div style="display:flex;align-items:baseline;justify-content:flex-end;gap:8px;flex-wrap:wrap">
              <strong id="sched-main-price" style="font-size:27px;font-weight:900;color:#ffde00;line-height:1.1">{{ pr.price_dzd }} DZD</strong>
              {% if not pr.has_discount and pr.monthly_price_dzd %}
                <span id="sched-monthly-price" style="font-size:15px;font-weight:850;color:#86efac">({{ pr.monthly_price_dzd }} DZD / Month)</span>
              {% endif %}
            </div>
            {% if pr.session_price_dzd %}
              <div id="sched-sess-price" style="font-size:13.5px;font-weight:850;color:#fde047;margin-top:4px">
                🎯 Per Session Rate: <strong>{{ pr.session_price_dzd }} DZD / Session</strong>
              </div>
            {% endif %}
            {% if chargily_cfg.show_visa_payment %}
            <div style="font-size:12px;color:rgba(255,255,255,.92);margin-top:5px">
              🌍 Visa / Mastercard: <strong>${{ pr.price_usd }} USD</strong> &nbsp;·&nbsp; <strong>€{{ pr.price_eur }} EUR</strong>
            </div>
            <div style="display:flex;gap:6px;justify-content:flex-end;margin-top:8px">
              <button type="button" onclick="window.setSchedCurr('DZD')" style="padding:4px 11px;border-radius:8px;border:1px solid #ffde00;background:#ffde00;color:#28104f;font-size:11.5px;font-weight:900;cursor:pointer">DZD (د.ج)</button>
              <button type="button" onclick="window.setSchedCurr('USD')" style="padding:4px 11px;border-radius:8px;border:1px solid rgba(255,255,255,.35);background:rgba(255,255,255,.15);color:#fff;font-size:11.5px;font-weight:850;cursor:pointer">$ USD (Visa)</button>
              <button type="button" onclick="window.setSchedCurr('EUR')" style="padding:4px 11px;border-radius:8px;border:1px solid rgba(255,255,255,.35);background:rgba(255,255,255,.15);color:#fff;font-size:11.5px;font-weight:850;cursor:pointer">€ EUR (Visa)</button>
            </div>
            {% endif %}
          </div>
        </div>

        <style>
          .eli-pay-grid { display: grid; gap: 12px; margin-top: 10px; }
          .eli-pay-card {
            display: flex; align-items: flex-start; gap: 14px; padding: 16px 18px;
            border: 2px solid #e5d8f4; border-radius: 16px; background: #ffffff;
            cursor: pointer; transition: all 0.22s ease; position: relative;
          }
          .eli-pay-card:hover { border-color: #9b6dd7; transform: translateY(-2px); box-shadow: 0 10px 24px rgba(71,37,122,0.08); }
          .eli-pay-card:has(input:checked) {
            border-color: #47257A; background: linear-gradient(135deg, #faf6ff 0%, #fffdf4 100%);
            box-shadow: 0 12px 28px rgba(71,37,122,0.14);
          }
          .eli-pay-card input[type="radio"] { width: 20px; height: 20px; margin-top: 4px; accent-color: #47257A; flex-shrink: 0; }
          .eli-pay-icon {
            width: 46px; height: 46px; border-radius: 13px; display: grid; place-items: center;
            font-size: 22px; flex-shrink: 0; background: #f3ebfc; color: #47257A; border: 1px solid #dfd0f2;
          }
          .eli-pay-card:has(input:checked) .eli-pay-icon { background: #28104f; color: #ffde00; border-color: #ffde00; }
          .eli-pay-main { flex: 1; min-width: 0; }
          .eli-pay-top { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 4px; }
          .eli-pay-title { font-size: 16px; font-weight: 850; color: #28104f; }
          .eli-pay-price-pill {
            display: inline-flex; align-items: center; gap: 5px; padding: 5px 12px;
            border-radius: 999px; background: #28104f; color: #ffde00; font-size: 13px; font-weight: 900;
          }
          .eli-pay-desc { font-size: 13.2px; color: #5f5270; line-height: 1.55; margin: 0; }
          .eli-pay-guide-box {
            margin-top: 10px; padding: 11px 14px; border-radius: 12px;
            background: #ffffff; border: 1.5px dashed #cbb6e8; font-size: 12.8px; color: #28104f; line-height: 1.55;
            display: none;
          }
          .eli-pay-card:has(input:checked) .eli-pay-guide-box { display: block; animation: flashIn 0.22s ease-out; }
        </style>

        <fieldset style="border:2px solid #e8def5;border-radius:18px;padding:16px 18px;background:#fcfaff;margin-top:14px">
          <legend style="padding:0 10px;color:var(--purple);font-weight:900;font-size:15px">💳 Payment Method *</legend>

          <div class="eli-pay-grid">
            <!-- Option 1: Edahabia Card -->
            <label class="eli-pay-card">
              <input type="radio" name="payment_method" value="edahabia" required>
              <div class="eli-pay-icon">💳</div>
              <div class="eli-pay-main">
                <div class="eli-pay-top">
                  <span class="eli-pay-title">Edahabia Card (Algérie Poste)</span>
                  <span class="eli-pay-price-pill">{{ pr.price_dzd }} DZD</span>
                </div>
                <p class="eli-pay-desc">Pay online in DZD with your Algérie Poste Edahabia card.</p>
                <div class="eli-pay-guide-box">
                  ✓ Amount: <strong>{{ pr.price_dzd }} DZD</strong> — Instant online payment via Chargily Pay.
                </div>
              </div>
            </label>

            <!-- Option 2: CIB Bank Card -->
            <label class="eli-pay-card">
              <input type="radio" name="payment_method" value="cib" required>
              <div class="eli-pay-icon">🏦</div>
              <div class="eli-pay-main">
                <div class="eli-pay-top">
                  <span class="eli-pay-title">CIB Bank Card (Carte Interbancaire)</span>
                  <span class="eli-pay-price-pill">{{ pr.price_dzd }} DZD</span>
                </div>
                <p class="eli-pay-desc">Pay online in DZD with your Algerian CIB interbank card.</p>
                <div class="eli-pay-guide-box">
                  ✓ Amount: <strong>{{ pr.price_dzd }} DZD</strong> — Instant online payment via SATIM CIB / Chargily Pay.
                </div>
              </div>
            </label>

            {% if chargily_cfg.show_visa_payment %}
            <!-- Option 3: Visa / Mastercard (Controlled by Admin) -->
            <label class="eli-pay-card">
              <input type="radio" name="payment_method" value="visa" required>
              <div class="eli-pay-icon">🌍</div>
              <div class="eli-pay-main">
                <div class="eli-pay-top">
                  <span class="eli-pay-title">Visa / Mastercard</span>
                  <span class="eli-pay-price-pill">${{ pr.price_usd }} USD · €{{ pr.price_eur }} EUR</span>
                </div>
                <p class="eli-pay-desc">Pay online with an international Visa or Mastercard.</p>
                <div class="eli-pay-guide-box">
                  ✓ Amount: <strong>${{ pr.price_usd }} USD / €{{ pr.price_eur }} EUR</strong> ({{ pr.price_dzd }} DZD) — Instant confirmation.
                </div>
              </div>
            </label>
            {% endif %}

            <!-- Option 3: Pay in Person at ELI Institute -->
            <label class="eli-pay-card">
              <input type="radio" name="payment_method" value="in_person" required>
              <div class="eli-pay-icon">🏫</div>
              <div class="eli-pay-main">
                <div class="eli-pay-top">
                  <span class="eli-pay-title">Pay in Person at ELI Institute</span>
                  <span class="eli-pay-price-pill">{{ pr.price_dzd }} DZD</span>
                </div>
                <p class="eli-pay-desc">Reserve your seat now and pay cash at ELI reception.</p>
                <div class="eli-pay-guide-box">
                  ✓ Amount: <strong>{{ pr.price_dzd }} DZD</strong> — Pay directly at ELI Institute Biskra.
                </div>
              </div>
            </label>
          </div>
        </fieldset>
        <script>
          window.setSchedCurr = function(c) {
            const m = document.getElementById('sched-main-price');
            const o = document.getElementById('sched-orig-price');
            const mo = document.getElementById('sched-monthly-price');
            const sp = document.getElementById('sched-sess-price');
            if (c === 'USD') {
              if (m) m.textContent = '${{ pr.price_usd }} USD';
              if (o) o.textContent = '${{ pr.original_usd }} USD{% if pr.monthly_usd %} (${{ pr.monthly_usd }} USD / Month){% endif %}';
              if (mo) mo.textContent = '(${{ pr.monthly_usd }} USD / Month)';
              if (sp) sp.innerHTML = '🎯 Per Session Rate: <strong>${{ pr.session_usd }} USD / Session</strong>';
            } else if (c === 'EUR') {
              if (m) m.textContent = '€{{ pr.price_eur }} EUR';
              if (o) o.textContent = '€{{ pr.original_eur }} EUR{% if pr.monthly_eur %} (€{{ pr.monthly_eur }} EUR / Month){% endif %}';
              if (mo) mo.textContent = '(€{{ pr.monthly_eur }} EUR / Month)';
              if (sp) sp.innerHTML = '🎯 Per Session Rate: <strong>€{{ pr.session_eur }} EUR / Session</strong>';
            } else {
              if (m) m.textContent = '{{ pr.price_dzd }} DZD';
              if (o) o.textContent = '{{ pr.original_price_dzd }} DZD{% if pr.monthly_price_dzd %} ({{ pr.monthly_price_dzd }} DZD / Month){% endif %}';
              if (mo) mo.textContent = '({{ pr.monthly_price_dzd }} DZD / Month)';
              if (sp) sp.innerHTML = '🎯 Per Session Rate: <strong>{{ pr.session_price_dzd }} DZD / Session</strong>';
            }
          };
          document.querySelectorAll('input[name="payment_method"]').forEach(rad => {
            rad.addEventListener('change', () => {
              const submitBtn = document.getElementById('sched-submit-btn');
              if (rad.value === 'visa') {
                window.setSchedCurr('USD');
                if (submitBtn) submitBtn.innerHTML = 'Proceed to Visa / Card Checkout (${{ pr.price_usd }} USD / €{{ pr.price_eur }} EUR) →';
              } else if (rad.value === 'cib') {
                window.setSchedCurr('DZD');
                if (submitBtn) submitBtn.innerHTML = 'Proceed to CIB Card Checkout ({{ pr.price_dzd }} DZD) →';
              } else if (rad.value === 'edahabia') {
                window.setSchedCurr('DZD');
                if (submitBtn) submitBtn.innerHTML = 'Proceed to Edahabia Checkout ({{ pr.price_dzd }} DZD) →';
              } else {
                window.setSchedCurr('DZD');
                if (submitBtn) submitBtn.innerHTML = 'Confirm Seat & Pay at ELI Reception ({{ pr.price_dzd }} DZD) ✓';
              }
            });
          });
        </script>
        <button class="btn btn-yellow full" id="sched-submit-btn" style="margin-top:20px" type="submit">Submit Registration ({{ pr.price_dzd }} DZD) ✓</button>
      </form>
    </section>
    """, schedule=schedule, schedule_pricing=get_schedule_pricing_details(schedule), chargily_cfg=get_chargily_settings(), info=get_category_info(schedule["category"]), COURSE_TYPES=COURSE_TYPES, account=account, needs_account=needs_account, csrf_token_value=get_csrf_token())
    return page("Schedule Registration", content)


@app.route("/student/booking/<int:booking_id>", methods=["GET", "POST"])
def student_booking_detail(booking_id):
    """Dedicated Live / Scheduled Course Details Room for the student:
    - Shows Google Meet status & Join button (when Paid & link added by Admin)
    - Includes built-in direct Chat Box between Student and ELI Administration
    """
    student_id = session.get("student_account_id")
    if not student_id:
        return redirect(url_for("student_login", next=url_for("student_booking_detail", booking_id=booking_id)))
    with get_db() as conn:
        booking = conn.execute(
            """SELECT b.*, s.group_number, s.course_title, s.schedule_label, s.level, s.days, s.start_date, s.end_date,
                      s.start_time, s.end_time, s.category, s.course_type, s.schedule_kind,
                      s.meeting_url, s.classroom, s.teacher_name, a.contact_email
               FROM course_bookings b
               JOIN course_schedules s ON s.id = b.schedule_id
               LEFT JOIN student_accounts a ON a.id = b.student_account_id
               WHERE b.id = ? AND b.student_account_id = ?""",
            (booking_id, student_id),
        ).fetchone()
        if not booking:
            abort(404)

        if request.method == "POST":
            msg_text = (request.form.get("message_text") or "").strip()[:1500]
            if msg_text:
                now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                conn.execute(
                    """INSERT INTO student_messages
                       (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                       VALUES (?, 0, ?, 'student', ?, ?, 0, 1, ?)""",
                    (booking_id, student_id, booking["full_name"], msg_text, now_str),
                )
                conn.execute(
                    """INSERT INTO admin_notifications
                       (message, student_name, course_type, course_name, source_table, record_id, is_read, created_at)
                       VALUES (?, ?, ?, ?, 'booking', ?, 0, ?)""",
                    (
                        f"New message from {booking['full_name']} in '{booking['schedule_label']}': '{msg_text[:90]}'",
                        booking["full_name"],
                        booking["course_type"],
                        booking["schedule_label"],
                        booking_id,
                        now_str,
                    ),
                )
                conn.commit()
                flash("Message sent||Your message has been sent to ELI Administration.", "success")
            return redirect(url_for("student_booking_detail", booking_id=booking_id) + "#course-chat-box")

        conn.execute("UPDATE student_messages SET is_read_by_student=1 WHERE booking_id=?", (booking_id,))
        messages_list = [dict(r) for r in conn.execute(
            "SELECT * FROM student_messages WHERE booking_id=? ORDER BY id ASC",
            (booking_id,),
        ).fetchall()]
        conn.commit()

    b = dict(booking)
    is_paid = str(b.get("payment_status") or "").strip().lower() in {"approved", "paid"}
    is_live = str(b.get("course_type") or "").strip().lower() == "live"
    content = render_template_string("""
    <style>
      .eli-live-room-wrap {
        max-width: 1180px;
        margin: 10px auto 40px;
        display: grid;
        grid-template-columns: minmax(0, 1.05fr) minmax(340px, 0.95fr);
        gap: 24px;
        align-items: start;
      }
      .eli-meet-status-box {
        padding: 24px;
        border-radius: 22px;
        background: linear-gradient(135deg, #28104f, #47257A);
        color: #ffffff;
        border: 2px solid var(--yellow, #ffde00);
        box-shadow: 0 16px 38px rgba(40, 16, 79, 0.22);
        margin-bottom: 20px;
      }
      .eli-meet-status-box h2 {
        color: #ffffff !important;
        margin: 8px 0 8px;
        font-size: 24px;
      }
      .eli-meet-status-box p {
        color: rgba(255, 255, 255, 0.9) !important;
        margin: 0 0 16px;
        line-height: 1.6;
      }
      .eli-chat-card {
        display: flex;
        flex-direction: column;
        border-radius: 24px;
        background: #ffffff;
        border: 2px solid #e5d8f4;
        box-shadow: 0 14px 36px rgba(45, 18, 82, 0.08);
        overflow: hidden;
      }
      .eli-chat-header {
        padding: 18px 22px;
        background: linear-gradient(125deg, #3b1c66, #5d2d86);
        color: #ffffff;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
      }
      .eli-chat-header strong {
        font-size: 16px;
        color: #ffffff;
        display: block;
      }
      .eli-chat-header small {
        color: rgba(255, 255, 255, 0.84);
        font-size: 12px;
      }
      .eli-chat-messages {
        padding: 20px;
        max-height: 410px;
        min-height: 270px;
        overflow-y: auto;
        display: flex;
        flex-direction: column;
        gap: 12px;
        background: #faf7ff;
      }
      .eli-chat-bubble {
        max-width: 85%;
        padding: 12px 16px;
        border-radius: 18px;
        font-size: 14px;
        line-height: 1.55;
        position: relative;
      }
      .eli-chat-bubble.is-admin {
        align-self: flex-start;
        background: #ffffff;
        color: #28104f;
        border: 1px solid #e2d4f3;
        border-bottom-left-radius: 4px;
        box-shadow: 0 4px 12px rgba(45, 18, 82, 0.05);
      }
      .eli-chat-link {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 5px 11px;
        margin: 3px 0;
        border-radius: 9px;
        background: #f1e8fb;
        color: #47257A !important;
        border: 1px solid #d7c3f0;
        font-weight: 850;
        text-decoration: underline;
        word-break: break-all;
        transition: transform 0.16s ease, background 0.16s ease;
      }
      .is-student .eli-chat-link {
        background: #ffde00;
        color: #28104f !important;
        border-color: #ffde00;
        text-decoration: none;
      }
      .eli-chat-link:hover {
        transform: translateY(-1px);
        background: #ffde00;
        color: #28104f !important;
      }
      .eli-chat-studio-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 6px 13px;
        margin: 5px 4px 2px 0;
        border-radius: 999px;
        background: linear-gradient(135deg, #ffde00, #ffe85e);
        color: #28104f !important;
        border: 1.5px solid #28104f;
        font-size: 12px;
        font-weight: 900;
        text-decoration: none;
        box-shadow: 0 5px 14px rgba(40, 16, 79, 0.18);
        transition: transform 0.18s ease, filter 0.18s ease;
      }
      .eli-chat-studio-pill:hover {
        transform: translateY(-2px) scale(1.02);
        filter: brightness(1.05);
      }
      .eli-chat-bubble.is-student {
        align-self: flex-end;
        background: linear-gradient(135deg, #47257A, #6a3ab2);
        color: #ffffff;
        border-bottom-right-radius: 4px;
        box-shadow: 0 6px 16px rgba(71, 37, 122, 0.2);
      }
      .eli-chat-meta {
        display: flex;
        justify-content: space-between;
        gap: 10px;
        font-size: 11px;
        font-weight: 800;
        margin-bottom: 4px;
        opacity: 0.85;
      }
      .eli-chat-form {
        padding: 16px;
        background: #ffffff;
        border-top: 1px solid #eadff4;
        display: flex;
        gap: 10px;
        align-items: flex-end;
      }
      .eli-chat-form textarea {
        flex: 1;
        min-height: 52px;
        max-height: 120px;
        padding: 12px 14px;
        border-radius: 14px;
        border: 1.5px solid #dccbf0;
        font-size: 14px;
      }
      html[data-theme="dark"] .eli-chat-card {
        background: #331957 !important;
        border-color: #633c99 !important;
      }
      html[data-theme="dark"] .eli-chat-messages {
        background: #271242 !important;
      }
      html[data-theme="dark"] .eli-chat-bubble.is-admin {
        background: #3d2066 !important;
        color: #ffffff !important;
        border-color: #68409e !important;
      }
      html[data-theme="dark"] .eli-chat-form {
        background: #331957 !important;
        border-color: #5b358c !important;
      }
      @media (max-width: 880px) {
        .eli-live-room-wrap { grid-template-columns: 1fr; }
      }
    </style>

    <div style="max-width:1180px;margin:0 auto 14px">
      <a class="contact-link" href="{{ url_for('student_account') }}">← Back to My Student Account</a>
    </div>

    <div class="eli-live-room-wrap">
      <!-- Left Column: Live Google Meet & Schedule Details -->
      <div>
        <div class="eli-meet-status-box">
          <span class="pill" style="background:rgba(255,222,0,.2);color:#ffde00;border:1px solid rgba(255,222,0,.45)">
            {{ '🎥 LIVE GOOGLE MEET CLASSROOM' if is_live else '🏫 IN-CLASS SCHEDULE DETAILS' }}
          </span>
          <h2>Group {{ '%02d'|format(b.group_number or 1) }} — {{ b.schedule_label }}</h2>
          <p>{{ b.course_title or 'English Program' }} · Level {{ b.level }} · {{ '1-to-1 Individual' if b.schedule_kind == 'individual' else 'Group Class' }}</p>

          {% if is_paid %}
            {% if is_live %}
              {% if b.meeting_url %}
                <div style="padding:16px;border-radius:16px;background:rgba(34,197,94,.18);border:1px solid rgba(134,239,172,.5);margin-bottom:14px">
                  <strong style="display:block;color:#dcfce7;margin-bottom:6px">🔓 Google Meet Link Ready!</strong>
                  <span style="font-size:13.5px;color:#fff">Click below to join your live session at class time ({{ b.days }} · {{ b.start_time }}).</span>
                </div>
                <a class="btn btn-yellow full" href="{{ b.meeting_url }}" target="_blank" rel="noopener noreferrer">🎥 Join Live Class on Google Meet ↗</a>
              {% else %}
                <div style="padding:16px;border-radius:16px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.25)">
                  <strong style="display:block;color:#ffde00;margin-bottom:6px">✓ Payment Confirmed · Live via Google Meet</strong>
                  <span style="font-size:13.5px;color:rgba(255,255,255,.92)">Your class is held via <strong>Google Meet</strong>. Your teacher / administrator will post the Google Meet link right here (and send it to your email <strong>{{ b.email or b.contact_email or '' }}</strong>) before the session begins. You can also message us in the chat box!</span>
                </div>
              {% endif %}
            {% else %}
              <div style="padding:16px;border-radius:16px;background:rgba(34,197,94,.18);border:1px solid rgba(134,239,172,.5)">
                <strong style="display:block;color:#dcfce7;margin-bottom:4px">🔓 Enrollment Active &amp; Paid</strong>
                <span style="font-size:13.5px;color:#fff">Classroom: {{ b.classroom or 'ELI Campus Biskra' }} · Teacher: {{ b.teacher_name or 'ELI Instructor' }}</span>
              </div>
            {% endif %}
          {% else %}
            <div style="padding:16px;border-radius:16px;background:rgba(242,11,89,.22);border:1px solid rgba(255,180,198,.45)">
              <strong style="display:block;color:#ffd9e4;margin-bottom:6px">🔒 Awaiting Payment Confirmation</strong>
              <span style="font-size:13.5px;color:#fff">Once ELI Administration confirms your payment, your Google Meet link and full course access will unlock automatically here and be sent to your email. Have a question? Message us in the chat box!</span>
            </div>
          {% endif %}
        </div>

        <section class="card" style="margin-top:0">
          <h3 style="margin-top:0;color:var(--purple)">Class Schedule Details</h3>
          <div class="student-profile-grid" style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px">
            <div class="student-detail" style="padding:12px 14px;border:1px solid #ece3f6;border-radius:14px">
              <small style="display:block;font-size:10.5px;color:var(--muted);font-weight:800;text-transform:uppercase">Days</small>
              <strong>{{ b.days or 'TBD' }}</strong>
            </div>
            <div class="student-detail" style="padding:12px 14px;border:1px solid #ece3f6;border-radius:14px">
              <small style="display:block;font-size:10.5px;color:var(--muted);font-weight:800;text-transform:uppercase">Class Time</small>
              <strong>{{ b.start_time or 'TBD' }}{% if b.end_time %} – {{ b.end_time }}{% endif %}</strong>
            </div>
            <div class="student-detail" style="padding:12px 14px;border:1px solid #ece3f6;border-radius:14px">
              <small style="display:block;font-size:10.5px;color:var(--muted);font-weight:800;text-transform:uppercase">Start Date</small>
              <strong>{{ b.start_date or 'Upcoming' }}{% if b.end_date %} → {{ b.end_date }}{% endif %}</strong>
            </div>
            <div class="student-detail" style="padding:12px 14px;border:1px solid #ece3f6;border-radius:14px">
              <small style="display:block;font-size:10.5px;color:var(--muted);font-weight:800;text-transform:uppercase">Instructor</small>
              <strong>{{ b.teacher_name or 'ELI Instructor' }}</strong>
            </div>
            <div class="student-detail" style="padding:12px 14px;border:1px solid #ece3f6;border-radius:14px">
              <small style="display:block;font-size:10.5px;color:var(--muted);font-weight:800;text-transform:uppercase">Notification Email</small>
              <strong>{{ b.email or b.contact_email or 'Not set' }}</strong>
            </div>
            <div class="student-detail" style="padding:12px 14px;border:1px solid #ece3f6;border-radius:14px">
              <small style="display:block;font-size:10.5px;color:var(--muted);font-weight:800;text-transform:uppercase">Payment Status</small>
              <strong style="color:{{ '#176b3a' if is_paid else '#a20a3b' }}">{{ 'Paid (Unlocked)' if is_paid else 'Pending Payment' }}</strong>
            </div>
          </div>
        </section>
      </div>

      <!-- Right Column: Direct Chat Box with ELI Administration -->
      <section class="eli-chat-card" id="course-chat-box" aria-label="Direct chat with ELI Administration">
        <div class="eli-chat-header">
          <div>
            <strong>💬 Direct Chat with ELI Administration</strong>
            <small>Ask about your Google Meet link, class times, or course materials</small>
          </div>
          <span class="pill" style="background:#22c55e;color:#fff;font-size:11px">● Online Support</span>
        </div>

        <div class="eli-chat-messages" id="eli-chat-scroll">
          {% for msg in messages_list %}
            <div class="eli-chat-bubble {{ 'is-admin' if msg.sender_role == 'admin' else 'is-student' }}">
              <div class="eli-chat-meta">
                <span>{{ '🛡️ ELI Admin' if msg.sender_role == 'admin' else '👤 You' }}</span>
                <span>{{ msg.created_at[5:16] }}</span>
              </div>
              <div class="eli-chat-text" style="white-space:pre-line;overflow-wrap:anywhere">{{ msg.message_text | eli_chat_format(b.id) }}</div>
            </div>
          {% endfor %}
        </div>

        <form method="post" class="eli-chat-form">
          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
          <textarea name="message_text" rows="2" required maxlength="1500" placeholder="Write a message to ELI Administration..."></textarea>
          <button type="submit" class="btn btn-yellow" style="min-height:52px;padding:0 20px;border-radius:14px">Send ➤</button>
        </form>
      </section>
    </div>
    <script>
      (() => {
        const box = document.getElementById('eli-chat-scroll');
        if (box) box.scrollTop = box.scrollHeight;
      })();
    </script>
    """, b=b, is_paid=is_paid, is_live=is_live, messages_list=messages_list, csrf_token_value=get_csrf_token())
    return page(f"{b['schedule_label']} · Course Details & Chat", content)




@app.route("/online-register/<int:course_id>", methods=["GET", "POST"])
def online_course_register(course_id):
    """
    Register a student for an Online Course.
    Collects Full name, Phone number, Email address, Username, Password, and payment method,
    automatically creates the student's account if not logged in, and saves all details in the Admin Dashboard.
    """
    student_id = session.get("student_account_id")
    with get_db() as conn:
        row = conn.execute("SELECT * FROM managed_courses WHERE id=? AND active=1 AND deleted=0 AND course_type='online'", (course_id,)).fetchone()
        account_row = conn.execute("SELECT * FROM student_accounts WHERE id=?", (student_id,)).fetchone() if student_id else None
        existing = conn.execute("SELECT * FROM online_course_registrations WHERE student_account_id=? AND course_id=?", (student_id, course_id)).fetchone() if student_id else None
    if not row:
        abort(404)
    course = dict(row)
    account = dict(account_row) if account_row else None
    if existing:
        flash(
            f"Already Registered in This Course!||Your account is already registered in '{course['title']}'. You can view its status below or register for any other course!",
            "error",
        )
        return redirect(url_for("managed_course_detail", course_id=course_id))
    student_level = (session.get("placement_level") or session.get("result_level") or session.get("level") or "").strip().upper()
    req_lvl = (course.get("required_level") or "A0").strip().upper()
    if student_level and student_level in CEFR_LEVELS and req_lvl in CEFR_LEVELS:
        if CEFR_LEVELS.index(student_level) < CEFR_LEVELS.index(req_lvl):
            req_disp = format_level_label(req_lvl, course.get("category"))
            cur_disp = format_level_label(student_level, course.get("category"))
            flash(
                f"Placement Level Requirement ({req_disp})||This course requires a minimum level of {req_disp} (your current level is {cur_disp}). Take the Placement Test or reach {req_disp} before registering.",
                "level_warning",
            )
            return redirect(url_for("managed_course_detail", course_id=course_id))
    level = session.get("placement_level") or course.get("required_level") or "A0"

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        contact_email = request.form.get("contact_email", "").strip()[:160]
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        date_of_birth = request.form.get("date_of_birth", "").strip()[:20]
        address = request.form.get("address", "").strip()[:300]
        payment_method = request.form.get("payment_method", "")
        ok_em, em_err = validate_real_email_address(contact_email, required=(not account))

        if payment_method not in {"in_person", "edahabia", "cib", "visa"}:
            flash("Please choose a payment method.", "error")
        elif not ok_em:
            flash(em_err, "error")
        elif not account and (not full_name or not phone or not username or len(password) < 6):
            flash("Please complete your full name, phone number, username, and password (at least 6 characters).", "error")
        elif not account and password != confirm_password:
            flash("Password and Confirm Password do not match. Please enter the same password twice.", "error")
        else:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            final_email = contact_email or (account.get("contact_email") if account else "") or ""
            with get_db() as conn:
                ok_acct, acct_err, matched_acct = resolve_or_validate_student_account(
                    conn,
                    full_name=full_name,
                    phone=phone,
                    email=final_email,
                    username=username,
                    password=password,
                    needs_account=True,
                    logged_in_account=account,
                )
                if not ok_acct:
                    flash(acct_err, "error")
                    return redirect(url_for("online_course_register", course_id=course_id))

                active_acct = matched_acct or account
                student_id = active_acct["id"] if active_acct else None

                already_in, dup_course_msg = check_already_enrolled_in_course(
                    conn,
                    student_account_id=student_id,
                    full_name=full_name,
                    phone=phone,
                    email=final_email,
                    online_course_id=course_id,
                )
                if already_in:
                    if student_id:
                        session["student_account_id"] = student_id
                    flash(dup_course_msg, "error")
                    return redirect(url_for("managed_course_detail", course_id=course_id))

                if not active_acct:
                    was_existing_account = False
                    cursor = conn.execute(
                        """INSERT INTO student_accounts
                           (full_name, email, username, contact_email, password_hash, phone, date_of_birth, address, category, created_at, email_verified)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
                        (
                            full_name[:120],
                            username[:160],
                            username[:120],
                            final_email[:160],
                            generate_password_hash(password),
                            phone[:40],
                            date_of_birth,
                            address,
                            course["category"],
                            now,
                        ),
                    )
                    student_id = cursor.lastrowid
                    session["student_account_id"] = student_id
                else:
                    was_existing_account = True
                    account = active_acct
                    session["student_account_id"] = student_id
                    if full_name and phone:
                        conn.execute(
                            "UPDATE student_accounts SET full_name=?, phone=?, contact_email=COALESCE(NULLIF(?,''), contact_email), date_of_birth=COALESCE(NULLIF(?,''), date_of_birth), address=COALESCE(NULLIF(?,''), address) WHERE id=?",
                            (full_name[:120], phone[:40], final_email, date_of_birth, address, student_id),
                        )

                active_sess_name = ""
                reg_cursor = conn.execute(
                    """INSERT OR IGNORE INTO online_course_registrations
                       (student_account_id, course_id, category, level, created_at, status, payment_method, payment_status, contact_email, session_name)
                       VALUES (?, ?, ?, ?, ?, 'pending_payment', ?, 'pending', ?, ?)""",
                    (student_id, course_id, course["category"], level, now, payment_method, final_email[:160], active_sess_name),
                )
                reg_id = reg_cursor.lastrowid or 0
                reg_student_name = full_name[:120] if full_name else (account["full_name"] if account else "A student")
                tpl_online = render_notification_template(
                    "online_registration",
                    {
                        "student_name": reg_student_name,
                        "course_name": course["title"],
                        "level": level,
                    },
                )
                if reg_id and tpl_online["send_chat"] and tpl_online["chat_message"]:
                    conn.execute(
                        """INSERT INTO student_messages
                           (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                           VALUES (0, ?, ?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                        (
                            reg_id,
                            student_id,
                            tpl_online["chat_message"],
                            now,
                        ),
                    )
                oc_pr = get_online_course_pricing_details(course)
                pm_details_map = {
                    "edahabia": f"Edahabia Card ({oc_pr['price_dzd']} DZD — Online Card Checkout)",
                    "cib": f"CIB Bank Card ({oc_pr['price_dzd']} DZD — Online Card Checkout)",
                    "visa": f"Visa / Mastercard (${oc_pr['price_usd']} USD / €{oc_pr['price_eur']} EUR — International Card)",
                    "in_person": f"Pay in Person at ELI Institute ({oc_pr['price_dzd']} DZD — Cash at Reception)",
                }
                pm_detail_str = pm_details_map.get(payment_method, payment_method)
                conn.execute(
                    """INSERT INTO admin_notifications
                       (message, student_name, course_type, course_name, source_table, record_id, is_read, created_at)
                       VALUES (?, ?, 'online', ?, 'online_reg', ?, 0, ?)""",
                    (
                        f"New registration: {reg_student_name} ({final_email or phone[:40]}) registered for {course['title']} (Online Course) · Payment Method: {pm_detail_str} · Status: Awaiting Payment.",
                        reg_student_name,
                        course["title"],
                        reg_id,
                        now,
                    ),
                )
                if session.get("last_result_id"):
                    conn.execute(
                        "UPDATE results SET full_name=?, phone=?, student_account_id=? WHERE id=?",
                        (reg_student_name, phone[:40] if phone else (account["phone"] if account else ""), student_id, session["last_result_id"]),
                    )
                conn.commit()

            if final_email and "@" in final_email and tpl_online["send_email"]:
                send_eli_email(
                    to_email=final_email,
                    subject=tpl_online["email_subject"],
                    html_body=tpl_online["email_html"],
                    plain_body=tpl_online["email_plain"],
                )
            for c_ev in get_matching_custom_event_campaigns(
                "online_registration",
                {
                    "student_name": reg_student_name,
                    "course_name": course["title"],
                    "category": course["category"],
                    "level": level,
                    "format": "online",
                    "group_name": "Self-Paced Online",
                },
            ):
                if final_email and "@" in final_email:
                    send_eli_email(to_email=final_email, subject=c_ev["email_subject"], html_body=c_ev["email_html"], plain_body=c_ev["email_plain"])

            first_name = (reg_student_name or "Student").strip().split()[0]
            if reg_id:
                session["recent_reg_token"] = f"online_reg:{reg_id}"
            if not was_existing_account:
                session["student_welcome_new"] = True
            ch_cfg = get_chargily_settings()
            if reg_id and payment_method in {"edahabia", "cib", "visa"} and ch_cfg.get("enabled") and (ch_cfg.get("secret_key") or "").strip():
                return redirect(url_for("chargily_start_checkout", source_table="online_reg", record_id=reg_id))

            if not was_existing_account:
                flash(f"Welcome to ELI Institute, {first_name}!||Your new account is ready and your online course registration was submitted.", "register")
            else:
                flash(f"Congratulations, {first_name}!||Your online course registration has been submitted successfully.", "success")
            if reg_id:
                return redirect(url_for("registration_success_page", source_table="online_reg", record_id=reg_id))
            return redirect(url_for("managed_course_detail", course_id=course_id))

    content = render_template_string("""
    <style>.payment-choice{display:flex;gap:13px;align-items:flex-start;padding:17px;border:1px solid #e6dcef;border-radius:15px;margin:12px 0;cursor:pointer;background:#fff}.payment-choice:has(input:checked){border-color:#70419a;background:#faf6ff;box-shadow:0 0 0 2px #70419a18}.payment-choice input{margin-top:4px;accent-color:#5d2d86}.payment-choice strong{display:block;color:#48236b;margin-bottom:4px}.payment-note{padding:14px;border-radius:13px;background:#f7f2fc;color:#59436e;font-size:14px;line-height:1.6}</style>
    <section class="hero page-intro"><div class="kicker">Online Course Registration</div><h1>{{ course.title }}</h1><p>{{ CATEGORIES[course.category].name }} · Level {{ level|level_label(category) }}</p><p>{{ course.description }}</p></section>
    <section class="card" style="max-width:820px;margin:24px auto">
      <h2>Student Account &amp; Online Course Registration</h2>
      <p class="muted">Complete your information, email address, and login credentials below.</p>
      <form method="post"><input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
        <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
          <div class="field">
            <label for="full_name">Full name *</label>
            <input id="full_name" name="full_name" type="text" maxlength="120" required value="{{ account.full_name if account else '' }}" placeholder="Enter your full name">
          </div>
          <div class="field">
            <label for="phone">Phone number *</label>
            <input id="phone" name="phone" type="tel" maxlength="40" required value="{{ account.phone if account else '' }}" placeholder="e.g. 06 59 72 08 21">
          </div>
        </div>
        <div class="field">
          <label for="contact_email">Email address *</label>
          <input id="contact_email" name="contact_email" type="email" maxlength="160" required value="{{ account.contact_email if account and account.contact_email else '' }}" placeholder="yourname@gmail.com">
          <small class="muted">Please enter a valid existing email address — we send your course unlock confirmation and updates here.</small>
        </div>
        {% if account %}
          <div class="field">
            <label>Username</label>
            <input type="text" value="{{ account.username or account.email }}" readonly>
            <small class="muted">Signed in to your ELI student account.</small>
          </div>
        {% else %}
          <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
            <div class="field">
              <label for="username">Username *</label>
              <input id="username" name="username" type="text" maxlength="120" required autocomplete="username" placeholder="Choose your username">
            </div>
            <div class="field">
              <label for="password">Password *</label>
              <input id="password" name="password" type="password" minlength="6" maxlength="128" required autocomplete="new-password" placeholder="Min 6 characters">
            </div>
            <div class="field">
              <label for="confirm_password">Confirm Password *</label>
              <input id="confirm_password" name="confirm_password" type="password" minlength="6" maxlength="128" required autocomplete="new-password" placeholder="Re-enter password">
            </div>
          </div>
        {% endif %}
        <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
          <div class="field">
            <label for="date_of_birth">Date of birth</label>
            <input id="date_of_birth" name="date_of_birth" type="date" value="{{ account.date_of_birth if account else '' }}">
          </div>
          <div class="field">
            <label for="address">Address</label>
            <input id="address" name="address" type="text" maxlength="300" value="{{ account.address if account else '' }}" placeholder="Your city / address">
          </div>
        </div>
        {% set pr = course_pricing %}
        <div style="margin:20px 0 14px;padding:18px 22px;border-radius:18px;background:linear-gradient(135deg,#28104f 0%,#47257A 100%);color:#fff;border:2px solid #ffde00;display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;box-shadow:0 12px 28px rgba(40,16,79,.16)">
          <div>
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:6px">
              <span class="pill" style="background:rgba(255,222,0,.2);color:#ffde00;font-size:11px;font-weight:900">💻 ONLINE COURSE</span>
              {% if pr.hours_text %}<span class="pill" style="background:rgba(255,255,255,.16);color:#fff;font-size:11px">⏱ {{ pr.hours_text }}</span>{% endif %}
              {% if pr.has_discount %}<span class="pill" style="background:#f20b59;color:#fff;font-size:11px;font-weight:900">🔥 -{{ pr.discount_pct }}% OFF</span>{% endif %}
              {% if pr.note %}<span class="pill" style="background:#dcfce7;color:#166534;font-size:11px;font-weight:900">✨ {{ pr.note }}</span>{% endif %}
            </div>
            <strong style="display:block;font-size:18px;color:#fff">{{ course.title }} (Level {{ level|level_label(category) }})</strong>
            <small style="color:rgba(255,255,255,.85)">{% if chargily_cfg.show_visa_payment %}Switch currency on the right to view in DZD, USD ($), or EUR (€){% else %}Official tuition in Algerian Dinar (DZD){% endif %}</small>
          </div>
          <div style="text-align:right">
            {% if pr.has_discount %}
              <div style="margin-bottom:3px">
                <s id="ocr-orig-price" style="color:#fda4af;font-size:14.5px;font-weight:750">
                  {{ pr.original_price_dzd }} DZD{% if pr.monthly_price_dzd %} ({{ pr.monthly_price_dzd }} DZD / Month){% endif %}
                </s>
              </div>
            {% endif %}
            <div>
              <strong id="ocr-main-price" style="font-size:26px;font-weight:900;color:#ffde00">{{ pr.price_dzd }} DZD</strong>
              {% if not pr.has_discount and pr.monthly_price_dzd %}
                <span id="ocr-monthly-price" style="font-size:13.5px;color:#dcfce7;font-weight:800;margin-left:6px">({{ pr.monthly_price_dzd }} DZD / Month)</span>
              {% endif %}
            </div>
            {% if pr.session_price_dzd %}
              <div id="ocr-sess-price" style="font-size:13px;color:#fde047;font-weight:800;margin-top:2px">🎯 Per Session: {{ pr.session_price_dzd }} DZD / Session</div>
            {% endif %}
            {% if chargily_cfg.show_visa_payment %}
            <div style="font-size:12px;color:rgba(255,255,255,.9);margin-top:3px">🌍 Visa / Mastercard: <strong>${{ pr.price_usd }} USD</strong> · <strong>€{{ pr.price_eur }} EUR</strong></div>
            <div style="display:flex;gap:6px;justify-content:flex-end;margin-top:8px">
              <button type="button" onclick="window.setOcrCurr('DZD')" style="padding:4px 10px;border-radius:8px;border:1px solid #ffde00;background:#ffde00;color:#28104f;font-size:11.5px;font-weight:900;cursor:pointer">DZD</button>
              <button type="button" onclick="window.setOcrCurr('USD')" style="padding:4px 10px;border-radius:8px;border:1px solid rgba(255,255,255,.35);background:rgba(255,255,255,.15);color:#fff;font-size:11.5px;font-weight:850;cursor:pointer">$ USD</button>
              <button type="button" onclick="window.setOcrCurr('EUR')" style="padding:4px 10px;border-radius:8px;border:1px solid rgba(255,255,255,.35);background:rgba(255,255,255,.15);color:#fff;font-size:11.5px;font-weight:850;cursor:pointer">€ EUR</button>
            </div>
            {% endif %}
          </div>
        </div>
        <script>
          window.setOcrCurr = function(c) {
            const m = document.getElementById('ocr-main-price');
            const o = document.getElementById('ocr-orig-price');
            const mo = document.getElementById('ocr-monthly-price');
            const sp = document.getElementById('ocr-sess-price');
            if (c === 'USD') {
              if (m) m.textContent = '${{ pr.price_usd }} USD';
              if (o) o.textContent = '${{ pr.original_usd }} USD{% if pr.monthly_usd %} (${{ pr.monthly_usd }} USD / Month){% endif %}';
              if (mo) mo.textContent = '(${{ pr.monthly_usd }} USD / Month)';
              if (sp) sp.textContent = '🎯 Per Session: ${{ pr.session_usd }} USD / Session';
            } else if (c === 'EUR') {
              if (m) m.textContent = '€{{ pr.price_eur }} EUR';
              if (o) o.textContent = '€{{ pr.original_eur }} EUR{% if pr.monthly_eur %} (€{{ pr.monthly_eur }} EUR / Month){% endif %}';
              if (mo) mo.textContent = '(€{{ pr.monthly_eur }} EUR / Month)';
              if (sp) sp.textContent = '🎯 Per Session: €{{ pr.session_eur }} EUR / Session';
            } else {
              if (m) m.textContent = '{{ pr.price_dzd }} DZD';
              if (o) o.textContent = '{{ pr.original_price_dzd }} DZD{% if pr.monthly_price_dzd %} ({{ pr.monthly_price_dzd }} DZD / Month){% endif %}';
              if (mo) mo.textContent = '({{ pr.monthly_price_dzd }} DZD / Month)';
              if (sp) sp.textContent = '🎯 Per Session: {{ pr.session_price_dzd }} DZD / Session';
            }
          };
        </script>
        <style>
          .eli-ocr-pay-grid { display: grid; gap: 12px; margin: 12px 0 14px; }
          .eli-ocr-pay-card {
            display: flex; align-items: flex-start; gap: 14px; padding: 16px 18px;
            border: 2px solid #e5d8f4; border-radius: 16px; background: #ffffff;
            cursor: pointer; transition: all 0.22s ease;
          }
          .eli-ocr-pay-card:hover { border-color: #9b6dd7; transform: translateY(-2px); box-shadow: 0 10px 24px rgba(71,37,122,0.08); }
          .eli-ocr-pay-card:has(input:checked) {
            border-color: #47257A; background: linear-gradient(135deg, #faf6ff 0%, #fffdf4 100%);
            box-shadow: 0 12px 28px rgba(71,37,122,0.14);
          }
          .eli-ocr-pay-card input[type="radio"] { width: 20px; height: 20px; margin-top: 4px; accent-color: #47257A; flex-shrink: 0; }
          .eli-ocr-pay-icon {
            width: 46px; height: 46px; border-radius: 13px; display: grid; place-items: center;
            font-size: 22px; flex-shrink: 0; background: #f3ebfc; color: #47257A; border: 1px solid #dfd0f2;
          }
          .eli-ocr-pay-card:has(input:checked) .eli-ocr-pay-icon { background: #28104f; color: #ffde00; border-color: #ffde00; }
          .eli-ocr-pay-main { flex: 1; min-width: 0; }
          .eli-ocr-pay-top { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 4px; }
          .eli-ocr-pay-title { font-size: 16px; font-weight: 850; color: #28104f; }
          .eli-ocr-pay-pill {
            display: inline-flex; align-items: center; gap: 5px; padding: 5px 12px;
            border-radius: 999px; background: #28104f; color: #ffde00; font-size: 13px; font-weight: 900;
          }
          .eli-ocr-pay-desc { font-size: 13.2px; color: #5f5270; line-height: 1.55; margin: 0; }
          .eli-ocr-pay-guide {
            margin-top: 10px; padding: 11px 14px; border-radius: 12px;
            background: #ffffff; border: 1.5px dashed #cbb6e8; font-size: 12.8px; color: #28104f; line-height: 1.55;
            display: none;
          }
          .eli-ocr-pay-card:has(input:checked) .eli-ocr-pay-guide { display: block; animation: flashIn 0.22s ease-out; }
        </style>

        <h3 style="margin:18px 0 8px;color:var(--purple)">💳 Payment Method *</h3>

        <div class="eli-ocr-pay-grid">
          <label class="eli-ocr-pay-card">
            <input type="radio" name="payment_method" value="edahabia" required>
            <div class="eli-ocr-pay-icon">💳</div>
            <div class="eli-ocr-pay-main">
              <div class="eli-ocr-pay-top">
                <span class="eli-ocr-pay-title">Edahabia Card (Algérie Poste)</span>
                <span class="eli-ocr-pay-pill">{{ pr.price_dzd }} DZD</span>
              </div>
              <p class="eli-ocr-pay-desc">Pay online in DZD with your Algérie Poste Edahabia card.</p>
              <div class="eli-ocr-pay-guide">
                ✓ Amount: <strong>{{ pr.price_dzd }} DZD</strong> — Unlocks your course immediately via Chargily Pay.
              </div>
            </div>
          </label>

          <label class="eli-ocr-pay-card">
            <input type="radio" name="payment_method" value="cib" required>
            <div class="eli-ocr-pay-icon">🏦</div>
            <div class="eli-ocr-pay-main">
              <div class="eli-ocr-pay-top">
                <span class="eli-ocr-pay-title">CIB Bank Card (Carte Interbancaire)</span>
                <span class="eli-ocr-pay-pill">{{ pr.price_dzd }} DZD</span>
              </div>
              <p class="eli-ocr-pay-desc">Pay online in DZD with your Algerian CIB interbank card.</p>
              <div class="eli-ocr-pay-guide">
                ✓ Amount: <strong>{{ pr.price_dzd }} DZD</strong> — Unlocks your course immediately via SATIM CIB / Chargily Pay.
              </div>
            </div>
          </label>

          {% if chargily_cfg.show_visa_payment %}
          <label class="eli-ocr-pay-card">
            <input type="radio" name="payment_method" value="visa" required>
            <div class="eli-ocr-pay-icon">🌍</div>
            <div class="eli-ocr-pay-main">
              <div class="eli-ocr-pay-top">
                <span class="eli-ocr-pay-title">Visa / Mastercard</span>
                <span class="eli-ocr-pay-pill">${{ pr.price_usd }} USD · €{{ pr.price_eur }} EUR</span>
              </div>
              <p class="eli-ocr-pay-desc">Pay online with an international Visa or Mastercard.</p>
              <div class="eli-ocr-pay-guide">
                ✓ Amount: <strong>${{ pr.price_usd }} USD / €{{ pr.price_eur }} EUR</strong> ({{ pr.price_dzd }} DZD) — Instant course unlock.
              </div>
            </div>
          </label>
          {% endif %}

          <label class="eli-ocr-pay-card">
            <input type="radio" name="payment_method" value="in_person" required>
            <div class="eli-ocr-pay-icon">🏫</div>
            <div class="eli-ocr-pay-main">
              <div class="eli-ocr-pay-top">
                <span class="eli-ocr-pay-title">Pay in Person at ELI Institute</span>
                <span class="eli-ocr-pay-pill">{{ pr.price_dzd }} DZD</span>
              </div>
              <p class="eli-ocr-pay-desc">Register now and pay cash at ELI reception.</p>
              <div class="eli-ocr-pay-guide">
                ✓ Amount: <strong>{{ pr.price_dzd }} DZD</strong> — Course unlocks once paid at reception.
              </div>
            </div>
          </label>
        </div>

        <script>
          document.querySelectorAll('input[name="payment_method"]').forEach(rad => {
            rad.addEventListener('change', () => {
              const btn = document.getElementById('ocr-submit-btn');
              if (rad.value === 'visa') {
                window.setOcrCurr('USD');
                if (btn) btn.innerHTML = 'Pay with Visa / Card (${{ pr.price_usd }} USD / €{{ pr.price_eur }} EUR) →';
              } else if (rad.value === 'cib') {
                window.setOcrCurr('DZD');
                if (btn) btn.innerHTML = 'Pay with CIB Bank Card ({{ pr.price_dzd }} DZD) →';
              } else if (rad.value === 'edahabia') {
                window.setOcrCurr('DZD');
                if (btn) btn.innerHTML = 'Pay with Edahabia Card ({{ pr.price_dzd }} DZD) →';
              } else {
                window.setOcrCurr('DZD');
                if (btn) btn.innerHTML = 'Register & Pay at Reception ({{ pr.price_dzd }} DZD) →';
              }
            });
          });
        </script>
        <button class="btn btn-yellow full" id="ocr-submit-btn" style="margin-top:18px" type="submit">Create Account &amp; Submit Registration ({{ pr.price_dzd }} DZD) →</button>
      </form>
    </section>
    """, course=course, level=level, account=account, course_pricing=get_online_course_pricing_details(course), CATEGORIES=get_all_categories(), csrf_token_value=get_csrf_token())
    return page("Online Course Registration", content)


@app.route("/student/signup", methods=["GET", "POST"])
def student_signup():
    """Unified registration flow: accounts are created automatically during Online or Live course registration."""
    if session.get("student_account_id"):
        return redirect(url_for("student_account"))
    next_url = request.args.get("next") or request.form.get("next") or ""
    if next_url and next_url.startswith("/") and not next_url.startswith("//"):
        if next_url.startswith(("/student/account", "/student/profile", "/course/")):
            return redirect(url_for("student_login", next=next_url))
        return redirect(next_url)
    return redirect(url_for("courses"))


@app.route("/student/login", methods=["GET", "POST"])
def student_login():
    next_url=request.args.get("next") or request.form.get("next") or url_for("home")
    if not next_url.startswith("/") or next_url.startswith("//"):
        next_url=url_for("student_account")
    if request.method=="POST":
        identifier=(request.form.get("username") or request.form.get("email") or "").strip()
        password=request.form.get("password","")
        remember_me=request.form.get("remember_me") == "1"

        # Unified Login: If username is "admin", authenticate as ELI Administrator in the same website!
        if identifier.lower() == "admin":
            remote_addr = request.remote_addr or "unknown"
            if login_is_rate_limited(remote_addr):
                flash("Too many failed attempts. Please wait 15 minutes before trying again.", "error")
                return redirect(url_for("student_login", next=next_url))
            with get_db() as conn:
                admin_acct = conn.execute(
                    "SELECT password_hash, session_version FROM admin_account WHERE id = 1"
                ).fetchone()
                if not admin_acct and len(password) >= 6:
                    # First-time setup fallback if no admin password row was initialized yet
                    ver = secrets.token_urlsafe(32)
                    conn.execute(
                        "INSERT INTO admin_account (id, password_hash, session_version, updated_at) VALUES (1, ?, ?, ?)",
                        (generate_password_hash(password), ver, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
                    )
                    conn.commit()
                    admin_acct = conn.execute(
                        "SELECT password_hash, session_version FROM admin_account WHERE id = 1"
                    ).fetchone()
                if admin_acct and len(password) <= 256 and check_password_hash(admin_acct["password_hash"], password):
                    conn.execute("DELETE FROM admin_login_attempts WHERE remote_addr = ?", (remote_addr,))
                    conn.commit()
                    session.clear()
                    session.permanent = True
                    session["admin_logged_in"] = True
                    session["admin_session_version"] = admin_acct["session_version"]
                    flash("Welcome back, Admin!||All Admin Dashboard tools and controls are now unlocked on the website.", "welcome")
                    return redirect(url_for("admin"))
            record_failed_login(remote_addr)
            flash("Incorrect Password!||The password you entered for the Admin account is incorrect. Please check your password and try again.", "error")
            return redirect(url_for("student_login", next=next_url))

        with get_db() as conn:
            t_acct = conn.execute(
                "SELECT * FROM teacher_accounts WHERE active=1 AND (LOWER(TRIM(username))=LOWER(?) OR (TRIM(email)!='' AND LOWER(TRIM(email))=LOWER(?)))",
                (identifier, identifier),
            ).fetchone()
            account = conn.execute(
                "SELECT * FROM student_accounts WHERE LOWER(TRIM(username))=LOWER(?) OR LOWER(TRIM(email))=LOWER(?) OR (TRIM(contact_email)!='' AND LOWER(TRIM(contact_email))=LOWER(?))",
                (identifier, identifier, identifier),
            ).fetchone()

        if t_acct:
            if check_password_hash(t_acct["password_hash"], password):
                session.pop("student_account_id", None)
                session["teacher_account_id"] = t_acct["id"]
                flash(f"Welcome back, {t_acct['full_name']}!||You are now signed in to the ELI Teacher Workspace.", "welcome")
                return redirect(url_for("teacher_portal"))
            else:
                flash(f"Incorrect Password!||The password you entered for teacher account '@{identifier}' is incorrect. Please try again.", "error")
                return redirect(url_for("student_login", next=next_url))
        elif account:
            acct_dict = dict(account)
            if int(acct_dict.get("active", 1) or 0) == 0:
                flash(
                    "Account Suspended by Administration||Your account has been suspended by ELI Institute Administration. Please contact the administration desk to reactivate your account.",
                    "error",
                )
                return redirect(url_for("student_login", next=next_url))
            if check_password_hash(account["password_hash"], password):
                session.pop("student_token", None)
                session.pop("student_welcome_new", None)
                session.pop("admin_impersonating_student", None)
                session["student_account_id"] = account["id"]
                try:
                    now_login = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    with get_db() as conn_l:
                        conn_l.execute(
                            "UPDATE student_accounts SET last_login_at=?, last_seen_at=?, login_count=COALESCE(login_count, 0)+1 WHERE id=?",
                            (now_login, now_login, account["id"]),
                        )
                        conn_l.commit()
                except Exception:
                    pass
                if remember_me:
                    session.permanent = True
                    app.permanent_session_lifetime = timedelta(days=30)
                else:
                    session.permanent = False
                first_name = (account["full_name"] or "Student").strip().split()[0]
                flash(f"Welcome back, {first_name}!||You are now signed in — continue your English learning journey with ELI.", "welcome")
                return redirect(next_url)
            else:
                flash(f"Incorrect Password!||The password you entered for '@{identifier}' is incorrect. Please check your password and try again.", "error")
                return redirect(url_for("student_login", next=next_url))
        else:
            flash(f"Incorrect Username!||No account was found with the username or email '{identifier}'. Please check your username or register for a course first.", "error")
    content=render_template_string(r"""
    <section class="card" style="max-width:540px;margin:34px auto;padding:clamp(24px,4vw,40px);border:1px solid #e9e0f2;border-radius:24px;box-shadow:0 18px 45px rgba(47,23,75,.09)">
      <div class="kicker">ELI Portal</div><h1 style="font-family:Georgia,serif;color:#321653">Welcome back</h1><p class="muted">Log in with your username and password to access your account.</p>
      <form method="post"><input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}"><input type="hidden" name="next" value="{{ next_url }}"><div class="field"><label>Username or Email</label><input type="text" name="username" required autocomplete="username" placeholder="Enter your username or email"></div><div class="field" style="margin-bottom:12px"><label>Password</label><input type="password" name="password" required autocomplete="current-password" placeholder="Enter your password"></div><div style="display:flex;align-items:center;justify-content:space-between;margin:0 0 18px"><label style="display:inline-flex;align-items:center;gap:8px;margin:0;cursor:pointer;font-size:13.5px;font-weight:750;color:#47257A"><input type="checkbox" name="remember_me" value="1" checked style="width:17px;height:17px;accent-color:#47257A"><span>Remember password &amp; keep me signed in</span></label></div><button class="btn btn-yellow full" type="submit">Log In →</button></form>
      <p class="muted" style="margin-top:18px;text-align:center">New to ELI? <a href="{{ url_for('courses') }}">Choose a course to register</a>.</p>
    </section>""",csrf_token_value=get_csrf_token(),next_url=next_url)
    return page("Log In",content)


@app.route("/admin/course-payments", methods=["GET", "POST"])
@admin_required
def admin_course_payments():
    if request.method == "POST":
        reg_id = request.form.get("registration_id", type=int)
        action = request.form.get("action", "")
        if not reg_id or action not in {"approve", "reject"}:
            abort(400)
        status = "approved" if action == "approve" else "rejected"
        with get_db() as conn:
            # Only change the registration/payment state. Never delete the student or course.
            cursor = conn.execute("""UPDATE online_course_registrations
                SET payment_status=?, status=? WHERE id=? AND payment_status='pending'""", (status, status, reg_id))
            conn.commit()
        if cursor.rowcount:
            flash("Payment approved. Course access is now available." if action == "approve" else "Payment rejected. The student registration has been kept.", "success" if action == "approve" else "info")
        else:
            flash("This request was already reviewed or could not be found.", "info")
        return redirect(url_for("admin_course_payments"))
    with get_db() as conn:
        rows = conn.execute("""SELECT r.*,a.full_name,a.email,a.phone,c.title AS course_title
            FROM online_course_registrations r JOIN student_accounts a ON a.id=r.student_account_id
            JOIN managed_courses c ON c.id=r.course_id
            WHERE r.payment_status='pending' ORDER BY r.id DESC""").fetchall()
    content = render_template_string(r"""
    <style>
      .pay-hero{position:relative;overflow:hidden;padding:clamp(25px,4vw,42px);border-radius:24px;background:linear-gradient(120deg,#35145e,#68429a);color:#fff;box-shadow:0 16px 38px rgba(53,20,94,.16)}
      .pay-hero:after{content:'💳';position:absolute;right:7%;top:12%;font-size:clamp(52px,8vw,88px);opacity:.16;transform:rotate(-12deg)}
      .pay-hero .kicker{color:#f7df54}.pay-hero h1{color:#fff;margin:8px 0}.pay-hero p{color:#eee5f8;max-width:650px;margin:0;line-height:1.7}
      .pay-summary{display:flex;align-items:center;justify-content:space-between;gap:14px;margin:22px 0 14px}.pay-summary h2{margin:0;color:#402064}.pay-count{display:inline-flex;align-items:center;gap:7px;padding:9px 14px;border-radius:99px;background:#fff7d6;color:#6d5200;font-size:13px;font-weight:850}
      .payment-pending-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
      .payment-request{padding:21px;border:1px solid #e9e0f2;border-radius:20px;background:linear-gradient(160deg,#fff,#fcfaff);box-shadow:0 8px 24px rgba(55,30,80,.055);transition:transform .18s ease,box-shadow .18s ease}
      .payment-request:hover{transform:translateY(-2px);box-shadow:0 14px 30px rgba(55,30,80,.09)}
      .payment-student{display:flex;align-items:center;gap:12px;margin-bottom:17px}.payment-avatar{display:grid;place-items:center;flex:0 0 44px;height:44px;border-radius:15px;background:#f1e8fb;color:#5d2d86;font-weight:900;font-size:18px}.payment-student strong{display:block;color:#35145e;font-size:15px}.payment-student small{display:block;color:#82758f;margin-top:3px;overflow-wrap:anywhere}
      .payment-course{padding:13px 14px;border-radius:14px;background:#f8f5fc;margin-bottom:13px}.payment-course small{display:block;color:#8b7b9b;font-size:10px;font-weight:850;letter-spacing:.8px;text-transform:uppercase}.payment-course strong{display:block;color:#422364;margin-top:4px;font-size:15px}
      .payment-meta{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:17px}.payment-meta div{padding:10px 12px;border:1px solid #eee8f5;border-radius:12px}.payment-meta small{display:block;color:#8a7c96;font-size:10px;text-transform:uppercase;letter-spacing:.5px}.payment-meta strong{display:block;color:#49345f;font-size:12px;margin-top:4px}
      .payment-actions{display:flex;gap:9px}.payment-actions form{flex:1;margin:0}.payment-actions button{width:100%;min-height:43px;border-radius:12px;font-weight:850}.payment-reject{background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df}.payment-reject:hover{background:#ffe4e9}
      .payment-empty{text-align:center;padding:48px 20px;border:1px dashed #ded2ee;border-radius:20px;background:#fcfaff}.payment-empty-icon{font-size:38px;margin-bottom:9px}.payment-empty h3{color:#402064;margin:0 0 7px}.payment-empty p{color:#81758c;margin:0}
      @media(max-width:760px){.payment-pending-list{grid-template-columns:1fr}.pay-summary{align-items:flex-start;flex-direction:column}.payment-request{padding:17px}}
    </style>
    <section class="pay-hero"><div class="kicker">ELI Institute · Staff</div><h1>Payment Approvals</h1><p>Review new online course registrations. Once you approve or reject a request, it will leave this waiting list while its status remains saved in the student registrations list.</p></section>
    <div class="pay-summary"><h2>Requests waiting for review</h2><span class="pay-count">{{ rows|length }} Pending</span></div>
    {% if rows %}<section class="payment-pending-list">{% for r in rows %}
      <article class="payment-request">
        <div class="payment-student"><div class="payment-avatar">{{ (r.full_name or 'S')[0]|upper }}</div><div><strong>{{ r.full_name }}</strong><small>{{ r.email }}{% if r.phone %} · {{ r.phone }}{% endif %}</small></div></div>
        <div class="payment-course"><small>Selected course</small><strong>{{ r.course_title }}</strong></div>
        <div class="payment-meta"><div><small>Level</small><strong>{{ r.level }}</strong></div><div><small>Payment method</small><strong>{{ {'edahabia': 'Edahabia Card', 'visa': 'Visa Card', 'in_person': 'Pay at ELI Institute'}.get(r.payment_method, 'Not specified') }}</strong></div></div>
        <div class="payment-meta"><div><small>Submitted</small><strong>{{ r.created_at }}</strong></div><div><small>Current status</small><strong>Awaiting review</strong></div></div>
        <div class="payment-actions"><form method="post"><input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}"><input type="hidden" name="registration_id" value="{{ r.id }}"><input type="hidden" name="action" value="approve"><button class="btn btn-yellow" type="submit">✓ Approve</button></form><form method="post"><input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}"><input type="hidden" name="registration_id" value="{{ r.id }}"><input type="hidden" name="action" value="reject"><button class="btn payment-reject" type="submit">✕ Reject</button></form></div>
      </article>{% endfor %}</section>{% else %}<section class="payment-empty"><div class="payment-empty-icon">🎉</div><h3>All caught up!</h3><p>There are no payment requests waiting for review.</p></section>{% endif %}
    """, rows=rows, csrf_token_value=get_csrf_token())
    return page("Course Payment Approvals", content)


@app.route("/student/account")
def student_account():
    student_id=session.get("student_account_id")
    if not student_id:
        return redirect(url_for("student_login"))
    with get_db() as conn:
        account=conn.execute("SELECT * FROM student_accounts WHERE id=?",(student_id,)).fetchone()
        bookings=conn.execute("""SELECT b.*,s.group_number,s.course_title,s.schedule_label,s.level,s.days,s.start_date,s.start_time,s.end_time,s.category,s.course_type,s.schedule_kind,s.meeting_url,s.classroom,s.teacher_name,
            (SELECT COUNT(*) FROM student_messages m WHERE m.booking_id=b.id AND m.sender_role='admin' AND m.is_read_by_student=0) AS unread_msgs
            FROM course_bookings b JOIN course_schedules s ON s.id=b.schedule_id WHERE b.student_account_id=? ORDER BY b.id DESC""",(student_id,)).fetchall()
        online=conn.execute("""SELECT r.*,c.title,c.description FROM online_course_registrations r JOIN managed_courses c ON c.id=r.course_id WHERE r.student_account_id=? ORDER BY r.id DESC""",(student_id,)).fetchall()
        test_results=conn.execute("SELECT * FROM results WHERE student_account_id=? ORDER BY id DESC",(student_id,)).fetchall()
    if not account:
        session.pop("student_account_id",None); return redirect(url_for("student_login"))
    account = dict(account)
    content=render_template_string(r"""
    <style>
      .student-dashboard{display:grid;gap:22px;max-width:1240px;margin:0 auto 42px}
      .student-welcome{position:relative;overflow:hidden;padding:clamp(28px,4vw,48px);border-radius:28px;background:linear-gradient(118deg,#2b104f 0%,#4b247b 58%,#68409b 100%);color:#fff;box-shadow:0 18px 42px #32165320}
      .student-welcome:after{content:'✦';position:absolute;right:5%;top:-42px;font-size:210px;line-height:1;color:#ffffff0c;pointer-events:none}
      .student-welcome .kicker{color:#ffdf32;letter-spacing:2px}.student-welcome h1{color:#fff;font-family:Georgia,serif;font-size:clamp(32px,4.4vw,54px);margin:10px 0 8px}.student-welcome p{color:#eee6f8;max-width:650px;line-height:1.7;margin:0}
      .student-welcome-actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:22px;position:relative;z-index:1}
      .student-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
      .student-stat{padding:19px 21px;border:1px solid #ece4f4;border-radius:18px;background:#fff;box-shadow:0 8px 24px #32165309}.student-stat span{display:block;color:#83758f;font-size:12px;font-weight:800}.student-stat strong{display:block;color:#321653;font-size:28px;margin-top:5px}
      .student-section{padding:clamp(20px,3vw,30px);border:1px solid #ebe4f2;border-radius:22px;background:#fff;box-shadow:0 9px 28px #3216530a;scroll-margin-top:110px}
      .student-section-head{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;margin-bottom:19px}.student-section h2{margin:0;color:#432267;font-family:Georgia,serif;font-size:clamp(22px,2.5vw,29px)}
      .student-profile-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
      .student-detail{padding:14px 16px;border:1px solid #eee8f4;border-radius:14px;background:#fcfaff;min-width:0}.student-detail small{display:block;color:#887a94;font-size:10px;font-weight:850;letter-spacing:.7px;text-transform:uppercase;margin-bottom:5px}.student-detail strong{display:block;color:#332342;font-size:14px;overflow-wrap:anywhere;font-weight:750}
      .student-item{padding:18px;border:1px solid #eee7f4;border-radius:17px;background:linear-gradient(145deg,#fff,#fcfaff);margin-top:12px}.student-item h3{color:#422264;margin:0 0 8px;font-size:17px}.student-item p{margin:6px 0;color:#71677d;line-height:1.6;font-size:13px}
      .student-empty{padding:25px;border:1px dashed #ded3e9;border-radius:16px;background:#fcfaff;color:#786d83;text-align:center}.student-empty p{margin:0 0 12px}
      .student-section-actions{display:flex;gap:9px;flex-wrap:wrap}
      @media(max-width:680px){.student-stats{grid-template-columns:1fr 1fr}.student-profile-grid{grid-template-columns:1fr}.student-welcome{border-radius:21px}.student-section{border-radius:18px}}
      @media(prefers-reduced-motion:no-preference){.student-section,.student-stat{transition:transform .2s ease,box-shadow .2s ease}.student-stat:hover{transform:translateY(-2px);box-shadow:0 13px 28px #32165312}}
      html[data-theme="dark"] .student-stat,html[data-theme="dark"] .student-section,html[data-theme="dark"] .student-item{background:linear-gradient(145deg,#351b59 0%,#2b1449 100%) !important;border-color:#68409e !important;color:#f8f4ff !important}
      html[data-theme="dark"] .student-stat strong,html[data-theme="dark"] .student-section h2,html[data-theme="dark"] .student-item h3,html[data-theme="dark"] .student-detail strong{color:#ffffff !important}
      html[data-theme="dark"] .student-detail,html[data-theme="dark"] .student-empty{background:rgba(40,18,70,0.78) !important;border-color:#68409e !important;color:#f3e8ff !important}
      html[data-theme="dark"] .student-detail small,html[data-theme="dark"] .student-stat span,html[data-theme="dark"] .student-item p{color:#e4d7f8 !important}
    </style>
    <div class="student-dashboard">
      {% if session.get('admin_impersonating_student') and session.get('admin_logged_in') %}
      <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:14px 20px;border-radius:18px;background:{{ '#fff0f2' if (account['active'] is defined and account['active'] == 0) else '#fffdf2' }};border:2px solid {{ '#f20b59' if (account['active'] is defined and account['active'] == 0) else '#ffde00' }};color:#28104f">
        <div>
          <strong style="display:block;font-size:14.5px">
            {% if account['active'] is defined and account['active'] == 0 %}
              🔴 ADMIN PREVIEW · THIS ACCOUNT IS CURRENTLY SUSPENDED / CLOSED
            {% else %}
              🛡️ ADMIN PREVIEW MODE · VIEWING STUDENT DASHBOARD ({{ account['full_name'] }})
            {% endif %}
          </strong>
          <small style="color:#5f5270">
            {% if account['active'] is defined and account['active'] == 0 %}
              The student cannot log in while suspended. You can inspect their dashboard here or reactivate their account anytime from the Admin Dashboard.
            {% else %}
              You are viewing this student's personal dashboard with full administrative visibility.
            {% endif %}
          </small>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          {% if account['active'] is defined and account['active'] == 0 %}
          <form method="post" action="{{ url_for('admin_toggle_student_account_status', account_id=account['id']) }}" style="margin:0">
            <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
            <button type="submit" class="btn" style="padding:8px 14px;min-height:36px;font-size:12.5px;background:#176b3a;color:#fff">🔓 Activate Account Now</button>
          </form>
          {% endif %}
          <a class="btn btn-purple" href="{{ url_for('admin') }}#admin-registered-accounts" style="padding:8px 14px;min-height:36px;font-size:12.5px">← Back to Admin Accounts</a>
        </div>
      </div>
      {% endif %}
      <section class="student-welcome">
        <div class="kicker">ELI STUDENT DASHBOARD</div><h1>{{ 'Welcome to ELI Institute, ' if is_new_student else 'Welcome back, ' }}{{ account.full_name.split()[0] }}!</h1>
        <p>Your learning space at ELI. Keep track of your profile, courses, Google Meet live links, and direct messages with ELI Administration.</p>
        <div class="student-welcome-actions"><a class="btn btn-yellow" href="{{ url_for('courses') }}">Explore Courses →</a><a class="btn btn-purple" href="{{ url_for('placement_test_page') }}">Placement Test</a></div>
      </section>
      <section class="student-stats" aria-label="Student activity summary">
        <div class="student-stat"><span>CLASS REGISTRATIONS</span><strong>{{ bookings|length }}</strong></div>
        <div class="student-stat"><span>ONLINE COURSES</span><strong>{{ online|length }}</strong></div>
        <div class="student-stat"><span>TEST RESULTS</span><strong>{{ test_results|length }}</strong></div>
      </section>
      <section class="student-section" id="my-profile">
        <div class="student-section-head"><h2>Personal Information</h2><a class="btn btn-purple" href="{{ url_for('student_profile_edit') }}">Edit Profile &amp; Email</a></div>
        <div class="student-profile-grid">
          <div class="student-detail"><small>Full name</small><strong>{{ account.full_name }}</strong></div>
          <div class="student-detail"><small>Username</small><strong>{{ account.username or account.email }}</strong></div>
          <div class="student-detail"><small>Notification Email</small><strong>{{ account.contact_email or 'Not added yet — click Edit Profile to add' }}</strong></div>
          <div class="student-detail"><small>Phone number</small><strong>{{ account.phone or 'Not added yet' }}</strong></div>
          <div class="student-detail"><small>Date of birth</small><strong>{{ account.date_of_birth or 'Not added yet' }}</strong></div>
          <div class="student-detail"><small>Address</small><strong>{{ account.address or 'Not added yet' }}</strong></div>
        </div>
        <p class="muted" style="font-size:11px;margin:14px 0 0">ELI member since {{ account.created_at }}</p>
      </section>
      <section class="student-section" id="my-bookings">
        <div class="student-section-head"><h2>My Live &amp; Scheduled Courses</h2><a class="contact-link" href="{{ url_for('courses') }}">View courses →</a></div>
        {% if bookings %}{% for b in bookings %}{% set b_paid = (b.payment_status or '')|lower in ('approved', 'paid') %}<article class="student-item">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
            <h3><span class='pill' style='background:#28104f;color:#ffde00;margin-right:6px'>👥 Group {{ '%02d'|format(b.group_number or 1) }}</span> {{ b.schedule_label }} · Level {{ b.level }} ({{ '🎥 Live via Google Meet' if b.course_type == 'live' else '🏫 In-Class' }})</h3>
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
              {% if b.unread_msgs %}
                <span class="pill" style="background:#f20b59;color:#fff">💬 {{ b.unread_msgs }} New Message{{ 's' if b.unread_msgs != 1 else '' }}</span>
              {% endif %}
              <span class="pill" style="{{ 'background:#e9f8ef;color:#176b3a' if b_paid else 'background:#fff0f2;color:#a20a3b' }}">{{ '🔓 Paid · Unlocked' if b_paid else '🔒 Awaiting Payment' }}</span>
            </div>
          </div>
          <p>{{ b.course_title or 'English Course' }} · {{ b.days }} · {{ b.start_date }} · {{ b.start_time }}{% if b.end_time %}–{{ b.end_time }}{% endif %}</p>
          <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:12px">
            <a class="btn btn-purple" href="{{ url_for('student_booking_detail', booking_id=b.id) }}">💬 Open Course Details &amp; Admin Chat →</a>
            {% if not b_paid %}
              <a class="btn btn-yellow" href="{{ url_for('chargily_start_checkout', source_table='booking', record_id=b.id) }}" style="color:#28104f">💳 Pay Online Now ({{ 'Edahabia / CIB / Visa' if chargily_cfg.show_visa_payment else 'Edahabia / CIB' }}) →</a>
            {% elif b.course_type == 'live' and b.meeting_url %}
              <a class="btn btn-yellow" href="{{ b.meeting_url }}" target="_blank" rel="noopener noreferrer">🎥 Join Google Meet Live Class ↗</a>
            {% endif %}
          </div>
        </article>{% endfor %}{% else %}<div class="student-empty"><p>You do not have any class registrations yet.</p><a class="btn btn-purple" href="{{ url_for('courses') }}">Find a Class</a></div>{% endif %}
      </section>
      <section class="student-section" id="my-courses">
        <div class="student-section-head"><h2>My Self-Paced Online Courses</h2><a class="contact-link" href="{{ url_for('courses') }}">Explore courses →</a></div>
        {% if online %}{% for c in online %}{% set is_paid = (c.payment_status or '')|lower in ('approved', 'paid') %}<article class="student-item"><div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap"><h3>{{ c.title }}</h3><span class="pill" style="{{ 'background:#e9f8ef;color:#176b3a' if is_paid else 'background:#fff0f2;color:#a20a3b' }}">{{ '🔓 Paid · Course Unlocked' if is_paid else '🔒 Not Paid · Course Locked' }}</span></div><p>Level {{ c.level }} · Registered {{ c.created_at }}</p><p>{{ c.description }}</p>{% if is_paid %}<a class="btn btn-yellow" href="{{ url_for('online_course_learn', course_id=c.course_id) }}">Open Course Videos →</a>{% else %}<div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:10px"><span class="pill" style="background:#fff7d6;color:#785d00">Course locked until payment is confirmed</span><a class="btn btn-yellow" href="{{ url_for('chargily_start_checkout', source_table='online_reg', record_id=c.id) }}" style="color:#28104f">💳 Pay Online Now ({{ 'Edahabia / CIB / Visa' if chargily_cfg.show_visa_payment else 'Edahabia / CIB' }}) →</a><a class="btn btn-purple" href="{{ url_for('managed_course_detail', course_id=c.course_id) }}">Course Details</a></div>{% endif %}</article>{% endfor %}{% else %}<div class="student-empty"><p>You have not registered for an online course yet.</p><a class="btn btn-purple" href="{{ url_for('courses') }}">Explore Online Courses</a></div>{% endif %}
      </section>
      <section class="student-section" id="my-test-results">
        <div class="student-section-head"><h2>My Placement Test Results</h2><a class="contact-link" href="{{ url_for('placement_test_page') }}">Take a test →</a></div>
        {% if test_results %}{% for r in test_results %}<article class="student-item"><div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap"><h3>{{ CATEGORIES[r.category].name if r.category in CATEGORIES else r.category|title }} · Level {{ r.recommended_level }}</h3><span class="pill">{{ r.score }}/{{ r.total }} · {{ ((r.score / r.total)*100)|round|int if r.total else 0 }}%</span></div><p>Completed {{ r.created_at }}</p></article>{% endfor %}{% else %}<div class="student-empty"><p>You have not completed a placement test yet.</p><a class="btn btn-purple" href="{{ url_for('placement_test_page') }}">Start Placement Test</a></div>{% endif %}
      </section>
    </div>
    """,account=account,bookings=bookings,online=online,test_results=test_results,is_new_student=bool(session.get("student_welcome_new", False)),CATEGORIES=get_all_categories(),csrf_token_value=get_csrf_token())
    return page("My Student Profile",content)


@app.route("/student/profile/edit", methods=["GET", "POST"])
def student_profile_edit():
    student_id = session.get("student_account_id")
    if not student_id:
        return redirect(url_for("student_login", next=url_for("student_profile_edit")))
    with get_db() as conn:
        account = conn.execute("SELECT * FROM student_accounts WHERE id=?", (student_id,)).fetchone()
    if not account:
        session.pop("student_account_id", None)
        return redirect(url_for("student_login"))
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        contact_email = request.form.get("contact_email", "").strip()[:160]
        if not full_name or not phone:
            flash("Please provide your full name and phone number.")
        else:
            push_notif_on = 1 if request.form.get("push_notifications_enabled") == "1" else 0
            with get_db() as conn:
                conn.execute(
                    "UPDATE student_accounts SET full_name=?, phone=?, contact_email=?, date_of_birth=?, address=?, push_notifications_enabled=? WHERE id=?",
                    (full_name[:120], phone[:40], contact_email, request.form.get("date_of_birth", "")[:20], request.form.get("address", "")[:300], push_notif_on, student_id),
                )
                if contact_email:
                    conn.execute("UPDATE course_bookings SET email=? WHERE student_account_id=?", (contact_email, student_id))
                    conn.execute("UPDATE online_course_registrations SET contact_email=? WHERE student_account_id=?", (contact_email, student_id))
                conn.commit()
            flash("Your profile and email address have been updated.", "success")
            return redirect(url_for("student_account"))
    content = render_template_string("""<section class="hero page-intro"><div class="kicker">Student Portal</div><h1>Edit your profile &amp; email</h1><p>Keep your contact information and email address up to date to receive Google Meet links and course notifications.</p></section><section class="card" style="max-width:680px;margin:24px auto"><form method="post"><input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}"><div class="field"><label>Full name *</label><input name="full_name" type="text" maxlength="120" required value="{{ account.full_name }}"></div><div class="field"><label>Username</label><input type="text" value="{{ account.username or account.email }}" readonly><small class="muted">Username is used to log in.</small></div><div class="field"><label>Email address (for Google Meet links &amp; updates) *</label><input name="contact_email" type="email" maxlength="160" required value="{{ account.contact_email or '' }}" placeholder="yourname@gmail.com"></div><div class="field"><label>Phone number *</label><input name="phone" type="tel" maxlength="40" required value="{{ account.phone }}"></div><div class="field"><label>Date of birth</label><input name="date_of_birth" type="date" value="{{ account.date_of_birth }}"></div><div class="field"><label>Address</label><input name="address" type="text" maxlength="300" value="{{ account.address }}"></div><div class="field" style="padding:12px 14px;border-radius:14px;background:#faf6ff;border:1.5px solid #dfd0f2;margin-bottom:14px"><label style="display:flex;align-items:center;gap:10px;margin:0;cursor:pointer;color:#28104f;font-weight:850"><input type="checkbox" name="push_notifications_enabled" value="1" {% if account.push_notifications_enabled is not defined or account.push_notifications_enabled != 0 %}checked{% endif %} style="width:18px;height:18px;accent-color:#47257A"><span>🔔 Receive Live Phone &amp; Computer Push Notifications (Course Unlocks, Google Meet Links &amp; Messages)</span></label></div><button class="btn btn-yellow" type="submit">Save Changes</button> <a class="contact-link" href="{{ url_for('student_account') }}">Cancel</a></form></section>""", account=account, csrf_token_value=get_csrf_token())
    return page("Edit Student Profile", content)


@app.route("/student/logout")
def student_logout():
    student_id = session.get("student_account_id")
    first_name = ""
    if student_id:
        with get_db() as conn:
            row = conn.execute("SELECT full_name FROM student_accounts WHERE id=?", (student_id,)).fetchone()
        if row and row["full_name"]:
            first_name = row["full_name"].strip().split()[0]
    session.pop("student_account_id", None)
    session.pop("student_token", None)
    if first_name:
        flash(f"See you soon, {first_name}!||You have been safely logged out of your ELI account.", "logout")
    else:
        flash("See you soon!||You have been safely logged out of your ELI account.", "logout")
    return redirect(url_for("home"))


@app.route("/admin/schedules", methods=["GET", "POST"])
@admin_required
def admin_schedules():
    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    edit_id = request.args.get("edit", type=int)
    with get_db() as conn:
        editing_schedule = conn.execute("SELECT * FROM course_schedules WHERE id=?", (edit_id,)).fetchone() if edit_id else None
    if edit_id and not editing_schedule: abort(404)
    if request.method == "POST":
        action = request.form.get("action", "add")
        schedule_id = request.form.get("schedule_id", type=int)
        if action in {"hide", "show"}:
            with get_db() as conn:
                conn.execute("UPDATE course_schedules SET active=? WHERE id=?", (1 if action == "show" else 0, schedule_id)); conn.commit()
            flash("Group schedule visibility updated."); return redirect(url_for("admin_schedules"))
        if action == "delete":
            with get_db() as conn:
                conn.execute("DELETE FROM schedule_waiting_list WHERE schedule_id=?", (schedule_id,))
                conn.execute("DELETE FROM course_bookings WHERE schedule_id=?", (schedule_id,))
                conn.execute("DELETE FROM course_schedules WHERE id=?", (schedule_id,))
                conn.commit()
                flash("Group schedule permanently deleted from the database.", "success")
            return redirect(url_for("admin_schedules"))

        category = request.form.get("category", "")
        course_type = request.form.get("course_type", "")
        level = request.form.get("level", "").strip()
        course_title = request.form.get("course_title", "").strip()
        label = request.form.get("schedule_label", "").strip()
        group_number = request.form.get("group_number", type=int)
        session_name = compute_inclass_session_from_date() if course_type == "in-class" else ""
        teacher_name = request.form.get("teacher_name", "").strip()
        classroom = request.form.get("classroom", "").strip()
        meeting_url = request.form.get("meeting_url", "").strip()
        if course_type != "live":
            meeting_url = ""
        else:
            try:
                meeting_url = validate_external_url(meeting_url) or ""
            except ValueError as exc:
                flash(str(exc))
                meeting_url = None
        days = ", ".join(day for day in weekdays if day in request.form.getlist("days"))
        start_date = request.form.get("start_date", "")[:20]
        end_date = request.form.get("end_date", "")[:20]
        start_time = request.form.get("start_time", "")[:20]
        end_time = request.form.get("end_time", "")[:20]
        schedule_kind = request.form.get("schedule_kind", "group")
        if schedule_kind == "individual":
            capacity = 1
            min_students = 1
        else:
            capacity = max(2, min(500, request.form.get("capacity", type=int) or 16))
            min_students = max(1, min(capacity, request.form.get("min_students", type=int) or 5))
        active = 1 if request.form.get("status", "active") == "active" else 0
        custom_price_dzd = max(0, request.form.get("custom_price_dzd", type=int) or 0)
        custom_original_price_dzd = max(0, request.form.get("custom_original_price_dzd", type=int) or 0)
        custom_monthly_price_dzd = max(0, request.form.get("custom_monthly_price_dzd", type=int) or 0)
        custom_session_price_dzd = max(0, request.form.get("custom_session_price_dzd", type=int) or 0)
        custom_hours_text = (request.form.get("custom_hours_text") or "").strip()[:120]
        custom_price_note = (request.form.get("custom_price_note") or "").strip()[:140]

        all_cats = get_all_categories()
        if (category not in all_cats or course_type not in {"online", "in-class", "live"}
                or meeting_url is None or level not in course_level_choices(category) or not course_title
                or schedule_kind not in {"individual", "group"}
                or not days or not start_date):
            flash("Please complete the course, category, format, level, group number/name, at least one day, and start date.")
        else:
            sched_pending_emails = []
            with get_db() as conn:
                if not group_number or group_number < 1:
                    max_g = conn.execute(
                        "SELECT COALESCE(MAX(group_number), 0) FROM course_schedules WHERE LOWER(TRIM(category))=LOWER(?) AND LOWER(TRIM(course_type))=LOWER(?) AND UPPER(TRIM(level))=UPPER(?)",
                        (category, course_type, level),
                    ).fetchone()[0]
                    group_number = int(max_g or 0) + 1

                if not label:
                    cat_disp = all_cats.get(category, {}).get("name", category.title())
                    label = f"{cat_disp} {level} · Group {group_number:02d}"

                old_meet = ""
                if action == "edit" and schedule_id:
                    old_row = conn.execute("SELECT meeting_url FROM course_schedules WHERE id=?", (schedule_id,)).fetchone()
                    old_meet = (old_row["meeting_url"] or "").strip() if old_row else ""

                conn.execute("INSERT OR IGNORE INTO study_sessions (session_name, is_current, active) VALUES (?, 0, 1)", (session_name,))
                values=(category,course_type,level,course_title[:120],label[:160],start_date,start_time,capacity,active,teacher_name[:120],classroom[:120],days[:160],end_date,end_time,schedule_kind,meeting_url[:500],min_students,group_number,session_name,custom_price_dzd,custom_original_price_dzd,custom_monthly_price_dzd,custom_session_price_dzd,custom_hours_text,custom_price_note)
                if action == "edit":
                    conn.execute("""UPDATE course_schedules SET category=?,course_type=?,level=?,course_title=?,schedule_label=?,start_date=?,start_time=?,capacity=?,active=?,teacher_name=?,classroom=?,days=?,end_date=?,end_time=?,schedule_kind=?,meeting_url=?,min_students=?,group_number=?,session_name=?,custom_price_dzd=?,custom_original_price_dzd=?,custom_monthly_price_dzd=?,custom_session_price_dzd=?,custom_hours_text=?,custom_price_note=? WHERE id=?""", (*values,schedule_id))
                    check_and_notify_waitlist_seat_opened(conn, schedule_id)
                    if course_type == "live" and meeting_url and meeting_url != old_meet:
                        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        enrolled = conn.execute(
                            """SELECT b.id AS booking_id, b.student_account_id, b.full_name, b.email, b.payment_status, a.contact_email
                               FROM course_bookings b
                               LEFT JOIN student_accounts a ON a.id = b.student_account_id
                               WHERE b.schedule_id = ?""",
                            (schedule_id,),
                        ).fetchall()
                        for st in enrolled:
                            tpl_meet = render_notification_template(
                                "meet_link_ready",
                                {
                                    "student_name": st["full_name"],
                                    "course_name": f"Group {group_number:02d} — {label}",
                                    "days": days,
                                    "time": start_time,
                                    "meet_url": meeting_url,
                                },
                            )
                            if tpl_meet["send_chat"] and tpl_meet["chat_message"]:
                                conn.execute(
                                    """INSERT INTO student_messages
                                       (booking_id, online_reg_id, student_account_id, sender_role, sender_name, message_text, is_read_by_admin, is_read_by_student, created_at)
                                       VALUES (?, 0, ?, 'admin', 'ELI Administration', ?, 1, 0, ?)""",
                                    (
                                        st["booking_id"],
                                        st["student_account_id"],
                                        tpl_meet["chat_message"],
                                        now_str,
                                    ),
                                )
                            target_email = (st["email"] or st["contact_email"] or "").strip()
                            if target_email and "@" in target_email and str(st["payment_status"]).lower() in {"approved", "paid"} and tpl_meet["send_email"]:
                                sched_pending_emails.append((
                                    target_email,
                                    tpl_meet["email_subject"],
                                    tpl_meet["email_html"],
                                ))
                    flash(f"Group {group_number:02d} ({label}) updated successfully!", "success")
                else:
                    conn.execute("""INSERT INTO course_schedules(category,course_type,level,course_title,schedule_label,start_date,start_time,capacity,active,created_at,teacher_name,classroom,days,end_date,end_time,schedule_kind,meeting_url,min_students,group_number,custom_price_dzd,custom_original_price_dzd,custom_monthly_price_dzd,custom_session_price_dzd,custom_hours_text,custom_price_note) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (category,course_type,level,course_title[:120],label[:160],start_date,start_time,capacity,active,datetime.now().strftime("%Y-%m-%d %H:%M:%S"),teacher_name[:120],classroom[:120],days[:160],end_date,end_time,schedule_kind,meeting_url[:500],min_students,group_number,custom_price_dzd,custom_original_price_dzd,custom_monthly_price_dzd,custom_session_price_dzd,custom_hours_text,custom_price_note))
                    flash(f"Group {group_number:02d} ({label}) created successfully!", "success")
                conn.commit()
            for em_to, em_subj, em_html in sched_pending_emails:
                send_eli_email(to_email=em_to, subject=em_subj, html_body=em_html)
            return redirect(url_for("admin_schedules"))

    with get_db() as conn:
        schedules_rows = conn.execute("""SELECT s.*, (SELECT COUNT(*) FROM course_bookings b WHERE b.schedule_id=s.id) AS booked
            FROM course_schedules s ORDER BY s.active DESC, s.category, s.course_type, s.level, COALESCE(s.group_number, 1) ASC, s.start_date""").fetchall()
    content = render_template_string("""
    <section class="hero"><div class="kicker">Admin · Full Group &amp; Schedule Control</div><h1>Manage Groups &amp; Schedules</h1><p>Every schedule time slot is a numbered <strong>Group</strong> (Group 01, Group 02, Group 03...). You can create as many Groups per Level and Category (Adults, Teens, Kids) as needed for <strong>In-Class</strong> and <strong>Live</strong> courses.</p></section>
    <section class="card" style="margin-top:24px"><h2>{{ "Edit Group Schedule" if editing_schedule else "Add a New Group / Schedule" }}</h2>
      <form method="post"><input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}"><input type="hidden" name="action" value="{{ "edit" if editing_schedule else "add" }}">{% if editing_schedule %}<input type="hidden" name="schedule_id" value="{{editing_schedule.id}}">{% endif %}
        <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
          <div class="field"><label>Student Category *</label><select name="category" id="schedule-category" required><option value="">Choose category</option>{% for k,v in CATEGORIES.items() %}<option value="{{ k }}" {% if editing_schedule and editing_schedule.category==k %}selected{% endif %}>{{ v.name }}</option>{% endfor %}</select></div>
          <div class="field"><label>Study Format *</label><select name="course_type" id="schedule-course-type" required><option value="in-class" {% if editing_schedule and editing_schedule.course_type=="in-class" %}selected{% endif %}>In-Class (Face-to-Face at Biskra)</option><option value="live" {% if editing_schedule and editing_schedule.course_type=="live" %}selected{% endif %}>Live Online (via Google Meet)</option><option value="online" {% if editing_schedule and editing_schedule.course_type=="online" %}selected{% endif %}>Online Course Schedule</option></select></div>
          <div class="field"><label>Level (A0–C1) *</label><select name="level" id="schedule-level" required><option value="">Choose category first</option></select></div>

          <div class="field"><label>Group Number (Group # in this Level) *</label><input name="group_number" id="schedule-group-number" type="number" min="1" max="999" value="{{ editing_schedule.group_number if editing_schedule and editing_schedule.group_number else '' }}" placeholder="Auto-numbered (e.g. 1, 2, 3...)"><small class="muted">Each time slot is a Group. Set 1 for Group 01, 2 for Group 02, etc. (or leave blank to auto-number).</small></div>
          <div class="field"><label>Schedule / Group Label *</label><input name="schedule_label" id="schedule-label-input" maxlength="160" value="{{editing_schedule.schedule_label if editing_schedule else ''}}" placeholder="e.g. Group 01 · Evening Session"></div>
          <div class="field"><label>Course Title *</label><input name="course_title" required maxlength="120" value="{{editing_schedule.course_title if editing_schedule else ''}}" placeholder="e.g. Adults Communicative English — Level A0"></div>

          <div class="field"><label>Lesson Type (Group or Individual) *</label><select name="schedule_kind" id="schedule-kind-select" required><option value="group" {% if not editing_schedule or editing_schedule.schedule_kind=="group" %}selected{% endif %}>Group Class (Custom Min &amp; Max Seats)</option><option value="individual" {% if editing_schedule and editing_schedule.schedule_kind=="individual" %}selected{% endif %}>Individual 1-to-1 (Fixed 1 Student)</option></select></div>
          <div class="field"><label>Teacher / Instructor</label><input name="teacher_name" maxlength="120" value="{{editing_schedule.teacher_name if editing_schedule else ''}}" placeholder="e.g. Ms. Ikram K."></div>
          <div class="field"><label>Classroom / Room Label</label><input name="classroom" maxlength="120" value="{{editing_schedule.classroom if editing_schedule else ''}}" placeholder="e.g. Room B2 · 2nd Floor or Google Meet Live"></div>

          <div class="field" id="schedule-meet-url-wrap" style="grid-column:1/-1"><label>Google Meet Link (for Live Courses only — leave empty until you want to send it to students)</label><input type="text" id="schedule-meet-url-input" name="meeting_url" maxlength="500" value="{{editing_schedule.meeting_url if editing_schedule and editing_schedule.course_type == 'live' else ''}}" placeholder="https://meet.google.com/xxx-xxxx-xxx (Leave empty if you want to add it later)"><small class="muted">When you add or update this Google Meet link, students enrolled in this Live Group automatically see it in their Course Details page and receive an instant notification in their Chat Box and Email.</small></div>
          <div class="field" style="grid-column:1/-1"><label>Class Days * (select all that apply)</label><div style="display:flex;flex-wrap:wrap;gap:12px 18px">{% for day in weekdays %}<label style="display:flex;align-items:center;gap:6px;font-weight:600"><input type="checkbox" name="days" value="{{ day }}" {% if editing_schedule and day in (editing_schedule.days or '').split(', ') %}checked{% endif %}> {{ day }}</label>{% endfor %}</div></div>
          <div class="field"><label>Start Date *</label><input name="start_date" type="date" value="{{editing_schedule.start_date if editing_schedule else ''}}" required></div>
          <div class="field"><label>End Date</label><input name="end_date" type="date" value="{{editing_schedule.end_date if editing_schedule else ''}}"></div>
          <div class="field"><label>Start Time</label><input name="start_time" type="time" value="{{editing_schedule.start_time if editing_schedule else ''}}"></div>
          <div class="field"><label>End Time</label><input name="end_time" type="time" value="{{editing_schedule.end_time if editing_schedule else ''}}"></div>

          <!-- Group Capacity Controls (Automatically locked to 1 for Individual) -->
          <div class="field" id="group-min-wrap"><label>Minimum Students (Group) *</label><input id="min-students-input" name="min_students" type="number" min="1" max="500" value="{{editing_schedule.min_students if editing_schedule and editing_schedule.min_students else 5}}" required></div>
          <div class="field" id="group-max-wrap"><label>Maximum Students / Seats (Group) *</label><input id="max-students-input" name="capacity" type="number" min="1" max="500" value="{{editing_schedule.capacity if editing_schedule else 16}}" required><small class="muted" id="capacity-note">For Group classes, set both minimum and maximum seats. For Individual (1-to-1), seats are locked to 1.</small></div>

          <div class="field"><label>Visibility Status *</label><select name="status"><option value="active" {% if not editing_schedule or editing_schedule.active %}selected{% endif %}>Active — visible to students</option><option value="inactive" {% if editing_schedule and not editing_schedule.active %}selected{% endif %}>Inactive — hidden from students</option></select></div>

          <!-- Optional Custom Price / Hours / Discount Override for this Specific Group -->
          <div class="field" style="grid-column:1/-1;padding:14px 16px;border-radius:14px;background:#faf7ff;border:1.5px solid #dfd0f2;margin-top:4px">
            <strong style="display:block;color:#28104f;font-size:14px;margin-bottom:6px">💳 Optional Custom Price &amp; Hours Override for This Group (Leave 0 / blank to use Default Prices)</strong>
            <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:10px">
              <div class="field" style="margin:0">
                <label>Custom Price (DZD)</label>
                <input type="number" name="custom_price_dzd" min="0" step="100" value="{{ editing_schedule.custom_price_dzd if editing_schedule and editing_schedule.custom_price_dzd else 0 }}" placeholder="0 = Default">
              </div>
              <div class="field" style="margin:0">
                <label>Original Price (Before Discount DZD)</label>
                <input type="number" name="custom_original_price_dzd" min="0" step="100" value="{{ editing_schedule.custom_original_price_dzd if editing_schedule and editing_schedule.custom_original_price_dzd else 0 }}" placeholder="0 = Default">
              </div>
              <div class="field" style="margin:0">
                <label>Monthly Price (In Parentheses DZD)</label>
                <input type="number" name="custom_monthly_price_dzd" min="0" step="100" value="{{ editing_schedule.custom_monthly_price_dzd if editing_schedule and editing_schedule.custom_monthly_price_dzd else 0 }}" placeholder="0 = Default">
              </div>
              <div class="field" style="margin:0">
                <label>Per-Session Price (VIP DZD)</label>
                <input type="number" name="custom_session_price_dzd" min="0" step="100" value="{{ editing_schedule.custom_session_price_dzd if editing_schedule and editing_schedule.custom_session_price_dzd else 0 }}" placeholder="0 = Default">
              </div>
              <div class="field" style="margin:0">
                <label>Study Hours / Duration</label>
                <input type="text" name="custom_hours_text" maxlength="120" value="{{ editing_schedule.custom_hours_text if editing_schedule and editing_schedule.custom_hours_text else '' }}" placeholder="e.g. 40 Hours · 2.5 Months">
              </div>
              <div class="field" style="margin:0">
                <label>Discount / Offer Note</label>
                <input type="text" name="custom_price_note" maxlength="140" value="{{ editing_schedule.custom_price_note if editing_schedule and editing_schedule.custom_price_note else '' }}" placeholder="e.g. 20% OFF for 40+ Hours">
              </div>
            </div>
          </div>
        </div>
        <button class="btn btn-yellow" style="margin-top:18px" type="submit">{{ "Save Group Schedule ✓" if editing_schedule else "Create Group Schedule →" }}</button>{% if editing_schedule %} <a class="btn" href="{{url_for('admin_schedules')}}">Cancel</a>{% endif %}
      </form>
    </section>

    <section class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:16px">
        <h2 style="margin:0">All Groups &amp; Schedules ({{ schedules_rows|length }})</h2>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
          <select id="filter-sched-type" style="width:auto;min-height:38px;padding:6px 12px;border-radius:10px;font-weight:750;font-size:13px">
            <option value="all">All Formats (In-Class &amp; Live)</option>
            <option value="in-class">In-Class Only</option>
            <option value="live">Live Only</option>
          </select>
          <select id="filter-sched-cat" style="width:auto;min-height:38px;padding:6px 12px;border-radius:10px;font-weight:750;font-size:13px">
            <option value="all">All Categories (Adults, Teens, Kids)</option>
            {% for k,v in CATEGORIES.items() %}
              <option value="{{ k }}">{{ v.name }}</option>
            {% endfor %}
          </select>
          <select id="filter-sched-lvl" style="width:auto;min-height:38px;padding:6px 12px;border-radius:10px;font-weight:750;font-size:13px">
            <option value="all">All Levels (A0–C1)</option>
            {% for lv in ['A0','A1','A2','B1','B2','C1'] %}
              <option value="{{ lv }}">Level {{ lv }}</option>
            {% endfor %}
          </select>
        </div>
      </div>
      {% if schedules_rows %}<div style="overflow-x:auto"><table id="admin-schedules-table"><thead><tr><th>Group #</th><th>Schedule / Course</th><th>Category &amp; Level</th><th>Format &amp; Type</th><th>Days &amp; Time</th><th>Teacher / Platform</th><th>Google Meet Link</th><th>Seats (Min/Max)</th><th>Status</th><th>Actions</th></tr></thead><tbody>{% for s in schedules_rows %}<tr data-s-type="{{ s.course_type|lower }}" data-s-cat="{{ s.category|lower }}" data-s-lvl="{{ s.level|upper }}">
      <td><span class="pill" style="background:#28104f;color:#ffde00;font-size:13px;font-weight:900">Group {{ "%02d"|format(s.group_number or 1) }}</span></td>
      <td><strong>{{ s.schedule_label }}</strong><br><small class="muted">{{ s.course_title or 'English course' }}</small></td>
      <td><span class="pill">{{ CATEGORIES.get(s.category, {"name": s.category|title}).name }} · {{ s.level }}</span></td>
      <td>{{ 'Live' if s.course_type == 'live' else ('In-Class' if s.course_type == 'in-class' else 'Online') }}<br><small><strong>{{ '1-to-1 Individual' if s.schedule_kind == 'individual' else 'Group Class' }}</strong></small></td>
      <td>{{ s.days or 'TBD' }}<br><small>{{ s.start_time or 'TBD' }}{% if s.end_time %}–{{ s.end_time }}{% endif %} · Starts {{ s.start_date }}</small></td>
      <td>{{ s.teacher_name or 'Not assigned' }}<br><small>{{ s.classroom or ('Google Meet' if s.course_type == 'live' else 'ELI Biskra') }}</small></td>
      <td>
        {% if s.course_type == 'live' %}
          {% if s.meeting_url %}
            <a class="pill" style="background:#e9f8ef;color:#176b3a;text-decoration:none" href="{{ s.meeting_url }}" target="_blank" rel="noopener">Meet Link Active ↗</a>
          {% else %}
            <span class="pill" style="background:#fff7d6;color:#785d00">Not Added Yet</span>
          {% endif %}
        {% else %}
          <span class="muted">—</span>
        {% endif %}
      </td>
      <td>
        {% if s.schedule_kind == 'individual' %}
          <strong>{{ s.booked }} / 1</strong> <small class="muted">(1-to-1)</small>
        {% else %}
          <strong>{{ s.booked }} / {{ s.capacity }}</strong><br><small class="muted">Min {{ s.min_students or 5 }} · Max {{ s.capacity }}</small>
        {% endif %}
      </td>
      <td>{{ 'Active' if s.active else 'Hidden' }}</td>
      <td><div style="display:flex;gap:6px;flex-wrap:wrap"><a class="btn btn-purple" href="{{url_for('admin_schedules',edit=s.id)}}">{{ 'Edit / Meet Link' if s.course_type == 'live' else 'Edit' }}</a><form method="post"><input type="hidden" name="_csrf_token" value="{{csrf_token_value}}"><input type="hidden" name="action" value="{{'hide' if s.active else 'show'}}"><input type="hidden" name="schedule_id" value="{{s.id}}"><button class="btn" type="submit">{{'Hide' if s.active else 'Show'}}</button></form><form method="post" data-confirm-title="Delete this group schedule?" data-confirm-message="Group {{ '%02d'|format(s.group_number or 1) }} ({{ s.schedule_label }}) will be permanently deleted if it has no student bookings." data-confirm-note="Groups with existing bookings are protected; use Hide instead."><input type="hidden" name="_csrf_token" value="{{csrf_token_value}}"><input type="hidden" name="action" value="delete"><input type="hidden" name="schedule_id" value="{{s.id}}"><button class="btn" type="submit" style="background:#fff0f2;color:#a20a3b">Delete</button></form></div></td>
    </tr>{% endfor %}</tbody></table></div>{% else %}<p class="muted">No schedules have been added yet.</p>{% endif %}</section>

    <script>
      const levelData={{ level_data|tojson }};
      const cat=document.getElementById('schedule-category'),
            level=document.getElementById('schedule-level'),
            kindSelect=document.getElementById('schedule-kind-select'),
            minInput=document.getElementById('min-students-input'),
            maxInput=document.getElementById('max-students-input'),
            minWrap=document.getElementById('group-min-wrap'),
            initialLevel={{ (editing_schedule.level if editing_schedule else '')|tojson }};
      function updateLevels(){
        const values=levelData[cat.value]||[];
        level.innerHTML='';
        if(!values.length){
          const o=document.createElement('option');o.value='';o.textContent='Choose category first';level.appendChild(o);return;
        }
        values.forEach(v=>{
          const o=document.createElement('option');o.value=v;o.textContent=v;if(v===initialLevel)o.selected=true;level.appendChild(o);
        });
      }
      function syncKindCapacity(){
        if(kindSelect.value==='individual'){
          minInput.value=1;
          maxInput.value=1;
          minInput.readOnly=true;
          maxInput.readOnly=true;
          minWrap.style.opacity='0.55';
        } else {
          minInput.readOnly=false;
          maxInput.readOnly=false;
          minWrap.style.opacity='1';
          if(Number(maxInput.value)<=1) maxInput.value=16;
          if(Number(minInput.value)<1) minInput.value=5;
        }
      }
      const courseTypeSelect=document.getElementById('schedule-course-type'),
            meetWrap=document.getElementById('schedule-meet-url-wrap'),
            meetInput=document.getElementById('schedule-meet-url-input');
      function syncMeetVisibility(){
        if(!courseTypeSelect || !meetWrap) return;
        if(courseTypeSelect.value==='live'){
          meetWrap.style.display='';
        } else {
          meetWrap.style.display='none';
          if(meetInput) meetInput.value='';
        }
      }
      if(courseTypeSelect) courseTypeSelect.addEventListener('change',syncMeetVisibility);
      cat.addEventListener('change',updateLevels);
      kindSelect.addEventListener('change',syncKindCapacity);
      updateLevels();
      syncKindCapacity();
      syncMeetVisibility();

      // Instant filter for All Groups & Schedules table
      const fType = document.getElementById('filter-sched-type'),
            fCat = document.getElementById('filter-sched-cat'),
            fLvl = document.getElementById('filter-sched-lvl'),
            sRows = document.querySelectorAll('#admin-schedules-table tbody tr');
      function filterSchedulesTable() {
        const vt = fType ? fType.value : 'all';
        const vc = fCat ? fCat.value : 'all';
        const vl = fLvl ? fLvl.value : 'all';
        sRows.forEach(r => {
          const okT = (vt === 'all' || r.dataset.sType === vt);
          const okC = (vc === 'all' || r.dataset.sCat === vc);
          const okL = (vl === 'all' || r.dataset.sLvl === vl);
          r.style.display = (okT && okC && okL) ? '' : 'none';
        });
      }
      fType?.addEventListener('change', filterSchedulesTable);
      fCat?.addEventListener('change', filterSchedulesTable);
      fLvl?.addEventListener('change', filterSchedulesTable);
    </script>
    """, CATEGORIES=get_all_categories(), COURSE_TYPES=COURSE_TYPES, schedules_rows=schedules_rows,
       csrf_token_value=get_csrf_token(), editing_schedule=editing_schedule,
       level_data={k:course_level_choices(k) for k in get_all_categories()}, weekdays=weekdays,
       active_session_name=get_active_study_session(), all_session_names=get_all_study_sessions())
    return page("Manage Schedules", content)


@app.route("/admin/course/<int:course_id>/curriculum", methods=["GET", "POST"])
@admin_required
def admin_course_curriculum(course_id):
    """Full Admin manager for Coursera/Udemy style chapters and video lessons:
    Add, Edit, Reorder, or Delete Chapters & Lessons, plus support for YouTube/Vimeo links OR direct MP4/WebM video file uploads.
    """
    lesson_video_dir = os.path.join(BASE_DIR, "static", "course_videos")
    os.makedirs(lesson_video_dir, exist_ok=True)

    with get_db() as conn:
        course = conn.execute("SELECT * FROM managed_courses WHERE id=? AND course_type='online' AND deleted=0", (course_id,)).fetchone()
    if not course:
        abort(404)

    if request.method == "POST":
        action = request.form.get("action", "")
        with get_db() as conn:
            if action == "add_chapter":
                title = request.form.get("title", "").strip()[:150]
                if title:
                    max_pos = conn.execute("SELECT COALESCE(MAX(position), -1) + 1 FROM course_chapters WHERE course_id=?", (course_id,)).fetchone()[0]
                    conn.execute("INSERT INTO course_chapters(course_id, title, position) VALUES(?, ?, ?)", (course_id, title, max_pos))
                    conn.commit()
                    flash("Chapter added successfully.", "success")

            elif action == "edit_chapter":
                ch_id = request.form.get("chapter_id", type=int)
                title = request.form.get("title", "").strip()[:150]
                position = request.form.get("position", type=int)
                if ch_id and title:
                    if position is not None:
                        conn.execute("UPDATE course_chapters SET title=?, position=? WHERE id=? AND course_id=?", (title, max(0, position), ch_id, course_id))
                    else:
                        conn.execute("UPDATE course_chapters SET title=? WHERE id=? AND course_id=?", (title, ch_id, course_id))
                    conn.commit()
                    flash("Chapter updated successfully.", "success")

            elif action in {"move_chapter_up", "move_chapter_down"}:
                ch_id = request.form.get("chapter_id", type=int)
                ch_rows = conn.execute("SELECT id FROM course_chapters WHERE course_id=? AND active=1 ORDER BY position, id", (course_id,)).fetchall()
                ch_ids = [r["id"] for r in ch_rows]
                if ch_id in ch_ids:
                    idx = ch_ids.index(ch_id)
                    if action == "move_chapter_up" and idx > 0:
                        ch_ids[idx], ch_ids[idx - 1] = ch_ids[idx - 1], ch_ids[idx]
                    elif action == "move_chapter_down" and idx < len(ch_ids) - 1:
                        ch_ids[idx], ch_ids[idx + 1] = ch_ids[idx + 1], ch_ids[idx]
                    for pos, cid in enumerate(ch_ids):
                        conn.execute("UPDATE course_chapters SET position=? WHERE id=?", (pos, cid))
                    conn.commit()
                    flash("Chapter order updated.", "success")

            elif action == "delete_chapter":
                ch_id = request.form.get("chapter_id", type=int)
                if ch_id:
                    ch_lessons = conn.execute("SELECT video_url FROM course_lessons WHERE chapter_id=?", (ch_id,)).fetchall()
                    for cl in ch_lessons:
                        delete_local_static_file(cl["video_url"])
                    conn.execute("DELETE FROM course_lessons WHERE chapter_id=?", (ch_id,))
                    conn.execute("DELETE FROM course_chapters WHERE id=? AND course_id=?", (ch_id, course_id))
                    conn.commit()
                    flash("Chapter and all its lesson videos permanently removed from database and files.", "info")

            elif action in {"add_lesson", "edit_lesson"}:
                ch_id = request.form.get("chapter_id", type=int)
                lesson_id = request.form.get("lesson_id", type=int)
                title = request.form.get("title", "").strip()[:150]
                description = request.form.get("description", "").strip()[:2000]
                duration_mins = max(1, min(600, request.form.get("duration_mins", type=int) or 10))
                position = request.form.get("position", type=int)

                video_url = None
                uploaded_video = request.files.get("video_file")
                if uploaded_video and uploaded_video.filename:
                    ext = os.path.splitext(secure_filename(uploaded_video.filename))[1].lower()
                    if ext not in {".mp4", ".webm", ".ogg", ".mov", ".m4v"}:
                        flash("Supported video file formats: MP4, WEBM, OGG, MOV, M4V.", "error")
                        return redirect(url_for("admin_course_curriculum", course_id=course_id))
                    stored_v = f"lesson_{course_id}_{uuid.uuid4().hex[:14]}{ext}"
                    uploaded_video.save(os.path.join(lesson_video_dir, stored_v))
                    video_url = url_for("static", filename=f"course_videos/{stored_v}")
                elif request.form.get("remove_lesson_video") == "1":
                    video_url = ""
                else:
                    raw_v_url = request.form.get("video_url", "").strip()
                    if raw_v_url.startswith("/static/"):
                        video_url = raw_v_url
                    else:
                        try:
                            video_url = safe_video_url(raw_v_url) or ""
                        except ValueError as exc:
                            flash(str(exc), "error")
                            return redirect(url_for("admin_course_curriculum", course_id=course_id))

                if action == "add_lesson" and ch_id and title:
                    max_l_pos = conn.execute("SELECT COALESCE(MAX(position), -1) + 1 FROM course_lessons WHERE chapter_id=?", (ch_id,)).fetchone()[0]
                    conn.execute(
                        "INSERT INTO course_lessons(chapter_id, title, video_url, description, duration_mins, position) VALUES(?, ?, ?, ?, ?, ?)",
                        (ch_id, title, video_url or "", description, duration_mins, max_l_pos),
                    )
                    conn.commit()
                    flash("Lesson added successfully.", "success")
                elif action == "edit_lesson" and lesson_id and ch_id and title:
                    prev_lesson = conn.execute("SELECT video_url FROM course_lessons WHERE id=?", (lesson_id,)).fetchone()
                    if prev_lesson and prev_lesson["video_url"] and prev_lesson["video_url"] != (video_url or ""):
                        delete_local_static_file(prev_lesson["video_url"])
                    if position is not None:
                        conn.execute(
                            "UPDATE course_lessons SET chapter_id=?, title=?, video_url=?, description=?, duration_mins=?, position=? WHERE id=?",
                            (ch_id, title, video_url or "", description, duration_mins, max(0, position), lesson_id),
                        )
                    else:
                        conn.execute(
                            "UPDATE course_lessons SET chapter_id=?, title=?, video_url=?, description=?, duration_mins=? WHERE id=?",
                            (ch_id, title, video_url or "", description, duration_mins, lesson_id),
                        )
                    conn.commit()
                    flash("Lesson updated successfully.", "success")

            elif action in {"move_lesson_up", "move_lesson_down"}:
                l_id = request.form.get("lesson_id", type=int)
                ch_id = request.form.get("chapter_id", type=int)
                if l_id and ch_id:
                    l_rows = conn.execute("SELECT id FROM course_lessons WHERE chapter_id=? AND active=1 ORDER BY position, id", (ch_id,)).fetchall()
                    l_ids = [r["id"] for r in l_rows]
                    if l_id in l_ids:
                        idx = l_ids.index(l_id)
                        if action == "move_lesson_up" and idx > 0:
                            l_ids[idx], l_ids[idx - 1] = l_ids[idx - 1], l_ids[idx]
                        elif action == "move_lesson_down" and idx < len(l_ids) - 1:
                            l_ids[idx], l_ids[idx + 1] = l_ids[idx + 1], l_ids[idx]
                        for pos, lid in enumerate(l_ids):
                            conn.execute("UPDATE course_lessons SET position=? WHERE id=?", (pos, lid))
                        conn.commit()
                        flash("Lesson order updated.", "success")

            elif action == "delete_lesson":
                l_id = request.form.get("lesson_id", type=int)
                if l_id:
                    old_l = conn.execute("SELECT video_url FROM course_lessons WHERE id=?", (l_id,)).fetchone()
                    if old_l:
                        delete_local_static_file(old_l["video_url"])
                    conn.execute("DELETE FROM course_lessons WHERE id=?", (l_id,))
                    conn.commit()
                    flash("Lesson and its video file permanently removed from database and files.", "info")
        return redirect(url_for("admin_course_curriculum", course_id=course_id))

    with get_db() as conn:
        chapters = conn.execute("SELECT * FROM course_chapters WHERE course_id=? AND active=1 ORDER BY position, id", (course_id,)).fetchall()
        curriculum = []
        for ch in chapters:
            lessons = conn.execute("SELECT * FROM course_lessons WHERE chapter_id=? AND active=1 ORDER BY position, id", (ch["id"],)).fetchall()
            curriculum.append({"chapter": dict(ch), "lessons": [dict(l) for l in lessons]})

    content = render_template_string("""
    <style>
      .curr-chapter-box{border:1.5px solid #e3d5f4;border-radius:22px;padding:24px;margin:22px 0;background:linear-gradient(180deg,#ffffff 0%,#fcf9ff 100%);box-shadow:0 10px 28px rgba(48,16,91,.06)}
      .curr-chapter-head{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:16px;padding-bottom:14px;border-bottom:1px solid #ede3f8}
      .curr-lesson-card{border:1px solid #e8def5;border-radius:16px;padding:16px 18px;background:#fff;box-shadow:0 4px 14px rgba(48,16,91,.04)}
      .curr-edit-drawer{margin-top:14px;padding:18px;border-radius:16px;background:#f7f2fc;border:1px solid #dfd0f2}
      .curr-order-btn{border:1px solid #dfd2f0;background:#fff;color:#47257A;border-radius:8px;padding:4px 10px;font-size:12px;font-weight:800;cursor:pointer}
      .curr-order-btn:hover:not(:disabled){background:#f1e8fb}
      .curr-order-btn:disabled{opacity:.35;cursor:default}
    </style>

    <section class="hero">
      <div class="kicker">Admin · Full Course Curriculum &amp; Video Manager</div>
      <h1>Manage Chapters &amp; Lessons</h1>
      <p>Course: <strong>{{ course.title }}</strong> ({{ CATEGORIES.get(course.category, {'name': course.category|title}).name }} · Level {{ course.required_level|level_label(course.category) }}+) · Add, edit, reorder, or delete any chapter and lesson.</p>
      <div class="actions" style="display:flex;gap:10px;flex-wrap:wrap">
        <a class="btn btn-purple" href="{{ url_for('admin_managed_courses') }}">← Back to Online Courses</a>
        <a class="btn btn-yellow" href="{{ url_for('admin_managed_courses', edit=course.id) }}" style="color:#25103f">Edit Course Info &amp; Cover Image</a>
        <a class="btn" style="background:rgba(255,255,255,.16);color:#fff;border:1px solid rgba(255,255,255,.32)" href="{{ url_for('online_course_learn', course_id=course.id) }}" target="_blank">Preview Learning Room ↗</a>
      </div>
    </section>

    <section class="card">
      <h2>Add a New Chapter</h2>
      <form method="post" style="display:flex;gap:12px;flex-wrap:wrap;align-items:end">
        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
        <input type="hidden" name="action" value="add_chapter">
        <div class="field" style="flex:1;min-width:280px;margin:0">
          <label>Chapter Title *</label>
          <input name="title" required maxlength="150" placeholder="e.g. Chapter 2: Essential Grammar &amp; Speaking Practice">
        </div>
        <button class="btn btn-yellow" type="submit">Add Chapter →</button>
      </form>
    </section>

    <section class="card">
      <h2>Course Curriculum ({{ curriculum|length }} Chapter{{ 's' if curriculum|length != 1 else '' }})</h2>
      <p class="muted" style="margin-top:4px">Click <strong>Edit Chapter</strong> or <strong>Edit Lesson</strong> on any item below to modify its title, video URL, uploaded video file, description, duration, or order.</p>

      {% if curriculum %}
        {% for item in curriculum %}
          {% set ch_idx = loop.index %}
          <div class="curr-chapter-box">
            <div class="curr-chapter-head">
              <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
                <span class="pill" style="background:#47257A;color:#ffde00">Chapter {{ ch_idx }}</span>
                <h3 style="margin:0;color:#28104f;font-size:20px">{{ item.chapter.title }}</h3>
                <span class="pill">{{ item.lessons|length }} Lesson{{ 's' if item.lessons|length != 1 else '' }}</span>
              </div>

              <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
                <form method="post" style="margin:0;display:inline">
                  <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                  <input type="hidden" name="action" value="move_chapter_up">
                  <input type="hidden" name="chapter_id" value="{{ item.chapter.id }}">
                  <button type="submit" class="curr-order-btn" {% if loop.first %}disabled{% endif %} title="Move Chapter Up">▲ Up</button>
                </form>
                <form method="post" style="margin:0;display:inline">
                  <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                  <input type="hidden" name="action" value="move_chapter_down">
                  <input type="hidden" name="chapter_id" value="{{ item.chapter.id }}">
                  <button type="submit" class="curr-order-btn" {% if loop.last %}disabled{% endif %} title="Move Chapter Down">▼ Down</button>
                </form>
                <button type="button" class="btn btn-purple" style="padding:7px 13px;min-height:34px;font-size:12px" onclick="const el=document.getElementById('edit-chap-{{ item.chapter.id }}'); el.hidden=!el.hidden;">Edit Chapter</button>
                <form method="post" style="margin:0" data-confirm-title="Delete this chapter?" data-confirm-message="{{ item.chapter.title }} and all video lessons inside it will be permanently deleted.">
                  <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                  <input type="hidden" name="action" value="delete_chapter">
                  <input type="hidden" name="chapter_id" value="{{ item.chapter.id }}">
                  <button class="btn" type="submit" style="background:#fff0f2;color:#a20a3b;padding:7px 12px;min-height:34px;font-size:12px">Delete Chapter</button>
                </form>
              </div>
            </div>

            <!-- Inline Edit Chapter Form -->
            <div id="edit-chap-{{ item.chapter.id }}" class="curr-edit-drawer" hidden style="margin-bottom:16px">
              <form method="post" style="display:flex;gap:12px;flex-wrap:wrap;align-items:end">
                <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                <input type="hidden" name="action" value="edit_chapter">
                <input type="hidden" name="chapter_id" value="{{ item.chapter.id }}">
                <div class="field" style="flex:1;min-width:240px;margin:0">
                  <label>Edit Chapter Title *</label>
                  <input name="title" required maxlength="150" value="{{ item.chapter.title }}">
                </div>
                <div class="field" style="width:120px;margin:0">
                  <label>Order (#)</label>
                  <input type="number" name="position" min="0" max="500" value="{{ item.chapter.position }}">
                </div>
                <button class="btn btn-yellow" type="submit" style="min-height:44px">Save Chapter ✓</button>
                <button class="btn" type="button" style="min-height:44px" onclick="document.getElementById('edit-chap-{{ item.chapter.id }}').hidden=true;">Cancel</button>
              </form>
            </div>

            <!-- Lessons List inside Chapter -->
            {% if item.lessons %}
              <div style="display:grid;gap:12px;margin-bottom:18px">
                {% for l in item.lessons %}
                  <div class="curr-lesson-card">
                    <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap">
                      <div style="flex:1;min-width:220px">
                        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
                          <strong style="font-size:15.5px;color:#28104f">{{ l.title }}</strong>
                          <span class="pill">⏱ {{ l.duration_mins }} mins</span>
                          {% if l.video_url %}
                            <span class="pill" style="background:#e9f8ef;color:#176b3a">✓ Video Attached</span>
                          {% else %}
                            <span class="pill" style="background:#fff7d6;color:#785d00">No Video Yet</span>
                          {% endif %}
                        </div>
                        {% if l.description %}
                          <p class="muted" style="margin:6px 0 0;white-space:pre-line">{{ l.description }}</p>
                        {% endif %}
                        {% if l.video_url %}
                          <small class="muted" style="display:block;margin-top:4px;word-break:break-all">🔗 Video: {{ l.video_url }}</small>
                        {% endif %}
                      </div>

                      <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
                        <form method="post" style="margin:0;display:inline">
                          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                          <input type="hidden" name="action" value="move_lesson_up">
                          <input type="hidden" name="chapter_id" value="{{ item.chapter.id }}">
                          <input type="hidden" name="lesson_id" value="{{ l.id }}">
                          <button type="submit" class="curr-order-btn" {% if loop.first %}disabled{% endif %} title="Move Lesson Up">▲</button>
                        </form>
                        <form method="post" style="margin:0;display:inline">
                          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                          <input type="hidden" name="action" value="move_lesson_down">
                          <input type="hidden" name="chapter_id" value="{{ item.chapter.id }}">
                          <input type="hidden" name="lesson_id" value="{{ l.id }}">
                          <button type="submit" class="curr-order-btn" {% if loop.last %}disabled{% endif %} title="Move Lesson Down">▼</button>
                        </form>
                        <button type="button" class="btn btn-purple" style="padding:6px 12px;min-height:32px;font-size:12px" onclick="const el=document.getElementById('edit-lesson-{{ l.id }}'); el.hidden=!el.hidden;">Edit Lesson</button>
                        <form method="post" style="margin:0" data-confirm-title="Delete this lesson?" data-confirm-message="Lesson '{{ l.title }}' will be permanently removed from this chapter.">
                          <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                          <input type="hidden" name="action" value="delete_lesson">
                          <input type="hidden" name="lesson_id" value="{{ l.id }}">
                          <button class="btn" type="submit" style="background:#fff0f2;color:#a20a3b;padding:6px 11px;min-height:32px;font-size:12px">Remove</button>
                        </form>
                      </div>
                    </div>

                    <!-- Inline Edit Lesson Form (Title, Duration, Chapter Move, Video URL or File Upload, Description) -->
                    <div id="edit-lesson-{{ l.id }}" class="curr-edit-drawer" hidden>
                      <form method="post" enctype="multipart/form-data">
                        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
                        <input type="hidden" name="action" value="edit_lesson">
                        <input type="hidden" name="lesson_id" value="{{ l.id }}">
                        <strong style="display:block;margin-bottom:12px;color:#47257A">Edit Lesson: {{ l.title }}</strong>
                        <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:12px">
                          <div class="field" style="margin:0">
                            <label>Lesson Title *</label>
                            <input name="title" required maxlength="150" value="{{ l.title }}">
                          </div>
                          <div class="field" style="margin:0">
                            <label>Duration (minutes)</label>
                            <input type="number" name="duration_mins" min="1" max="600" value="{{ l.duration_mins }}">
                          </div>
                          <div class="field" style="margin:0">
                            <label>Belongs to Chapter</label>
                            <select name="chapter_id">
                              {% for ch_opt in curriculum %}
                                <option value="{{ ch_opt.chapter.id }}" {% if ch_opt.chapter.id == item.chapter.id %}selected{% endif %}>{{ ch_opt.chapter.title }}</option>
                              {% endfor %}
                            </select>
                          </div>
                          <div class="field" style="grid-column:1/3;margin:0">
                            <label>Video URL (YouTube, Vimeo, or direct MP4 link)</label>
                            <input type="text" id="lesson-vurl-{{ l.id }}" name="video_url" value="{{ l.video_url }}" placeholder="https://www.youtube.com/watch?v=... or /static/course_videos/...">
                          </div>
                          <div class="field" style="margin:0">
                            <label>Or Upload Video File (Any size · MP4/WebM)</label>
                            <input type="file" name="video_file" accept=".mp4,.webm,.ogg,.mov,.m4v" style="padding:9px;background:#fff;border:1px solid #d9d0e9;border-radius:10px;width:100%">
                            <input type="hidden" name="remove_lesson_video" id="remove-lesson-video-{{ l.id }}" value="0">
                          </div>
                          {% if l.video_url %}
                          <div class="eli-saved-file-notice" style="grid-column:1/-1;display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;padding:10px 14px;border:1.5px solid #bfe6ce;border-radius:12px;background:#f0fbf4">
                            <span style="font-size:13px;font-weight:850;color:#176b3a">✓ Video attached: <code style="font-size:12px;color:#28104f">{{ l.video_url }}</code></span>
                            <button type="button" class="btn" data-eli-remove-saved="remove-lesson-video-{{ l.id }}" data-eli-clear-path="lesson-vurl-{{ l.id }}" style="padding:6px 12px;min-height:32px;font-size:12px;background:#fff0f2;color:#a20a3b;border:1px solid #ffd8df">Delete Video</button>
                          </div>
                          {% endif %}
                          <div class="field" style="grid-column:1/-1;margin:0">
                            <label>Lesson Description / Notes</label>
                            <textarea name="description" rows="3" maxlength="2000">{{ l.description }}</textarea>
                          </div>
                        </div>
                        <div style="display:flex;gap:10px;margin-top:14px">
                          <button class="btn btn-yellow" type="submit">Save Lesson Changes ✓</button>
                          <button class="btn" type="button" onclick="document.getElementById('edit-lesson-{{ l.id }}').hidden=true;">Cancel</button>
                        </div>
                      </form>
                    </div>
                  </div>
                {% endfor %}
              </div>
            {% else %}
              <p class="muted" style="margin:0 0 16px">No lessons in this chapter yet. Add your first lesson below.</p>
            {% endif %}

            <!-- Add Lesson Form -->
            <form method="post" enctype="multipart/form-data" style="padding:18px;border-radius:16px;background:#f7f2fc;border:1px solid #e4d6f5">
              <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
              <input type="hidden" name="action" value="add_lesson">
              <input type="hidden" name="chapter_id" value="{{ item.chapter.id }}">
              <strong style="display:block;margin-bottom:12px;color:#47257A">Add New Lesson to {{ item.chapter.title }}</strong>
              <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:12px">
                <div class="field" style="margin:0"><label>Lesson Title *</label><input name="title" required maxlength="150" placeholder="e.g. 2.1 Present Simple Masterclass"></div>
                <div class="field" style="margin:0"><label>Duration (minutes)</label><input type="number" name="duration_mins" min="1" max="600" value="12"></div>
                <div class="field" style="margin:0"><label>Video URL (YouTube, Vimeo, or MP4 link)</label><input type="text" name="video_url" placeholder="https://www.youtube.com/watch?v=... or direct MP4 URL"></div>
                <div class="field" style="margin:0"><label>Or Upload Video File from Device (MP4/WebM)</label><input type="file" name="video_file" accept=".mp4,.webm,.ogg,.mov,.m4v" style="padding:9px;background:#fff;border:1px solid #d9d0e9;border-radius:10px;width:100%"></div>
                <div class="field" style="grid-column:1/-1;margin:0"><label>Lesson Description / Notes</label><textarea name="description" rows="2" placeholder="Summary, vocabulary list, or notes for this lesson..."></textarea></div>
              </div>
              <button class="btn btn-purple" style="margin-top:14px;padding:10px 18px;font-size:13.5px" type="submit">Add Lesson →</button>
            </form>
          </div>
        {% endfor %}
      {% else %}
        <p class="muted">No chapters created yet. Add your first chapter above.</p>
      {% endif %}
    </section>
    """, course=course, curriculum=curriculum, CATEGORIES=get_all_categories(), csrf_token_value=get_csrf_token())
    return page(f"{course['title']} · Curriculum", content)
