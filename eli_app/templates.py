"""Shared HTML templates used by public and admin pages."""

BASE = r"""
<!doctype html>
<html lang="en">
<head>
<!-- ELI_SMOOTH_HEAD_START -->
<style id="eliCriticalSmoothCSS">
  html {
    scroll-behavior: smooth;
  }
  /* منع وميض اللوغو أو الأيقونات بحجم كبير قبل تحميل الـ CSS (بأولوية 0 حتى لا يتعارض مع تنسيقات الصفحات) */
  :where(header img, nav img, .navbar img, .topbar img, .admin-header img, .admin-bar img, .sidebar img, .brand img, a.brand img, .logo img, img.logo, img.brand-logo, img.nav-logo, img[src*="logo" i]) {
    max-height: 54px;
    max-width: 220px;
    width: auto;
    height: auto;
    object-fit: contain;
  }
  :where(header svg, nav svg, button svg) {
    max-width: 28px;
    max-height: 28px;
  }
  /* دخول ناعم وسريع للصفحة بدون التأثير على العناصر الثابتة position: fixed */
  @keyframes eliSmoothBodyIn {
    from { opacity: 0; }
    to { opacity: 1; }
  }
  body {
    animation: eliSmoothBodyIn 0.26s cubic-bezier(0.22, 1, 0.36, 1);
  }
  /* شريط تقدم نحيف أعلى الشاشة عند التنقل بين الصفحات */
  #eliTopProgress {
    position: fixed;
    top: 0;
    left: 0;
    width: 0%;
    height: 3px;
    background: linear-gradient(90deg, #6d28d9 0%, #facc15 65%, #a855f7 100%);
    box-shadow: 0 0 10px rgba(250, 204, 21, 0.55);
    z-index: 100000;
    opacity: 0;
    pointer-events: none;
    transition: width 0.35s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.22s ease;
  }
  #eliTopProgress.eli-prog-on {
    opacity: 1;
  }
  /* أنيميشن ظهور ناعم للأقسام أثناء التمرير */
  .eli-reveal-pending {
    opacity: 0;
    transform: translateY(18px);
    will-change: opacity, transform;
  }
  .eli-reveal-visible {
    opacity: 1;
    transform: translateY(0);
    transition: opacity 0.56s cubic-bezier(0.22, 1, 0.36, 1), transform 0.56s cubic-bezier(0.22, 1, 0.36, 1);
    will-change: auto;
  }
  @media (prefers-reduced-motion: reduce) {
    html { scroll-behavior: auto; }
    body { animation: none !important; }
    .eli-reveal-pending, .eli-reveal-visible {
      opacity: 1 !important;
      transform: none !important;
      transition: none !important;
    }
  }
</style>
<!-- ELI_SMOOTH_HEAD_END -->

<meta charset="utf-8">
<meta name="viewport" content="width=1160">
<title>{{ title }} | Eli Institute</title>
<style>
:root {
  --purple: #4d2a87;
  --purple-dark: #28104f;
  --purple-light: #eee7fa;
  --yellow: #ffde00;
  --pink: #f20b59;
  --white: #ffffff;
  --ink: #241a34;
  --muted: #776d86;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: "Segoe UI", Arial, sans-serif;
  color: var(--ink);
  background: #f7f5fb;
}
a { color: inherit; }
.topbar {
  position: sticky;
  top: 0;
  z-index: 1000;
  background: rgba(40, 16, 79, 0.96);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  color: white;
  padding: 14px 5%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  border-bottom: 4px solid var(--yellow);
  box-shadow: 0 10px 30px rgba(24, 8, 48, 0.22);
  transition: padding 0.25s ease, background 0.25s ease, box-shadow 0.25s ease;
}
.topbar.is-scrolled {
  padding: 10px 5%;
  background: rgba(40, 16, 79, 0.98);
  box-shadow: 0 14px 34px rgba(20, 6, 42, 0.32);
}
.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  font-weight: 800;
  letter-spacing: 1px;
}
.brand img {
  width: 72px;
  height: 72px;
  object-fit: contain;
  background: white;
  border-radius: 12px;
  padding: 3px;
}
.brand-name { font-size: 25px; line-height: 1.15; }
.brand-sub { color: #e7dafa; font-size: 14px; margin-top: 6px; letter-spacing: 2px; }
.top-nav { display:flex; align-items:center; justify-content:flex-end; gap:16px; flex-wrap:nowrap; }
.top-link { color: white; text-decoration: none; font-size: 16.5px; font-weight:700; opacity:.96; white-space:nowrap; transition: color .2s, opacity .2s; }
.top-link:hover, .top-link.active { color: var(--yellow); opacity:1; }
.info-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:16px; }
.info-card { background:white; border:1px solid #eee8f7; border-radius:18px; padding:22px; box-shadow:0 8px 24px #30105b0b; transition:transform .22s, box-shadow .22s; }
.info-card:hover { transform:translateY(-5px); box-shadow:0 14px 30px #30105b16; }
.info-icon { width:48px; height:48px; display:grid; place-items:center; border-radius:15px; background:var(--purple-light); font-size:24px; margin-bottom:14px; }
.info-card h3 { margin:0 0 8px; color:var(--purple); }
.info-card p { margin:0; color:var(--muted); font-size:15px; line-height:1.7; }
.page-intro { text-align:center; padding:34px 25px; }
.page-intro p { margin-left:auto; margin-right:auto; }
.contact-link { color:var(--purple); font-weight:700; text-decoration:none; }
@media(max-width:760px) { .topbar { align-items:flex-start; flex-direction:column; } .top-nav { width:100%; justify-content:flex-start; gap:8px 14px; } .top-link { font-size:13px; } .info-grid { grid-template-columns:1fr; } }
main { width: min(1600px, 94%); margin: 38px auto 60px; }
.hero {
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, var(--purple-dark), var(--purple));
  color: white;
  border-radius: 25px;
  padding: clamp(34px, 4.5vw, 76px);
  box-shadow: 0 15px 40px #30105b25;
}
.hero:after {
  content: "";
  position: absolute;
  width: 230px; height: 230px;
  right: -70px; top: -100px;
  border: 24px solid rgba(255, 255, 255, 0.08);
  border-radius: 50%;
  animation: float 7s ease-in-out infinite;
}
.hero h1 { margin: 0 0 18px; font-size: clamp(36px, 5.2vw, 76px); line-height: 1.08; letter-spacing: -1.5px; }
.hero-home { display:grid; grid-template-columns: minmax(0, 0.95fr) minmax(0, 1.6fr); align-items:center; gap:clamp(28px, 4vw, 64px); min-height:520px; background:linear-gradient(110deg, #28104ff2 0%, #4d2a87e8 58%, #4d2a87a8 100%), url("{{ url_for('static', filename='big-ben.jpg') }}") center/cover; }
.hero-home .hero-copy { position:relative; z-index:1; }
.hero-home .hero-visual { position:relative; z-index:1; display:flex; justify-content:center; align-items:center; min-width:0; }
.hero-home .hero-visual img { display:block; width:100%; max-width:780px; height:clamp(360px, 38vw, 620px); object-fit:cover; object-position:center; border-radius:30px; filter:drop-shadow(0 12px 24px #15072655); }
.feature-image { display:block; width:100%; max-height:380px; object-fit:contain; border-radius:16px; }
.image-panel { display:grid; grid-template-columns:minmax(0, .9fr) minmax(0, 1.1fr); align-items:center; gap:24px; }
.image-panel p { font-size:17px; line-height:1.8; color:var(--muted); }
.poster-image { display:block; width:100%; max-height:700px; object-fit:contain; border-radius:10px; }
@media(max-width:650px) { .hero-home { grid-template-columns:1fr; gap:18px; min-height:0; } .hero-home .hero-visual img { width:100%; height:auto; max-height:360px; max-width:100%; object-fit:contain; } .image-panel { grid-template-columns:1fr; } .feature-image { max-height:400px; } }
.hero p { max-width: 700px; font-size: clamp(17px, 1.35vw, 23px); line-height: 1.75; color: #f1eafa; }
.kicker {
  color: var(--yellow); font-size: clamp(13px, 1.05vw, 16px); font-weight: 800;
  letter-spacing: 2px; text-transform: uppercase;
}
.card {
  background: white; border-radius: 20px; padding: 27px;
  margin-top: 22px; box-shadow: 0 8px 28px #30105b0d;
  border: 1px solid #eee8f7;
}
h2 { margin-top: 0; color: var(--purple); }
label { display: block; font-weight: 700; font-size: 14px; margin-bottom: 8px; }
.field { margin-bottom: 20px; }
input[type=text], input[type=tel], input[type=password], select {
  width: 100%; padding: 14px 15px; border: 1px solid #ddd4eb;
  border-radius: 12px; background: white; color: var(--ink);
  font: inherit; outline: none; transition: border .2s, box-shadow .2s;
}
input:focus, select:focus {
  border-color: var(--purple); box-shadow: 0 0 0 3px #4d2a871a;
}
.grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; }
.category {
  display: block; cursor: pointer; border: 2px solid #e9e2f3;
  padding: 18px 12px; text-align: center; border-radius: 17px;
  transition: transform .2s, border .2s, background .2s;
}
.category:hover { transform: translateY(-4px); border-color: var(--purple); }
.category input { accent-color: var(--purple); }
.category .emoji { display: block; font-size: 28px; margin-bottom: 8px; }
.category strong { display: block; color: var(--purple); margin-bottom: 5px; }
.category small { color: var(--muted); }
.btn {
  display: inline-block; border: 0; border-radius: 13px; cursor: pointer;
  padding: 14px 23px; background: var(--pink); color: white;
  text-decoration: none; font-weight: 800; font-size: 15px;
  box-shadow: 0 7px 18px #f20b5925; transition: transform .2s, filter .2s;
}
.btn:hover { transform: translateY(-2px); filter: brightness(1.05); }
.btn-yellow { background: var(--yellow); color: var(--purple-dark); }
.btn-purple { background: var(--purple); }
.full { width: 100%; }
.muted { color: var(--muted); font-size: 13px; line-height: 1.6; }
.pill {
  display: inline-block; border-radius: 100px; padding: 7px 12px;
  background: var(--purple-light); color: var(--purple); font-size: 12px;
  font-weight: 800;
}
.progress-wrap { height: 9px; border-radius: 20px; background: #e9e2f3; overflow: hidden; }
.progress-bar { height: 100%; background: var(--yellow); transition: width .4s; }
.quiz-heading { display:flex; align-items:center; gap:12px; margin-bottom:8px; }
.quiz-heading h2 { margin:0; }
.quiz-intro { margin:8px 0 22px; line-height:1.7; }
.quiz-meta { display:flex; gap:10px; flex-wrap:wrap; align-items:center; }
.quiz-card { background:linear-gradient(145deg,#fff 0%,#fcfaff 100%); border:1px solid #e9e0f5; border-radius:20px; padding:22px; margin:18px 0; box-shadow:0 7px 20px #30105b08; transition:border-color .2s,box-shadow .2s,transform .2s; }
.quiz-card:focus-within { border-color:#b9a0e2; box-shadow:0 10px 26px #4d2a8714; }
.question-title { display:flex; align-items:flex-start; gap:13px; margin:0 0 17px; }
.question-number { flex:0 0 38px; width:38px; height:38px; display:grid; place-items:center; border-radius:13px; background:var(--purple); color:#fff; font-size:15px; font-weight:900; box-shadow:0 5px 12px #4d2a8725; }
.question h3 { font-size:18px; line-height:1.55; margin:3px 0 0; color:var(--purple-dark); }
.options-list { display:grid; gap:10px; }
.option { display:flex; gap:12px; align-items:center; padding:14px 15px; margin:0; border:1px solid #e9e2f3; border-radius:14px; background:#fff; cursor:pointer; transition:background .18s,border-color .18s,transform .18s; font-weight:500; line-height:1.5; }
.option:hover { background:#f7f2ff; border-color:#b9a0e2; transform:translateY(-1px); }
.option:has(input:checked) { background:#f0e8ff; border-color:var(--purple); box-shadow:inset 0 0 0 1px var(--purple); }
.option input { flex:0 0 auto; width:18px; height:18px; accent-color:var(--purple); }
.quiz-submit { margin-top:12px; padding:17px 24px; font-size:16px; }
@media(max-width:650px) { .quiz-card { padding:16px; border-radius:16px; } .question-title { gap:10px; } .question h3 { font-size:16px; } .option { padding:12px; } }
.result-mark {
  width: 76px; height: 76px; border-radius: 24px; margin: 0 auto 18px;
  display: grid; place-items: center; background: var(--yellow);
  color: var(--purple-dark); font-size: 31px; font-weight: 900;
}
.result-level {
  font-size: 44px; font-weight: 900; color: var(--purple);
  margin: 8px 0;
}
.score-track { height: 12px; background: #eee8f7; border-radius: 20px; overflow: hidden; }
.score-fill { height: 100%; background: var(--purple); }
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th, td { padding: 12px 9px; border-bottom: 1px solid #eee8f7; text-align: left; }
th { color: var(--purple); background: #f7f2ff; }
.flash{display:flex;align-items:flex-start;gap:11px;padding:13px 16px;border:1px solid #e7def0;border-radius:14px;background:#f7f4fb;color:#45345b;margin:15px 0;box-shadow:0 5px 16px rgba(45,24,70,.045);font-size:14px;line-height:1.55;animation:flashIn .22s ease-out}.flash-mark{display:grid;place-items:center;flex:0 0 22px;width:22px;height:22px;border-radius:50%;font-size:12px;font-weight:900;background:#e9e0f4;color:#56327e}.flash-success{background:#f0f8f2;border-color:#d6eadb;color:#285b39}.flash-success .flash-mark{background:#d9efdf;color:#26713d}.flash-info{background:#f4f1fa;border-color:#e5dcf1;color:#4d3670}.flash-error{background:#fff0f1;border-color:#f2cbd0;color:#a32336}.flash-error .flash-mark{background:#f9dadd;color:#a32336}@keyframes flashIn{from{opacity:0;transform:translateY(-5px)}to{opacity:1;transform:translateY(0)}}
.footer { text-align: center; color: var(--muted); font-size: 12px; padding: 20px; }
@keyframes float { 0%,100% { transform: translateY(0) rotate(0); } 50% { transform: translateY(15px) rotate(8deg); } }
@keyframes enter { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: translateY(0); } }
main { animation: enter .45s ease-out; }
@media(max-width:650px) {
  .grid { grid-template-columns: 1fr; }
  .hero { padding: 27px 22px; }
  .card { padding: 20px; }
  .topbar { padding: 12px 4%; }
  .brand-name { font-size: 19px; }
  .brand-sub { font-size: 11px; letter-spacing: 1.3px; }
  .brand img { width: 58px; height: 58px; }
  table { display: block; overflow-x: auto; white-space: nowrap; }
}
@media(prefers-reduced-motion:reduce) {
  *, *:before, *:after { animation: none !important; transition: none !important; }
}

/* ELI typography system: one elegant heading face and one readable body face. */
:root {
  --eli-heading-font: Georgia, "Times New Roman", serif;
  --eli-body-font: "Segoe UI", Arial, sans-serif;
}
html, body {
  font-family: var(--eli-body-font) !important;
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
body p, body li, body label, body input, body select, body textarea,
body button, body a, body small, body summary, body th, body td,
body .top-link, body .brand-sub, body .muted, body .kicker,
body .eli-eyebrow, body .eli-home-tag, body .campaign-eyebrow {
  font-family: var(--eli-body-font) !important;
}
body h1, body h2, body h3, body h4, body h5, body h6,
body .page-title, body .section-title, body .eli-section-heading h2,
body .hero h1, body .page-intro h1, body .page-intro h2 {
  font-family: var(--eli-heading-font) !important;
  font-kerning: normal;
  text-wrap: balance;
}
body strong, body b { font-family: inherit; }

/* Responsive polish for ELI: touch-friendly controls, fluid layouts, and readable cards. */
html { -webkit-text-size-adjust: 100%; scroll-behavior: smooth; }
body { min-width: 320px; overflow-wrap: anywhere; }
img, video, iframe { max-width: 100%; }
button, input, select, textarea { font: inherit; }
button, .btn, a { -webkit-tap-highlight-color: transparent; }
button:focus-visible, a:focus-visible, input:focus-visible,
select:focus-visible, textarea:focus-visible {
  outline: 3px solid #ffde00; outline-offset: 3px;
}
textarea { max-width: 100%; resize: vertical; }
input[type=text], input[type=tel], input[type=password], select, textarea {
  min-height: 46px; font-size: 16px;
}
.btn { min-height: 44px; display: inline-flex; align-items: center; justify-content: center; gap: 8px; }
.card, .info-card, .quiz-card { min-width: 0; }
.info-grid > *, .grid > *, .image-panel > *, .hero-home > * { min-width: 0; }

@media (max-width: 900px) {
  main { width: min(100% - 28px, 760px); margin: 24px auto 40px; }
  .topbar { padding: 16px 22px; }
  .top-nav { gap: 10px 16px; }
  .top-link { font-size: 15px; }
  .info-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .hero-home { min-height: 0; }
  .hero-home .hero-visual img { height: auto; max-height: 460px; object-fit: contain; }
}
@media (max-width: 600px) {
  main { width: calc(100% - 24px); margin: 16px auto 28px; }
  .topbar { padding: 12px; gap: 12px; }
  .brand { gap: 9px; letter-spacing: .3px; }
  .brand img { width: 48px; height: 48px; border-radius: 10px; }
  .brand-name { font-size: 17px; }
  .brand-sub { font-size: 10px; letter-spacing: .8px; margin-top: 3px; }
  .top-nav { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); width: 100%; gap: 7px; }
  .top-link { display: block; padding: 10px 9px; border: 1px solid #ffffff24; border-radius: 10px; text-align: center; font-size: 13px; }
  .hero { padding: 24px 18px; border-radius: 19px; }
  .hero h1 { font-size: clamp(30px, 9vw, 42px); line-height: 1.12; letter-spacing: -.7px; }
  .hero p { font-size: 16px; line-height: 1.65; }
  .hero:after { width: 130px; height: 130px; right: -62px; top: -65px; border-width: 18px; }
  .card { padding: 17px; margin-top: 15px; border-radius: 17px; }
  .info-grid, .grid, .image-panel { grid-template-columns: minmax(0, 1fr); }
  .info-card { padding: 18px; }
  .page-intro { padding: 25px 16px; }
  .category { padding: 16px 12px; }
  .btn { width: 100%; padding: 13px 16px; white-space: normal; text-align: center; }
  .quiz-meta { gap: 7px; }
  .quiz-card { padding: 14px; margin: 13px 0; border-radius: 15px; }
  .question-number { flex-basis: 34px; width: 34px; height: 34px; border-radius: 11px; }
  .question h3 { font-size: 16px; line-height: 1.5; }
  .option { align-items: flex-start; padding: 13px 12px; gap: 10px; }
  .option input { margin-top: 3px; width: 20px; height: 20px; }
  .quiz-submit { min-height: 50px; }
  .result-level { font-size: clamp(32px, 9vw, 44px); }
  .result-mark { width: 62px; height: 62px; border-radius: 19px; }
  table { font-size: 12px; }
  th, td { padding: 10px 8px; }
  .footer { padding: 18px 12px; }
  /* Admin question editor: stack controls and keep every field inside the screen. */
  #question-form article { padding: 14px !important; border-radius: 15px !important; }
  #question-form article .field { min-width: 0; }
  #question-form article textarea,
  #question-form article input,
  #question-form article select { width: 100%; min-width: 0; }
  #question-form article .field[style*="display:flex"] { align-items: stretch !important; }
  #question-form article .field[style*="display:flex"] > div { min-width: 0; }
  #question-form article button { min-height: 42px; }
  #question-form > div:last-child { display: grid !important; grid-template-columns: 1fr; }
  #question-form > div:last-child .btn { width: 100%; }
  .eli-confirm-overlay { padding: 12px !important; }
  .eli-confirm-dialog { width: 100% !important; max-width: 380px; padding: 22px 18px 18px !important; }
}
@media (hover: none) {
  .info-card:hover, .category:hover, .btn:hover, .option:hover { transform: none; }
}

/* Course-card image fix: keep thumbnails consistent regardless of source-image proportions. */
.pdf-course-grid{align-items:start;grid-auto-rows:auto}
.pdf-course-card{height:auto;min-height:0;align-self:start}
.pdf-course-card img{display:block;width:100%;height:clamp(140px,16vw,210px);min-height:0;aspect-ratio:16 / 9;object-fit:cover;object-position:center;border-radius:9px;flex:0 0 auto}
@media(max-width:760px){.pdf-course-card img{height:clamp(120px,28vw,180px);aspect-ratio:16 / 9}}
@media(max-width:480px){
 .pdf-course-card{display:grid;grid-template-columns:112px minmax(0,1fr);grid-template-rows:auto 1fr;column-gap:12px;align-items:start}
 .pdf-course-card img{grid-row:1 / span 2;width:112px;height:112px;min-height:0;aspect-ratio:1 / 1;object-fit:cover;object-position:center;border-radius:8px}
}

/* Global Star Ratings, Student Reviews & Anti-Robot Security Styles */
.eli-reviews-showcase {
  margin-top: 28px;
}
.eli-reviews-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 18px;
  flex-wrap: wrap;
  margin-bottom: 24px;
  padding-bottom: 18px;
  border-bottom: 1px solid #eadff4;
}
.eli-rating-badge-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 14px 22px;
  border-radius: 20px;
  background: linear-gradient(135deg, #3b1c66, #5d2d86);
  color: #ffffff;
  box-shadow: 0 10px 26px rgba(71, 37, 122, 0.22);
  border: 2px solid var(--yellow, #ffde00);
}
.eli-rating-big-score {
  font-size: 28px;
  font-weight: 900;
  line-height: 1.1;
  color: #ffffff;
}
.eli-rating-big-score span {
  color: var(--yellow, #ffde00);
}
.eli-rating-badge-box small {
  font-size: 11.5px;
  color: rgba(255, 255, 255, 0.88);
  font-weight: 700;
  margin-top: 4px;
}
.eli-reviews-split {
  display: grid;
  grid-template-columns: minmax(290px, 0.92fr) minmax(0, 1.25fr);
  gap: 24px;
  align-items: start;
}
.eli-review-form-card {
  padding: 24px;
  border-radius: 22px;
  background: #faf7ff;
  border: 1px solid #e5d8f4;
  box-shadow: 0 8px 24px rgba(48, 16, 91, 0.06);
}
/* Interactive Reverse-Order CSS Star Picker (1 to 5 Stars) */
.eli-star-picker {
  display: inline-flex;
  flex-direction: row-reverse;
  justify-content: flex-end;
  gap: 6px;
  margin: 4px 0 16px;
  padding: 8px 14px;
  border-radius: 14px;
  background: #ffffff;
  border: 1px solid #e6daf5;
}
.eli-star-picker input {
  position: absolute;
  opacity: 0;
  pointer-events: none;
}
.eli-star-picker label {
  margin: 0;
  font-size: 30px;
  line-height: 1;
  color: #d6cbe5;
  cursor: pointer;
  transition: color 0.18s ease, transform 0.18s ease;
  user-select: none;
}
.eli-star-picker label:hover,
.eli-star-picker label:hover ~ label,
.eli-star-picker input:checked ~ label {
  color: #ffb800;
  text-shadow: 0 2px 10px rgba(255, 184, 0, 0.35);
}
.eli-star-picker label:hover {
  transform: scale(1.18);
}
.eli-human-check-box {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 11px 14px;
  border-radius: 14px;
  background: #f1e8fb;
  border: 1px solid #dcc8f4;
}
.eli-human-check-box label {
  margin: 0;
  font-size: 13px;
  color: #3b1c66;
  flex: 1;
}
.eli-human-check-box input {
  width: 86px !important;
  min-height: 38px !important;
  padding: 6px 10px !important;
  text-align: center;
  font-weight: 850;
  border-radius: 10px !important;
}
.eli-reviews-list {
  display: grid;
  gap: 14px;
}
.eli-review-item {
  padding: 20px 22px;
  border-radius: 20px;
  background: #ffffff;
  border: 1px solid #e8def5;
  box-shadow: 0 8px 22px rgba(48, 16, 91, 0.05);
}
.eli-review-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 10px;
}
.eli-reviewer-id {
  display: flex;
  align-items: center;
  gap: 11px;
}
.eli-reviewer-avatar {
  width: 40px;
  height: 40px;
  border-radius: 13px;
  background: linear-gradient(135deg, #47257A, #7b4bb0);
  color: var(--yellow, #ffde00);
  display: grid;
  place-items: center;
  font-weight: 900;
  font-size: 16px;
  flex-shrink: 0;
}
.eli-reviewer-id strong {
  display: block;
  color: var(--purple-dark);
  font-size: 15px;
}
.eli-reviewer-id small {
  display: block;
  color: var(--muted);
  font-size: 12px;
  margin-top: 2px;
}
.eli-review-stars {
  color: #ffb800;
  font-size: 17px;
  letter-spacing: 1px;
  font-weight: 900;
  white-space: nowrap;
}
.eli-review-item p {
  margin: 0;
  color: var(--ink);
  font-size: 14.5px;
  line-height: 1.68;
  white-space: pre-line;
}
.eli-review-empty {
  padding: 36px 22px;
  text-align: center;
  border-radius: 20px;
  border: 1px dashed #d5c5eb;
  background: #fcfaff;
}
html[data-theme="dark"] .eli-review-form-card,
html[data-theme="dark"] .eli-review-item,
html[data-theme="dark"] .eli-review-empty {
  background: #361c5c !important;
  border-color: #633c99 !important;
  color: #f8f4ff !important;
}
html[data-theme="dark"] .eli-star-picker {
  background: #281347 !important;
  border-color: #5b358c !important;
}
html[data-theme="dark"] .eli-human-check-box {
  background: #2b1449 !important;
  border-color: #68409e !important;
}
html[data-theme="dark"] .eli-human-check-box label,
html[data-theme="dark"] .eli-reviewer-id strong,
html[data-theme="dark"] .eli-review-item p {
  color: #ffffff !important;
}
@media (max-width: 820px) {
  .eli-reviews-split {
    grid-template-columns: 1fr;
  }
}


  /* ========================================================================== */
  /* LUXURY SILKY-SMOOTH ANIMATIONS & TRANSITIONS (V111)                        */
  /* ========================================================================== */
  @keyframes eliFadeInUp {
    from { opacity: 0; transform: translateY(12px) scale(0.985); }
    to { opacity: 1; transform: translateY(0) scale(1); }
  }
  @keyframes eliModalZoom {
    from { opacity: 0; transform: scale(0.93) translateY(10px); }
    to { opacity: 1; transform: scale(1) translateY(0); }
  }
  @keyframes eliPulseGlow {
    0%, 100% { box-shadow: 0 0 0 0 rgba(255, 222, 0, 0.35); }
    50% { box-shadow: 0 0 0 8px rgba(255, 222, 0, 0); }
  }

  main, .card, .hero, .info-card, table tr {
    animation: eliFadeInUp 0.38s cubic-bezier(0.22, 1, 0.36, 1) both;
  }
  .card:hover, .info-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 16px 40px rgba(40, 16, 79, 0.12);
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.28s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.28s ease;
  }
  .btn, button, a.btn {
    transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.2s cubic-bezier(0.22, 1, 0.36, 1), background 0.2s ease, color 0.2s ease;
  }
  .btn:hover, button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 22px rgba(40, 16, 79, 0.18);
  }
  .btn:active, button:active {
    transform: translateY(0) scale(0.98);
  }
  .admin-confirm-dialog, .eli-search-dialog, .profile-menu-panel, .header-notif-panel {
    animation: eliModalZoom 0.28s cubic-bezier(0.22, 1, 0.36, 1) both !important;
  }
  input, select, textarea {
    transition: border-color 0.2s ease, box-shadow 0.2s ease, background 0.2s ease;
  }
  input:focus, select:focus, textarea:focus {
    border-color: #5d2d86 !important;
    box-shadow: 0 0 0 4px rgba(93, 45, 134, 0.14) !important;
  }


  /* Distinct Luxury Royal-Purple & Gold Level Requirement Notice Card */
  .eli-united-notice.is-level_warning {
    background: linear-gradient(135deg, #28104f 0%, #47257A 62%, #5f319e 100%) !important;
    color: #ffffff !important;
    border: 2px solid #ffde00 !important;
    box-shadow: 0 22px 52px rgba(40, 16, 79, 0.34), 0 0 0 4px rgba(255, 222, 0, 0.16) !important;
  }
  .eli-united-notice.is-level_warning .eli-notice-tag {
    background: #ffde00 !important;
    color: #28104f !important;
    font-weight: 950 !important;
  }
  .eli-united-notice.is-level_warning strong {
    color: #ffde00 !important;
    font-size: 16.5px !important;
  }
  .eli-united-notice.is-level_warning p {
    color: rgba(255, 255, 255, 0.94) !important;
    font-size: 14px !important;
  }
  .eli-united-notice.is-level_warning .eli-notice-close {
    color: #ffde00 !important;
  }


/* Force desktop horizontal layout on mobile viewports */
html, body { min-width: 980px !important; overflow-x: auto !important; }
header, nav, .navbar, .topbar { flex-wrap: nowrap !important; white-space: nowrap !important; }
.profile-dropdown, .dropdown-menu, [class*="profile"] [class*="menu"], [class*="dropdown"] {
    min-width: max-content !important;
    max-height: none !important;
    overflow: visible !important;
}

/* Force desktop horizontal layout on mobile viewports */
html, body { min-width: 980px !important; overflow-x: auto !important; }
header, nav, .navbar, .topbar { flex-wrap: nowrap !important; white-space: nowrap !important; }
.profile-dropdown, .dropdown-menu, [class*="profile"] [class*="menu"], [class*="dropdown"] {
    min-width: max-content !important;
    max-height: none !important;
    overflow: visible !important;
}

/* 1. Keep rating stars gold/yellow in Dark Mode */
html.dark .star, html.dark .stars, html.dark [class*="star"], html.dark [class*="rating"],
[data-theme="dark"] .star, [data-theme="dark"] .stars, [data-theme="dark"] [class*="star"], [data-theme="dark"] [class*="rating"] {
    color: #facc15 !important;
    -webkit-text-fill-color: #facc15 !important;
}
html.dark [class*="rating"] span, html.dark [class*="rating"] i, html.dark [class*="rating"] svg,
[data-theme="dark"] [class*="rating"] span, [data-theme="dark"] [class*="rating"] i, [data-theme="dark"] [class*="rating"] svg {
    color: #facc15 !important;
    fill: #facc15 !important;
}

/* 2. Restore subtle Big Ben architecture watermark across the entire Welcome hero background */
.hero, .hero-section, .hero-banner, section.hero {
    position: relative !important;
    background-image:
        linear-gradient(125deg, rgba(43, 18, 92, 0.86) 0%, rgba(74, 31, 148, 0.80) 55%, rgba(58, 22, 118, 0.88) 100%),
        url("/static/big-ben.jpg") !important;
    background-size: cover !important;
    background-position: center right !important;
    background-repeat: no-repeat !important;
}

/* Full-width subtle Big Ben background behind Welcome section */
.hero-wrap, .hero-card, .welcome-hero {
    position: relative !important;
    background:
        linear-gradient(120deg, rgba(45, 20, 95, 0.62) 0%, rgba(72, 30, 145, 0.54) 50%, rgba(55, 20, 115, 0.65) 100%),
        url("/static/big-ben.jpg") center right / cover no-repeat !important;
}

/* Full-width Big Ben architectural background behind Welcome section */
.hero-section, .hero-banner, .hero-card {
    background-color: #2e1363 !important;
    background-image:
        linear-gradient(120deg, rgba(43, 18, 92, 0.62) 0%, rgba(74, 31, 148, 0.54) 52%, rgba(55, 20, 115, 0.65) 100%),
        url("/static/big-ben.jpg") !important;
    background-size: cover !important;
    background-position: center right !important;
    background-repeat: no-repeat !important;
}


/* Restore rich ELI purple + visible Big Ben architecture behind Welcome */
.hero-section, .hero-banner, .hero-card, section.hero {
    position: relative !important;
    background-color: #361672 !important;
    background-image:
        linear-gradient(125deg, rgba(43, 18, 92, 0.48) 0%, rgba(74, 31, 148, 0.38) 50%, rgba(54, 22, 114, 0.46) 100%),
        url("/static/big-ben.jpg") !important;
    background-size: cover !important;
    background-position: left center !important;
    background-repeat: no-repeat !important;
}


/* Lock all black & yellow text colors across Dark Mode */
html.dark [style*="#000"], html.dark [style*="rgb(0, 0, 0)"],
html.dark [style*="#111"], html.dark [style*="#0f172a"], html.dark [style*="#1e1b4b"],
html.dark .btn-yellow, html.dark [class*="yellow"] *, html.dark button[style*="yellow"],
body.dark [style*="#000"], body.dark [style*="rgb(0, 0, 0)"],
body.dark .btn-yellow, body.dark [class*="yellow"] *,
[data-theme="dark"] [style*="#000"], [data-theme="dark"] [style*="rgb(0, 0, 0)"],
[data-theme="dark"] .btn-yellow, [data-theme="dark"] [class*="yellow"] * {
    color: #111827 !important;
    -webkit-text-fill-color: #111827 !important;
}

html.dark [style*="#facc15"], html.dark [style*="#eab308"], html.dark [style*="#fbbf24"],
html.dark [style*="#ffd700"], html.dark [style*="#ffe600"], html.dark [style*="#f59e0b"],
html.dark [style*="250, 204, 21"], html.dark [style*="234, 179, 8"], html.dark [style*="251, 191, 36"],
html.dark .text-yellow, html.dark .yellow-text, html.dark .gold-text, html.dark .accent-yellow,
html.dark .hero-eyebrow, html.dark .hero-badge, html.dark .hero-kicker, html.dark .hero-pill,
html.dark .eyebrow, html.dark .section-eyebrow, html.dark .badge-yellow, html.dark .kicker,
body.dark [style*="#facc15"], body.dark [style*="#eab308"], body.dark [style*="#fbbf24"],
body.dark .text-yellow, body.dark .yellow-text, body.dark .gold-text, body.dark .accent-yellow,
body.dark .hero-eyebrow, body.dark .hero-badge, body.dark .hero-kicker, body.dark .hero-pill,
[data-theme="dark"] [style*="#facc15"], [data-theme="dark"] [style*="#eab308"], [data-theme="dark"] [style*="#fbbf24"],
[data-theme="dark"] .text-yellow, [data-theme="dark"] .yellow-text, [data-theme="dark"] .gold-text, [data-theme="dark"] .accent-yellow,
[data-theme="dark"] .hero-eyebrow, [data-theme="dark"] .hero-badge, [data-theme="dark"] .hero-kicker, [data-theme="dark"] .hero-pill {
    color: #facc15 !important;
    -webkit-text-fill-color: #facc15 !important;
}

html.dark [data-eli-lock-color],
body.dark [data-eli-lock-color],
[data-theme="dark"] [data-eli-lock-color] {
    color: var(--eli-locked-color) !important;
    -webkit-text-fill-color: var(--eli-locked-color) !important;
}


<script>
(function() {
  function isYellowRGB(r, g, b) {
    return r >= 180 && g >= 140 && b <= 110 && (r - b) >= 90;
  }
  function isBlackOrPureDark(r, g, b) {
    return r <= 35 && g <= 35 && b <= 45;
  }
  function isLightBackground(el) {
    let cur = el;
    while (cur && cur !== document.documentElement) {
      const bg = getComputedStyle(cur).backgroundColor;
      const m = bg && bg.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?/);
      if (m && (m[4] === undefined || parseFloat(m[4]) > 0.4)) {
        const r = +m[1], g = +m[2], b = +m[3];
        // Yellow or white surface
        if ((r >= 200 && g >= 170) || (r >= 235 && g >= 235 && b >= 235)) return true;
        return false;
      }
      cur = cur.parentElement;
    }
    return false;
  }
  function snapshotOriginalColors() {
    const html = document.documentElement;
    const body = document.body;
    const wasDark = html.classList.contains('dark') || body.classList.contains('dark') || html.getAttribute('data-theme') === 'dark';
    if (wasDark) return; // Only snapshot in light mode
    document.querySelectorAll('h1,h2,h3,h4,h5,h6,p,span,a,button,label,li,div,strong,em,small').forEach(el => {
      if (el.children.length > 0 && !el.textContent.trim()) return;
      const cs = getComputedStyle(el);
      const m = cs.color && cs.color.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);
      if (!m) return;
      const r = +m[1], g = +m[2], b = +m[3];
      if (isYellowRGB(r, g, b)) {
        el.setAttribute('data-eli-lock-color', 'yellow');
        el.style.setProperty('--eli-locked-color', cs.color);
      } else if (isBlackOrPureDark(r, g, b) || (r <= 60 && g <= 60 && b <= 75 && isLightBackground(el))) {
        el.setAttribute('data-eli-lock-color', 'black');
        el.style.setProperty('--eli-locked-color', cs.color);
      }
    });
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', snapshotOriginalColors);
  } else {
    snapshotOriginalColors();
  }
  // Also re-snapshot whenever light mode is restored
  new MutationObserver(() => snapshotOriginalColors()).observe(document.documentElement, { attributes: true, attributeFilter: ['class', 'data-theme'] });
})();
</script>

<style id="eli-dark-mode-color-lock">
/* Preserve yellow eyebrows/titles/accents & black button/card text in Dark Mode without touching layout */
html.dark [style*="#facc15"], html.dark [style*="#eab308"], html.dark [style*="#fbbf24"],
html.dark [style*="#ffd700"], html.dark [style*="#ffe600"], html.dark [style*="#f59e0b"],
html.dark [style*="250, 204, 21"], html.dark [style*="234, 179, 8"], html.dark [style*="251, 191, 36"],
html.dark .hero-eyebrow, html.dark .hero-badge, html.dark .hero-kicker, html.dark .hero-pill,
html.dark .page-eyebrow, html.dark .section-eyebrow, html.dark .eyebrow, html.dark .kicker,
html.dark [class*="eyebrow"], html.dark [class*="kicker"], html.dark [class*="tagline"],
html.dark .text-yellow, html.dark .yellow-text, html.dark .gold-text, html.dark .accent-yellow,
body.dark [style*="#facc15"], body.dark [style*="#eab308"], body.dark [style*="#fbbf24"],
body.dark [class*="eyebrow"], body.dark [class*="kicker"], body.dark [class*="tagline"],
[data-theme="dark"] [style*="#facc15"], [data-theme="dark"] [style*="#eab308"], [data-theme="dark"] [style*="#fbbf24"],
[data-theme="dark"] [class*="eyebrow"], [data-theme="dark"] [class*="kicker"], [data-theme="dark"] [class*="tagline"] {
    color: #facc15 !important;
    -webkit-text-fill-color: #facc15 !important;
}

html.dark [style*="#000"], html.dark [style*="rgb(0, 0, 0)"],
html.dark [style*="#111"], html.dark [style*="#0f172a"], html.dark [style*="#1e1b4b"],
html.dark .btn-yellow, html.dark [class*="yellow"] *,
body.dark [style*="#000"], body.dark [style*="rgb(0, 0, 0)"], body.dark .btn-yellow,
[data-theme="dark"] [style*="#000"], [data-theme="dark"] [style*="rgb(0, 0, 0)"], [data-theme="dark"] .btn-yellow {
    color: #111827 !important;
    -webkit-text-fill-color: #111827 !important;
}

/* === ELI Seamless Header & Logo Merge === */
main, .container, .page-shell, .content-wrap {
  padding-top: 0 !important;
  margin-top: 0 !important;
}
.hero, .hero-home, section.hero {
  margin-top: 0 !important;
  border-top-left-radius: 0 !important;
  border-top-right-radius: 0 !important;
  border-top: none !important;
}
.brand img {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 0 !important;
  border-radius: 0 !important;
}
/* === End ELI Seamless Header & Logo Merge === */

/* === ELI Full-Width Layout === */
html, body {
  overflow-x: hidden !important;
}
main, .container, .page-shell, .content-wrap, .wrap, .hero, .hero-home, section.hero, main > section {
  max-width: 100% !important;
  width: 100% !important;
  margin-left: 0 !important;
  margin-right: 0 !important;
  padding-left: 0 !important;
  padding-right: 0 !important;
  border-radius: 0 !important;
}
.hero, .hero-home, section.hero {
  padding-left: clamp(20px, 5vw, 72px) !important;
  padding-right: clamp(20px, 5vw, 72px) !important;
}
/* === End ELI Full-Width Layout === */
</style>

<style id="eli-profile-panel-scroll">
#eli-profile-menu .profile-menu-panel {
    max-height: min(72vh, 460px) !important;
    overflow-y: auto !important;
    overflow-x: hidden !important;
    overscroll-behavior: contain !important;
    -webkit-overflow-scrolling: touch !important;
    scrollbar-width: thin;
}
</style>


<script>/* ELI: Enforce English & Light Mode Defaults */(function(){var LS=window.localStorage,q="",pL="",pT="";try{q=(new URLSearchParams(location.search).get("lang")||"").toLowerCase();}catch(e){}try{pL=(LS.getItem("eli_default_v1_lang")||"").toLowerCase();}catch(e){}if(q==="ar"||q==="en"){pL=q;try{LS.setItem("eli_default_v1_lang",pL);}catch(e){}}var lang=(pL==="ar")?"ar":"en";document.documentElement.setAttribute("lang",lang);document.documentElement.setAttribute("dir",lang==="ar"?"rtl":"ltr");try{LS.setItem("lang",lang);LS.setItem("eli_lang",lang);}catch(e){}document.cookie="lang="+lang+"; path=/; max-age=31536000";document.cookie="eli_lang="+lang+"; path=/; max-age=31536000";try{pT=(LS.getItem("eli_default_v1_theme")||"").toLowerCase();}catch(e){}var theme=(pT==="dark")?"dark":"light";function setT(v){document.documentElement.setAttribute("data-theme",v);document.documentElement.classList.toggle("dark",v==="dark");document.documentElement.classList.toggle("light",v==="light");if(document.body)document.body.classList.toggle("dark",v==="dark");try{LS.setItem("theme",v);LS.setItem("eli_theme",v);LS.setItem("eli_theme_v2",v);}catch(e){}}setT(theme);var uT=false;function enf(){if(!uT&&theme==="light")setT("light");}document.addEventListener("DOMContentLoaded",function(){enf();setTimeout(enf,150);});document.addEventListener("click",function(e){var gi=e.target&&e.target.closest?e.target.closest(".eli-globe-item, button[data-lang], a[data-lang]"):null;if(gi){var l=(gi.getAttribute("data-target")||gi.getAttribute("data-lang")||"").toLowerCase();if(l==="ar"||l==="en"){try{LS.setItem("eli_default_v1_lang",l);}catch(err){}}}var tb=e.target&&e.target.closest?e.target.closest("#eliThemeFloat, [data-theme-toggle]"):null;if(tb){uT=true;[120,600].forEach(function(ms){setTimeout(function(){var isD=document.documentElement.getAttribute("data-theme")==="dark"||document.documentElement.classList.contains("dark");theme=isD?"dark":"light";try{LS.setItem("eli_default_v1_theme",theme);}catch(err){}},ms);});}},true);})();</script>
{% if eli_show_promo_bubble is defined and not eli_show_promo_bubble() %}
<style id="eliPromoForceHideServer">
  html body #eliPromoBubble#eliPromoBubble#eliPromoBubble,
  html body #eliPromoCard,
  .eli-promo-bubble {
    display: none !important;
    visibility: hidden !important;
    opacity: 0 !important;
    pointer-events: none !important;
  }
</style>
<script>window.__ELI_HIDE_PROMO = true;</script>
{% endif %}
</head>
<body>
<div class="eli-scroll-progress" id="eli-scroll-progress" aria-hidden="true"></div>
<header class="topbar">
  <a class="brand notranslate" translate="no" dir="ltr" href="{{ url_for('home') }}" aria-label="ELI Institute home" style="text-decoration:none;color:inherit;flex-shrink:0">
    <img src="{{ url_for('static', filename='eli-logo.png') }}"
         alt="Eli Institute logo"
         onerror="this.style.display='none'">
    <div>
      <div class="brand-name">ELI INSTITUTE</div>
      <div class="brand-sub">Beyond Imagination</div>
    </div>
  </a>
  <nav class="top-nav" aria-label="Main navigation">
    <a class="top-link {% if request.endpoint == 'home' %}active{% endif %}" href="{{ url_for('home') }}">Home</a>
    <a class="top-link {% if request.endpoint == 'courses' %}active{% endif %}" href="{{ url_for('courses') }}">Courses</a>
    <a class="top-link {% if request.endpoint == 'placement_test_page' %}active{% endif %}" href="{{ url_for('placement_test_page') }}">Test</a>
    <a class="top-link {% if request.endpoint == 'news_events' %}active{% endif %}" href="{{ url_for('news_events') }}">Events</a>
    <a class="top-link {% if request.endpoint == 'contact' %}active{% endif %}" href="{{ url_for('contact') }}">Contact Us</a>

    <div class="header-actions-group">
      <!-- Sleek Dual-Pill Language Switcher in Header (EN | عربي) -->
      <div class="header-lang-pill notranslate" translate="no" id="eli-lang-toggle" role="group" aria-label="Language switcher">
        <button type="button" class="lang-seg is-active" data-set-lang="en" onclick="window.eliSetLanguage && window.eliSetLanguage('en', event)" title="English">EN</button>
        <button type="button" class="lang-seg" data-set-lang="ar" onclick="window.eliSetLanguage && window.eliSetLanguage('ar', event)" title="العربية">عربي</button>
      </div>

      <!-- Compact Search Icon Button in Header -->
      <button class="header-search-btn" id="eli-search-trigger" type="button" aria-label="Search ELI Institute" aria-expanded="false" title="Search courses, levels & schedules">
        <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <circle cx="11" cy="11" r="7"></circle>
          <line x1="20" y1="20" x2="16.35" y2="16.35"></line>
        </svg>
      </button>

      <!-- Compact Profile Dropdown Menu + Small Teacher Icon Badge Directly Underneath -->
      <div class="profile-menu-stack" style="display:inline-flex;flex-direction:column;align-items:center;gap:4px;position:relative">
      <div class="profile-menu" id="eli-profile-menu">
        <button class="profile-menu-trigger" id="profile-menu-trigger" type="button" aria-haspopup="true" aria-expanded="false">
          <span class="profile-avatar" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
              <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
              <circle cx="12" cy="7" r="4"></circle>
            </svg>
          </span>
          <span class="profile-label">{% if admin_logged_in %}Admin{% elif teacher_logged_in %}Teacher{% elif student_logged_in %}Account{% else %}Profile{% endif %}</span>
          <span class="profile-status-dot {% if admin_logged_in or teacher_logged_in or student_logged_in %}is-online{% endif %}" aria-hidden="true"></span>
          <svg class="profile-chevron" viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <polyline points="6 9 12 15 18 9"></polyline>
          </svg>
        </button>

        <div class="profile-menu-panel" role="menu">
          {% if admin_logged_in %}
            <div class="profile-menu-heading" style="background:linear-gradient(135deg,#28104f,#47257A);color:#fff;border-radius:14px;padding:12px 14px;margin-bottom:8px">
              <span class="profile-menu-kicker" style="color:#ffde00">🛡️ ELI ADMINISTRATION</span>
              <strong style="color:#fff;display:block">Admin Control Panel</strong>
              <small style="color:rgba(255,255,255,.85)">Signed in as Admin</small>
            </div>
            <a role="menuitem" href="{{ url_for('admin') }}"><span style="background:#f3ebfc;color:#47257A">👥</span><span><b>Students &amp; Groups Dashboard</b><small>All students, groups &amp; waiting list</small></span></a>
            <a role="menuitem" href="{{ url_for('admin_certificates') }}"><span style="background:#fff7d6;color:#785d00">🎓</span><span><b>Certificate Maker &amp; Studio</b><small>Design, print &amp; email student certificates</small></span></a>
            <a role="menuitem" href="{{ url_for('admin_schedules') }}"><span style="background:#e0f2fe;color:#0369a1">📅</span><span><b>Manage Groups &amp; Schedules</b><small>Add/edit group numbers &amp; times</small></span></a>
            <a role="menuitem" href="{{ url_for('admin_managed_courses') }}"><span style="background:#fef3c7;color:#92400e">📚</span><span><b>Manage Online Courses</b><small>Courses, chapters &amp; video lessons</small></span></a>
            <a role="menuitem" href="{{ url_for('admin_course_page_cards') }}"><span style="background:#e9f8ef;color:#176b3a">🎓</span><span><b>Manage Course Categories</b><small>Adults, Teens, Kids &amp; custom cards</small></span></a>
            <a role="menuitem" href="{{ url_for('admin_contact_settings') }}"><span style="background:#fce7f3;color:#9d174d">📍</span><span><b>Manage Contact Us &amp; FAQs</b><small>Address, phones, map, FAQs &amp; inquiries</small></span></a>
            <a role="menuitem" href="{{ url_for('admin_legal_settings') }}"><span style="background:#f3ebfc;color:#47257A">⚖️</span><span><b>Terms &amp; Privacy Policy</b><small>Edit bilingual legal &amp; privacy page</small></span></a>
            <a role="menuitem" href="{{ url_for('admin_site_content') }}"><span style="background:#ede9fe;color:#5b21b6">🏛️</span><span><b>Manage About &amp; Site Texts</b><small>Edit Hero, About ELI &amp; Footer offers</small></span></a>
<a role="menuitem" href="/admin/chatbot">Chatbot Manager</a>
            <a role="menuitem" href="{{ url_for('admin_notification_templates') }}"><span style="background:#dcfce7;color:#166534">✉️</span><span><b>Automated Messages &amp; Emails</b><small>Control &amp; edit all student notifications</small></span></a>
            <a role="menuitem" href="{{ url_for('admin_teachers') }}"><span style="background:#fef9c3;color:#854d0e">👨‍🏫</span><span><b>Manage Teachers &amp; Table</b><small>Organized teachers table, groups &amp; button</small></span></a>
            <a role="menuitem" href="{{ url_for('admin_chargily_settings') }}"><span style="background:#fef3c7;color:#92400e">💳</span><span><b>Chargily Pay (Edahabia &amp; Visa)</b><small>Online payment gateway &amp; API keys</small></span></a>
            <a role="menuitem" href="{{ url_for('admin_questions') }}"><span style="background:#fff7d6;color:#785d00">📝</span><span><b>Edit Placement Test Questions</b><small>Reading, Listening &amp; Speaking</small></span></a>
            <a role="menuitem" href="{{ url_for('admin_news') }}"><span style="background:#ffedd5;color:#9a3412">📣</span><span><b>Manage News &amp; Events</b><small>Publish announcements &amp; videos</small></span></a>
            <a role="menuitem" href="{{ url_for('admin_homepage') }}"><span style="background:#f1f5f9;color:#334155">⚙️</span><span><b>Site &amp; Courses Hub</b><small>Video, countdown &amp; SMTP email</small></span></a>
            <a role="menuitem" href="{{ url_for('admin_change_password') }}"><span style="background:#fef2f2;color:#991b1b">🔐</span><span><b>Change Admin Password</b><small>Update security credentials</small></span></a>
            <div class="profile-menu-divider"></div>
            <button class="profile-theme-toggle" type="button" id="profile-theme-toggle"><span style="background:#f3ebfc;color:#47257A">🌙</span><span><b>Dark Mode</b><small id="theme-status">Switch appearance</small></span><span class="theme-switch"><i></i></span></button>
            <form method="post" action="{{ url_for('admin_logout') }}" style="margin:6px 0 0">
              <input type="hidden" name="_csrf_token" value="{{ session.get('_csrf_token', '') }}">
              <button type="submit" class="profile-logout" style="width:100%;border:0;background:transparent;text-align:left;display:flex;align-items:center;gap:12px;padding:10px 12px;border-radius:12px;cursor:pointer;font:inherit"><span style="background:#fff0f2;color:#a20a3b">🚪</span><span><b>Log Out of Admin</b><small style="display:block;font-size:11px;opacity:.8">Sign out securely</small></span></button>
            </form>
          {% elif teacher_logged_in %}
            <div class="profile-menu-heading" style="background:linear-gradient(135deg,#1e1b4b,#47257A);color:#fff;border-radius:14px;padding:12px 14px;margin-bottom:8px">
              <span class="profile-menu-kicker" style="color:#ffde00">👨‍🏫 ELI TEACHER WORKSPACE</span>
              <strong style="color:#fff;display:block">{{ teacher_user.full_name if teacher_user else 'ELI Instructor' }}</strong>
              <small style="color:rgba(255,255,255,.85)">{{ teacher_user.specialization if teacher_user else 'Signed in as Teacher' }}</small>
            </div>
            <a role="menuitem" href="{{ url_for('teacher_portal') }}"><span style="background:#f3ebfc;color:#47257A">👨‍🏫</span><span><b>Teacher Workspace</b><small>Groups, students &amp; live links</small></span></a>
            <a role="menuitem" href="{{ url_for('courses') }}"><span>🎓</span><span><b>Browse All Courses</b><small>View public programs &amp; levels</small></span></a>
            <div class="profile-menu-divider"></div>
            <button class="profile-theme-toggle" type="button" id="profile-theme-toggle"><span style="background:#f3ebfc;color:#47257A">🌙</span><span><b>Dark Mode</b><small id="theme-status">Switch appearance</small></span><span class="theme-switch"><i></i></span></button>
            <a role="menuitem" class="profile-logout" href="{{ url_for('teacher_logout') }}"><span>🚪</span><span><b>Log Out of Teacher Portal</b><small>Sign out securely</small></span></a>
          {% elif student_logged_in %}
            <div class="profile-menu-heading">
              <span class="profile-menu-kicker">ELI STUDENT PORTAL</span>
              <strong>My Learning Space</strong>
              <small>Signed in · Active Student</small>
            </div>
            <a role="menuitem" href="{{ url_for('student_account') }}"><span style="background:#f3ebfc;color:#47257A">📊</span><span><b>Dashboard</b><small>Overview &amp; activity</small></span></a>
            <a role="menuitem" href="{{ url_for('student_account') }}#my-profile"><span>👤</span><span><b>My Profile</b><small>Personal information</small></span></a>
            <a role="menuitem" href="{{ url_for('student_account') }}#my-test-results"><span>📊</span><span><b>My Test Results</b><small>Scores &amp; English levels</small></span></a>
            <a role="menuitem" href="{{ url_for('student_account') }}#my-courses"><span>🎓</span><span><b>My Courses</b><small>Online learning &amp; videos</small></span></a>
            <a role="menuitem" href="{{ url_for('student_account') }}#my-bookings"><span>🗓</span><span><b>My Schedules</b><small>Live &amp; In-Class bookings</small></span></a>
            <div class="profile-menu-divider"></div>
            <button class="profile-theme-toggle" type="button" id="profile-theme-toggle"><span style="background:#f3ebfc;color:#47257A">🌙</span><span><b>Dark Mode</b><small id="theme-status">Switch appearance</small></span><span class="theme-switch"><i></i></span></button>
            <a role="menuitem" href="{{ url_for('student_profile_edit') }}"><span style="background:#e0f2fe;color:#0369a1">⚙️</span><span><b>Account Settings</b><small>Edit account details</small></span></a>
            <a role="menuitem" class="profile-logout" href="{{ url_for('student_logout') }}"><span>🚪</span><span><b>Log Out</b><small>Sign out securely</small></span></a>
          {% else %}
            <div class="profile-menu-heading">
              <span class="profile-menu-kicker">WELCOME TO ELI</span>
              <strong>Student Portal &amp; Tools</strong>
              <small>Access features, theme &amp; courses</small>
            </div>
            <a role="menuitem" href="{{ url_for('student_login') }}"><span>🔑</span><span><b>Log In</b><small>Sign in to your account</small></span></a>
            <a role="menuitem" href="{{ url_for('courses') }}"><span style="background:#fff7d6;color:#785d00">✨</span><span><b>Register for a Course</b><small>Choose your path &amp; enroll</small></span></a>
            <div class="profile-menu-divider"></div>
            <div class="profile-menu-section-label">Quick Features</div>
            <button class="profile-theme-toggle" type="button" id="profile-theme-toggle"><span style="background:#f3ebfc;color:#47257A">🌙</span><span><b>Dark Mode</b><small id="theme-status">Switch appearance</small></span><span class="theme-switch"><i></i></span></button>
            <a role="menuitem" href="{{ url_for('placement_test_page') }}"><span>📝</span><span><b>Placement Test</b><small>Discover your English level</small></span></a>
            <a role="menuitem" href="{{ url_for('courses') }}"><span>🎓</span><span><b>Browse All Courses</b><small>Kids, Teens &amp; Adults (A0–C1)</small></span></a>
            <a role="menuitem" href="{{ url_for('schedules') }}"><span>🗓</span><span><b>Class Schedules</b><small>View available group &amp; 1-to-1 times</small></span></a>
            <a role="menuitem" href="{{ url_for('contact') }}"><span>📍</span><span><b>Help &amp; Location</b><small>Find Elibiskra &amp; contact staff</small></span></a>
            {% if teacher_portal_cfg is not defined or teacher_portal_cfg.show_teacher_button != 0 %}
            <div class="profile-menu-divider"></div>
            <a role="menuitem" href="{{ url_for('teacher_portal') }}" style="padding:7px 11px;border-radius:11px;background:#faf6ff;border:1px dashed #d7c4f0;margin-top:2px">
              <span style="width:28px;height:28px;flex:0 0 28px;border-radius:9px;background:#28104f;color:#ffde00;font-size:13px">👨‍🏫</span>
              <span><b style="font-size:12px;color:#47257A">{{ (teacher_portal_cfg.teacher_button_text if teacher_portal_cfg is defined and teacher_portal_cfg.teacher_button_text else 'Teacher Access') }}</b><small style="font-size:10.5px">Sign in or register as an instructor</small></span>
            </a>
            {% endif %}
          {% endif %}
        </div>
      </div>
      {% if teacher_portal_cfg is not defined or teacher_portal_cfg.show_teacher_button != 0 %}
      {% set t_btn_label = (teacher_portal_cfg.teacher_button_text if teacher_portal_cfg is defined and teacher_portal_cfg.teacher_button_text else 'Teacher') %}
      <a class="header-teacher-sub-badge" href="{{ url_for('teacher_portal') }}" title="{{ t_btn_label }}">
        <span aria-hidden="true" style="flex-shrink:0;line-height:1">👨‍🏫</span>
        <span class="header-teacher-sub-text">{{ t_btn_label }}</span>
      </a>
      {% endif %}
      </div>
    </div>
  </nav>

  <!-- Instant Live Search Modal / Drawer -->
  <div class="eli-search-modal" id="eli-search-modal" hidden aria-hidden="true">
    <div class="eli-search-backdrop" id="eli-search-backdrop"></div>
    <div class="eli-search-dialog" role="dialog" aria-modal="true" aria-label="Search ELI Institute">
      <form method="get" action="{{ url_for('site_search') }}" class="eli-search-form">
        <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round" class="eli-search-icon" aria-hidden="true">
          <circle cx="11" cy="11" r="7"></circle>
          <line x1="20" y1="20" x2="16.35" y2="16.35"></line>
        </svg>
        <input type="search" name="q" id="eli-search-input" placeholder="Type anything: Adults, Kids, A0, B1, Online, Live, Group 01, Test, Teachers..." autocomplete="off" required>
        <button type="submit" class="btn btn-yellow eli-search-submit">Search</button>
        <button type="button" class="eli-search-close" id="eli-search-close" aria-label="Close search">✕</button>
      </form>
      <div id="eli-live-search-results" hidden style="margin-top:14px;max-height:360px;overflow-y:auto;gap:8px;padding-right:4px"></div>
      <div class="eli-search-quick" id="eli-search-quick-tags">
        <span>Quick access:</span>
        {% if search_quick_options is defined and search_quick_options %}
          {% for sq in search_quick_options %}
            <a href="{{ sq.target_url if sq.target_url else url_for('site_search', q=sq.search_query) }}">{{ sq.label }}</a>
          {% endfor %}
        {% else %}
          <a href="{{ url_for('site_search', q='Adults') }}">Adults Courses</a>
          <a href="{{ url_for('site_search', q='Kids') }}">Kids English</a>
          <a href="{{ url_for('site_search', q='Teens') }}">Teens</a>
          <a href="{{ url_for('courses') }}">All Courses</a>
          <a href="{{ url_for('placement_test_page') }}">Placement Test</a>
          <a href="{{ url_for('schedules') }}">Class Schedules</a>
        {% endif %}
      </div>
    </div>
  </div>
  <script>
  (() => {
    const inp = document.getElementById('eli-search-input');
    const resBox = document.getElementById('eli-live-search-results');
    const quickTags = document.getElementById('eli-search-quick-tags');
    if (!inp || !resBox) return;
    let debounceTimer = null;
    let activeController = null;
    let kbIndex = -1;

    const escapeHtml = (s) => String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

    const syncKbHighlight = () => {
      const links = Array.from(resBox.querySelectorAll('a.eli-live-res-item'));
      links.forEach((a, i) => a.classList.toggle('is-kb-active', i === kbIndex));
    };

    inp.addEventListener('keydown', (e) => {
      const links = Array.from(resBox.querySelectorAll('a.eli-live-res-item'));
      if (!links.length || resBox.hidden) return;
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        kbIndex = (kbIndex + 1) % links.length;
        syncKbHighlight();
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        kbIndex = (kbIndex - 1 + links.length) % links.length;
        syncKbHighlight();
      } else if (e.key === 'Enter' && kbIndex >= 0 && links[kbIndex]) {
        e.preventDefault();
        window.location.href = links[kbIndex].getAttribute('href');
      }
    });

    const runLiveSearch = () => {
      const q = inp.value.trim();
      clearTimeout(debounceTimer);
      kbIndex = -1;
      if (!q) {
        resBox.hidden = true;
        resBox.innerHTML = '';
        if (quickTags) quickTags.style.display = 'flex';
        return;
      }
      debounceTimer = setTimeout(async () => {
        if (activeController) activeController.abort();
        activeController = new AbortController();
        const isAr = document.documentElement.getAttribute('lang') === 'ar';
        if (quickTags) quickTags.style.display = 'none';
        resBox.hidden = false;
        resBox.innerHTML = `<div style="padding:14px;text-align:center;color:#6c5b80;font-size:13px;font-weight:750">${isAr ? '⏳ جاري البحث الفوري...' : '⏳ Searching ELI Institute...'}</div>`;
        try {
          const resp = await fetch('/api/live-search?q=' + encodeURIComponent(q), {
            signal: activeController.signal,
            headers: { 'Accept': 'application/json' },
            credentials: 'same-origin'
          });
          if (!resp.ok) throw new Error('HTTP ' + resp.status);
          const data = await resp.json();
          if (data.items && data.items.length) {
            resBox.innerHTML = data.items.map(it => `
              <a class="eli-live-res-item" href="${escapeHtml(it.url)}" style="display:flex;align-items:center;justify-content:space-between;gap:12px;padding:11px 14px;border-radius:14px;background:#faf7ff;border:1px solid #e5d8f4;text-decoration:none;color:#28104f;transition:all .16s ease" onmouseover="this.style.borderColor='#ffde00';this.style.background='#fffdf4'" onmouseout="this.style.borderColor='#e5d8f4';this.style.background='#faf7ff'">
                <div style="min-width:0;flex:1">
                  <div style="display:flex;align-items:center;gap:6px;margin-bottom:2px;flex-wrap:wrap">
                    <span style="padding:2px 8px;border-radius:999px;background:#28104f;color:#ffde00;font-size:10px;font-weight:900">${escapeHtml(it.badge)}</span>
                    <strong style="font-size:14px;color:#28104f;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${escapeHtml(it.title)}</strong>
                  </div>
                  <small style="display:block;color:#6c5b80;font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${escapeHtml(it.subtitle)}</small>
                </div>
                <span style="font-weight:900;color:#47257A;font-size:13px;flex-shrink:0">${isAr ? 'فتح ←' : 'Open →'}</span>
              </a>
            `).join('') + `
              <a href="/search?q=${encodeURIComponent(q)}" style="display:block;text-align:center;padding:10px;border-radius:12px;background:#47257A;color:#ffde00;font-weight:850;font-size:13px;text-decoration:none;margin-top:4px">
                ${isAr ? `عرض جميع النتائج المطابقة (${data.total}) ←` : `View All ${data.total} Matching Results →`}
              </a>
            `;
          } else {
            resBox.innerHTML = `<div style="padding:18px;text-align:center;color:#6c5b80;font-size:13.5px">${isAr ? `لا توجد نتائج فورية لـ "<strong>${escapeHtml(q)}</strong>". اضغط Enter للبحث الشامل.` : `No instant matches for "<strong>${escapeHtml(q)}</strong>". Press Enter to run a full search.`}</div>`;
          }
        } catch (e) {
          if (e && e.name === 'AbortError') return;
          resBox.innerHTML = `<a href="/search?q=${encodeURIComponent(q)}" style="display:block;text-align:center;padding:12px;border-radius:12px;background:#47257A;color:#ffde00;font-weight:850;font-size:13px;text-decoration:none">${isAr ? `البحث عن "${escapeHtml(q)}" في كامل الموقع ←` : `Search all pages for "${escapeHtml(q)}" →`}</a>`;
        }
      }, 150);
    };

    // Ensure clicking any result link inside the search modal navigates immediately without any interference
    resBox.addEventListener('click', (e) => {
      const link = e.target.closest('a[href]');
      if (link) {
        const href = link.getAttribute('href');
        if (href) {
          e.preventDefault();
          window.location.assign(href);
        }
      }
    });
    if (quickTags) {
      quickTags.addEventListener('click', (e) => {
        const link = e.target.closest('a[href]');
        if (link) {
          const href = link.getAttribute('href');
          if (href) {
            e.preventDefault();
            window.location.assign(href);
          }
        }
      });
    }

    inp.addEventListener('input', runLiveSearch);
    inp.addEventListener('search', runLiveSearch);
  })();
  </script>

  <style>
    .header-actions-group{display:inline-flex;align-items:center;gap:7px;flex-shrink:0}
    .header-search-btn{display:inline-grid;place-items:center;width:36px;height:36px;border-radius:50%;border:1px solid rgba(255,255,255,.32);background:linear-gradient(135deg,rgba(255,255,255,.16),rgba(255,255,255,.06));color:#fff;cursor:pointer;box-shadow:0 4px 14px rgba(18,6,36,.2);transition:transform .2s ease,border-color .2s ease,background .2s ease}
    .header-search-btn:hover{transform:translateY(-2px);border-color:var(--yellow);background:rgba(255,222,0,.18);color:var(--yellow)}
    .eli-search-modal[hidden]{display:none !important}
    #eli-live-search-results[hidden]{display:none !important}
    #eli-live-search-results:not([hidden]){display:grid !important}
    .eli-live-res-item.is-kb-active{border-color:#ffde00 !important;background:#fffdf4 !important;transform:translateX(2px)}
    .eli-search-modal:not([hidden]){position:fixed;inset:0;z-index:2000;display:flex;align-items:flex-start;justify-content:center;padding:86px 20px 20px}
    .eli-search-backdrop{position:fixed;inset:0;background:rgba(22,9,42,.62);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px)}
    .eli-search-dialog{position:relative;z-index:1;width:min(100%,720px);padding:20px 22px;border-radius:24px;background:#fff;color:#28104f;border:1px solid #e6daf5;box-shadow:0 28px 70px rgba(20,7,40,.38);animation:profileDrop .2s cubic-bezier(.2,.8,.2,1)}
    .eli-search-form{display:flex;align-items:center;gap:10px;padding:6px 8px 6px 16px;border:2px solid #e4d7f5;border-radius:999px;background:#faf7ff;transition:border-color .2s}
    .eli-search-form:focus-within{border-color:#5d2d86;background:#fff;box-shadow:0 0 0 4px rgba(93,45,134,.12)}
    .eli-search-icon{color:#5d2d86;flex-shrink:0}
    .eli-search-form input{flex:1;border:0;background:transparent!important;color:#241a34!important;font-size:15px;padding:10px 6px;outline:none;min-height:42px;box-shadow:none!important}
    .eli-search-submit{min-height:42px;padding:0 22px;border-radius:999px;font-size:14px}
    .eli-search-close{width:38px;height:38px;border-radius:50%;border:0;background:#f1eafa;color:#4d2a87;font-weight:800;cursor:pointer;display:grid;place-items:center;flex-shrink:0}
    .eli-search-close:hover{background:#e3d4f6}
    .eli-search-quick{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-top:14px;padding:0 6px;font-size:12px;color:#776d86}
    .eli-search-quick span{font-weight:800;color:#4d2a87}
    .eli-search-quick a{padding:6px 12px;border-radius:999px;background:#f4effb;color:#4d2a87;text-decoration:none;font-weight:700;transition:background .15s,transform .15s}
    .eli-search-quick a:hover{background:var(--yellow);color:#28104f;transform:translateY(-1px)}

    .profile-menu{position:relative;display:inline-flex;align-items:center;z-index:120}
    .header-teacher-sub-badge{display:inline-flex;align-items:center;justify-content:center;gap:5px;height:22px;min-height:22px;max-height:22px;width:max-content;max-width:240px;padding:0 11px;border-radius:999px;background:rgba(255,222,0,.18);border:1px solid rgba(255,222,0,.65);color:#ffde00;font-size:10.5px;font-weight:850;text-decoration:none;line-height:1;letter-spacing:.3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;box-shadow:0 3px 10px rgba(18,6,36,.22);transition:transform .18s ease,background .18s ease,color .18s ease}
    .header-teacher-sub-text{display:inline-block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:205px;line-height:1}
    .header-teacher-sub-badge:hover{background:#ffde00;color:#28104f;transform:translateY(-1px)}
    .profile-menu-trigger{display:inline-flex;align-items:center;gap:7px;height:36px;padding:3px 11px 3px 5px;border:1px solid rgba(255,255,255,.34);border-radius:999px;background:linear-gradient(135deg,rgba(255,255,255,.18),rgba(255,255,255,.07));color:#fff;font:inherit;font-size:13px;font-weight:800;cursor:pointer;box-shadow:0 4px 14px rgba(18,6,36,.2);transition:transform .2s ease,border-color .2s ease,background .2s ease,box-shadow .2s ease;white-space:nowrap}
    .profile-menu-trigger:hover,.profile-menu.open .profile-menu-trigger{background:rgba(255,255,255,.24);border-color:#ffde00;transform:translateY(-2px);box-shadow:0 8px 20px rgba(18,6,36,.28)}
    .profile-avatar{display:grid;place-items:center;width:27px;height:27px;border-radius:50%;background:linear-gradient(145deg,#ffea65,#ffcf00);color:#28104f;box-shadow:inset 0 1px 2px rgba(255,255,255,.6)}
    .profile-label{letter-spacing:.2px}
    .profile-status-dot{width:7px;height:7px;border-radius:50%;background:rgba(255,255,255,.45);box-shadow:0 0 0 2px rgba(40,16,79,.5)}
    .profile-status-dot.is-online{background:#22c55e;box-shadow:0 0 0 3px rgba(34,197,94,.25)}
    .profile-chevron{transition:transform .22s ease;opacity:.9}
    .profile-menu.open .profile-chevron{transform:rotate(180deg)}
    .profile-menu-panel{display:none;position:absolute;z-index:160;right:0;top:calc(100% + 12px);width:305px;max-height:min(82vh,660px);overflow:auto;padding:12px;border:1px solid #e5d8f4;border-radius:22px;background:#fff;box-shadow:0 24px 64px rgba(23,7,42,.34);transform-origin:top right}
    .profile-menu.open .profile-menu-panel{display:grid;gap:2px;animation:profileDrop .2s cubic-bezier(.2,.8,.2,1)}
    @keyframes profileDrop{from{opacity:0;transform:translateY(-8px) scale(.97)}to{opacity:1;transform:translateY(0) scale(1)}}
    .profile-menu-heading{display:grid;gap:3px;padding:14px 16px;margin-bottom:6px;border-radius:16px;background:linear-gradient(125deg,#3b1c66,#683ea2);color:#fff;box-shadow:0 8px 20px rgba(59,28,102,.2)}
    .profile-menu-kicker{font-size:9px;letter-spacing:1.4px;font-weight:900;color:#ffdf48}
    .profile-menu-heading strong{font-size:15px;color:#fff}
    .profile-menu-heading small{font-size:11px;color:rgba(255,255,255,.8)}
    .profile-menu-section-label{padding:4px 12px 2px;font-size:10px;font-weight:900;letter-spacing:1.1px;text-transform:uppercase;color:#847299}
    .profile-menu-panel a,.profile-theme-toggle{display:flex;align-items:center;gap:12px;padding:10px 12px;border:0;border-radius:13px;background:transparent;color:#321653;text-align:left;text-decoration:none;font:inherit;cursor:pointer;transition:background .15s,transform .15s}
    .profile-menu-panel a>span:first-child,.profile-theme-toggle>span:first-child{display:grid;place-items:center;width:36px;height:36px;flex:0 0 36px;border-radius:12px;background:#f2ebfb;color:#59328a;font-size:16px}
    .profile-menu-panel a b,.profile-theme-toggle b{display:block;font-size:13px;font-weight:800}
    .profile-menu-panel a small,.profile-theme-toggle small{display:block;margin-top:2px;color:#7f748c;font-size:11px;font-weight:500}
    .profile-menu-panel a:hover,.profile-theme-toggle:hover{background:#f6f1fc;transform:translateX(2px)}
    .profile-menu-divider{height:1px;background:#eee7f5;margin:6px 4px}
    .profile-theme-toggle{width:100%}
    .profile-theme-toggle>span:nth-child(2){flex:1}
    .theme-switch{width:38px;height:22px;border-radius:99px;background:#cbc2d6;padding:3px;transition:.2s}
    .theme-switch i{display:block;width:16px;height:16px;border-radius:50%;background:white;transition:.2s;box-shadow:0 1px 3px #0003}
    .profile-theme-toggle[aria-pressed="true"] .theme-switch{background:#68409a}
    .profile-theme-toggle[aria-pressed="true"] .theme-switch i{transform:translateX(16px)}
    .profile-menu-panel .profile-logout{margin-top:2px;color:#a42c49}
    .profile-menu-panel .profile-logout>span:first-child{background:#fff0f2;color:#a42c49}

    /* Top Scroll Progress Bar */
    .eli-scroll-progress {
      position: fixed;
      top: 0;
      left: 0;
      height: 4px;
      width: 0%;
      z-index: 2500;
      background: linear-gradient(90deg, #ffde00, #f20b59, #ffde00);
      background-size: 200% 100%;
      box-shadow: 0 0 12px rgba(255, 222, 0, 0.7);
      transition: width 0.1s ease-out;
      pointer-events: none;
    }

    /* Instant, Zero-Lag Section Visibility (All Sections 100% Visible Immediately) */
    .eli-scroll-reveal,
    .eli-scroll-reveal.is-revealed {
      opacity: 1 !important;
      transform: none !important;
    }


    /* Ultra-Refined Luxury Motion & Micro-Interactions (Zero Opacity Hiding, 60fps Hardware-Accelerated) */
    @keyframes eliSoftPageSlide {
      0% { transform: translateY(8px); }
      100% { transform: translateY(0); }
    }
    main {
      animation: eliSoftPageSlide 0.38s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }
    .topbar .top-link {
      position: relative;
      padding: 6px 2px;
    }
    .topbar .top-link::after {
      content: "";
      position: absolute;
      left: 0;
      right: 0;
      bottom: -2px;
      height: 2.5px;
      border-radius: 99px;
      background: var(--yellow, #ffde00);
      transform: scaleX(0);
      transform-origin: center;
      transition: transform 0.26s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .topbar .top-link:hover::after,
    .topbar .top-link.active::after {
      transform: scaleX(1);
    }
    .brand img {
      transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.3s ease;
    }
    .brand:hover img {
      transform: scale(1.06) rotate(-2deg);
      box-shadow: 0 8px 20px rgba(255, 222, 0, 0.32);
    }
    .card, .info-card, .eli-home-section, .eli-detail-showcase {
      transition: transform 0.34s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.34s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.3s ease;
    }
    .eli-home-category, .course-category-card, .eli-pro-format-card, .eli-pro-kind-card, .eli-pro-start-card {
      transition: transform 0.38s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.38s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.3s ease !important;
    }
    .eli-home-category:hover, .course-category-card:hover {
      transform: translateY(-9px) scale(1.015) !important;
      border-color: var(--yellow, #ffde00) !important;
      box-shadow: 0 26px 54px rgba(32, 10, 58, 0.32), 0 0 24px rgba(255, 222, 0, 0.22) !important;
    }
    .eli-review-item {
      transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.3s ease, border-color 0.3s ease;
    }
    .eli-review-item:hover {
      transform: translateY(-5px);
      border-color: #c8aff0;
      box-shadow: 0 16px 34px rgba(48, 16, 91, 0.11);
    }
    .countdown-unit {
      transition: transform 0.28s cubic-bezier(0.34, 1.56, 0.64, 1), border-color 0.28s ease, background 0.28s ease;
    }
    .countdown-unit:hover {
      transform: translateY(-4px) scale(1.05);
      border-color: var(--yellow, #ffde00);
      background: rgba(255, 222, 0, 0.16);
    }

    /* Interactive Card Shimmer & 3D Elevation on Hover */
    .info-card, .course-category-card, .eli-home-category, .study-format-card,
    .eli-class-type-card, .eli-schedule-card, .eli-event-slide, .eli-starting-point-card,
    .student-stat, .student-section, .payment-request, .eli-contact-card {
      position: relative;
      overflow: hidden;
      transition:
        transform 0.42s cubic-bezier(0.16, 1, 0.3, 1),
        box-shadow 0.42s cubic-bezier(0.16, 1, 0.3, 1),
        border-color 0.35s ease !important;
    }
    .info-card::after, .eli-starting-point-card::after, .eli-schedule-card::after, .student-stat::after {
      content: "";
      position: absolute;
      top: 0;
      left: -120%;
      width: 65%;
      height: 100%;
      background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.38), transparent);
      transform: skewX(-22deg);
      transition: left 0.75s cubic-bezier(0.16, 1, 0.3, 1);
      pointer-events: none;
    }
    html[data-theme="dark"] .info-card::after,
    html[data-theme="dark"] .eli-starting-point-card::after,
    html[data-theme="dark"] .eli-schedule-card::after,
    html[data-theme="dark"] .student-stat::after {
      background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.08), transparent);
    }
    .info-card:hover::after, .eli-starting-point-card:hover::after, .eli-schedule-card:hover::after, .student-stat:hover::after {
      left: 140%;
    }
    .info-card:hover, .eli-starting-point-card:hover, .eli-schedule-card:hover, .eli-contact-card:hover {
      transform: translateY(-8px) scale(1.012) !important;
      box-shadow: 0 22px 46px rgba(55, 24, 90, 0.16) !important;
    }

    /* Button Light-Sweep & Pulse Micro-Interaction */
    .btn, .eli-home-cta, .category-cta {
      position: relative;
      overflow: hidden;
      transition: transform 0.28s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.28s ease, filter 0.28s ease !important;
    }
    .btn::before, .eli-home-cta::before, .category-cta::before {
      content: "";
      position: absolute;
      top: 0;
      left: -110%;
      width: 55%;
      height: 100%;
      background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.45), transparent);
      transform: skewX(-20deg);
      transition: left 0.6s ease;
      pointer-events: none;
    }
    .btn:hover::before, .eli-home-cta:hover::before, .category-cta:hover::before {
      left: 135%;
    }
    .btn:hover {
      transform: translateY(-3px) scale(1.02) !important;
      box-shadow: 0 12px 26px rgba(77, 42, 135, 0.24) !important;
    }

    /* Animated Hero Entrance & Floating Ambient Glow */
    .hero {
      animation: eliHeroBannerIn 0.85s cubic-bezier(0.16, 1, 0.3, 1) both;
    }
    .hero h1 {
      animation: eliHeroTextUp 0.85s cubic-bezier(0.16, 1, 0.3, 1) 0.1s both;
    }
    .hero p {
      animation: eliHeroTextUp 0.85s cubic-bezier(0.16, 1, 0.3, 1) 0.2s both;
    }
    .hero .kicker {
      display: inline-block;
      animation: eliHeroTextUp 0.75s cubic-bezier(0.16, 1, 0.3, 1) 0.04s both;
    }
    .info-icon {
      transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1), background 0.3s ease;
    }
    .info-card:hover .info-icon {
      transform: scale(1.16) rotate(-6deg);
      background: var(--yellow);
      color: var(--purple-dark);
    }
    @keyframes eliHeroBannerIn {
      from { opacity: 0; transform: translateY(18px) scale(0.985); }
      to { opacity: 1; transform: translateY(0) scale(1); }
    }
    @keyframes eliHeroTextUp {
      from { opacity: 0; transform: translateY(18px); }
      to { opacity: 1; transform: translateY(0); }
    }

    /* Rich Royal Dark Purple Theme (No Black!) — High-Contrast Crisp Text & Small Labels */
    html[data-theme="dark"] {
      color-scheme: dark;
      --ink: #f8f4ff;
      --muted: #e6daf8;
      --purple: #5b2e9c;
      --purple-dark: #28104f;
      --purple-light: #4a2878;
    }
    html[data-theme="dark"] .hero:not(.hero-home) {
      background: linear-gradient(135deg, #2d1254 0%, #4b2384 55%, #371866 100%) !important;
      border: 1.5px solid #6e45a8 !important;
      color: #ffffff !important;
      box-shadow: 0 18px 44px rgba(12, 4, 26, 0.45) !important;
    }
    html[data-theme="dark"] .btn-purple {
      background: linear-gradient(135deg, #5e30a3 0%, #47257A 100%) !important;
      color: #ffffff !important;
      border: 1px solid #8254c7 !important;
      box-shadow: 0 8px 20px rgba(20, 6, 42, 0.35) !important;
    }
    html[data-theme="dark"] .btn-purple:hover {
      background: linear-gradient(135deg, #6e3ab8 0%, #562c93 100%) !important;
      border-color: #ffde00 !important;
    }
    html[data-theme="dark"] body,
    html[data-theme="dark"] main {
      background: linear-gradient(160deg, #271344 0%, #321956 50%, #24103e 100%) !important;
      background-attachment: fixed !important;
      color: #f8f4ff;
    }
    html[data-theme="dark"] .topbar {
      background: rgba(46, 21, 82, 0.96);
      border-bottom-color: #ffde00;
      box-shadow: 0 10px 30px rgba(20, 6, 42, 0.45);
    }
    html[data-theme="dark"] .footer,
    html[data-theme="dark"] .eli-home-section,
    html[data-theme="dark"] .what-offer-section,
    html[data-theme="dark"] .why-eli-section,
    html[data-theme="dark"] .take-test-section,
    html[data-theme="dark"] .eli-events-control-bar,
    html[data-theme="dark"] .eli-courses-showcase-strip,
    html[data-theme="dark"] .eli-cefr-band-section,
    html[data-theme="dark"] .eli-test-steps-section {
      background: linear-gradient(145deg, #351b59 0%, #2d154d 100%) !important;
      color: #f8f4ff;
      border-color: #5c378f !important;
      box-shadow: 0 16px 40px rgba(22, 7, 44, 0.38);
    }
    html[data-theme="dark"] .card,
    html[data-theme="dark"] .info-card,
    html[data-theme="dark"] .quiz-card,
    html[data-theme="dark"] .speaking-panel,
    html[data-theme="dark"] .placement-registration,
    html[data-theme="dark"] .eli-offer-card,
    html[data-theme="dark"] .eli-section-card,
    html[data-theme="dark"] .contact-card,
    html[data-theme="dark"] .eli-contact-card,
    html[data-theme="dark"] .eli-featured-event,
    html[data-theme="dark"] .eli-event-slide,
    html[data-theme="dark"] .eli-event-modal,
    html[data-theme="dark"] .eli-schedule-card,
    html[data-theme="dark"] .eli-starting-point-card,
    html[data-theme="dark"] .eli-detail-showcase,
    html[data-theme="dark"] .eli-completed-card,
    html[data-theme="dark"] .placement-category-grid .category,
    html[data-theme="dark"] .eli-cefr-card,
    html[data-theme="dark"] .eli-test-step-card,
    html[data-theme="dark"] .eli-format-highlight-card {
      background: linear-gradient(145deg, #3e2168 0%, #331957 100%) !important;
      color: #f8f4ff !important;
      border-color: #633c99 !important;
      box-shadow: 0 14px 34px rgba(20, 6, 42, 0.36);
    }
    html[data-theme="dark"] .eli-schedule-meta,
    html[data-theme="dark"] .eli-method-box,
    html[data-theme="dark"] .student-detail,
    html[data-theme="dark"] .student-empty {
      background: rgba(40, 18, 70, 0.75) !important;
      border-color: #5c378f !important;
      color: #f3ecff !important;
    }
    html[data-theme="dark"] h1,
    html[data-theme="dark"] h2,
    html[data-theme="dark"] h3,
    html[data-theme="dark"] h4,
    html[data-theme="dark"] label,
    html[data-theme="dark"] .eli-section-heading h2,
    html[data-theme="dark"] .info-card h3,
    html[data-theme="dark"] .eli-section-card h3,
    html[data-theme="dark"] .category-copy strong,
    html[data-theme="dark"] .question h3 {
      color: #ffffff !important;
    }
    html[data-theme="dark"] p,
    html[data-theme="dark"] .muted,
    html[data-theme="dark"] .eli-section-heading p,
    html[data-theme="dark"] .eli-why-description,
    html[data-theme="dark"] .page-intro,
    html[data-theme="dark"] .page-intro p,
    html[data-theme="dark"] .info-card p,
    html[data-theme="dark"] .category-hint,
    html[data-theme="dark"] .category-copy small {
      color: #dfd0f5 !important;
    }
    html[data-theme="dark"] .contact-link {
      color: #ffde00 !important;
    }
    html[data-theme="dark"] .eli-eyebrow,
    html[data-theme="dark"] .eli-home-tag,
    html[data-theme="dark"] .pill {
      background: #522d84 !important;
      color: #f8f2ff !important;
      border: 1px solid #7346b0;
    }
    html[data-theme="dark"] input,
    html[data-theme="dark"] select,
    html[data-theme="dark"] textarea,
    html[data-theme="dark"] .eli-search-form,
    html[data-theme="dark"] .eli-events-search-box,
    html[data-theme="dark"] .audio-player,
    html[data-theme="dark"] .speaking-transcript-box {
      background: #2b1449 !important;
      color: #ffffff !important;
      border-color: #68409e !important;
    }
    html[data-theme="dark"] .option {
      background: #351b59 !important;
      border-color: #633c99 !important;
      color: #f8f4ff !important;
    }
    html[data-theme="dark"] .option:hover,
    html[data-theme="dark"] .option:has(input:checked) {
      background: #4b287a !important;
      border-color: #ffde00 !important;
    }
    html[data-theme="dark"] input::placeholder,
    html[data-theme="dark"] textarea::placeholder {
      color: #bfa9de !important;
    }
    html[data-theme="dark"] .profile-menu-panel,
    html[data-theme="dark"] .eli-search-dialog {
      background: #341a59 !important;
      border-color: #68409e !important;
      color: #f8f4ff !important;
    }
    html[data-theme="dark"] .profile-menu-panel a,
    html[data-theme="dark"] .profile-theme-toggle {
      color: #f8f4ff !important;
    }
    html[data-theme="dark"] .profile-menu-panel a:hover,
    html[data-theme="dark"] .profile-theme-toggle:hover {
      background: #462575 !important;
    }
    html[data-theme="dark"] .profile-menu-panel small,
    html[data-theme="dark"] .profile-theme-toggle small {
      color: #d8c8f0 !important;
    }
    html[data-theme="dark"] .profile-menu-divider {
      background: #5b358c !important;
    }
    html[data-theme="dark"] .info-icon,
    html[data-theme="dark"] .eli-section-icon {
      background: #522d84 !important;
      color: #ffde00 !important;
    }

    
    /* Complete Dark Mode Text & Small-Text Visibility Polish (Preserves Exact Site Design) */
    html[data-theme="dark"] h1,
    html[data-theme="dark"] h2,
    html[data-theme="dark"] h3,
    html[data-theme="dark"] h4,
    html[data-theme="dark"] h5,
    html[data-theme="dark"] h6,
    html[data-theme="dark"] strong,
    html[data-theme="dark"] b,
    html[data-theme="dark"] label,
    html[data-theme="dark"] legend,
    html[data-theme="dark"] summary,
    html[data-theme="dark"] dt,
    html[data-theme="dark"] th {
      color: #ffffff !important;
    }
    html[data-theme="dark"] p,
    html[data-theme="dark"] li,
    html[data-theme="dark"] td,
    html[data-theme="dark"] dd,
    html[data-theme="dark"] span,
    html[data-theme="dark"] div {
      color: inherit;
    }
    html[data-theme="dark"] small,
    html[data-theme="dark"] .muted,
    html[data-theme="dark"] .eli-h-cell-label,
    html[data-theme="dark"] .eli-h-cell-sub,
    html[data-theme="dark"] .eli-h-col-main small,
    html[data-theme="dark"] .eli-schedule-meta small,
    html[data-theme="dark"] .student-detail small,
    html[data-theme="dark"] .student-stat span,
    html[data-theme="dark"] .student-item p,
    html[data-theme="dark"] .result-date,
    html[data-theme="dark"] .campaign-admin-note,
    html[data-theme="dark"] .why-video-form small,
    html[data-theme="dark"] .upload-divider,
    html[data-theme="dark"] .eli-reviewer-id small,
    html[data-theme="dark"] .audio-player-subtitle,
    html[data-theme="dark"] .audio-player .listening-status,
    html[data-theme="dark"] .udemy-lesson-item small,
    html[data-theme="dark"] .udemy-lesson-desc,
    html[data-theme="dark"] .payment-student small,
    html[data-theme="dark"] .payment-course small,
    html[data-theme="dark"] .payment-meta small,
    html[data-theme="dark"] .homepage-manager-shortcut small {
      color: #e4d7f8 !important;
    }

    /* Tables, Rows & Cells in Dark Mode */
    html[data-theme="dark"] table,
    html[data-theme="dark"] .results-table {
      color: #f8f4ff !important;
    }
    html[data-theme="dark"] th,
    html[data-theme="dark"] .results-table th {
      background: #47257A !important;
      color: #ffde00 !important;
      border-bottom-color: #68409e !important;
    }
    html[data-theme="dark"] td,
    html[data-theme="dark"] .results-table td {
      color: #f8f4ff !important;
      border-bottom-color: rgba(142, 101, 198, 0.32) !important;
    }
    html[data-theme="dark"] .results-table tbody tr:hover,
    html[data-theme="dark"] tbody tr:hover {
      background: rgba(93, 45, 134, 0.42) !important;
    }
    html[data-theme="dark"] .result-name,
    html[data-theme="dark"] .result-name strong,
    html[data-theme="dark"] .score-value {
      color: #ffffff !important;
    }
    html[data-theme="dark"] .results-count,
    html[data-theme="dark"] .category-chip,
    html[data-theme="dark"] .eli-section-count {
      background: #522d84 !important;
      color: #ffde00 !important;
      border: 1px solid #794bb6 !important;
    }

    /* Light Lavender / Cream Inline Containers & Sub-Cards -> Rich Royal Purple in Dark Mode */
    html[data-theme="dark"] .udemy-sidebar,
    html[data-theme="dark"] .udemy-main,
    html[data-theme="dark"] .curr-chapter-box,
    html[data-theme="dark"] .curr-lesson-card,
    html[data-theme="dark"] .curr-edit-drawer,
    html[data-theme="dark"] .course-access-panel,
    html[data-theme="dark"] .course-admin-help,
    html[data-theme="dark"] .cat-admin-item,
    html[data-theme="dark"] .eli-group-table-card,
    html[data-theme="dark"] .admin-chat-panel,
    html[data-theme="dark"] .payment-request,
    html[data-theme="dark"] .payment-choice,
    html[data-theme="dark"] .payment-note,
    html[data-theme="dark"] .payment-course,
    html[data-theme="dark"] .payment-empty,
    html[data-theme="dark"] .admin-empty-state,
    html[data-theme="dark"] .admin-news-item,
    html[data-theme="dark"] .eli-class-type-card,
    html[data-theme="dark"] .eli-course-detail-box,
    html[data-theme="dark"] .watch-progress-banner,
    html[data-theme="dark"] #question-form article,
    html[data-theme="dark"] #question-editor-actions,
    html[data-theme="dark"] .eli-audio-item,
    html[data-theme="dark"] .eli-audio-item form,
    html[data-theme="dark"] .eli-new-audio-preview {
      background: linear-gradient(145deg, #3b1e63 0%, #301752 100%) !important;
      border-color: #68409e !important;
      color: #f8f4ff !important;
    }
    html[data-theme="dark"] .udemy-lesson-item {
      background: #2b1449 !important;
      color: #f8f4ff !important;
      border: 1px solid #5b358c !important;
    }
    html[data-theme="dark"] .udemy-lesson-item.is-active {
      background: linear-gradient(135deg, #6a3ab2, #47257A) !important;
      border-color: #ffde00 !important;
      color: #ffffff !important;
    }
    html[data-theme="dark"] .eli-filter-pill,
    html[data-theme="dark"] .eli-sched-tab,
    html[data-theme="dark"] .eli-event-tab,
    html[data-theme="dark"] .eli-cat-tab,
    html[data-theme="dark"] .curr-order-btn {
      background: #2c144a !important;
      color: #f4ebff !important;
      border-color: #68409e !important;
    }
    html[data-theme="dark"] .eli-filter-pill.is-active,
    html[data-theme="dark"] .eli-sched-tab.is-active,
    html[data-theme="dark"] .eli-event-tab.is-active,
    html[data-theme="dark"] .eli-cat-tab.is-active {
      background: linear-gradient(135deg, #ffde00, #ffd000) !important;
      color: #28104f !important;
      border-color: #ffde00 !important;
    }

    /* Override Inline Light Backgrounds (#faf7ff, #f7f2fc, #f3ebfc, #fff, etc.) so Dark Mode stays uniform */
    html[data-theme="dark"] [style*="background:#faf7ff"],
    html[data-theme="dark"] [style*="background:#faf6ff"],
    html[data-theme="dark"] [style*="background:#faf7fe"],
    html[data-theme="dark"] [style*="background:#fcfaff"],
    html[data-theme="dark"] [style*="background:#fdfbff"],
    html[data-theme="dark"] [style*="background:#f7f2fc"],
    html[data-theme="dark"] [style*="background:#f7f2ff"],
    html[data-theme="dark"] [style*="background:#f6f0fc"],
    html[data-theme="dark"] [style*="background:#f3ebfc"],
    html[data-theme="dark"] [style*="background:#f3eafa"],
    html[data-theme="dark"] [style*="background:#f2ebfb"],
    html[data-theme="dark"] [style*="background:#f3eef9"],
    html[data-theme="dark"] [style*="background: #faf7ff"],
    html[data-theme="dark"] [style*="background: #ffffff"],
    html[data-theme="dark"] [style*="background:#fff;"],
    html[data-theme="dark"] [style*="background:#ffffff;"],
    html[data-theme="dark"] [style*="linear-gradient(135deg,#faf5ff"],
    html[data-theme="dark"] [style*="linear-gradient(145deg,#faf6ff"],
    html[data-theme="dark"] [style*="linear-gradient(145deg,#ffffff"],
    html[data-theme="dark"] [style*="linear-gradient(155deg,#ffffff"],
    html[data-theme="dark"] [style*="linear-gradient(160deg,#ffffff"] {
      background: #331957 !important;
      border-color: #68409e !important;
      color: #f8f4ff !important;
    }

    /* Override Inline Dark Purple / Muted Text Colors (#28104f, #47257A, #5f5270, etc.) to Bright Crisp White/Lavender in Dark Mode */
    html[data-theme="dark"] [style*="color:#28104f"]:not(.btn-yellow):not([style*="background:#ffde00"]):not([style*="background:#ffd84d"]):not([style*="background: #ffde00"]),
    html[data-theme="dark"] [style*="color: #28104f"]:not(.btn-yellow):not([style*="background:#ffde00"]),
    html[data-theme="dark"] [style*="color:#25103f"]:not(.btn-yellow):not([style*="background:#ffdc00"]),
    html[data-theme="dark"] [style*="color:#241a34"],
    html[data-theme="dark"] [style*="color:#321653"],
    html[data-theme="dark"] [style*="color:#35145e"],
    html[data-theme="dark"] [style*="color:#3b2c50"],
    html[data-theme="dark"] [style*="color:#402064"],
    html[data-theme="dark"] [style*="color:#432267"],
    html[data-theme="dark"] [style*="color:#47257A"],
    html[data-theme="dark"] [style*="color: #47257A"],
    html[data-theme="dark"] [style*="color:#4d2a87"],
    html[data-theme="dark"] [style*="color:#4b3264"],
    html[data-theme="dark"] [style*="color:#5d2d86"],
    html[data-theme="dark"] [style*="color:#5b21b6"],
    html[data-theme="dark"] [style*="color:#5f5270"],
    html[data-theme="dark"] [style*="color:#60447d"],
    html[data-theme="dark"] [style*="color:#6b5e7a"],
    html[data-theme="dark"] [style*="color:#6c5882"],
    html[data-theme="dark"] [style*="color:#6e627d"],
    html[data-theme="dark"] [style*="color:#776d86"],
    html[data-theme="dark"] [style*="color:var(--purple)"],
    html[data-theme="dark"] [style*="color:var(--purple-dark)"],
    html[data-theme="dark"] [style*="color:var(--muted)"] {
      color: #f5eeff !important;
    }

    /* Keep Yellow Buttons & Yellow Badges with Dark Purple Text for Maximum Contrast */
    html[data-theme="dark"] .btn-yellow,
    html[data-theme="dark"] .eli-pro-format-cta,
    html[data-theme="dark"] .category-cta,
    html[data-theme="dark"] .eli-home-cta,
    html[data-theme="dark"] [style*="background:#ffde00"],
    html[data-theme="dark"] [style*="background: #ffde00"],
    html[data-theme="dark"] [style*="background:#ffd84d"] {
      color: #28104f !important;
    }

    /* Keep Status Badges (Green Paid / Red Unpaid / Amber Pending / Blue Live) Vivid & Readable */
    html[data-theme="dark"] [style*="background:#e9f8ef"],
    html[data-theme="dark"] [style*="background:#f0fbf4"],
    html[data-theme="dark"] [style*="background:#eefbf3"],
    html[data-theme="dark"] [style*="background:#dcfce7"],
    html[data-theme="dark"] [style*="background:#e8f7ee"] {
      background: rgba(22, 163, 74, 0.24) !important;
      color: #86efac !important;
      border-color: rgba(134, 239, 172, 0.45) !important;
    }
    html[data-theme="dark"] [style*="background:#e9f8ef"] *,
    html[data-theme="dark"] [style*="background:#f0fbf4"] *,
    html[data-theme="dark"] [style*="color:#176b3a"],
    html[data-theme="dark"] [style*="color: #176b3a"] {
      color: #86efac !important;
    }
    html[data-theme="dark"] [style*="background:#fff0f2"],
    html[data-theme="dark"] [style*="background:#fef2f2"],
    html[data-theme="dark"] .delete-btn,
    html[data-theme="dark"] .danger-action {
      background: rgba(225, 29, 72, 0.25) !important;
      color: #fda4af !important;
      border-color: rgba(253, 164, 175, 0.45) !important;
    }
    html[data-theme="dark"] [style*="color:#a20a3b"],
    html[data-theme="dark"] [style*="color: #a20a3b"] {
      color: #fda4af !important;
    }
    html[data-theme="dark"] [style*="background:#fff7d6"],
    html[data-theme="dark"] [style*="background:#fef3c7"],
    html[data-theme="dark"] [style*="background:#fef9c3"] {
      background: rgba(245, 158, 11, 0.24) !important;
      color: #fde047 !important;
      border-color: rgba(253, 224, 71, 0.45) !important;
    }
    html[data-theme="dark"] [style*="color:#785d00"],
    html[data-theme="dark"] [style*="color:#92400e"],
    html[data-theme="dark"] [style*="color:#854d0e"] {
      color: #fde047 !important;
    }
    html[data-theme="dark"] [style*="background:#e0f2fe"] {
      background: rgba(14, 165, 233, 0.25) !important;
      color: #7dd3fc !important;
    }
    html[data-theme="dark"] [style*="color:#0369a1"] {
      color: #7dd3fc !important;
    }
    html[data-theme="dark"] code {
      background: #24103e !important;
      color: #ffde00 !important;
      padding: 2px 6px;
      border-radius: 6px;
    }
    html[data-theme="dark"] .audio-player-main strong,
    html[data-theme="dark"] .eli-pro-start-body h2,
    html[data-theme="dark"] .custom-start-body h2,
    html[data-theme="dark"] .custom-study-card .study-card-body h2,
    html[data-theme="dark"] .eli-class-type-body h2,
    html[data-theme="dark"] .udemy-sidebar h2,
    html[data-theme="dark"] .udemy-lesson-head h1,
    html[data-theme="dark"] .udemy-chapter-title,
    html[data-theme="dark"] .eli-course-detail-box h3 {
      color: #ffffff !important;
    }

    /* === ULTRA-CRISP UNIVERSAL DARK MODE VISIBILITY OVERRIDES (ALL PAGES, CARDS, TABLES & INLINE STYLES) === */
    html[data-theme="dark"] [style*="background:#faf5ff"],
    html[data-theme="dark"] [style*="background:#faf8fc"],
    html[data-theme="dark"] [style*="background:#f9f6fc"],
    html[data-theme="dark"] [style*="background:#f4eefb"],
    html[data-theme="dark"] [style*="background:#f4edff"],
    html[data-theme="dark"] [style*="background:#f5f0fb"],
    html[data-theme="dark"] [style*="background:#f5f0fc"],
    html[data-theme="dark"] [style*="background:#f1e8fb"],
    html[data-theme="dark"] [style*="background:#f1f5f9"],
    html[data-theme="dark"] [style*="background:#eee5f8"],
    html[data-theme="dark"] [style*="background:#efe5fb"],
    html[data-theme="dark"] [style*="background:#ece3f6"],
    html[data-theme="dark"] [style*="background:#e6def2"],
    html[data-theme="dark"] [style*="background:#fffdf2"],
    html[data-theme="dark"] [style*="background:#fffdf4"],
    html[data-theme="dark"] [style*="background:#fff"],
    html[data-theme="dark"] [style*="background:#ffffff"],
    html[data-theme="dark"] [style*="linear-gradient(135deg,#ffffff"],
    html[data-theme="dark"] [style*="linear-gradient(135deg,#faf6ff"],
    html[data-theme="dark"] [style*="linear-gradient(180deg,#ffffff"],
    html[data-theme="dark"] [style*="linear-gradient(165deg,#ffffff"],
    html[data-theme="dark"] .student-stat,
    html[data-theme="dark"] .student-section,
    html[data-theme="dark"] .student-item,
    html[data-theme="dark"] .eli-horizontal-sched-row,
    html[data-theme="dark"] .eli-pay-card,
    html[data-theme="dark"] .eli-ocr-pay-card,
    html[data-theme="dark"] .eli-pay-guide-box,
    html[data-theme="dark"] .eli-ocr-pay-guide,
    html[data-theme="dark"] .eli-chat-card,
    html[data-theme="dark"] .eli-chat-messages,
    html[data-theme="dark"] .eli-chat-form,
    html[data-theme="dark"] .eli-chat-bubble.is-admin,
    html[data-theme="dark"] .admin-chat-list,
    html[data-theme="dark"] .admin-chat-msg.from-student,
    html[data-theme="dark"] .eli-channel-card,
    html[data-theme="dark"] .eli-pro-start-card,
    html[data-theme="dark"] .eli-search-dialog,
    html[data-theme="dark"] .header-notif-panel,
    html[data-theme="dark"] .campaign-admin-card {
      background: linear-gradient(145deg, #381d60 0%, #2b1449 100%) !important;
      border-color: #7146ad !important;
      color: #ffffff !important;
    }

    html[data-theme="dark"] h1,
    html[data-theme="dark"] h2,
    html[data-theme="dark"] h3,
    html[data-theme="dark"] h4,
    html[data-theme="dark"] h5,
    html[data-theme="dark"] h6,
    html[data-theme="dark"] .eli-h-col-main h2,
    html[data-theme="dark"] .eli-h-cell-val,
    html[data-theme="dark"] .eli-pay-title,
    html[data-theme="dark"] .eli-ocr-pay-title,
    html[data-theme="dark"] .student-stat strong,
    html[data-theme="dark"] .student-section h2,
    html[data-theme="dark"] .student-detail strong,
    html[data-theme="dark"] .student-item h3,
    html[data-theme="dark"] .payment-choice strong,
    html[data-theme="dark"] .payment-student strong,
    html[data-theme="dark"] .payment-course strong,
    html[data-theme="dark"] .payment-meta strong,
    html[data-theme="dark"] .pay-summary h2,
    html[data-theme="dark"] .eli-channel-card h3,
    html[data-theme="dark"] .eli-search-form input,
    html[data-theme="dark"] .eli-search-quick span,
    html[data-theme="dark"] .homepage-manager-shortcut strong,
    html[data-theme="dark"] .campaign-admin-heading h2,
    html[data-theme="dark"] .admin-news-copy h3,
    html[data-theme="dark"] .news-card h2,
    html[data-theme="dark"] .eli-event-modal h2 {
      color: #ffffff !important;
      text-shadow: 0 1px 2px rgba(0, 0, 0, 0.35);
    }

    html[data-theme="dark"] p,
    html[data-theme="dark"] li,
    html[data-theme="dark"] .eli-pay-desc,
    html[data-theme="dark"] .eli-ocr-pay-desc,
    html[data-theme="dark"] .payment-note,
    html[data-theme="dark"] .eli-detail-desc,
    html[data-theme="dark"] .eli-detail-points li,
    html[data-theme="dark"] .eli-class-type-body p,
    html[data-theme="dark"] .news-description,
    html[data-theme="dark"] .eli-event-detail-description,
    html[data-theme="dark"] .eli-channel-card p,
    html[data-theme="dark"] [style*="color:#1a1a1a"],
    html[data-theme="dark"] [style*="color:#181818"],
    html[data-theme="dark"] [style*="color:#332244"],
    html[data-theme="dark"] [style*="color:#332342"],
    html[data-theme="dark"] [style*="color:#334155"],
    html[data-theme="dark"] [style*="color:#48236b"],
    html[data-theme="dark"] [style*="color:#43216b"],
    html[data-theme="dark"] [style*="color:#432260"],
    html[data-theme="dark"] [style*="color:#59436e"],
    html[data-theme="dark"] [style*="color:#655a70"],
    html[data-theme="dark"] [style*="color:#6c6278"],
    html[data-theme="dark"] [style*="color:#6e637a"] {
      color: #f5eeff !important;
    }

    html[data-theme="dark"] .kicker,
    html[data-theme="dark"] .eli-event-kicker,
    html[data-theme="dark"] .eli-phone-links a,
    html[data-theme="dark"] .take-test-section .placement-test-cta {
      color: #ffde00 !important;
    }


    /* === SPACIOUS, STRUCTURED SECTIONS LAYOUT FOR ADMIN DASHBOARD FILTERS & TABLES === */
    .admin-results-card {
      padding: 32px !important;
      margin-bottom: 32px !important;
      border-radius: 26px !important;
      border: 2px solid #e4d6f5 !important;
      box-shadow: 0 16px 42px rgba(45, 18, 82, 0.08) !important;
    }
    #eli-students-filters-collapsible {
      display: grid;
      gap: 16px;
      padding: 22px;
      margin-bottom: 22px;
      border-radius: 22px;
      background: #faf6ff;
      border: 1.5px solid #e2d2f5;
    }
    #eli-students-filters-collapsible > div {
      margin-bottom: 0 !important;
      padding: 16px 20px !important;
      border-radius: 16px !important;
      background: #ffffff;
      border: 1.5px solid #e9def5 !important;
      box-shadow: 0 4px 14px rgba(48, 16, 91, 0.04);
    }
    .eli-filter-pill {
      padding: 10px 18px !important;
      min-height: 40px;
      font-size: 13.5px !important;
      border-radius: 12px !important;
    }
    .results-table th {
      padding: 16px 15px !important;
      font-size: 12px !important;
    }
    .results-table td {
      padding: 16px 15px !important;
      font-size: 14px !important;
    }

    /* === CONSISTENT ROYAL DARK PURPLE (#351b59 / #2b1449) ON ALL ADMIN & SITE CARDS IN DARK MODE (NEVER WHITE!) === */
    html[data-theme="dark"] .card,
    html[data-theme="dark"] .admin-results-card,
    html[data-theme="dark"] .campaign-admin-card,
    html[data-theme="dark"] .homepage-manager-shortcut,
    html[data-theme="dark"] .why-video-editor,
    html[data-theme="dark"] #eli-students-filters-collapsible,
    html[data-theme="dark"] #eli-students-filters-collapsible > div,
    html[data-theme="dark"] #tier-inclass-session-wrap,
    html[data-theme="dark"] #tier-group-wrap,
    html[data-theme="dark"] #admin-manual-add-student-drawer,
    html[data-theme="dark"] #admin-manual-add-teacher-drawer,
    html[data-theme="dark"] #admin-manual-add-waitlist-drawer,
    html[data-theme="dark"] .eli-ch-sim-shell,
    html[data-theme="dark"] .eli-ch-sim-right {
      background: linear-gradient(145deg, #351b59 0%, #2b1449 100%) !important;
      border-color: #68409e !important;
      color: #f8f4ff !important;
    }
    html[data-theme="dark"] .homepage-manager-shortcut-icon,
    html[data-theme="dark"] .campaign-admin-icon {
      background: #4b287a !important;
      color: #ffde00 !important;
      border: 1px solid #7346b0 !important;
    }


    /* ============================================================================
       MASTER ROYAL PURPLE DARK MODE ENFORCER
       - Page Background Behind Boxes: Deep Royal Purple (#1e0c36 -> #271145 -> #1a0930)
       - All Boxes / Cards / Panels / Tables / Inputs: Royal Purple (#371b5c -> #2d144d)
       - Zero White Backgrounds (#fff) & Zero Dark/Unreadable Text in Dark Mode!
       - Every Large & Small Text Element Crisp, Bright & Readable
       ============================================================================ */
    html[data-theme="dark"] body,
    html[data-theme="dark"] main {
      background: linear-gradient(160deg, #1e0c36 0%, #271145 50%, #1a0930 100%) !important;
      background-attachment: fixed !important;
      color: #ffffff !important;
    }

    /* All Boxes, Cards, Sections, Drawers, Modals & Containers -> Royal Purple */
    html[data-theme="dark"] .card,
    html[data-theme="dark"] .info-card,
    html[data-theme="dark"] .quiz-card,
    html[data-theme="dark"] .admin-results-card,
    html[data-theme="dark"] .campaign-admin-card,
    html[data-theme="dark"] .homepage-manager-shortcut,
    html[data-theme="dark"] .why-video-editor,
    html[data-theme="dark"] .eli-home-section,
    html[data-theme="dark"] .what-offer-section,
    html[data-theme="dark"] .why-eli-section,
    html[data-theme="dark"] .take-test-section,
    html[data-theme="dark"] .eli-detail-showcase,
    html[data-theme="dark"] .eli-pro-start-card,
    html[data-theme="dark"] .eli-schedule-card,
    html[data-theme="dark"] .eli-horizontal-sched-row,
    html[data-theme="dark"] .eli-pay-card,
    html[data-theme="dark"] .eli-ocr-pay-card,
    html[data-theme="dark"] .eli-review-form-card,
    html[data-theme="dark"] .eli-review-item,
    html[data-theme="dark"] .eli-review-empty,
    html[data-theme="dark"] .student-stat,
    html[data-theme="dark"] .student-section,
    html[data-theme="dark"] .student-item,
    html[data-theme="dark"] .eli-chat-card,
    html[data-theme="dark"] .admin-chat-panel,
    html[data-theme="dark"] .udemy-sidebar,
    html[data-theme="dark"] .udemy-main,
    html[data-theme="dark"] .course-access-panel,
    html[data-theme="dark"] .curr-chapter-box,
    html[data-theme="dark"] .curr-lesson-card,
    html[data-theme="dark"] .cat-admin-item,
    html[data-theme="dark"] .admin-news-item,
    html[data-theme="dark"] .eli-group-table-card,
    html[data-theme="dark"] .eli-event-slide,
    html[data-theme="dark"] .eli-event-modal,
    html[data-theme="dark"] .eli-events-control-bar,
    html[data-theme="dark"] .eli-sched-filter-bar,
    html[data-theme="dark"] .eli-ch-sim-shell,
    html[data-theme="dark"] .eli-ch-sim-right,
    html[data-theme="dark"] .eli-scale-card,
    html[data-theme="dark"] .payment-request,
    html[data-theme="dark"] .payment-choice,
    html[data-theme="dark"] .eli-united-notice,
    html[data-theme="dark"] .profile-menu-panel,
    html[data-theme="dark"] .header-notif-panel,
    html[data-theme="dark"] .eli-search-dialog,
    html[data-theme="dark"] .admin-confirm-dialog {
      background: linear-gradient(145deg, #371b5c 0%, #2d144d 100%) !important;
      border-color: #6e45a8 !important;
      color: #ffffff !important;
      box-shadow: 0 16px 40px rgba(12, 4, 26, 0.45) !important;
    }

    /* Inner Sub-Boxes, Filter Bars, Table Wrappers & Notice Items -> Slightly Deeper Royal Purple */
    html[data-theme="dark"] #eli-students-filters-collapsible,
    html[data-theme="dark"] #eli-students-filters-collapsible > div,
    html[data-theme="dark"] #tier-inclass-session-wrap,
    html[data-theme="dark"] #tier-group-wrap,
    html[data-theme="dark"] #admin-manual-add-student-drawer,
    html[data-theme="dark"] #admin-manual-add-teacher-drawer,
    html[data-theme="dark"] #admin-manual-add-waitlist-drawer,
    html[data-theme="dark"] .student-detail,
    html[data-theme="dark"] .student-empty,
    html[data-theme="dark"] .eli-schedule-meta,
    html[data-theme="dark"] .eli-method-box,
    html[data-theme="dark"] .eli-pay-guide-box,
    html[data-theme="dark"] .eli-ocr-pay-guide,
    html[data-theme="dark"] .eli-human-check-box,
    html[data-theme="dark"] .eli-star-picker,
    html[data-theme="dark"] .watch-progress-banner,
    html[data-theme="dark"] .course-admin-help,
    html[data-theme="dark"] .curr-edit-drawer,
    html[data-theme="dark"] .eli-chat-messages,
    html[data-theme="dark"] .admin-chat-list,
    html[data-theme="dark"] .eli-chat-form,
    html[data-theme="dark"] .eli-chat-bubble.is-admin,
    html[data-theme="dark"] .admin-chat-msg.from-student,
    html[data-theme="dark"] .eli-diagram-row,
    html[data-theme="dark"] .eli-pro-start-top,
    html[data-theme="dark"] .eli-pro-start-media,
    html[data-theme="dark"] .results-table-wrap,
    html[data-theme="dark"] .eli-notif-item,
    html[data-theme="dark"] .eli-intl-phone-group,
    html[data-theme="dark"] .eli-search-form,
    html[data-theme="dark"] .eli-events-search-box {
      background: #281144 !important;
      border-color: #633b99 !important;
      color: #ffffff !important;
    }

    /* Catch ANY remaining inline light backgrounds (#fff, #faf7ff, etc.) inside main content */
    html[data-theme="dark"] main [style*="background:#fff"],
    html[data-theme="dark"] main [style*="background: #fff"],
    html[data-theme="dark"] main [style*="background:#ffffff"],
    html[data-theme="dark"] main [style*="background: #ffffff"],
    html[data-theme="dark"] main [style*="background:#faf"],
    html[data-theme="dark"] main [style*="background:#fcf"],
    html[data-theme="dark"] main [style*="background:#fdf"],
    html[data-theme="dark"] main [style*="background:#f7f"],
    html[data-theme="dark"] main [style*="background:#f6f"],
    html[data-theme="dark"] main [style*="background:#f4e"],
    html[data-theme="dark"] main [style*="background:#f3e"],
    html[data-theme="dark"] main [style*="background:#f2e"],
    html[data-theme="dark"] main [style*="background:#f1e"],
    html[data-theme="dark"] main [style*="background:#f0e"],
    html[data-theme="dark"] main [style*="background:#eee"],
    html[data-theme="dark"] main [style*="background:#efe"],
    html[data-theme="dark"] main [style*="background:#f8f"],
    html[data-theme="dark"] main [style*="background:#f9f"],
    html[data-theme="dark"] main [style*="background:#fffdf"] {
      background: #2e154e !important;
      border-color: #68409e !important;
      color: #ffffff !important;
    }

    /* Inputs, Selects, Textareas & File Inputs in Dark Mode -> Never White! */
    html[data-theme="dark"] input:not([type="checkbox"]):not([type="radio"]),
    html[data-theme="dark"] select,
    html[data-theme="dark"] textarea {
      background: #230e3d !important;
      color: #ffffff !important;
      border-color: #7348b0 !important;
    }
    html[data-theme="dark"] input::placeholder,
    html[data-theme="dark"] textarea::placeholder {
      color: #d5c2f2 !important;
      opacity: 1 !important;
    }
    html[data-theme="dark"] select option {
      background: #28104f !important;
      color: #ffffff !important;
    }

    /* Crystal-Clear Large & Small Typography in Dark Mode */
    html[data-theme="dark"] h1,
    html[data-theme="dark"] h2,
    html[data-theme="dark"] h3,
    html[data-theme="dark"] h4,
    html[data-theme="dark"] h5,
    html[data-theme="dark"] h6,
    html[data-theme="dark"] strong,
    html[data-theme="dark"] b,
    html[data-theme="dark"] label,
    html[data-theme="dark"] legend,
    html[data-theme="dark"] th,
    html[data-theme="dark"] td,
    html[data-theme="dark"] p,
    html[data-theme="dark"] li {
      color: #ffffff !important;
    }
    html[data-theme="dark"] small,
    html[data-theme="dark"] .muted,
    html[data-theme="dark"] .result-date,
    html[data-theme="dark"] .eli-h-cell-label,
    html[data-theme="dark"] .eli-h-cell-sub {
      color: #ede2ff !important;
      font-weight: 600 !important;
    }

    /* Protect Yellow Buttons & Yellow Pills: Dark Purple Text (#28104f) on Yellow (#ffde00) */
    html[data-theme="dark"] .btn-yellow,
    html[data-theme="dark"] .btn-yellow *,
    html[data-theme="dark"] .eli-home-cta,
    html[data-theme="dark"] .category-cta,
    html[data-theme="dark"] .eli-pro-format-cta,
    html[data-theme="dark"] .eli-filter-pill.is-active,
    html[data-theme="dark"] .eli-step-pill.is-current,
    html[data-theme="dark"] .admin-workspace-tab.is-active,
    html[data-theme="dark"] [style*="background:#ffde00"],
    html[data-theme="dark"] [style*="background: #ffde00"],
    html[data-theme="dark"] [style*="background:#ffd84d"],
    html[data-theme="dark"] [style*="background:#ffdc00"] {
      background: #ffde00 !important;
      color: #28104f !important;
      text-shadow: none !important;
    }

    /* Protect White Logo Frame so ELI Logo is Always Crisp */
    html[data-theme="dark"] .brand img,
    html[data-theme="dark"] .eli-notice-icon,
    html[data-theme="dark"] .eli-top-push-icon {
      background: #ffffff !important;
    }


/* ============================================================================
   ULTIMATE ZERO-WHITE-BOX & CRISP-TEXT DARK MODE ENFORCER
   Guarantees every box, card, section, table, form, pill, and notice is
   Royal Purple in Dark Mode so all white/bright titles and small texts are 100% clear!
   ============================================================================ */
html[data-theme="dark"] .eli-admin-nav,
html[data-theme="dark"] .eli-res-badge-Showcase,
html[data-theme="dark"] .eli-scale-card,
html[data-theme="dark"] .eli-section-card,
html[data-theme="dark"] .eli-test-steps-section,
html[data-theme="dark"] .eli-test-step-card,
html[data-theme="dark"] .eli-channel-card,
html[data-theme="dark"] .eli-contact-image-wrap,
html[data-theme="dark"] .eli-map-showcase-card,
html[data-theme="dark"] .eli-faq-item,
html[data-theme="dark"] .eli-faq-item[open],
html[data-theme="dark"] .eli-video-empty,
html[data-theme="dark"] .eli-why-pillar,
html[data-theme="dark"] .audio-player,
html[data-theme="dark"] .speaking-panel,
html[data-theme="dark"] .speaking-transcript-box,
html[data-theme="dark"] .flash,
html[data-theme="dark"] .eli-saved-file-notice {
  background: linear-gradient(145deg, #371b5c 0%, #2b134a 100%) !important;
  border-color: #6e45a8 !important;
  color: #ffffff !important;
}

html[data-theme="dark"] .eli-admin-nav a,
html[data-theme="dark"] .eli-res-pill,
html[data-theme="dark"] .eli-scale-head span,
html[data-theme="dark"] .eli-sched-day-chip,
html[data-theme="dark"] .eli-h-badge,
html[data-theme="dark"] .eli-h-day-pill,
html[data-theme="dark"] .eli-pay-icon,
html[data-theme="dark"] .eli-ocr-pay-icon,
html[data-theme="dark"] .eli-channel-tag,
html[data-theme="dark"] .eli-channel-btn,
html[data-theme="dark"] .eli-faq-item summary::after,
html[data-theme="dark"] .eli-search-close,
html[data-theme="dark"] .eli-search-quick a,
html[data-theme="dark"] .eli-event-close,
html[data-theme="dark"] .empty-news-badge,
html[data-theme="dark"] .admin-news-placeholder,
html[data-theme="dark"] .eli-ch-method-tab,
html[data-theme="dark"] .confirm-cancel,
html[data-theme="dark"] .admin-confirm-close,
html[data-theme="dark"] .admin-confirm-note,
html[data-theme="dark"] .audio-control,
html[data-theme="dark"] .eli-step-pill:not(.is-current) {
  background: #281144 !important;
  border-color: #68409e !important;
  color: #f6eeff !important;
}

/* Ensure NO title, subtitle, strong, paragraph, or small text is ever dark or white-on-white in Dark Mode */
html[data-theme="dark"] main h1,
html[data-theme="dark"] main h2,
html[data-theme="dark"] main h3,
html[data-theme="dark"] main h4,
html[data-theme="dark"] main h5,
html[data-theme="dark"] main h6,
html[data-theme="dark"] main strong,
html[data-theme="dark"] main b,
html[data-theme="dark"] main label,
html[data-theme="dark"] main summary,
html[data-theme="dark"] main th,
html[data-theme="dark"] main td {
  color: #ffffff !important;
}
html[data-theme="dark"] main p,
html[data-theme="dark"] main li,
html[data-theme="dark"] main small,
html[data-theme="dark"] main .muted {
  color: #ede2ff !important;
}

/* Keep Yellow buttons & active yellow badges with dark purple text (#28104f) for sharp readability */
html[data-theme="dark"] main .btn-yellow,
html[data-theme="dark"] main .btn-yellow *,
html[data-theme="dark"] main .eli-home-cta,
html[data-theme="dark"] main .category-cta,
html[data-theme="dark"] main .eli-pro-format-cta,
html[data-theme="dark"] main .eli-filter-pill.is-active,
html[data-theme="dark"] main .eli-step-pill.is-current {
  background: #ffde00 !important;
  color: #28104f !important;
}

    /* Smooth Dark Mode / Light Mode Color Transition & Circular Ripple Animation */
    ::view-transition-old(root),
    ::view-transition-new(root) {
      animation: none;
      mix-blend-mode: normal;
    }
    html.eli-theme-transitioning,
    html.eli-theme-transitioning body,
    html.eli-theme-transitioning main,
    html.eli-theme-transitioning .topbar,
    html.eli-theme-transitioning .card,
    html.eli-theme-transitioning .info-card,
    html.eli-theme-transitioning .quiz-card,
    html.eli-theme-transitioning .eli-home-section,
    html.eli-theme-transitioning .eli-courses-showcase-strip,
    html.eli-theme-transitioning .eli-cefr-band-section,
    html.eli-theme-transitioning .eli-test-steps-section,
    html.eli-theme-transitioning .eli-format-highlight-card,
    html.eli-theme-transitioning .eli-cefr-card,
    html.eli-theme-transitioning .eli-test-step-card,
    html.eli-theme-transitioning .placement-category-grid .category,
    html.eli-theme-transitioning .eli-united-notice,
    html.eli-theme-transitioning .profile-menu-panel,
    html.eli-theme-transitioning .eli-search-dialog,
    html.eli-theme-transitioning .eli-luxury-footer,
    html.eli-theme-transitioning input,
    html.eli-theme-transitioning select,
    html.eli-theme-transitioning textarea {
      transition:
        background-color 0.58s cubic-bezier(0.22, 1, 0.36, 1),
        background 0.58s cubic-bezier(0.22, 1, 0.36, 1),
        color 0.45s cubic-bezier(0.22, 1, 0.36, 1),
        border-color 0.45s cubic-bezier(0.22, 1, 0.36, 1),
        box-shadow 0.58s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }
    .eli-theme-wave-overlay {
      position: fixed;
      inset: 0;
      z-index: 99999;
      pointer-events: none;
      background: radial-gradient(circle at var(--wave-x, 85%) var(--wave-y, 8%), rgba(255, 222, 0, 0.28) 0%, rgba(104, 62, 162, 0.32) 38%, transparent 72%);
      opacity: 0;
      transform: scale(0.4);
      animation: eliThemeWaveBurst 0.68s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }
    @keyframes eliThemeWaveBurst {
      0% { opacity: 0.95; transform: scale(0.35); }
      60% { opacity: 0.55; transform: scale(1.65); }
      100% { opacity: 0; transform: scale(2.3); }
    }
    .profile-theme-toggle > span:first-child {
      transition: transform 0.5s cubic-bezier(0.34, 1.56, 0.64, 1), background 0.35s ease, color 0.35s ease;
    }
    .profile-theme-toggle[aria-pressed="true"] > span:first-child {
      transform: rotate(180deg) scale(1.08);
      background: #ffde00 !important;
      color: #28104f !important;
    }
    .theme-switch {
      transition: background 0.35s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.35s ease !important;
    }
    .theme-switch i {
      transition: transform 0.38s cubic-bezier(0.34, 1.56, 0.64, 1), background 0.35s ease !important;
    }
    .profile-theme-toggle[aria-pressed="true"] .theme-switch {
      background: #47257A !important;
      box-shadow: 0 0 0 2px rgba(255, 222, 0, 0.55);
    }
    .profile-theme-toggle[aria-pressed="true"] .theme-switch i {
      background: #ffde00 !important;
    }

    @media(max-width:760px){.header-actions-group{width:100%;display:flex;justify-content:space-between;grid-column:1/-1}.profile-menu{flex:1}.profile-menu-trigger{width:100%;justify-content:center}.profile-menu-panel{left:0;right:auto;width:min(100%,320px)}}
  
/* Keep all yellow text/badges/eyebrows in page headers & hero sections yellow in Dark Mode */
html.dark header [style*="#facc15"], html.dark header [style*="#eab308"], html.dark header [style*="#fbbf24"],
html.dark header [style*="#ffd700"], html.dark header [style*="#ffe600"], html.dark header [style*="#f59e0b"],
html.dark header [style*="yellow"], html.dark header [style*="gold"],
html.dark section:first-of-type [style*="#facc15"], html.dark section:first-of-type [style*="#eab308"],
html.dark section:first-of-type [style*="#fbbf24"], html.dark section:first-of-type [style*="yellow"],
html.dark [class*="hero"] [style*="#facc15"], html.dark [class*="hero"] [style*="#eab308"],
html.dark [class*="hero"] [style*="#fbbf24"], html.dark [class*="hero"] [style*="yellow"],
html.dark [class*="banner"] [style*="#facc15"], html.dark [class*="banner"] [style*="#eab308"],
html.dark [class*="page-header"] [style*="#facc15"], html.dark [class*="page-header"] [style*="#eab308"],
html.dark .hero-eyebrow, html.dark .hero-badge, html.dark .hero-kicker, html.dark .hero-pill,
html.dark .page-eyebrow, html.dark .section-eyebrow, html.dark .eyebrow, html.dark .kicker,
html.dark [class*="eyebrow"], html.dark [class*="kicker"], html.dark [class*="tagline"],
body.dark [class*="eyebrow"], body.dark [class*="kicker"], body.dark [class*="tagline"],
[data-theme="dark"] [class*="eyebrow"], [data-theme="dark"] [class*="kicker"], [data-theme="dark"] [class*="tagline"] {
    color: #facc15 !important;
    -webkit-text-fill-color: #facc15 !important;
}
</style>
<script>
(function() {
  function lockHeaderYellows() {
    // Capture any element with yellow/gold color in top headers/hero sections before dark mode overrides it
    const isDark = document.documentElement.classList.contains('dark') ||
                   document.body.classList.contains('dark') ||
                   document.documentElement.getAttribute('data-theme') === 'dark';
    if (isDark) return;
    document.querySelectorAll('header *, section:first-of-type *, [class*="hero"] *, [class*="banner"] *, [class*="header"] *').forEach(el => {
      const c = getComputedStyle(el).color;
      const m = c && c.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);
      if (m) {
        const r = +m[1], g = +m[2], b = +m[3];
        if (r >= 180 && g >= 140 && b <= 110 && (r - b) >= 85) {
          el.classList.add('eli-keep-yellow');
          el.style.setProperty('--eli-orig-yellow', c);
        }
      }
    });
  }
  const styleEl = document.createElement('style');
  styleEl.textContent = 'html.dark .eli-keep-yellow, body.dark .eli-keep-yellow, [data-theme="dark"] .eli-keep-yellow { color: var(--eli-orig-yellow, #facc15) !important; -webkit-text-fill-color: var(--eli-orig-yellow, #facc15) !important; }';
  document.head.appendChild(styleEl);
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', lockHeaderYellows);
  } else {
    lockHeaderYellows();
  }
})();
</script>
</header>
<main>
  {% with messages = get_flashed_messages(with_categories=true) %}
    {% if messages %}
      <div class="eli-notice-stack" id="eli-notice-stack" role="status" aria-live="polite">
        {% set _seen_msgs = [] %}
        {% for category, message in messages if message not in _seen_msgs %}
          {% set _ = _seen_msgs.append(message) %}
          {% set cat = category if category in ('register', 'logout', 'welcome', 'success', 'error', 'info', 'level_warning') else 'info' %}
          {% set parts = message.split('||', 1) %}
          <div class="eli-united-notice is-{{ cat }}" data-notice-cat="{{ cat }}">
            <div class="eli-notice-icon" aria-hidden="true" style="background:#ffffff !important;padding:3px;border:1.5px solid #e5d8f4;box-shadow:0 4px 12px rgba(40,16,79,0.14)">
              <img src="{{ url_for('static', filename='eli-logo.png') }}" alt="ELI" style="width:100%;height:100%;object-fit:contain;border-radius:7px;display:block">
            </div>
            <div class="eli-notice-body">
              <span class="eli-notice-tag">
                {% if cat == 'level_warning' %}🎓 LEVEL REQUIREMENT{% elif cat == 'register' %}NEW STUDENT{% elif cat == 'welcome' %}SIGNED IN{% elif cat == 'logout' %}LOGGED OUT{% elif cat == 'success' %}SUCCESS{% elif cat == 'error' %}ALERT{% else %}NOTICE{% endif %}
              </span>
              <strong>
                {% if parts|length > 1 %}
                  {{ parts[0] }}
                {% elif cat == 'register' %}
                  Welcome to the ELI Family!
                {% elif cat == 'logout' %}
                  See You Soon!
                {% elif cat == 'welcome' %}
                  Welcome Back!
                {% elif cat == 'success' %}
                  Done!
                {% elif cat == 'level_warning' %}
                  Level Requirement Check
                {% elif cat == 'error' %}
                  Please Check
                {% else %}
                  ELI Notice
                {% endif %}
              </strong>
              <p>{{ parts[1] if parts|length > 1 else message }}</p>
            </div>
            <div class="eli-notice-actions">
              {% if cat == 'level_warning' %}
                <a class="eli-notice-btn" style="background:#ffde00;color:#28104f;font-weight:900" href="{{ url_for('placement_test_page') }}">Take Placement Test →</a>
              {% endif %}
              {% if cat == 'logout' %}
                <a class="eli-notice-btn" href="{{ url_for('student_login') }}">Log In</a>
              {% elif cat in ('welcome', 'register') and student_logged_in %}
                <a class="eli-notice-btn" href="{{ url_for('student_account') }}">My Dashboard →</a>
              {% endif %}
              <button type="button" class="eli-notice-close" aria-label="Dismiss message" onclick="window.eliDismissNotice(this.closest('.eli-united-notice'))">×</button>
            </div>
            <span class="eli-notice-timer" aria-hidden="true"></span>
          </div>
        {% endfor %}
      </div>
    {% endif %}
  {% endwith %}
  {{ content|safe }}
</main>
<style>
  /* United Notification & Message Banner System — Floating Fixed Viewport Overlay (Always Visible Anywhere on Page) */
  .eli-notice-stack {
    position: fixed;
    top: 76px;
    left: 50%;
    transform: translateX(-50%);
    z-index: 99995;
    display: grid;
    gap: 10px;
    width: min(94vw, 760px);
    max-width: 760px;
    margin: 0;
    pointer-events: none;
  }
  .eli-notice-stack .eli-united-notice {
    pointer-events: auto;
    box-shadow: 0 20px 50px rgba(28, 10, 54, 0.24), 0 0 0 1px rgba(255, 222, 0, 0.45);
  }
  @media (max-width: 760px) {
    .eli-notice-stack {
      top: 68px;
      width: min(95vw, 540px);
    }
  }
  .eli-united-notice {
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 10px 16px 12px;
    max-height: 160px;
    border: 1px solid #e5d8f4;
    border-left: 5px solid var(--yellow);
    border-radius: 15px;
    background: linear-gradient(105deg, #ffffff 0%, #faf6ff 100%);
    box-shadow: 0 10px 26px rgba(43, 20, 65, 0.10);
    opacity: 1;
    transform: translate3d(0, 0, 0) scale(1);
    filter: blur(0);
    animation: eliNoticeEnter 0.48s cubic-bezier(0.22, 1, 0.36, 1) both;
    transition:
      opacity 0.42s cubic-bezier(0.22, 1, 0.36, 1),
      transform 0.42s cubic-bezier(0.22, 1, 0.36, 1),
      filter 0.42s ease,
      max-height 0.42s cubic-bezier(0.22, 1, 0.36, 1),
      margin 0.42s cubic-bezier(0.22, 1, 0.36, 1),
      padding 0.42s cubic-bezier(0.22, 1, 0.36, 1),
      border-width 0.42s ease;
    will-change: opacity, transform, max-height;
  }
  .eli-united-notice.is-hiding {
    opacity: 0 !important;
    transform: translate3d(0, -14px, 0) scale(0.97) !important;
    filter: blur(3px);
    max-height: 0 !important;
    margin-top: 0 !important;
    margin-bottom: 0 !important;
    padding-top: 0 !important;
    padding-bottom: 0 !important;
    border-top-width: 0 !important;
    border-bottom-width: 0 !important;
    pointer-events: none;
  }
  /* Distinct First-Time Registration Celebration Style */
  .eli-united-notice.is-register {
    border-left: 5px solid #ffde00;
    background: linear-gradient(105deg, #fffdf2 0%, #f6eeff 55%, #ffffff 100%);
    border-color: #e4cff8;
    box-shadow: 0 12px 30px rgba(77, 42, 135, 0.14);
  }
  .eli-united-notice.is-logout,
  .eli-united-notice.is-welcome {
    border-left-color: #ffde00;
  }
  .eli-united-notice.is-success {
    border-left-color: #16a34a;
  }
  .eli-united-notice.is-info {
    border-left-color: #5d2d86;
  }
  .eli-united-notice.is-error {
    border-left-color: #e11d48;
    background: linear-gradient(105deg, #ffffff 0%, #fff7f9 100%);
    border-color: #f5d0da;
  }
  .eli-notice-icon {
    flex: 0 0 32px;
    width: 32px;
    height: 32px;
    border-radius: 10px;
    display: grid;
    place-items: center;
    font-size: 15px;
    font-weight: 900;
    background: #fff6bf;
    color: #28104f;
    animation: eliNoticeIconPop 0.55s cubic-bezier(0.34, 1.56, 0.64, 1) 0.1s both;
  }
  .eli-united-notice.is-register .eli-notice-icon {
    background: linear-gradient(135deg, #ffde00, #ffe96b);
    color: #28104f;
    box-shadow: 0 4px 12px rgba(255, 222, 0, 0.4);
  }
  .eli-united-notice.is-success .eli-notice-icon {
    background: #e7f8ed;
    color: #15803d;
  }
  .eli-united-notice.is-info .eli-notice-icon {
    background: #f1e8fb;
    color: #5d2d86;
  }
  .eli-united-notice.is-error .eli-notice-icon {
    background: #ffe4ea;
    color: #be123c;
  }
  .eli-notice-tag {
    display: inline-flex;
    align-items: center;
    padding: 3px 8px;
    border-radius: 999px;
    background: #efe6fc;
    color: #4d2a87;
    font-size: 10px;
    font-weight: 900;
    letter-spacing: 0.9px;
    text-transform: uppercase;
    white-space: nowrap;
  }
  .eli-united-notice.is-register .eli-notice-tag {
    background: #ffde00;
    color: #28104f;
  }
  .eli-united-notice.is-success .eli-notice-tag {
    background: #dcfce7;
    color: #15803d;
  }
  .eli-united-notice.is-error .eli-notice-tag {
    background: #ffe4ea;
    color: #be123c;
  }
  .eli-notice-body {
    flex: 1;
    min-width: 0;
    display: flex;
    align-items: center;
    gap: 9px;
    flex-wrap: wrap;
  }
  .eli-notice-body strong {
    color: #28104f;
    font-family: Georgia, "Times New Roman", serif !important;
    font-size: 15px;
    line-height: 1.25;
    margin: 0;
    white-space: nowrap;
  }
  .eli-united-notice.is-error .eli-notice-body strong {
    color: #9f1239;
  }
  .eli-notice-body p {
    margin: 0;
    color: #6b5e7a;
    font-size: 13px;
    line-height: 1.4;
  }
  .eli-notice-actions {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;
  }
  .eli-notice-btn {
    display: inline-flex;
    align-items: center;
    padding: 6px 12px;
    border-radius: 9px;
    background: var(--purple);
    color: #ffffff !important;
    text-decoration: none;
    font-size: 12px;
    font-weight: 800;
    transition: transform 0.2s ease, filter 0.2s ease;
    white-space: nowrap;
  }
  .eli-united-notice.is-register .eli-notice-btn {
    background: linear-gradient(135deg, #47257A, #6c3fb3);
    box-shadow: 0 4px 12px rgba(71, 37, 122, 0.25);
  }
  .eli-notice-btn:hover {
    transform: translateY(-1px);
    filter: brightness(1.08);
  }
  .eli-notice-close {
    width: 26px;
    height: 26px;
    border-radius: 50%;
    border: 1px solid #eadff4;
    background: #f7f2fc;
    color: #5d2d86;
    font-size: 15px;
    line-height: 1;
    cursor: pointer;
    display: grid;
    place-items: center;
    transition: background 0.2s ease, transform 0.2s ease;
  }
  .eli-notice-close:hover {
    background: var(--purple);
    color: #ffffff;
    border-color: var(--purple);
    transform: rotate(90deg) scale(1.08);
  }
  /* Sleek Animated Progress Bar at Bottom Edge of Banner */
  .eli-notice-timer {
    position: absolute;
    left: 0;
    bottom: 0;
    height: 3px;
    width: 100%;
    background: linear-gradient(90deg, var(--yellow), #9c64f7, var(--pink));
    transform-origin: left center;
    animation: eliNoticeTimerShrink 13s linear forwards;
  }
  .eli-united-notice:hover .eli-notice-timer {
    animation-play-state: paused;
  }
  html[data-theme="dark"] .eli-united-notice {
    background: linear-gradient(105deg, #3b1f63 0%, #301752 100%) !important;
    border-color: #663e9c !important;
    border-left-color: #ffde00 !important;
  }
  html[data-theme="dark"] .eli-united-notice.is-register {
    background: linear-gradient(105deg, #47257A 0%, #351a5c 100%) !important;
    border-color: #8252c4 !important;
  }
  html[data-theme="dark"] .eli-notice-icon {
    background: #ffde00 !important;
    color: #28104f !important;
  }
  html[data-theme="dark"] .eli-notice-tag {
    background: rgba(255, 222, 0, 0.18) !important;
    color: #ffde00 !important;
  }
  html[data-theme="dark"] .eli-notice-body strong {
    color: #ffffff !important;
  }
  html[data-theme="dark"] .eli-notice-body p {
    color: #dfd0f5 !important;
  }
  html[data-theme="dark"] .eli-notice-close {
    background: #4b287a !important;
    border-color: #6d44a6 !important;
    color: #ffffff !important;
  }
  @keyframes eliNoticeEnter {
    0% {
      opacity: 0;
      transform: translate3d(0, -18px, 0) scale(0.96);
      filter: blur(4px);
    }
    65% {
      opacity: 1;
      transform: translate3d(0, 3px, 0) scale(1.005);
      filter: blur(0);
    }
    100% {
      opacity: 1;
      transform: translate3d(0, 0, 0) scale(1);
      filter: blur(0);
    }
  }
  @keyframes eliNoticeIconPop {
    0% { transform: scale(0.5) rotate(-14deg); opacity: 0; }
    100% { transform: scale(1) rotate(0deg); opacity: 1; }
  }
  @keyframes eliNoticeTimerShrink {
    from { transform: scaleX(1); }
    to { transform: scaleX(0); }
  }
  @media (max-width: 600px) {
    .eli-united-notice {
      padding: 9px 12px 11px;
      gap: 9px;
    }
    .eli-notice-body {
      flex-direction: column;
      align-items: flex-start;
      gap: 3px;
    }
  }
</style>
<script>
(() => {
  window.eliDismissNotice = function(notice) {
    if (!notice || notice.classList.contains('is-hiding')) return;
    notice.classList.add('is-hiding');
    window.setTimeout(() => {
      const stack = notice.closest('.eli-notice-stack');
      notice.remove();
      if (stack && !stack.querySelector('.eli-united-notice')) {
        stack.remove();
      }
    }, 430);
  };

  const notices = document.querySelectorAll('.eli-united-notice');
  if (!notices.length) return;
  notices.forEach((notice, idx) => {
    if (notice.dataset.noticeCat === 'logout') {
      try {
        Object.keys(sessionStorage).forEach(k => {
          if (k.startsWith('eli-home-welcome-shown:')) sessionStorage.removeItem(k);
        });
      } catch (e) {}
    }
    let timer = window.setTimeout(() => {
      window.eliDismissNotice(notice);
    }, 13000 + idx * 400);
    notice.addEventListener('mouseenter', () => window.clearTimeout(timer));
    notice.addEventListener('mouseleave', () => {
      timer = window.setTimeout(() => {
        window.eliDismissNotice(notice);
      }, 6000);
    });
  });
})();
</script>
<footer class="eli-luxury-footer">
  <div class="eli-footer-container">
    {% if site_pages_cfg is not defined or site_pages_cfg.show_footer_offers != 0 %}
    <!-- Top Functional ELI Program Selection Box (Editable from Admin Dashboard) -->
    <div class="eli-footer-top" id="eli-world-hub" style="max-width:860px">
      {% set default_badge = "✦ EXPLORE ELI INSTITUTE PROGRAMS" %}
      {% set default_title = "Choose Your English Program at ELI" %}
      {% set default_sub = "Select your program below and enter your contact details to receive program information and schedule guidance." %}
      {% set raw_badge = (site_pages_cfg.footer_offer_badge if site_pages_cfg is defined else default_badge) %}
      {% set raw_title = (site_pages_cfg.footer_offer_title if site_pages_cfg is defined else default_title) %}
      {% set raw_sub = (site_pages_cfg.footer_offer_subtitle if site_pages_cfg is defined else default_sub) %}
      <span class="eli-world-badge">{{ default_badge if ('VOUCHER' in raw_badge or 'OFFER' in raw_badge) else raw_badge }}</span>
      <h2>{{ default_title if ('Offer' in raw_title or 'Voucher' in raw_title) else raw_title }}</h2>
      <p>{{ default_sub if ('Voucher' in raw_sub or 'Discount' in raw_sub) else raw_sub }}</p>

      {% set prog_opts = footer_program_options if footer_program_options is defined and footer_program_options else [] %}
      {% set first_opt_title = prog_opts[0].title if prog_opts else 'Adults Program (15+)' %}

      <form class="eli-world-form" id="eli-world-form" method="post" action="{{ url_for('world_of_eli_subscribe') }}">
        <input type="hidden" name="_csrf_token" value="{{ session.get('_csrf_token', '') }}">
        <input type="hidden" name="interest_tag" id="eli-world-interest" value="{{ first_opt_title }}">

        <div class="eli-world-chips" role="group" aria-label="Select your program">
          {% if prog_opts %}
            {% for opt in prog_opts %}
              <button type="button" class="eli-world-chip {% if loop.first %}is-selected{% endif %}" data-interest="{{ opt.title }}">{{ opt.badge_text or opt.title }}</button>
            {% endfor %}
          {% else %}
            <button type="button" class="eli-world-chip is-selected" data-interest="Adults Program (15+)">🎓 Adults (15+)</button>
            <button type="button" class="eli-world-chip" data-interest="Teens Program (10–14)">🚀 Teens (10–14)</button>
            <button type="button" class="eli-world-chip" data-interest="Kids Program (5–9)">🌟 Kids (5–9)</button>
          {% endif %}
        </div>

        <div class="eli-footer-subscribe eli-world-inputs" style="max-width:820px !important">
          <input type="text" name="full_name" placeholder="Your Full Name *" required maxlength="100" aria-label="Your full name">
          <input type="tel" name="phone_number" placeholder="Phone Number (06 59...)" maxlength="30" aria-label="Your phone number">
          <input type="email" name="email_address" placeholder="Email Address (for program info)" maxlength="160" aria-label="Your email address">
          <button type="submit" id="eli-world-submit">Send Request →</button>
        </div>
      </form>

      <div class="eli-world-success" id="eli-world-success" hidden>
        <div class="eli-world-success-icon">✓</div>
        <h3 id="eli-world-success-title">Your Program Inquiry is Confirmed!</h3>
        <p id="eli-world-success-msg"></p>
        <div class="eli-world-success-actions">
          <a class="btn btn-yellow" href="{{ url_for('placement_test_page') }}">Start Free Placement Test →</a>
          <a class="btn" style="background:rgba(255,255,255,.15);color:#fff;border:1px solid rgba(255,255,255,.35)" href="{{ url_for('courses') }}">Explore Courses</a>
        </div>
      </div>

      <small class="eli-footer-disclaimer">Direct guidance from ELI Institute Biskra · We will contact you shortly.</small>
    </div>

    <div class="eli-footer-divider"></div>
    {% endif %}

    {% if site_pages_cfg is not defined or site_pages_cfg.show_footer_columns != 0 %}
    <!-- Multi-Column Links Section -->
    <div class="eli-footer-columns">
      <!-- Column 1: Brand Info -->
      <div class="eli-footer-col eli-footer-brand-col">
        <h3>ELI INSTITUTE</h3>
        <span class="eli-footer-subtitle">{{ site_pages_cfg.footer_brand_tagline if site_pages_cfg is defined else "English Beyond Imagination" }}</span>
        <p>{{ site_pages_cfg.footer_brand_bio if site_pages_cfg is defined else "At ELI Institute, each course is designed with passion and expertise to help Kids, Teens, and Adults speak English with confidence." }}</p>
        {% if site_pages_cfg is not defined or site_pages_cfg.show_footer_socials != 0 %}
        <div class="eli-footer-socials">
          <a href="{{ contact_cfg.facebook_url if contact_cfg is defined and contact_cfg.facebook_url else 'https://www.facebook.com/elibiskra' }}" target="_blank" rel="noopener" aria-label="Facebook" title="Facebook"><svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 22v-8.2h2.8l.4-3.2h-3.2V8.6c0-.9.3-1.6 1.6-1.6h1.7V4.1c-.3 0-1.3-.1-2.5-.1-2.5 0-4.1 1.5-4.1 4.2v2.4H7.5v3.2h2.7V22h3.3z"/></svg></a>
          <a href="{{ contact_cfg.instagram_url if contact_cfg is defined and contact_cfg.instagram_url else 'https://www.instagram.com/elibiskra/' }}" target="_blank" rel="noopener" aria-label="Instagram" title="Instagram"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="2.5" width="19" height="19" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg></a>
          <a href="{{ url_for('courses') }}" aria-label="Courses" title="Courses">▣</a>
          <a href="{{ url_for('placement_test_page') }}" aria-label="Placement Test" title="Placement Test">✎</a>
          <a href="{{ contact_cfg.maps_url if contact_cfg is defined else 'https://www.google.com/maps/search/?api=1&query=Elibiskra' }}" target="_blank" rel="noopener" aria-label="Elibiskra on Google Maps" title="Google Maps">📍</a>
        </div>
        {% endif %}
      </div>

      <!-- Column 2: Courses / Programs -->
      <div class="eli-footer-col">
        <h4>PROGRAMS</h4>
        <ul>
          <li><a href="{{ url_for('home') }}">Home</a></li>
          <li><a href="{{ url_for('courses') }}">All Courses</a></li>
          <li><a href="{{ url_for('placement_test_page') }}">Placement Test</a></li>
          <li><a href="{{ url_for('news_events') }}">News &amp; Events</a></li>
        </ul>
      </div>

      <!-- Column 3: About ELI -->
      <div class="eli-footer-col">
        <h4>ELI INSTITUTE</h4>
        <ul>
          <li><a href="{{ url_for('about_eli') }}">About Us</a></li>
          <li><a href="{{ url_for('test_info') }}">How the Test Works</a></li>
          <li><a href="{{ url_for('contact') }}">Contact</a></li>
          <li><a href="{{ url_for('student_login') }}">Student Portal</a></li>
          <li><a href="{{ url_for('terms_privacy') }}">Terms &amp; Privacy Policy</a></li>
        </ul>
      </div>

      <!-- Column 4: Help & Support -->
      <div class="eli-footer-col">
        <h4>HELP &amp; INFO</h4>
        <ul>
          <li><a href="{{ url_for('placement_test_page') }}">Level Guide (A0–C1)</a></li>
          <li><a href="{{ url_for('courses') }}">Online &amp; Live Courses</a></li>
          <li><a href="{{ url_for('schedules') }}">Class Schedules</a></li>
          <li><a href="https://www.google.com/maps/search/?api=1&query=Elibiskra" target="_blank" rel="noopener">Location: Elibiskra</a></li>
        </ul>
      </div>

      <!-- Column 5: Follow Us -->
      <div class="eli-footer-col">
        <h4>FOLLOW US</h4>
        <ul>
          {% if contact_cfg is not defined or contact_cfg.facebook_url %}
          <li><a href="{{ contact_cfg.facebook_url if contact_cfg is defined and contact_cfg.facebook_url else 'https://www.facebook.com/elibiskra' }}" target="_blank" rel="noopener">Facebook ({{ contact_cfg.facebook_handle if contact_cfg is defined and contact_cfg.facebook_handle else 'ELI Institute Biskra' }})</a></li>
          {% endif %}
          <li><a href="{{ contact_cfg.instagram_url if contact_cfg is defined else 'https://www.instagram.com/elibiskra/' }}" target="_blank" rel="noopener">Instagram ({{ contact_cfg.instagram_handle if contact_cfg is defined else '@elibiskra' }})</a></li>
          {% if contact_cfg is not defined or contact_cfg.phone1 %}<li><a href="tel:{{ (contact_cfg.phone1 if contact_cfg is defined else '0659720821')|replace(' ', '') }}">{{ contact_cfg.phone1 if contact_cfg is defined else '06 59 72 08 21' }}</a></li>{% endif %}
          {% if contact_cfg is not defined or contact_cfg.phone2 %}<li><a href="tel:{{ (contact_cfg.phone2 if contact_cfg is defined else '0555075530')|replace(' ', '') }}">{{ contact_cfg.phone2 if contact_cfg is defined else '05 55 07 55 30' }}</a></li>{% endif %}
          <li><a href="{{ contact_cfg.maps_url if contact_cfg is defined else 'https://www.google.com/maps/search/?api=1&query=Elibiskra' }}" target="_blank" rel="noopener">Google Maps: Elibiskra ↗</a></li>
        </ul>
      </div>
    </div>

    <div class="eli-footer-divider"></div>
    {% endif %}

    <!-- Bottom Legal & Copyright Bar (Algerian Law 18-05 & 18-07 Compliant) -->
    <div class="eli-footer-bottom" style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;text-align:left">
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px 18px">
        <a href="{{ url_for('terms_privacy') }}" style="color:#ffde00;font-weight:800;text-decoration:none">Terms of Service &amp; Privacy Policy</a>
        <span style="opacity:.45">·</span>
        <a href="{{ url_for('courses') }}" style="color:rgba(255,255,255,.9);text-decoration:none">Pricing &amp; Programs</a>
        <span style="opacity:.45">·</span>
        <a href="{{ url_for('contact') }}" style="color:rgba(255,255,255,.9);text-decoration:none">Help &amp; Contact</a>
      </div>
      <div>
        {{ site_pages_cfg.footer_copyright if site_pages_cfg is defined else "© 2026 ELI Institute (Elibiskra) · All rights reserved." }}
      </div>
    </div>
  </div>
</footer>
<style>
  /* Vibrant ELI Royal Purple Gradient Footer */
  .eli-luxury-footer {
    background: linear-gradient(135deg, #47257A 0%, #5e339e 52%, #3b1c69 100%);
    color: #f6f2fc;
    padding: 64px 5% 34px;
    margin-top: 64px;
    border-top: 4px solid var(--yellow, #ffde00);
    box-shadow: 0 -12px 38px rgba(71, 37, 122, 0.16);
    font-family: var(--eli-body-font, "Segoe UI", Arial, sans-serif);
  }
  .eli-footer-container {
    max-width: 1400px;
    margin: 0 auto;
  }
  .eli-footer-top {
    text-align: center;
    max-width: 640px;
    margin: 0 auto 46px;
  }
  .eli-footer-top h2 {
    color: #ffffff !important;
    font-family: Georgia, "Times New Roman", serif !important;
    font-style: italic;
    font-size: clamp(26px, 3.2vw, 38px);
    font-weight: 500;
    margin: 0 0 12px;
    letter-spacing: -0.3px;
  }
  .eli-footer-top p {
    color: rgba(255, 255, 255, 0.9) !important;
    font-size: 15px;
    margin: 0 0 24px;
    line-height: 1.65;
  }
  .eli-footer-subscribe {
    display: flex;
    gap: 10px;
    justify-content: center;
    align-items: center;
    max-width: 500px;
    margin: 0 auto 14px;
  }
  .eli-footer-subscribe input {
    flex: 1;
    min-height: 48px;
    padding: 11px 20px;
    border-radius: 999px;
    border: 1px solid rgba(255, 255, 255, 0.35);
    background: rgba(255, 255, 255, 0.14) !important;
    color: #ffffff !important;
    font-size: 14px;
    outline: none;
    backdrop-filter: blur(6px);
  }
  .eli-footer-subscribe input::placeholder {
    color: rgba(255, 255, 255, 0.75) !important;
  }
  .eli-footer-subscribe input:focus {
    border-color: var(--yellow, #ffde00);
    background: rgba(255, 255, 255, 0.22) !important;
  }
  .eli-footer-subscribe button {
    min-height: 48px;
    padding: 0 28px;
    border-radius: 999px;
    border: 0;
    background: var(--yellow, #ffde00);
    color: #28104f !important;
    font-size: 13px;
    font-weight: 850;
    letter-spacing: 0.6px;
    text-transform: uppercase;
    cursor: pointer;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.18);
    transition: transform 0.2s, filter 0.2s;
    white-space: nowrap;
  }
  .eli-footer-subscribe button:hover {
    filter: brightness(1.06);
    transform: translateY(-2px);
  }
  .eli-footer-disclaimer {
    display: block;
    color: rgba(255, 255, 255, 0.75);
    font-size: 11.5px;
    line-height: 1.5;
  }
  .eli-world-badge {
    display: inline-block;
    padding: 6px 14px;
    border-radius: 999px;
    background: rgba(255, 222, 0, 0.16);
    border: 1px solid rgba(255, 222, 0, 0.48);
    color: var(--yellow, #ffde00);
    font-size: 11px;
    font-weight: 900;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    margin-bottom: 12px;
  }
  .eli-world-chips {
    display: flex;
    justify-content: center;
    gap: 8px;
    flex-wrap: wrap;
    margin: 0 auto 18px;
  }
  .eli-world-chip {
    padding: 8px 14px;
    border-radius: 999px;
    border: 1px solid rgba(255, 255, 255, 0.28);
    background: rgba(255, 255, 255, 0.10);
    color: #ffffff;
    font-size: 12.5px;
    font-weight: 750;
    cursor: pointer;
    transition: all 0.22s cubic-bezier(0.22, 1, 0.36, 1);
  }
  .eli-world-chip:hover {
    border-color: var(--yellow, #ffde00);
    transform: translateY(-2px);
  }
  .eli-world-chip.is-selected {
    background: var(--yellow, #ffde00);
    color: #28104f;
    border-color: var(--yellow, #ffde00);
    font-weight: 850;
    box-shadow: 0 6px 18px rgba(255, 222, 0, 0.32);
  }
  .eli-world-inputs {
    max-width: 720px !important;
  }
  .eli-world-success {
    padding: 24px;
    border-radius: 22px;
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 222, 0, 0.45);
    backdrop-filter: blur(10px);
    margin: 0 auto 14px;
    animation: eliNoticeEnter 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
  }
  .eli-world-success-icon {
    width: 48px;
    height: 48px;
    margin: 0 auto 10px;
    border-radius: 14px;
    display: grid;
    place-items: center;
    background: var(--yellow, #ffde00);
    color: #28104f;
    font-size: 24px;
  }
  .eli-world-success h3 {
    color: #ffffff !important;
    margin: 0 0 6px;
    font-size: 22px;
  }
  .eli-world-success p {
    margin: 0 0 16px !important;
    color: rgba(255, 255, 255, 0.92) !important;
  }
  .eli-world-success-actions {
    display: flex;
    justify-content: center;
    gap: 10px;
    flex-wrap: wrap;
  }
  .eli-footer-divider {
    height: 1px;
    background: rgba(255, 255, 255, 0.2);
    margin: 34px 0;
  }
  .eli-footer-columns {
    display: grid;
    grid-template-columns: 1.6fr repeat(4, 1fr);
    gap: 32px;
    align-items: start;
  }
  .eli-footer-brand-col h3 {
    color: #ffffff !important;
    font-family: Georgia, "Times New Roman", serif !important;
    font-size: 20px;
    letter-spacing: 1px;
    margin: 0 0 6px;
  }
  .eli-footer-subtitle {
    display: block;
    color: var(--yellow, #ffde00);
    font-style: italic;
    font-weight: 700;
    font-size: 13.5px;
    margin-bottom: 14px;
  }
  .eli-footer-brand-col p {
    color: rgba(255, 255, 255, 0.86) !important;
    font-size: 13.5px;
    line-height: 1.75;
    margin: 0 0 18px;
    max-width: 310px;
  }
  .eli-footer-socials {
    display: flex;
    gap: 10px;
  }
  .eli-footer-socials a {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    border: 1px solid rgba(255, 255, 255, 0.35);
    background: rgba(255, 255, 255, 0.1);
    display: grid;
    place-items: center;
    color: #ffffff;
    text-decoration: none;
    font-size: 14px;
    transition: background 0.2s, border-color 0.2s, transform 0.2s, color 0.2s;
  }
  .eli-footer-socials a:hover {
    background: var(--yellow, #ffde00);
    color: #28104f;
    border-color: var(--yellow, #ffde00);
    transform: translateY(-2px);
  }
  .eli-footer-col h4 {
    color: var(--yellow, #ffde00) !important;
    font-family: var(--eli-body-font, "Segoe UI", sans-serif) !important;
    font-size: 12px;
    font-weight: 850;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    margin: 0 0 16px;
  }
  .eli-footer-col ul {
    list-style: none;
    padding: 0;
    margin: 0;
    display: grid;
    gap: 11px;
  }
  .eli-footer-col ul a {
    color: rgba(255, 255, 255, 0.88);
    text-decoration: none;
    font-size: 13.5px;
    transition: color 0.18s, padding-left 0.18s;
  }
  .eli-footer-col ul a:hover {
    color: var(--yellow, #ffde00);
    padding-left: 4px;
  }
  .eli-footer-bottom {
    text-align: center;
    font-size: 12.5px;
    color: rgba(255, 255, 255, 0.78);
  }
  @media (max-width: 920px) {
    .eli-footer-columns {
      grid-template-columns: repeat(2, 1fr);
    }
    .eli-footer-brand-col {
      grid-column: 1 / -1;
    }
  }
  @media (max-width: 560px) {
    .eli-luxury-footer {
      padding: 44px 18px 26px;
    }
    .eli-footer-subscribe {
      flex-direction: column;
    }
    .eli-footer-subscribe input,
    .eli-footer-subscribe button {
      width: 100%;
    }
    .eli-footer-columns {
      grid-template-columns: 1fr;
      gap: 24px;
    }
  }
</style>
<script>
(()=>{
  const root=document.documentElement,
        topbar=document.querySelector('.topbar'),
        menu=document.getElementById('eli-profile-menu'),
        trigger=document.getElementById('profile-menu-trigger'),
        themeBtn=document.getElementById('profile-theme-toggle'),
        status=document.getElementById('theme-status'),
        searchTrigger=document.getElementById('eli-search-trigger'),
        searchModal=document.getElementById('eli-search-modal'),
        searchBackdrop=document.getElementById('eli-search-backdrop'),
        searchClose=document.getElementById('eli-search-close'),
        searchInput=document.getElementById('eli-search-input');

  // Sticky Header Scroll Shadow
  if(topbar){
    window.addEventListener('scroll',()=>{
      if(window.scrollY > 18) topbar.classList.add('is-scrolled');
      else topbar.classList.remove('is-scrolled');
    },{passive:true});
  }

  // Dark Mode Sync
  const saved=localStorage.getItem('eli-theme');
  if(saved==='dark')root.setAttribute('data-theme','dark');

  // Automatic Dark-Mode Surface & Text Contrast Guard (Zero White Boxes in Dark Mode!)
  const ORIG_INLINE_STYLES = new WeakMap();
  function enforceDarkModeSurfaces() {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    const rootScope = document.querySelector('main');
    if (!rootScope) return;
    rootScope.querySelectorAll('*').forEach(el => {
      if (el.id === 'eli-certificate-canvas' || el.closest('#eli-certificate-canvas') || el.tagName === 'IMG' || el.tagName === 'VIDEO' || el.tagName === 'SVG' || el.tagName === 'PATH') {
        return;
      }
      const inlineStyle = el.getAttribute('style') || '';
      if (isDark) {
        if (!ORIG_INLINE_STYLES.has(el) && inlineStyle) {
          ORIG_INLINE_STYLES.set(el, inlineStyle);
        }
        const cs = window.getComputedStyle(el);
        const bg = cs.backgroundColor || '';
        const bgImg = cs.backgroundImage || '';
        // Detect any white or near-white background (rgb(r,g,b) where r>225, g>220, b>230)
        const m = bg.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);
        const isLightBg = m && Number(m[1]) >= 225 && Number(m[2]) >= 218 && Number(m[3]) >= 225;
        const hasLightGradient = /#fff|#faf|#fcf|#fdf|#f7f|#f6f|#f5f|#f4e|#f3e|#f2e|#f1e|#f0e|255,\s*255,\s*255/i.test(inlineStyle);
        if ((isLightBg || hasLightGradient) && !el.classList.contains('btn-yellow')) {
          el.style.setProperty('background', 'linear-gradient(145deg, #361b5c 0%, #2b134a 100%)', 'important');
          el.style.setProperty('border-color', '#6e45a8', 'important');
          el.style.setProperty('color', '#ffffff', 'important');
          el.setAttribute('data-eli-dm-adjusted', '1');
        }
        // Also ensure no dark text color remains on dark purple backgrounds
        const cm = (cs.color || '').match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);
        if (cm && Number(cm[1]) < 130 && Number(cm[2]) < 110 && Number(cm[3]) < 160) {
          const isInsideYellow = el.classList.contains('btn-yellow') || el.closest('.btn-yellow, .eli-home-cta, .category-cta, .eli-pro-format-cta, [style*="background:#ffde00"], [style*="background: #ffde00"]');
          if (!isInsideYellow) {
            el.style.setProperty('color', '#f8f4ff', 'important');
            el.setAttribute('data-eli-dm-adjusted', '1');
          }
        }
      } else if (el.getAttribute('data-eli-dm-adjusted') === '1') {
        el.removeAttribute('data-eli-dm-adjusted');
        if (ORIG_INLINE_STYLES.has(el)) {
          el.setAttribute('style', ORIG_INLINE_STYLES.get(el));
        } else {
          el.removeAttribute('style');
        }
      }
    });
  }

  const sync=()=>{
    if(themeBtn){
      const dark=root.getAttribute('data-theme')==='dark';
      themeBtn.setAttribute('aria-pressed',dark?'true':'false');
      if(status)status.textContent=dark?'Dark appearance is on':'Switch appearance';
    }
    enforceDarkModeSurfaces();
  };
  sync();
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', enforceDarkModeSurfaces);
  }
  window.addEventListener('load', enforceDarkModeSurfaces);

  if(trigger&&menu){
    trigger.addEventListener('click',()=>{
      const open=menu.classList.toggle('open');
      trigger.setAttribute('aria-expanded',open?'true':'false');
    });
    document.addEventListener('click',e=>{
      if(!menu.contains(e.target)){
        menu.classList.remove('open');
        trigger.setAttribute('aria-expanded','false');
      }
    });
  }

  if(themeBtn){
    themeBtn.addEventListener('click',(ev)=>{
      const dark=root.getAttribute('data-theme')!=='dark';
      const rect=themeBtn.getBoundingClientRect();
      const x=ev.clientX||(rect.left+rect.width/2);
      const y=ev.clientY||(rect.top+rect.height/2);

      // Add smooth color morph class & glowing wave burst
      root.classList.add('eli-theme-transitioning');
      const wave=document.createElement('div');
      wave.className='eli-theme-wave-overlay';
      wave.style.setProperty('--wave-x', x+'px');
      wave.style.setProperty('--wave-y', y+'px');
      document.body.appendChild(wave);
      setTimeout(()=>wave.remove(), 700);

      const applyTheme=()=>{
        if(dark)root.setAttribute('data-theme','dark');
        else root.removeAttribute('data-theme');
        localStorage.setItem('eli-theme',dark?'dark':'light');
        sync();
      };

      if(document.startViewTransition && !window.matchMedia('(prefers-reduced-motion: reduce)').matches){
        const endRadius=Math.hypot(Math.max(x, window.innerWidth-x), Math.max(y, window.innerHeight-y));
        const transition=document.startViewTransition(()=>applyTheme());
        transition.ready.then(()=>{
          document.documentElement.animate(
            { clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${endRadius}px at ${x}px ${y}px)`] },
            { duration: 560, easing: 'cubic-bezier(0.22, 1, 0.36, 1)', pseudoElement: '::view-transition-new(root)' }
          );
        }).catch(()=>{});
      } else {
        applyTheme();
      }

      setTimeout(()=>root.classList.remove('eli-theme-transitioning'), 650);
    });
  }

  // Search Modal Open / Close
  const closeSearch=()=>{
    if(!searchModal)return;
    searchModal.hidden=true;
    searchModal.setAttribute('aria-hidden','true');
    if(searchTrigger)searchTrigger.setAttribute('aria-expanded','false');
  };
  if(searchTrigger&&searchModal){
    searchTrigger.addEventListener('click',()=>{
      searchModal.hidden=false;
      searchModal.setAttribute('aria-hidden','false');
      searchTrigger.setAttribute('aria-expanded','true');
      setTimeout(()=>searchInput?.focus(),50);
    });
    searchBackdrop?.addEventListener('click',closeSearch);
    searchClose?.addEventListener('click',closeSearch);
  }

  document.addEventListener('keydown',e=>{
    if(e.key==='Escape'){
      if(menu){menu.classList.remove('open');trigger?.setAttribute('aria-expanded','false');}
      closeSearch();
    }
  });

  // Top Scroll Progress Bar & Sticky Header Effect
  const progressBar=document.getElementById('eli-scroll-progress');
  const updateScrollProgress=()=>{
    if(topbar){
      if(window.scrollY > 18) topbar.classList.add('is-scrolled');
      else topbar.classList.remove('is-scrolled');
    }
    if(progressBar){
      const maxScroll=Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      const pct=Math.min(100, Math.max(0, (window.scrollY / maxScroll) * 100));
      progressBar.style.width = pct + '%';
    }
  };
  window.addEventListener('scroll', updateScrollProgress, {passive:true});
  updateScrollProgress();

  // Functional "Enter the World of ELI Institute" VIP Hub
  const worldForm = document.getElementById('eli-world-form');
  const interestInput = document.getElementById('eli-world-interest');
  const worldChips = document.querySelectorAll('.eli-world-chip');
  const worldSuccess = document.getElementById('eli-world-success');
  const worldSuccessTitle = document.getElementById('eli-world-success-title');
  const worldSuccessMsg = document.getElementById('eli-world-success-msg');
  const worldSubmitBtn = document.getElementById('eli-world-submit');

  worldChips.forEach(chip => {
    chip.addEventListener('click', () => {
      worldChips.forEach(c => c.classList.remove('is-selected'));
      chip.classList.add('is-selected');
      if (interestInput) interestInput.value = chip.dataset.interest || '15% Early-Bird Discount';
    });
  });

  if (worldForm) {
    worldForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      if (worldSubmitBtn) {
        worldSubmitBtn.disabled = true;
        worldSubmitBtn.textContent = 'Saving...';
      }
      try {
        const res = await fetch(worldForm.action, {
          method: 'POST',
          body: new FormData(worldForm),
          headers: { 'X-Requested-With': 'XMLHttpRequest' },
          credentials: 'same-origin'
        });
        const data = await res.json();
        if (data && data.ok) {
          worldForm.hidden = true;
          if (worldSuccessTitle) worldSuccessTitle.textContent = `Thank you, ${data.name || 'Friend'}!`;
          if (worldSuccessMsg) worldSuccessMsg.textContent = data.message;
          if (worldSuccess) worldSuccess.hidden = false;
        } else {
          let errBanner = document.getElementById('eli-world-inline-error');
          if (!errBanner) {
            errBanner = document.createElement('div');
            errBanner.id = 'eli-world-inline-error';
            errBanner.style.cssText = 'margin:12px auto 0;max-width:580px;padding:12px 16px;border-radius:14px;background:rgba(242,11,89,0.24);border:1.5px solid #ffde00;color:#ffffff;font-size:13.5px;font-weight:800;text-align:center;';
            worldForm.appendChild(errBanner);
          }
          errBanner.textContent = '✦ ' + ((data && data.error) || 'Please enter your phone number or email.');
          if (worldSubmitBtn) {
            worldSubmitBtn.disabled = false;
            worldSubmitBtn.textContent = 'Send Request →';
          }
        }
      } catch (err) {
        worldForm.submit();
      }
    });
  }
})();
</script>

<style>
  .eli-intl-phone-group {
    display: flex;
    align-items: stretch;
    width: 100%;
    border-radius: 12px;
    border: 1px solid #d9d0e9;
    background: #ffffff;
    overflow: hidden;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
  }
  .eli-intl-phone-group:focus-within {
    border-color: var(--purple, #47257A);
    box-shadow: 0 0 0 3px rgba(71, 37, 122, 0.14);
  }
  .eli-intl-country-select {
    flex: 0 0 auto;
    width: auto !important;
    max-width: 138px;
    min-height: 46px;
    padding: 0 10px 0 12px !important;
    border: 0 !important;
    border-right: 1px solid #e5dcf2 !important;
    border-radius: 0 !important;
    background: #f7f2fc !important;
    color: #28104f !important;
    font-size: 13.5px !important;
    font-weight: 800 !important;
    cursor: pointer;
    outline: none !important;
  }
  .eli-intl-phone-group input[type="tel"] {
    flex: 1 1 auto;
    width: 100% !important;
    border: 0 !important;
    border-radius: 0 !important;
    background: transparent !important;
    padding: 11px 14px !important;
    outline: none !important;
    box-shadow: none !important;
  }
  /* Footer Offer Box Specific Styling for International Phone */
  .eli-footer-subscribe .eli-intl-phone-group {
    flex: 1.25;
    border-radius: 999px;
    border: 1px solid rgba(255, 255, 255, 0.35);
    background: rgba(255, 255, 255, 0.14) !important;
    backdrop-filter: blur(6px);
  }
  .eli-footer-subscribe .eli-intl-phone-group:focus-within {
    border-color: var(--yellow, #ffde00);
    background: rgba(255, 255, 255, 0.22) !important;
  }
  .eli-footer-subscribe .eli-intl-country-select {
    background: rgba(40, 16, 79, 0.55) !important;
    color: #ffde00 !important;
    border-right: 1px solid rgba(255, 255, 255, 0.25) !important;
    padding: 0 10px 0 14px !important;
    max-width: 132px;
  }
  .eli-footer-subscribe .eli-intl-country-select option {
    background: #28104f;
    color: #ffffff;
  }
  html[data-theme="dark"] .eli-intl-phone-group {
    background: #241936;
    border-color: #543b78;
  }
  html[data-theme="dark"] .eli-intl-country-select {
    background: #33204f !important;
    color: #ffde00 !important;
    border-right-color: #543b78 !important;
  }
</style>
<script>
(() => {
  const COUNTRIES = [
    { code: "+213", label: "🇩🇿 DZ (+213)" },
    { code: "+216", label: "🇹🇳 TN (+216)" },
    { code: "+212", label: "🇲🇦 MA (+212)" },
    { code: "+218", label: "🇱🇾 LY (+218)" },
    { code: "+20",  label: "🇪🇬 EG (+20)" },
    { code: "+966", label: "🇸🇦 SA (+966)" },
    { code: "+971", label: "🇦🇪 AE (+971)" },
    { code: "+974", label: "🇶🇦 QA (+974)" },
    { code: "+965", label: "🇰🇼 KW (+965)" },
    { code: "+962", label: "🇯🇴 JO (+962)" },
    { code: "+961", label: "🇱🇧 LB (+961)" },
    { code: "+968", label: "🇴🇲 OM (+968)" },
    { code: "+973", label: "🇧🇭 BH (+973)" },
    { code: "+44",  label: "🇬🇧 UK (+44)" },
    { code: "+33",  label: "🇫🇷 FR (+33)" },
    { code: "+1",   label: "🇺🇸 US/CA (+1)" },
    { code: "+49",  label: "🇩🇪 DE (+49)" },
    { code: "+34",  label: "🇪🇸 ES (+34)" },
    { code: "+39",  label: "🇮🇹 IT (+39)" },
    { code: "+90",  label: "🇹🇷 TR (+90)" },
    { code: "+32",  label: "🇧🇪 BE (+32)" },
    { code: "+41",  label: "🇨🇭 CH (+41)" }
  ];

  function enhanceTelInputs() {
    document.querySelectorAll('input[type="tel"]:not([data-eli-intl-ready])').forEach(input => {
      input.setAttribute('data-eli-intl-ready', '1');
      const wrapper = document.createElement('div');
      wrapper.className = 'eli-intl-phone-group';

      const select = document.createElement('select');
      select.className = 'eli-intl-country-select';
      select.setAttribute('aria-label', 'Country dial code');

      COUNTRIES.forEach(c => {
        const opt = document.createElement('option');
        opt.value = c.code;
        opt.textContent = c.label;
        select.appendChild(opt);
      });

      // Detect existing dial code if input already has a value like "+33 ..."
      let rawVal = (input.value || '').trim();
      let matchedCode = '+213';
      if (rawVal.startsWith('+')) {
        const sorted = [...COUNTRIES].sort((a, b) => b.code.length - a.code.length);
        for (const c of sorted) {
          if (rawVal.startsWith(c.code)) {
            matchedCode = c.code;
            rawVal = rawVal.slice(c.code.length).trim();
            input.value = rawVal;
            break;
          }
        }
      }
      select.value = matchedCode;

      input.parentNode.insertBefore(wrapper, input);
      wrapper.appendChild(select);
      wrapper.appendChild(input);

      const form = input.closest('form');
      if (form && !form.dataset.eliPhoneHooked) {
        form.dataset.eliPhoneHooked = '1';
        form.addEventListener('submit', () => {
          form.querySelectorAll('.eli-intl-phone-group').forEach(grp => {
            const sel = grp.querySelector('.eli-intl-country-select');
            const tel = grp.querySelector('input[type="tel"]');
            if (!sel || !tel) return;
            let v = (tel.value || '').trim();
            if (!v) return;
            if (!v.startsWith('+')) {
              if (v.startsWith('0')) v = v.slice(1).trim();
              tel.value = sel.value + ' ' + v;
            }
          });
        }, true);
      }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', enhanceTelInputs);
  } else {
    enhanceTelInputs();
  }
})();
</script>

<!-- Instant Local Bilingual "A" Language Switcher (Zero External Scripts, Zero Lag) -->
<style>
  .header-lang-pill {
    display: inline-flex;
    align-items: center;
    height: 36px;
    padding: 3px;
    border-radius: 999px;
    border: 1.5px solid rgba(255, 222, 0, 0.78);
    background: rgba(24, 8, 48, 0.55);
    box-shadow: 0 4px 14px rgba(18, 6, 36, 0.24);
    gap: 2px;
    user-select: none;
    flex-shrink: 0;
  }
  .header-lang-pill .lang-seg {
    border: 0;
    height: 28px;
    padding: 0 11px;
    border-radius: 999px;
    background: transparent;
    color: #ffffff !important;
    font-family: "Segoe UI", Tahoma, Arial, sans-serif !important;
    font-size: 12px;
    font-weight: 900;
    letter-spacing: 0.3px;
    cursor: pointer;
    transition: background 0.18s ease, color 0.18s ease, transform 0.15s ease;
    white-space: nowrap;
    line-height: 28px;
  }
  .header-lang-pill .lang-seg:hover {
    color: #ffde00 !important;
  }
  .header-lang-pill .lang-seg.is-active {
    background: #ffde00 !important;
    color: #28104f !important;
    box-shadow: 0 2px 8px rgba(255, 222, 0, 0.38);
  }
  /* Keep header & brand in original LTR layout even when Arabic is active */
  .topbar {
    direction: ltr !important;
  }
  .topbar .brand, .topbar .brand * {
    direction: ltr !important;
    font-family: "Segoe UI", Arial, sans-serif !important;
  }
  html[lang="ar"] main,
  html[lang="ar"] footer,
  html[lang="ar"] .profile-menu-panel,
  html[lang="ar"] .eli-search-dialog {
    direction: rtl;
    font-family: "Segoe UI", Tahoma, "Noto Sans Arabic", Arial, sans-serif !important;
  }
  html[lang="ar"] p,
  html[lang="ar"] small,
  html[lang="ar"] li,
  html[lang="ar"] strong,
  html[lang="ar"] h1,
  html[lang="ar"] h2,
  html[lang="ar"] h3,
  html[lang="ar"] h4 {
    unicode-bidi: plaintext;
  }
  html[lang="ar"] th,
  html[lang="ar"] td {
    text-align: right;
  }
</style>
<script>
(() => {
  // Clear any leftover Google Translate cookies that might slow down or alter the page
  try {
    document.cookie = "googtrans=; path=/; expires=Thu, 01 Jan 1970 00:00:00 UTC";
    if (window.location.hostname) {
      document.cookie = `googtrans=; path=/; domain=${window.location.hostname}; expires=Thu, 01 Jan 1970 00:00:00 UTC`;
    }
  } catch (e) {}

  const AR_DICT = {
    // Header & Navigation
        "Already Registered in This Course!": "مسجل مسبقاً في هذه الدورة!",
    "Incorrect Username!": "اسم المستخدم غير صحيح!",
    "Incorrect Password!": "كلمة المرور غير صحيحة!",
    "Incorrect Password for Your Account!": "كلمة المرور لحسابك الحالي غير صحيحة!",
    "Account Already Exists for This Email!": "يوجد حساب مرتبط بهذا البريد الإلكتروني!",
    "Email Already Linked to Another Student!": "البريد الإلكتروني مرتبط بحساب طالب آخر!",
    "Username Already Taken!": "اسم المستخدم مستخدم مسبقاً!",
    "Account Conflict Detected!": "تعارض في بيانات الحساب!",
    "Home": "الرئيسية",
    "Courses": "الدورات",
    "Test": "الاختبار",
    "Events": "الفعاليات",
    "Contact Us": "اتصل بنا",
    "Profile": "حسابي",
    "Account": "حسابي",
    "Admin": "الإدارة",
    "My Account": "حسابي",
    "Admin Panel": "لوحة الإدارة",
    "🛡️ ELI ADMINISTRATION": "🛡️ إدارة معهد ELI",
    "Admin Control Panel": "لوحة تحكم الإدارة",
    "Signed in as Admin": "مسجّل الدخول كمسؤول",
    "ELI STUDENT PORTAL": "بوابة الطالب · ELI",
    "My Learning Space": "مساحتي التعليمية",
    "Signed in · Active Student": "طالب نشط · مسجّل الدخول",
    "Dashboard": "لوحة التحكم",
    "Overview & activity": "نظرة عامة ونشاطاتك",
    "My Profile": "ملفي الشخصي",
    "Personal information": "المعلومات الشخصية",
    "My Test Results": "نتائج اختفاراتي",
    "Scores & English levels": "النتائج ومستويات اللغة",
    "My Courses": "دوراتي",
    "Online learning & videos": "الدراسة أونلاين والفيديوهات",
    "My Schedules": "مواعيدي ومجموعاتي",
    "Live & In-Class bookings": "حجوزات الحضوري والبث المباشر",
    "Account Settings": "إعدادات الحساب",
    "Edit account details": "تعديل بيانات الحساب",
    "Log Out": "تسجيل الخروج",
    "Sign out securely": "الخروج الآمن من الحساب",
    "WELCOME TO ELI": "مرحباً بكم في ELI",
    "Student Portal & Tools": "بوابة الطالب والأدوات",
    "Access features, theme & courses": "الوصول السريع للخدمات والمظهر",
    "Log In": "تسجيل الدخول",
    "Sign in to your account": "سجّل الدخول إلى حسابك",
    "Register for a Course": "التسجيل في دورة",
    "Choose your path & enroll": "اختر مسارك وسجّل الآن",
    "Quick Features": "الوصول السريع",
    "Dark Mode": "الوضع الليلي",
    "Switch appearance": "تغيير المظهر",
    "Dark appearance is on": "الوضع الليلي مفعّل",
    "Placement Test": "اختبار تحديد المستوى",
    "Discover your English level": "اكتشف مستواك في الإنجليزية",
    "Browse All Courses": "تصفح جميع الدورات",
    "Kids, Teens & Adults (A0–C1)": "للأطفال والمراهقين والكبار (A0–C1)",
    "Class Schedules": "جداول وأوقات الدراسة",
    "View available group & 1-to-1 times": "عرض مواعيد المجموعات والدروس الفردية",
    "Help & Location": "الموقع والمساعدة",
    "Find Elibiskra & contact staff": "موقع المعهد في بسكرة والتواصل معنا",
    "Search": "بحث",
    "Popular searches:": "عمليات البحث الشائعة:",
    "Quick access:": "وصول سريع:",
    "Level A0": "المستوى التمهيدي A0",
    "Adults Courses": "دورات الكبار",
    "Kids English": "إنجليزية الأطفال",
    "Teens": "المراهقين",
    "Level A0 Beginner": "المستوى التمهيدي A0",

    // Admin Workspace Navigation & Dashboard
            "Visible Columns:": "الأعمدة الظاهرة:",
    "Student": "الطالب",
    "Program & Level": "البرنامج والمستوى",
    "Group & Schedule": "الفوج والموعد",
    "Payment Status": "حالة الدفع",
    "Payment": "الدفع",
    "Actions": "الإجراءات",
    "Self-Paced Online": "أونلاين مسجل",
    "✓ Paid (Unlocked)": "✓ مدفوع (مفتوح)",
    "Not Paid (Locked)": "غير مدفوع (مغلق)",
    "Mark Paid": "تأكيد الدفع",
    "Lock": "قفل",
    "Manage / Meet": "إدارة / ميت",
    "Manage": "إدارة",
        "👁️ Visible Columns:": "👁️ الأعمدة الظاهرة:",
    "Visible Columns:": "الأعمدة الظاهرة:",
    "Change Group": "تغيير الفوج",
    "💬 Manage / Meet": "💬 إدارة / ميت",
    "💬 Manage / Edit": "💬 إدارة / تعديل",
    "👩‍🎓 All Registered Students (Online · Live · In-Class)": "👩‍🎓 جميع الطلاب المسجلين (أونلاين · مباشر · حضوري)",
    "📅 + Add / Configure Groups for this Level →": "📅 + إضافة / إعداد المجموعات لهذا المستوى ←",
    "⏳ PRIORITY GROUP WAITING LIST": "⏳ قائمة الانتظار للأفواج الممتلئة",
    "Group Waiting List (When Max Seats Are Reached)": "قائمة الانتظار للأفواج (عند اكتمال الحد الأقصى للمقاعد)",
    "Student (First & Last Name)": "الطالب (الاسم واللقب)",
    "Requested Group & Schedule": "الفوج والتوقيت المطلوب",
    "Group Seats Status": "حالة مقاعد الفوج",
    "Waiting Status": "حالة الانتظار",
    "Action (Enroll in Group & Email Link)": "الإجراء (إضافة للفوج وإرسال إيميل بالرابط)",
    "⏳ Waiting for Seat": "⏳ في انتظار مقعد شاغر",
    "✓ Enrolled & Emailed": "✓ تمت إضافته وإرسال الإيميل",
    "✓ Add to Group & Send Email ✉️": "✓ إضافته للفوج وإرسال إيميل ✉️",
    "✓ Re-Send Email & Confirm in Group": "✓ إعادة إرسال الإيميل وتأكيد الفوج",
    "⏳ Open Waiting List ↓": "⏳ فتح قائمة الانتظار ↓",
    "⏳ Full · Join Waiting List →": "⏳ الفوج ممتلئ · سجل في قائمة الانتظار ←",
    "⏳ Join Waiting List & Notify Me When a Seat Opens →": "⏳ التسجيل في قائمة الانتظار وإبلاغي عند توفر مقعد ←",
    "← Choose Another Group / Time Slot": "→ اختيار فوج أو توقيت آخر",
            "➕ Add / Register Student Manually": "➕ إضافة / تسجيل طالب يدوياً",
    "▲ Close Add Student Form": "▲ إغلاق استمارة إضافة الطالب",
    "Manual Student Registration (Walk-In / In-Person / Live / Online)": "تسجيل طالب جديد يدوياً (حضوري في المعهد / مباشر / أونلاين)",
    "Register a student directly from the reception desk. Email is optional — if provided, an automatic welcome email with the website link and login details is sent immediately.": "سجّل الطالب مباشرة من مكتب الاستقبال. البريد الإلكتروني اختياري — في حال إدخاله، يتم إرسال رسالة ترحيبية تلقائية تتضمن رابط الموقع وبيانات الدخول فوراً.",
    "Student Full Name *": "الاسم الكامل للطالب *",
    "Phone Number *": "رقم الهاتف *",
    "Email Address (Optional — auto-sends welcome link if entered)": "البريد الإلكتروني (اختياري — يرسل رابط الموقع تلقائياً عند إدخاله)",
    "Study Format *": "نظام الدراسة *",
    "Group / Schedule Time Slot (for In-Class & Live)": "الفوج / الموعد الدراسي (للحضوري والمباشر)",
    "Online Course (for Self-Paced Online)": "الدورة الأونلاين (للدراسة أونلاين)",
    "Payment Status *": "حالة الدفع *",
    "Register Student Now ✓": "تسجيل الطالب الآن ✓",
    "Footer Sections Visibility (Show / Hide)": "إظهار / إخفاء أقسام الفوتر (Show / Hide)",
    "Show 'Get Your Special ELI Course Offer' Box in Footer": "إظهار صندوق 'عروض معهد ELI وقسيمة التخفيض' في الفوتر",
    "Show Multi-Column Navigation Links in Footer": "إظهار أعمدة الروابط والمعلومات في الفوتر",
    "Show Social Media & Map Icons in Footer": "إظهار أيقونات التواصل الاجتماعي والخريطة في الفوتر",
            "Facebook": "فيسبوك (Facebook)",
    "Follow us on Facebook & Instagram": "تابعنا على فيسبوك وإنستغرام",
    "Connect with us on Facebook and Instagram for daily updates, course reels, and quick direct messages.": "تواصل معنا عبر فيسبوك وإنستغرام لمتابعة التحديثات اليومية والفيديوهات والرسائل المباشرة.",
    "Teacher": "أستاذ",
    "Teacher Access": "دخول كأستاذ · Teacher Access",
    "Sign in or register as an instructor": "تسجيل الدخول أو إنشاء حساب أستاذ",
    "Automated Messages & Emails": "الرسائل والإيميلات التلقائية",
    "Control & edit all student notifications": "التحكم الكامل بنصوص وحالات الإشعارات",
    "Manage Teachers & Access": "إدارة الأساتذة والصلاحيات",
    "Teacher accounts, permissions & button": "حسابات الأساتذة، الصلاحيات وزر الدخول",
    "▼ Show Filters": "▼ إظهار الفلاتر",
    "▲ Hide Filters": "▲ إخفاء الفلاتر",
    "▼ Show Students Table": "▼ إظهار جدول الطلاب",
    "▲ Hide Students Table": "▲ إخفاء جدول الطلاب",
    "Payment Recorded": "تم تحديد حالة الدفع",
    "👥 Students & Dashboard": "👥 الطلاب ولوحة التحكم",
    "🎛️ Site, Courses & Contact Manager": "🎛️ إدارة الموقع والدورات والتواصل",
    "📝 Placement Questions": "📝 أسئلة تحديد المستوى",
    "🔐 Change Password": "🔐 تغيير كلمة المرور",
    "🚪 Log Out": "🚪 تسجيل الخروج",
    "📅 Manage Groups & Schedules →": "📅 إدارة الأفواج والمواعيد ←",
    "📍 Manage Contact Us & Inquiries →": "📍 إدارة صفحة اتصل بنا والرسائل ←",
    "🏛️ Manage About & Site Texts →": "🏛️ إدارة نصوص الموقع ومن نحن ←",
    "Manage Contact Us & FAQs": "إدارة اتصل بنا والأسئلة الشائعة",
    "Address, phones, map, FAQs & inquiries": "العنوان، الهواتف، الخريطة، الأسئلة والرسائل",
    "Manage About & Site Texts": "إدارة نصوص الموقع ومن نحن",
    "Edit Hero, About ELI & Footer offers": "تعديل واجهة الرئيسية، من نحن وعروض الفوتر",
    "Site & Courses Hub": "مركز إدارة الموقع والدورات",
    "Manage Contact Us, FAQs & Inquiries": "إدارة صفحة اتصل بنا، الأسئلة الشائعة والرسائل",
    "Edit Biskra campus address, phone numbers, Google Maps link, opening hours, poster, FAQs, and read visitor messages.": "تعديل عنوان المعهد، أرقام الهاتف، رابط الخريطة، أوقات العمل، الملصق، الأسئلة الشائعة، وقراءة رسائل الزوار.",
    "Manage Hero, About Us & Footer Offers": "إدارة واجهة الرئيسية، صفحة من نحن وعروض الفوتر",
    "Customize the Homepage Hero banner text & photo, About ELI page texts, and the Footer Instant Voucher Offer box.": "تخصيص نصوص وصورة الواجهة الرئيسية، نصوص صفحة من نحن، وصندوق عروض التخفيض في الفوتر.",
    "📩 Open Inquiry →": "📩 فتح الرسالة ←",
    "✏️ Manage Contact Us Page →": "✏️ إدارة صفحة اتصل بنا ←",
    "✏️ Edit About Page in Admin →": "✏️ تعديل صفحة من نحن في الإدارة ←",
    "Students & Dashboard": "الطلاب ولوحة التحكم",
    "Placement Questions": "أسئلة تحديد المستوى",
    "Site & Courses Manager": "إدارة الموقع والدورات",
    "Manage Groups & Schedules →": "إدارة المجموعات والمواعيد ←",
    "Clear Read": "مسح المقروءة",
    "Open Student": "فتح ملف الطالب",
    "View Separate Group Tables": "عرض جداول المجموعات المنفصلة",
    "Back to Unified Table View": "العودة إلى الجدول الموحد",
    "All Students (Unified)": "جميع الطلاب (جدول موحد)",
    "In-Class": "حضوري (In-Class)",
    "Live": "بث مباشر (Live)",
    "Online": "أونلاين (Online)",
    "+ Add / Configure Groups for this Level →": "+ إضافة / إعداد المجموعات لهذا المستوى ←",
    "Unlocked": "مفتوح",
    "Locked": "مغلق",
    "Manage / Meet Link": "إدارة / رابط ميت",
    "Manage / Edit": "إدارة / تعديل",
    "Edit Group": "تعديل المجموعة",
    "Edit Course": "تعديل الدورة",
    "Chapters & Videos": "الفصول والفيديوهات",
    "👩‍🎓 Students / Dashboard": "👩‍🎓 الطلاب / لوحة التحكم",
    "🔐 Change Password": "🔐 تغيير كلمة المرور",
    "✏️ Edit Questions": "✏️ تعديل الأسئلة",
    "🎬 Homepage & Email": "🎬 الرئيسية والبريد",
    "Log Out ↗": "تسجيل الخروج ↗",
    "Students & Groups Dashboard": "لوحة الطلاب والمجموعات",
    "All students, groups & notifications": "جميع الطلاب والمجموعات والإشعارات",
    "Manage Groups & Schedules": "إدارة المجموعات والمواعيد",
    "Add/edit group numbers & times": "إضافة وتعديل أرقام المجموعات والأوقات",
    "Manage Online Courses": "إدارة الدورات الأونلاين",
    "Courses, chapters & video lessons": "الدورات والفصول ودروس الفيديو",
    "Manage Course Categories": "إدارة فئات الدورات",
    "Adults, Teens, Kids & custom cards": "الكبار والمراهقين والأطفال والفئات المخصصة",
    "Edit Placement Test Questions": "تعديل أسئلة تحديد المستوى",
    "Reading, Listening & Speaking": "القراءة والاستماع والمحادثة",
    "Manage News & Events": "إدارة الأخبار والفعاليات",
    "Publish announcements & posters": "نشر الإعلانات والملصقات والفيديوهات",
    "Homepage & Email Settings": "إعدادات الرئيسية والبريد",
    "Video, countdown & SMTP email": "الفيديو والعد التنازلي وإعدادات البريد",
    "Change Admin Password": "تغيير كلمة مرور الإدارة",
    "Update security credentials": "تحديث بيانات الأمان",
    "Log Out of Admin": "تسجيل الخروج من الإدارة",
    "ELI Institute · Staff Dashboard": "معهد ELI · لوحة تحكم الإدارة",
    "Students, Groups, Notifications & Payment Management": "إدارة الطلاب والمجموعات والإشعارات والمدفوعات",
    "Filter students seamlessly by Study Format (All, In-Class, Live, Online) → Age Category (Adults, Teens, Kids) → Level (A0–C1) → numbered Groups (Group 01, Group 02...).": "قم بتصفية الطلاب بسهولة حسب نظام الدراسة (الكل، حضوري، مباشر، أونلاين) ← الفئة العمرية ← المستوى (A0–C1) ← رقم المجموعة.",
    "📅 Manage Groups & Schedules (Add / Edit Group Numbers) →": "📅 إدارة المجموعات والمواعيد (إضافة / تعديل المجموعات) ←",
    "DASHBOARD NOTIFICATIONS SHADE": "شريط إشعارات لوحة التحكم المنسدل",
    "Notifications Center": "مركز الإشعارات",
    "▼ Show / Pull Down": "▼ عرض / سحب الإشعارات لأسفل",
    "▲ Hide / Close Shade": "▲ إخفاء / إغلاق الإشعارات",
    "▲ Close Shade": "▲ إغلاق شريط الإشعارات",
    "✓ Mark All as Read": "✓ تعليم الكل كمقروء",
    "🗑 Clear Read": "🗑 مسح المقروءة",
    "No notifications yet.": "لا توجد إشعارات حتى الآن.",
    "● NEW": "● جديد",
    "✓ Read": "✓ مقروء",
    "💬 Open Student": "💬 فتح ملف الطالب",
    "✓ Paid & Unlock": "✓ مدفوع وفتح الدورة",
    "HIERARCHICAL STUDENT & GROUP MANAGEMENT": "الإدارة الهرمية للطلاب والمجموعات",
    "All Registered Students (Online · Live · In-Class)": "جميع الطلاب المسجلين (أونلاين · مباشر · حضوري)",
    "Filter by Format (In-Class / Live / Online) → Category (Adults / Teens / Kids) → Level (A0–C1) → Group (Group 01, Group 02...).": "تصفية حسب النظام (حضوري / مباشر / أونلاين) ← الفئة (كبار / مراهقين / أطفال) ← المستوى (A0–C1) ← المجموعة.",
    "📋 View Separate Group Tables": "📋 عرض جداول المجموعات المنفصلة",
    "📊 Back to Unified Table View": "📊 العودة إلى الجدول الموحد",
    "1. Study Format Table:": "1. جدول نظام الدراسة:",
    "👥 All Students (Unified)": "👥 جميع الطلاب (جدول موحد)",
    "🏫 In-Class Table": "🏫 جدول الحضوري (In-Class)",
    "🎥 Live Table": "🎥 جدول البث المباشر (Live)",
    "💻 Online Table": "💻 جدول الأونلاين (Online)",
    "2. Age Category (Inside Selected Format):": "2. الفئة العمرية (داخل النظام المختار):",
    "All Categories": "كل الفئات",
    "3. Level (Inside Selected Category):": "3. المستوى (داخل الفئة المختارة):",
    "All Levels (A0–C1)": "كل المستويات (A0–C1)",
    "4. Filter by Group / Schedule Time Slot (In-Class & Live):": "4. التصفية حسب رقم المجموعة / التوقيت (للحضوري والمباشر):",
    "➕ Add / Configure Groups for this Level →": "➕ إضافة / إعداد المجموعات لهذا المستوى ←",
    "All Groups": "كل المجموعات",
    "Date": "التاريخ",
    "Full Name": "الاسم الكامل",
    "Phone & Email": "الهاتف والبريد الإلكتروني",
    "Course Type": "نوع الدورة",
    "Category & Level": "الفئة والمستوى",
    "Group # & Schedule": "رقم المجموعة والموعد",
    "Change Group (In-Class / Live)": "نقل إلى مجموعة أخرى",
    "Payment Status & Access": "حالة الدفع والوصول",
    "Manage Payment / Edit Student": "إدارة الدفع / تعديل الطالب",
    "Online Self-Paced": "أونلاين ذاتي السرعة",
    "Self-paced Online Course": "دورة أونلاين مسجلة",
    "✓ Paid": "✓ تم الدفع",
    "✕ Not Paid": "✕ غير مدفوع",
    "🔓 Unlocked": "🔓 مفتوح",
    "🔒 Locked": "🔒 مغلق",
    "💬 Chat / Meet Link / Edit": "💬 محادثة / رابط ميت / تعديل",
    "💬 Chat / Edit": "💬 محادثة / تعديل",
    "✏️ Edit Group": "✏️ تعديل المجموعة",
    "MARKETING & INSTANT VOUCHERS": "التسويق وقسائم التخفيض الفورية",
    "Claimed Course Offers & Leads": "طلبات عروض الدورات وقسائم التخفيض",
    "Students who claimed an instant offer from the footer box, with their Phone, Email, Selected Offer, and Voucher Code.": "الطلاب الذين طلبوا عرضاً فورياً، مع رقم الهاتف والبريد الإلكتروني والعرض المختار وكود القسيمة.",
    "Student Name": "اسم الطالب",
    "Phone Number": "رقم الهاتف",
    "Email Address": "البريد الإلكتروني",
    "Selected Offer": "العرض المختار",
    "Voucher Code": "كود القسيمة",
    "Action": "إجراء",
    "No offers claimed yet. Submissions from the footer offer box will appear here automatically.": "لم يتم طلب أي عروض بعد. ستظهر الطلبات هنا تلقائياً.",
    "STUDENT FEEDBACK, DISPLAY COUNT & CUSTOM ORDERING": "تقييمات الطلاب، عدد التعليقات وترتيب العرض",
    "Course Star Ratings & Reviews": "تقييمات وتعليقات الطلاب بالنجوم",
    "Comments on Homepage:": "عدد التعليقات في الرئيسية:",
    "Save Count ✓": "حفظ العدد ✓",
    "Order (#)": "الترتيب (#)",
    "Program / Course": "البرنامج / الدورة",
    "Rating": "التقييم",
    "Comment": "التعليق",
    "Status": "الحالة",
    "Visible": "ظاهر",
    "Hidden": "مخفي",
    "👁️ Hide": "👁️ إخفاء",
    "👁️‍🗨️ Show": "👁️‍🗨️ إظهار",
    "🗑 Delete": "🗑 حذف",
    "Delete": "حذف",
    "Edit": "تعديل",
    "Hide": "إخفاء",
    "Show": "إظهار",
    "Cancel": "إلغاء",

    // Homepage
    "Your English Journey Starts Here": "رحلتك لتعلم الإنجليزية تبدأ من هنا",
    "Welcome to ELI Institute.": "مرحباً بكم في معهد ELI.",
    "Build your confidence, improve your communication, and find the English course that fits your goals.": "عزّز ثقتك بنفسك، طوّر مهارات التواصل لديك، واختر دورة اللغة الإنجليزية التي تناسب أهدافك.",
    "Register Now →": "سجّل الآن ←",
    "Register Now ↓": "سجّل الآن ↓",
    "✦ Beyond Imagination": "✦ تعلّم · تطوّر · انتمِ",
    "Why Choose ELI": "لماذا تختار معهد ELI؟",
    "Build practical English skills in a supportive, inspiring learning environment.": "طوّر مهاراتك العملية في اللغة الإنجليزية داخل بيئة تعليمية داعمة وملهمة.",
    "The institute introduction video will appear here soon.": "سيظهر الفيديو التعريفي بالمعهد هنا قريباً.",
    "The institute introduction video will be available here soon.": "سيكون الفيديو التعريفي بالمعهد متاحاً هنا قريباً.",
    "✦ FIND YOUR LEARNING PATH": "✦ اكتشف مسارك التعليمي",
    "Choose Your English Learning Path": "اختر مسارك لتعلم اللغة الإنجليزية",
    "Explore our courses for adults, teens, and kids, and choose the learning path that best fits your goals.": "استكشف دوراتنا المخصصة للكبار والمراهقين والأطفال، واختر المسار التعليمي الأنسب لأهدافك.",
    "Select your program below to view details and start your course.": "اختر البرنامج المناسب لك أدناه لعرض التفاصيل والبدء في دورتك.",
    "✦ ELI INSTITUTE · ENGLISH PROGRAMS": "✦ معهد ELI · برامج اللغة الإنجليزية",
    "English for Adults": "اللغة الإنجليزية للكبار (Adults)",
    "English for Teens": "اللغة الإنجليزية للمراهقين (Teens)",
    "English for Kids": "اللغة الإنجليزية للأطفال (Kids)",
    "English for Adults": "الإنجليزية للكبار",
    "English for Teens": "الإنجليزية للمراهقين",
    "English for Kids": "الإنجليزية للأطفال",
    "15+ years": "15 سنة فما فوق",
    "10–14 years": "10 إلى 14 سنة",
    "5–9 years": "5 إلى 9 سنوات",
    "Build confidence for work, study, travel, and everyday communication.": "ابْنِ ثقتك للتحدث في العمل والدراسة والسفر والتواصل اليومي.",
    "Develop stronger English skills for school and beyond.": "طوّر مهارات قوية في اللغة الإنجليزية للمدرسة والمستقبل.",
    "Discover English through engaging, age-appropriate learning.": "اكتشف اللغة الإنجليزية بطريقة تفاعلية ممتعة ومناسبة لعمر الطفل.",
    "View Details →": "عرض التفاصيل ←",
    "View Details": "عرض التفاصيل",
    "What Our Students Say": "ماذا يقول طلابنا عن المعهد",
    "Real ratings and comments from learners studying Adults, Teens, Kids, and Online English programs at ELI Institute Biskra.": "تقييمات وتعليقات حقيقية من طلابنا في برامج الكبار والمراهقين والأطفال والدورات الأونلاين في معهد ELI بسكرة.",
    "★ Leave a Star Rating & Comment": "★ أضف تقييمك وتعليقك بالنجوم",
    "Share Your ELI Experience": "شاركنا تجربتك في معهد ELI",
    "Select your star rating, choose the program you are reviewing, and complete the anti-robot check.": "اختر عدد النجوم، وحدد البرنامج الذي تقيّمه، ثم أجب عن سؤال التحقق البسيط.",
    "Your Name *": "اسمك الكامل *",
    "Program": "البرنامج",
    "Your Review *": "تعليقك وتقييمك *",
    "Publish Review ★": "نشر التقييم ★",
    "✨ ELI Institute · Next Course": "✨ معهد ELI · الدورة القادمة",
    "New registrations are coming soon!": "التسجيلات الجديدة تبدأ قريباً!",
    "Our next course registration and special discounts will begin soon. Save the date!": "ستبدأ التسجيلات للدورة القادمة مع تخفيضات خاصة قريباً. احفظ الموعد!",
    "Special registration discounts are live!": "تخفيضات التسجيل الخاصة متاحة الآن!",
    "Register for the next course while the special discount is available.": "سجّل الآن في الدورة القادمة واستفد من التخفيض الخاص المتاح حالياً.",
    "Get ready for our next English course and special registration discounts.": "استعد لدورتنا القادمة في اللغة الإنجليزية واستفد من تخفيضات التسجيل الخاصة.",
    "Days": "أيام",
    "Hours": "ساعات",
    "Minutes": "دقائق",
    "Seconds": "ثوانٍ",
    "Registration opens:": "بداية التسجيلات:",
    "Discount ends:": "نهاية التخفيض:",
    "A starting point for everyone": "نقطة انطلاق مناسبة للجميع",
    "Take the Test… Discover Your Level": "اجتز الاختبار... واكتشف مستواك",
    "Sign in to your ELI account, choose your age group, and discover your English level.": "اختر فئتك العمرية واجتز التقييم التفاعلي لاكتشاف مستواك الدقيق في اللغة الإنجليزية.",
    "Ready to discover your level?": "هل أنت مستعد لاكتشاف مستواك؟",
    "Continue to Placement Test →": "ابدأ اختبار تحديد المستوى ←",
    "Free Online Assessment · 10–15 Min": "تقييم إلكتروني مجاني · 10–15 دقيقة",
    "Kids, Teens & Adults Tracks": "مسارات مخصصة للأطفال والمراهقين والكبار",
    "CEFR Levels A0 to C1": "تحديد دقيق للمستوى من A0 إلى C1",
    "Instant Score & Course Match": "نتيجة فورية وترشيح الدورة المناسبة",
    "ELI Academic Team": "هيئة تدريس معهد ELI",
    "Meet Our Expert Instructors": "تعرّف على نخبة أساتذة معهد ELI",
    "Experienced educators dedicated to guiding every student to English fluency.": "نخبة من الأساتذة ذوي الخبرة لمرافقة كل طالب نحو إتقان اللغة الإنجليزية.",

    // Footer & Offers
    "✦ EXCLUSIVE ELI OFFERS & INSTANT VOUCHER": "✦ عروض معهد ELI الحصرية وقسيمة التخفيض الفورية",
    "Get Your Special ELI Course Offer": "احصل على عرضك الخاص من معهد ELI",
    "🎁 15% Early-Bird Discount": "🎁 تخفيض التسجيل المبكر 15%",
    "🎓 Adults Offer (15+)": "🎓 عرض الكبار (15+ سنة)",
    "🚀 Teens Offer (10–14)": "🚀 عرض المراهقين (10–14 سنة)",
    "🌟 Kids Offer (5–9)": "🌟 عرض الأطفال (5–9 سنوات)",
    "Get My Offer →": "احصل على العرض الآن ←",
    "Your ELI Offer Voucher is Ready!": "قسيمة عرض معهد ELI جاهزة لك!",
    "Start Free Placement Test →": "ابدأ اختبار تحديد المستوى مجاناً ←",
    "Explore Courses": "استكشف الدورات",
    "Explore Courses →": "استكشف الدورات ←",
    "Instant voucher code on screen & by email · Valid at ELI Institute Biskra.": "كود قسيمة فوري يظهر على الشاشة ويُرسل لبريدك الإلكتروني · صالح في معهد ELI بسكرة.",
    "English Beyond Imagination": "إنجليزية تفوق الخيال",
    "At ELI Institute, each course is designed with passion and expertise to help Kids, Teens, and Adults speak English with confidence.": "في معهد ELI، صُممت كل دورة بشغف وخبرة لمساعدة الأطفال والمراهقين والكبار على التحدث بالإنجليزية بثقة وطلاقة.",
    "PROGRAMS": "البرامج والدورات",
    "All Courses": "جميع الدورات",
    "News & Events": "الأخبار والفعاليات",
    "ELI INSTITUTE": "معهد ELI",
    "About Us": "عن المعهد",
    "How the Test Works": "كيف يعمل الاختبار",
    "Contact": "اتصل بنا",
    "Student Portal": "بوابة الطالب",
    "Terms & Privacy Policy": "الشروط وسياسة الخصوصية",
    "Terms of Service & Privacy Policy": "شروط الاستخدام وسياسة الخصوصية",
    "Pricing & Programs": "الأسعار والبرامج",
    "Help & Contact": "المساعدة والاتصال",
    "HELP & INFO": "المساعدة والمعلومات",
    "Level Guide (A0–C1)": "دليل المستويات (A0–C1)",
    "Online & Live Courses": "دورات الأونلاين والبث المباشر",
    "Location: Elibiskra": "الموقع: معهد ELI بسكرة",
    "FOLLOW US": "تابعنا",
    "Instagram (@elibiskra)": "إنستغرام (@elibiskra)",
    "Google Maps: Elibiskra ↗": "خرائط غوغل: Elibiskra ↗",
    "© 2026 ELI Institute (Elibiskra) · All rights reserved.": "© 2026 معهد ELI بسكرة (Elibiskra) · جميع الحقوق محفوظة.",

    // Course Details & Journey Flow
    "Our Teaching Method": "طريقتنا في التدريس",
    "What You'll Learn": "ماذا ستتعلّم في هذا البرنامج",
    "What You'll Learn — Section Title": "ماذا ستتعلّم — عنوان القسم",
    "What You'll Learn — Items (one per line, use Title | Description)": "ماذا ستتعلّم — العناصر (سطر لكل عنصر بصيغة: العنوان | الوصف)",
    "Curriculum & Key Outcomes": "المنهج ومخرجات التعلّم",
    "✦ Curriculum & Key Outcomes": "✦ المنهج ومخرجات التعلّم",
    "Practical skills, real confidence, and measurable progress designed specifically for every stage of your English journey.": "مهارات عملية، ثقة حقيقية، وتقدّم ملموس مصمّم خصيصاً لكل مرحلة من رحلتك في تعلّم الإنجليزية.",
    "CEFR Progression Path": "مسار التدرّج وفق مستويات CEFR",
    "Step-by-Step Mastery from A0 to C1": "إتقان متدرّج خطوة بخطوة من A0 إلى C1",
    "Step-by-Step Mastery from A1 to C1": "إتقان متدرّج خطوة بخطوة من A1 إلى C1",
    "Step-by-Step Mastery from A2 to C1": "إتقان متدرّج خطوة بخطوة من A2 إلى C1",
    "Step-by-Step Mastery from B1 to C1": "إتقان متدرّج خطوة بخطوة من B1 إلى C1",
    "Every level ends with a clear milestone evaluation so you can see your real progress.": "ينتهي كل مستوى بتقييم واضح لتلمس تطوّرك الحقيقي بثقة.",
    "Real-Life Fluency & Confidence": "الطلاقة والثقة في الحياة اليومية",
    "Speak naturally in meetings, interviews, travel, and daily conversations without hesitation.": "تحدّث بطبيعية في الاجتماعات، المقابلات، السفر، والمحادثات اليومية دون تردّد.",
    "Pronunciation & Accent Clarity": "وضوح النطق ومخارج الحروف",
    "Master clear articulation, stress patterns, and natural intonation for effortless communication.": "أتقن النطق السليم ونبرة الكلام الطبيعية لتواصل واضح ومريح.",
    "Practical Grammar in Action": "القواعد العملية أثناء التواصل",
    "Apply core and advanced grammar directly in speaking and writing instead of memorizing dry rules.": "طبّق القواعد الأساسية والمتقدمة مباشرة في المحادثة والكتابة بدل الحفظ النظري الجاف.",
    "Active Listening Comprehension": "فهم الاستماع النشط",
    "Understand fast native and international English accents across podcasts, videos, and discussions.": "افهم اللهجات الإنجليزية السريعة والعالمية في البودكاست والفيديوهات والنقاشات.",
    "Professional Writing & Emails": "الكتابة المهنية والرسائل",
    "Craft clear emails, summaries, reports, and structured paragraphs with confidence.": "اكتب رسائل إلكترونية وملخصات وتقارير وفقرات منظّمة بكل ثقة.",
    "Guided CEFR Progression": "تدرّج منهجي موجّه وفق CEFR",
    "Advance step by step from A0 to C1 with continuous teacher feedback and milestone assessments.": "تقدّم خطوة بخطوة من A0 إلى C1 مع متابعة مستمرة من الأستاذ وتقييمات دورية.",
    "Confident Everyday Speaking": "التحدث اليومي بثقة",
    "Express opinions, tell stories, and hold lively conversations with peers and teachers.": "عبّر عن آرائك واحكِ القصص وأجرِ محادثات حيوية مع زملائك والأساتذة.",
    "School & Exam Excellence": "التفوّق الدراسي والامتحانات",
    "Strengthen reading comprehension, essay writing, and grammar to excel in school exams.": "قوّ مهارات فهم المقروء وكتابة الفقرات والقواعد للتفوّق في الامتحانات المدرسية.",
    "Expanded Modern Vocabulary": "توسيع المفردات العصرية",
    "Build rich vocabulary for technology, culture, presentations, and real-world topics.": "اكتسب رصيداً لغوياً غنياً في التكنولوجيا والثقافة والعروض ومواضيع الحياة الواقعية.",
    "Clear Pronunciation & Listening": "نطق واضح واستماع دقيق",
    "Train your ear on authentic English dialogues while refining natural pronunciation.": "درّب أذنك على حوارات إنجليزية حقيقية مع تحسين النطق الطبيعي.",
    "Team Projects & Presentations": "المشاريع الجماعية والعروض",
    "Develop public speaking and critical thinking through creative group challenges.": "طوّر مهارات الإلقاء والتفكير النقدي عبر تحديات ومشاريع جماعية إبداعية.",
    "Structured Level Growth": "نمو منظّم عبر المستويات",
    "Progress smoothly across CEFR levels in an energetic, supportive classroom environment.": "تطوّر بسلاسة عبر مستويات CEFR في بيئة صفية حيوية وداعمة.",
    "Phonics & Early Reading": "الصوتيات والقراءة المبكرة",
    "Connect letters and sounds naturally to read stories aloud with joy and confidence.": "اربط الحروف بالأصوات بطريقة طبيعية لقراءة القصص بصوت عالٍ بمتعة وثقة.",
    "Playful Speaking & Songs": "التحدث الممتع والأغاني",
    "Practice everyday English phrases through songs, role-play, and interactive games.": "مارس العبارات الإنجليزية اليومية عبر الأغاني والتمثيل والألعاب التفاعلية.",
    "Core Everyday Vocabulary": "المفردات اليومية الأساسية",
    "Learn colors, numbers, family, school, and daily themes through visual flashcards.": "تعلّم الألوان والأرقام والعائلة والمدرسة والمواضيع اليومية عبر البطاقات البصرية.",
    "Natural Pronunciation": "النطق الطبيعي السليم",
    "Pick up clear, accurate English pronunciation early through guided repetition and listening.": "اكتسب نطقاً إنجليزياً واضحاً وسليماً منذ الصغر عبر الاستماع والتكرار الموجّه.",
    "Creative Mini-Dialogues": "حوارات قصيرة إبداعية",
    "Build simple sentences and answer questions comfortably in small, caring groups.": "كوّن جملاً بسيطة وأجب عن الأسئلة بأريحية داخل أفواج صغيرة ومهتمة.",
    "Love for Learning English": "حب تعلّم اللغة الإنجليزية",
    "Develop lasting curiosity and positive confidence from the very first class.": "اكتسب شغفاً دائماً وثقة إيجابية باللغة منذ الحصة الأولى.",
    "Strengthen school English & exam readiness": "تقوية اللغة الإنجليزية المدرسية والاستعداد للامتحانات",
    "Build vocabulary, grammar & confident speaking skills": "تطوير المفردات والقواعد ومهارات التحدث بثقة",
    "Engaging group projects and interactive discussions": "مشاريع جماعية شيّقة ونقاشات تفاعلية",
    "Dynamic, supportive classroom activities designed to motivate teens through collaborative projects and practical communication.": "أنشطة صفية حيوية وداعمة مصمّمة لتحفيز المراهقين عبر المشاريع الجماعية والتواصل العملي.",
    "Learn through stories, songs, games & visual activities": "التعلّم عبر القصص والأغاني والألعاب والأنشطة البصرية",
    "Build natural pronunciation & early reading confidence": "بناء النطق السليم والثقة المبكرة في القراءة",
    "Small, caring groups tailored for young learners": "أفواج صغيرة ومهتمة مصمّمة خصيصاً للمتعلمين الصغار",
    "Play-based, immersive learning method that makes English natural, joyful, and easy to remember for children.": "منهج تعلّم تفاعلي قائم على اللعب يجعل الإنجليزية طبيعية وممتعة وسهلة التذكّر للأطفال.",
    "Speak confidently in real-life & workplace situations": "تحدث بثقة في مواقف الحياة اليومية وبيئة العمل",
    "Develop listening, reading, writing & grammar step by step": "طوّر مهارات الاستماع والقراءة والكتابة والقواعد خطوة بخطوة",
    "Flexible schedules for university students & professionals": "مواعيد مرنة تناسب طلبة الجامعات والمهنيين",
    "Interactive communicative approach combining real-world speaking practice, guided feedback, and structured CEFR level progression.": "منهج تواصلي تفاعلي يجمع بين الممارسة العملية للمحادثة، والتوجيه المستمر، والتدرّج المنهجي وفق مستويات CEFR.",
    "Build practical speaking, listening, reading, and writing skills": "بناء مهارات عملية في المحادثة والاستماع والقراءة والكتابة",
    "Structured ELI levels from A0 beginner to C1 advanced": "مستويات ELI منهجية من المبتدئ A0 إلى المتقدم C1",
    "Supportive teachers and interactive lessons tailored to your goals": "أساتذة داعمون ودروس تفاعلية مصمّمة خصيصاً لأهدافك",
    "Communicative, student-centered lessons with practical speaking activities and continuous teacher guidance.": "دروس تواصلية تركز على الطالب مع أنشطة محادثة عملية وتوجيه مستمر من الأستاذ.",
    "ELI Program": "برنامج معهد ELI",
    "In-Class · Live · Online": "حضوري · بث مباشر · أونلاين",
    "CEFR A0–C1": "مستويات CEFR (A0–C1)",
    "CEFR A1–C1": "مستويات CEFR (A1–C1)",
    "CEFR A2–C1": "مستويات CEFR (A2–C1)",
    "CEFR B1–C1": "مستويات CEFR (B1–C1)",
    "CEFR B2–C1": "مستويات CEFR (B2–C1)",
    "Structured Levels": "مستويات منهجية منظمة",
    "Groups & 1-on-1": "أفواج ودروس فردية",
    "Flexible Classes": "مواعيد مرنة",
    "Certified Teachers": "أساتذة معتمدون",
    "Interactive Practice": "ممارسة تفاعلية",
    "Take Placement Test": "اجتياز اختبار تحديد المستوى",
    "Manage Contact Us Page →": "إدارة صفحة اتصل بنا ←",
    "Get in Touch": "تواصل معنا",
    "Have a question about levels, schedules, or registration? Our team is here to help.": "هل لديك سؤال حول المستويات أو المواعيد أو التسجيل؟ فريقنا هنا لمساعدتك.",
    "Campus Location": "موقع المعهد",
    "Open in Google Maps ↗": "افتح في خرائط غوغل ↗",
    "SEND AN INQUIRY": "أرسل استفساراً",
    "Write Us a Message": "اكتب لنا رسالة",
    "Fill in your details below and we will get back to you shortly.": "املأ بياناتك أدناه وسنتواصل معك في أقرب وقت.",
    "(optional)": "(اختياري)",
    "Message": "الرسالة",
    "Message *": "الرسالة *",
    "Send Message": "إرسال الرسالة",
    "FAQ": "الأسئلة الشائعة",
    "e.g. Aya Rahman": "مثال: آية الرحمان",
    "name@example.com": "name@example.com",
    "Ask about schedules, fees, levels, or group vs. individual classes...": "اسأل عن المواعيد، الأسعار، المستويات، أو الدراسة في أفواج مقابل الدروس الفردية...",
    "Start Now →": "ابدأ الآن ←",
    "← Back to Courses": "→ العودة إلى الدورات",
    "★ VERIFIED STUDENT FEEDBACK": "★ آراء وتقييمات الطلاب الموثقة",
    "Rate This Program": "قيّم هذا البرنامج",
    "Select 1 to 5 stars and share your experience with ELI Institute.": "اختر من نجمة إلى 5 نجوم وشاركنا تجربتك في معهد ELI.",
    "Your Comment *": "تعليقك *",
    "Publish My Rating & Comment ★": "نشر تقييمي وتعليقي ★",
    "Starting Point": "نقطة البداية",
    "Study Format": "نظام الدراسة",
    "Class Style": "نوع الصف",
    "Select Schedule": "اختيار الموعد",
    "Choose Your Starting Point": "اختر نقطة البداية",
    "Placement Assessment Required": "مطلوب اجتياز اختبار تحديد المستوى",
    "Start Your Learning Journey": "ابدأ رحلتك التعليمية",
    "Whether you are a complete beginner or already have some English experience, choose how you would like to begin your learning journey at ELI Institute.": "سواء كنت مبتدئاً تماماً أو لديك معرفة سابقة بالإنجليزية، اختر كيف تود بدء رحلتك التعليمية في معهد ELI.",
    "✦ LEVEL A0 · PRE-BEGINNER": "✦ المستوى A0 · تمهيدي للمبتدئين",
    "⚡ Instant Enrollment": "⚡ تسجيل فوري مباشر",
    "Start from the Beginning (A0)": "ابدأ من الصفر (المستوى A0)",
    "Ideal for learners who want to build a rock-solid foundation from scratch with step-by-step guidance from our teachers.": "مثالي للمتعلمين الذين يرغبون في بناء أساس قوي من الصفر خطوة بخطوة مع أساتذتنا.",
    "No prior English knowledge or placement test required": "لا يتطلب معرفة سابقة بالإنجليزية أو اختبار مستوى",
    "Learn core pronunciation, alphabet, phonics & daily phrases": "تعلّم النطق الصحيح والحروف والصوتيات والعبارات اليومية",
    "Available In-Class at Biskra, Live Online, or Self-Paced": "متاح حضورياً في بسكرة، أو بث مباشر، أو أونلاين مسجل",
    "Start from the Beginning (A0) →": "ابدأ من الصفر (المستوى A0) ←",
    "🎯 LEVEL ASSESSMENT (A0–C1)": "🎯 تقييم المستوى (A0–C1)",
    "⏱ 10–15 Mins · Free": "⏱ 10–15 دقيقة · مجاناً",
    "Start by Taking a Placement Test": "ابدأ باجتياز اختبار تحديد المستوى",
    "Already know some English? Take our interactive assessment to discover your exact English level and unlock matching schedules.": "لديك معرفة سابقة بالإنجليزية؟ اجتز التقييم التفاعلي لاكتشاف مستواك الدقيق وفتح المجموعات المناسبة لك.",
    "Evaluates Reading, Grammar, Vocabulary, Listening & Speaking": "يقيّم القراءة والقواعد والمفردات والاستماع والمحادثة",
    "Instant level recommendation (A0, A1, A2, B1, B2, or C1)": "توصية فورية بالمستوى المناسب (من A0 إلى C1)",
    "Automatically unlocks courses & schedules for your level": "يفتح لك تلقائياً الدورات والمجموعات المطابقة لمستواك",
    "Start by Taking a Test →": "ابدأ باجتياز الاختبار ←",
    "Level A0 Selected": "تم اختيار المستوى A0",
    "Choose Your Study Format": "اختر نظام الدراسة المفضل لديك",
    "Select how you prefer to study Level A0 — in our 24/7 Online Learning Room, face-to-face at ELI Institute Biskra, or in Live Interactive Online classes.": "اختر كيف تفضل دراسة المستوى A0 — عبر منصة الدورات الأونلاين المسجلة، أو حضورياً في مقر معهد ELI بسكرة، أو في حصص بث مباشر تفاعلية.",
    "Study at Your Own Pace · 24/7 Access": "ادرس بالسرعة التي تناسبك · دخول على مدار الساعة",
    "Online Courses": "دورات أونلاين (مسجلة)",
    "Study structured Level A0 video chapters and interactive exercises at your own pace, anytime and anywhere.": "ادرس فصول الفيديو المنظمة والتمارين التفاعلية بالسرعة التي تناسبك في أي وقت ومن أي مكان.",
    "On-demand HD video lessons & chapters": "دروس وفصول فيديو عالية الدقة متاحة في أي وقت",
    "Replay lessons as many times as you need": "أعد مشاهدة الدروس قدر ما تشاء",
    "Choose Online Format →": "اختر الدراسة أونلاين ←",
    "Face-to-Face at ELI Institute Biskra": "دراسة حضورية في مقر معهد ELI بسكرة",
    "In-Class Courses": "دورات حضورية في المعهد (In-Class)",
    "Learn face-to-face with our teachers at ELI Institute Biskra in an inspiring, supportive classroom environment.": "تعلّم وجهاً لوجه مع أساتذتنا في معهد ELI بسكرة داخل بيئة صفية ملهمة وداعمة.",
    "Direct classroom speaking & pronunciation practice": "ممارسة مباشرة للمحادثة والنطق داخل القسم",
    "Available in Group cohorts or 1-to-1 VIP coaching": "متاح في مجموعات تفاعلية أو دروس فردية خاصة (1-to-1)",
    "Choose In-Class Format →": "اختر الدراسة الحضورية ←",
    "Live Interactive Classes with Teachers": "حصص بث مباشر تفاعلية مع الأساتذة",
    "Live Courses": "دورات بث مباشر (Live)",
    "Join scheduled real-time video classes with ELI teachers and fellow students from the comfort of home.": "انضم إلى حصص فيديو مباشرة ومجدولة مع أساتذة معهد ELI وزملائك الطلاب من منزلك.",
    "Live teacher feedback & interactive speaking rooms": "تصحيح مباشر من الأستاذ وغرف محادثة تفاعلية",
    "Choose Group sessions or Private 1-to-1 mentoring": "اختر بين المجموعات أو التدريب الفردي الخاص",
    "Choose Live Format →": "اختر البث المباشر ←",
    "← Back to starting options": "→ العودة إلى خيارات البداية",
    "← Back to study formats": "→ العودة إلى أنظمة الدراسة",
    "← Back to previous step": "→ العودة إلى الخطوة السابقة",
    "Individual or Group": "فردي أو في مجموعة",
    "Choose Individual or Group": "اختر الدراسة الفردية أو في مجموعة",
    "Select your preferred class style below to unlock available Level A0 schedules and time slots.": "اختر أسلوب الدراسة المفضل لديك أدناه لعرض المجموعات والمواعيد المتاحة.",
    "Private 1-to-1 Personalized Coaching": "تدريب فردي خاص ومخصص (1-to-1)",
    "Individual Lessons (1-to-1)": "دروس فردية خاصة (1-to-1)",
    "Dedicated teacher attention & customized pacing": "تركيز كامل من الأستاذ وسرعة تعلم مخصصة لك",
    "Flexible morning, afternoon, or evening slots": "أوقات مرنة صباحية أو مسائية",
    "View Individual A0 Schedules →": "عرض مواعيد الدروس الفردية A0 ←",
    "View Individual Schedules →": "عرض مواعيد الدروس الفردية ←",
    "Interactive Small-Group Sessions": "حصص جماعية تفاعلية في مجموعات مصغرة",
    "Group Classes": "دروس جماعية (مجموعات Groups)",
    "View Group A0 Schedules →": "عرض مواعيد المجموعات A0 ←",
    "View Group Schedules →": "عرض مواعيد المجموعات ←",
    "Select Your Class Schedule": "اختر المجموعة والتوقيت المناسب لك",
    "Choose your preferred schedule below to complete your registration.": "اختر المجموعة والموعد المناسب لك أدناه لإتمام تسجيلك.",
    "👥 Group Class": "👥 مجموعة دراسية",
    "👤 1-to-1 Individual": "👤 درس فردي خاص (1-to-1)",
    "🎥 Live via Google Meet": "🎥 بث مباشر عبر Google Meet",
    "🏫 In-Class · Biskra": "🏫 حضوري · معهد بسكرة",
    "📅 Days": "📅 الأيام",
    "⏰ Time": "⏰ التوقيت",
    "🗓️ Starts · Teacher": "🗓️ تاريخ البدء · الأستاذ",
    "📍 Classroom": "📍 القاعة",
    "🎥 Platform": "🎥 المنصة",
    "Google Meet Live": "بث مباشر Google Meet",
    "🟢 Private 1-to-1 Slot Available": "🟢 مقعد فردي خاص متاح",
    "Reserve Seat →": "احجز مقعدك الآن ←",
    "Submit Registration ✓": "تأكيد وإرسال التسجيل ✓",
    "Create Account & Submit Registration →": "إنشاء الحساب وإرسال التسجيل ←",
    "Pay in person at ELI Institute": "الدفع نقداً في مقر معهد ELI",
    "Edahabia Card": "بطاقة الذهبية (Edahabia)",
    "Visa / Bank Card": "بطاقة فيزا / بطاقة بنكية",
    "Visa Card": "بطاقة فيزا (Visa)",
    "Pay at ELI Institute": "الدفع في مقر معهد ELI",

    // Placement Test Page & Quiz
    "✦ ELI INSTITUTE · ENGLISH LEVEL ASSESSMENT": "✦ معهد ELI · تقييم مستوى اللغة الإنجليزية",
    "Discover Your Exact English Level": "اكتشف مستواك الدقيق في اللغة الإنجليزية",
    "Select your age group below to start our interactive placement assessment immediately — no registration form required before the test.": "اختر فئتك العمرية أدناه لبدء اختبار تحديد المستوى التفاعلي فوراً — دون الحاجة لملء استمارة قبل الاختبار.",
    "📖 Reading, Grammar & Vocabulary": "📖 القراءة والقواعد والمفردات",
    "🎧 Audio Listening Check": "🎧 اختبار الاستماع الصوتي",
    "🎙️ Interactive Speaking Prompt": "🎙️ تقييم المحادثة التفاعلي",
    "⚡ Instant Level A0–C1 Result": "⚡ نتيجة فورية للمستوى (A0–C1)",
    "✦ STEP 1 · SELECT YOUR AGE GROUP": "✦ الخطوة 1 · اختر فئتك العمرية",
    "Start at the right level from day one. Pick your age group and find out where you stand in minutes.": "ابدأ من المستوى الصحيح من أول يوم. اختر فئتك العمرية واكتشف مستواك الحقيقي في دقائق.",
    "Who Is Taking the Placement Test?": "من سيجتاز اختبار تحديد المستوى؟",
    "Start My Placement Test →": "ابدأ اختبار تحديد المستوى الآن ←",
    "✦ HOW IT WORKS": "✦ كيف يعمل الاختبار",
    "4 Simple Steps to Your English Course": "4 خطوات بسيطة للوصول إلى دورتك المناسبة",
    "Our placement test evaluates your real skills in about 10–15 minutes and recommends the exact course for your level.": "يقيّم اختبارنا مهاراتك الحقيقية في حوالي 10 إلى 15 دقيقة ويوصي بالدورة المطابقة تماماً لمستواك.",
    "Reading & Grammar": "القراءة والقواعد",
    "Answer multiple-choice questions covering essential vocabulary, grammar structures, and short reading passages.": "أجب عن أسئلة متعددة الخيارات تغطي المفردات الأساسية والتراكيب النحوية ونصوص القراءة القصيرة.",
    "Listening Comprehension": "فهم المسموع (Listening)",
    "Listen to short audio recordings at your own pace and select the correct answer for each clip.": "استمع إلى التسجيلات الصوتية القصيرة واختر الإجابة الصحيحة لكل مقطع.",
    "Speaking Check": "اختبار المحادثة (Speaking)",
    "Use your microphone (or type your response) on the final question to complete your communication check.": "استخدم الميكروفون للتحدث (أو اكتب إجابتك) في السؤال الأخير لإتمام تقييم التواصل.",
    "Instant Level & Schedules": "النتيجة الفورية وجداول المجموعات",
    "Get your recommended ELI level (A0–C1) immediately and browse matching Online, Live, or In-Class schedules.": "احصل على مستواك الموصى به (A0–C1) فوراً وتصفح المجموعات المتاحة أونلاين أو مباشر أو حضوري.",
    "Let's find your level.": "لنكتشف مستواك معاً.",
    "Complete the sections at your own pace. Answer as carefully as you can.": "أكمل أقسام الاختبار بالسرعة التي تناسبك، وأجب بدقة قدر الإمكان.",
    "A little step towards your English level.": "خطوة بسيطة نحو معرفة مستواك في الإنجليزية.",
    "← Previous": "→ السابق",
    "Next 10 Questions →": "الـ 10 أسئلة التالية ←",
    "Submit My Answers ✓": "إرسال إجاباتي وعرض النتيجة ✓",
    "Your placement assessment is complete. Here is your recommended starting level at ELI Institute.": "اكتمل تقييم تحديد المستوى الخاص بك. إليك المستوى الموصى به للبدء في معهد ELI.",
    "Your Current Level": "مستواك الحالي",
    "Test Score": "نتيجة الاختبار",
    "Retake Test ↻": "إعادة الاختبار ↻",
    "Finish": "إنهاء",
    "ELI Institute Level Progression Scale": "سلم تدرج المستويات في معهد ELI",
    "Stage": "المرحلة",
    "Level": "المستوى",
    "Scale": "المقياس",
    "ELI Program Track": "مسار برنامج ELI",
    "What You Achieve at This Level": "ما ستحققه في هذا المستوى",
    "★ YOUR LEVEL": "★ مستواك الحالي",

    // Events Page (/news)
    "ELI INSTITUTE · COMMUNITY & UPDATES": "معهد ELI · أخبار وفعاليات المعهد",
    "News, Workshops & Institute Events": "أخبار المعهد، الورشات والفعاليات",
    "Stay connected with our latest course launches, speaking clubs, cultural workshops, and student celebrations at ELI Institute Biskra.": "تابع أحدث الدورات، نوادي المحادثة، الورشات الثقافية، وفعاليات الطلاب في معهد ELI بسكرة.",
    "🎓 Academic Announcements": "🎓 الإعلانات الأكاديمية",
    "🗣️ Speaking Clubs & Workshops": "🗣️ نوادي المحادثة والورشات",
    "🏆 Student Milestones": "🏆 إنجازات الطلاب",
    "📅 Scheduled Events": "📅 الفعاليات المجدولة",
    "🎬 Video Events": "🎬 فعاليات الفيديو",
    "🎬 Videos & Media": "🎬 الفيديوهات والوسائط",
    "✦ LATEST HIGHLIGHT": "✦ أحدث فعالية",
    "📣 Official Update": "📣 إعلان رسمي",
    "🎬 Video": "🎬 فيديو",
    "🖼️ Poster": "🖼️ ملصق",
    "ELI Institute · Biskra": "معهد ELI · بسكرة",
    "ELI Institute Biskra": "معهد ELI بسكرة",
    "Read Full Details →": "قراءة التفاصيل الكاملة ←",
    "External Link ↗": "رابط خارجي ↗",
    "Open Event Link ↗": "فتح رابط الفعالية ↗",
    "Explore Our Courses →": "استكشف دوراتنا ←",
    "No matching events found": "لم يتم العثور على فعاليات مطابقة",
    "Try clearing your search filter or switching to \"All Events\".": "جرّب مسح كلمة البحث أو التبديل إلى 'كل الفعاليات'.",
    "Exciting Events Are on the Way!": "فعاليات مميزة قادمة قريباً!",
    "NEVER MISS A MOMENT": "لا تفوّت أي جديد",
    "Follow ELI Institute on Instagram": "تابع معهد ELI على إنستغرام",
    "See daily classroom highlights, student stories, reels, and instant event reminders on our official page.": "شاهد مقتطفات يومية من الأقسام، قصص الطلاب، الفيديوهات القصيرة، وتذكيرات الفعاليات على صفحتنا الرسمية.",
    "Follow @elibiskra ↗": "تابع @elibiskra ↗",
    "Contact Our Team →": "تواصل مع فريقنا ←",

    // Contact Us Page
    "ELI INSTITUTE BISKRA · GET IN TOUCH": "معهد ELI بسكرة · تواصل معنا",
    "Let’s Talk About Your English Goals.": "لنتحدث عن أهدافك في تعلم الإنجليزية.",
    "Whether you want to book a placement test, ask about class schedules, or visit our campus in Biskra, our friendly team is ready to help you every step of the way.": "سواء كنت ترغب في حجز اختبار تحديد المستوى، أو الاستفسار عن مواعيد المجموعات، أو زيارة مقرنا في بسكرة، فريقنا مستعد لمساعدتك في كل خطوة.",
    "📍 Open in Google Maps ↗": "📍 فتح الموقع في خرائط غوغل ↗",
    "Biskra Campus": "مقر بسكرة",
    "Visit Our Institute": "تفضّل بزيارة معهدنا",
    "Direct Lines": "أرقام التواصل المباشر",
    "Call Our Reception": "اتصل بالاستقبال",
    "Call ELI Now": "اتصل بالمعهد الآن",
    "Social & DM": "التواصل الاجتماعي",
    "Follow & Message Us": "تابعنا وراسلنا",
    "Connect with us on Instagram for daily updates, course reels, and quick direct messages.": "تواصل معنا عبر إنستغرام لمتابعة التحديثات اليومية والفيديوهات والرسائل المباشرة.",
    "Reception Hours": "ساعات الاستقبال",
    "Opening Hours": "أوقات العمل",
    "View Available Courses": "عرض الدورات المتاحة",
    "✦ PERSONALIZED GUIDANCE": "✦ إرشاد وتوجيه مخصص",
    "Send Us a Quick Inquiry": "أرسل لنا استفساراً سريعاً",
    "Tell us who is learning and what you are looking for. We will prepare your message so you can reach our team right away.": "أخبرنا من يود الدراسة وما الذي تبحث عنه، وسنجهز رسالتك للتواصل الفوري مع فريقنا.",
    "Your Full Name *": "اسمك الكامل *",
    "Phone Number *": "رقم الهاتف *",
    "Interested Program": "البرنامج المطلوب",
    "Preferred Study Format": "نظام الدراسة المفضل",
    "Your Question or Message *": "سؤالك أو رسالتك *",
    "Send Message to ELI Team ✓": "إرسال الرسالة إلى فريق ELI ✓",
    "📍 CAMPUS LOCATION": "📍 موقع المعهد",
    "Open in Biskra": "مفتوح في بسكرة",
    "Open Directions in Google Maps ↗": "فتح الاتجاهات في خرائط غوغل ↗",
    "✦ QUICK ANSWERS": "✦ إجابات سريعة",
    "Frequently Asked Questions": "الأسئلة الشائعة",
    "Everything you need to know before starting your English course at ELI Institute.": "كل ما تحتاج معرفته قبل البدء في دورتك لتعلم اللغة الإنجليزية في معهد ELI.",
    "How do I know which English level (A0–C1) is right for me?": "كيف أعرف مستوى اللغة الإنجليزية (A0–C1) المناسب لي؟",
    "What is the difference between In-Class, Live, and Online courses?": "ما الفرق بين الدورات الحضورية (In-Class) والمباشرة (Live) والأونلاين (Online)؟",
    "How can I pay for my course registration?": "كيف يمكنني دفع رسوم التسجيل في الدورة؟",
    "Can I choose between Group classes and Individual (1-to-1) lessons?": "هل يمكنني الاختيار بين الدراسة في مجموعة أو الدروس الفردية الخاصة (1-to-1)؟",
    "Ready to Discover Your English Level?": "هل أنت مستعد لاكتشاف مستواك في الإنجليزية؟",
    "Take our placement test in minutes or explore our courses for Kids, Teens, and Adults.": "اجتز اختبار تحديد المستوى في دقائق أو استكشف دوراتنا للأطفال والمراهقين والكبار.",
    "Take the Placement Test →": "اجتز اختبار تحديد المستوى ←",
    "Browse Courses →": "تصفح الدورات ←",
    "Group Waiting List (When Max Seats Are Reached)": "قائمة الانتظار للأفواج (عند اكتمال الحد الأقصى للمقاعد)",
    "No students on the Waiting List right now. When any Group reaches its maximum seats, students who apply for that time slot will appear here automatically.": "لا يوجد طلاب في قائمة الانتظار حالياً. عندما يمتلئ أي فوج، سيظهر الطلاب المسجلون في قائمة الانتظار هنا تلقائياً.",
    "This Group & Time Slot Is Full — Join the Priority Waiting List!": "هذا الفوج والتوقيت ممتلئ حالياً — سجّل في قائمة الانتظار ذات الأولوية!",
    "Enter your First Name, Last Name, Phone Number, and Email below. You will be added automatically to our Waiting List in the Admin Dashboard, and as soon as a seat opens, we will enroll you and email you a direct link!": "أدخل الاسم واللقب ورقم الهاتف والبريد الإلكتروني أدناه. سيتم تسجيلك تلقائياً في قائمة الانتظار لدى الإدارة، وفور توفر مقعد شاغر سنقوم بإضافتك وإرسال رابط التسجيل لبريدك الإلكتروني!",
    "First Name *": "الاسم (First Name) *",
    "Last Name *": "اللقب (Last Name) *",
    "Email Address *": "البريد الإلكتروني (Email Address) *",
    "Teacher Access": "دخول كأستاذ (Teacher Access)",
    "Class Style (Group / VIP 1-to-1) *": "نوع الصف (فوج Group / فردي VIP 1-to-1) *",
    "Requested Group & Schedule *": "الفوج والموعد المطلوب *",
    "First Name (الاسم) *": "الاسم (First Name) *",
    "Last Name (اللقب) *": "اللقب (Last Name) *",
    "Phone Number (رقم الهاتف) *": "رقم الهاتف (Phone Number) *",
    "Email Address (البريد الإلكتروني) *": "البريد الإلكتروني (Email Address) *",
    "⏳ WAITING LIST CONFIRMED": "⏳ تم تأكيد التسجيل في قائمة الانتظار",
    "We Will Email You as Soon as a Seat Opens!": "سنراسلك عبر البريد الإلكتروني فور توفر مقعد شاغر!",
    "← View Other Available Groups": "→ عرض الأفواج الأخرى المتاحة",
    "Back to Home →": "العودة إلى الرئيسية ←",
    "Date": "التاريخ",
    "Phone & Email": "الهاتف والإيميل",
    "Program & Level": "البرنامج والمستوى",
    "Group & Schedule": "الفوج والموعد",
    "Change Group": "تغيير الفوج",
    "Payment Status": "حالة الدفع",
    "Full Name": "الاسم الكامل",
    "Group # & Schedule": "رقم الفوج والموعد",
    "Payment Status & Access": "حالة الدفع والوصول",
    "Manage Payment / Edit Student": "إدارة الدفع / تعديل الطالب",
    "🎓 Adults": "🎓 الكبار (Adults)",
    "🚀 Teens": "🚀 المراهقين (Teens)",
    "🌟 Kids": "🌟 الأطفال (Kids)",
    "🏫 In-Class": "🏫 حضوري",
    "🎥 Live": "🎥 مباشر",
    "💻 Online": "💻 أونلاين"
  };

  const AR_PLACEHOLDERS = {
    "Search courses, levels (A0, A1, B1...), schedules, or tests...": "ابحث عن الدورات، المستويات (A0, A1, B1...)، المواعيد أو الاختبار...",
    "Search by student name, phone, email, or group...": "ابحث باسم الطالب، رقم الهاتف، البريد، أو الفوج...",
    "Search events or workshops...": "ابحث في الفعاليات أو الورشات...",
    "Your Full Name *": "الاسم الكامل *",
    "Phone Number (06 59...)": "رقم الهاتف (0659...)",
    "Email (for auto-voucher)": "البريد الإلكتروني (لإرسال القسيمة)",
    "Enter your username": "أدخل اسم المستخدم",
    "Enter your password": "أدخل كلمة المرور",
    "Enter your full name": "أدخل اسمك الكامل",
    "Enter your first name": "أدخل اسمك",
    "Enter your last name": "أدخل لقبك",
    "yourname@gmail.com": "yourname@gmail.com",
    "Choose a username": "اختر اسم مستخدم",
    "Choose your username": "اختر اسم المستخدم الخاص بك",
    "Create a password (min 6 characters)": "أنشئ كلمة مرور (6 أحرف على الأقل)",
    "Your city / address": "المدينة / العنوان",
    "Any learning preferences or questions": "أي ملاحظات أو استفسارات إضافية",
    "Answer": "الإجابة",
    "Write a message to ELI Administration...": "اكتب رسالة لإدارة معهد ELI..."
  };

  const DYNAMIC_PATTERNS = [
    [/^All Events \((\d+)\)$/i, "كل الفعاليات ($1)"],
    [/^All Updates \((\d+)\)$/i, "كل التحديثات ($1)"],
    [/^All Notifications \((\d+)\)$/i, "كل الإشعارات ($1)"],
    [/^Unread Only \((\d+)\)$/i, "غير المقروءة فقط ($1)"],
    [/^(?:🔔 )?Open Notifications \((\d+)\) ▼$/i, "فتح الإشعارات ($1) ▼"],
    [/^(?:🔔 )?Close Notifications ▲$/i, "إغلاق الإشعارات ▲"],
    [/^(\d+) Unread$/i, "$1 غير مقروء"],
    [/^(\d+) Total$/i, "$1 الإجمالي"],
    [/^(\d+) Unpaid Students?$/i, "$1 طلاب غير مسددين"],
    [/^(\d+) Waiting Students?$/i, "$1 طالب في الانتظار"],
    [/^(\d+) students?$/i, "$1 طالب"],
    [/^(\d+) Leads?$/i, "$1 طلب عرض"],
    [/^(\d+) Reviews?$/i, "$1 تقييم"],
    [/^(\d+) Pending$/i, "$1 قيد الانتظار"],
    [/^(\d+) Questions$/i, "$1 سؤال"],
    [/^(?:👥 )?Group (\d+)$/i, "👥 الفوج $1"],
    [/^Group (\d+) — (.+)$/i, "الفوج $1 — $2"],
    [/^Group (\d+) Is Currently Full$/i, "الفوج $1 ممتلئ حالياً"],
    [/^📋 Join the Waiting List for Group (\d+)$/i, "📋 التسجيل في قائمة الانتظار للفوج $1"],
    [/^(?:🎓 )?Level ([A-C][0-2])$/i, "🎓 المستوى $1"],
    [/^Take Your Place \(Level ([A-C][0-2])\) →$/i, "احجز مقعدك الآن (المستوى $1) ←"],
    [/^Well done, (.+)!$/i, "أحسنت يا $1!"],
    [/^Welcome back, (.+)!$/i, "مرحباً بعودتك، $1!"],
    [/^Welcome to the ELI Family, (.+)!$/i, "أهلاً بك في عائلة معهد ELI، $1!"],
    [/^🟢 (\d+) \/ (\d+) seats left \(Min (\d+)\)$/i, "🟢 متبقي $1 من $2 مقعد (الحد الأدنى $3)"],
    [/^🔴 Group Full \((\d+) \/ (\d+) seats — Max Reached\)$/i, "🔴 الفوج ممتلئ ($1 / $2 مقعد — اكتمل العدد)"],
    [/^🟢 (\d+) Seats? Open \((\d+)\/(\d+)\)$/i, "🟢 متوفر $1 مقعد شاغر ($2/$3)"],
    [/^🔴 Full \((\d+)\/(\d+) seats\)$/i, "🔴 ممتلئ ($1/$2 مقعد)"],
    [/^(\d+) \/ (\d+) students$/i, "$1 / $2 طالب"]
  ];

  Object.assign(AR_DICT, {
    "🔔 Admin · Custom Email Creator, Scheduler & Automated Rules": "🔔 الإدارة · منشئ وجدولة الإيميلات والقواعد التلقائية",
    "Manage Push Notifications, Custom Emails & Schedules": "إدارة الإشعارات الفورية، الإيميلات المخصصة والرسائل المجدولة",
    "Create and send any custom email message immediately, schedule it for a specific date & time, or set it as an automatic rule triggered by website events.": "أنشئ وأرسل أي رسالة إيميل مخصصة فوراً، أو جدولها في تاريخ ووقت محددين، أو اجعلها قاعدة تلقائية تعمل عند حدوث إجراء في الموقع.",
    "➕ Create / Schedule New Email ↓": "➕ إنشاء / جدولة إيميل جديد ↓",
    "📋 View Scheduled & Custom Emails": "📋 عرض الإيميلات المجدولة والمخصصة",
    "✉️ Create / Schedule Email →": "✉️ إنشاء / جدولة إيميل ←",
    "✉️ Send / Schedule Custom Email": "✉️ إرسال / جدولة إيميل مخصص",
    "▲ Close Email Composer": "▲ إغلاق نافذة الإيميل",
    "✉️ QUICK EMAIL COMPOSER & SCHEDULER": "✉️ مؤلف وجدولة الإيميل السريع",
    "Send or Schedule a Custom Email Message": "إرسال أو جدولة رسالة بريد إلكتروني مخصصة",
    "📋 Manage All Scheduled Emails & Rules →": "📋 إدارة جميع الإيميلات المجدولة والقواعد ←",
    "Message Title *": "عنوان الرسالة (للمرجع) *",
    "⏰ When to Send *": "⏰ متى تُرسل الرسالة؟ *",
    "🚀 Send Immediately Now": "🚀 إرسال فوري الآن",
    "📅 Schedule Date & Time": "📅 جدولة في تاريخ ووقت محدد",
    "⚡ Automatic Event Rule": "⚡ قاعدة حدث تلقائية",
    "📅 Scheduled Date & Time *": "📅 تاريخ ووقت الإرسال المجدول *",
    "⚡ Website Event *": "⚡ الحدث التلقائي في الموقع *",
    "👥 Target Recipients *": "👥 الفئة المستهدفة (المستلمون) *",
    "👩‍🎓 All Students (Matching Filters)": "👩‍🎓 جميع الطلاب (المطابقون للفلاتر)",
    "✅ Paid / Unlocked Students Only": "✅ الطلاب المسددون (المفتوحة دوراتهم) فقط",
    "⏳ Unpaid / Pending Students Only": "⏳ الطلاب غير المسددين (قيد الانتظار) فقط",
    "📋 Waiting List Students": "📋 طلاب قائمة الانتظار",
    "👨‍🏫 All Active Teachers": "👨‍🏫 جميع الأساتذة النشطين",
    "✉️ Specific Email Address(es)": "✉️ بريد إلكتروني محدد (إدخال يدوي)",
    "✉️ Recipient Email(s) *": "✉️ البريد الإلكتروني للمستلم *",
    "🏫 Study Format": "🏫 نظام الدراسة",
    "🎓 Category": "🎓 الفئة العمرية",
    "📊 Level": "📊 المستوى",
    "✉️ Email Subject *": "✉️ موضوع رسالة الإيميل (Subject) *",
    "📝 Email Message Body *": "📝 نص رسالة الإيميل *",
    "💬 Also deliver to Student/Teacher In-App Chat Box": "💬 إرسال نسخة أيضاً إلى صندوق محادثة الطالب/الأستاذ داخل الموقع",
    "🚀 Send / Schedule Email Now ✓": "🚀 إرسال / جدولة الإيميل الآن ✓",
    "✉️ CUSTOM EMAIL CREATOR · SCHEDULER · AUTOMATIC TRIGGERS": "✉️ استوديو إنشاء وجدولة الإيميلات والقواعد التلقائية",
    "➕ Create & Schedule Custom Email Message or Automated Rule": "➕ إنشاء وجدولة رسالة إيميل مخصصة أو قاعدة إرسال تلقائية",
    "1. Message Title & When to Send (Delivery Timing)": "1. اسم الرسالة وتوقيت الإرسال (متى تُرسل؟)",
    "Campaign / Message Name (For Admin Reference) *": "اسم الحملة / عنوان الرسالة (للمرجع في الإدارة) *",
    "⏰ When Should This Email Be Sent? *": "⏰ متى يجب إرسال هذا الإيميل؟ *",
    "🚀 Send Immediately Now (When Clicking Save)": "🚀 إرسال فوري الآن (بمجرد الضغط على حفظ)",
    "📅 Schedule for a Specific Date & Time": "📅 جدولة الإرسال في تاريخ وساعة محددين",
    "⚡ Automatic Event Rule (When Student Registers / Pays / etc.)": "⚡ قاعدة حدث تلقائية (عند تسجيل طالب / تأكيد دفع / إلخ)",
    "⚡ Choose Automatic Website Event *": "⚡ اختر الحدث التلقائي في الموقع *",
    "1. When Student Registers in Group / Schedule (In-Class or Live)": "1. عند تسجيل طالب في فوج / موعد (حضوري أو مباشر)",
    "2. When Student Registers in Self-Paced Online Course": "2. عند تسجيل طالب في دورة أونلاين مسجلة",
    "3. When Group / Schedule Payment is Approved (Unlocked)": "3. عند تأكيد دفع فوج دراسي وفتح الدورة",
    "4. When Online Course Payment is Approved (Unlocked)": "4. عند تأكيد دفع دورة أونلاين وفتح الفيديوهات",
    "5. When Live Google Meet Link is Added or Updated": "5. عند إضافة أو تحديث رابط البث المباشر Google Meet",
    "6. When Seat Opens on Waiting List": "6. عند توفر مقعد شاغر في قائمة الانتظار",
    "7. When Student is Added Manually at Reception": "7. عند تسجيل طالب يدوياً في مكتب الاستقبال",
    "8. When Visitor Claims Footer Discount Voucher": "8. عند طلب قسيمة تخفيض من صندوق العروض",
    "9. When New Teacher Registers or is Added": "9. عند تسجيل أو إضافة أستاذ جديد",
    "🎨 Email Visual Theme": "🎨 التصميم البصري للإيميل",
    "🎉 Royal Purple & Gold Celebration": "🎉 التصميم الاحتفالي الملكي (بنفسجي وذهبي)",
    "🎥 Classroom / Academic Notice": "🎥 تصميم إشعار دراسي / قاعة مباشرة",
    "🎁 Special Offer / Voucher Card": "🎁 تصميم عرض خاص / قسيمة تخفيض",
    "🏛️ Official Standard ELI Letter": "🏛️ رسالة رسمية قياسية من معهد ELI",
    "2. Who Should Receive This Message? (Target Audience & Filters)": "2. من يجب أن يستلم هذه الرسالة؟ (الفئة المستهدفة والفلاتر)",
    "👩‍🎓 All Registered Students (Matching Filters)": "👩‍🎓 جميع الطلاب المسجلين (المطابقون للفلاتر)",
    "⏳ Unpaid / Pending Students Only (Payment Reminder)": "⏳ الطلاب غير المسددين فقط (تذكير بالدفع)",
    "📋 Students on Group Waiting List": "📋 الطلاب المسجلون في قائمة الانتظار",
    "👨‍🏫 All Active Teachers / Instructors": "👨‍🏫 جميع الأساتذة النشطين في المعهد",
    "✉️ Specific Email Address(es) (Enter Manually)": "✉️ عناوين بريد إلكتروني محددة (إدخال يدوي)",
    "✉️ Enter Recipient Email Address(es) (comma-separated) *": "✉️ أدخل البريد الإلكتروني للمستلمين (مفصولة بفاصلة) *",
    "🏫 Study Format Filter": "🏫 تصفية حسب نظام الدراسة",
    "All Formats (In-Class, Live & Online)": "جميع الأنماط (حضوري، مباشر وأونلاين)",
    "🏫 In-Class Only (Biskra Campus)": "🏫 الحضوري فقط (مقر بسكرة)",
    "🎥 Live Online Only (Google Meet)": "🎥 البث المباشر فقط (Google Meet)",
    "💻 Self-Paced Online Only": "💻 الدورات الأونلاين المسجلة فقط",
    "🎓 Age Category Filter": "🎓 تصفية حسب الفئة العمرية",
    "📊 Level Filter": "📊 تصفية حسب المستوى",
    "👥 Group Filter": "👥 تصفية حسب الفوج",
    "3. Email Subject, Message Content & Optional Chat Box Delivery": "3. موضوع الإيميل، محتوى الرسالة وخيار صندوق المحادثة",
    "💬 Also send to Student/Teacher In-App Chat Box": "💬 إرسال نسخة أيضاً إلى صندوق محادثة الطالب/الأستاذ داخل الموقع",
    "Click to insert placeholder:": "اضغط لإدراج متغير تلقائي:",
    "✉️ Email Subject Line *": "✉️ سطر موضوع الإيميل (Subject) *",
    "📝 Email Body Text (Automatically wrapped in Official ELI Logo & Royal Purple Frame) *": "📝 نص رسالة الإيميل (يُحاط تلقائياً بشعار معهد ELI والإطار الملكي الرسمي) *",
    "💬 In-App Chat Box Message (Optional — leave blank to use Email Body)": "💬 رسالة صندوق المحادثة في الموقع (اختياري — اتركه فارغاً لاستخدام نص الإيميل)",
    "🚀 Send Email Message Immediately Now ✓": "🚀 إرسال رسالة الإيميل فوراً الآن ✓",
    "📅 Save & Schedule Email for Selected Date/Time ✓": "📅 حفظ وجدولة الإيميل للتاريخ والوقت المحددين ✓",
    "⚡ Save & Activate Automatic Event Email Rule ✓": "⚡ حفظ وتفعيل قاعدة الإيميل التلقائية للحدث ✓",
    "CUSTOM & SCHEDULED EMAILS ARCHIVE": "سجل الإيميلات المخصصة والمجدولة",
    "Title & Subject": "العنوان والموضوع",
    "When to Send (Trigger)": "توقيت الإرسال (الحدث/الموعد)",
    "Target Audience & Filters": "الفئة المستهدفة والفلاتر",
    "Status & Sent Count": "الحالة وعدد الرسائل المرسلة",
    "🚀 Immediate Broadcast": "🚀 إرسال فوري مباشر",
    "⏳ Waiting for Scheduled Time": "⏳ بانتظار حلول موعد الإرسال",
    "▶️ Send Now": "▶️ إرسال الآن",
    "✏️ Edit": "✏️ تعديل",
    "⏸ Pause": "⏸ إيقاف مؤقت",
    "▶️ Activate": "▶️ تفعيل",
    "No custom or scheduled emails created yet": "لم يتم إنشاء أي إيميلات مخصصة أو مجدولة بعد",
    "Use the studio form above to send an immediate broadcast, schedule an email for a future date/time, or add an automatic event rule.": "استخدم النموذج أعلاه لإرسال إيميل فوري، أو جدولة رسالة لتاريخ ووقت قادم، أو إضافة قاعدة إرسال تلقائية عند حدوث إجراء في الموقع."
});

  Object.assign(AR_DICT, {
    "Default dates: 1 December 2026 – 30 December 2026. You can change them at any time.": "التواريخ الافتراضية: 1 ديسمبر 2026 – 30 ديسمبر 2026. يمكنك تغييرها في أي وقت.",
    "Why Choose ELI Video": "فيديو لماذا تختار معهد ELI",
    "Add or replace the video displayed in the homepage’s Why Choose ELI section.": "إضافة أو استبدال الفيديو المعروض في قسم (لماذا تختار معهد ELI) بالصفحة الرئيسية.",
    "Add or replace the video displayed in the homepage's Why Choose ELI section.": "إضافة أو استبدال الفيديو المعروض في قسم (لماذا تختار معهد ELI) بالصفحة الرئيسية.",
    "Manage News & Events": "إدارة الأخبار والفعاليات",
    "Create, edit, publish, and remove institute announcements and events.": "إنشاء وتعديل ونشر وحذف إعلانات وفعاليات المعهد.",
    "Manage Schedules": "إدارة الجداول والأفواج والمواعيد",
    "Manage available schedules and the options students can choose.": "إدارة الجداول والأوقات المتاحة والخيارات التي يمكن للطلاب اختيارها.",
    "Manage Courses": "إدارة الدورات الأونلاين",
    "Add courses, set levels and formats, and control which courses students can see.": "إضافة الدورات، تحديد المستويات والأنماط، والتحكم في الدورات التي تظهر للطلاب.",
    "Email & SMTP Settings": "إعدادات البريد الإلكتروني (SMTP)",
    "Configure your Gmail / SMTP email to automatically send Google Meet links, course unlocks, and chat messages to students.": "إعداد بريد Gmail / SMTP لإرسال روابط Google Meet، وتأكيدات فتح الدورات، ورسائل المحادثة للطلاب تلقائياً.",
    "Manage Course Categories": "إدارة فئات الدورات",
    "Edit Adults, Teens, Kids & custom category cards, photos, minimum levels, and starting options.": "تعديل بطاقات الكبار والمراهقين والأطفال والفئات المخصصة، الصور، المستويات الدنيا، وخيارات البدء.",
    "Automated Messages & Emails Control": "التحكم في الرسائل والإيميلات التلقائية",
    "Control every case where notifications or emails are sent to students and edit their exact text.": "التحكم في جميع الحالات التي تُرسل فيها الإشعارات أو الإيميلات للطلاب وتعديل نصوصها بدقة.",
    "Manage Teachers, Permissions & Portal Button": "إدارة الأساتذة والصلاحيات وزر البوابة",
    "Show/hide the Teacher Login button, create teacher accounts manually, and set flexible teacher permissions.": "إظهار/إخفاء زر دخول الأستاذ، إنشاء حسابات الأساتذة يدوياً، وتحديد صلاحيات الأساتذة بمرونة.",
    "Certificate Maker & Delivery Studio": "استوديو تصميم وإصدار الشهادات",
    "Upload certificate templates, edit student names & verification QR codes, print for In-Class or email to students.": "تصميم الشهادات الرسمية، تعديل أسماء الطلاب ورموز التحقق QR، والطباعة الفورية أو الإرسال بالإيميل.",
    "Chargily Pay Gateway (Edahabia & Visa Card)": "بوابة الدفع الإلكتروني Chargily (البطاقة الذهبية و Visa)",
    "Connect Chargily Pay V2 (Test or Live API keys) so students can pay online with Edahabia, CIB, or Visa Card and unlock their courses automatically.": "ربط بوابة Chargily Pay V2 (مفاتيح التجربة أو التشغيل الحي) لتمكين الطلاب من الدفع أونلاين بالبطاقة الذهبية أو CIB أو فيزا وفتح دوراتهم تلقائياً.",
    "Staff Dashboard · Home Page": "لوحة تحكم الإدارة · الصفحة الرئيسية",
    "Manage the homepage video and the registration countdown settings.": "إدارة فيديو الصفحة الرئيسية وإعدادات العد التنازلي للتسجيل والتخفيضات.",
    "Preview Student Homepage ↗": "معاينة الصفحة الرئيسية للطالب ↗",
    "HOMEPAGE PROMOTION": "العرض الترويجي في الصفحة الرئيسية",
    "Choose when registration opens and when the discount ends. These dates control the countdown shown on the homepage.": "اختر تاريخ بدء التسجيل وتاريخ انتهاء التخفيض. تتحكم هذه التواريخ في العداد التنازلي الظاهر في الصفحة الرئيسية.",
    "Registration opens": "يبدأ التسجيل في",
    "Discount ends": "ينتهي التخفيض في",
    "1. Filter by Category:": "1. التصفية حسب الفئة:",
    "1. Header Teacher Icon Visibility & Default Permissions": "1. إظهار زر الأستاذ في الشريط العلوي والصلاحيات الافتراضية",
    "1. Hero Banner Text": "1. نصوص الواجهة العلوية (Hero Banner)",
    "1. Homepage Hero Banner (Top Welcome Section)": "1. الواجهة الترحيبية العلوية في الصفحة الرئيسية",
    "1. Study Format *": "1. نظام الدراسة *",
    "2. About ELI Institute Page (/about)": "2. صفحة حول معهد إيلي (/about)",
    "2. Add Teacher Manually (Multi-Category, Multi-Group & Telegram)": "2. إضافة أستاذ يدوياً (الفئات، الأفواج وتيليجرام)",
    "2. Campus Address & Google Maps Link": "2. عنوان المعهد ورابط خرائط غوغل",
    "2. Class Style (Group / VIP 1-to-1) *": "2. نظام الصف (فوج جماعي / فردي VIP) *",
    "2. Filter by Group:": "2. التصفية حسب الفوج:",
    "3. Age Category *": "3. الفئة العمرية *",
    "3. Direct Phone Numbers, Email & Instagram": "3. أرقام الهاتف المباشرة، البريد الإلكتروني وإنستغرام",
    "3. Manage Footer Sections (Show / Hide & Customize Texts)": "3. إدارة أقسام الفوتر (إظهار / إخفاء وتخصيص النصوص)",
    "4. English Level (A0–C1) *": "4. مستوى اللغة الإنجليزية (A0–C1) *",
    "4. Opening Hours & Institute Poster Image": "4. أوقات العمل وصورة ملصق المعهد",
    "5. Requested Group & Schedule Time Slot *": "5. الفوج والموعد الدراسي المطلوب *",
    "About ELI": "حول معهد ELI",
    "About Page Intro Description": "الوصف التعريفي لصفحة حول المعهد",
    "About Page Kicker": "العنوان الفرعي العلوي لصفحة حول المعهد",
    "About Page Main Title": "العنوان الرئيسي لصفحة حول المعهد",
    "Account Password (Optional — default: eli123456)": "كلمة مرور الحساب (اختياري — الافتراضي: eli123456)",
    "Account Username (Optional — auto-generated if blank)": "اسم المستخدم للحساب (اختياري — يُنشأ تلقائياً إذا تُرك فارغاً)",
    "Add FAQ Question →": "إضافة سؤال شائع ←",
    "Add a teacher on the left to start chatting.": "أضف أستاذاً من القائمة الجانبية لبدء المحادثة.",
    "Add, edit, or remove the FAQ questions and answers displayed at the bottom of the Contact Us page.": "إضافة أو تعديل أو حذف الأسئلة الشائعة وإجاباتها المعروضة أسفل صفحة اتصل بنا.",
    "Address Line 1 (Building / Floor)": "سطر العنوان 1 (المبنى / الطابق)",
    "Address Line 2 (Street / Landmark)": "سطر العنوان 2 (الشارع / المعلم القريب)",
    "Address:": "العنوان:",
    "Admin Note / Custom Role": "ملاحظة الإدارة / الدور المخصص",
    "Admin · Email & Google Meet Delivery": "الإدارة · إعدادات البريد الإلكتروني وإرسال روابط Google Meet",
    "Age Category *": "الفئة العمرية *",
    "All Website": "كل الموقع",
    "Amount": "المبلغ",
    "Answer *": "الإجابة *",
    "Automatically play while visible": "تشغيل تلقائي عند ظهور الفيديو على الشاشة",
    "Available placeholders you can use in your text:": "المتغيرات المتاحة التي يمكنك استخدامها داخل النص:",
    "Cancel Edit": "إلغاء التعديل",
    "Categories Taught (Select 1, 2, or more)": "الفئات التي يدرّسها (اختر فئة أو أكثر)",
    "Chat with Students": "المحادثة مع الطلاب",
    "Choose video file": "اختر ملف الفيديو",
    "City & Country": "المدينة والدولة",
    "Current Automatic Session:": "الدورة الحالية التلقائية:",
    "Current Poster Image Active": "صورة الملصق الحالية مفعّلة",
    "Custom Hero Image Active": "صورة الواجهة المخصصة مفعّلة",
    "Custom Responsibilities / Note for this Teacher": "مهام مخصصة / ملاحظة لهذا الأستاذ",
    "Date of Birth": "تاريخ الميلاد",
    "Default Permissions for New Teachers:": "الصلاحيات الافتراضية للأساتذة الجدد:",
    "Delete FAQ": "حذف السؤال",
    "Delete Image": "حذف الصورة",
    "Delete Video": "حذف الفيديو",
    "Description *": "الوصف *",
    "Direct registration link:": "رابط التسجيل المباشر:",
    "Download": "تحميل",
    "ELI Institute Email is Connected!": "بريد معهد ELI متصل بنجاح!",
    "Edit Contact Us Channels, Address, Phones, Hours & Poster": "تعديل قنوات الاتصال، العنوان، الهواتف، أوقات العمل والملصق",
    "Email": "البريد الإلكتروني",
    "Email & Notification Settings": "إعدادات البريد الإلكتروني والإشعارات",
    "Email Address (Optional — auto-sends welcome email if entered)": "البريد الإلكتروني (اختياري — يرسل إيميل ترحيبي تلقائياً عند إدخاله)",
    "Email Address (Optional — auto-sends welcome email with login link if entered)": "البريد الإلكتروني (اختياري — يرسل إيميل ترحيبي مع رابط الدخول تلقائياً عند إدخاله)",
    "Email Body Text": "نص رسالة البريد الإلكتروني",
    "Email Subject": "عنوان رسالة البريد الإلكتروني (Subject)",
    "Enable Live SMTP Email Sending": "تفعيل الإرسال الحي لرسائل البريد الإلكتروني عبر SMTP",
    "Enable or disable instant top-of-screen pop-up notifications and native OS/browser alerts for Admin, Students, and Teachers. Individual students and teachers can also toggle their own notifications on or off anytime from their header bell or profile.": "تفعيل أو إيقاف الإشعارات الفورية المنبثقة أعلى الشاشة وتنبيهات المتصفح والهاتف للإدارة والطلاب والأساتذة.",
    "Event date (optional)": "تاريخ الفعالية (اختياري)",
    "Every teacher who registers on the website or is added manually appears in this organized table with their Categories, Groups, Telegram account, Student Hub QR page, Permissions, and Direct Admin Chat.": "كل أستاذ يسجل في الموقع أو يضاف يدوياً يظهر في هذا الجدول المنظم مع الفئات، الأفواج، حساب تيليجرام، صفحة رمز QR للطلاب، الصلاحيات، والمحادثة المباشرة مع الإدارة.",
    "Expands horizontally only (single line) so it always stays sleek and aligned inside the Header.": "يتمدد أفقياً فقط (في سطر واحد) ليبقى أنيقاً ومتناسقاً دائماً داخل الشريط العلوي.",
    "Facebook Page Link (URL)": "رابط صفحة فيسبوك (URL)",
    "Facebook Page Name / Handle": "اسم صفحة فيسبوك",
    "Filter Format:": "تصفية حسب النظام:",
    "Filter students and teachers seamlessly by Study Format, Age Category (Adults, Teens, Kids), Level (A0–C1), and numbered Groups (Group 01, Group 02...).": "تصفية الطلاب والأساتذة بسهولة حسب نظام الدراسة، الفئة العمرية، المستوى (A0–C1)، والأفواج المرقمة.",
    "Footer Brand Tagline": "الشعار اللفظي للمعهد في الفوتر",
    "Footer Copyright Line": "سطر حقوق النشر في الفوتر",
    "Footer Institute Short Bio": "نبذة مختصرة عن المعهد في الفوتر",
    "Gmail / SMTP Username (Email)": "حساب Gmail / اسم مستخدم SMTP (البريد الإلكتروني)",
    "Gmail App Password / SMTP Password": "كلمة مرور تطبيق Gmail (App Password) / كلمة مرور SMTP",
    "Google Maps Link (URL)": "رابط خرائط غوغل (URL)",
    "Google Meet Link for This Live Schedule": "رابط Google Meet لهذا الفوج المباشر",
    "Groups Taught (Select 1 or more Groups)": "الأفواج التي يدرّسها (اختر فوجاً أو أكثر)",
    "Hero Call-to-Action Button Text": "نص زر التسجيل في الواجهة العلوية",
    "Hero Eyebrow / Kicker": "العنوان الفرعي الصغير في الواجهة العلوية",
    "Hero Main Headline": "العنوان الرئيسي في الواجهة العلوية",
    "Hero Right-Side Image (Upload PNG/JPG/WEBP to replace default Big Ben photo)": "صورة الواجهة الرئيسية (ارفع PNG/JPG/WEBP لاستبدال الصورة الافتراضية)",
    "Hero Subtitle / Welcome Description": "الوصف الترحيبي في الواجهة العلوية",
    "Hero Welcome Description": "الوصف الترحيبي للواجهة الرئيسية",
    "Homepage Media": "وسائط وفيديو الصفحة الرئيسية",
    "Hours Subtitle Note": "ملاحظة إضافية تحت أوقات العمل",
    "If you select a video file above, it takes priority over the URL. Otherwise paste any YouTube or Vimeo link here.": "إذا اخترت ملف فيديو من جهازك أعلاه فستكون له الأولوية، أو يمكنك لصق أي رابط يوتيوب أو Vimeo هنا.",
    "Image / Poster (PNG, JPG, WEBP, GIF)": "صورة / ملصق الفعالية (PNG, JPG, WEBP, GIF)",
    "Instagram / external link (optional)": "رابط إنستغرام / رابط خارجي (اختياري)",
    "Instagram Handle": "اسم حساب إنستغرام (@handle)",
    "Instagram Profile Link (URL)": "رابط حساب إنستغرام (URL)",
    "Instant website chat + 1-click Telegram connection": "محادثة فورية عبر الموقع + ربط مباشر بضغطة واحدة مع تيليجرام",
    "Level & Course": "المستوى والدورة",
    "Level (A0–C1) *": "المستوى (A0–C1) *",
    "Login Credentials & Password Reset": "بيانات تسجيل الدخول وإعادة تعيين كلمة المرور",
    "Main Hero Title": "العنوان الرئيسي للواجهة",
    "Manage Contact Us Page & Visitor Inquiries": "إدارة صفحة اتصل بنا ورسائل الزوار",
    "Manage Homepage Hero, About Us & Footer Offers": "إدارة واجهة الرئيسية، صفحة من نحن وعروض الفوتر",
    "Manage Meet Links": "إدارة روابط Google Meet",
    "Manage Push Notifications, Chat & Email Alerts": "إدارة الإشعارات الفورية ورسائل المحادثة وتنبيهات البريد",
    "Manage Teachers, Groups, Telegram & Permissions": "إدارة الأساتذة، الأفواج، تيليجرام والصلاحيات",
    "Map Card Status Pill": "شارة الحالة على بطاقة الخريطة",
    "Map Card Title": "عنوان بطاقة الخريطة",
    "Master Live Push Notifications Control (Website, Mobile & Desktop)": "التحكم الرئيسي في الإشعارات الفورية الحية (للموقع والهاتف والكمبيوتر)",
    "Media position": "موضع الوسائط",
    "Media width": "عرض الوسائط",
    "Message / Question": "الرسالة / الاستفسار",
    "Messages submitted by students and parents through the \"Send Us a Quick Inquiry\" form on the Contact Us page.": "الرسائل المرسلة من الطلاب وأولياء الأمور عبر استمارة الاستفسار السريع في صفحة اتصل بنا.",
    "Method": "طريقة الدفع",
    "Move to Another Group": "نقل إلى فوج آخر",
    "Name": "الاسم",
    "New Password (optional)": "كلمة مرور جديدة (اختياري)",
    "No Telegram set": "لم يتم تحديد تيليجرام",
    "No announcements yet. Create your first one above.": "لا توجد إعلانات بعد. أنشئ أول إعلان من النموذج أعلاه.",
    "No emails triggered yet.": "لم يتم إرسال أي رسائل بريد إلكتروني بعد.",
    "No inquiries submitted yet. When someone sends a message on the Contact Us page, it will appear right here and trigger a notification bell alert.": "لا توجد استفسارات مرسلة بعد. عندما يرسل زائر رسالة في صفحة اتصل بنا ستظهر هنا فوراً.",
    "No messages yet. Send the first message below!": "لا توجد رسائل بعد. أرسل أول رسالة من الأسفل!",
    "No student reviews yet.": "لا توجد تقييمات طلاب بعد.",
    "No video is currently published.": "لا يوجد فيديو منشور حالياً.",
    "Not Paid / Pending (Course Locked)": "غير مدفوع / قيد الانتظار (الدورة مغلقة)",
    "Not Paid / Rejected (Course Locked)": "غير مدفوع / مرفوض (الدورة مغلقة)",
    "Notes / Additional Information": "ملاحظات / معلومات إضافية",
    "OR USE A VIDEO LINK": "أو استخدم رابط فيديو",
    "Offer Box Badge": "شارة صندوق العرض",
    "Offer Box Headline": "عنوان صندوق العرض",
    "Offer Box Subtitle": "الوصف الفرعي لصندوق العرض",
    "Open Teacher Portal (/teacher) ↗": "فتح بوابة الأستاذ (/teacher) ↗",
    "Open Teachers Table in Main Dashboard →": "فتح جدول الأساتذة في لوحة التحكم الرئيسية ←",
    "Or Paste a YouTube / Vimeo / Video Link (optional)": "أو الصق رابط يوتيوب / Vimeo / رابط فيديو (اختياري)",
    "Paid (Course Unlocked)": "مدفوع (الدورة مفتوحة)",
    "Password (default: eli123456)": "كلمة المرور (الافتراضي: eli123456)",
    "Payment Method": "طريقة الدفع",
    "Payment Status & Course Access": "حالة الدفع وصلاحية الدخول للدورة",
    "Phone": "الهاتف",
    "Poster Attached": "ملصق مرفق",
    "Poster Card Header Label": "عنوان بطاقة الملصق",
    "Preview": "معاينة",
    "Preview About Us Page ↗": "معاينة صفحة من نحن ↗",
    "Preview Homepage ↗": "معاينة الصفحة الرئيسية ↗",
    "Preview Public Contact Us Page ↗": "معاينة صفحة اتصل بنا ↗",
    "Primary Phone Number": "رقم الهاتف الأساسي",
    "Program & Format": "البرنامج ونظام الدراسة",
    "Public Contact Email": "البريد الإلكتروني العام للتواصل",
    "Question *": "السؤال *",
    "Recipient Email": "البريد الإلكتروني للمستلم",
    "Reset / Change Password (optional)": "إعادة تعيين / تغيير كلمة المرور (اختياري)",
    "Restore Default Photo": "استعادة الصورة الافتراضية",
    "Restore Default Poster": "استعادة الملصق الافتراضي",
    "SMTP / Gmail Configuration": "إعدادات خادم البريد SMTP / Gmail",
    "SMTP Port": "منفذ SMTP (Port)",
    "SMTP Server Host": "خادم SMTP (Host)",
    "Save & Add Teacher to Table ✓": "حفظ وإضافة الأستاذ إلى الجدول ✓",
    "Save & Add to Waiting List ✓": "حفظ وإضافة إلى قائمة الانتظار ✓",
    "Save & Send Test Email ✉️": "حفظ وإرسال إيميل تجريبي ✉️",
    "Save All Changes ✓": "حفظ جميع التغييرات ✓",
    "Save All Contact Us Details ✓": "حفظ جميع تفاصيل صفحة اتصل بنا ✓",
    "Save All Page Texts & Settings ✓": "حفظ جميع نصوص وإعدادات الصفحات ✓",
    "Save Email Settings ✓": "حفظ إعدادات البريد الإلكتروني ✓",
    "Save FAQ ✓": "حفظ السؤال الشائع ✓",
    "Save Portal Settings ✓": "حفظ إعدادات البوابة ✓",
    "Save Push Notification Settings ✓": "حفظ إعدادات الإشعارات الفورية ✓",
    "Save Push Settings ✓": "حفظ إعدادات الإشعارات ✓",
    "Save Teacher Details & Permissions ✓": "حفظ بيانات وصلاحيات الأستاذ ✓",
    "Save Template ✓": "حفظ القالب ✓",
    "Save as Draft": "حفظ كمسودة",
    "Saving a Google Meet link here automatically unlocks it on the student's Course Details page and sends it to their Chat Box and Email.": "حفظ رابط Google Meet هنا يفتحه تلقائياً في صفحة تفاصيل دورة الطالب ويرسله إلى صندوق المحادثة وبريده الإلكتروني.",
    "Secondary Phone Number (leave blank to hide)": "رقم الهاتف الثانوي (اتركه فارغاً لإخفائه)",
    "Send Seat-Available Email / Delete": "إرسال إيميل توفر مقعد / حذف",
    "Send to Student Chat & Email ➤": "إرسال إلى محادثة الطالب وبريده الإلكتروني ➤",
    "Sender Display Name": "اسم المرسل الظاهر",
    "Sender Name": "اسم المرسل",
    "Set as Current Active Session ★": "تعيين كدورة حالية نشطة ★",
    "Short description (optional)": "وصف قصير (اختياري)",
    "Show or hide the compact Teacher icon under Profile/Admin in the Header, register teachers with multiple Categories & Groups, open their Telegram or Student Hub QR page, and chat directly with any teacher.": "إظهار أو إخفاء زر الأستاذ تحت حسابي/الإدارة في الشريط العلوي، تسجيل الأساتذة في عدة فئات وأفواج، فتح حساب تيليجرام أو صفحة QR الخاصة بهم، والمحادثة المباشرة مع أي أستاذ.",
    "Skills Section Description": "وصف قسم المهارات الأربع",
    "Skills Section Heading": "عنوان قسم المهارات الأربع",
    "Staff Dashboard": "لوحة تحكم الإدارة",
    "Student Chat Box Message": "رسالة صندوق محادثة الطالب",
    "Student Details & Course Access": "بيانات الطالب وصلاحية الوصول للدورة",
    "Student Messaging": "مراسلة الطلاب",
    "Student Telegram Group Link": "رابط مجموعة تيليجرام للطلاب",
    "Student Telegram Group Link (Optional)": "رابط مجموعة تيليجرام للطلاب (اختياري)",
    "Students": "الطلاب",
    "Subject": "الموضوع (Subject)",
    "Supported formats: MP4, WEBM, OGG, MOV, M4V. High-capacity video upload enabled (supports long multi-minute HD videos of any size).": "الصيغ المدعومة: MP4, WEBM, OGG, MOV, M4V. رفع الفيديوهات عالية السعة مفعّل (يدعم الفيديوهات الطويلة عالية الدقة بأي حجم).",
    "Supports all YouTube links (watch, share youtu.be, Shorts, Live), Vimeo links, or uploaded video files.": "يدعم جميع روابط يوتيوب (العادية، المختصرة youtu.be، Shorts، البث المباشر)، وروابط Vimeo، أو ملفات الفيديو المرفوعة.",
    "Teacher Full Name *": "الاسم الكامل للأستاذ *",
    "Teachers": "الأساتذة",
    "Telegram Handle / Link": "معرّف أو رابط تيليجرام",
    "Telegram Username / Link": "اسم مستخدم أو رابط تيليجرام",
    "Test Recipient Email (optional)": "بريد إلكتروني تجريبي للاستلام (اختياري)",
    "Title *": "العنوان *",
    "Top Badge Text": "نص الشارة العلوية",
    "Upload & Publish Video": "رفع ونشر الفيديو",
    "Upload Event Video File from Computer (MP4, WebM, MOV — Any Size)": "رفع ملف فيديو للفعالية من جهازك (MP4, WebM, MOV — بأي حجم)",
    "Upload New Contact Page Poster Image (PNG, JPG, WEBP — optional)": "رفع صورة ملصق جديدة لصفحة اتصل بنا (PNG, JPG, WEBP — اختياري)",
    "Upload a poster image, or delete the current image below.": "ارفع صورة ملصق، أو احذف الصورة الحالية أدناه.",
    "Upload a video from your computer or publish a YouTube, Vimeo, or direct video link.": "ارفع فيديو من جهازك أو انشر رابط يوتيوب أو Vimeo أو رابط فيديو مباشر.",
    "Upload from your computer": "رفع فيديو من جهاز الكمبيوتر",
    "Username *": "اسم المستخدم *",
    "Video Attached": "فيديو مرفق",
    "View Groups": "عرض الأفواج",
    "View Online Courses": "عرض الدورات الأونلاين",
    "View Placement Tests": "عرض نتائج تحديد المستوى",
    "View Student Events Page ↗": "عرض صفحة الفعاليات للطلاب ↗",
    "View Students": "عرض الطلاب",
    "WhatsApp Number (optional)": "رقم واتساب (اختياري)",
    "When enabled, uploaded or direct video files play muted when most of the video is visible and pause when the visitor scrolls away. Visitors can still use the video controls.": "عند التفعيل، يعمل الفيديو المرفوع تلقائياً بدون صوت عند ظهوره على الشاشة ويتوقف عند التمرير بعيداً عنه.",
    "Working Days Label": "أيام العمل",
    "You can upload an image poster, upload a video file directly from your device (MP4/WebM/MOV of any size), or paste a YouTube or Vimeo link.": "يمكنك رفع صورة ملصق، أو رفع ملف فيديو مباشرة من جهازك (MP4/WebM/MOV بأي حجم)، أو لصق رابط يوتيوب أو Vimeo.",
    "YouTube / Vimeo / Video URL": "رابط فيديو يوتيوب / Vimeo / رابط مباشر",
    "⏳ Not Paid / Pending (Keep Locked)": "⏳ غير مدفوع / قيد الانتظار (إبقاء الدورة مغلقة)",
    "⏳ Pending": "⏳ قيد الانتظار",
    "⏳ Pending Request": "⏳ طلب قيد الانتظار",
    "⏳ Unpaid / Pending": "⏳ غير مدفوع / قيد الانتظار",
    "▲ Hide Teachers Table": "▲ إخفاء جدول الأساتذة",
    "● New": "● جديد",
    "● UNREAD": "● غير مقروء",
    "⚙️ Permissions & Portal Settings →": "⚙️ الصلاحيات وإعدادات بوابة الأستاذ ←",
    "✉️ Send Email": "✉️ إرسال بريد إلكتروني",
    "✉️ Send Seat Available Email": "✉️ إرسال إيميل توفر مقعد شاغر",
    "✏️ Custom Button Text / Label in Header (e.g. Teacher, Log In as Teacher, Instructor Log In...)": "✏️ نص زر الأستاذ في الشريط العلوي (مثل: Teacher, Log In as Teacher...)",
    "✏️ Edit / Load": "✏️ تعديل / فتح",
    "✏️ Edit / Permissions": "✏️ تعديل / الصلاحيات",
    "✏️ FULL PAGE DETAILS EDITOR": "✏️ محرر تفاصيل الصفحة الكامل",
    "✏️ Questions": "✏️ الأسئلة",
    "✓ A video is currently published on the homepage.": "✓ يوجد فيديو منشور حالياً في الصفحة الرئيسية.",
    "✓ Contacted": "✓ تم التواصل",
    "✓ Image attached": "✓ صورة مرفقة",
    "✓ Paid (Unlock Course Immediately)": "✓ مدفوع (فتح الدورة فوراً)",
    "✓ Saved / Issued": "✓ محفوظة / صادرة",
    "✓ Video attached": "✓ فيديو مرفق",
    "✕ Clear": "✕ مسح",
    "✕ Close": "✕ إغلاق",
    "✕ Failed": "✕ فشل",
    "✦ ELI INSTITUTE BISKRA": "✦ معهد إيلي بسكرة (ELI INSTITUTE)",
    "✨ Allow teachers to self-register on /teacher (Uncheck if only Admin adds teachers)": "✨ السماح للأساتذة بالتسجيل الذاتي عبر /teacher (أزل التحديد إذا كانت الإدارة فقط تضيف الأساتذة)",
    "❓ FAQ ACCORDION MANAGER": "❓ إدارة الأسئلة الشائعة (FAQ)",
    "➕ Add Session": "➕ إضافة دورة (Session)",
    "➕ Add Teacher Manually": "➕ إضافة أستاذ يدوياً",
    "➕ Add a New Teacher to the Teachers Table": "➕ إضافة أستاذ جديد إلى جدول الأساتذة",
    "➕ Add a Student to the Waiting List Manually": "➕ إضافة طالب يدوياً إلى قائمة الانتظار",
    "➕ Add to Waiting List Manually": "➕ إضافة لقائمة الانتظار يدوياً",
    "➕ Create Teacher Account ✓": "➕ إنشاء حساب الأستاذ ✓",
    "＋ Add a New FAQ Question & Answer": "＋ إضافة سؤال شائع وإجابته",
    "🌍 Enable Website Push Notifications (Master Switch)": "🌍 تفعيل الإشعارات الفورية في الموقع (المفتاح الرئيسي)",
    "🌐 Student Hub & QR Page ↗": "🌐 صفحة بوابة الطالب ورمز QR ↗",
    "🎁 Show 'Get Your Special ELI Course Offer' Box in Footer (Uncheck to Hide)": "🎁 إظهار صندوق (احصل على عرضك الخاص من معهد ELI) في الفوتر (أزل التحديد لإخفائه)",
    "🎓 Certificate": "🎓 شهادة",
    "🎓 Open in Certificate Maker →": "🎓 فتح في استوديو الشهادات ←",
    "🎥 Live Online": "🎥 بث مباشر أونلاين",
    "🎥 Live Online (Google Meet)": "🎥 بث مباشر (Google Meet)",
    "🎥 Live Online (via Google Meet)": "🎥 بث مباشر (عبر Google Meet)",
    "🎬 Homepage": "🎬 الرئيسية",
    "🏛️ Admin · Website Pages & Texts Manager": "🏛️ الإدارة · مدير صفحات ونصوص الموقع",
    "🏛️ Show Multi-Column Navigation Links & Brand Bio in Footer (Uncheck to Hide)": "🏛️ إظهار أعمدة الروابط والنبذة التعريفية في الفوتر (أزل التحديد لإخفائها)",
    "🏫 In-Class (At ELI Biskra)": "🏫 حضوري (في مقر معهد ELI بسكرة)",
    "🏫 In-Class (Biskra Campus)": "🏫 حضوري (مقر بسكرة)",
    "👁️ Footer Sections Visibility (Show / Hide)": "👁️ التحكم في إظهار / إخفاء أقسام الفوتر",
    "👤 VIP 1-to-1 (Individual)": "👤 فردي خاص VIP (1-to-1)",
    "👨‍🏫 Admin · Teachers Table, Telegram & Direct Chat Manager": "👨‍🏫 الإدارة · إدارة جدول الأساتذة وتيليجرام والمحادثة المباشرة",
    "👨‍🏫 INSTRUCTORS & TELEGRAM DIRECTORY": "👨‍🏫 دليل الأساتذة وحسابات تيليجرام",
    "👨‍🏫 Open Teacher →": "👨‍🏫 فتح ملف الأستاذ ←",
    "👨‍🏫 Teacher Notifications (Admin Messages & Group Updates)": "👨‍🏫 إشعارات الأساتذة (رسائل الإدارة وتحديثات الأفواج)",
    "👩‍🎓 RECEPTION DESK · DIRECT ENROLLMENT": "👩‍🎓 مكتب الاستقبال · التسجيل المباشر",
    "👩‍🎓 Student Notifications (Course Unlocks, Meet Links, Chats)": "👩‍🎓 إشعارات الطلاب (فتح الدورات، روابط Meet، والمحادثات)",
    "💬 Direct Chat with Teachers": "💬 محادثة مباشرة مع الأساتذة",
    "💬 Send In-App Chat Message": "💬 إرسال رسالة في محادثة الموقع",
    "💳 Chargily Pay (Edahabia & Visa) →": "💳 الدفع الإلكتروني Chargily (الذهبية و Visa) ←",
    "💳 Payment:": "💳 الدفع:",
    "💻 Online Course (Self-Paced Videos)": "💻 دورة أونلاين (فيديوهات مسجلة)",
    "💻 Self-Paced Online": "💻 أونلاين ذاتي السرعة",
    "📄 Download PDF (Print-Ready)": "📄 تحميل PDF (جاهز للطباعة)",
    "📍 Admin · Complete Contact Us Page & Inquiries Manager": "📍 الإدارة · مدير صفحة اتصل بنا واستفسارات الزوار",
    "📍 Show Social Media & Google Maps Icons in Footer (Uncheck to Hide)": "📍 إظهار أيقونات التواصل الاجتماعي وخرائط غوغل في الفوتر (أزل التحديد لإخفائها)",
    "📣 News & Events": "📣 الأخبار والفعاليات",
    "📥 Download Certificates Registry (Excel CSV)": "📥 تحميل سجل الشهادات (Excel CSV)",
    "📥 Download Displayed Students Table (Excel CSV)": "📥 تحميل جدول الطلاب المعروض (Excel CSV)",
    "📥 Download Teachers Table (Excel CSV)": "📥 تحميل جدول الأساتذة (Excel CSV)",
    "📩 VISITOR MESSAGES INBOX": "📩 صندوق رسائل واستفسارات الزوار",
    "📲 Live Phone & PC Push Alerts:": "📲 التنبيهات الفورية على الهاتف والكمبيوتر:",
    "📲 PHONE & COMPUTER TOP-BANNER PUSH NOTIFICATIONS": "📲 الإشعارات العلوية المنبثقة للهاتف والكمبيوتر",
    "🔊 Play Soft Chime Sound When Notification Arrives": "🔊 تشغيل نغمة تنبيه لطيفة عند وصول إشعار جديد",
    "🔊 Sound": "🔊 الصوت",
    "🔔 Admin · Live Phone/Desktop Push Notifications & Automated Emails": "🔔 الإدارة · الإشعارات الفورية للهاتف/الكمبيوتر والرسائل التلقائية",
    "🔔 Send Test Push Notification Now": "🔔 إرسال إشعار فوري تجريبي الآن",
    "🔔 Test Alert": "🔔 تجربة الإشعار",
    "🖨️ Print (A4)": "🖨️ طباعة (A4)",
    "🖼️ Download PNG": "🖼️ تحميل صورة PNG",
    "🗂️ All In-Class Sessions": "🗂️ جميع دورات الحضوري (Sessions)",
    "🗑 Delete Current Video": "🗑 حذف الفيديو الحالي",
    "🗓️ In-Class Session Filter (Auto-Assigned by Registration Date — Every 2 Months):": "🗓️ تصفية دورات الحضوري (تُعيّن تلقائياً حسب تاريخ التسجيل — كل شهرين):",
    "🛡️ Admin Notifications (Registrations, Payments, Chats)": "🛡️ إشعارات الإدارة (التسجيلات، المدفوعات، والمحادثات)",
    "Account Security": "أمان الحساب",
    "Admin Login": "تسجيل دخول الإدارة",
    "Confirm New Password": "تأكيد كلمة المرور الجديدة",
    "Confirm Password": "تأكيد كلمة المرور",
    "Create Admin Account": "إنشاء حساب الإدارة",
    "Create a strong password for the admin dashboard.": "أنشئ كلمة مرور قوية للوحة تحكم الإدارة.",
    "Current Password": "كلمة المرور الحالية",
    "Initial Setup": "الإعداد الأولي",
    "New Password": "كلمة المرور الجديدة",
    "Password": "كلمة المرور",
    "Set Admin Password": "تعيين كلمة مرور الإدارة",
    "Sign In": "تسجيل الدخول",
    "Sign in to review student placement test results.": "سجّل الدخول لمراجعة نتائج اختبارات تحديد المستوى والطلاب.",
    "Staff Area": "منطقة الإدارة",
    "Verify your current password before changing it.": "تحقق من كلمة المرور الحالية قبل تغييرها.",
    "← Back to Admin Dashboard (Results)": "→ العودة إلى لوحة تحكم الإدارة",
    "← Back to Dashboard": "→ العودة إلى لوحة التحكم",
    "Speak naturally in English for up to five minutes. Your answer will appear below as text.": "تحدث باللغة الإنجليزية بشكل طبيعي لمدة تصل إلى 5 دقائق. ستظهر إجابتك أدناه كنص مكتوب.",
    "Start speaking": "ابدأ التحدث",
    "■ Stop recording": "■ إيقاف التسجيل",
    "Student:": "الطالب:",
    "The listening recording for this question has not been uploaded yet. Please notify the institute.": "لم يتم رفع التسجيل الصوتي لهذا السؤال بعد. يرجى إبلاغ إدارة المعهد.",
    "Use Microsoft Edge or Google Chrome and allow microphone access.": "استخدم متصفح Google Chrome أو Microsoft Edge واسمح بالوصول إلى الميكروفون.",
    "You may listen to this recording twice.": "يمكنك الاستماع إلى هذا التسجيل الصوتي مرتين.",
    "Your answer": "إجابتك",
    "Your browser does not support audio playback.": "متصفحك لا يدعم تشغيل الملفات الصوتية.",
    "Your browser does not support video playback.": "متصفحك لا يدعم تشغيل الفيديو.",
    "Your spoken words will appear here…": "ستظهر كلماتك المنطوقة هنا...",
    "· Choose an answer for each question. Unanswered questions count as incorrect.": "· اختر إجابة لكل سؤال. الأسئلة غير المجاب عنها تُحتسب غير صحيحة.",
    "10–14 Years": "10–14 سنة",
    "15+ Years": "15+ سنة",
    "5–9 Years": "5–9 سنوات",
    "Adults Placement Test": "اختبار تحديد المستوى للكبار (Adults)",
    "Teens Placement Test": "اختبار تحديد المستوى للمراهقين (Teens)",
    "Kids Placement Test": "اختبار تحديد المستوى للأطفال (Kids)",
    "High School, University & Adults · Levels A0–C1": "الثانوي والجامعيون والكبار · المستويات A0–C1",
    "Middle School · Levels A0–C1": "المتوسط · المستويات A0–C1",
    "Young Learners · Levels A0–C1": "الصغار والأطفال · المستويات A0–C1",
    "Practical communication, academic & workplace English, listening & speaking.": "التواصل العملي، الإنجليزية الأكاديمية والمهنية، الاستماع والمحادثة.",
    "School & real-life English grammar, reading comprehension, audio & speaking.": "قواعد الإنجليزية المدرسية واليومية، فهم المقروء، الاستماع والمحادثة.",
    "Engaging picture-friendly vocabulary, short stories, listening & speaking.": "مفردات تفاعلية مصورة، قصص قصيرة، استماع ومحادثة ممتعة.",
    "YOUR ENGLISH JOURNEY STARTS HERE": "رحلتك في تعلم الإنجليزية تبدأ من هنا",
    "Start My Placement Test": "ابدأ اختبار تحديد المستوى",
    "Take the placement test to receive a preliminary recommendation based on your selected age group and answers. Your result guides you to the right ELI starting level.": "اجتز اختبار تحديد المستوى للحصول على توصية دقيقة بناءً على فئتك العمرية وإجاباتك لإرشادك إلى مستوى البداية الصحيح في معهد ELI.",
    "Find your starting point": "اكتشف نقطة البداية المناسبة لك",
    "Get Directions (Elibiskra)": "الحصول على الاتجاهات (Elibiskra)",
    "Open Elibiskra on Google Maps ↗": "فتح موقع المعهد على خرائط غوغل ↗",
    "📍 Open Elibiskra in Google Maps ↗": "📍 فتح موقع المعهد في خرائط غوغل ↗",
    "Tell us who is learning and what you are looking for. Your message is sent directly to ELI Administration in the Dashboard.": "أخبرنا من يرغب في الدراسة وما الذي تبحث عنه. تُرسل رسالتك مباشرة إلى إدارة معهد ELI.",
    "ELI Institute · Search": "معهد ELI · البحث في الموقع",
    "No matching course categories found.": "لم يتم العثور على فئات دورات مطابقة.",
    "No matching online courses found.": "لم يتم العثور على دورات أونلاين مطابقة.",
    "No matching class schedules found.": "لم يتم العثور على مواعيد أفواج مطابقة.",
    "Open Course →": "فتح الدورة ←",
    "Register →": "سجّل الآن ←",
    "Register and Start →": "سجّل وابدأ الآن ←",
    "Self-Paced Online Course": "دورة أونلاين مسجلة (ذاتية السرعة)",
    "Live Interactive Online Class": "حصة بث مباشر تفاعلية أونلاين",
    "In-Class at ELI Biskra": "دراسة حضورية في معهد ELI بسكرة",
    "👨‍🏫 ELI INSTITUTE · TEACHER WORKSPACE & PROFILE": "👨‍🏫 معهد ELI · مساحة عمل الأستاذ والملف الشخصي",
    "👨‍🏫 ELI INSTITUTE BISKRA · OFFICIAL INSTRUCTOR SPACE": "👨‍🏫 معهد ELI بسكرة · البوابة الرسمية للأستاذ",
    "🌐 View My Public Student Page ↗": "🌐 عرض صفحتي العامة للطلاب ↗",
    "👤 Edit My Profile & Telegram ↓": "👤 تعديل ملفي الشخصي وتيليجرام ↓",
    "📋 Copy My Page Link": "📋 نسخ رابط صفحتي",
    "✈️ My Telegram ↗": "✈️ حسابي على تيليجرام ↗",
    "✈️ Join Class on Telegram ↗": "✈️ انضم لمجموعة القسم على تيليجرام ↗",
    "✈️ TELEGRAM CLASS GROUP & QR CODE": "✈️ مجموعة القسم على تيليجرام ورمز QR",
    "Scan the QR code below with your phone camera or Telegram app, or click the button to join your class Telegram channel.": "امسح رمز QR أدناه بكاميرا هاتفك أو تطبيق تيليجرام، أو اضغط على الزر للانضمام إلى قناة قسمك على تيليجرام.",
    "Your instructor will post the Telegram Group QR code here soon.": "سيقوم أستاذك بنشر رمز QR لمجموعة تيليجرام هنا قريباً.",
    "📣 INSTRUCTOR ANNOUNCEMENTS & UPDATES": "📣 إعلانات وتحديثات الأستاذ",
    "Class Noticeboard": "لوحة إعلانات القسم",
    "No announcements posted yet. Check back for homework, exam dates, and class notes.": "لا توجد إعلانات منشورة بعد. تابع هذه اللوحة لمعرفة الواجبات ومواعيد الامتحانات وملاحظات الدرس.",
    "🔗 STUDY RESOURCES & LINKS": "🔗 روابط ومصادر دراسية مفيدة",
    "Helpful Course Links": "روابط مهمة للدورة",
    "No external links shared yet.": "لم تتم مشاركة روابط خارجية بعد.",
    "👤 MY TEACHER PROFILE SETTINGS": "👤 إعدادات ملفي الشخصي كأستاذ",
    "Edit My Profile, Telegram & Class Announcements": "تعديل ملفي الشخصي، حساب تيليجرام وإعلانات القسم",
    "Update your personal details, categories, groups, Telegram links, QR code image, announcements, and study resources below.": "قم بتحديث بياناتك الشخصية، الفئات، الأفواج، روابط تيليجرام، صورة رمز QR، الإعلانات والمصادر الدراسية أدناه.",
    "Profile Photo / Avatar (optional)": "الصورة الشخصية للأستاذ (اختياري)",
    "📱 Telegram QR Code Image (optional)": "📱 صورة رمز QR لتيليجرام (اختياري)",
    "✓ QR Code Image Attached": "✓ صورة رمز QR مرفقة",
    "Remove QR": "حذف رمز QR",
    "Categories You Teach (Select one, two, or more)": "الفئات التي تدرّسها (اختر فئة أو أكثر)",
    "Groups You Teach (Select one or more Groups)": "الأفواج التي تدرّسها (اختر فوجاً أو أكثر)",
    "Levels You Teach": "المستويات التي تدرّسها",
    "Short Teacher Bio / Welcome Message for Your Students": "نبذة قصيرة عن الأستاذ / رسالة ترحيبية لطلابك",
    "📣 Class Announcement / Homework / Exam Notice for Students": "📣 إعلان القسم / الواجبات / تنبيهات الامتحانات للطلاب",
    "🔗 Helpful Links & Resources for Students (One link or title + URL per line)": "🔗 روابط ومصادر مفيدة للطلاب (رابط واحد في كل سطر)",
    "🔔 Receive Live Phone & Computer Push Notifications (Messages from Admin, Group & Student Updates)": "🔔 استلام إشعارات فورية على الهاتف والكمبيوتر (رسائل الإدارة وتحديثات الأفواج والطلاب)",
    "💾 Save My Profile Settings ✓": "💾 حفظ إعدادات ملفي الشخصي ✓",
    "Coordinate schedules, rooms, or group updates with Admin": "تنسيق المواعيد والقاعات وتحديثات الأفواج مع الإدارة",
    "No messages yet. Send a message to ELI Administration below!": "لا توجد رسائل بعد. أرسل رسالة لإدارة معهد ELI أدناه!"
});

  Object.assign(AR_DICT, {
    "Beyond Imagination": "تعلّم · تطوّر · انتمِ",
    "Certificate Maker & Studio": "استوديو تصميم وإصدار الشهادات",
    "Design, print & email student certificates": "تصميم وطباعة وإرسال شهادات الطلاب بالإيميل",
    "Manage Teachers & Table": "إدارة الأساتذة وجدول الأساتذة",
    "Organized teachers table, groups & button": "جدول الأساتذة المنظم والأفواج وزر الدخول",
    "Chargily Pay (Edahabia & Visa)": "الدفع الإلكتروني Chargily (الذهبية وفيزا)",
    "Online payment gateway & API keys": "بوابة الدفع الإلكتروني ومفاتيح الربط والأسعار",
    "Teacher Workspace": "مساحة عمل الأستاذ",
    "Groups, students & live links": "الأفواج، الطلاب وروابط البث المباشر",
    "Log Out of Teacher Portal": "تسجيل الخروج من بوابة الأستاذ",
    "All students, groups & waiting list": "جميع الطلاب والأفواج وقائمة الانتظار",
    "Publish announcements & videos": "نشر الإعلانات والفعاليات والفيديوهات",
    "View public programs & levels": "عرض البرامج والمستويات المتاحة",
    "🔔 Live Notifications": "🔔 الإشعارات المباشرة",
    "Alerts ON": "التنبيهات مفعّلة",
    "Alerts OFF": "التنبيهات متوقفة",
    "📲 Enable Phone / Desktop Top Alerts": "📲 تفعيل إشعارات الهاتف والكمبيوتر العلوية",
    "Checking for updates...": "جاري التحقق من التحديثات...",
    "No new notifications.": "لا توجد إشعارات جديدة.",
    "ELI Institute Notification": "إشعار من معهد إيلي (ELI)",
    "You have a new update.": "لديك تحديث جديد.",
    "ELI STUDENT DASHBOARD": "لوحة تحكم الطالب · معهد ELI",
    "Your learning space at ELI. Keep track of your profile, courses, Google Meet live links, and direct messages with ELI Administration.": "مساحتك التعليمية في معهد إيلي. تابع ملفك الشخصي، دوراتك، روابط البث المباشر عبر Google Meet، والرسائل المباشرة مع الإدارة.",
    "CLASS REGISTRATIONS": "تسجيلات الأقسام والأفواج",
    "ONLINE COURSES": "الدورات الأونلاين",
    "TEST RESULTS": "نتائج تحديد المستوى",
    "Personal Information": "المعلومات الشخصية",
    "Edit Profile & Email": "تعديل الملف الشخصي والإيميل",
    "Full name": "الاسم الكامل",
    "Username": "اسم المستخدم",
    "Notification Email": "البريد الإلكتروني للإشعارات",
    "Not added yet — click Edit Profile to add": "لم تتم إضافته بعد — اضغط تعديل الملف لإضافته",
    "Not added yet": "غير مضاف بعد",
    "Phone number": "رقم الهاتف",
    "Date of birth": "تاريخ الميلاد",
    "Address": "العنوان",
    "My Live & Scheduled Courses": "دوراتي المباشرة والمجدولة (الحضورية والمباشرة)",
    "View courses →": "عرض الدورات ←",
    "💬 Open Course Details & Admin Chat →": "💬 فتح تفاصيل الدورة ومحادثة الإدارة ←",
    "💳 Pay Online Now (Edahabia / Visa) →": "💳 ادفع أونلاين الآن (البطاقة الذهبية / Visa) ←",
    "🎥 Join Google Meet Live Class ↗": "🎥 انضم لحصة البث المباشر عبر Google Meet ↗",
    "🎥 Join Live Class on Google Meet ↗": "🎥 انضم للحصة المباشرة على Google Meet ↗",
    "You do not have any class registrations yet.": "ليس لديك أي تسجيلات في الأفواج الدراسية حتى الآن.",
    "Find a Class": "ابحث عن فوج دراسي",
    "My Self-Paced Online Courses": "دوراتي الأونلاين المسجلة (ذاتية السرعة)",
    "Explore courses →": "استكشف الدورات ←",
    "Open Course Videos →": "فتح فيديوهات الدورة ←",
    "Course locked until payment is confirmed": "الدورة مغلقة حتى يتم تأكيد الدفع",
    "Course Details": "تفاصيل الدورة",
    "You have not registered for an online course yet.": "لم تقم بالتسجيل في أي دورة أونلاين بعد.",
    "Explore Online Courses": "استكشف الدورات الأونلاين",
    "My Placement Test Results": "نتائج اختبارات تحديد المستوى الخاصة بي",
    "Take a test →": "اجتز اختباراً ←",
    "You have not completed a placement test yet.": "لم تكمل أي اختبار لتحديد المستوى بعد.",
    "Start Placement Test": "ابدأ اختبار تحديد المستوى",
    "🔓 Paid · Unlocked": "🔓 مدفوع · مفتوح",
    "🔒 Awaiting Payment": "🔒 بانتظار الدفع",
    "🔓 Paid · Course Unlocked": "🔓 مدفوع · الدورة مفتوحة",
    "🔒 Not Paid · Course Locked": "🔒 غير مدفوع · الدورة مغلقة",
    "← Back to My Student Account": "→ العودة إلى حسابي كطالب",
    "← Return to Student Account": "→ العودة إلى حساب الطالب",
    "🎥 LIVE GOOGLE MEET CLASSROOM": "🎥 قاعة البث المباشر عبر GOOGLE MEET",
    "🏫 IN-CLASS SCHEDULE DETAILS": "🏫 تفاصيل الفوج الحضوري في المعهد",
    "🔓 Google Meet Link Ready!": "🔓 رابط Google Meet جاهز الآن!",
    "✓ Payment Confirmed · Live via Google Meet": "✓ تم تأكيد الدفع · بث مباشر عبر Google Meet",
    "🔓 Enrollment Active & Paid": "🔓 التسجيل مفعل ومدفوع",
    "🔒 Awaiting Payment Confirmation": "🔒 بانتظار تأكيد الدفع",
    "Once ELI Administration confirms your payment, your Google Meet link and full course access will unlock automatically here and be sent to your email. Have a question? Message us in the chat box!": "بمجرد تأكيد الإدارة لدفعك، سيتم فتح رابط Google Meet والدورة تلقائياً هنا وإرساله لبريدك الإلكتروني. هل لديك سؤال؟ راسلنا في صندوق المحادثة!",
    "Class Schedule Details": "تفاصيل موعد الفوج الدراسي",
    "Class Time": "توقيت الحصة",
    "Start Date": "تاريخ البدء",
    "Instructor": "الأستاذ(ة)",
    "Paid (Unlocked)": "مدفوع (مفتوح)",
    "Pending Payment": "قيد انتظار الدفع",
    "💬 Direct Chat with ELI Administration": "💬 محادثة مباشرة مع إدارة معهد ELI",
    "Ask about your Google Meet link, class times, or course materials": "استفسر عن رابط Google Meet أو أوقات الدراسة أو محتوى الدورة",
    "● Online Support": "● دعم مباشر متصل",
    "🛡️ ELI Admin": "🛡️ إدارة معهد ELI",
    "👤 You": "👤 أنت",
    "Send ➤": "إرسال ➤",
    "Edit your profile & email": "تعديل ملفك الشخصي وبريدك الإلكتروني",
    "Keep your contact information and email address up to date to receive Google Meet links and course notifications.": "حافظ على تحديث بيانات الاتصال وبريدك الإلكتروني لاستلام روابط Google Meet وإشعارات الدورة.",
    "Username is used to log in.": "يُستخدم اسم المستخدم لتسجيل الدخول.",
    "Email address (for Google Meet links & updates) *": "البريد الإلكتروني (لروابط Google Meet والتحديثات) *",
    "🔔 Receive Live Phone & Computer Push Notifications (Course Unlocks, Google Meet Links & Messages)": "🔔 استلام إشعارات فورية على الهاتف والكمبيوتر (عند فتح الدورة، روابط Google Meet والرسائل)",
    "Save Changes": "حفظ التغييرات",
    "Course Syllabus": "منهج وفصول الدورة",
    "✅ Lesson Completed (100% Watched)": "✅ تم إكمال الدرس (تمت المشاهدة 100%)",
    "You have completed this lesson and unlocked the next step!": "لقد أتممت هذا الدرس وفتحت الخطوة التالية بنجاح!",
    "Watch this lesson until the end (100%) to unlock the next lesson.": "شاهد هذا الدرس حتى النهاية (100%) لفتح الدرس التالي.",
    "← Previous Lesson": "→ الدرس السابق",
    "Next Lesson →": "الدرس التالي ←",
    "🔒 Watch 100% to Unlock Next Lesson": "🔒 شاهد 100% لفتح الدرس التالي",
    "🎓 Complete Course & Claim Certificate ✓": "🎓 إتمام الدورة وطلب الشهادة الرسمية ✓",
    "🔒 Watch 100% to Complete Course": "🔒 شاهد 100% لإتمام الدورة",
    "🎓 CERTIFICATE REQUEST SUBMITTED": "🎓 تم إرسال طلب الشهادة الرسمية",
    "📄 Download Official Certificate (PDF — Ready to Print) 🎓": "📄 تحميل الشهادة الرسمية (PDF — جاهزة للطباعة) 🎓",
    "🖼️ Download Image (PNG)": "🖼️ تحميل كصورة (PNG)",
    "⏳ Being Prepared by ELI Administration": "⏳ جاري تجهيزها من طرف إدارة معهد ELI",
    "🎉 CONGRATULATIONS · 100% COURSE COMPLETED!": "🎉 تهانينا · أتممت 100% من الدورة بنجاح!",
    "Full Name in English (First & Last Name for Certificate) *": "الاسم واللقب باللغة الإنجليزية (كما يطبع في الشهادة) *",
    "Email Address (to receive your Certificate) *": "البريد الإلكتروني (لاستلام شهادتك) *",
    "🎓 Request My Official Certificate Now →": "🎓 اطلب شهادتي الرسمية الآن ←",
    "💬 Course Messages & Certificate Delivery from ELI Administration": "💬 رسائل الدورة واستلام الشهادة من إدارة معهد ELI",
    "🧪 CHARGILY PAY V2 · INTERACTIVE TEST MODE CHECKOUT": "🧪 بوابة الدفع CHARGILY PAY V2 · شاشة المحاكاة التجريبية (TEST MODE)",
    "SECURE ONLINE CHECKOUT": "دفع إلكتروني آمن ومشفر",
    "ORDER SUMMARY · TEST MODE": "ملخص الطلب · الوضع التجريبي (Test Mode)",
    "Total Amount to Pay": "المبلغ الإجمالي للدفع",
    "Powered by Chargily Pay V2 (Test Sandbox)": "مدعوم بواسطة Chargily Pay V2 (بيئة الاختبار التجريبية)",
    "Select Payment Card Type": "اختر نوع بطاقة الدفع",
    "● Sandbox Ready": "● جاهز للتجربة",
    "💳 Edahabia / CIB (DZD)": "💳 البطاقة الذهبية / CIB (د.ج)",
    "🌍 Visa / Mastercard ($ / €)": "🌍 بطاقة Visa / Mastercard ($ / €)",
    "ALGERIE POSTE · EDAHABIA / SATIM CIB": "بريد الجزائر · البطاقة الذهبية / نقديات CIB",
    "INTERNATIONAL VISA / MASTERCARD": "بطاقة فيزا / ماستركارد دولية",
    "Edahabia / CIB Card Number (16 Digits — Test Card Pre-filled)": "رقم البطاقة الذهبية / CIB (16 رقماً — بطاقة تجريبية معبأة جاهزة)",
    "Visa / Mastercard Number (Test Card Pre-filled)": "رقم بطاقة فيزا / ماستركارد (بطاقة تجريبية معبأة جاهزة)",
    "Expiration Date": "تاريخ انتهاء الصلاحية",
    "CVC2 / CVV2 (Back of Card)": "رمز الأمان CVC2 / CVV2 (خلف البطاقة)",
    "CVV (3 Digits)": "رمز الأمان CVV (3 أرقام)",
    "Cardholder Full Name": "الاسم الكامل لحامل البطاقة",
    "✕ Simulate Cancelled / Failed Payment": "✕ محاكاة إلغاء أو فشل عملية الدفع",
    "💳 Display Currency:": "💳 عملة العرض:",
    "DZD (د.ج)": "د.ج (DZD)",
    "$ USD (Visa)": "$ دولار (Visa)",
    "€ EUR (Visa)": "€ يورو (Visa)",
    "View Course & Enroll →": "عرض الدورة والتسجيل ←",
    "🔓 Full Access": "🔓 وصول كامل",
    "🔓 Paid — Course Unlocked": "🔓 تم الدفع — الدورة مفتوحة",
    "Your payment has been confirmed. You now have full access to the course lessons and videos.": "تم تأكيد دفعك بنجاح. لديك الآن وصول كامل لجميع فصول وفيديوهات الدورة.",
    "🔒 Not Paid — Course Locked": "🔒 غير مدفوع — الدورة مغلقة",
    "Your registration is saved, but this course remains locked until your payment status is marked as Paid by the administration.": "تم حفظ تسجيلك، وستفتح الدورة تلقائياً بمجرد تأكيد الدفع.",
    "Get access to this course": "احصل على الوصول الكامل لهذه الدورة",
    "Register for this course and choose your payment method. Videos will become available after ELI confirms your payment.": "سجّل في هذه الدورة واختر طريقة الدفع المناسبة لك. ستفتح الفيديوهات فور تأكيد الدفع.",
    "Register & Choose Payment →": "سجّل واختر طريقة الدفع ←",
    "View My Student Account": "عرض حسابي كطالب",
    "← Back to online courses": "→ العودة إلى الدورات الأونلاين",
    "★ STUDENT REVIEWS": "★ تقييمات الطلاب",
    "Rate This Course": "قيّم هذه الدورة",
    "Submit Course Review ★": "إرسال تقييم الدورة ★",
    "No reviews for this course yet": "لا توجد تقييمات لهذه الدورة بعد",
    "💳 Payment Method *": "💳 طريقة الدفع *",
    "Edahabia / CIB Card": "البطاقة الذهبية / بطاقة CIB",
    "Edahabia Card (Algérie Poste)": "البطاقة الذهبية (بريد الجزائر)",
    "CIB Bank Card (Carte Interbancaire)": "البطاقة البنكية CIB (البطاقة البيبنكية)",
    "CIB Bank Card": "البطاقة البنكية CIB",
    "🧹 Delete Pending / Failed": "🧹 حذف العمليات المعلقة / الفاشلة",
    "🗑 Clear All Transactions": "🗑 مسح سجل العمليات بالكامل",
    "Pay online in DZD with your Edahabia or CIB card.": "ادفع أونلاين بالدينار الجزائري باستخدام البطاقة الذهبية أو بطاقة CIB.",
    "Visa / Mastercard": "بطاقة Visa / Mastercard الدولية",
    "Pay online with an international Visa or Mastercard.": "ادفع أونلاين بالدولار أو اليورو باستخدام بطاقة فيزا أو ماستركارد.",
    "Pay in Person at ELI Institute": "الدفع نقداً في مقر معهد ELI",
    "Reserve your seat now and pay cash at ELI reception.": "احجز مقعدك الآن وادفع نقداً في مكتب استقبال معهد ELI بسكرة.",
    "Register now and pay cash at ELI reception.": "سجّل الآن وادفع نقداً في مكتب استقبال معهد ELI بسكرة.",
    "About ELI Institute": "حول معهد إيلي (ELI Institute)",
    "ELI Institute supports learners as they build English skills and confidence. Our placement test helps students identify a suitable starting point for their learning journey.": "يدعم معهد إيلي (ELI Institute) المتعلمين لبناء مهاراتهم في اللغة الإنجليزية وتعزيز ثقتهم بأنفسهم. يساعد اختبار تحديد المستوى الطلاب على اكتشاف نقطة البداية الأنسب لرحلتهم التعليمية.",
    "At ELI Institute, learners build confidence and develop their English step by step through reading, writing, listening, and speaking practice.": "في معهد إيلي، يبني المتعلمون ثقتهم ويطورون لغتهم الإنجليزية خطوة بخطوة من خلال التدريب العملي على القراءة والكتابة والاستماع والمحادثة.",

    "Four skills. One learning journey.": "أربع مهارات.. في رحلة تعليمية واحدة.",
    "Start the Test →": "ابدأ الاختبار الآن ←",
    "All Courses": "جميع الدورات",
    "Contact ELI": "تواصل مع المعهد",
    "Edit About Page in Admin →": "تعديل صفحة حول المعهد في لوحة الإدارة ←",
    "CEFR A0–C2": "مستويات CEFR (A0–C2)",
    "Structured Level Progression": "تدرج علمي معتمد للمستويات",
    "3 Study Formats": "3 أنماط مرنة للدراسة",
    "In-Class • Live Online • Online": "حضوري • مباشر أونلاين • ذاتي",
    "Kids, Teens & Adults": "للأطفال والمراهقين والكبار",
    "Age-Tailored Programs": "برامج مصممة لكل فئة عمرية",
    "Official Certificates": "شهادات رسمية معتمدة",
    "RC-Registered & Verifiable": "مرقمة وموثقة برقم السجل التجاري",
    "These are key areas of English learning; the online placement test itself may not assess every skill.": "تمثل هذه المهارات الركائز الأساسية لتعلم الإنجليزية؛ وقد لا يقيس اختبار تحديد المستوى عبر الإنترنت كل مهارة منها.",
    "Reading": "القراءة (Reading)",
    "Understand texts, identify main ideas, and grow useful vocabulary.": "فهم النصوص، استخراج الأفكار الرئيسية، وتنمية الرصيد اللغوي المفيد.",
    "Writing": "الكتابة (Writing)",
    "Express information and ideas clearly in written English.": "التعبير عن المعلومات والأفكار بوضوح ودقة باللغة الإنجليزية المكتوبة.",
    "Listening": "الاستماع (Listening)",
    "Practise understanding spoken English in different situations.": "التدرّب على فهم اللغة الإنجليزية المنطوقة في مختلف المواقف اليومية.",
    "Speaking": "المحادثة (Speaking)",
    "Build confidence communicating ideas and joining conversations.": "بناء الثقة في التعبير عن الأفكار والمشاركة في الحوارات بطلاقة.",
    "Kids Program": "برنامج الأطفال (Kids)",
    "Interactive foundations building natural pronunciation and confidence early.": "تأسيس تفاعلي ممتع ينمّي النطق السليم والثقة بالنفس منذ الصغر.",
    "Teens Program": "برنامج المراهقين (Teens)",
    "Structured speaking, listening, and grammar supporting school excellence.": "تدريب متكامل على المحادثة والاستماع والقواعد لدعم التفوق الدراسي.",
    "Adults Program": "برنامج الكبار (Adults)",
    "General and intensive courses for university, career growth, and communication.": "دورات عامة ومكثفة للدراسة الجامعية، التطور المهني، والتواصل بطلاقة.",
    "Find your starting point": "اكتشف نقطة البداية المناسبة لك",
    "Take the placement test to receive a preliminary recommendation based on your selected age group and answers. Your result guides you to the right ELI starting level.": "اجتز اختبار تحديد المستوى للحصول على توصية أولية بناءً على فئتك العمرية وإجاباتك، ليوجهك نحو مستوى البداية الأنسب لك في معهد إيلي.",

    "Reading": "القراءة (Reading)",
    "Understand texts, identify main ideas, and grow useful vocabulary.": "فهم النصوص واستخراج الأفكار الرئيسية وتنمية رصيدك من المفردات.",
    "Writing": "الكتابة (Writing)",
    "Express information and ideas clearly in written English.": "التعبير عن الأفكار والمعلومات بوضوح ودقة باللغة الإنجليزية المكتوبة.",
    "Listening": "الاستماع (Listening)",
    "Practise understanding spoken English in different situations.": "التدرب على فهم اللغة الإنجليزية المنطوقة في مختلف المواقف اليومية.",
    "Speaking": "المحادثة (Speaking)",
    "Build confidence communicating ideas and joining conversations.": "بناء الثقة للتحدث بطلاقة والتعبير عن الأفكار والمشاركة في الحوارات.",
    "These are key areas of English learning; the online placement test itself may not assess every skill.": "هذه هي المهارات الأساسية الأربع التي نطورها معاً في جميع برامج معهد ELI.",
    "Placement Test & Level Assessment": "اختبار تحديد المستوى وتقييم المهارات",
    "About the Placement Test": "حول اختبار تحديد المستوى",
    "A short online test that gives you a preliminary idea of the English level to start from.": "اختبار إلكتروني تفاعلي قصير يمنحك تقييماً دقيقاً لمستوى اللغة الإنجليزية المناسب للبدء منه.",
    "What to expect": "ماذا تتوقع في الاختبار؟",
    "Register": "التسجيل واختيار الفئة",
    "Enter your name, phone number, education level, and age group.": "اختر فئتك العمرية (أطفال، مراهقين، أو كبار) لفتح الأسئلة المخصصة لعمرك.",
    "Answer questions": "الإجابة عن الأسئلة",
    "Answer 10 multiple-choice questions selected for Kids, Teens, or Adults.": "أجب عن أسئلة القراءة والقواعد والاستماع والمحادثة المخصصة لفئتك.",
    "View your result": "عرض نتيجتك ومستواك",
    "After submitting all answers, see your score and suggested starting level.": "فور إرسال إجاباتك، ستظهر نتيجتك ومستواك المقترح (من A0 إلى C1) مع الأفواج المتاحة.",
    "How the test looks": "كيف يبدو الاختبار؟",
    "The test opens after registration. It shows your selected age group, a progress bar, and one question at a time in a clear list. Choose an answer for every question and select “Submit My Answers” to see your result.": "يعرض الاختبار فئتك العمرية وشريط التقدم والأسئلة في واجهة واضحة وسلسة. اختر إجابتك لكل سؤال ثم اضغط إرسال لعرض نتيجتك الفورية.",
    "Question page": "صفحة الأسئلة",
    "Questions and answer choices are displayed in a simple, mobile-friendly format.": "تُعرض الأسئلة والخيارات بتصميم مريح ومتوافق تماماً مع الهاتف والكمبيوتر.",
    "Result page": "صفحة النتيجة وسلم المستويات",
    "Your score, percentage, and recommended starting level appear after submission.": "تظهر نتيجتك ونسبتك المئوية ومستواك الموصى به على سلم معهد ELI فور الانتهاء.",
    "Know before you begin": "معلومات مهمة قبل البدء",
    "Before you start": "قبل أن تبدأ",
    "Choose the age group that applies to you.": "اختر الفئة العمرية المناسبة لك.",
    "Answer every question; choose the best answer for each one.": "أجب عن كل سؤال باختيار الإجابة الأنسب.",
    "Try to complete the test independently and without looking up answers.": "حاول إكمال الاختبار بنفسك دون الاستعانة بمصادر خارجية لتحصل على مستواك الحقيقي.",
    "Your result is a preliminary estimate based on this short multiple-choice test, designed to place you in the right ELI course level.": "تساعدك النتيجة على الالتحاق بالمستوى والفوج الدراسي الأنسب لك في معهد ELI.",
    "Start the Test →": "ابدأ الاختبار الآن ←",
    "👨‍🏫 ELI INSTITUTE · INSTRUCTOR ACCESS & WORKSPACE": "👨‍🏫 معهد ELI · بوابة ومساحة عمل الأساتذة",
    "ELI Teacher Portal": "بوابة الأساتذة · معهد ELI",
    "Sign in with your instructor account or register below and choose the Categories, Groups, and Levels you teach.": "سجّل الدخول بحسابك كأستاذ أو أنشئ حساب أستاذ جديد واختر الفئات والأفواج والمستويات التي تدرّسها.",
    "🔑 INSTRUCTOR SIGN IN": "🔑 تسجيل دخول الأستاذ",
    "Sign In as a Teacher": "الدخول إلى حساب الأستاذ",
    "Enter your username and password to open your Teacher Workspace, Profile & Admin Chat.": "أدخل اسم المستخدم وكلمة المرور لفتح مساحة عمل الأستاذ وملفك الشخصي ومحادثة الإدارة.",
    "Username or Email *": "اسم المستخدم أو البريد الإلكتروني *",
    "Password *": "كلمة المرور *",
    "Sign In to Teacher Workspace →": "الدخول إلى مساحة عمل الأستاذ ←",
    "✨ NEW INSTRUCTOR REGISTRATION": "✨ تسجيل حساب أستاذ جديد",
    "Register as an ELI Teacher": "التسجيل كأستاذ في معهد ELI",
    "Select all categories, groups, and levels you teach. Once signed in, you can add extra details in your Teacher Profile.": "حدد الفئات والأفواج والمستويات التي تدرّسها، ويمكنك إضافة رابط تيليجرام ورمز QR لطلابك بعد الدخول.",
    "Full Name *": "الاسم الكامل *",
    "Phone Number": "رقم الهاتف",
    "Email Address (optional)": "البريد الإلكتروني (اختياري)",
    "Choose Username *": "اختر اسم مستخدم *",
    "Create Password *": "أنشئ كلمة مرور *",
    "1. Categories You Teach (Select one, two, or more) *": "1. الفئات التي تدرّسها (اختر فئة أو أكثر) *",
    "2. Groups You Teach (Select one or multiple Groups) *": "2. الأفواج التي تدرّسها (اختر فوجاً أو أكثر) *",
    "3. Levels You Teach": "3. المستويات التي تدرّسها",
    "Personal Telegram Handle / Link (optional)": "حساب أو رابط تيليجرام الشخصي (اختياري)",
    "Telegram Group / Channel Link for Students (optional)": "رابط مجموعة / قناة تيليجرام للطلاب (اختياري)",
    "Create Teacher Account & Enter →": "إنشاء حساب الأستاذ والدخول ←",
    "🎓 Admin · Official ELI Institute Certificate Maker & 10,000+ Registry": "🎓 الإدارة · استوديو الشهادات الرسمي وسجل الأرقام التسلسلية",
    "📋 View Saved Certificates Registry": "📋 عرض سجل الشهادات المحفوظة",
    "← Back to Students Dashboard": "→ العودة إلى لوحة تحكم الطلاب",
    "← Back to Site Manager": "→ العودة إلى إدارة الموقع",
    "← Back to Site & Courses Manager": "→ العودة إلى إدارة الموقع والدورات",
    "← Back to Homepage Manager": "→ العودة إلى إدارة الرئيسية",
    "← Back to Main Dashboard": "→ العودة إلى لوحة التحكم الرئيسية",
    "🔍 Quick Auto-Fill from Registered Students (Optional):": "🔍 تعبئة تلقائية سريعة من الطلاب المسجلين (اختياري):",
    "— Select a registered student to auto-fill their details —": "— اختر طالباً مسجلاً لتعبئة بياناته تلقائياً —",
    "🔢 Serial Number (n: ...) *": "🔢 الرقم التسلسلي للشهادة (n: ...) *",
    "📅 Issue Date *": "📅 تاريخ الإصدار *",
    "👩‍🎓 Student Full Name (Golden Script on Certificate) *": "👩‍🎓 الاسم الكامل للطالب (بالخط الذهبي على الشهادة) *",
    "🎓 Level Text (after \"For holding an ...\") *": "🎓 المستوى المكتوب في الشهادة (بعد For holding an ...) *",
    "📘 Program Title (after \"Level in ...\") *": "📘 اسم البرنامج في الشهادة (بعد Level in ...) *",
    "📋 Student Registration Details (Saved with Serial Number in Registry Table):": "📋 بيانات تسجيل الطالب (تُحفظ مع الرقم التسلسلي في جدول السجل):",
    "💾 Save Certificate & Serial Number to Registry Table ✓": "💾 حفظ الشهادة والرقم التسلسلي في جدول السجل ✓",
    "✉️ Save to Registry & Send to Student (Email & Course Chat) →": "✉️ حفظ في السجل وإرسال الشهادة للطالب (بالإيميل ومحادثة الدورة) ←",
    "🖼️ OFFICIAL ELI INSTITUTE TEMPLATE (EXACT ORIGINAL)": "🖼️ القالب الرسمي الأصلي لمعهد إيلي (ELI Institute)",
    "🗂️ OFFICIAL SERIAL NUMBERS & STUDENT CERTIFICATES ARCHIVE (10,000+ CAPACITY)": "🗂️ السجل الرسمي للأرقام التسلسلية وشهادات الطلاب",
    "💳 Admin · Payment & Pricing": "💳 الإدارة · الدفع الإلكتروني والأسعار",
    "Course Pricing & Chargily Gateway": "أسعار الدورات وبوابة الدفع Chargily",
    "Manage In-Class, VIP 1-to-1, Live, and Online prices, study hours, discounts, and Chargily Pay keys.": "إدارة أسعار الدورات الحضورية والفردية والمباشرة والأونلاين، ساعات الدراسة، التخفيضات، ومفاتيح Chargily Pay.",
    "💻 Online Courses Pricing →": "💻 أسعار الدورات الأونلاين ←",
    "1. Course Prices & Discounts (DZD)": "1. أسعار الدورات والتخفيضات (د.ج DZD)",
    "🏫 In-Class Group": "🏫 فوج حضوري (In-Class Group)",
    "👤 In-Class VIP (1-to-1)": "👤 حضوري فردي خاص (In-Class VIP 1-to-1)",
    "🎥 Live Group": "🎥 فوج بث مباشر (Live Group)",
    "👤 Live VIP (1-to-1)": "👤 بث مباشر فردي خاص (Live VIP 1-to-1)",
    "Current Price (DZD) *": "السعر الحالي (د.ج DZD) *",
    "Original Price (2.5 Months DZD)": "السعر الأصلي قبل التخفيض (د.ج DZD)",
    "Monthly Price (In Parentheses DZD)": "السعر الشهري (بين قوسين د.ج DZD)",
    "Study Hours / Duration": "عدد الساعات / مدة الدورة",
    "Offer / Discount Note": "ملاحظة العرض / التخفيض",
    "Package / Total Price (DZD) *": "سعر الباقة الإجمالي (د.ج DZD) *",
    "Original Package Price (DZD)": "سعر الباقة الأصلي قبل التخفيض (د.ج)",
    "Price Per Session (DZD)": "سعر الحصة الواحدة (د.ج DZD)",
    "Monthly Price (Optional DZD)": "السعر الشهري (اختياري د.ج)",
    "VIP Discount Rule / Note": "قاعدة تخفيض VIP / ملاحظة",
    "2. Online Default Price & Currency Rates (USD / EUR)": "2. السعر الافتراضي للأونلاين وأسعار الصرف (USD / EUR)",
    "Default Online Price (DZD)": "السعر الافتراضي للأونلاين (د.ج)",
    "Default Online Original (DZD)": "السعر الأصلي للأونلاين قبل التخفيض (د.ج)",
    "💵 1 USD = ? DZD": "💵 1 دولار أمريكي (USD) = ؟ د.ج",
    "💶 1 EUR = ? DZD": "💶 1 يورو (EUR) = ؟ د.ج",
    "3. Chargily Pay Gateway": "3. إعدادات بوابة الدفع Chargily Pay",
    "⚡ Enable Online Card Payment (Chargily Pay)": "⚡ تفعيل الدفع الإلكتروني بالبطاقة (Chargily Pay)",
    "Mode": "وضع التشغيل (Mode)",
    "Test Mode (Sandbox)": "الوضع التجريبي (Test Mode / Sandbox)",
    "Live Mode (Real Payments)": "الوضع الحقيقي (Live Mode)",
    "Public Key (from Chargily Dashboard)": "المفتاح العام (Public Key)",
    "Secret Key (from Chargily Dashboard)": "المفتاح السري (Secret Key)",
    "Save All Settings ✓": "حفظ جميع الإعدادات ✓",
    "Recent Transactions": "أحدث عمليات الدفع الإلكتروني",
    "No transactions yet.": "لا توجد عمليات دفع حتى الآن."
});

  Object.assign(AR_DICT, {
    "ELI Certificate of Achievement Studio": "استوديو شهادات الإنجاز الرسمي — معهد إيلي",
    "Certificate & Student Information": "معلومات الشهادة والطالب",
    "Live Certificate Preview": "المعاينة الحية للشهادة",
    "Download PDF (Print-Ready)": "تحميل بصيغة PDF (جاهز للطباعة)",
    "Download PNG": "تحميل بصيغة PNG",
    "Print (A4)": "طباعة (A4)",
    "Print Certificate (A4)": "طباعة الشهادة (A4)",
    "Phone Number": "رقم الهاتف",
    "Email Address (for Email delivery)": "البريد الإلكتروني (لإرسال الشهادة)",
    "Age Category": "الفئة العمرية",
    "Study Format": "نمط الدراسة",
    "Group / Schedule": "الفوج / التوقيت",
    "Notes (Optional)": "ملاحظات (اختياري)",
    "Status": "الحالة",
    "Actions": "الإجراءات",
    "Issue Date": "تاريخ الإصدار",
    "Student Name": "اسم الطالب",
    "Full Name": "الاسم الكامل",
    "Date": "التاريخ",
    "In-Class Session": "دورة الحضوري",
    "Phone & Email": "الهاتف والبريد الإلكتروني",
    "Program & Level": "البرنامج والمستوى",
    "Group # & Schedule": "رقم الفوج والتوقيت",
    "Change Group": "تغيير الفوج",
    "Payment Status & Access": "حالة الدفع والوصول",
    "Manage Payment / Edit Student": "إدارة الدفع / تعديل الطالب",
    "Teacher & Username": "الأستاذ واسم المستخدم",
    "Categories Taught": "الفئات المدرَّسة",
    "Groups Taught": "الأفواج المدرَّسة",
    "Telegram & Student Hub QR": "تيليجرام ورابط بوابة الطالب QR",
    "Chat / Edit / Actions": "المحادثة / التعديل / الإجراءات",
    "Serial # (n:)": "الرقم التسلسلي (n:)",
    "Format · Category · Group": "النمط · الفئة · الفوج",
    "Level & Course on Certificate": "المستوى والدورة في الشهادة",
    "Edit / Download / Actions": "تعديل / تحميل / إجراءات",
    "Edit / Load": "تعديل / فتح",
    "Saved / Issued": "محفوظة / صادرة",
    "Pending Request": "طلب قيد الانتظار",
    "Delete": "حذف",
    "Cancel": "إلغاء",
    "All": "الكل",
    "Paid": "مدفوع",
    "Not Paid": "غير مدفوع",
    "Pending": "قيد الانتظار",
    "Unlocked": "مفتوح",
    "Locked": "مغلق",
    "Active": "نشط",
    "Suspended": "معلّق",
    "Visible": "ظاهر",
    "Hidden": "مخفي",
    "Unpaid / Pending": "غير مدفوع / قيد الانتظار",
    "All Students (Unified)": "جميع الطلاب (موحد)",
    "In-Class": "حضوري (في المعهد)",
    "Live": "مباشر (Live)",
    "Online": "أونلاين (مسجل)",
    "All Categories": "جميع الفئات",
    "All Levels (A0–C1)": "جميع المستويات (A0–C1)",
    "All Groups": "جميع الأفواج",
    "All In-Class Sessions": "جميع دورات الحضوري",
    "Notifications Center": "مركز الإشعارات",
    "Students, Teachers, Groups & Payment Management": "إدارة الطلاب والأساتذة والأفواج والمدفوعات",
    "All Registered Students (Online · Live · In-Class)": "جميع الطلاب المسجلين (أونلاين · مباشر · حضوري)",
    "Group Waiting List (When Max Seats Are Reached)": "قائمة الانتظار للأفواج المكتملة",
    "Claimed Course Offers & Leads": "العروض وقسائم التخفيض المطالب بها",
    "Course Star Ratings & Reviews": "تقييمات وتعليقات الطلاب على الدورات",
    "Homepage Content Manager": "مدير محتوى الصفحة الرئيسية والموقع",
    "Registration & Discount Countdown": "العد التنازلي للتسجيل والتخفيضات",
    "Save Countdown Dates": "حفظ تواريخ العد التنازلي",
    "Back to Dashboard": "العودة إلى لوحة التحكم",
    "Back to Site Manager": "العودة إلى إدارة الموقع",
    "Students & Dashboard": "الطلاب ولوحة التحكم",
    "Site, Courses & Contact Manager": "إدارة الموقع والدورات والتواصل",
    "Placement Questions": "أسئلة تحديد المستوى",
    "Change Password": "تغيير كلمة المرور",
    "Log Out": "تسجيل الخروج",
    "Explore Courses": "استكشف الدورات",
    "Explore Our Courses": "استكشف دوراتنا",
    "Contact Our Team": "تواصل مع فريقنا",
    "Read Full Details": "اقرأ التفاصيل الكاملة",
    "Take the Placement Test": "اجتز اختبار تحديد المستوى",
    "Start from Level A0": "ابدأ من المستوى التمهيدي A0",
    "Choose Your English Learning Path": "اختر مسارك لتعلم اللغة الإنجليزية",
    "Why Choose ELI Institute?": "لماذا تختار معهد إيلي؟",
    "What Our Students Say": "ماذا يقول طلابنا",
    "Leave a Course Review": "اترك تقييماً للدورة",
    "Submit Review": "إرسال التقييم",
    "Let’s Talk About Your English Goals.": "لنتحدث عن أهدافك في اللغة الإنجليزية.",
    "Send Us a Quick Inquiry": "أرسل لنا استفساراً سريعاً",
    "Frequently Asked Questions": "الأسئلة الشائعة",
    "News, Workshops & Institute Events": "الأخبار والورشات وفعاليات المعهد",
    "All Events": "جميع الفعاليات",
    "Scheduled Events": "الفعاليات المبرمجة",
    "Video Events": "فعاليات الفيديو",
    "Official Update": "تحديث رسمي",
    "Hide Filters": "إخفاء الفلاتر",
    "Show Filters": "إظهار الفلاتر",
    "Hide Students Table": "إخفاء جدول الطلاب",
    "Show Students Table": "إظهار جدول الطلاب",
    "Hide Teachers Table": "إخفاء جدول الأساتذة",
    "Show Teachers Table": "إظهار جدول الأساتذة",
    "View Separate Group Tables": "عرض جداول الأفواج منفصلة",
    "Back to Unified Table View": "العودة لعرض الجدول الموحد",
    "Add / Register Student Manually": "إضافة / تسجيل طالب يدوياً",
    "Add Teacher Manually": "إضافة أستاذ يدوياً",
    "Add to Waiting List Manually": "إضافة لقائمة الانتظار يدوياً",
    "Download Displayed Students Table (Excel CSV)": "تحميل جدول الطلاب المعروض (Excel CSV)",
    "Download Teachers Table (Excel CSV)": "تحميل جدول الأساتذة (Excel CSV)",
    "Download Certificates Registry (Excel CSV)": "تحميل سجل الشهادات (Excel CSV)"
  });

  DYNAMIC_PATTERNS.push(
    [/^👩‍🎓\s*Students Table\s*\((\d+)\).*$/i, "👩‍🎓 جدول الطلاب ($1) ↓"],
    [/^👨‍🏫\s*Teachers Table\s*\((\d+)\).*$/i, "👨‍🏫 جدول الأساتذة ($1) ↓"],
    [/^⏳\s*Waiting List\s*\((\d+)\).*$/i, "⏳ قائمة الانتظار ($1) ↓"],
    [/^📋\s*View Saved Certificates Registry\s*\((\d+)\).*$/i, "📋 عرض سجل الشهادات المحفوظة ($1) ↓"],
    [/^Saved & Issued Certificates Registry\s*\((\d+)\)$/i, "سجل الشهادات المحفوظة والصادرة ($1)"],
    [/^(\d+)\s*Certificate(s)?$/i, "$1 شهادة"],
    [/^(\d+)\s*Teacher(s)?$/i, "$1 أستاذ"],
    [/^(\d+)\s*Review(s)?$/i, "$1 تقييم"],
    [/^(\d+)\s*Lead(s)?$/i, "$1 طلب عرض"],
    [/^(\d+)\s*Waiting Student(s)?$/i, "$1 طالب في الانتظار"],
    [/^(\d+)\s*student(s)?$/i, "$1 طالب"],
    [/^Open Notifications\s*\((\d+)\).*$/i, "فتح الإشعارات ($1) ▼"],
    [/^Close Notifications.*$/i, "إغلاق الإشعارات ▲"],
    [/^All Notifications\s*\((\d+)\)$/i, "جميع الإشعارات ($1)"],
    [/^Unread Only\s*\((\d+)\)$/i, "غير المقروءة فقط ($1)"],
    [/^All Categories\s*\((\d+)\)$/i, "جميع الفئات ($1)"],
    [/^All Events\s*\((\d+)\)$/i, "جميع الفعاليات ($1)"],
    [/^Level\s+([A-C][0-2])$/i, "المستوى $1"],
    [/^🎓\s*Level\s+([A-C][0-2])$/i, "🎓 المستوى $1"],
    [/^👥\s*Group\s+(\d+)$/i, "👥 الفوج $1"],
    [/^Group\s+(\d+)$/i, "الفوج $1"],
    [/^(\w+)\s+(\d{4})\s+Session(\s*★)?$/i, "دورة $1 $2$3"]
  );

  // Additional Smart Phrase & Sentence Replacer for compound dynamic texts (Defined BEFORE initial run!)
  const PHRASE_REPLACEMENTS = [
    [/Online Courses Available for Level ([A-C][0-2])/gi, "الدورات الأونلاين المتاحة للمستوى $1"],
    [/Explore our online courses unlocked for (.+?) at level/gi, "استكشف دوراتنا الأونلاين المفتوحة لفئة $1 في المستوى"],
    [/Switch currency below to view prices in Algerian Dinar \(DZD\), US Dollar \(\$ USD\), or Euro \(€ EUR\) for Visa Card payments\./gi, "بدّل العملة أدناه لعرض الأسعار بالدينار الجزائري (DZD) أو الدولار ($ USD) أو اليورو (€ EUR) للدفع ببطاقة فيزا."],
    [/Minimum Level:\s*([A-C][0-2])\s*and above/gi, "المستوى الأدنى المطلوب: $1 فما فوق"],
    [/([A-C][0-2])\s*&\s*above/gi, "$1 فما فوق"],
    [/([A-C][0-2])\s*and above/gi, "$1 فما فوق"],
    [/Level\s+([A-C][0-2])\s*Pre-Beginner/gi, "المستوى $1 التمهيدي"],
    [/Recommended Level\s+([A-C][0-2])/gi, "المستوى الموصى به $1"],
    [/Level\s+([A-C][0-2])\s*Confirmed/gi, "تم تأكيد المستوى $1"],
    [/Course Progress:\s*(\d+)\s*\/\s*(\d+)\s*Lessons\s*\((\d+)%\)/gi, "تقدم الدورة: $1 / $2 درس ($3%)"],
    [/(\d+)\s*mins\s*·\s*Completed 100%/gi, "$1 دقيقة · مكتمل 100%"],
    [/(\d+)\s*mins\s*·\s*In Progress/gi, "$1 دقيقة · قيد المشاهدة"],
    [/(\d+)\s*mins\s*·\s*Locked \(Finish previous first\)/gi, "$1 دقيقة · مغلق (أكمل الدرس السابق أولاً)"],
    [/⏱\s*(\d+)\s*mins/gi, "⏱ $1 دقيقة"],
    [/⏱\s*(\d+)\s*Hours\s*·\s*([\d.]+)\s*Months/gi, "⏱ $1 ساعة · $2 أشهر"],
    [/⏱\s*(\d+)\s*Hours/gi, "⏱ $1 ساعة"],
    [/(\d+)\s*DZD\s*\/\s*Month/gi, "$1 د.ج / شهرياً"],
    [/(\d+)\s*DZD\s*\/\s*Session/gi, "$1 د.ج / للحصة"],
    [/(\d+)\s*DZD/gi, "$1 د.ج"],
    [/Proceed to Visa \/ Card Checkout\s*\((.+?)\)\s*→/gi, "المتابعة للدفع ببطاقة فيزا ($1) ←"],
    [/Proceed to Edahabia \/ CIB Checkout\s*\((.+?)\)\s*→/gi, "المتابعة للدفع بالبطاقة الذهبية / CIB ($1) ←"],
    [/Confirm Seat & Pay at ELI Reception\s*\((.+?)\)\s*✓/gi, "تأكيد المقعد والدفع في استقبال المعهد ($1) ✓"],
    [/Submit Registration\s*\((.+?)\)\s*✓/gi, "إرسال وتأكيد التسجيل ($1) ✓"],
    [/Create Account & Submit Registration\s*\((.+?)\)\s*→/gi, "إنشاء الحساب وإرسال التسجيل ($1) ←"],
    [/✓ Confirm Test Edahabia Payment\s*\((.+?)\)\s*& Unlock Course →/gi, "✓ تأكيد الدفع التجريبي بالبطاقة الذهبية ($1) وفتح الدورة ←"],
    [/✓ Confirm Test Visa Payment\s*\((.+?)\)\s*& Unlock Course →/gi, "✓ تأكيد الدفع التجريبي ببطاقة فيزا ($1) وفتح الدورة ←"],
    [/Equivalent to\s*(.+)/gi, "يعادل $1"],
    [/International Visa Equivalent:\s*(.+)/gi, "المعادل الدولي ببطاقة فيزا: $1"],
    [/ELI member since\s*(.+)/gi, "عضو في معهد ELI منذ $1"],
    [/Completed\s+(\d{4}-\d{2}-\d{2}.*)/gi, "تم الإجراء بتاريخ $1"],
    [/Registered\s+(\d{4}-\d{2}-\d{2}.*)/gi, "تاريخ التسجيل $1"],
    [/Starts\s+(\d{4}-\d{2}-\d{2}.*)/gi, "يبدأ يوم $1"],
    [/Student Ratings & Reviews for\s+(.+)/gi, "تقييمات وآراء الطلاب حول $1"],
    [/(\d+)\s*Student Reviews?/gi, "$1 تقييم طالب"],
    [/AVERAGE RATING\s*·\s*(\d+)\s*VERIFIED REVIEWS/gi, "متوسط التقييم · $1 تقييم موثق"],
    [/✓ Confirm Test CIB Payment\s*\((.+?)\)\s*& Unlock Course →/gi, "✓ تأكيد الدفع التجريبي ببطاقة CIB ($1) وفتح الدورة ←"],
    [/Proceed to CIB Card Checkout\s*\((.+?)\)\s*→/gi, "المتابعة للدفع ببطاقة CIB ($1) ←"],
    [/Proceed to Edahabia Checkout\s*\((.+?)\)\s*→/gi, "المتابعة للدفع بالبطاقة الذهبية ($1) ←"],
    [/Pay with CIB Bank Card\s*\((.+?)\)\s*→/gi, "الدفع ببطاقة CIB البنكية ($1) ←"],
    [/Pay with Edahabia Card\s*\((.+?)\)\s*→/gi, "الدفع بالبطاقة الذهبية ($1) ←"],
    [/Register & Pay at Reception\s*\((.+?)\)\s*→/gi, "التسجيل والدفع في الاستقبال ($1) ←"],
    [/Create Account & Submit Registration\s*\((.+?)\)\s*→/gi, "إنشاء الحساب وإرسال التسجيل ($1) ←"],
    [/Submit Registration\s*\((.+?)\)\s*✓/gi, "إرسال التسجيل ($1) ✓"],
    [/All Groups & Schedules\s*\((\d+)\)/gi, "جميع الأفواج والمواعيد ($1)"],
    [/All online courses\s*\((\d+)\)/gi, "جميع الدورات الأونلاين ($1)"],
    [/All Events & Announcements\s*\((\d+)\)/gi, "جميع الفعاليات والإعلانات ($1)"],
    [/Recent Transactions\s*\((\d+)\)/gi, "أحدث المعاملات المالية ($1)"],
    [/Recent Outgoing Emails Log\s*\((\d+)\)/gi, "سجل رسائل البريد الصادرة ($1)"],
    [/Contact Us Form Inquiries\s*\((\d+)\)/gi, "رسائل واستفسارات نموذج اتصل بنا ($1)"],
    [/Manage Frequently Asked Questions\s*\((\d+)\)/gi, "إدارة الأسئلة الشائعة ($1)"],
    [/Built-In Automated Website Event Templates\s*\((\d+)\)/gi, "قوالب الإشعارات والرسائل التلقائية ($1)"],
    [/Your Custom Emails, Scheduled Messages & Active Rules\s*\((\d+)\)/gi, "إيميلاتك المخصصة والمجدولة والقواعد التلقائية ($1)"],
    [/Active Groups & Schedules\s*\((\d+)\)/gi, "الأفواج والمواعيد النشطة ($1)"],
    [/Enrolled Students Roster\s*\((\d+)\)/gi, "قائمة الطلاب المسجلين ($1)"],
    [/Found\s+(\d+)\s+results?/gi, "تم العثور على $1 نتيجة"],
    [/Search Results\s+for\s+"(.+?)"/gi, "نتائج البحث عن \"$1\""],

  ];

  
  Object.assign(AR_DICT, {
    // Certificate Studio & RC Number
    "Unique RC Number (RC : ...) *": "الرقم التسلسلي المميز للشهادة (RC : ...) *",
    "Semantic RC Number (RC : ...) *": "الرقم الدلالي الفريد للشهادة (RC : ...) *",
    "✨ Auto-Generate Meaningful RC": "✨ توليد رقم RC دلالي تلقائياً",
    "RC Number": "رقم RC",
    "Code Meaning:": "دلالة الرمز:",
    "100% identical to your official ELI Institute certificate template (with the original ELI logo, golden frame, Islamic corners,": "مطابق تماماً لقالب الشهادة الرسمي لمعهد إيلي (مع الشعار الأصلي، الإطار الذهبي، الزخارف الإسلامية،",
    "MOHAMED RAMI DAHNOUN — HEADMASTER": "محمد رامي دحنون — مدير المعهد",
    "Edit the": "قم بتعديل",
    "Student Name": "اسم الطالب",
    "Serial Number (n: 01)": "الرقم التسلسلي (n: 01)",
    "Level & Course": "المستوى والدورة",
    "and save or edit up to": "واحفظ أو عدّل حتى",
    "10,000+ certificates": "أكثر من 10,000 شهادة",
    "in the registry table below.": "في جدول السجل أدناه.",
    "Every certificate you save or issue is archived here with its Serial Number (": "كل شهادة تقوم بحفظها أو إصدارها تُحفظ هنا مع رقمها التسلسلي (",
    "), Student Name, Phone, Email, Category, Format, Group, Level, Course, and Issue Date. Click": ")، اسم الطالب، الهاتف، البريد الإلكتروني، الفئة، النمط، الفوج، المستوى، الدورة وتاريخ الإصدار. اضغط على",
    "on any row to load it back into the studio and modify anything.": "في أي سطر لإعادة تحميلها في الاستوديو وتعديل أي بيانات.",
    "Search by serial (n: 01), student name, phone, level, group, or date (Majuscule/Minuscule)...": "ابحث بالرقم التسلسلي (n: 01)، اسم الطالب، الهاتف، المستوى، الفوج أو التاريخ...",
    "✍️ Step 2 (Optional): Upload Scanned Signed & Stamped Certificate": "✍️ الخطوة 2 (اختياري): رفع نسخة الشهادة الموقعة والمختومة (مسح ضوئي)",
    "1) Print the certificate from the preview on the right → 2) Sign & stamp it by hand → 3) Scan it (PDF, JPG, or PNG) and attach it below to send the signed version to the student:": "1) اطبع الشهادة من المعاينة على اليمين ← 2) وقّعها واختمها يدوياً ← 3) امسحها ضوئياً (PDF أو JPG أو PNG) وأرفقها أدناه لإرسال النسخة الموقعة للطالب:",
    "💾 Save Certificate & Serial Number to Registry Table ✓": "💾 حفظ الشهادة والرقم التسلسلي في جدول السجل ✓",
    "✍️ Save & Send Signed Scanned Certificate to Student →": "✍️ حفظ وإرسال الشهادة الموقعة والمختومة للطالب ←",
    "✉️ Send Digital Certificate (Without Physical Signature) →": "✉️ إرسال الشهادة الرقمية (بدون توقيع يدوي) ←",
    "✍️ Upload & Send Signed": "✍️ رفع وإرسال الموقعة",
    "✍️ Signed & Sent": "✍️ موقعة ومرسلة",
    "✓ Signed Scanned File Attached": "✓ تم إرفاق ملف الشهادة الموقعة",
    "View File ↗": "عرض الملف ↗",

    // Chargily Pay, CIB & Transactions
    "Edahabia Card (Algérie Poste)": "البطاقة الذهبية (بريد الجزائر)",
    "Pay online in DZD with your Algérie Poste Edahabia card.": "ادفع أونلاين بالدينار الجزائري باستخدام بطاقتك الذهبية لبريد الجزائر.",
    "CIB Bank Card (Carte Interbancaire)": "البطاقة البنكية CIB (البطاقة البيبنكية)",
    "Pay online in DZD with your Algerian CIB interbank card.": "ادفع أونلاين بالدينار الجزائري باستخدام بطاقتك البنكية الجزائرية CIB.",
    "CIB Bank Card": "البطاقة البنكية CIB",
    "CIB Card": "بطاقة CIB",
    "Edahabia": "البطاقة الذهبية",
    "2. Online Default Price & Optional Visa / International Currency Display": "2. السعر الافتراضي للأونلاين وخيار إظهار بطاقة Visa والعملات الأجنبية",
    "🌍 Show Visa / Mastercard Option & USD / EUR Currency Prices on Public Pages (Unchecked = Hidden; Edahabia & CIB Only)": "🌍 إظهار خيار بطاقة Visa / Mastercard وأسعار الدولار واليورو في صفحات الموقع (غير محدد = مخفي؛ الذهبية و CIB فقط)",
    "💵 1 USD = ? DZD (Used when Visa is shown)": "💵 1 دولار أمريكي (USD) = ؟ د.ج (يُستخدم عند إظهار Visa)",
    "💶 1 EUR = ? DZD (Used when Visa is shown)": "💶 1 يورو (EUR) = ؟ د.ج (يُستخدم عند إظهار Visa)",
    "3. Chargily Pay Gateway (Edahabia & CIB)": "3. بوابة الدفع الإلكتروني Chargily Pay (الذهبية و CIB)",
    "Manage In-Class, VIP 1-to-1, Live, and Online prices, study hours, discounts, Edahabia & CIB cards, and optional Visa international display.": "إدارة أسعار الدورات الحضورية والفردية والمباشرة والأونلاين، ساعات الدراسة، التخفيضات، بطاقات الذهبية و CIB وخيار عرض Visa الدولي.",
    "🧹 Delete Pending / Failed": "🧹 حذف العمليات المعلقة / الفاشلة",
    "🗑 Clear All Transactions": "🗑 مسح سجل العمليات بالكامل",
    "Official tuition in Algerian Dinar (DZD)": "الرسوم الرسمية بالدينار الجزائري (DZD)",
    "🇩🇿 Algerian Dinar (DZD)": "🇩🇿 الدينار الجزائري (DZD)",
    "Official Algerian Dinar Tuition (Chargily Pay)": "الرسوم الرسمية بالدينار الجزائري (Chargily Pay)",
    "💳 Edahabia Card (DZD)": "💳 البطاقة الذهبية (د.ج)",
    "🏦 CIB Bank Card (DZD)": "🏦 البطاقة البنكية CIB (د.ج)",
    "ALGÉRIE POSTE · CARTE EDAHABIA": "بريد الجزائر · البطاقة الذهبية",
    "SATIM · CARTE INTERBANCAIRE (CIB)": "نقديات SATIM · البطاقة البنكية CIB",
    "Edahabia Card Number (16 Digits — Test Card Pre-filled)": "رقم البطاقة الذهبية (16 رقماً — بطاقة تجريبية معبأة جاهزة)",
    "CIB Bank Card Number (16 Digits — Test Card Pre-filled)": "رقم البطاقة البنكية CIB (16 رقماً — بطاقة تجريبية معبأة جاهزة)",

    // Admin Dashboard, Maintenance, Students, Teachers, Courses & Study Journey Cards
    "Certificate & RC #": "الشهادة ورقم RC",
    "🎓 Certificate:": "🎓 الشهادة:",
    "🎓 Has Certificate": "🎓 لديه شهادة",
    "⏳ No Certificate": "⏳ بدون شهادة",
    "— Not issued": "— لم تصدر بعد",
    "🏦 Method:": "🏦 طريقة الدفع:",
    "All Methods": "جميع الطرق",
    "Payment Method": "طريقة الدفع",
    "In-Person": "حضوري (نقداً)",
    "🛠️ Website Maintenance Mode (Temporary Pause)": "🛠️ وضع صيانة الموقع (إيقاف مؤقت للتحديث)",
    "🟢 LIVE · OPEN TO VISITORS": "🟢 الموقع يعمل · متاح للزوار",
    "🟠 PAUSED · UNDER MAINTENANCE": "🟠 متوقف مؤقتاً · قيد الصيانة",
    "✏️ Customize Text / Image": "✏️ تخصيص النص / الصورة",
    "🛠️ Pause Website (Enable Maintenance)": "🛠️ إيقاف الموقع مؤقتاً (تفعيل الصيانة)",
    "🟢 Resume Live Website Now →": "🟢 إعادة تشغيل الموقع الآن ←",
    "Maintenance Heading": "عنوان صفحة الصيانة",
    "Replace Maintenance Illustration (Optional)": "استبدال صورة الصيانة (اختياري)",
    "Message Shown to Visitors": "الرسالة التي تظهر للزوار",
    "Keep Maintenance Mode Active": "إبقاء وضع الصيانة مفعّلاً",
    "Save Maintenance Settings ✓": "حفظ إعدادات الصيانة ✓",
    "🗑 Delete Template": "🗑 حذف النموذج",
    "Manage Study Formats & Starting Cards (Online, In-Class, Live, Start A0, Take Test)": "إدارة بطاقات أنظمة الدراسة ونقاط البداية (أونلاين، حضوري، مباشر، ابدأ من الصفر، الاختبار)",
    "Change photos, titles, badges, descriptions, and button labels for Online, In-Class, Live, Start from the Beginning, Take a Test, Individual, and Group cards.": "تغيير الصور والعناوين والشارات والأوصاف وأزرار بطاقات الأونلاين والحضوري والمباشر والبدء من الصفر والاختبار والفردي والمجموعات.",
    "Manage Terms of Service & Privacy Policy": "إدارة شروط الاستخدام وسياسة الخصوصية",
    "Edit the bilingual (English & Arabic) Terms of Service & Privacy Policy page (Algerian Law 18-05 & 18-07).": "تعديل صفحة شروط الاستخدام وسياسة الخصوصية باللغتين الإنجليزية والعربية (القانون الجزائري 18-05 و 18-07).",
    "🖼️ Admin · Complete Study Format & Starting Cards Studio": "🖼️ الإدارة · استوديو بطاقات أنظمة الدراسة ونقاط البداية",
    "Manage Online, In-Class, Live & Starting Point Cards": "إدارة بطاقات الأونلاين والحضوري والمباشر ونقاط البداية",
    "1. STUDY FORMAT CARDS (ONLINE · IN-CLASS · LIVE)": "1. بطاقات أنظمة الدراسة (أونلاين · حضوري · مباشر)",
    "Edit Online, In-Class & Live Cards (Images & Content)": "تعديل بطاقات الأونلاين والحضوري والمباشر (الصور والمحتوى)",
    "2. STARTING POINT CARDS (START FROM BEGINNING · TAKE A TEST)": "2. بطاقات نقطة البداية (البدء من الصفر · اجتياز الاختبار)",
    "Edit \"Start from the Beginning\" & \"Start by Taking a Test\" Cards": "تعديل بطاقتي 'ابدأ من البداية' و 'ابدأ باجتياز الاختبار'",
    "3. CLASS STYLE CARDS (INDIVIDUAL 1-TO-1 · GROUP CLASSES)": "3. بطاقات نوع الصف (فردي 1-to-1 · مجموعات)",
    "Edit Individual & Group Cards (In-Class & Live)": "تعديل بطاقات الدروس الفردية والمجموعات (حضوري ومباشر)",
    "Card Title *": "عنوان البطاقة *",
    "Card Description *": "وصف البطاقة *",
    "Feature Bullet Points (One per line)": "نقاط المميزات (نقطة في كل سطر)",
    "Checkmark Bullet Points (One per line)": "نقاط المميزات بعلامة صح (نقطة في كل سطر)",
    "Bullet Points (One per line)": "النقاط الفرعية (نقطة في كل سطر)",
    "Button / Call-to-Action Label": "نص زر البطاقة",
    "Button Text": "نص الزر",
    "↺ Reset Default Photo": "↺ استعادة الصورة الافتراضية",
    "Upload New Card Photo (JPG, PNG, WEBP)": "رفع صورة جديدة للبطاقة (JPG, PNG, WEBP)",
    "All Online Courses": "جميع الدورات الأونلاين",
    "Add Online Course": "إضافة دورة أونلاين جديدة",
    "Edit Online Course": "تعديل الدورة الأونلاين",
    "Course title *": "عنوان الدورة *",
    "Student category *": "فئة الطلاب *",
    "Minimum course level (from this level & above) *": "المستوى الأدنى المطلوب للدورة (من هذا المستوى فما فوق) *",
    "Upload Course Card Cover Image (JPG, PNG, WEBP)": "رفع صورة غلاف بطاقة الدورة (JPG, PNG, WEBP)",
    "Publish Online Course": "نشر الدورة الأونلاين",
    "Manage Chapters & Lessons": "إدارة الفصول والدروس",
    "Add a New Chapter": "إضافة فصل جديد",
    "Chapter Title *": "عنوان الفصل *",
    "Add Chapter →": "إضافة الفصل ←",
    "Edit Chapter": "تعديل الفصل",
    "Delete Chapter": "حذف الفصل",
    "Edit Lesson": "تعديل الدرس",
    "Lesson Title *": "عنوان الدرس *",
    "Duration (minutes)": "المدة (بالدقائق)",
    "Duration (mins)": "المدة (دقيقة)",
    "Add Lesson →": "إضافة الدرس ←",
    "Preview Learning Room ↗": "معاينة قاعة التعلم ↗",
    "All Groups & Schedules": "جميع الأفواج والمواعيد",
    "Add a New Group / Schedule": "إضافة فوج / موعد جديد",
    "Edit Group Schedule": "تعديل موعد الفوج",
    "Create Group Schedule →": "إنشاء موعد الفوج ←",
    "Save Group Schedule ✓": "حفظ موعد الفوج ✓",
    "Edit / Meet Link": "تعديل / رابط Meet",
    "Existing category cards": "بطاقات الفئات الحالية",
    "Add a custom category & details page": "إضافة فئة مخصصة وصفحة تفاصيلها",
    "Edit category & details page": "تعديل الفئة وصفحة تفاصيلها",
    "Add Category": "إضافة الفئة",
    "View Details Page ↗": "عرض صفحة التفاصيل ↗",
    "In-Class · Individual image (optional)": "صورة الحضوري · الفردي (اختياري)",
    "In-Class · Group image (optional)": "صورة الحضوري · المجموعات (اختياري)",
    "Delete this item?": "هل تريد حذف هذا العنصر؟",
    "Keep item": "إلغاء والاحتفاظ",
    "Yes, delete": "نعم، احذف نهائياً",
    "ELI ADMINISTRATION · SECURITY CHECK": "إدارة معهد إيلي · تأكيد الأمان",
    "Are you sure you want to delete this item? This action will take effect immediately.": "هل أنت متأكد من رغبتك في حذف هذا العنصر؟ سيتم تنفيذ الحذف نهائياً.",
    "Please verify that you selected the right item before confirming.": "يرجى التأكد من اختيار العنصر الصحيح قبل تأكيد الحذف."
  });

  
  Object.assign(AR_DICT, {
    // Public Pages, Hero, Home, About, Contact, Courses, Test, Student & Teacher Hubs
    "ELI Institute": "معهد إيلي (ELI)",
    "ELI Institute (Biskra)": "معهد إيلي (بسكرة)",
    "ELI Institute (General)": "معهد إيلي (عام)",
    "ELI Institute (English Language Institute — Elibiskra)": "معهد إيلي لتعليم اللغة الإنجليزية (ELI Institute — بسكرة)",
    "ELI Institute Biskra — English Beyond Imagination": "معهد إيلي بسكرة — إنجليزية تفوق الخيال",
    "ELI Institute Certificate of Achievement": "شهادة إنجاز رسمية من معهد إيلي",
    "ELI Institute · Placement Test Bank": "معهد إيلي · بنك أسئلة اختبار تحديد المستوى",
    "ELI Institute · Placement Test Question Editor": "معهد إيلي · محرر أسئلة اختبار تحديد المستوى",
    "ELI Institute · Staff": "معهد إيلي · طاقم الإدارة والأساتذة",
    "ELI Portal": "بوابة معهد إيلي",
    "Contact ELI": "تواصل مع معهد إيلي",
    "Contact ELI Administration →": "التواصل مع إدارة معهد إيلي ←",
    "Contact ELI Institute": "تواصل مع معهد إيلي",
    "Contact ELI for details": "تواصل مع معهد إيلي للتفاصيل",
    "Contact Us Settings": "إعدادات صفحة اتصل بنا",
    "Need urgent assistance?": "هل تحتاج إلى مساعدة عاجلة؟",
    "Direct guidance from ELI Institute Biskra · We will contact you shortly.": "توجيه مباشر من معهد إيلي بسكرة · سنتواصل معك في أقرب وقت.",
    "Our Teaching Method (short explanation)": "منهجيتنا التعليمية (شرح مختصر)",
    "Overview": "نظرة عامة",
    "Curriculum": "المنهاج الدراسي",
    "Footer": "تذييل الصفحة (Footer)",
    "Footer Program Selection Section": "قسم اختيار البرامج في تذييل الصفحة",
    "Footer Section Main Headline": "العنوان الرئيسي لقسم التذييل",
    "Footer Section Subtitle": "الوصف الفرعي لقسم التذييل",
    "Footer Section Top Badge": "الشارة العلوية لقسم التذييل",
    "New to ELI?": "جديد في معهد إيلي؟",
    "Welcome back": "مرحباً بعودتك",
    "Hello": "مرحباً",
    "Log In →": "تسجيل الدخول ←",
    "Log in with your username and password to access your account.": "سجّل الدخول باسم المستخدم وكلمة المرور للوصول إلى حسابك.",
    "Username or Email": "اسم المستخدم أو البريد الإلكتروني",
    "Account Username": "اسم مستخدم الحساب",
    "Confirm Password *": "تأكيد كلمة المرور *",
    "Full name *": "الاسم الكامل *",
    "Phone number *": "رقم الهاتف *",
    "Email address *": "البريد الإلكتروني *",
    "Email address (optional)": "البريد الإلكتروني (اختياري)",
    "Email is optional": "البريد الإلكتروني اختياري",
    "Notes (optional)": "ملاحظات (اختياري)",
    "My Dashboard →": "لوحة التحكم الخاصة بي ←",
    "Go to My Dashboard": "الانتقال إلى لوحة التحكم",
    "My Student Account": "حساب الطالب الخاص بي",
    "Signed in to your ELI student account.": "تم تسجيل الدخول إلى حسابك الطلابي في معهد إيلي.",
    "You are currently signed in to your student account.": "أنت مسجل الدخول حالياً في حساب الطالب الخاص بك.",
    "Open My Student Page ↗": "فتح صفحتي الطلابية ↗",
    "Open My Online Course →": "فتح دورتي الأونلاين ←",
    "Open Live Course Room →": "فتح قاعة الدرس المباشر ←",
    "Open Instructor Hub →": "فتح صفحة الأستاذ ←",
    "Open Elibiskra Location ↗": "فتح موقع معهد إيلي بسكرة على الخريطة ↗",
    "📍 Or Visit ELI Institute Biskra in Person:": "📍 أو تفضل بزيارة معهد إيلي بسكرة شخصياً:",

    // Study Journey, Formats, Starting Points, Individual vs Group & Courses
    "Choose how you want to learn": "اختر طريقة التعلم التي تناسبك",
    "Select a study format to explore the available learning options.": "اختر نظام الدراسة لاستكشاف خيارات التعلم المتاحة.",
    "Choose how you want to start": "اختر نقطة البداية المناسبة لك",
    "Choose your starting point": "اختر نقطة البداية",
    "Choose Your Class Type": "اختر نوع الصف الدراسي",
    "Choose your learning style": "اختر أسلوب التعلم الخاص بك",
    "Select individual lessons or learn together in a group.": "اختر الدروس الفردية (1-to-1) أو التعلم ضمن مجموعة.",
    "Choose the learning arrangement that suits you. Individual and Group options have separate schedules.": "اختر نظام الدراسة الذي يناسبك. للدروس الفردية والمجموعات جداول مواعيد منفصلة.",
    "Choose Individual →": "اختر الدراسة الفردية ←",
    "Choose Group →": "اختر الدراسة ضمن مجموعة ←",
    "Start From the Beginning": "ابدأ من البداية (A0)",
    "Start from the Beginning": "ابدأ من البداية",
    "Start from the beginning": "ابدأ من البداية",
    "Start by Taking a Test": "ابدأ باجتياز اختبار تحديد المستوى",
    "Take a Test": "اجتياز الاختبار",
    "Take the Test →": "ابدأ الاختبار الآن ←",
    "Take Placement Test →": "اجتياز اختبار تحديد المستوى ←",
    "No prior English knowledge or test required": "لا يتطلب معرفة مسبقة باللغة الإنجليزية أو اجتياز اختبار",
    "Instant English level result (A0 to C1)": "نتيجة فورية لمستواك في الإنجليزية (من A0 إلى C1)",
    "Recommends your exact level from A0 to C1": "يحدد مستواك الدقيق من A0 إلى C1",
    "Assesses Reading, Grammar, Listening & Speaking": "يقيّم مهارات القراءة، القواعد، الاستماع والمحادثة",
    "Complete the ELI placement test and see the courses available for your recommended level.": "أكمل اختبار تحديد المستوى لمعهد إيلي واطّلع على الدورات المتاحة لمستواك.",
    "Complete the ELI placement test and unlock the courses available for your recommended level.": "أكمل اختبار تحديد المستوى لمعهد إيلي لفتح الدورات المتاحة لمستواك.",
    "Find your current level and see the courses or schedules available for you.": "اكتشف مستواك الحالي واطّلع على الدورات والمواعيد المتاحة لك.",
    "Click your age category card below, then press": "انقر على بطاقة فئتك العمرية أدناه، ثم اضغط على",
    "Start your learning journey from A0. Available courses or schedules will appear here when the administrator adds them.": "ابدأ رحلتك التعليمية من المستوى التمهيدي A0. ستظهر الدورات والمواعيد المتاحة هنا فور إضافتها.",
    "Start from the first level currently available:": "ابدأ من المستوى الأول المتاح حالياً:",
    "Showing options available at": "عرض الخيارات المتاحة في مستوى",
    "Select the Study Format (": "اختر نظام الدراسة (",
    "— Online is always available), Class Style (": "— نظام الأونلاين متاح دائماً)، نوع الصف (",
    "), Age Category, Level (": ")، الفئة العمرية، المستوى (",
    "), and Group #.": ")، ورقم الفوج.",
    "← Back": "→ رجوع",
    "← Back to Home": "→ العودة إلى الرئيسية",
    "← Back to Online Courses": "→ العودة إلى الدورات الأونلاين",
    "← Change class type": "→ تغيير نوع الصف",
    "← Change study format": "→ تغيير نظام الدراسة",
    "Back to learning options": "العودة إلى خيارات التعلم",
    "Choose your path & enroll": "اختر مسارك وسجّل الآن",
    "Choose a course to register": "اختر الدورة للتسجيل",
    "Choose category": "اختر الفئة",
    "Choose category first": "اختر الفئة أولاً",
    "Choose minimum level": "اختر المستوى الأدنى",
    "Choose question group": "اختر مجموعة الأسئلة",
    "Current Level:": "المستوى الحالي:",
    "Minimum Level": "المستوى الأدنى",
    "Minimum Required Level": "المستوى الأدنى المطلوب",
    "VIP 1-to-1": "دروس فردية خاصة (VIP 1-to-1)",
    "Individual": "فردي (1-to-1)",
    "Individual / Group": "فردي / مجموعات",
    "Individual 1-to-1 (Fixed 1 Student)": "فردي 1-to-1 (طالب واحد فقط)",
    "In-Class (Face-to-Face at Biskra)": "حضوري (في مقر المعهد ببسكرة)",
    "Live Online (via Google Meet)": "مباشر أونلاين (عبر Google Meet)",
    "In-Class Only": "حضوري فقط",
    "Live Only": "مباشر فقط",
    "🇬🇧 English Only": "🇬🇧 باللغة الإنجليزية فقط",
    "🎥 Live Online Only": "🎥 مباشر أونلاين فقط",
    "🏫 In-Class Only": "🏫 حضوري في المعهد فقط",
    "💻 ONLINE COURSE": "💻 دورة أونلاين مسجلة",
    "Online English Course": "دورة لغة إنجليزية أونلاين",
    "Online Course Registration": "التسجيل في دورة أونلاين",
    "Online Course Schedule": "برنامج الدورة الأونلاين",
    "Instant Enrollment · 24/7 Self-Paced Access": "تسجيل فوري · وصول للدروس على مدار الساعة 24/7",
    "Online courses are being prepared": "جاري تحضير الدورات الأونلاين",
    "No online courses have been added yet.": "لم تتم إضافة دورات أونلاين بعد.",
    "No available schedules for this selection yet": "لا توجد مواعيد متاحة لهذا الاختيار حالياً",
    "No matching options yet": "لا توجد خيارات مطابقة حالياً",
    "No schedules have been added yet.": "لم تتم إضافة جداول مواعيد بعد.",
    "The administrator has not added any options for this level and learning path.": "لم تقم الإدارة بإضافة خيارات لهذا المستوى والمسار التعليمي بعد.",
    "We are preparing new workshops, speaking clubs, and course announcements at ELI Institute. Follow our Instagram or explore our courses while you wait.": "نحن نحضّر لورشات عمل ونوادي محادثة وإعلانات دورات جديدة في معهد إيلي. تابع صفحتنا على إنستغرام أو تصفح دوراتنا.",

    // Placement Test & Questions
    "Adults Test": "اختبار الكبار (Adults)",
    "Teens Test": "اختبار المراهقين (Teens)",
    "Kids Test": "اختبار الأطفال (Kids)",
    "Grammar": "القواعد (Grammar)",
    "Vocabulary": "المفردات (Vocabulary)",
    "Listening Audio": "تسجيل الاستماع الصوتي",
    "Listening · Audio library": "الاستماع · مكتبة التسجيلات الصوتية",
    "Speaking · Keyword assessment": "المحادثة · تقييم الكلمات المفتاحية",
    "Speaking Topic & Keywords": "موضوع المحادثة والكلمات المفتاحية",
    "Speaking prompt": "سؤال / موضوع المحادثة",
    "Speaking topic / prompt": "موضوع التحدث والمحادثة",
    "Keywords (comma-separated)": "الكلمات المفتاحية (مفصولة بفاصلة)",
    "Minimum matching keywords": "الحد الأدنى للكلمات المفتاحية المطابقة",
    "Question text": "نص السؤال",
    "Question type": "نوع السؤال",
    "Question for this audio": "السؤال الخاص بهذا التسجيل الصوتي",
    "Answer options": "خيارات الإجابة",
    "Correct answer": "الإجابة الصحيحة",
    "Points": "النقاط",
    "Upload Listening Audio": "رفع ملف صوتي للاستماع",
    "Audio file attached:": "ملف صوتي مرفق:",
    "Audio saved": "تم حفظ الصوت",
    "No audio saved yet": "لم يتم حفظ أي ملف صوتي بعد",
    "Choose an MP3 or WAV file to preview it first.": "اختر ملف MP3 أو WAV لمعاينته أولاً.",
    "Preview selected audio — listen before saving": "معاينة الصوت المختار — استمع قبل الحفظ",
    "Save Audio ✓": "حفظ الصوت ✓",
    "Delete Audio": "حذف الصوت",
    "Download Audio": "تحميل الصوت",
    "Save Question ✓": "حفظ السؤال ✓",
    "Save All Listening Questions ✓": "حفظ جميع أسئلة الاستماع ✓",
    "Remove question": "حذف السؤال",
    "＋ Add Audio": "＋ إضافة تسجيل صوتي",
    "＋ Add Question": "＋ إضافة سؤال",
    "Manage Placement Test Questions": "إدارة أسئلة اختبار تحديد المستوى",
    "Select the student age group (Adults, Teens, or Kids), then open Reading/Grammar/Vocabulary, Listening, or Speaking to edit, add, or remove questions.": "اختر الفئة العمرية للطلاب (كبار، مراهقين، أو أطفال)، ثم افتح قسم القراءة والقواعد، الاستماع، أو المحادثة لتعديل الأسئلة أو إضافتها أو حذفها.",
    "Click any section below to view, edit, add, or remove questions for": "انقر على أي قسم أدناه لعرض أو تعديل أو إضافة أو حذف الأسئلة لـ",
    "Each audio has exactly one question. Edit its question and answer choices, choose the correct answer, then upload or replace the recording. Add as many audio/question pairs as your test needs.": "لكل تسجيل صوتي سؤال واحد. عدّل السؤال وخيارات الإجابة واختر الإجابة الصحيحة، ثم ارفع التسجيل الصوتي أو استبدله.",
    "No listening questions found": "لم يتم العثور على أسئلة استماع",
    "There are no listening question slots for this student group yet, so there is nowhere to attach an audio recording.": "لا توجد خانات أسئلة استماع لهذه الفئة بعد.",

    // Student & Teacher Portals, Payment Status & Certificates
    "Paid — Course Unlocked": "مدفوع — الدورة مفعّلة ومفتوحة",
    "Not Paid — Course Locked": "غير مدفوع — الدورة مقفلة بانتظار التأكيد",
    "🔓 Open Course Videos →": "🔓 فتح فيديوهات الدورة ←",
    "💳 Complete Payment Online →": "💳 إتمام الدفع أونلاين ←",
    "🎓 100% Completed!": "🎓 مكتمل بنسبة 100%!",
    "You have completed 100% of": "لقد أتممت بنجاح 100% من",
    "Google Meet": "منصة Google Meet",
    "Google Meet Link": "رابط Google Meet",
    "Google Meet Live Link": "رابط البث المباشر Google Meet",
    "Google Meet Live Link Ready!": "رابط الحصة المباشرة على Google Meet جاهز!",
    "Join Meet ↗": "انضم للحصة الآن ↗",
    "Meet Link Active ↗": "الرابط مفعّل ↗",
    "Your Google Meet link for": "رابط Google Meet الخاص بك لدورة",
    "is now ready:": "أصبح جاهزاً الآن:",
    "Message from ELI Administration": "رسالة من إدارة معهد إيلي",
    "Registration received ✓": "تم استلام طلب التسجيل ✓",
    "✦ Seat Reserved · In-Person Payment": "✦ تم حجز المقعد · الدفع حضورياً في المعهد",
    "We have saved your place on the waiting list for": "تم تسجيل اسمك في قائمة الانتظار بنجاح لـ",
    "Your payment for": "عملية الدفع الخاصة بك لـ",
    "Your registration for": "طلب تسجيلك في",
    "Your Online Course is Now Unlocked!": "تم تفعيل دورتك الأونلاين بنجاح!",
    "Your Program Inquiry is Confirmed!": "تم تأكيد استفسارك حول البرنامج!",
    "Print ELI Certificate": "طباعة شهادة معهد إيلي",
    "PDF Certificate": "شهادة PDF",
    "Click the button below to download your official signed certificate:": "اضغط على الزر أدناه لتحميل شهادتك الرسمية الموقعة والمختومة:",
    "Click the button below to download your print-ready": "اضغط على الزر أدناه لتحميل نسختك الجاهزة للطباعة",
    "We are proud to present your official": "يسعدنا أن نقدم لك شهادتك الرسمية",
    "👨‍🏫 ELI TEACHER WORKSPACE": "👨‍🏫 مساحة عمل الأستاذ — معهد إيلي",
    "Open Group": "فتح الفوج",
    "Students can view your Telegram group, QR code, class announcements, and study links on your public page.": "يمكن للطلاب الاطلاع على مجموعة تيليغرام، رمز QR، إعلانات القسم، وروابط الدراسة في صفحتك العامة.",

    // Admin Dashboard, Schedules, Courses, Categories, Reviews, Settings
    "ADMIN": "الإدارة",
    "AGE GROUP:": "الفئة العمرية:",
    "SECTION:": "القسم:",
    "STEP 1 · CHOOSE AGE GROUP": "الخطوة 1 · اختر الفئة العمرية",
    "All Categories (Adults, Teens, Kids)": "جميع الفئات (كبار، مراهقين، أطفال)",
    "All Formats": "جميع الأنظمة",
    "All caught up!": "لا توجد إشعارات جديدة — كل شيء محدّث!",
    "Requests waiting for review": "طلبات بانتظار المراجعة",
    "Payment Approvals": "تأكيدات الدفع",
    "Awaiting review": "بانتظار المراجعة",
    "There are no payment requests waiting for review.": "لا توجد طلبات دفع بانتظار المراجعة حالياً.",
    "✓ Approve": "✓ قبول وتفعيل",
    "✕ Reject": "✕ رفض",
    "✕ Cancel Edit": "✕ إلغاء التعديل",
    "▲ Up": "▲ للأعلى",
    "▼ Down": "▼ للأسفل",
    "⏸ Paused": "⏸ متوقف مؤقتاً",
    "↺ Reset Default": "↺ استعادة الافتراضي",
    "Save": "حفظ",
    "Save Changes ✓": "حفظ التغييرات ✓",
    "Save Chapter ✓": "حفظ الفصل ✓",
    "Save Lesson Changes ✓": "حفظ تعديلات الدرس ✓",
    "Remove": "حذف",
    "Remove Video": "إزالة الفيديو",
    "No Video Yet": "لا يوجد فيديو بعد",
    "✓ Video Attached": "✓ تم إرفاق الفيديو",
    "✓ Video attached:": "✓ تم إرفاق الفيديو:",
    "No video added for this lesson yet.": "لم تتم إضافة فيديو لهذا الدرس بعد.",
    "No chapters created yet. Add your first chapter above.": "لم يتم إنشاء أي فصول بعد. أضف أول فصل أعلاه.",
    "No lessons in this chapter yet. Add your first lesson below.": "لا توجد دروس في هذا الفصل بعد. أضف أول درس أدناه.",
    "No lessons have been added to this course yet.": "لم تتم إضافة أي دروس لهذه الدورة بعد.",
    "No image": "لا توجد صورة",
    "Image attached": "تم إرفاق الصورة",
    "Download Image": "تحميل الصورة",
    "Active — visible to students": "نشط — ظاهر للطلاب",
    "Inactive — hidden from students": "غير نشط — مخفي عن الطلاب",
    "Visibility Status *": "حالة الظهور *",
    "Course Title *": "عنوان الدورة *",
    "Edit Chapter Title *": "تعديل عنوان الفصل *",
    "Belongs to Chapter": "ينتمي إلى الفصل",
    "Lesson Description / Notes": "وصف الدرس / ملاحظات",
    "Course Video — Paste a YouTube / Vimeo Link OR Upload a Video File (Any Size)": "فيديو الدرس — الصق رابط يوتيوب / فيميو أو ارفع ملف فيديو (بأي حجم)",
    "Video URL (YouTube, Vimeo, or MP4 link)": "رابط الفيديو (YouTube أو Vimeo أو رابط MP4)",
    "Video URL (YouTube, Vimeo, or direct MP4 link)": "رابط الفيديو (YouTube أو Vimeo أو رابط MP4 مباشر)",
    "Or Upload Video File (Any size · MP4/WebM)": "أو ارفع ملف فيديو (بأي حجم · MP4/WebM)",
    "Or Upload Video File Directly from Computer (MP4, WebM, MOV — Any Size)": "أو ارفع ملف فيديو مباشرة من جهازك (MP4, WebM, MOV — بأي حجم)",
    "Or Upload Video File from Device (MP4/WebM)": "أو ارفع ملف فيديو من الجهاز (MP4/WebM)",
    "Admin · Online learning library": "الإدارة · مكتبة التعلم الأونلاين",
    "Add, edit, hide, or delete courses, upload or download course card images, and manage all chapters and video lessons.": "إضافة أو تعديل أو إخفاء أو حذف الدورات، رفع أو تحميل صور البطاقات، وإدارة جميع الفصول والدروس المرئية.",
    "Group": "فوج",
    "Group #": "رقم الفوج",
    "Group Number (Group # in this Level) *": "رقم الفوج في هذا المستوى *",
    "Groups You Teach (Select 1 or more Groups)": "الأفواج التي تدرّسها (اختر فوجاً أو أكثر)",
    "Groups:": "الأفواج:",
    "Categories:": "الفئات:",
    "Category": "الفئة",
    "Schedule": "الموعد",
    "Schedule / Course": "الموعد / الدورة",
    "Schedule / Group Label *": "تسمية الفوج / الموعد *",
    "Lesson Type (Group or Individual) *": "نوع الصف (مجموعة أو فردي) *",
    "Class Days * (select all that apply)": "أيام الدراسة * (اختر كل ما ينطبق)",
    "Flexible Days": "أيام مرنة",
    "Start Date *": "تاريخ البداية *",
    "End Date": "تاريخ النهاية",
    "Start Time": "وقت البداية",
    "End Time": "وقت النهاية",
    "Classroom / Room Label": "رقم القاعة / المكان",
    "Teacher / Instructor": "الأستاذ / المدرّس",
    "Teacher / Platform": "الأستاذ / المنصة",
    "Seats": "المقاعد",
    "Seats (Min/Max)": "المقاعد (الأدنى / الأقصى)",
    "Minimum Students (Group) *": "الحد الأدنى للطلاب (للمجموعة) *",
    "Maximum Students / Seats (Group) *": "الحد الأقصى للطلاب / المقاعد (للمجموعة) *",
    "Google Meet Link (Live)": "رابط Google Meet (للحصص المباشرة)",
    "Google Meet Link (for Live Courses only — leave empty until you want to send it to students)": "رابط Google Meet (للدورات المباشرة فقط — اتركه فارغاً حتى ترغب بإرساله للطلاب)",
    "Open Manage Schedules →": "فتح إدارة المواعيد والأفواج ←",
    "Manage Courses Page Categories & Images →": "إدارة فئات وصور صفحة الدورات ←",
    "Button Label *": "نص الزر *",
    "Button Label Shown on Website *": "نص الزر الظاهر في الموقع *",
    "Card Image": "صورة البطاقة",
    "Card title *": "عنوان البطاقة *",
    "Category / Details Photo (JPG, PNG, WEBP)": "صورة الفئة / صفحة التفاصيل (JPG, PNG, WEBP)",
    "Checkmark Points (✓) — one point per line": "نقاط المميزات (✓) — نقطة في كل سطر",
    "Top Badge": "الشارة العلوية",
    "Top Pill Badge Text": "نص الشارة العلوية",
    "Subtitle": "العنوان الفرعي",
    "Description": "الوصف",
    "Details about course or category (Description)": "تفاصيل الدورة أو الفئة (الوصف)",
    "Destination (internal path)": "المسار الداخلي في الموقع",
    "View Details Page ↗": "عرض صفحة التفاصيل ↗",
    "Preview Footer Section ↗": "معاينة قسم التذييل ↗",
    "Preview Public Legal Page ↗": "معاينة صفحة الشروط والخصوصية ↗",
    "Resume Live Website": "إعادة تشغيل الموقع",
    "Under Maintenance": "قيد الصيانة",
    "1. Page Header Banner": "1. لافتة رأس الصفحة",
    "Main Page Title": "العنوان الرئيسي للصفحة",
    "English Terms of Service Heading": "عنوان شروط الاستخدام بالإنجليزية",
    "English Terms of Service Content (Law n° 18-05)": "محتوى شروط الاستخدام بالإنجليزية (القانون 18-05)",
    "English Privacy Policy Heading": "عنوان سياسة الخصوصية بالإنجليزية",
    "English Privacy Policy Content (Law n° 18-07)": "محتوى سياسة الخصوصية بالإنجليزية (القانون 18-07)",
    "Service Provider Identification:": "تعريف مقدم الخدمة:",
    "Institution:": "المؤسسة:",
    "Direct Phone:": "الهاتف المباشر:",
    "Official Email:": "البريد الإلكتروني الرسمي:",
    "Google Maps:": "خرائط جوجل:",
    "Phone Numbers:": "أرقام الهاتف:",
    "Email:": "البريد الإلكتروني:",
    "Name:": "الاسم:",
    "Phone:": "الهاتف:",
    "Course:": "الدورة:",
    "Submitted": "تاريخ الإرسال",
    "Current status": "الحالة الحالية",
    "Payment method": "طريقة الدفع",
    "Payment method:": "طريقة الدفع:",
    "Custom Price (DZD)": "سعر مخصص (د.ج)",
    "Original Price (Before Discount DZD)": "السعر الأصلي (قبل التخفيض بالدينار)",
    "Per-Session Price (VIP DZD)": "سعر الحصة الواحدة (للدروس الفردية د.ج)",
    "Price Per Session (For VIP / Optional DZD)": "سعر الحصة الواحدة (اختياري للدروس الفردية د.ج)",
    "Discount / Offer Note": "ملاحظة التخفيض / العرض",
    "DZD": "د.ج",
    "DEFAULT SYSTEM EVENT TEMPLATES": "قوالب الإشعارات التلقائية الافتراضية",
    "On Schedule Registration": "عند التسجيل في فوج / موعد",
    "On Online Course Registration": "عند التسجيل في دورة أونلاين",
    "On Group Payment Approved": "عند تأكيد دفع الفوج",
    "On Online Payment Approved": "عند تأكيد دفع الدورة الأونلاين",
    "On Google Meet Link Ready": "عند جاهزية رابط Google Meet",
    "Email Subject *": "عنوان البريد الإلكتروني *",
    "Automatic Email Subject *": "عنوان البريد الإلكتروني التلقائي *",
    "Automatic Email Message Sent When Visitor Selects This Option *": "رسالة البريد التلقائية المرسلة عند اختيار الزائر لهذا البرنامج *",
    "Option Internal Name *": "الاسم الداخلي للخيار *",
    "Option Title *": "عنوان الخيار *",
    "➕ Add a New Program Option to Footer": "➕ إضافة خيار برنامج جديد إلى تذييل الصفحة",
    "🎓 Show Program Selection Box in Footer (Uncheck to Hide)": "🎓 إظهار مربع اختيار البرامج في التذييل (ألغِ التحديد للإخفاء)",
    "🗑 Delete Option": "🗑 حذف الخيار",
    "🚀 Send / Save Custom Email Campaign ✓": "🚀 إرسال / حفظ حملة البريد المخصصة ✓",
    "View Event →": "عرض الفعالية ←",
    "Create announcements, upload event posters or videos directly from your computer, or paste YouTube / Vimeo / Instagram links.": "أنشئ إعلانات، وارفع ملصقات أو فيديوهات الفعاليات مباشرة من جهازك، أو الصق روابط يوتيوب وفيميو وإنستغرام.",
    "Empty by default. Upload your own image when ready.": "فارغ افتراضياً. ارفع صورتك الخاصة عندما تكون جاهزاً.",
    "Or enter an existing static path (optional):": "أو أدخل مسار ملف موجود (اختياري):",
    "Leave this field blank": "اترك هذا الحقل فارغاً",
    "Leave the default value if you're unsure.": "اترك القيمة الافتراضية إذا لم تكن متأكداً.",
    "Google App Password": "كلمة مرور تطبيقات جوجل (App Password)",
    "Printed above": "تُطبع فوق خانة",
    "Printed on the right as": "تُطبع على اليمين بصيغة",
    "on the bottom right": "في أسفل اليمين",
    "🎓 Level Text (after \"For holding an ...\") *": "🎓 نص المستوى (بعد عبارة \"For holding an ...\") *",
    "📘 Program Title (after \"Level in ...\") *": "📘 عنوان البرنامج (بعد عبارة \"Level in ...\") *",
    "🛡️ Anti-Robot Check: What is": "🛡️ التحقق الأمني: كم يساوي",
    "No students on the Waiting List right now. Click": "لا يوجد طلاب في قائمة الانتظار حالياً. اضغط على",
    "No teachers registered yet. Click": "لا يوجد أساتذة مسجلون بعد. اضغط على",
    "No certificates saved yet. Fill in the form above and click": "لم يتم حفظ أي شهادات بعد. املأ النموذج أعلاه واضغط على",
    "Share your experience or see how other learners rated this online course.": "شارك تجربتك أو اطّلع على تقييمات المتعلمين الآخرين لهذه الدورة.",
    "Use the form on the left to leave the first star rating and comment for this program.": "استخدم النموذج على اليسار لإضافة أول تقييم وتعليق لهذا البرنامج.",
    "Messages submitted by students and parents through the \"Send Us a Quick Inquiry\" form on the Contact Us page.": "الرسائل المرسلة من الطلاب وأولياء الأمور عبر نموذج \"أرسل لنا استفساراً سريعاً\" في صفحة اتصل بنا.",
    "Review new online course registrations. Once you approve or reject a request, it will leave this waiting list while its status remains saved in the student registrations list.": "راجع طلبات التسجيل الجديدة في الدورات الأونلاين. بمجرد قبول أو رفض الطلب سيغادر قائمة الانتظار مع بقاء حالته محفوظة في قائمة الطلاب.",
    "When you add or update this Google Meet link, students enrolled in this Live Group automatically see it in their Course Details page and receive an instant notification in their Chat Box and Email.": "عند إضافة أو تحديث رابط Google Meet، سيظهر تلقائياً للطلاب المسجلين في هذا الفوج المباشر ويصلهم إشعار فوري في صندوق الدردشة والبريد الإلكتروني.",
    "For Group classes, set both minimum and maximum seats. For Individual (1-to-1), seats are locked to 1.": "للصفوف الجماعية، حدد الحد الأدنى والأقصى للمقاعد. للدروس الفردية (1-to-1)، يُثبّت العدد على طالب واحد.",
    "Each time slot is a Group. Set 1 for Group 01, 2 for Group 02, etc. (or leave blank to auto-number).": "كل توقيت يمثل فوجاً دراسياً. ضع 1 للفوج 01، و 2 للفوج 02، وهكذا (أو اتركه فارغاً للترقيم التلقائي).",
    "Show \"Start from the Beginning (A0)\" option (when Minimum Level is A0)": "إظهار خيار \"ابدأ من البداية (A0)\" (عندما يكون المستوى الأدنى A0)",
    "Show \"Start by Taking a Placement Test\" option": "إظهار خيار \"ابدأ باجتياز اختبار تحديد المستوى\"",
    "Show on the Courses page when visitors click Courses in the Header": "إظهار في صفحة الدورات عند ضغط الزوار على \"الدورات\" في القائمة العلوية",
    "Starting Page Options Control (After clicking \"Start Now\")": "التحكم في خيارات صفحة البداية (بعد الضغط على \"ابدأ الآن\")",
    "Customize every image, title, badge, description, bullet point, and button for": "خصّص كل صورة وعنوان وشارة ووصف ونقطة وزر لـ",
    "Customize every single detail on the public": "خصّص كل تفصيل في صفحة",
    "Customize the photos, titles, descriptions, and buttons when students choose between Individual (1-to-1) and Group classes.": "خصّص الصور والعناوين والأوصاف والأزرار عندما يختار الطلاب بين الدروس الفردية والمجموعات.",
    "Replace the photos, titles, badges, descriptions, bullet points, and buttons shown when students choose how to begin.": "استبدل الصور والعناوين والشارات والأوصاف والأزرار التي تظهر عندما يختار الطلاب كيفية البدء.",
    "Upload custom images for Adults, Teens, and Kids (or a shared image) and edit the titles, top badges, descriptions, bullet points, and button texts.": "ارفع صوراً مخصصة للكبار والمراهقين والأطفال (أو صورة مشتركة) وعدّل العناوين والشارات والأوصاف والأزرار.",
    "Edit the main Homepage Hero headlines and photo, customize the": "عدّل عناوين وصورة الواجهة الرئيسية، وخصّص",
    "Edit the three age-group cards or add custom categories. Control the": "عدّل بطاقات الفئات العمرية الثلاث أو أضف فئات مخصصة. تحكم في",
    "Manage these through schedules. Live schedules can include Zoom or Google Meet links.": "قم بإدارة ذلك عبر جداول المواعيد. يمكن أن تتضمن المواعيد المباشرة روابط Zoom أو Google Meet."
  });

  
  Object.assign(AR_DICT, {
    "👁️ Hide Teachers Table": "🙈 إخفاء جدول الأساتذة",
    "👁️ Show Teachers Table": "👁️ إظهار جدول الأساتذة",
    "🗑️ Delete Selected": "🗑️ حذف المحددة",
    "🔍 HEADER SEARCH BAR QUICK OPTIONS": "🔍 خيارات الوصول السريع في شريط البحث",
    "Manage Search Box Suggestions & Quick Access Pills": "إدارة اقتراحات وأزرار الوصول السريع في مربع البحث",
    "➕ Add New Search Box Option": "➕ إضافة خيار جديد إلى مربع البحث"
  });

  
  Object.assign(AR_DICT, {
    "A0 (Kids Starter)": "A0 (بداية الأطفال - Kids Starter)",
    "A1 (Kids 1)": "A1 (أطفال 1 - Kids 1)",
    "A2 (Kids 2)": "A2 (أطفال 2 - Kids 2)",
    "B1 (Kids 3)": "B1 (أطفال 3 - Kids 3)",
    "B2 (Kids 4)": "B2 (أطفال 4 - Kids 4)",
    "C1 (Kids 5)": "C1 (أطفال 5 - Kids 5)",
    "A0 (T1.1)": "A0 (مراهقين T1.1)",
    "A1 (T1)": "A1 (مراهقين T1)",
    "A2 (T2)": "A2 (مراهقين T2)",
    "B1 (T3)": "B1 (مراهقين T3)",
    "B2 (T4.1)": "B2 (مراهقين T4.1)",
    "C1 (T4)": "C1 (مراهقين T4)",
    "Registered User Accounts & Activity Control": "إدارة حسابات الأعضاء والنشاط وسجل الدخول",
    "Active Accounts": "الحسابات النشطة",
    "Suspended / Closed": "الحسابات الموقوفة / المغلقة",
    "View Student Dashboard ↗": "معاينة لوحة تحكم الطالب ↗",
    "Suspend Account": "إيقاف الحساب",
    "Activate Account": "تفعيل الحساب"
  });

  
  Object.assign(AR_DICT, {
    "🔑 Reset Password": "🔑 إعادة تعيين كلمة المرور",
    "Account Suspended by Administration": "تم إيقاف الحساب من طرف الإدارة",
    "Your account has been suspended by ELI Institute Administration. Please contact the administration desk to reactivate your account.": "تم إيقاف حسابك من طرف إدارة معهد إيلي. يرجى التواصل مع الإدارة لإعادة تفعيل حسابك.",
    "🔴 CLOSED / SUSPENDED": "🔴 مغلق / موقوف",
    "🟢 ACTIVE": "🟢 نشط",
    "🔓 Activate Account Now": "🔓 تفعيل الحساب الآن",
    "← Back to Admin Accounts": "→ العودة إلى حسابات الأعضاء"
  });

  
  Object.assign(AR_DICT, {
    "⚙️ Manage Account →": "⚙️ إدارة الحساب ←",
    "Footer Program Requests & Student Inquiries": "طلبات البرامج واستفسارات الطلاب من تذييل الصفحة",
    "Selected Program": "البرنامج المختار",
    "Manage User Account · Admin": "إدارة حساب العضو · الإدارة",
    "Status & Password Control": "التحكم في حالة الحساب وكلمة المرور",
    "Edit Account Holder Info": "تعديل بيانات صاحب الحساب",
    "🔑 Reset Student Password": "🔑 إعادة تعيين كلمة مرور الطالب",
    "Update Password ✓": "تحديث كلمة المرور ✓",
    "🔒 Suspend / Close This Account": "🔒 إيقاف / إغلاق هذا الحساب",
    "🔓 Reactivate This Account Now": "🔓 إعادة تفعيل هذا الحساب الآن",
    "🗑️ Permanently Delete Account": "🗑️ حذف الحساب نهائياً",
    "← Back to Accounts Table": "→ العودة إلى جدول الحسابات"
  });

  
  Object.assign(AR_DICT, {
    // Profile Menu & Navigation Subtitles
    "All students, groups & waiting list": "جميع الطلاب والأفواج وقائمة الانتظار",
    "Design, print & email student certificates": "تصميم وطباعة وإرسال شهادات الطلاب",
    "Add/edit group numbers & times": "إضافة وتعديل أرقام الأفواج والمواعيد",
    "Courses, chapters & video lessons": "الدورات والفصول والدروس المرئية",
    "Adults, Teens, Kids & custom cards": "بطاقات الكبار والمراهقين والأطفال والفئات المخصصة",
    "Address, phones, map, FAQs & inquiries": "العنوان وأرقام الهاتف والخريطة والأسئلة الشائعة",
    "Edit bilingual legal & privacy page": "تعديل صفحة الشروط وسياسة الخصوصية ثنائية اللغة",
    "Edit Hero, About ELI & Footer offers": "تعديل الواجهة الرئيسية ومن نحن وبرامج التذييل",
    "Control & edit all student notifications": "التحكم في جميع إشعارات ورسائل الطلاب",
    "Groups, students & live links": "الأفواج والطلاب وروابط البث المباشر",
    "Manage Contact Us & FAQs": "إدارة صفحة اتصل بنا والأسئلة الشائعة",
    "Manage About & Site Texts": "إدارة صفحة من نحن ونصوص الموقع",
    "Manage Automated Messages & Emails": "إدارة الرسائل والإيميلات التلقائية",
    "Manage Course Categories": "إدارة فئات الدورات",
    "Manage Groups & Schedules": "إدارة الأفواج والمواعيد",
    "Manage Online Courses": "إدارة الدورات الأونلاين",
    "Manage Placement Test Questions": "إدارة أسئلة اختبار تحديد المستوى",
    "Manage News & Events": "إدارة الأخبار والفعاليات",
    "Manage Student Reviews": "إدارة تقييمات الطلاب",
    "Manage Pricing & Chargily Gateway": "إدارة الأسعار وبوابة الدفع Chargily",
    "Edit Profile & Email": "تعديل الملف الشخصي والبريد الإلكتروني",
    "Edit your profile & email": "عدّل بيانات ملفك الشخصي وبريدك الإلكتروني",
    "My Student Profile": "ملفي الشخصي كطالب",
    "Login Credentials & Password Reset": "بيانات الدخول وإعادة تعيين كلمة المرور",

    // Admin Dashboard & Account Management
    "HIERARCHICAL STUDENT & GROUP MANAGEMENT": "الإدارة الهرمية للطلاب والأفواج",
    "Full Admin Controls": "أدوات تحكم الإدارة الكاملة",
    "Account Holder": "صاحب الحساب",
    "Account Created": "تاريخ إنشاء الحساب",
    "Last Website / Account Login": "آخر دخول للموقع / الحساب",
    "1. ACCOUNT STATUS & SECURITY": "1. حالة الحساب والأمان",
    "2. PROFILE DETAILS": "2. تفاصيل الملف الشخصي",
    "Manage User Account · Admin": "إدارة حساب العضو · الإدارة",
    "Status & Password Control": "التحكم في حالة الحساب وكلمة المرور",
    "Edit Account Holder Info": "تعديل بيانات صاحب الحساب",
    "🔑 Reset Student Password": "🔑 إعادة تعيين كلمة مرور الطالب",
    "Update Password ✓": "تحديث كلمة المرور ✓",
    "🔒 Suspend / Close This Account": "🔒 إيقاف / إغلاق هذا الحساب",
    "🔓 Reactivate This Account Now": "🔓 إعادة تفعيل هذا الحساب الآن",
    "🗑️ Permanently Delete Account": "🗑️ حذف الحساب نهائياً",
    "← Back to Accounts Table": "→ العودة إلى جدول الحسابات",
    "Manage Account": "إدارة الحساب",
    "Footer Program Requests & Student Inquiries": "طلبات البرامج واستفسارات الطلاب من تذييل الصفحة",
    "Selected Program": "البرنامج المختار",
    "Add Option →": "إضافة الخيار ←",
    "Direct Page Path (Optional)": "مسار الصفحة المباشر (اختياري)",
    "Button Label *": "نص الزر *",
    "Search Keyword (English or Arabic) *": "كلمة البحث المفتاحية (عربي أو إنجليزي) *",
    "Search Keyword *": "كلمة البحث المفتاحية *",
    "Visible": "ظاهر",

    // Placement Test & Hero Cards
    "Engaging picture-friendly vocabulary, short stories, listening & speaking.": "مفردات مصورة ممتعة، قصص قصيرة، استماع ومحادثة.",
    "Evaluates Reading, Grammar, Listening & Speaking": "يقيّم القراءة والقواعد والاستماع والمحادثة",
    "Assesses Reading, Grammar, Listening & Speaking": "يقيّم القراءة والقواعد والاستماع والمحادثة",
    "Discover your English level from A0 to C1.": "اكتشف مستواك في اللغة الإنجليزية من A0 إلى C1.",
    "Adults, Teens & Kids English courses (Online, In-Class & Live).": "دورات اللغة الإنجليزية للكبار والمراهقين والأطفال (أونلاين، حضوري ومباشر).",
    "Kids, Teens & Adults (A0–C1)": "أطفال، مراهقون وكبار (A0–C1)",
    "Kids (5–9)": "أطفال (5–9 سنوات)",
    "Teens (10–14)": "مراهقون (10–14 سنة)",
    "Adults (15+)": "كبار (15+ سنة)",
    "Kids / Teens / Adults": "أطفال / مراهقون / كبار",
    "Explore ELI Institute Programs": "استكشف برامج معهد إيلي",
    "HELP & INFO": "المساعدة والمعلومات",
    "Help & Contact": "المساعدة والاتصال",
    "Help & Location": "المساعدة والموقع",
    "Find Elibiskra & contact staff": "موقع معهد إيلي بسكرة والتواصل مع الإدارة",
    "Follow & Message Us": "تابعنا وتواصل معنا",
    "Google Maps": "خرائط جوجل",
    "Instagram": "إنستغرام",
    "Biskra, Algeria": "بسكرة، الجزائر",
    "Above Royal Furniture – 2nd Floor": "فوق الأثاث الملكي (Royal Furniture) – الطابق الثاني",
    "Air Algérie Lines – Dhalaa Street": "خطوط الجوية الجزائرية – شارع الضلعة",
    "9:00 AM – 8:00 PM": "من 9:00 صباحاً إلى 8:00 مساءً",

    // Course Details, Pricing, Certificate Studio, Curriculum & Schedules
    "Course Pricing & Chargily Gateway": "تسعير الدورات وبوابة الدفع Chargily",
    "Course Star Ratings & Reviews": "تقييمات وآراء الطلاب حول الدورة",
    "Course visibility & cover image": "حالة ظهور الدورة وصورة الغلاف",
    "Edit Course Info & Cover Image": "تعديل معلومات الدورة وصورة الغلاف",
    "Edit Chapters & Video Lessons →": "تعديل الفصول والدروس المرئية ←",
    "Chapters & Videos": "الفصول والفيديوهات",
    "Download PNG Image": "تحميل صورة PNG",
    "Download Print-Ready PDF": "تحميل ملف PDF جاهز للطباعة",
    "Certificate & RC #": "الشهادة ورقم RC",
    "Certificate & Student Information": "معلومات الشهادة والطالب",
    "Certificate Maker & Delivery Studio": "استوديو تصميم وإرسال الشهادات",
    "Certificate Maker & Studio": "استوديو الشهادات",
    "Level & Course": "المستوى والدورة",
    "Level & Course on Certificate": "المستوى والدورة في الشهادة",
    "Group # & Schedule": "رقم الفوج والموعد",
    "Group & Schedule": "الفوج والموعد",
    "Group / Schedule Time Slot (for In-Class & Live)": "الفوج / التوقيت الدراسي (للحضوري والمباشر)",
    "Group Class (Custom Min & Max Seats)": "صف جماعي (حد أدنى وأقصى للمقاعد)",
    "Days & Time": "الأيام والتوقيت",
    "Format & Type": "النظام والنوع",
    "Category & Level": "الفئة والمستوى",
    "Live & In-Class bookings": "حجوزات الدورات المباشرة والحضورية",
    "Email & Notification Settings": "إعدادات البريد الإلكتروني والإشعارات",
    "Email & SMTP Settings": "إعدادات البريد الإلكتروني و SMTP",
    "Edit Contact Us Channels, Address, Phones, Hours & Poster": "تعديل قنوات التواصل والعنوان والهواتف وساعات العمل والملصق",
    "Edit Adults, Teens, Kids & custom category cards, photos, minimum levels, and starting options.": "تعديل بطاقات الكبار والمراهقين والأطفال والفئات المخصصة والصور والمستويات.",
    "Edit Hero, About ELI & Footer offers": "تعديل الواجهة الرئيسية ومن نحن وبرامج التذييل",
    "Edit Individual & Group Cards (In-Class & Live)": "تعديل بطاقات الفردي والمجموعات (حضوري ومباشر)",
    "Edit Online, In-Class & Live Cards (Images & Content)": "تعديل بطاقات الأونلاين والحضوري والمباشر (الصور والمحتوى)",
    "Edit My Profile, Telegram & Class Announcements": "تعديل ملفي الشخصي وتيليغرام وإعلانات القسم",
    "Create Teacher Account & Enter →": "إنشاء حساب الأستاذ والدخول ←",
    "Complete the previous lesson 100% to unlock this lesson": "أكمل الدرس السابق بنسبة 100% لفتح هذا الدرس",
    "Click to move student to another Group": "انقر لنقل الطالب إلى فوج آخر",
    "Click to open or close notifications drawer": "انقر لفتح أو إغلاق قائمة الإشعارات",
    "Click to view or edit this certificate": "انقر لعرض أو تعديل هذه الشهادة",
    "Confirm Paid (buttons will hide afterward)": "تأكيد الدفع (ستختفي الأزرار بعد التأكيد)",
    "Confirm Not Paid (buttons will hide afterward)": "تأكيد عدم الدفع (ستختفي الأزرار بعد التأكيد)",

    // Split Sentence Fragments & Small Notes
    "All students, groups & waiting list": "جميع الطلاب والأفواج وقائمة الانتظار",
    "Every schedule time slot is a numbered": "كل توقيت دراسي يمثل",
    "Each course is assigned to one student category and a": "كل دورة مخصصة لفئة طلابية واحدة و",
    "Changes saved here update both the": "التغييرات المحفوظة هنا تُحدّث كلاً من",
    "If set to": "إذا تم ضبطه على",
    "Level in": "مستوى في",
    "December 1, 2026": "1 ديسمبر 2026",
    "December 30, 2026": "30 ديسمبر 2026",
    "0 = Default": "0 = الافتراضي",
    "0 = Hide": "0 = إخفاء",
    "0 = Hide monthly": "0 = إخفاء الشهري",
    "0 = Hide per-session": "0 = إخفاء سعر الحصة",
    "0 = No discount": "0 = بدون تخفيض",
    "1. Course Prices & Discounts (DZD)": "1. أسعار الدورات والتخفيضات (د.ج)",
    "1. Header Teacher Icon Visibility & Default Permissions": "1. ظهور أيقونة الأستاذ في الشريط العلوي والصلاحيات الافتراضية",
    "1. Message Title & When to Send (Delivery Timing)": "1. عنوان الرسالة وتوقيت الإرسال",
    "1. Online, In-Class & Live Cards ↓": "1. بطاقات الأونلاين والحضوري والمباشر ↓",
    "2. Add Teacher Manually (Multi-Category, Multi-Group & Telegram)": "2. إضافة أستاذ يدوياً (متعدد الفئات والأفواج وتيليغرام)",
    "2. Campus Address & Google Maps Link": "2. عنوان المعهد ورابط خرائط جوجل",
    "2. English Version (Terms of Service & Privacy Policy)": "2. النسخة الإنجليزية (شروط الاستخدام وسياسة الخصوصية)",
    "2. Online Default Price & Optional Visa / International Currency Display": "2. السعر الافتراضي للأونلاين وخيار عرض Visa والعملات الدولية",
    "2. Start from Beginning & Take a Test ↓": "2. ابدأ من البداية واجتياز الاختبار ↓",
    "2. Who Should Receive This Message? (Target Audience & Filters)": "2. من يجب أن يستلم هذه الرسالة؟ (الفئة المستهدفة والفلاتر)",
    "3. Chargily Pay Gateway (Edahabia & CIB)": "3. بوابة الدفع Chargily Pay (الذهبية و CIB)",
    "3. Direct Phone Numbers, Email & Instagram": "3. أرقام الهاتف المباشرة والبريد وإنستغرام",
    "3. Email Subject, Message Content & Optional Chat Box Delivery": "3. موضوع الإيميل ومحتوى الرسالة وخيار الإرسال للدردشة",
    "3. Individual & Group Cards ↓": "3. بطاقات الفردي والمجموعات ↓",
    "3. Manage Footer Sections (Show / Hide & Customize Texts)": "3. إدارة أقسام تذييل الصفحة (إظهار / إخفاء وتخصيص النصوص)",
    "4. Filter by Group / Schedule Time Slot (In-Class & Live):": "4. التصفية حسب الفوج / التوقيت الدراسي (حضوري ومباشر):",
    "4. Opening Hours & Institute Poster Image": "4. ساعات العمل وصورة ملصق المعهد",
    "5. Requested Group & Schedule Time Slot *": "5. الفوج والتوقيت الدراسي المطلوب *",

    // Confirmation Dialogs
    "Clear all email logs?": "هل تريد مسح جميع سجلات البريد الصادر؟",
    "Clear all transaction logs?": "هل تريد مسح جميع سجلات المعاملات المالية؟",
    "Clear read notifications?": "هل تريد مسح الإشعارات المقروءة؟",
    "Delete all pending/failed transactions?": "هل تريد حذف جميع المعاملات المعلقة أو الفاشلة؟",
    "Delete current homepage video?": "هل تريد حذف فيديو الصفحة الرئيسية الحالي؟",
    "Delete from Waiting List?": "هل تريد الحذف من قائمة الانتظار؟",
    "Delete notification": "حذف الإشعار",
    "Delete search option?": "هل تريد حذف خيار البحث؟",
    "Delete selected notifications?": "هل تريد حذف الإشعارات المحددة؟",
    "Delete session": "حذف الدورة (Session)",
    "Delete student from group?": "هل تريد حذف الطالب من الفوج؟",
    "Delete this FAQ?": "هل تريد حذف هذا السؤال الشائع؟",
    "Delete this Listening question?": "هل تريد حذف سؤال الاستماع هذا؟",
    "Delete this audio recording?": "هل تريد حذف هذا التسجيل الصوتي؟",
    "Delete this category?": "هل تريد حذف هذه الفئة؟",
    "Delete this chapter?": "هل تريد حذف هذا الفصل؟",
    "Delete this course?": "هل تريد حذف هذه الدورة؟",
    "Delete this email log?": "هل تريد حذف سجل البريد هذا؟",
    "Delete this email template?": "هل تريد حذف قالب البريد هذا؟",
    "Delete this event?": "هل تريد حذف هذه الفعالية؟",
    "Delete this footer option?": "هل تريد حذف هذا الخيار من التذييل؟",
    "Delete this group schedule?": "هل تريد حذف موعد هذا الفوج؟",
    "Delete this inquiry?": "هل تريد حذف هذا الاستفسار؟",
    "Delete this lead?": "هل تريد حذف هذا الطلب؟",
    "Delete this lesson?": "هل تريد حذف هذا الدرس؟",
    "Delete this notification?": "هل تريد حذف هذا الإشعار؟",
    "Delete this review?": "هل تريد حذف هذا التقييم؟",
    "Delete this session?": "هل تريد حذف هذه الدورة (Session)؟",
    "Delete this student registration?": "هل تريد حذف تسجيل هذا الطالب؟",
    "Delete this teacher?": "هل تريد حذف حساب هذا الأستاذ؟",
    "Delete this transaction?": "هل تريد حذف هذه المعاملة المالية؟"
  });

  Object.assign(AR_PLACEHOLDERS, {
    "Email Address (for program info)": "البريد الإلكتروني (لاستلام تفاصيل البرنامج)",
    "Email address (for Google Meet links & updates) *": "البريد الإلكتروني (لروابط Google Meet والتحديثات) *",
    "Enter an email to test": "أدخل بريداً إلكترونياً للتجربة",
    "Enter first name": "أدخل الاسم الأول",
    "Enter last name": "أدخل اللقب",
    "Enter new password (min 6 chars)": "أدخل كلمة مرور جديدة (6 أحرف على الأقل)",
    "Enter your teacher username": "أدخل اسم مستخدم الأستاذ",
    "Enter your username or email": "أدخل اسم المستخدم أو البريد الإلكتروني",
    "Full Name (First Name & Last Name) in English": "الاسم الكامل (الاسم واللقب) بالإنجليزية",
    "Full Name in English (First & Last Name for Certificate) *": "الاسم الكامل بالإنجليزية (كما سيُطبع في الشهادة) *",
    "Leave blank to keep": "اتركه فارغاً للاحتفاظ بالحالي",
    "Leave empty for /search, or e.g. /courses": "اتركه فارغاً للبحث الشامل، أو مثلاً /courses",
    "Ask about schedules, fees, levels (A0–C1), or group vs. individual classes...": "اسأل عن المواعيد، الأسعار، المستويات (A0–C1)، أو الدروس الفردية والجماعية...",
    "Add any custom session (e.g. Summer Intensive 2026 / January 2027 Session)...": "أضف أي دورة مخصصة (مثلاً: دورة صيف 2026 / جانفي 2027)...",
    "Auto-generated from name/phone if blank": "يُنشأ تلقائياً من الاسم/الهاتف إذا تُرك فارغاً",
    "Auto-numbered (e.g. 1, 2, 3...)": "ترقيم تلقائي (مثلاً 1، 2، 3...)",
    "Additional groups (e.g. Group 07, Group 08)": "أفواج إضافية (مثلاً Group 07, Group 08)",
    "Extra groups (e.g. Group 07, Group 08)": "أفواج إضافية (مثلاً Group 07, Group 08)",
    "Default: eli123456": "الافتراضي: eli123456"
  });

  
  Object.assign(AR_DICT, {
    "🎧 Instant Audio Preview — Listen Before Saving": "🎧 معاينة صوتية فورية — استمع للتسجيل قبل الحفظ",
    "Choose an audio file (MP3 / WAV / M4A / OGG) to preview it before saving.": "اختر ملفاً صوتياً (MP3 / WAV / M4A / OGG) للاستماع إليه مسبقاً قبل الحفظ.",
    "✓ Ready! Press Play above to listen before clicking Save Audio ✓.": "✓ جاهز! اضغط على زر التشغيل أعلاه للاستماع قبل الضغط على حفظ الصوت ✓.",
    "Save Audio ✓": "حفظ الصوت ✓"
  });

  // Normalize curly apostrophes/quotes & extra spaces for 100% reliable dictionary matching
  function normalizeLookupKey(str) {
    return String(str || '')
      .replace(/[\u2018\u2019\u02BC]/g, "'")
      .replace(/[\u201C\u201D]/g, '"')
      .replace(/\s+/g, ' ')
      .trim();
  }

  // Also pre-index normalized keys in AR_DICT so curly vs straight quotes never fail
  Object.keys(AR_DICT).forEach(k => {
    const nk = normalizeLookupKey(k);
    if (nk && !AR_DICT[nk]) AR_DICT[nk] = AR_DICT[k];
  });

  const AR_DICT_LOWER = Object.create(null);
  function rebuildLowerDict() {
    for (const k of Object.keys(AR_DICT)) {
      AR_DICT_LOWER[normalizeLookupKey(k).toLowerCase()] = AR_DICT[k];
    }
  }

  function translateDynamicText(trimmed) {
    const norm = String(trimmed || '').replace(/\s+/g, ' ').trim();
    if (!norm) return null;
    if (AR_DICT[norm]) return AR_DICT[norm];
    const normQuotes = normalizeLookupKey(norm);
    if (AR_DICT[normQuotes]) return AR_DICT[normQuotes];
    const normLower = normQuotes.toLowerCase();
    if (AR_DICT_LOWER[normLower]) return AR_DICT_LOWER[normLower];

    for (const [regex, replacement] of DYNAMIC_PATTERNS) {
      if (regex.test(norm)) {
        return norm.replace(regex, replacement);
      }
    }
    const stripped = norm
      .replace(/^([✦🎓👩‍🎓👨‍🏫⏳💳📍🏛️✉️🔔🔍📥🖨️💾➕✏️✓✕●🗓️🏫🎥💻👥🗂️📋📄🖼️🚪📝🔐🎛️🗣️🏆📅🎬📣❓🌐✈️🔊📲📩📘🔢🖨️])+\s*/g, '')
      .replace(/\s*([→←↗↓▼▲✓★])+$/g, '')
      .trim();
    if (stripped) {
      if (AR_DICT[stripped]) return norm.replace(stripped, AR_DICT[stripped]);
      const strippedNorm = normalizeLookupKey(stripped);
      if (AR_DICT[strippedNorm]) return norm.replace(stripped, AR_DICT[strippedNorm]);
    }

    let out = norm;
    let changed = false;
    for (const [rx, rep] of PHRASE_REPLACEMENTS) {
      rx.lastIndex = 0;
      if (rx.test(out)) {
        rx.lastIndex = 0;
        out = out.replace(rx, rep);
        changed = true;
      }
    }
    return changed ? out : null;
  }

  const EN_RESTORE = new WeakMap();
  const EN_PLACEHOLDER_RESTORE = new WeakMap();
  const EN_VALUE_RESTORE = new WeakMap();

  function syncLangPillUI(lang) {
    document.querySelectorAll('#eli-lang-toggle .lang-seg').forEach(btn => {
      const isMatch = btn.getAttribute('data-set-lang') === lang;
      btn.classList.toggle('is-active', isMatch);
      btn.setAttribute('aria-pressed', isMatch ? 'true' : 'false');
    });
  }


  // --- EXPANDED ARABIC DICTIONARY FOR ALL PUBLIC & REVIEW SECTIONS ---
  Object.assign(AR_DICT, {
    "Leave a Star Rating & Comment": "أضف تقييمك وتعليقك بالنجوم",
    "Share Your ELI Experience": "شاركنا تجربتك في معهد ELI",
    "Select your star rating, choose the program you are reviewing, and complete the anti-robot check.": "اختر عدد النجوم، وحدد البرنامج الذي تقيّمه، ثم أجب عن سؤال التحقق البسيط.",
    "Your Name *": "اسمك الكامل *",
    "Program": "البرنامج",
    "Your Review *": "تعليقك وتقييمك *",
    "Publish Review ★": "نشر التقييم ★",
    "ELI Institute (General)": "معهد ELI (عام)",
    "Online English Course": "دورة لغة إنجليزية أونلاين",
    "Ratings & Comments": "التقييمات والتعليقات",
    "Share your experience or see how other learners rated this online course.": "شاركنا تجربتك أو اطّلع على آراء وتقييمات الطلاب الآخرين لهذه الدورة.",
    "What Our Students Say": "ماذا يقول طلابنا وأولياء الأمور",
    "Real ratings and comments from learners studying Adults, Teens, Kids, and Online English programs at ELI Institute Biskra.": "تقييمات وتعليقات حقيقية من طلابنا في برامج الكبار والمراهقين والأطفال والدورات الأونلاين في معهد ELI بسكرة.",
    "Anti-Robot Check: What is": "التحقق الأمني: كم يساوي",
    "NEW STUDENT": "طالب جديد",
    "SIGNED IN": "تم تسجيل الدخول",
    "Your new student account is ready — start exploring your English courses today!": "حسابك الطلابي الجديد جاهز — ابدأ باستكشاف دورات اللغة الإنجليزية اليوم!",
    "You are signed in — continue your English learning journey with ELI.": "أنت مسجّل الدخول حالياً — واصل رحلتك في تعلم اللغة الإنجليزية مع معهد ELI.",
    "Search": "بحث",
    "Menu": "القائمة",
    "Close": "إغلاق",
    "Submit": "إرسال",
    "Next": "التالي",
    "Previous": "السابق",
    "Loading...": "جاري التحميل...",
    "Show Original": "عرض النص الأصلي",
    "Show Arabic Translation": "عرض الترجمة العربية",
    "Translating comment...": "جاري ترجمة التعليق..."
  });

  Object.assign(AR_PLACEHOLDERS, {
    "e.g. Sara M.": "مثال: سارة م.",
    "Tell future students about your experience at ELI Institute...": "أخبر الطلاب وأولياء الأمور عن تجربتك في معهد ELI...",
    "Write your comment here...": "اكتب تعليقك هنا...",
    "Search...": "ابحث..."
  });

  PHRASE_REPLACEMENTS.unshift(
    [/^★?\s*([\d.]+)\s*\/\s*5\.0\s*AVERAGE RATING\s*·\s*(\d+)\s*VERIFIED REVIEWS?$/i, "★ $1 / 5.0 متوسط التقييم · $2 تقييم موثق"],
    [/^(.+?)\s*—\s*Ratings\s*&\s*Comments$/i, "$1 — التقييمات والتعليقات"],
    [/^(\d+)\s*out of\s*5\s*stars$/i, "$1 من 5 نجوم"]
  );
  rebuildLowerDict();

  // --- FAST BIDIRECTIONAL TRANSLATOR FOR STUDENT COMMENTS (AR <-> EN) ---
  const ELI_REVIEW_CACHE_KEY = 'eli_bidirectional_review_cache_v2';
  let eliReviewCache = {};
  try {
    eliReviewCache = JSON.parse(localStorage.getItem(ELI_REVIEW_CACHE_KEY) || '{}') || {};
  } catch (e) {}

  function saveEliReviewCache() {
    try {
      localStorage.setItem(ELI_REVIEW_CACHE_KEY, JSON.stringify(eliReviewCache));
    } catch (e) {}
  }

  function detectTextLanguage(str) {
    const arChars = (str.match(/[\u0600-\u06FF]/g) || []).length;
    const latinChars = (str.match(/[A-Za-z]/g) || []).length;
    if (arChars === 0 && latinChars === 0) return 'unknown';
    return arChars >= latinChars ? 'ar' : 'en';
  }

  async function fetchCommentTranslation(text, targetLang) {
    const clean = String(text || '').trim();
    if (!clean) return null;
    const cacheKey = targetLang + '::' + clean;
    if (eliReviewCache[cacheKey]) return eliReviewCache[cacheKey];
    try {
      const url = 'https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl=' + encodeURIComponent(targetLang) + '&dt=t&q=' + encodeURIComponent(clean);
      const res = await fetch(url);
      if (!res.ok) return null;
      const data = await res.json();
      if (Array.isArray(data) && Array.isArray(data[0])) {
        const translated = data[0].map(part => (Array.isArray(part) ? (part[0] || '') : '')).join('').trim();
        if (translated) {
          eliReviewCache[cacheKey] = translated;
          saveEliReviewCache();
          return translated;
        }
      }
    } catch (e) {}
    return null;
  }

  function translateStudentComments(siteLang) {
    const commentEls = document.querySelectorAll('.eli-review-item > p, .eli-home-review-card > p');
    commentEls.forEach(async (pEl) => {
      if (!pEl.dataset.eliOrigCommentHtml) {
        pEl.dataset.eliOrigCommentHtml = pEl.innerHTML;
        const rawTxt = (pEl.textContent || '').replace(/^[“"«]+|[”"»]+$/g, '').trim();
        pEl.dataset.eliOrigCommentText = rawTxt;
        pEl.dataset.eliOrigLang = detectTextLanguage(rawTxt);
      }

      const origText = pEl.dataset.eliOrigCommentText || '';
      const origLang = pEl.dataset.eliOrigLang || 'unknown';
      if (!origText || origLang === 'unknown') return;

      let toggleBtn = pEl.parentElement ? pEl.parentElement.querySelector('.eli-comment-lang-toggle') : null;

      if (origLang === siteLang) {
        pEl.innerHTML = pEl.dataset.eliOrigCommentHtml;
        if (origLang === 'ar') {
          pEl.setAttribute('dir', 'rtl');
        } else {
          pEl.removeAttribute('dir');
        }
        pEl.dataset.eliShowingTranslated = '0';
        pEl.dataset.eliUserForcedOrig = '0';
        if (toggleBtn) toggleBtn.style.display = 'none';
        return;
      }

      if (pEl.dataset.eliLastSiteLang !== siteLang) {
        pEl.dataset.eliLastSiteLang = siteLang;
        pEl.dataset.eliUserForcedOrig = '0';
      }

      if (pEl.dataset.eliUserForcedOrig === '1') return;

      const translatedText = await fetchCommentTranslation(origText, siteLang);
      if (!translatedText || currentLang !== siteLang || pEl.dataset.eliUserForcedOrig === '1') return;

      const labelShowOrig = (siteLang === 'ar') ? 'عرض النص الأصلي' : 'Show Original';
      const labelShowTrans = (siteLang === 'ar') ? 'عرض الترجمة العربية' : 'Show English Translation';

      pEl.textContent = '“' + translatedText + '”';
      if (siteLang === 'ar') {
        pEl.setAttribute('dir', 'rtl');
      } else {
        pEl.removeAttribute('dir');
      }
      pEl.dataset.eliShowingTranslated = '1';

      if (!toggleBtn && pEl.parentElement) {
        toggleBtn = document.createElement('button');
        toggleBtn.type = 'button';
        toggleBtn.className = 'eli-comment-lang-toggle';
        toggleBtn.style.cssText = 'align-self:flex-start;margin-top:6px;padding:3px 10px;border-radius:999px;border:1px solid #dfd2f0;background:#faf6ff;color:#47257A;font-size:11px;font-weight:750;cursor:pointer;';
        pEl.parentElement.appendChild(toggleBtn);
      }

      if (toggleBtn) {
        toggleBtn.style.display = 'inline-block';
        toggleBtn.textContent = labelShowOrig;
        toggleBtn.onclick = (ev) => {
          ev.preventDefault();
          ev.stopPropagation();
          if (pEl.dataset.eliShowingTranslated === '1') {
            pEl.innerHTML = pEl.dataset.eliOrigCommentHtml;
            if (origLang === 'ar') {
              pEl.setAttribute('dir', 'rtl');
            } else {
              pEl.removeAttribute('dir');
            }
            pEl.dataset.eliShowingTranslated = '0';
            pEl.dataset.eliUserForcedOrig = '1';
            toggleBtn.textContent = labelShowTrans;
          } else {
            pEl.textContent = '“' + translatedText + '”';
            if (siteLang === 'ar') {
              pEl.setAttribute('dir', 'rtl');
            } else {
              pEl.removeAttribute('dir');
            }
            pEl.dataset.eliShowingTranslated = '1';
            pEl.dataset.eliUserForcedOrig = '0';
            toggleBtn.textContent = labelShowOrig;
          }
        };
      }
    });
  }

  function applySiteLanguage(lang) {
    const htmlEl = document.documentElement;
    if (lang === 'ar') {
      htmlEl.setAttribute('lang', 'ar');
    } else {
      htmlEl.setAttribute('lang', 'en');
      htmlEl.removeAttribute('dir');
    }
    syncLangPillUI(lang);
    translateStudentComments(lang);

    if (!document.body) return;
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null, false);
    const nodes = [];
    let current;
    while ((current = walker.nextNode())) {
      const parentEl = current.parentElement;
      if (!parentEl) continue;
      const parentTag = parentEl.tagName;
      if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'CODE'].includes(parentTag)) continue;
      if (parentEl.closest('.brand, #eli-lang-toggle')) continue;
      nodes.push(current);
    }

    nodes.forEach(node => {
      const raw = node.nodeValue;
      const trimmed = (raw || '').trim();
      if (!trimmed) return;
      if (lang === 'ar') {
        if (!EN_RESTORE.has(node)) {
          EN_RESTORE.set(node, raw);
        }
        const origRaw = EN_RESTORE.get(node) || raw;
        const origTrimmed = origRaw.trim();
        const arText = translateDynamicText(origTrimmed);
        if (arText) {
          const nextVal = origRaw.replace(origTrimmed, arText);
          if (node.nodeValue !== nextVal) node.nodeValue = nextVal;
        }
      } else if (EN_RESTORE.has(node)) {
        const origVal = EN_RESTORE.get(node);
        if (node.nodeValue !== origVal) node.nodeValue = origVal;
      }
    });

    document.querySelectorAll('input[placeholder], textarea[placeholder]').forEach(el => {
      if (lang === 'ar') {
        if (!EN_PLACEHOLDER_RESTORE.has(el)) {
          EN_PLACEHOLDER_RESTORE.set(el, el.getAttribute('placeholder') || '');
        }
        const origPh = (EN_PLACEHOLDER_RESTORE.get(el) || '').trim();
        const arPh = AR_PLACEHOLDERS[origPh] || translateDynamicText(origPh);
        if (arPh && el.getAttribute('placeholder') !== arPh) {
          el.setAttribute('placeholder', arPh);
        }
      } else if (EN_PLACEHOLDER_RESTORE.has(el)) {
        const origPh = EN_PLACEHOLDER_RESTORE.get(el);
        if (el.getAttribute('placeholder') !== origPh) {
          el.setAttribute('placeholder', origPh);
        }
      }
    });

    document.querySelectorAll('input[type="submit"], input[type="button"]').forEach(el => {
      if (lang === 'ar') {
        if (!EN_VALUE_RESTORE.has(el)) {
          EN_VALUE_RESTORE.set(el, el.value || '');
        }
        const origVal = (EN_VALUE_RESTORE.get(el) || '').trim();
        const arVal = translateDynamicText(origVal);
        if (arVal && el.value !== arVal) el.value = arVal;
      } else if (EN_VALUE_RESTORE.has(el)) {
        el.value = EN_VALUE_RESTORE.get(el);
      }
    });

    // Also translate title tooltips across the page
    document.querySelectorAll('[title]').forEach(el => {
      if (el.closest('#eli-lang-toggle')) return;
      if (lang === 'ar') {
        if (!el.dataset.eliOrigTitle) el.dataset.eliOrigTitle = el.getAttribute('title') || '';
        const arTitle = translateDynamicText(el.dataset.eliOrigTitle);
        if (arTitle && el.getAttribute('title') !== arTitle) el.setAttribute('title', arTitle);
      } else if (el.dataset.eliOrigTitle) {
        el.setAttribute('title', el.dataset.eliOrigTitle);
      }
    });
  }

  let currentLang = 'en';
  try {
    currentLang = (localStorage.getItem('eli_site_lang') === 'ar') ? 'ar' : 'en';
  } catch (e) {}

  
  window.eliShowSmoothAdminToast = function(msg, tone = 'success') {
    let stack = document.getElementById('eli-smooth-admin-toast-stack');
    if (!stack) {
      stack = document.createElement('div');
      stack.id = 'eli-smooth-admin-toast-stack';
      stack.style.cssText = 'position:fixed;top:78px;left:50%;transform:translateX(-50%);z-index:99999;display:grid;gap:8px;width:min(92vw,540px);pointer-events:none;';
      document.body.appendChild(stack);
    }
    stack.innerHTML = '';
    const isErr = tone === 'delete' || tone === 'error';
    const card = document.createElement('div');
    card.style.cssText = `pointer-events:auto;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 16px;border-radius:14px;background:${isErr ? '#fff5f7' : '#ffffff'};border:1.5px solid ${isErr ? '#fda4af' : '#ffde00'};border-left:5px solid ${isErr ? '#e11d48' : '#16a34a'};color:#28104f;font-size:13.5px;font-weight:750;box-shadow:0 16px 38px rgba(28,10,54,0.22);transition:opacity .25s ease,transform .25s ease;`;
    card.innerHTML = `<span>${isErr ? '⚠️' : '✓'} ${String(msg || '')}</span><button type="button" style="border:0;background:transparent;color:#6c5882;font-size:18px;font-weight:900;cursor:pointer;line-height:1" aria-label="Close">×</button>`;
    card.querySelector('button').onclick = () => card.remove();
    stack.appendChild(card);
    clearTimeout(window._eliSmoothToastTimer);
    window._eliSmoothToastTimer = setTimeout(() => {
      card.style.opacity = '0';
      card.style.transform = 'translateY(-8px)';
      setTimeout(() => card.remove(), 260);
    }, 3600);
  };

  window.eliSetLanguage = function(targetLang, ev) {
    if (ev && typeof ev.stopPropagation === 'function') ev.stopPropagation();
    currentLang = (targetLang === 'ar') ? 'ar' : 'en';
    try { localStorage.setItem('eli_site_lang', currentLang); } catch (e) {}
    rebuildLowerDict();
    applySiteLanguage(currentLang);
  };

  window.eliToggleLanguage = function(ev) {
    if (ev && typeof ev.stopPropagation === 'function') ev.stopPropagation();
    const nextLang = (currentLang === 'ar') ? 'en' : 'ar';
    window.eliSetLanguage(nextLang);
  };

  window.eliApplySavedLanguage = function() {
    let saved = 'en';
    try { saved = (localStorage.getItem('eli_site_lang') === 'ar') ? 'ar' : 'en'; } catch (e) {}
    currentLang = saved;
    applySiteLanguage(currentLang);
  };


  Object.assign(AR_DICT, {
    "EXPLORE ELI INSTITUTE PROGRAMS": "اكتشف برامج معهد إيلي",
    "Choose Your English Program at ELI": "اختر برنامجك لتعلم الإنجليزية في معهد إيلي",
    "Select your program below and enter your contact details to receive program information and schedule guidance.": "اختر برنامجك أدناه وأدخل بيانات التواصل الخاصة بك للحصول على تفاصيل البرنامج والمواعيد المتاحة.",
    "Send Request →": "إرسال الطلب ←",
    "Send Request": "إرسال الطلب",
    "Adults Program (15+)": "برنامج الكبار (15+ سنة)",
    "Teens Program (10–14)": "برنامج المراهقين (10–14 سنة)",
    "Kids Program (5–9)": "برنامج الأطفال (5–9 سنوات)",
    "Your Program Inquiry is Confirmed!": "تم استلام طلب البرنامج بنجاح!",
    "Start Free Placement Test →": "ابدأ اختبار تحديد المستوى مجاناً ←"
  });
  Object.assign(AR_PLACEHOLDERS, {
    "Email Address (for program info)": "البريد الإلكتروني *",
    "Your Full Name *": "الاسم الكامل *",
    "Phone Number (06 59...)": "رقم الهاتف (06 59...)"
  });
  rebuildLowerDict();


  Object.assign(AR_DICT, {
    "Manage News, Workshops & Scheduled Events": "إدارة الأخبار وورش العمل والفعاليات المجدولة",
    "Add New Event / Scheduled Event": "إضافة فعالية جديدة أو فعالية مجدولة",
    "Edit Event Details": "تعديل تفاصيل الفعالية",
    "Event Category / Type": "نوع / تصنيف الفعالية",
    "Scheduled Event": "فعالية مجدولة",
    "Speaking Club": "نادي المحادثة (Speaking Club)",
    "Workshop": "ورشة عمل (Workshop)",
    "Academic Announcement": "إعلان أكاديمي",
    "Student Celebration": "احتفالية طلابية",
    "Open Day / Registration": "يوم مفتوح / تسجيلات",
    "📅 Event Date": "📅 تاريخ الفعالية",
    "⏰ Event Time / Hours": "⏰ توقيت / ساعات الفعالية",
    "📍 Location / Venue": "📍 مكان / مقر الفعالية",
    "Event Description & Program Details *": "وصف الفعالية وتفاصيل البرنامج *",
    "🏷️ Custom Action Button Text (Optional)": "🏷️ نص زر الإجراء المخصص (اختياري)",
    "⭐ Pin as Featured Highlight Event (Appears first at the top of Events)": "⭐ تثبيت كفعالية مميزة (تظهر في أعلى صفحة الفعاليات)",
    "⏰ Schedule Auto-Publish Date & Time (Optional)": "⏰ جدولة النشر التلقائي (التاريخ والوقت)",
    "🚀 Publish Event Now": "🚀 نشر الفعالية الآن",
    "🚀 Save & Publish Now": "🚀 حفظ ونشر الآن",
    "⏰ Schedule Event": "⏰ جدولة الفعالية",
    "📥 Save as Draft": "📥 حفظ كمسودة",
    "All Events, Scheduled Events & Drafts": "جميع الفعاليات والفعاليات المجدولة والمسودات",
    "👁️ Hide / Draft": "👁️ إخفاء / مسودة",
    "🚀 Publish Now": "🚀 نشر الآن",
    "⭐ FEATURED EVENT": "⭐ فعالية مميزة"
  });


  Object.assign(AR_DICT, {
    "Speed & Accent Controls Ready": "أدوات التحكم بالسرعة واللهجة جاهزة",
    "🇬🇧 British": "🇬🇧 بريطاني",
    "🇺🇸 American": "🇺🇸 أمريكي",
    "🇦🇺 Australian": "🇦🇺 أسترالي",
    "🎯 PLACEMENT TEST SCORING & POINTS SYSTEM": "🎯 نظام التنقيط وتوزيع النقاط لاختبار تحديد المستوى",
    "🏆 FULL EXAM TOTAL": "🏆 المجموع الكلي للامتحان",
    "📊 Level Thresholds:": "📊 سلم المستويات بالنقاط:",
    "🎨 FULL EVENTS PAGE CUSTOMIZATION (STUDENT VIEW)": "🎨 تخصيص كامل لصفحة الفعاليات (عرض الطلاب)",
    "Customize Events Page Hero Banner, Badges, Search Controls & Footer Banner": "تخصيص الواجهة العلوية لصفحة الفعاليات والشارات وأدوات البحث والبانر السفلي",
    "Save Events Page Appearance & Controls ✓": "حفظ مظهر وأدوات صفحة الفعاليات ✓",
    "🎙️ Speaker / Host / Teacher": "🎙️ المحاضر / المنظم / الأستاذ",
    "👥 Seats / Capacity Badge": "👥 شارة المقاعد / السعة",
    "🎟️ Entry / Registration Badge": "🎟️ شارة الدخول / التسجيل",
    "🔢 Display Order (0 = Top)": "🔢 ترتيب الظهور (0 = الأعلى)"
  });


  Object.assign(AR_DICT, {
    "⚙️ PLACEMENT TEST AGE RANGES & LEVEL THRESHOLDS": "⚙️ نطاقات الأعمار ومجالات النقاط للمستويات",
    "Customize Age Groups & Level Point Ranges (All Categories)": "تخصيص الفئات العمرية ومجالات النقاط لكل مستوى (جميع الفئات)",
    "Configure the age ranges for Kids, Teens, and Adults across the entire website, and set the exact minimum & maximum points required for each CEFR level (A0–C1) in every category.": "تحكم في الفئات العمرية للأطفال والمراهقين والكبار عبر الموقع بالكامل، وحدد الحد الأدنى والأقصى للنقاط المطلوبة لكل مستوى (A0–C1) في كل فئة.",
    "1. Dynamic Age Groups (Kids · Teens · Adults)": "1. الفئات العمرية الديناميكية (أطفال · مراهقون · كبار)",
    "1. Dynamic Age Groups (Updates Across Entire Website)": "1. الفئات العمرية الديناميكية (تُحدَّث تلقائياً في كامل الموقع)",
    "Customize the age range labels for Kids, Teens, and Adults (e.g.,": "عدّل نطاقات الأعمار للأطفال والمراهقين والكبار (مثل:",
    "Save Age Ranges Across Website ✓": "حفظ الفئات العمرية في كامل الموقع ✓",
    "Save Age Ranges ✓": "حفظ الفئات العمرية ✓",
    "Save Level Thresholds ✓": "حفظ مجالات النقاط للمستويات ✓",
    "Editable Settings ▾": "إعدادات قابلة للتعديل ▾",
    "Kids Name": "اسم فئة الأطفال",
    "Kids Display Name": "اسم العرض لفئة الأطفال",
    "Kids Age Range": "المجال العمري للأطفال",
    "Teens Name": "اسم فئة المراهقين",
    "Teens Display Name": "اسم العرض لفئة المراهقين",
    "Teens Age Range": "المجال العمري للمراهقين",
    "Adults Name": "اسم فئة الكبار",
    "Adults Display Name": "اسم العرض لفئة الكبار",
    "Adults Age Range": "المجال العمري للكبار",
    "Speaking Points (1–10 pts)": "نقاط قسم التحدث (1 إلى 10 نقاط)",
    "Every question's point value is summed automatically to determine the student's final score and CEFR level.": "يتم جمع نقاط كل سؤال تلقائياً لتحديد النتيجة النهائية للطالب ومستواه الدراسي.",
    "Define the exact minimum and maximum points required for each CEFR level (e.g., A0: 0–13 pts, A1: 14–26 pts, etc.).": "حدد الحد الأدنى والأقصى للنقاط المطلوبة لكل مستوى (مثلاً: A0 من 0 إلى 13 نقطة، A1 من 14 إلى 26 نقطة، إلخ).",
    "Create, edit, schedule, pin featured highlights, publish/hide, or delete any event, and customize every element of the public Events page.": "أنشئ وعدّل وجدول وثبّت الفعاليات المميزة أو انشرها وأخفها واحذفها، وخصّص كل عناصر صفحة الفعاليات للطلاب.",
    "Every badge, heading, search/filter bar, and community banner displayed on the student": "كل شارة وعنوان وشريط بحث وتصفية وبانر مجتمعي يظهر في صفحة الطالب",
    "Events Page Hero Subtitle": "الوصف الفرعي لواجهة صفحة الفعاليات",
    "Main Events Page Heading": "العنوان الرئيسي لصفحة الفعاليات",
    "Hero Feature Badge 1": "شارة الميزة الأولى",
    "Hero Feature Badge 2": "شارة الميزة الثانية",
    "Hero Feature Badge 3": "شارة الميزة الثالثة",
    "Community Banner Kicker": "العنوان المصغر للبانر المجتمعي",
    "Community Banner Heading": "العنوان الرئيسي للبانر المجتمعي",
    "Community Banner Description": "وصف البانر المجتمعي",
    "Community Button Text": "نص زر البانر المجتمعي",
    "Community Button URL": "رابط زر البانر المجتمعي",
    "Manage visibility, featured pins, dates, times, locations, or delete any event.": "تحكم في الظهور والتثبيت والتواريخ والأوقات والأماكن أو احذف أي فعالية.",
    "No events or announcements yet. Create your first one above.": "لا توجد فعاليات أو إعلانات بعد. أنشئ أول فعالية من الأعلى.",
    "No program requests submitted yet. Submissions from the footer program selection box will appear here automatically.": "لا توجد طلبات برامج مرسلة بعد. ستظهر الطلبات الواردة من صندوق اختيار البرامج أسفل الموقع هنا تلقائياً.",
    "No user accounts created yet.": "لم يتم إنشاء أي حسابات مستخدمين بعد.",
    "Manage account status, reset password, inspect personal dashboard, and review enrolled courses.": "إدارة حالة الحساب وإعادة تعيين كلمة المرور ومعاينة لوحة الطالب والدورات المسجل بها.",
    "Manage Booking →": "إدارة الحجز ←",
    "Manage Registration →": "إدارة التسجيل ←",
    "Open Page →": "فتح الصفحة ←",
    "Register a student directly from the reception desk.": "تسجيل طالب مباشرة من مكتب الاستقبال.",
    "Registered (no login yet)": "مسجل (لم يسجل الدخول بعد)",
    "Remove Image": "حذف الصورة",
    "Save Account Information ✓": "حفظ معلومات الحساب ✓",
    "Save ✓": "حفظ ✓",
    "Schedule Event": "جدولة الفعالية",
    "Event Title *": "عنوان الفعالية *",
    "Media Alignment": "محاذاة الوسائط",
    "Media Width": "عرض الوسائط",
    "Or Paste a YouTube / Vimeo Link (optional)": "أو الصق رابط يوتيوب / فيميو (اختياري)",
    "Placement Test for this Category": "اختبار تحديد المستوى لهذه الفئة",
    "Please enter a valid existing email address — we send your course unlock confirmation and updates here.": "يرجى إدخال بريد إلكتروني صحيح ومفعّل — نرسل إليك تأكيد فتح الدورة والتحديثات عبره.",
    "Please take the placement test to find your current English level before opening this course.": "يرجى اجتياز اختبار تحديد المستوى لمعرفة مستواك الحالي قبل فتح هذه الدورة.",
    "Lessons will be published soon.": "سيتم نشر الدروس قريباً.",
    "Enroll to Unlock": "سجّل لفتح الدورة",
    "Not Added Yet": "لم يُضف بعد",
    "Not set": "غير محدد",
    "In-Class & Live topics": "محاور الحصص الحضورية والمباشرة",
    "Advanced scoring (optional)": "إعدادات التنقيط المتقدمة (اختياري)",
    "+ Add option": "+ إضافة خيار",
    "+ 💬 In-App Chat": "+ 💬 محادثة داخل الموقع",
    "Install ELI App": "تثبيت تطبيق معهد ELI",
    "Add to Home Screen": "إضافة إلى الشاشة الرئيسية",
    "All Rights Reserved": "جميع الحقوق محفوظة",
    "Follow on Facebook ↗": "تابعنا على فيسبوك ↗",
    "Follow @elibiskra ↗": "تابع @elibiskra ↗",
    "We are preparing new workshops, speaking clubs, and course announcements at ELI Institute. Follow our Instagram and Facebook or explore our courses while you wait.": "نحن نحضّر لورشات عمل ونوادي محادثة وإعلانات دورات جديدة في معهد ELI. تابعنا على إنستغرام وفيسبوك أو تصفح دوراتنا ريثما ننشرها.",
    "Your name, phone number, email address, and login credentials": "الاسم الكامل، رقم الهاتف، البريد الإلكتروني، وبيانات الدخول",
    "Complete your information, email address, and login credentials below.": "أكمل معلوماتك وبريدك الإلكتروني وبيانات الدخول أدناه.",
    "Messages submitted by students and parents through the \"Send Us a Quick Inquiry\" form on the Contact Us page.": "الرسائل المرسلة من الطلاب وأولياء الأمور عبر نموذج \"أرسل لنا استفساراً سريعاً\" في صفحة تواصل معنا.",
    "Control how many comments appear on the Homepage (currently set to": "تحكم في عدد التعليقات التي تظهر في الصفحة الرئيسية (مضبوط حالياً على",
    "Control which starting cards appear to students for this category. When Minimum Level is higher than A0,": "تحكم في بطاقات البداية التي تظهر للطلاب في هذه الفئة. عندما يكون الحد الأدنى للمستوى أعلى من A0،"
  });

  Object.assign(AR_PLACEHOLDERS, {
    "e.g. 10–14 years or 15+ years": "مثال: 10–14 سنة أو 15+ سنة",
    "e.g. 5–9 years": "مثال: 5–9 سنوات",
    "e.g. 15+ years": "مثال: 15+ سنة",
    "Search questions, categories, or levels...": "ابحث في الأسئلة أو الفئات أو المستويات...",
    "Enter your email address": "أدخل بريدك الإلكتروني",
    "Enter your phone number": "أدخل رقم هاتفك"
  });

  DYNAMIC_PATTERNS.push(
    [/^Customize Age Group Ranges \(Kids \/ Teens \/ Adults\) & Level Point Thresholds \((.+)\)$/i, "⚙️ تخصيص الفئات العمرية ومجالات النقاط للمستويات ($1)"],
    [/^2\. Level Point Thresholds — (.+) \((.+)\)$/i, "2. مجالات النقاط للمستويات — $1 ($2)"],
    [/^2\. Level Point Thresholds for (.+) \(A0 – C1\)$/i, "2. مجالات النقاط للمستويات لفئة $1 (A0 – C1)"],
    [/^Total Exam Max: (\d+) pts$/i, "المجموع الأقصى للامتحان: $1 نقطة"],
    [/^Save (.+) Level Thresholds ✓$/i, "حفظ مجالات مستويات $1 ✓"],
    [/^Level ([A-C][0-2])$/i, "المستوى $1"],
    [/^([A-C][0-2]): (\d+)–(\d+) pts$/i, "$1: $2–$3 نقطة"],
    [/^Across (\d+) questions$/i, "عبر $1 سؤال"],
    [/^Across (\d+) audio questions$/i, "عبر $1 سؤال صوتي"],
    [/^(\d+) total questions$/i, "$1 إجمالي الأسئلة"],
    [/^Total Score: Out of (\d+) Points \((.+)\)$/i, "المجموع الكلي: من أصل $1 نقطة ($2)"],
    [/^⚡ Set all (.+) questions to:$/i, "⚡ ضبط جميع أسئلة قسم $1 على:"],
    [/^(\d+) pts?$/i, "$1 نقطة"],
    [/^Listening audio (\d+)$/i, "التسجيل الصوتي رقم $1"],
    [/^Question (\d+)$/i, "السؤال رقم $1"],
    [/^Option (\d+)$/i, "الخيار $1"],
    [/^Answer option (\d+)$/i, "خيار الإجابة $1"],
    [/^Recent Transactions \((\d+)\)$/i, "أحدث المعاملات ($1)"]
  );

  // Run immediately AND on DOMContentLoaded so no element is ever missed
  applySiteLanguage(currentLang);
  let _eliLangMutating = false;
  let _eliObsTimer = null;
  const startLangObserver = () => {
    if (!document.body || typeof MutationObserver === 'undefined') return;
    const obs = new MutationObserver((mutations) => {
      if (currentLang !== 'ar' || _eliLangMutating) return;
      let hasAddedNodes = false;
      for (const m of mutations) {
        if (m.addedNodes && m.addedNodes.length > 0) {
          for (const n of m.addedNodes) {
            if (n.nodeType === 1 && n.id !== 'eli-countdown') {
              hasAddedNodes = true;
              break;
            }
          }
        }
        if (hasAddedNodes) break;
      }
      if (!hasAddedNodes) return;
      clearTimeout(_eliObsTimer);
      _eliObsTimer = setTimeout(() => {
        if (currentLang !== 'ar' || _eliLangMutating) return;
        _eliLangMutating = true;
        try { applySiteLanguage('ar'); } finally { _eliLangMutating = false; }
      }, 180);
    });
    obs.observe(document.body, { childList: true, subtree: true });
  };
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
      applySiteLanguage(currentLang);
      startLangObserver();
    });
  } else {
    startLangObserver();
  }
  window.addEventListener('load', () => {
    if (currentLang === 'ar') applySiteLanguage('ar');
  });
})();
</script>


<!-- MOBILE-FIRST SMOOTHNESS, PROPORTIONAL HEADINGS & TOP-OF-SCREEN PUSH BANNER -->
<link rel="manifest" href="/manifest.webmanifest">
<meta name="theme-color" content="#28104f">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="ELI Institute">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="apple-touch-icon" href="{{ url_for('static', filename='eli-logo.png') }}">
<style>
  html {
    -webkit-text-size-adjust: 100%;
    scroll-behavior: smooth;
    touch-action: manipulation;
  }
  body {
    overflow-x: hidden;
    -webkit-font-smoothing: antialiased;
  }
  /* Original Homepage & Card Typography Preserved */
  /* Phone-Style Top-of-Screen Sliding Push Notification Banner */
  .eli-top-push-banner {
    position: fixed;
    top: 12px;
    left: 50%;
    transform: translate(-50%, -150%);
    z-index: 999999;
    width: min(94vw, 440px);
    padding: 13px 16px;
    border-radius: 20px;
    background: rgba(40, 16, 79, 0.97);
    color: #ffffff;
    border: 2px solid #ffde00;
    box-shadow: 0 20px 48px rgba(18, 6, 40, 0.42);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    display: flex;
    align-items: center;
    gap: 12px;
    transition: transform 0.42s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.32s ease;
    opacity: 0;
    pointer-events: none;
  }
  .eli-top-push-banner.is-visible {
    transform: translate(-50%, 0);
    opacity: 1;
    pointer-events: auto;
  }
  .eli-top-push-icon {
    width: 42px;
    height: 42px;
    flex: 0 0 42px;
    border-radius: 13px;
    background: #ffde00;
    color: #28104f;
    display: grid;
    place-items: center;
    font-size: 20px;
    font-weight: 900;
  }
  .eli-top-push-body {
    flex: 1;
    min-width: 0;
    text-decoration: none;
    color: #fff;
  }
  .eli-top-push-body strong {
    display: block;
    font-size: 13.5px;
    color: #ffde00;
    margin-bottom: 2px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .eli-top-push-body span {
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    font-size: 12.5px;
    line-height: 1.4;
    color: rgba(255, 255, 255, 0.94);
  }
  .eli-top-push-close {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    border: 0;
    background: rgba(255, 255, 255, 0.14);
    color: #fff;
    font-size: 15px;
    cursor: pointer;
    display: grid;
    place-items: center;
  }

  /* Header Notification Bell & Dropdown */
  .header-notif-wrap { position: relative; display: inline-flex; align-items: center; }
  .header-notif-btn {
    position: relative;
    display: inline-grid;
    place-items: center;
    width: 36px;
    height: 36px;
    border-radius: 50%;
    border: 1px solid rgba(255,255,255,.32);
    background: linear-gradient(135deg,rgba(255,255,255,.16),rgba(255,255,255,.06));
    color: #fff;
    cursor: pointer;
    transition: transform .2s ease, border-color .2s ease;
  }
  .header-notif-btn:hover { transform: translateY(-2px); border-color: var(--yellow); color: var(--yellow); }
  .header-notif-badge {
    position: absolute;
    top: -4px;
    right: -4px;
    min-width: 18px;
    height: 18px;
    padding: 0 5px;
    border-radius: 999px;
    background: #f20b59;
    color: #fff;
    font-size: 10px;
    font-weight: 900;
    display: grid;
    place-items: center;
    border: 2px solid #28104f;
  }
  .header-notif-panel {
    display: none;
    position: absolute;
    right: 0;
    top: calc(100% + 12px);
    width: min(92vw, 340px);
    max-height: 440px;
    overflow-y: auto;
    padding: 14px;
    border-radius: 20px;
    background: #ffffff;
    color: #28104f;
    border: 1.5px solid #e5d8f4;
    box-shadow: 0 24px 64px rgba(23,7,42,.34);
    z-index: 2200;
  }
  .header-notif-wrap.open .header-notif-panel { display: block; }

  /* Mobile Responsive Refinements — Exact Desktop Royal Purple & Gold Design, Smooth & Effortless on Phones */
  @media (max-width: 760px) {
    html, body {
      max-width: 100vw;
      overflow-x: hidden;
    }
    .topbar {
      padding: 10px 4% !important;
      flex-wrap: wrap !important;
      gap: 8px !important;
    }
    .brand img { width: 46px !important; height: 46px !important; }
    .brand-name { font-size: 18px !important; }
    .brand-sub { font-size: 10px !important; margin-top: 2px !important; }
    .top-nav {
      width: 100% !important;
      order: 3;
      justify-content: flex-start !important;
      overflow-x: auto !important;
      padding: 4px 0 !important;
      gap: 10px !important;
      -webkit-overflow-scrolling: touch;
      scrollbar-width: none;
    }
    .top-nav::-webkit-scrollbar { display: none; }
    .top-nav .top-link {
      flex: 0 0 auto !important;
      font-size: 13.5px !important;
      white-space: nowrap !important;
    }
    .header-actions-group {
      margin-left: auto !important;
      gap: 6px !important;
    }
    .profile-menu-panel,
    .header-notif-panel {
      position: fixed !important;
      top: 66px !important;
      right: 12px !important;
      left: 12px !important;
      width: auto !important;
      max-width: none !important;
      z-index: 3000 !important;
    }
    main { width: 94% !important; margin: 18px auto 36px !important; }
    .hero-home {
      grid-template-columns: 1fr !important;
      gap: 20px !important;
    }
    .hero-home .hero-image-frame img {
      height: auto !important;
      max-height: 320px !important;
    }
    .grid, .info-grid {
      grid-template-columns: 1fr !important;
      gap: 16px !important;
    }
    input, select, textarea { font-size: 16px !important; }
    .results-table-wrap {
      width: 100% !important;
      overflow-x: auto !important;
      -webkit-overflow-scrolling: touch;
    }
    .eli-footer-columns {
      grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
      gap: 20px !important;
    }
    .eli-footer-brand-col {
      grid-column: 1 / -1;
    }
    .eli-world-inputs {
      flex-direction: column !important;
      width: 100% !important;
    }
    .eli-world-inputs input,
    .eli-world-inputs button,
    .eli-world-inputs .eli-intl-phone-group {
      width: 100% !important;
      max-width: none !important;
    }
    .eli-luxury-footer {
      padding-bottom: calc(28px + env(safe-area-inset-bottom, 0px)) !important;
    }
  }
  * {
    -webkit-tap-highlight-color: rgba(255, 222, 0, 0.22);
  }
</style>

<!-- TOP-OF-SCREEN PHONE & DESKTOP NOTIFICATION POPUP -->
<div id="eli-top-push-banner" class="eli-top-push-banner" role="alert" aria-live="polite">
  <div class="eli-top-push-icon" style="background:#ffffff !important;padding:3px;border:1.5px solid #ffde00"><img src="{{ url_for('static', filename='eli-logo.png') }}" alt="ELI" style="width:100%;height:100%;object-fit:contain;border-radius:10px;display:block"></div>
  <a id="eli-top-push-link" href="#" class="eli-top-push-body">
    <strong id="eli-top-push-title">ELI Institute Notification</strong>
    <span id="eli-top-push-text">You have a new update.</span>
  </a>
  <button type="button" class="eli-top-push-close" id="eli-top-push-close" aria-label="Dismiss notification">✕</button>
</div>

<!-- LIVE PUSH NOTIFICATION ENGINE + HEADER BELL INJECTION -->
<script>
(() => {
  const csrfToken = {{ (session.get('_csrf_token') or '')|tojson }};
  const group = document.querySelector('.header-actions-group');
  if (group && !document.getElementById('eli-header-notif-wrap')) {
    const wrap = document.createElement('div');
    wrap.className = 'header-notif-wrap';
    wrap.id = 'eli-header-notif-wrap';
    wrap.innerHTML = `
      <button type="button" class="header-notif-btn" id="eli-header-notif-btn" title="Notifications & Push Alerts">
        <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path><path d="M13.73 21a2 2 0 0 1-3.46 0"></path></svg>
        <span class="header-notif-badge" id="eli-header-notif-badge" hidden>0</span>
      </button>
      <div class="header-notif-panel" id="eli-header-notif-panel">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;padding-bottom:10px;border-bottom:1px solid #eee5f8;margin-bottom:10px">
          <strong style="font-size:14px;color:#28104f">🔔 Live Notifications</strong>
          <label style="display:inline-flex;align-items:center;gap:6px;font-size:11.5px;font-weight:850;color:#47257A;cursor:pointer;margin:0">
            <input type="checkbox" id="eli-user-push-toggle" checked style="width:15px;height:15px;accent-color:#47257A">
            <span id="eli-user-push-label">Alerts ON</span>
          </label>
        </div>
        <button type="button" id="eli-enable-os-push-btn" style="display:none;width:100%;margin-bottom:10px;padding:8px 12px;border-radius:10px;border:1px solid #47257A;background:#f3ebfc;color:#47257A;font-size:12px;font-weight:850;cursor:pointer">
          📲 Enable Phone / Desktop Top Alerts
        </button>
        <div id="eli-header-notif-list" style="display:grid;gap:8px;font-size:12.5px">
          <p class="muted" style="margin:8px 0;text-align:center">Checking for updates...</p>
        </div>
      </div>
    `;
    group.insertBefore(wrap, group.firstChild);

    const btn = document.getElementById('eli-header-notif-btn');
    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      wrap.classList.toggle('open');
    });
    document.addEventListener('click', (e) => {
      if (!wrap.contains(e.target)) wrap.classList.remove('open');
    });
  }

  let swRegistration = null;
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/sw.js').then(reg => { swRegistration = reg; }).catch(() => {});
  }

  const banner = document.getElementById('eli-top-push-banner');
  const bannerTitle = document.getElementById('eli-top-push-title');
  const bannerText = document.getElementById('eli-top-push-text');
  const bannerLink = document.getElementById('eli-top-push-link');
  const bannerClose = document.getElementById('eli-top-push-close');
  let bannerTimer = null;

  function playSoftChime() {
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      const ctx = new Ctx();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(587.33, ctx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(880, ctx.currentTime + 0.14);
      gain.gain.setValueAtTime(0.08, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.35);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 0.36);
    } catch (e) {}
  }

  window.eliShowTopPushBanner = function(title, body, url, playSound = true) {
    if (!banner) return;
    bannerTitle.textContent = title || 'ELI Institute · Official Notice';
    bannerText.textContent = body || '';
    bannerLink.href = url || '#';
    banner.classList.add('is-visible');
    if (playSound) playSoftChime();
    clearTimeout(bannerTimer);
    bannerTimer = setTimeout(() => banner.classList.remove('is-visible'), 7500);

    if ('Notification' in window && Notification.permission === 'granted') {
      const opts = {
        body: body || '',
        icon: '/static/eli-logo.png',
        badge: '/static/eli-logo.png',
        tag: 'eli-institute-' + Date.now(),
        renotify: true,
        requireInteraction: false,
        data: { url: url || '/' }
      };
      if (swRegistration && swRegistration.showNotification) {
        swRegistration.showNotification(title || 'ELI Institute · Official Notice', opts).catch(() => {});
      } else {
        try {
          const n = new Notification(title || 'ELI Institute · Official Notice', opts);
          n.onclick = () => { window.focus(); if (url && url !== '#') window.location.href = url; n.close(); };
        } catch (e) {}
      }
    }
  };

  window.eliTriggerTestPushNotification = function() {
    if ('Notification' in window && Notification.permission === 'default') {
      Notification.requestPermission();
    }
    window.eliShowTopPushBanner(
      '🔔 ELI Institute Live Alert',
      'Top-of-screen phone & desktop notifications are active and working!',
      window.location.href,
      true
    );
  };

  bannerClose?.addEventListener('click', () => banner.classList.remove('is-visible'));

  const osBtn = document.getElementById('eli-enable-os-push-btn');
  if (osBtn && 'Notification' in window && Notification.permission === 'default') {
    osBtn.style.display = 'block';
    osBtn.addEventListener('click', async () => {
      const perm = await Notification.requestPermission();
      if (perm === 'granted') {
        osBtn.style.display = 'none';
        window.eliTriggerTestPushNotification();
      }
    });
  }

  const toggleChk = document.getElementById('eli-user-push-toggle');
  const toggleLbl = document.getElementById('eli-user-push-label');
  toggleChk?.addEventListener('change', async () => {
    const enabled = toggleChk.checked ? '1' : '0';
    try { localStorage.setItem('eli_client_push_enabled', enabled); } catch (e) {}
    if (toggleLbl) toggleLbl.textContent = toggleChk.checked ? 'Alerts ON' : 'Alerts OFF';
    try {
      const fd = new FormData();
      fd.append('_csrf_token', csrfToken);
      fd.append('enabled', enabled);
      await fetch('/api/toggle-push-notifications', { method: 'POST', body: fd, credentials: 'same-origin' });
    } catch (e) {}
  });

  let seenUids = {};
  try { seenUids = JSON.parse(sessionStorage.getItem('eli_seen_push_uids') || '{}') || {}; } catch (e) {}
  let firstPoll = true;

  async function pollLiveNotifications() {
    try {
      const res = await fetch('/api/live-notifications', { credentials: 'same-origin' });
      if (!res.ok) return;
      const data = await res.json();
      if (!data || !data.ok) return;

      const localPref = localStorage.getItem('eli_client_push_enabled');
      const isPushActive = data.push_enabled && (localPref !== '0');
      if (toggleChk) {
        toggleChk.checked = isPushActive;
        if (toggleLbl) toggleLbl.textContent = isPushActive ? 'Alerts ON' : 'Alerts OFF';
      }

      const badge = document.getElementById('eli-header-notif-badge');
      if (badge) {
        if (data.unread_count > 0) {
          badge.textContent = data.unread_count;
          badge.hidden = false;
        } else {
          badge.hidden = true;
        }
      }

      const listEl = document.getElementById('eli-header-notif-list');
      if (listEl) {
        if (data.items && data.items.length) {
          listEl.innerHTML = data.items.slice(0, 10).map(item => `
            <div class="eli-bell-card ${item.is_unread ? 'is-unread' : 'is-read'}" data-uid="${item.uid}" style="display:flex;align-items:flex-start;gap:10px;padding:11px 12px;border-radius:15px;background:${item.is_unread ? 'linear-gradient(135deg,#fffdf4 0%,#f8f2ff 100%)' : '#faf7ff'};border:${item.is_unread ? '1.5px solid #ffd84d' : '1px solid #eadff4'};box-shadow:${item.is_unread ? '0 6px 16px rgba(40,16,79,0.08)' : 'none'};opacity:${item.is_unread ? '1' : '0.68'};transition:all .22s ease">
              <div style="flex:0 0 34px;width:34px;height:34px;border-radius:10px;background:#ffffff;border:1.5px solid ${item.is_unread ? '#ffde00' : '#dfd2f0'};padding:3px;display:grid;place-items:center;box-shadow:0 3px 8px rgba(40,16,79,0.12)">
                <img src="/static/eli-logo.png" alt="ELI" style="width:100%;height:100%;object-fit:contain;border-radius:6px">
              </div>
              <div style="flex:1;min-width:0">
                <a href="${item.url}" onclick="window.eliMarkBellItemRead && window.eliMarkBellItemRead('${item.uid}', null, true)" style="display:block;text-decoration:none;color:#28104f">
                  <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;margin-bottom:2px">
                    <strong style="font-size:12px;color:#47257A;font-family:Georgia,serif">${item.title}</strong>
                    ${item.is_unread ? '<span style="padding:2px 7px;border-radius:999px;background:#ffde00;color:#28104f;font-size:9.5px;font-weight:900">NEW</span>' : ''}
                  </div>
                  <span style="display:block;font-size:12px;color:#35244a;line-height:1.45">${item.body}</span>
                </a>
                <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:6px">
                  <small style="font-size:10.5px;color:#776d86;font-weight:650">${item.time}</small>
                  ${item.is_unread ? `<button type="button" onclick="event.stopPropagation(); window.eliMarkBellItemRead('${item.uid}', this, false)" style="padding:4px 11px;border-radius:999px;border:1px solid #28104f;background:#28104f;color:#ffde00;font-size:10.5px;font-weight:900;cursor:pointer;letter-spacing:.3px">✓ Read</button>` : '<span style="font-size:10.5px;color:#176b3a;font-weight:800">✓ Read</span>'}
                </div>
              </div>
            </div>
          `).join('');
        } else {
          listEl.innerHTML = '<p class="muted" style="margin:8px 0;text-align:center">No new notifications.</p>'; if (localStorage.getItem('eli_site_lang') === 'ar' && window.eliSetLanguage) window.eliSetLanguage('ar');
        }
      }

      if (data.items && data.items.length) {
        data.items.forEach(item => {
          if (!seenUids[item.uid]) {
            seenUids[item.uid] = 1;
            if (!firstPoll && isPushActive && item.is_unread) {
              window.eliShowTopPushBanner(item.title, item.body, item.url, data.play_sound);
            }
          }
        });
        try { sessionStorage.setItem('eli_seen_push_uids', JSON.stringify(seenUids)); } catch (e) {}
      }
      firstPoll = false;
    } catch (e) {}
  }


  window.eliMarkBellItemRead = async function(uid, btnEl, silent) {
    if (!uid) return;
    const card = btnEl ? btnEl.closest('.eli-bell-card') : document.querySelector(`.eli-bell-card[data-uid="${uid}"]`);
    const badge = document.getElementById('eli-header-notif-badge');
    if (card && card.classList.contains('is-unread')) {
      card.classList.remove('is-unread');
      card.classList.add('is-read');
      card.style.opacity = '0.68';
      card.style.background = '#faf7ff';
      card.style.border = '1px solid #eadff4';
      card.style.boxShadow = 'none';
      if (btnEl) {
        btnEl.outerHTML = '<span style="font-size:10.5px;color:#176b3a;font-weight:800">✓ Read</span>';
      }
      if (badge && !badge.hidden) {
        const cur = parseInt(badge.textContent || '0', 10);
        const nxt = Math.max(0, cur - 1);
        if (nxt > 0) {
          badge.textContent = String(nxt);
        } else {
          badge.textContent = '0';
          badge.hidden = true;
        }
      }
    }
    try {
      const fd = new FormData();
      fd.append('_csrf_token', csrfToken);
      fd.append('uid', uid);
      await fetch('/api/notifications/mark-read', { method: 'POST', body: fd, credentials: 'same-origin' });
    } catch (e) {}
  };

  // Preserve exact vertical scroll position when adding/editing/deleting items on the same page
  (() => {
    const SCROLL_KEY = 'eli_saved_scroll_state';
    try {
      const raw = sessionStorage.getItem(SCROLL_KEY);
      if (raw) {
        const st = JSON.parse(raw);
        if (st && st.path === window.location.pathname && typeof st.y === 'number' && !window.location.hash) {
          sessionStorage.removeItem(SCROLL_KEY);
          requestAnimationFrame(() => {
            window.scrollTo({ top: st.y, behavior: 'instant' in window ? 'instant' : 'auto' });
            setTimeout(() => window.scrollTo(0, st.y), 60);
          });
        } else if (st && st.path !== window.location.pathname) {
          sessionStorage.removeItem(SCROLL_KEY);
        }
      }
    } catch (e) {}

    document.addEventListener('submit', (e) => {
      const form = e.target;
      if (!form || form.tagName !== 'FORM') return;
      // Skip if this form already manages its own scroll position (e.g. Question Editor)
      if (form.id === 'question-form' || form.querySelector('#editor-scroll-y')) return;
      const method = (form.getAttribute('method') || 'get').toLowerCase();
      if (method !== 'post') return;
      const act = form.getAttribute('action') || window.location.pathname;
      if (act.includes('login') || act.includes('logout') || act.includes('chargily')) return;
      try {
        sessionStorage.setItem(SCROLL_KEY, JSON.stringify({
          path: window.location.pathname,
          y: Math.round(window.scrollY || window.pageYOffset || 0)
        }));
      } catch (err) {}
    }, true);
  })();

  pollLiveNotifications();
  setInterval(() => { if (!document.hidden) pollLiveNotifications(); }, 30000);
})();
</script>


  <!-- UNIVERSAL LARGE-CAPACITY TABLE MANAGER (SHOW / HIDE + INSTANT FILTER + STICKY HEADERS FOR EVERY TABLE ON THE SITE) -->
  <style>
    .eli-universal-table-toolbar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
      padding: 10px 14px;
      margin-bottom: 10px;
      border-radius: 14px;
      background: linear-gradient(135deg, #f8f3ff 0%, #f1e8fc 100%);
      border: 1.5px solid #dfd0f2;
    }
    html[data-theme="dark"] .eli-universal-table-toolbar {
      background: linear-gradient(135deg, #321854 0%, #261042 100%) !important;
      border-color: #633b99 !important;
    }
    .eli-universal-table-scroll {
      width: 100%;
      max-height: 78vh;
      overflow: auto;
      -webkit-overflow-scrolling: touch;
      border-radius: 14px;
      border: 1px solid #eadff4;
      background: #ffffff;
    }
    html[data-theme="dark"] .eli-universal-table-scroll {
      background: #24103f !important;
      border-color: #5b358f !important;
    }
    .eli-universal-table-scroll table {
      width: 100%;
      border-collapse: collapse;
    }
    .eli-universal-table-scroll table thead th {
      position: sticky;
      top: 0;
      z-index: 3;
    }
  </style>
  <script>
  (() => {
    window.eliEnhanceAllSiteTables = function() {
      const isAr = document.documentElement.getAttribute('lang') === 'ar';
      const tables = Array.from(document.querySelectorAll('table'));
      tables.forEach((tbl, idx) => {
        if (tbl.dataset.eliTableEnhanced === '1') return;
        // Skip email layout tables if any
        if (tbl.getAttribute('role') === 'presentation') return;
        tbl.dataset.eliTableEnhanced = '1';

        const tblId = tbl.id || ('eli-auto-table-' + (idx + 1));
        tbl.id = tblId;
        const storageKey = 'eli_tbl_hidden_' + window.location.pathname + '_' + tblId;

        // Ensure spacious scrollable wrapper
        let wrap = tbl.closest('.results-table-wrap');
        if (!wrap) {
          const parentDiv = tbl.parentElement;
          if (parentDiv && parentDiv.tagName === 'DIV' && parentDiv.children.length === 1) {
            wrap = parentDiv;
          } else {
            wrap = document.createElement('div');
            tbl.parentNode.insertBefore(wrap, tbl);
            wrap.appendChild(tbl);
          }
        }
        wrap.classList.add('eli-universal-table-scroll');

        // Build clean Show / Hide + Quick Search toolbar directly above the table wrapper
        const toolbar = document.createElement('div');
        toolbar.className = 'eli-universal-table-toolbar';

        const leftGroup = document.createElement('div');
        leftGroup.style.cssText = 'display:flex;align-items:center;gap:8px;flex-wrap:wrap;flex:1;min-width:200px';

        const totalRows = tbl.querySelectorAll('tbody tr').length;
        const countPill = document.createElement('span');
        countPill.className = 'pill';
        countPill.style.cssText = 'background:#28104f;color:#ffde00;font-size:11.5px;font-weight:900';
        countPill.textContent = isAr ? `📊 إجمالي الصفوف: ${totalRows}` : `📊 ${totalRows} Row${totalRows === 1 ? '' : 's'}`;
        leftGroup.appendChild(countPill);

        if (totalRows > 0) {
          const filterInp = document.createElement('input');
          filterInp.type = 'search';
          filterInp.placeholder = isAr ? '🔍 تصفية سريعة داخل هذا الجدول...' : '🔍 Quick filter inside this table...';
          filterInp.style.cssText = 'flex:1;min-width:180px;max-width:340px;min-height:34px;padding:5px 12px;font-size:12.5px;border-radius:10px;border:1.5px solid #d5c2ee;background:#fff;color:#28104f';
          filterInp.addEventListener('input', () => {
            const q = filterInp.value.trim().toLowerCase();
            let vis = 0;
            tbl.querySelectorAll('tbody tr').forEach(tr => {
              const show = !q || (tr.textContent || '').toLowerCase().includes(q);
              tr.style.display = show ? '' : 'none';
              if (show) vis++;
            });
            countPill.textContent = isAr ? `📊 المعروض: ${vis} / ${totalRows}` : `📊 Showing ${vis} / ${totalRows}`;
          });
          leftGroup.appendChild(filterInp);
        }

        const toggleBtn = document.createElement('button');
        toggleBtn.type = 'button';
        toggleBtn.className = 'btn';
        toggleBtn.style.cssText = 'padding:6px 14px;min-height:34px;font-size:12.5px;font-weight:850;border-radius:10px;border:1.5px solid #cbb6e8;box-shadow:none;cursor:pointer';

        const applyVisibility = (isHidden) => {
          wrap.hidden = isHidden;
          wrap.style.display = isHidden ? 'none' : '';
          const arNow = document.documentElement.getAttribute('lang') === 'ar';
          if (isHidden) {
            toggleBtn.textContent = arNow ? `👁️ إظهار الجدول (${totalRows})` : `👁️ Show Table (${totalRows})`;
            toggleBtn.style.background = '#28104f';
            toggleBtn.style.color = '#ffde00';
          } else {
            toggleBtn.textContent = arNow ? '🙈 إخفاء الجدول' : '👁️ Hide Table';
            toggleBtn.style.background = '#ffffff';
            toggleBtn.style.color = '#47257A';
          }
        };

        let initialHidden = false;
        try { initialHidden = (localStorage.getItem(storageKey) === '1'); } catch (e) {}
        applyVisibility(initialHidden);

        toggleBtn.addEventListener('click', () => {
          const nextState = !wrap.hidden;
          applyVisibility(nextState);
          try { localStorage.setItem(storageKey, nextState ? '1' : '0'); } catch (e) {}
        });

        toolbar.appendChild(leftGroup);
        toolbar.appendChild(toggleBtn);
        wrap.parentNode.insertBefore(toolbar, wrap);
      });
    };

    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', window.eliEnhanceAllSiteTables);
    } else {
      window.eliEnhanceAllSiteTables();
    }
    window.addEventListener('load', window.eliEnhanceAllSiteTables);
  })();
  </script>


<script>
/* ELI: hide red notification badge when text is "0" */
(function(){
  function hideZeroBadges(){
    document.querySelectorAll('header span, header .badge, .notif-badge, .notification-badge').forEach(function(el){
      if (el.children.length === 0 && el.textContent.trim() === '0' && /notif|bell|badge/i.test(el.className + ' ' + (el.parentElement ? el.parentElement.className : ''))) {
        el.style.display = 'none';
      }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', hideZeroBadges);
  else hideZeroBadges();
  setInterval(hideZeroBadges, 2000);
})();
</script>

<script>
/* ELI: show Student Ratings & Reviews ONLY on the Home page */
(function(){
  function hideReviewsOffHome(){
    var p = (window.location.pathname || '/').replace(/\/+$/, '') || '/';
    var isHome = (p === '/' || p === '/home' || p === '/index');
    if (isHome) return;

    document.querySelectorAll('section, .reviews-section, .ratings-section, [id*="review" i], [id*="rating" i]').forEach(function(el){
      var txt = el.textContent || '';
      if (
        (txt.indexOf('VERIFIED STUDENT FEEDBACK') !== -1 || txt.indexOf('Student Ratings & Reviews') !== -1) &&
        txt.indexOf('Rate This Program') !== -1
      ) {
        // Hide only the specific section container, not main/body
        if (el.tagName === 'SECTION' || el.children.length < 15) {
          el.style.display = 'none';
        }
      }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', hideReviewsOffHome);
  else hideReviewsOffHome();
  setTimeout(hideReviewsOffHome, 400);
})();
</script>

<script>
/* ELI: add unified gradient accent line under the 3 homepage section titles */
(function(){
  function addUnifiedLines(){
    var targets = [
      { match: 'Special registration discounts are live!', align: 'left' },
      { match: 'Take the Test', align: 'center' },
      { match: 'Meet Our Expert Instructors', align: 'center' }
    ];
    document.querySelectorAll('h1, h2, h3').forEach(function(h){
      var txt = (h.textContent || '').replace(/\s+/g, ' ').trim();
      targets.forEach(function(t){
        if (txt.indexOf(t.match) !== -1) {
          var next = h.nextElementSibling;
          if (next && next.classList.contains('eli-unified-accent-line')) return;
          var line = document.createElement('span');
          line.className = 'eli-unified-accent-line' + (t.align === 'left' ? ' is-left' : '');
          h.insertAdjacentElement('afterend', line);
        }
      });
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', addUnifiedLines);
  else addUnifiedLines();
})();
</script>





<script>
/* ELI: clean light default + proper card colors + sharp front card */
(function(){
  try {
    if (!localStorage.getItem('eli_theme_manual')) {
      document.documentElement.removeAttribute('data-theme');
      document.documentElement.classList.remove('dark', 'dark-mode');
      if (document.body) {
        document.body.removeAttribute('data-theme');
        document.body.classList.remove('dark', 'dark-mode');
      }
      localStorage.setItem('eli_theme', 'light');
      localStorage.setItem('theme', 'light');
    }
  } catch (e) {}

  function syncCards(){
    var stage = document.getElementById('eliOrbitStage');
    if (!stage) return;
    var cards = Array.from(stage.querySelectorAll('.eli-teacher-card'));
    if (!cards.length) return;

    var isDark = document.documentElement.getAttribute('data-theme') === 'dark' || document.documentElement.classList.contains('dark');
    cards.forEach(function(card){
      card.querySelectorAll('h3, h4').forEach(function(el){
        el.style.setProperty('color', isDark ? '#facc15' : '#2e1065', 'important');
      });
      card.querySelectorAll('p, .eli-teacher-role, .eli-teacher-bio, .role, .bio').forEach(function(el){
        el.style.setProperty('color', isDark ? '#ffffff' : '#475569', 'important');
      });
      card.querySelectorAll('span, .badge, .eli-exp-badge, [class*="exp"]').forEach(function(el){
        if (el.children.length === 0 && /year|exp/i.test(el.textContent || '')) {
          el.style.setProperty('color', '#2e1065', 'important');
        }
      });
    });

    // إبقاء البطاقة الأمامية واضحة والجانبيتين مضببتين
    var bestCard = cards[0], bestScore = -1;
    cards.forEach(function(card){
      var cs = window.getComputedStyle(card);
      var z = parseInt(cs.zIndex, 10) || 0;
      var r = card.getBoundingClientRect();
      var isMarked = card.classList.contains('is-active') || card.classList.contains('active') || card.getAttribute('data-pos') === '0';
      var score = (isMarked ? 1000000 : 0) + (z * 10000) + (r.width * r.height);
      if (score > bestScore) { bestScore = score; bestCard = card; }
    });
    cards.forEach(function(card){
      if (card === bestCard) {
        card.style.setProperty('opacity', '1', 'important');
        card.style.setProperty('filter', 'none', 'important');
        card.style.setProperty('-webkit-filter', 'none', 'important');
      } else {
        card.style.setProperty('opacity', '0.42', 'important');
        card.style.setProperty('filter', 'blur(2px)', 'important');
        card.style.setProperty('-webkit-filter', 'blur(2px)', 'important');
      }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', syncCards);
  else syncCards();
  setInterval(syncCards, 400);
})();
</script>

<script>
/* ELI: Floating Dark Mode Pill */
(function(){
  var moonSVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>';
  var sunSVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>';

  function isDarkNow(){
    return document.documentElement.getAttribute('data-theme') === 'dark' || document.documentElement.classList.contains('dark');
  }

  function applyTheme(dark, manual){
    if (dark) {
      document.documentElement.setAttribute('data-theme', 'dark');
      document.documentElement.classList.add('dark', 'dark-mode');
      if (document.body) {
        document.body.setAttribute('data-theme', 'dark');
        document.body.classList.add('dark', 'dark-mode');
      }
    } else {
      document.documentElement.removeAttribute('data-theme');
      document.documentElement.classList.remove('dark', 'dark-mode');
      if (document.body) {
        document.body.removeAttribute('data-theme');
        document.body.classList.remove('dark', 'dark-mode');
      }
    }
    try {
      localStorage.setItem('eli_theme', dark ? 'dark' : 'light');
      localStorage.setItem('theme', dark ? 'dark' : 'light');
      if (manual) localStorage.setItem('eli_theme_manual', '1');
    } catch (e) {}
    updateButton();
  }

  function updateButton(){
    var btn = document.getElementById('eliThemeFloat');
    if (!btn) return;
    var dark = isDarkNow();
    btn.querySelector('.eli-theme-icon').innerHTML = dark ? sunSVG : moonSVG;
    btn.querySelector('.eli-theme-label').textContent = dark ? 'Light' : 'Dark';
    btn.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
  }

  function mountButton(){
    if (document.getElementById('eliThemeFloat')) return;
    // تطبيق التفضيل المحفوظ إن كان المستخدم قد اختاره يدوياً
    try {
      if (localStorage.getItem('eli_theme_manual')) {
        var saved = localStorage.getItem('eli_theme') || localStorage.getItem('theme');
        if (saved === 'dark') applyTheme(true, false);
      }
    } catch (e) {}

    var btn = document.createElement('button');
    btn.id = 'eliThemeFloat';
    btn.type = 'button';
    btn.innerHTML = '<span class="eli-theme-icon"></span><span class="eli-theme-label"></span>';
    btn.addEventListener('click', function(){
      applyTheme(!isDarkNow(), true);
    });
    document.body.appendChild(btn);
    updateButton();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mountButton);
  else mountButton();
})();
</script>




<script>
/* ELI Final Polish: Light Mode default + complete Arabic campaign translation */
(function(){
  // أ) ضمان أن Light Mode هو الافتراضي ما لم يُفعّل Dark يدوياً
  try {
    if (localStorage.getItem('eli_theme_v2') !== 'dark') {
      document.documentElement.removeAttribute('data-theme');
      document.documentElement.classList.remove('dark', 'dark-mode');
      if (document.body) {
        document.body.removeAttribute('data-theme');
        document.body.classList.remove('dark', 'dark-mode');
      }
      localStorage.setItem('eli_theme', 'light');
      localStorage.setItem('theme', 'light');
    }
  } catch (e) {}

  document.addEventListener('click', function(e){
    var btn = e.target && e.target.closest ? e.target.closest('#eliThemeFloat') : null;
    if (!btn) return;
    setTimeout(function(){
      var isDark = document.documentElement.getAttribute('data-theme') === 'dark' || document.documentElement.classList.contains('dark');
      try { localStorage.setItem('eli_theme_v2', isDark ? 'dark' : 'light'); } catch(err){}
    }, 50);
  });

  // ب) قاموس الترجمة الكامل (نصوص + أشهر + أزرار)
  var exactPhrases = [
    ['ELI Institute · Next Course', 'معهد ELI · الدورة القادمة'],
    ['ELI Institute • Next Course', 'معهد ELI · الدورة القادمة'],
    ['Special registration discounts are live!', 'تخفيضات التسجيل الخاصة متاحة الآن!'],
    ['Register for the next course while the special discount is available.', 'سجّل في الدورة القادمة بينما لا يزال الخصم الخاص متاحاً.'],
    ['Registration opens:', 'بداية التسجيلات:'],
    ['Discount ends:', 'نهاية التخفيض:'],
    ['Register Now ↓', 'سجّل الآن ↓'],
    ['Register Now', 'سجّل الآن'],
    ['DAYS', 'أيام'],
    ['HOURS', 'ساعات'],
    ['MINUTES', 'دقائق'],
    ['SECONDS', 'ثوانٍ']
  ];

  var months = [
    ['January', 'جانفي'], ['February', 'فيفري'], ['March', 'مارس'],
    ['April', 'أفريل'], ['May', 'ماي'], ['June', 'جوان'],
    ['July', 'جويلية'], ['August', 'أوت'], ['September', 'سبتمبر'],
    ['October', 'أكتوبر'], ['November', 'نوفمبر'], ['December', 'ديسمبر']
  ];

  function isArabic(){
    var htmlLang = (document.documentElement.getAttribute('lang') || '').toLowerCase();
    var htmlDir = (document.documentElement.getAttribute('dir') || '').toLowerCase();
    var saved = '';
    try { saved = (localStorage.getItem('eli_lang') || localStorage.getItem('lang') || '').toLowerCase(); } catch(e){}
    return htmlLang.startsWith('ar') || htmlDir === 'rtl' || saved.startsWith('ar');
  }

  function findCampaignSection(){
    var sections = document.querySelectorAll('section');
    for (var i = 0; i < sections.length; i++) {
      var t = sections[i].textContent || '';
      if (t.indexOf('Special registration discounts') !== -1 ||
          t.indexOf('تخفيضات التسجيل الخاصة') !== -1 ||
          t.indexOf('بداية التسجيلات') !== -1 ||
          t.indexOf('Registration opens') !== -1) {
        return sections[i];
      }
    }
    return null;
  }

  function translateCampaign(force){ return;
    var sec = findCampaignSection();
    if (!sec) return;
    var toAr = isArabic();
    sec.setAttribute('dir', toAr ? 'rtl' : 'ltr');

    // ترجمة العنوان الرئيسي والوصف مباشرة لضمان عدم بقاء أي جزء إنجليزي
    sec.querySelectorAll('h1, h2, h3, p, span, div, a, button').forEach(function(el){
      if (el.children.length > 0) return;
      var cur = (el.textContent || '').replace(/\s+/g, ' ').trim();
      if (!cur) return;

      if (el.dataset.eliOrig === undefined) {
        el.dataset.eliOrig = cur;
      }

      if (!toAr) {
        if (cur !== el.dataset.eliOrig) el.textContent = el.dataset.eliOrig;
        return;
      }

      var out = cur;
      for (var i = 0; i < exactPhrases.length; i++) {
        if (out.toLowerCase() === exactPhrases[i][0].toLowerCase()) {
          out = exactPhrases[i][1];
          break;
        }
        if (out.indexOf(exactPhrases[i][0]) !== -1) {
          out = out.split(exactPhrases[i][0]).join(exactPhrases[i][1]);
        }
      }
      for (var m = 0; m < months.length; m++) {
        out = out.replace(new RegExp('\\b' + months[m][0] + '\\b', 'gi'), months[m][1]);
      }

      if (out !== cur) el.textContent = out;
    });

    // تحريك دائرة اللوغو إلى اليسار في العربية واليمين في الإنجليزية
    var img = sec.querySelector('.eli-campaign-logo-img');
    if (img) {
      var wrap = img.parentElement;
      while (wrap && wrap !== sec) {
        if (window.getComputedStyle(wrap).position === 'absolute') {
          if (toAr) {
            wrap.style.setProperty('right', 'auto', 'important');
            wrap.style.setProperty('left', '5%', 'important');
          } else {
            wrap.style.setProperty('left', 'auto', 'important');
            wrap.style.setProperty('right', '5%', 'important');
          }
          break;
        }
        wrap = wrap.parentElement;
      }
    }
  }

  function init(){
    translateCampaign(true);
    var obs = new MutationObserver(function(){  });
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ['lang', 'dir'] });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
</script>
<script>
/* ELI: Hide theme toggle inside Profile dropdown + add smooth animation to #eliThemeFloat */
(function(){
  function hideProfileThemeToggle(){
    var selectors = [
      '.profile-menu a, .profile-menu button, .profile-menu div, .profile-menu li',
      '.profile-dropdown a, .profile-dropdown button, .profile-dropdown div, .profile-dropdown li',
      '.user-menu a, .user-menu button, .user-menu div, .user-menu li',
      '.dropdown-menu a, .dropdown-menu button, .dropdown-menu div, .dropdown-menu li',
      'header nav a, header nav button, header [role="menu"] a, header [role="menu"] button'
    ];
    document.querySelectorAll(selectors.join(',')).forEach(function(el){
      if (el.id === 'eliThemeFloat' || el.closest('#eliThemeFloat')) return;
      var txt = (el.textContent || '').trim().toLowerCase();
      if (
        txt === 'dark mode' ||
        txt === 'light mode' ||
        txt === 'theme' ||
        txt === 'الوضع الداكن' ||
        txt === 'الوضع الفاتح' ||
        txt === 'المظهر' ||
        /dark\s*\/\s*light|light\s*\/\s*dark/i.test(txt)
      ) {
        if (el.children.length <= 3) {
          el.style.setProperty('display', 'none', 'important');
        }
      }
    });
  }

  // إضافة أنيميشن التحول الناعم عند الضغط على الزر العائم
  document.addEventListener('click', function(e){
    var btn = e.target && e.target.closest ? e.target.closest('#eliThemeFloat') : null;
    if (!btn) return;
    document.documentElement.classList.add('eli-theme-animating');
    btn.classList.remove('is-animating');
    void btn.offsetWidth; // لإعادة تشغيل الأنيميشن في كل ضغطة
    btn.classList.add('is-animating');
    setTimeout(function(){
      document.documentElement.classList.remove('eli-theme-animating');
      btn.classList.remove('is-animating');
    }, 550);
  }, true);

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', hideProfileThemeToggle);
  } else {
    hideProfileThemeToggle();
  }
  // مراقبة فتح قائمة البروفايل لإخفاء الزر فوراً إن تم إنشاؤه ديناميكياً
  var obs = new MutationObserver(hideProfileThemeToggle);
  obs.observe(document.documentElement, { childList: true, subtree: true });
})();
</script>

<script>
/* ELI: Restore Logo inside campaign circle + match exact purple on next section */
(function(){
  function isArabic(){
    var htmlLang = (document.documentElement.getAttribute('lang') || '').toLowerCase();
    var htmlDir = (document.documentElement.getAttribute('dir') || '').toLowerCase();
    var saved = '';
    try { saved = (localStorage.getItem('eli_lang') || localStorage.getItem('lang') || '').toLowerCase(); } catch(e){}
    return htmlLang.startsWith('ar') || htmlDir === 'rtl' || saved.startsWith('ar');
  }

  function findSectionByText(keywords){
    var sections = document.querySelectorAll('section');
    for (var i = 0; i < sections.length; i++) {
      var t = sections[i].textContent || '';
      for (var k = 0; k < keywords.length; k++) {
        if (t.indexOf(keywords[k]) !== -1) return sections[i];
      }
    }
    return null;
  }

  function applyLogoAndPurple(){
    var campaignSec = findSectionByText(['Special registration discounts', 'تخفيضات التسجيل الخاصة', 'Registration opens', 'بداية التسجيلات']);
    var headerLogo = document.querySelector('header img[src*="logo" i], .brand img, .site-logo img, .eli-logo img');
    var logoSrc = headerLogo ? headerLogo.getAttribute('src') : '';

    // 1) إعادة وضع اللوجو داخل دائرة ELI
    if (campaignSec && logoSrc && !campaignSec.querySelector('.eli-campaign-logo-img')) {
      campaignSec.querySelectorAll('div, span, h1, h2, h3, strong').forEach(function(el){
        if (el.children.length === 0 && (el.textContent || '').trim() === 'ELI') {
          var img = document.createElement('img');
          img.src = logoSrc;
          img.alt = 'ELI Institute';
          img.className = 'eli-campaign-logo-img';
          el.textContent = '';
          el.style.display = 'flex';
          el.style.alignItems = 'center';
          el.style.justifyContent = 'center';
          el.appendChild(img);
        }
      });
    }

    // 2) تحريك دائرة اللوجو لليسار في العربية ولليمين في الإنجليزية
    if (campaignSec) {
      var img = campaignSec.querySelector('.eli-campaign-logo-img');
      if (img) {
        var toAr = isArabic();
        var wrap = img.parentElement;
        while (wrap && wrap !== campaignSec) {
          if (window.getComputedStyle(wrap).position === 'absolute') {
            wrap.style.setProperty(toAr ? 'right' : 'left', 'auto', 'important');
            wrap.style.setProperty(toAr ? 'left' : 'right', '5%', 'important');
            break;
          }
          wrap = wrap.parentElement;
        }
      }
    }

    // 3) نسخ نفس الخلفية البنفسجية من قسم التخفيضات إلى قسم Take the Test
    var nextSec = findSectionByText(['Take the Test', 'Discover Your Level', 'اكتشف مستواك', 'اختبار تحديد المستوى']);
    if (campaignSec && nextSec) {
      var cs = window.getComputedStyle(campaignSec);
      if (cs.backgroundImage && cs.backgroundImage !== 'none') {
        nextSec.style.setProperty('background-image', cs.backgroundImage, 'important');
      }
      if (cs.backgroundColor && cs.backgroundColor !== 'rgba(0, 0, 0, 0)') {
        nextSec.style.setProperty('background-color', cs.backgroundColor, 'important');
      }
      nextSec.classList.add('eli-matched-purple-section');
      nextSec.querySelectorAll('h1, h2, .take-test-inner').forEach(function(h){
        h.style.setProperty('background', 'transparent', 'important');
        h.style.setProperty('box-shadow', 'none', 'important');
      });
    }
  }

  function init(){
    applyLogoAndPurple();
    var obs = new MutationObserver(applyLogoAndPurple);
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ['lang', 'dir'] });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
</script>

<script>
/* ELI: Complete Campaign Arabic + Slow Circular Dark Mode Reveal */
(function(){
  // 1) ترجمة كل عُقد النص داخل قسم التخفيضات (بما فيها العنوان والوصف وكلمة December)
  var phrases = [
    ['ELI Institute · Next Course', 'معهد ELI · الدورة القادمة'],
    ['ELI Institute • Next Course', 'معهد ELI · الدورة القادمة'],
    ['Special registration discounts are live!', 'تخفيضات التسجيل الخاصة متاحة الآن!'],
    ['Register for the next course while the special discount is available.', 'سجّل في الدورة القادمة بينما لا يزال الخصم الخاص متاحاً.'],
    ['Registration opens:', 'بداية التسجيلات:'],
    ['Discount ends:', 'نهاية التخفيض:'],
    ['Register Now ↓', 'سجّل الآن ↓'],
    ['Register Now', 'سجّل الآن'],
    ['DAYS', 'أيام'],
    ['HOURS', 'ساعات'],
    ['MINUTES', 'دقائق'],
    ['SECONDS', 'ثوانٍ']
  ];

  var months = [
    ['January', 'جانفي'], ['February', 'فيفري'], ['March', 'مارس'],
    ['April', 'أفريل'], ['May', 'ماي'], ['June', 'جوان'],
    ['July', 'جويلية'], ['August', 'أوت'], ['September', 'سبتمبر'],
    ['October', 'أكتوبر'], ['November', 'نوفمبر'], ['December', 'ديسمبر']
  ];

  function isArabic(){
    var htmlLang = (document.documentElement.getAttribute('lang') || '').toLowerCase();
    var htmlDir = (document.documentElement.getAttribute('dir') || '').toLowerCase();
    var saved = '';
    try { saved = (localStorage.getItem('eli_lang') || localStorage.getItem('lang') || '').toLowerCase(); } catch(e){}
    return htmlLang.startsWith('ar') || htmlDir === 'rtl' || saved.startsWith('ar');
  }

  function findCampaignSection(){
    var sections = document.querySelectorAll('section');
    for (var i = 0; i < sections.length; i++) {
      var t = sections[i].textContent || '';
      if (t.indexOf('Special registration discounts') !== -1 ||
          t.indexOf('تخفيضات التسجيل الخاصة') !== -1 ||
          t.indexOf('بداية التسجيلات') !== -1 ||
          t.indexOf('Registration opens') !== -1) {
        return sections[i];
      }
    }
    return null;
  }

  function translateNodeTree(sec, toAr){
    var walker = document.createTreeWalker(sec, NodeFilter.SHOW_TEXT, null, false);
    var node;
    while ((node = walker.nextNode())) {
      var raw = node.nodeValue;
      if (!raw || !raw.trim()) continue;
      if (node._eliOrigText === undefined) node._eliOrigText = raw;

      if (!toAr) {
        if (node.nodeValue !== node._eliOrigText) node.nodeValue = node._eliOrigText;
        continue;
      }

      var out = node._eliOrigText;
      for (var i = 0; i < phrases.length; i++) {
        if (out.indexOf(phrases[i][0]) !== -1) {
          out = out.split(phrases[i][0]).join(phrases[i][1]);
        }
      }
      for (var m = 0; m < months.length; m++) {
        out = out.replace(new RegExp('\\b' + months[m][0] + '\\b', 'gi'), months[m][1]);
      }
      if (node.nodeValue !== out) node.nodeValue = out;
    }
  }

  function syncCampaignLang(){ return;
    var sec = findCampaignSection();
    if (!sec) return;
    var toAr = isArabic();
    sec.setAttribute('dir', toAr ? 'rtl' : 'ltr');
    translateNodeTree(sec, toAr);
  }

  // 2) أنيميشن الملء الدائري البطيء عند الضغط على #eliThemeFloat
  function toggleThemeWithSlowFill(btn){
    var isDark = document.documentElement.getAttribute('data-theme') === 'dark' || document.documentElement.classList.contains('dark');
    var nextDark = !isDark;

    function applyDOM(){
      if (nextDark) {
        document.documentElement.setAttribute('data-theme', 'dark');
        document.documentElement.classList.add('dark', 'dark-mode');
        if (document.body) {
          document.body.setAttribute('data-theme', 'dark');
          document.body.classList.add('dark', 'dark-mode');
        }
      } else {
        document.documentElement.removeAttribute('data-theme');
        document.documentElement.classList.remove('dark', 'dark-mode');
        if (document.body) {
          document.body.removeAttribute('data-theme');
          document.body.classList.remove('dark', 'dark-mode');
        }
      }
      try {
        localStorage.setItem('eli_theme', nextDark ? 'dark' : 'light');
        localStorage.setItem('theme', nextDark ? 'dark' : 'light');
        localStorage.setItem('eli_theme_v2', nextDark ? 'dark' : 'light');
      } catch(e){}

      // تحديث أيقونة ونص الزر العائم
      var label = btn.querySelector('.eli-theme-label');
      if (label) label.textContent = nextDark ? 'Light' : 'Dark';
      btn.setAttribute('aria-label', nextDark ? 'Switch to light mode' : 'Switch to dark mode');
    }

    // استخدام View Transitions API لتأثير الملء الدائري البطيء من مكان الزر
    if (document.startViewTransition && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      var rect = btn.getBoundingClientRect();
      var x = rect.left + rect.width / 2;
      var y = rect.top + rect.height / 2;
      var endRadius = Math.hypot(Math.max(x, window.innerWidth - x), Math.max(y, window.innerHeight - y));

      var transition = document.startViewTransition(applyDOM);
      transition.ready.then(function(){
        document.documentElement.animate(
          {
            clipPath: [
              'circle(0px at ' + x + 'px ' + y + 'px)',
              'circle(' + endRadius + 'px at ' + x + 'px ' + y + 'px)'
            ]
          },
          {
            duration: 850,
            easing: 'cubic-bezier(0.22, 1, 0.36, 1)',
            pseudoElement: '::view-transition-new(root)'
          }
        );
      });
    } else {
      document.documentElement.classList.add('eli-theme-animating');
      applyDOM();
      setTimeout(function(){
        document.documentElement.classList.remove('eli-theme-animating');
      }, 900);
    }
  }

  // اعتراض النقر على الزر العائم لتشغيل الأنيميشن البطيئة بدلاً من التبديل الفوري
  document.addEventListener('click', function(e){
    var btn = e.target && e.target.closest ? e.target.closest('#eliThemeFloat') : null;
    if (!btn) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    toggleThemeWithSlowFill(btn);
  }, true);

  function init(){
    syncCampaignLang();
    var obs = new MutationObserver(function(){});
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ['lang', 'dir'] });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
</script>











<script>
/* ELI: Draggable Discount Floating Bubble (Messenger-style) */
(function(){
  // فترة التخفيضات (عدّل التاريخين هنا متى أردت)
  var PROMO_START = new Date('2026-12-01T00:00:00');
  var PROMO_END   = new Date('2026-12-30T23:59:59');

  function isPromoActive(){
    var now = new Date();
    return now >= PROMO_START && now <= PROMO_END;
  }

  function isArabic(){
    var l = (document.documentElement.getAttribute('lang') || '').toLowerCase();
    var d = (document.documentElement.getAttribute('dir') || '').toLowerCase();
    var s = '';
    try { s = (localStorage.getItem('eli_lang') || localStorage.getItem('lang') || '').toLowerCase(); } catch(e){}
    return l.startsWith('ar') || d === 'rtl' || s.startsWith('ar');
  }

  function mountPromoBubble(){
    if (!isPromoActive()) return;
    if (sessionStorage.getItem('eli_promo_dismissed') === '1') return;
    if (document.getElementById('eliPromoBubble')) return;

    var bubble = document.createElement('div');
    bubble.id = 'eliPromoBubble';
    bubble.innerHTML =
      '<span class="eli-promo-badge">%</span>' +
      '<button type="button" class="eli-promo-close" aria-label="Close">×</button>' +
      '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
        '<path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/>' +
        '<line x1="7" y1="7" x2="7.01" y2="7"/>' +
      '</svg>';

    var card = document.createElement('div');
    card.id = 'eliPromoCard';

    function updateCardLang(){
      var ar = isArabic();
      card.setAttribute('dir', ar ? 'rtl' : 'ltr');
      card.innerHTML =
        '<h4>' + (ar ? 'تخفيض خاص متاح الآن! 🎉' : 'Special Discount Live! 🎉') + '</h4>' +
        '<p>' + (ar
          ? 'فترة التسجيلات للدورات القادمة مفتوحة الآن بأسعار مخفضة حتى 30 ديسمبر 2026.'
          : 'Registration for the next course is open with special discounts until 30 December 2026.'
        ) + '</p>' +
        '<a class="eli-promo-cta" href="/#register">' + (ar ? 'سجّل الآن ←' : 'Register Now →') + '</a>';
    }
    updateCardLang();

    document.body.appendChild(card);
    document.body.appendChild(bubble);

    // زر الإغلاق
    bubble.querySelector('.eli-promo-close').addEventListener('click', function(e){
      e.stopPropagation();
      bubble.remove();
      card.remove();
      try { sessionStorage.setItem('eli_promo_dismissed', '1'); } catch(err){}
    });

    // منطق السحب والتحريك مثل Messenger + النقر لفتح البطاقة
    var dragging = false, moved = false, startX = 0, startY = 0, origLeft = 0, origTop = 0;

    function onStart(clientX, clientY){
      dragging = true;
      moved = false;
      var r = bubble.getBoundingClientRect();
      startX = clientX;
      startY = clientY;
      origLeft = r.left;
      origTop = r.top;
      bubble.style.bottom = 'auto';
      bubble.style.right = 'auto';
      bubble.style.left = origLeft + 'px';
      bubble.style.top = origTop + 'px';
    }

    function onMove(clientX, clientY){
      if (!dragging) return;
      var dx = clientX - startX;
      var dy = clientY - startY;
      if (Math.abs(dx) > 4 || Math.abs(dy) > 4) moved = true;
      var x = Math.max(8, Math.min(window.innerWidth - bubble.offsetWidth - 8, origLeft + dx));
      var y = Math.max(8, Math.min(window.innerHeight - bubble.offsetHeight - 8, origTop + dy));
      bubble.style.left = x + 'px';
      bubble.style.top = y + 'px';
    }

    function onEnd(){
      if (!dragging) return;
      dragging = false;
      // التصاق ناعم بأقرب حافة (يمين أو يسار) مثل Messenger
      var r = bubble.getBoundingClientRect();
      var snapLeft = (r.left + r.width / 2 < window.innerWidth / 2) ? 18 : (window.innerWidth - r.width - 18);
      bubble.style.transition = 'left 0.25s cubic-bezier(0.22, 1, 0.36, 1)';
      bubble.style.left = snapLeft + 'px';
      setTimeout(function(){ bubble.style.transition = ''; }, 260);
    }

    bubble.addEventListener('mousedown', function(e){
      if (e.target.closest('.eli-promo-close')) return;
      onStart(e.clientX, e.clientY);
    });
    window.addEventListener('mousemove', function(e){ onMove(e.clientX, e.clientY); });
    window.addEventListener('mouseup', onEnd);

    bubble.addEventListener('touchstart', function(e){
      if (e.target.closest('.eli-promo-close')) return;
      var t = e.touches[0];
      onStart(t.clientX, t.clientY);
    }, { passive: true });
    window.addEventListener('touchmove', function(e){
      if (!dragging) return;
      var t = e.touches[0];
      onMove(t.clientX, t.clientY);
    }, { passive: true });
    window.addEventListener('touchend', onEnd);

    bubble.addEventListener('click', function(e){
      if (e.target.closest('.eli-promo-close')) return;
      if (moved) return; // تجاهل النقر إذا كان المستخدم يسحب الأيقونة
      updateCardLang();
      card.classList.toggle('is-open');
    });

    // تحديث لغة البطاقة تلقائياً عند تغيير اللغة
    var obs = new MutationObserver(updateCardLang);
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ['lang', 'dir'] });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mountPromoBubble);
  else mountPromoBubble();
})();
</script>



<script>
/* ELI: Add Pin/Unpin toggle + pause gentle float while dragging */
(function(){
  function enhancePromoBubble(){
    var bubble = document.getElementById('eliPromoBubble');
    if (!bubble || bubble.querySelector('.eli-promo-pin')) return;

    var pinBtn = document.createElement('button');
    pinBtn.type = 'button';
    pinBtn.className = 'eli-promo-pin';
    pinBtn.title = 'Pin / Unpin';
    pinBtn.setAttribute('aria-label', 'Pin or unpin promo bubble');
    pinBtn.textContent = '📌';
    bubble.appendChild(pinBtn);

    function applyPinState(pinned){
      bubble.classList.toggle('is-pinned', pinned);
      pinBtn.style.opacity = pinned ? '1' : '0.9';
    }

    try {
      applyPinState(localStorage.getItem('eli_promo_pinned') === '1');
    } catch (e) {}

    pinBtn.addEventListener('click', function(e){
      e.stopPropagation();
      var next = !bubble.classList.contains('is-pinned');
      applyPinState(next);
      try { localStorage.setItem('eli_promo_pinned', next ? '1' : '0'); } catch (err) {}
    });

    bubble.addEventListener('mousedown', function(e){
      if (e.target.closest('.eli-promo-pin') || e.target.closest('.eli-promo-close')) return;
      bubble.classList.add('is-dragging');
    });
    window.addEventListener('mouseup', function(){
      bubble.classList.remove('is-dragging');
    });
    bubble.addEventListener('touchstart', function(e){
      if (e.target.closest('.eli-promo-pin') || e.target.closest('.eli-promo-close')) return;
      bubble.classList.add('is-dragging');
    }, { passive: true });
    window.addEventListener('touchend', function(){
      bubble.classList.remove('is-dragging');
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', enhancePromoBubble);
  else enhancePromoBubble();

  var obs = new MutationObserver(enhancePromoBubble);
  obs.observe(document.body || document.documentElement, { childList: true, subtree: true });
})();
</script>











<script>
/* ELI: Clean Globe Language Switcher V5 */
(function(){
  if (!document.getElementById('eliGlobeV5CSS')) {
    var st = document.createElement('style');
    st.id = 'eliGlobeV5CSS';
    st.textContent = `
      .eli-globe-wrap {
        position: relative !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        vertical-align: middle !important;
      }
      .eli-globe-btn {
        width: 36px !important;
        height: 36px !important;
        padding: 0 !important;
        border-radius: 999px !important;
        border: 1px solid rgba(255, 255, 255, 0.30) !important;
        background: rgba(255, 255, 255, 0.14) !important;
        color: #ffffff !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        cursor: pointer !important;
        transition: background 0.2s ease, transform 0.2s ease !important;
      }
      .eli-globe-btn:hover {
        background: rgba(255, 255, 255, 0.25) !important;
        transform: translateY(-1px) !important;
      }
      .eli-globe-btn svg {
        width: 18px !important;
        height: 18px !important;
        display: block !important;
        pointer-events: none !important;
      }
      .eli-globe-menu {
        position: absolute !important;
        top: calc(100% + 8px) !important;
        right: 0 !important;
        min-width: 132px !important;
        padding: 5px !important;
        border-radius: 12px !important;
        background: #ffffff !important;
        border: 1px solid rgba(76, 29, 149, 0.18) !important;
        box-shadow: 0 12px 28px rgba(15, 23, 42, 0.20) !important;
        display: none !important;
        flex-direction: column !important;
        gap: 2px !important;
        z-index: 2147483005 !important;
      }
      html[dir="rtl"] .eli-globe-menu {
        right: auto !important;
        left: 0 !important;
      }
      .eli-globe-wrap.is-open .eli-globe-menu {
        display: flex !important;
      }
      .eli-globe-item {
        display: flex !important;
        align-items: center !important;
        justify-content: space-between !important;
        width: 100% !important;
        padding: 8px 11px !important;
        border: 0 !important;
        border-radius: 8px !important;
        background: transparent !important;
        color: #1e1b4b !important;
        font-size: 13.5px !important;
        font-weight: 600 !important;
        cursor: pointer !important;
        text-align: start !important;
      }
      .eli-globe-item:hover,
      .eli-globe-item.is-active {
        background: #f3e8ff !important;
        color: #4c1d95 !important;
      }
      .eli-globe-check {
        font-size: 12px !important;
        opacity: 0 !important;
      }
      .eli-globe-item.is-active .eli-globe-check {
        opacity: 1 !important;
      }
      html[data-theme="dark"] .eli-globe-menu {
        background: #1d0c36 !important;
        border-color: rgba(250, 204, 21, 0.32) !important;
      }
      html[data-theme="dark"] .eli-globe-item {
        color: #f8fafc !important;
      }
      html[data-theme="dark"] .eli-globe-item:hover,
      html[data-theme="dark"] .eli-globe-item.is-active {
        background: rgba(250, 204, 21, 0.16) !important;
        color: #facc15 !important;
      }
      .eli-orig-lang-hidden {
        position: fixed !important;
        left: -9999px !important;
        top: -9999px !important;
        opacity: 0 !important;
        width: 1px !important;
        height: 1px !important;
        overflow: hidden !important;
      }
      /* تثبيت عبارة Your English journey starts here صفراء في كل الأوضاع */
      .eli-hero-eyebrow-yellow { color: #facc15 !important; }
      /* إصلاح قسم Meet Our Expert Instructors */
      html:not([data-theme="dark"]) .eli-instructors-sec,
      html[data-theme="light"] .eli-instructors-sec { background: transparent !important; }
      html[data-theme="dark"] .eli-instructors-sec h1,
      html[data-theme="dark"] .eli-instructors-sec h2,
      html[data-theme="dark"] .eli-instructors-sec h3,
      html[data-theme="dark"] #eliOrbitStage h3,
      html[data-theme="dark"] #eliOrbitStage h4,
      html[data-theme="dark"] #eliOrbitStage [class*="name"] { color: #facc15 !important; }
      html[data-theme="dark"] .eli-instructors-sec p,
      html[data-theme="dark"] .eli-instructors-sec span,
      html[data-theme="dark"] #eliOrbitStage p,
      html[data-theme="dark"] #eliOrbitStage span,
      html[data-theme="dark"] #eliOrbitStage div { color: #ffffff !important; }
      html[data-theme="dark"] #eliOrbitStage [class*="badge"],
      html[data-theme="dark"] #eliOrbitStage [class*="exp"],
      html[data-theme="dark"] #eliOrbitStage [class*="pill"] { color: #2e1065 !important; }
    `;
    (document.head || document.documentElement).appendChild(st);
  }

  var globeSVG = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>';

  function detectIsArabic(){
    var l = (document.documentElement.getAttribute('lang') || '').toLowerCase();
    var d = (document.documentElement.getAttribute('dir') || '').toLowerCase();
    if (l.startsWith('ar') || d === 'rtl') return true;
    if (l.startsWith('en') || d === 'ltr') return false;
    try {
      var s = (localStorage.getItem('eli_lang') || localStorage.getItem('lang') || '').toLowerCase();
      if (s.startsWith('ar')) return true;
    } catch(e){}
    return false;
  }

  function triggerElement(el){
    if (!el) return false;
    if (el.tagName === 'A' && el.getAttribute('href') && el.getAttribute('href') !== '#' && !el.getAttribute('href').startsWith('javascript:')) {
      window.location.href = el.getAttribute('href');
      return true;
    }
    el.click();
    return true;
  }

  function init(){
    // 1) وسم عبارة الهيرو وقسم الأساتذة مرة واحدة فقط
    document.querySelectorAll('span, p, div').forEach(function(el){
      if (el.children.length > 0) return;
      var t = (el.textContent || '').trim();
      if (t.indexOf('Your English journey starts here') !== -1 || t.indexOf('رحلتك في تعلم الإنجليزية') !== -1) {
        el.classList.add('eli-hero-eyebrow-yellow');
      }
    });
    document.querySelectorAll('section').forEach(function(sec){
      var t = sec.textContent || '';
      if (t.indexOf('Meet Our Expert Instructors') !== -1 || t.indexOf('تعرّف على أساتذتنا') !== -1) {
        sec.classList.add('eli-instructors-sec');
      }
    });

    // 2) إيجاد عناصر تبديل اللغة الأصلية في الهيدر
    var header = document.querySelector('header') || document.querySelector('nav');
    if (!header || header.querySelector('.eli-globe-wrap')) return;

    var enBtn = null, arBtn = null, toggleBtn = null, selectEl = null, anchorEl = null;
    var candidates = header.querySelectorAll('a, button, select');

    candidates.forEach(function(el){
      if (el.closest('.eli-globe-wrap')) return;
      var tag = el.tagName;
      var txt = (el.textContent || '').replace(/\s+/g, ' ').trim();
      var href = (el.getAttribute('href') || '').toLowerCase();
      var dlang = (el.getAttribute('data-lang') || '').toLowerCase();
      var oc = (el.getAttribute('onclick') || '').toLowerCase();
      var idcls = ((el.id || '') + ' ' + (el.className || '')).toLowerCase();

      if (tag === 'SELECT' && (idcls.indexOf('lang') !== -1 || txt.indexOf('عربي') !== -1)) {
        selectEl = el;
        if (!anchorEl) anchorEl = el;
        return;
      }

      var isLangEl =
        dlang === 'ar' || dlang === 'en' ||
        href.indexOf('lang=') !== -1 || href.indexOf('/lang/') !== -1 || href.indexOf('set_lang') !== -1 ||
        oc.indexOf('lang') !== -1 || idcls.indexOf('lang') !== -1 ||
        (/^(EN\s*\/\s*عربي|عربي\s*\/\s*EN|EN\s*\|\s*AR|AR\s*\|\s*EN|عربي|العربية|EN|AR|English)$/i.test(txt) && txt.length <= 14);

      if (!isLangEl) return;
      if (!anchorEl) anchorEl = el;

      // تصنيف الزر: هل هو خاص بالعربية أم الإنجليزية أم زر تبديل واحد؟
      if (dlang === 'ar' || href.indexOf('=ar') !== -1 || href.indexOf('/ar') !== -1 || oc.indexOf("'ar'") !== -1 || oc.indexOf('"ar"') !== -1 || /^(عربي|العربية|AR)$/i.test(txt)) {
        if (!arBtn) arBtn = el;
      } else if (dlang === 'en' || href.indexOf('=en') !== -1 || href.indexOf('/en') !== -1 || oc.indexOf("'en'") !== -1 || oc.indexOf('"en"') !== -1 || /^(EN|English)$/i.test(txt)) {
        if (!enBtn) enBtn = el;
      } else {
        if (!toggleBtn) toggleBtn = el;
      }
      el.classList.add('eli-orig-lang-hidden');
    });

    if (selectEl) selectEl.classList.add('eli-orig-lang-hidden');
    // إذا وُجد زر واحد فقط (مثلاً يكتب "عربي" وقت الإنجليزية ويتحول إلى "EN" وقت العربية)، نعتبره زر تبديل toggle
    if (!toggleBtn && ((arBtn && !enBtn) || (enBtn && !arBtn))) {
      toggleBtn = arBtn || enBtn;
    }

    if (!anchorEl) return;

    var wrap = document.createElement('div');
    wrap.className = 'eli-globe-wrap';
    wrap.innerHTML =
      '<button type="button" class="eli-globe-btn" aria-label="Language">' + globeSVG + '</button>' +
      '<div class="eli-globe-menu">' +
        '<button type="button" class="eli-globe-item" data-target="en"><span>English</span><span class="eli-globe-check">✓</span></button>' +
        '<button type="button" class="eli-globe-item" data-target="ar"><span>العربية</span><span class="eli-globe-check">✓</span></button>' +
      '</div>';

    anchorEl.parentNode.insertBefore(wrap, anchorEl);

    var trigger = wrap.querySelector('.eli-globe-btn');
    var items = wrap.querySelectorAll('.eli-globe-item');

    function syncCheck(){
      var ar = detectIsArabic();
      items.forEach(function(it){
        it.classList.toggle('is-active', it.getAttribute('data-target') === (ar ? 'ar' : 'en'));
      });
    }
    syncCheck();

    trigger.addEventListener('click', function(e){
      e.stopPropagation();
      wrap.classList.toggle('is-open');
      syncCheck();
    });

    items.forEach(function(it){
      it.addEventListener('click', function(e){
        e.stopPropagation();
        var target = it.getAttribute('data-target');
        var wantAr = (target === 'ar');
        var currentlyAr = detectIsArabic();
        wrap.classList.remove('is-open');

        if (selectEl) {
          selectEl.value = target;
          selectEl.dispatchEvent(new Event('change', { bubbles: true }));
          setTimeout(syncCheck, 120);
          return;
        }

        // إذا كان هناك زران منفصلان (عربي وإنجليزي)
        if (arBtn && enBtn && arBtn !== enBtn) {
          triggerElement(wantAr ? arBtn : enBtn);
          setTimeout(syncCheck, 120);
          return;
        }

        // إذا كان هناك زر تبديل واحد: نضغطه فقط عندما تختلف اللغة المطلوبة عن الحالية (بدون تغيير html قبل النقرة!)
        if (toggleBtn) {
          if (wantAr !== currentlyAr) {
            triggerElement(toggleBtn);
          }
          setTimeout(syncCheck, 120);
        }
      });
    });

    document.addEventListener('click', function(e){
      if (!wrap.contains(e.target)) wrap.classList.remove('is-open');
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
</script>



<script>
/* ELI: Universal New Yellow Transparent Logo */
(function(){
  var NEW_LOGO = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAASMAAAFACAYAAAD3QBrZAACRDklEQVR42uy9d3gc2XUlfu59VZ2QSYI5p2EaznA4mhxAzUijHEYCR2kUvbJ3nXYte23Lu0vSXsnyOqztle2fZFs5Esqy8kgEJ2kCOYE55wwSudFdVe+9+/ujqoFGs5FIDgmAdb6vP4DN7kb1q/fOu/e+e88FYsQYBkSERUQV/r1unbCI3CciXw18bYyRHSLy2yIysfAaIkBElIhQPIIxYsS4HAKiUjJpb2+fICIfMUY2G2O0lEBrc0pEPi2+vKrksxwR4XhUY8SIMVIryCl+zs/6rxKR/xf4+mwp/0Q/rYiYEmJq1lo+KCLVpRZWbC3FiBFjKCuIi56rFpH3aW1+WoaAjJSHFZGg5LkDxshfisiKkr+pYmspRowYZWNB0XPLjDF/aYzZV8wxkVtmZfgoJS1fa/NDEVkrIhUlpBRbSzFiXMdWkCp6LiMi79C++YGI5IsIxBS5YpeKiz7DGNkZBObPRWRhbC3FiBFbQRCRhUFg1ovIjhG4YpcKW+ZzuzxPf1tE3igibqm1FN+1GDHGFwmVWkGOiNyXz/nfFCMdRdZKwYKx8sqjnMW1zff1fxWRuWWuP3bhYsQYq67Ypk2bnJLn5mhf/14QXBUr6JKtJWPMBRH5NxG5p5SUNm7cGFtL4xTxbjMOXTEARESm8Jzf49/npt33WWsfZuZCUqIFIAB4FM2DwjUVE85zxuBzSuGHRHSqQLTRawwRSXzXYzKKMYqsoNLFKSJTgsC81XXVBwHcWbTcDRgUkdCo/UoRMRUT5TkAG3O54BuZTOKpYmsJgBCRjWdCTEYxRpcVdJebdh+BxbvAmDzI4h4rsNHDAQBrrLDi5nzW/3KqIvF9ImotImQGYGNrKSajGFfPCuq36EQkmc36j6TTifeL2DVKccHq0UUENNbvdYFQi1w4exLgb3R3+1+qqkpui62lmIxiXD0riIlIFz23FMAHrcVaZswtermOFu14vL8FUkKBmKyxHgi/ZObPAfghEfnFlmNsLcVkFOPKWUG9u/zhw5KaOxdvsBYfAuxrmDkZvbzgqvF1dF8l+t69p4bW2v3M/HUAXyaiA8XpDBEpxdZSTEYxRhqQLraCcrncglQq9V5j7HuV4sUlVhBjdAekr5a11BuYN9p6yuEfAfj8kSN4bN48yheRksTWUowYQ5do9O7yOzbuSIjI60XkW0Ggy5VoWIlRLpmyX6FuEOgdIvLfW1t7ZsfJlDFiDEFCJc/NEJE/1IHe0r+ey1zL5MSxBltK2L6vu6NkygeKkydjraXYTYsD0hcHpBuste8D8HZmnjAOjuUxWpMpjbHPKMVfB/BNIjobpwfEZBQfy4tMMQbvVArvBnB30ctNcQwkxpULeFtrFTNTRFNnLPBdZnyZiH4dpwfEZHTdJSeKyO2+rz+YcJy3gDG95HRIxffm6ltLWpsnHUd9EcB3iehCnB4Qk9G4PZYXkQkA3u775gOJhLq3xApCSU3WWLM4aCyfxImIIur9Ckd9T/8gkXQ+R0QvxdZSTEbjyQpa6fv6vY7DjzDznBISGsuxoFJXcjx8n75NwUL7QfA4K/q04ziPEVFXbC3FZDQWraAKAA8C+A1r8VpmJMaJFXSRe2ONbQOhjnurUEalIsDlqgccAvBFAN8mop2xtRST0aizgpqbwWvWFJ2I5WUZkngHgPcDWDhOAtJSZPWESYVGQCSbmfmLuRwec5xgiuu6H9CBedhx1fRx9L37l55Y2wPgJ0FgP59MOo8RkTeQRRwjJqOropxYYgW5nqdfm0w677fWvpGZK8ZJicbFVpDFTlj7/c7uXFNdXeVLpW84daqzftq0qtdE9XIPAUhFY4QojUGNI2tpVxCYr1irv5VKpfaXzI/YhYtxFZMTczI/3+P/iYhsL0m4C8ZwcuJFGczGmLbAN18PAnmLiGTKtTcSES6jLLm4p9v/X2LkhZLPG8sZ5GEypSlWppQOEflyrit4MG4uEFtGr2QsiIrNbxGhfLd+darSeRTA2wFUj4M4yUW1XdZCROzTSvFX0Y1vUxWdKy06jaxDGUb8LAHgdgAf1Nq8xXHUJIyP2rp+WksRtgD4EoCvFdIDisYsVqaMyejSAtIlJ2ITADxiLT7IjNvGwWISAGKtFWYuDdR+E8B3QNhK6E3OLLxm2O5HuSzzzs7OSVVVVW8G8A5r7UPM7IyDTPOLrt1ae56Zvwfgc3EyZUxGVyw5EcCHjbEPK8WTxsnCKZXd6GHwj4zgW0rhR0SUvZI7ejkLs5DyoH39TifhNAJYUkYad6yJwknRoxDwFgieYsWfb2vDtydMoI649CQmo2Efy7cdbqutnVv7dmvtBxl8b7QwMIZPhi46FYKFGLEvKMVfA/B9Ijo4HDdsoLGLxkWG+Z5Sve4UgAeste8SwRuV4rpxYnn2I32tzRnHURt9H19MJumFWGspJqMBXYjubm9VRUXifTow7yo5nh6rp0AXxTR0YM6yUt9hxteJ6IlSq3ConbqIgKh47AY7bRxhsfAUAO/wPf2o4zq3Mvde+1g9mbzYWjICkDzGzJ+/cOHCf0yaNKnzUl3hmIzGvhWEooB0JYA3WWvfC+E39UZPLCz4oqPcMRm/MMbmlOJfAvhyB/CLWqK2ke7KAxBHPYBXA3gPgP0APl+SEDhSgutHYCJyG4C3Ang3gHnj0VoKAn3IdZ2vIQx4776eY0t0HceCFluLR5nxDgBLi/JoDPOY3H1taWa3tfZlZt7od/s/TFYlt5dMdAyVoFeOTM6elcrJk3G31vYRZryemaf2vR4gwuPG4PvdF/Lfr52SPlj6N0dATMXKBpU9Pd5rUyn3PczcAGDiQKeAGKOlNNZaD4Ifs+KvAPgJEeWuN2uJroPkxGIrKAngIWvxfma8HkBmkIS2sZqUeNpa+3PH4S8R0a9KLZuhgtGDWCkrALzLWvsOZl5S5hr6EWEQ6LzrOj9HWELxOBGdv0Q3rnQTmQPgnTrQ73ZcZ3WZurKxtpGUuYd2u4g0KaW+QkSH45O48aWcOE9r+bgYeXkUtXW+XAXD3j71WhstIr8ULe8T6Z460sS7ouTFfuPWca5jsdb6vxotT5akJxpjBkxa7Hdt0YuP+X7wb11dudccPnw4Vfj8deuER3h9XPL8HSLyd8aYo+PovhZfd3vgm6+LyEPF96bcvYoto9FtBRGABwJPf9hNOq8DUDfGkxMvKrA1xu5Tijf6WXwrWUkvX6obVppPpbVucBznUR2Y1ziuqrjEOjOJIm8E7nu9tXYXM38DwA+I+l3zcONLF71ORCYagweUwvuja04UjtWZ2Y4Ha8lo+zJIvqKU+iYRHY9LT0ahFbRp0yanWFRdRGb4vv7P+VywbRzslqaMlXHeGPOVfD5489mzUlnGeqChCKj0dSLiisj9QWD+1Rg5OpSlcxnfo7iEIgg8/YSI/GcRmVvGmlPD2YBKX3f+fOcyreXPjJEtQ43lWLGWjDG2aNzO5fPBv4vIneOt9ITGTVtnX+52XbzHWryTo7bOY3RnlOgkr9QCedLzgm8nk+63iOjESOIIg8SBbgbwRoSnYcuuUvylXHyuFcBjWuuvOo6zqaAbBACbNonT0DD4ad8AJSgKwP2eFzzquup1xYH2MZovVm7cnjbG/LtS6kclOt4qLj15xa0gKbWCJnme/pCIbC6JXowLK0hrfVhE/lpEbipnEQzXCip5bo6I/Gbg6ceNMd4QMYurGvuKdv6jxsinReS+4p2+3P0fwXeeIiKPishjQaBtyTUEY6xg15YpMj4tIn/n+3J7XKj7CltBpZPL9+U2Y8zfGiOneu+QtTIGK8FtaYW8iHQZY74pIu9oa5PaSwhGc3HvtcLReBDI20Xk68aY1lGoMDAAMZmXtZY/8TxZMZSrOVDQu1RJoKvLWyEiG0QGPMywY1VhwWjRIvLznh79XhGpGakLH7tpw881cXI58850Wn3AGPugUlGBZVjHNJaOdMvmxlhrnzVGvuO6aiMRHRlJaUbBNGdmLSLFz91prX23MfJ211Uz+ux9a6KY8mgcMxtefp8mtbXIGW2ecRPqqwjF8ltL3dRhjE/pfEpprR8Uwbtc13kjgNoxnFRZmFPFm/ZRAN/wurwvpqpTu0fi9sZkNHCW7yIAHwDwCPorJ461Eo2LSjOMNqeVo74L4AsAXig6CRwy0a1cNnn0/FITmLcqVzVai5ujBE5YC8s8pk4RpWiRFVs3LQB+rLX+3rlz534+Y8aMnuFmkxcV7JbOsRkA3mKMfbdSfFfRoh5rJ68XK1Mam2PFvwDwOQA/JqIg1vEeQQ6JiCRF5C3GyHfFSE+Zkx07Vv17YySvff0TEXmviFSVjMWgnU2jsbrIDWtvlzoR+ZDv68eMkfw4Enob1I3zveCoiPydiKwujS8N140rE19aJSJ/43v66ADjaMewSN5uEfkfuVyu9PTSWbfuOo4trVu37uLYRo/MFpE/NcbsHMMLyg5wHP6S7+s/FZGl5eJAQyyci8Zq9+6WqiAI3mqM+aIx0jLGF87lJgdqY+QZ39d/JCILRhrsj4ip3/iePi0VIvIOEfmaMaZ7rM/H4vSAINA9IvJNEXlo3759yZEejIwLN62cmbxv377kokWL7gPwEaPNm5WjMgWlQeYxpRl0seqfxVkL+x9BLvh2siL585KETB6mG1Z8XM0AbgLwvsDX73ATzpxxUA5xRcfcWpsDsImZvx65Ja3Djb8NpLuUy8kCkeDtyaTbCOBW5n6tmcbSmNtSMT1j7MtK8Rd7evDNigo6Fbr9gLVXP5mSrlVAuuVoy/RJsyetNca+XyleNUZzQMrItVrPannGSagvdXR0fK+2trZ1hDENbm5upjVr1hTHNOZ7QbDWVe5bmHFnmSrw670D7UDxpbOBp39Kyvmm4+DxgmjcQHlXw8zNusta+x5r5GHHVdPGaND7ImUHrU2nE8YvP09Em6+F1hJdg4D0PQDeE2kG1Y1B5UQJOQdg7lfcuI+ZvwLghyVdSIcMFA5QljEZwAMAHgVwP/qKekfbxB9tlfMDnFZiNzO+7/v4WjJJ2y/h/vSbx62tUlNXhweste8H+EFmVJQEvcfKhlquD94TAvmGUqqJiFquljIlXaWGhvXGmIeJ6D3MfN8YtYLKZcBeAPBT7emvOklnExHlR+CGlauxqgBwd+Dp97DDDyk1arOGy1bqF7kto8V1uchyjGROnjDGfE8p9Z2SNIrhnGJevHGEvfLeDOC9AG4co65zOR3vkwB/hxlfJqLnX2n1AHqFNYNusdp+kB1+K4DZY9C1KNfET0TwtFL8dQD/QURHh3uTBjqO9zxvZSKReATA29C/LGM0HS0XE02xRZizWnYQo145au4A7xkN119uM+kE0Iywm8fmkcicFJVd2KJN1+nuyK9JVSTexYyHmHnGGN14+xVliwBWm01g9SWl8H2KxPmudHoAvQJWUA2AtwaB+YBS1MB9PY/HUlvni6/V4qCv9Y8SCefLRLRlhGa+KpMPNNcY8zYxeES5fEchwW8UEVBZwbbIjD8mwPNK8U8APE1Eu1tbW2vSiao7UxXOq63FfdaYVzmu4mFYU6Pi/lprj5vA/sJNOl8hok2DxTuHuRHXA3ir7+n3Oa5zFzPcMZi7dFEypbU4ZLX9npPgLxDR9itpLdEVtIKW+77+oOPww8w8v+TGj0kzVWvT4zjqZ1rrLzpdTjNd3NlhsJ2zrDyH5+lXJ5POuwE0AJgwynbOsvEOo60oh5+11j6dy/m/qKhIPVdySsWl49DV6q2srEvcBeBBY+xdSvG0UWg1DUS4LwL4Hnz8gJLDj/8Nkoi6AsA7rMUjzFg66KY3RjZoa62vtfwqkVCfBtBcdDhwydYSXaYVlEKogfwbAF4HID3GfOWBgq9PA/huZ6f3/Zqai9oWD8cN63cjROT+wNOPuknnNUXu6miYjANaP8bYs6TwJIN/1d3W/UTVhKrt5ay9wngUL8TS79/V1TWlMlV5Cxy8zlp7JxG/iqj0yBnCfE3J2EaKCVzoBmON1VrLsyqJryuo7xHRyeFqRpVbL6dPn66oq5t0X9J1HgHwBjDqx6AbV05ddD8zPh+V6uy5VGuJhklCquREbDGAh6OGhjeMhwGFxfHIDfsqET15Cbthv0H3PG9VIpF4YyRpctMosghskQXIxfrVInYLM/8awE+z2ewLlZWVZ4rnSlGW85C7XtG4lVoJ1N3t31hZmXgAsPcag/uV4gmjzGoqF186Z63dbAP7Nafb+RVNok4Ms95rACt5ujF4WCm8E8B9Rd9zrLhx5eKp3cz8H1rj846DXxU4o9z3v9SYUC/LBbngdcaYrxpjOvuJPoyNEo2L5CKCQPvGyE9EpFFEJo6kQn4AqYqpIvJbXj54QutrKs9RLmM5uEgfVps2EfmxiPxhV5e3ssz3KWTkMhFdbra9Ks1yBoBsNjtdRN4iIv8iIjsGKWsYNWOntRzzvOCfojSVizK5B8pgLipBKVVVWCYin9LaHByjgoDlhOu2+Xn9hyIybyBOuRTLaIbnBWuTSff9AG7G2EryKuuGaG12Oo76ej6f/2Y6nT5QkuAlg1hBF+WbtLRIVVWVfm3Sdd5pYR9k5mvdR15K4l9c4g/tYeZmAD/PZvHryko6U1qnVFQFb1/BLPxyVlPa93FDIoGHrLWvBnAHM1eXfIQusr7pWs4lEYGIvChGvqVc9f2RtGkq59K3trbW1NXVNQD4gO/rNyQSTnKMFYaXC3u0A/hOPq+/kk67m0bspkUDlbTa/gUzf6yoo6ouuhk0pkozgBZr7feZeePx48efnD17dm4Ek6a0AyoDuBMW7/ID/Y5E0plWtNhNdIB4NReLFJn3Tgn5dAJ41suZJ9MV7g8A7C20wSnpGjJkB9lXUrWzXFNIEZni++YBh9Vr2ME9IlhYYqCZEpeGrmHcJMeMJwA0RbGTC8ORORlISaCtLTevtjb1dgDvAHDXKE33GGqMCj3iCte5JQiC304kEs+VO/QYrHhQeZ63KJlMPoywid6Kwm4Q7WajbTAKmdHMfeTpA3g83xN8O5Vxv0NE54aT5j6YPIeXCx52k+7DgF3FzFTS8PFqjUlxl9J+Vp9YAYEOgrHZ901zIqF+Vvy9r1IvLiq6tkuqXSyVTRWRDIDl+R795lTGudcaeysrrixjNV1NYipbhmKtvQDwj4JAfy+ZdH5SSIYdwbzrV48YBLhHrH6X4/CbWfHMMeCd9CNra22WwT/WVn/ZcZynALSVm3c0zEmSNL55m0qo/4SwRGG0mI5lJ4MOzAHHVRsBfJWIdg1nEQ6idTMBYVfTR6xFAzP6mc4WUHyVJ74InGILwVp0MeNFP6+bEynnJwBeKlkAvQl6l2P9iICwHoQGMFogtBZlA5LMgDFQWA/BegjRJRMTym0Khfic75s3JBLqXoTlMvMGcOeu1oHKQCeT+wH8B4CvAXixqFh6KIu8XClVBqHu0qNEvIa59/R6NJRTlXPRTmvfft1J8L8Q0YFXogdZgzHma8ZId5FOytUOtJXRapF2EflcEMibS2QRhgoqlpNpzQRB8FYx8iVjzPlrKM9hBgo+i8ghEfmil9MfFpHp5Szbgmb05UhCiIBEwLIJJcHnAbMRGCjtbwYlAl637tIXy0BaTkX6V/cHgfkLEfl1/wMWEdN3eHG17lu5AwtjjHkmn/f/WEQWDlfmpOh7l67DxSLyMRF5ocz8vJoHSraMjvlLIvL7UeLngAc+lyuA1jtY+Xx+sYj8lYicKLN47Cuny1KqY2Oe9H39X0Rk1nBPw8oJa4kI+76sFpFPipHdJaJUV+vE0A50emSMyYrIMyKyQQJ5tYi4Zb6XM5Q20rDu9zpwRCCqxPOiU0/VzpGj/FutLyz4VDiOhZqv8G+++OKLtfseW/pTbx8+fGF73ay3zvl8bbFhwtxHToX3XuJ8pIHE6ERktufpjxhjvmGMOVlmnIOreFJVTuQsJyLf0lo/2tnZWT/ce1huHYoI54LgtSLy/4nIuauou9Rffzts6vmjbDZ4+1VrClBGlXGSiHwoCPQLZY4l7StxM4PAHDHG/K2I3DFcofaBBNpFZEG+x/9TMfL0UKkA18D6OSEiGz1Pf1hElgxk1V02+UTWz6ZNcPoThAN5ZmG1HMRtuZ1VnwoO1T6V25nU0qbk3DM1JwBCKRmJSI0cybTJWRZ/TyJ38umpx9u3VP+dHMOrvvs3r50FpPr/7U1wZCOUrLt0V2qgI/PC9QSBvE5EPikiWyIiKN7FzVUU4zcipqQDjDmbz/lfCgJ5fZREPNwN9SIrsbu7e2qu2/tPRpvHjO73Pc0VXo+6aPxaTWD+2fflrjKkenVcxgFMxzeKyA+N6bewLmUHMmXkWtu9nP6BiDwsIunhfvGy19klU0TkPcaY74pItph9rkJOS8H60ZHFVbww8vlcsMME5lNBELxOROoGalz4ylg/AOBCdqRmy1F+JLd74jfMocR+OahETjsix1iCPY6RI8qce6Zu20BkFOyrOSH72eg9jpWjJHJKiRxypO2F6u6TT07eLEfw3sPNU5e+afVnJpUhRSVyeTGeIpIuZzXdqLX+jVzO/7Ex5pQM3J7bXmU3TkzYfv2TXrd380ju+QCtv1caYz7hecGBkr9xKd+v4JUUv+ewiKwvbsBZLqxzLTSs++2oInKrlw/+RfrLoQ7VmXQgudatIvL7+bwsGuGuUWrOJkTkoVzW/5LW5vRVTi6zg3z/U/m8/1MR+Q3P824aycK6BAuoDAExRNalvP3uLfk9qXXmUN2vzH7ukBNOL4kEux0b7HECvcfR3m7HyDEl556t3TkQGen91afkIIve62h/l2v93Y4OdjtWDrDISRY56Uh+V8Ke/vWUY8Fe9y/l+A1rvvrnb1wEuBcT00aoS3XnBtO6LhSzBkHwOmPM/w18vTOKfZYjpld6bgTFsrBh1y15Mp/3PzZQt92BrP8yHZaTQRC8RkS+WCb+OdR3uygelM8Hz2utHxXpa6N1pVyxK2xGqX5KEyIyB8D7rLXvY+YlA0T+y+Rs2CPM/ONcV/CNiprkE0XtdwY8gRhEnuPmRCLRiLBz6k1XMV9jIJEta63daa3dDAc/cOBsK3QDvdJH79Eijsak/8lX9kXM2LbrVY8uXXLklqoJXcvYBMtRQYAWSI5htFhEsr9ULFImsG6FcMvpql2Tb+9YLiJEBAl/kohIjTlQs1tx9zQT9HbzLVyPAGQhQqyEOWUBVwEB0HqhKq/E/2XNlJpvtx6d9PzEu7ft6PddNkKhsVALB3u5gn+lx+vR8zcDuM33gnc4rlrJzJP7nRXRK16mUi5/qQOwjzHzN7u6upqrq6tbhlP7Va4Eo6dH5qTTeAMsHrGw9xYUNcp0jul3HcbYnCL+IRj/SkSPlfz9K5YeQldityWClSO4G2rG8r/c8Lbmj//bv+wTMaroGDNlDN6pFH4TwD0lg1+YrLnAN4+7CfWVSCeofZiDXlaeA8BbALzTWrm3kA70ChNQ79GuFPX8itjnvNHmJVe534PC0wC2lVwv90aILzPrOXJxqNyizW6dttqdkLpfd59+o5sObnRSXA8WwAN0Prr+MEOIicqPz+WQUelgQciGVXEgx7XhQTUpBF2kCWaL4yY2ZXvmPR4Eu56pW0XthdSlYpINFwPkMiVwyqUOTAewQmv7TsfhO9BfNO1qKDpeLHNi7HFW/COEiZWbipJwB5Q5GSRn7hat7fsch98IYHG5NWmtPc3MX+3q8j5fXZ3a9UqR0JUkI0UEow/hA2qC+kLrobpsyvE/lrmx87Novl+hoVlKBuHV1toPWyONjqsSAF4G8HUA3y9T8Vu2KnogeQ5j8AAR3s2M+3F15DnswGUX2GGtfdZxuAnATiI68UpYP+vWreOGhg3c0FAoYyksTIIckwk92WX3ZJJH1pggfz9IrVJVEo5GjqC1FMaPiIY3NleKjMrMo14yZ4biNAGOAJphAnsEgdmiqub+tPt0+3NVt7Ztf4WzwUt1rxMAVgJ40ATmAVJ0KzPXDpBjdKU3urL5S8bYbUrxd3zf/0EymXxxOGUo5b6fhO2y7gHwYWvxEDOqjLHbAP6SUvgaEZ0ejkrBqCIjOYx3gZyvIG1U56nqx2tWddy/aROcNWugyzF3V5e3MpVKTHQcPEVE/jDdMFUmM7cBwFpYvAmMWa+wPMdgk67TGjwrMM1KqV8A2F6SeMhFmcmXU3ZBGzc2cmN9E6EBts/6CT/a21axMjFhyl2258hD4vCtysVMKAABYHKAWJjoqge0fq4FGV1ETARbsDscFwpJAIqgs+JB25edTM0vs+11T1ZUHHqKFqAjLAyAvALEVM5qmg3gDq3tQ8x8FzOWDHeTuhJuXHGVgTFWK8WPA/gOgGHLnJTb0HM5WZBKYd7OnXh8xYreNaleqTrFUjhXlNgIyuaVBAF19/uPcOGZkgHaNhw3bONGUY2Nvf+nAcDr9lYlKhJvssa+M9qxCre82KdXV1hHmUs/12h7kIBmdvgxAE8rh44Vv3HTpk1OQ0PDZRedioDQBEY9iF4NvXZtU+8E+sRv/uayD75v8w3T55y+Vfd0vRaOdyPUsSRnGPAIuruf9UPEo1/IKyJJVaBKHcDCh4gIlEKS03wbVNdtFdO6YXvoO4C8g7hQqXRlCKnEMiou7hUiOgbgGICNkW75SgCvtdbea43cG1n8XDJ/rkRxLxdytQrEFLV5f3X0WGeMbMrnvY2ZTPLnRNRVMhd7N/Iiy6jYjTsI4GCJK2au1n13rvQHMoPEMg9yk8ulww/4hdeu7X39NACvBfA+Y+x9ABIcqpoWp6GrK1l0KiIOhcEfJ6r29x1WT4DxJAL8or2Tt08q0rUpY/3oyyKgZii0QKLgsylomTX9n9e/5o1veHxaMuM92N359Yer67wMXAMnzbB5QLdHpRAkRDQmVASHMt8ZVOjnBbE9EACBUwmHDSb3BaFeKXKk4jrA0uLeLIBfRw+0n2mfXzOl5h5r0WCNedBx1aySdWaKgsOXTUwlRdL1zFibySTXWmuPicg3ovjrE8WtrwYxFIa1JscMGYVBkKGnxlCWQsHs7+rKPViZSX0EwIMAJgGACkmouChSXSHrp/BZBesNWpuT7NDPGfxENhtsrq11Dr0SkhtRUDasjWPoaIfXAHByy8nM9LqbVkPO35X3Uu8QSr4qXecDllBd2Q2TYyM9fYF5olfmvo4iq4kknLuRA3q1r6Gs1VQo7j0E4BCALx0+3FY7d27tSlj7Ggu+z2h9t5tw1ABW96UW9xbP/6K4G88G8N9F5L9rbV7U2jQl8+5nUIO2IhIa0Zock2QEoSv2uel04k/BeDUu1rJxrlCBbWGHciIf3CdgCyv8AuDmjg71Qon1U1p0qi/xAgqUzUWB5+iaCHL+PTNx4ev32hQ16J5FbzAIZqpKB6mEgc11i27niDyZiaAuQ/tsHBhO15IcSUpOUoutpnYAj0cP5HK5hS6cVwO4S2vzOsdRU8pYTZcTBC8mJhtZOEopWqUUr0ISTxHR45ELZkbbjXxFyCiZ8M5ewZ2wo8i0da6g5k+vr2y0Pacc/imAp5TiTUS0fyC958sioIL10wymV0NH080ACWz69N9VNjz8d0tM15EG66jXm7bv3KYyVMkOI2E8GI+g/YI1yDyerZ+xbbldZDUVAsU6EvI7AOCz58+fr544ceIdAB6wFg8CWF6iCGFL8vHoEtw4Lgp6G2bo0Tx2r8iErqnuPgsA0XEzrkAm5aUweTnFQxXd5rwF9jDjMQC/bO/gp4utnzKqj+aKBJ8JOjKKLGBTnVumV1bVnL776PGpvzlx4sdvNj25KaqaWGkBcj6CLrJEYgWkmMKDpXi5jyliKo7HFLtzQkSdAH4O4OeyURQasTCS53nQGHO3UmpyyUncpSpcUsnj+iIjyDVbNLaIhPpZP9bas8z8TE93sDlT6f6Mgd0lKQKliof6MmM/hKbezGcDKMimxxzMWjOvq6vi4bbuWR9IVV6YjoSqmbPkBJCn0Pppp2jSETOHJErxuh4vxFTszhEAbm5uJlpDGsDe6PHPIlLd1eU9WFWVvMdaPABgCTMSZdy5MUEy15aM6Kr5owMqHhpjtSLsssCmfN4+nsk4vyQK+54NkHhoi3KIroD1E1W970pPREXXKq+n7m0m+fo7JOCbq6bmVZU+CeQVgiwJiC1EmDm2fmKrCSaymr4TPSAiN3te8EAy6T5grV3dr0zl2uqCj34yCgJV+QrGx/oSDwUKRYl7kfXzEgx+ZhU/7hBtHawl8WW6XxzFfwoEZArxQ9mr5weUfMhVVa+xtu12hjM9WdsGeAQLhm6HCbMGhMLkNVHjY2+LcSWtpkIqDBG9BOAlAH8rIhN7erw1mUxyDYD7rLHLOcw1Go7CpVx3ZNTeUTMHaEVz8xVbYrYko7q4qHYHMz/V0+U9lqlKbiaillLrp7m5mYoSvvRlWT8XFWsSZLdUbX7uzsYli4/eVT+1fan27a1upUlA2sA5gs5CkCNTqPkKT78kXoUxhrSaSkIIJhL6/1b0gO/7d7DiewA8ZC1u4v6NIYtTVornvlw/btqV/7IMhD6ztbadmV8A8NNAB08mEolfD1Z/c1nWzzow1hdKAooTD4Fzj09ffOjc5A/ftGzvPJv0Vt3f8MIiJAzgh+k+QXtvSQsTR6kDsfUTYwRxx8KGVxxCEBFqbm5WDQ0NQkQmkUg8A+AZAH8jIjP8nH93Ip14PYC7ASzqW+MSpWddbzGjK5rRzRbAYQDNxpifBIHakk7T4SFiP5fe06uJ+ls/GyLrZ58kA1pyS2A63pjiC3eDzt1av/B8JWCBvILuMRY5WAJReNmjvqtujNGb2ClRI56+GNB6CG3o3eD0AG3GTwLYiLBMJRMEuInZvFop9VqAbh7t6/0VuThW9kqZqgDwBwBai4PPpUWMl2P9bGxsVI0bm4pLVfr0X3akZicyC+4ks/c1luVOlw4ucysF0IDkAN1hTd88GPUNLWOMAYuICHL6qSmTK5OtU4iC7QPpUzWtbcTapiYzgBQNiKgHfWUqn4iaAJwbDZnWV5eMrqz/fLjMDnD5mj/N4LDqvalQxY4PP/hX0z/+B19ZuuDG0yuDbOvryNG3quS+CSAAHsN4YiUPKap6V/ESinGFl46pq+y8062Xjd6u5Evs2meMX/ErCXLbiPzDQKHwual/GsnFYnElmk+X2SporJKRUldcY0YuO/GwSPEw8sUtQPjXj7/rtkcafzyjoqbz3o7WT763rs6fDCeAW8lADtCd0s/6odj2ifEKQynfY+JEIm1uQxK3ORU9v6ezpr1ne+qIW6l/5kjwq69/4y0dRD96NhSns2VE58gWq3sWrSMZ52QkZKwiVRgGshJVnV/R9PoR1n1Rn/VTfBqXQPu2FatrMntWWxu8pSP7k9dX1fcwlELdhC4Yn6y0k+1r6BhbPzGuerUdwUK0Bx95OCAjDlOtUxPcDJduhs9//IY3NlvzDjyx+/CCszfMOvoFZ9nfPkf0uxcAMv0UMXuVH8jgOrCMCESiMtAIGLCCRIoTRK7IxuBqsTCJANHRexh4pqK8jbbP16Ltt2638O+1Pr/Fql1LUWkc1oI66oDuUgYCCJiZwcNVPYwR4xUlJECFmyFBGwiyEEAsoLgm3c1I8f3LbzoEeFhrDv3xOb3P2a6S0zbpbOtzTsVfbyH67TaEEc4x46PiciRPAVhIe93Zw1M/AljRPSTJTM8t8uKUGbQWRja+MpaFhAREsgkOcdhCmdbCEDn2fogj7Xct0Lv5Q8Fh5xv63G/vBZmfclr9mZMKbnRM4Og20boLRmslRFDEUAX1vBgxRqN0ChGYCA6RsDYsQRY2aCMT9LAo8SarNB5A8tT/dlLez3XuY3v1/sR/+Ptnfrxnh3PPunXrnHFLRiKgDRs2WCLYl39w55enzOx5re0hK4CAbB2qT/ybHAt7gV9Oq5myrZYFDiEioDXQYoV2bLy/Uo7groOPzfjCd7ZO2GPOb9mmauhzToIecVR+cpCD6HZonSNrQRLeVKhLkV6NEWM0kBMTmBmKWUgHJLobRreR1nmI4/j1KmXf6Fad+EQyU/VEXffh3wKAz3z0o+74ctMEhPWgdW/9/Zr/9bef/keu2v1G286BgF0mQGdhnAnO62yX+Ve1Vt4XdQu9rJY7zc1Q/aveFeRwYqrx7WuPnpz3WzOmnp5ntJo6f/lxwCOIRwg6yITeWqEpS1z3FWNci86pQlGADkgQiHUceAzOiEbVuIwZbfksHNqAYMvGX/xnrnEfNecpAPV14COCCi7AuLXOe4O99HW6wf9RQbj/0pPAlJanp6Ux7cQSz6t7Mzl4wPjdt6oKm5l/w1EgzzA+IWhjQxQWHnIcfI5x3VaUABE5uYCIYtLjkoxWfxQWv+lg9Z0n5iPwrS1z4k0EgVgRqf0w0PGjSykJKySB5bYl56tMzZ9ZnLkT2lmarO0AfAB5IOgkCzigUO8ZTBITUIwYJcvRyugPRziXHj8W2MBM4lCxvtwXJRiCSvbURB6alVBTXUaaBJZKezdi4oUPo5VgAkC3kQaBwuMv8Fg5LYgRI8aVDmA3h+/TfuoEnCgrohxhuULGT50GCGiGoktnDQ/t0NojE3WJcAhx8DlGjJiMWiCAQSJd/wXbw0IEN+oIWnCvAIKCx3BV298DOnrPZeRchJrPcf7PaIBACLDxQMS45mREa2FEwDRn71aW4PdUSqTY6iGCdSpAMMEf0kJsFQHTWph4uMdsAacVgRGJZFQYZK1k4pGJMSryjIhgZZM4tACftnlsVNVgQThhVSW460Li67QAfyub4BDFu+jYMXr6iMfa8L45KWKnBsqpgXIr2NWaTKIivROxlxwDo6UcpCo8QjSGdrOigoPGsIAS+ftIHVHGem+scWzxhCUzBEF4JMqOS4ykDdsACMF0A1b0Hv9C8nAq420Fq6fy55LHa287fQBgXMn+9jFiMrp0glgNe9/SjZVnWv7bA7NqzoQ50YCACS/vueF1d6166Tm5MlQUKkXHrHS5xCMgWLFgIiHHJUJSFJwwAiRZhoU+xPmag1q3veRUT33OmNo9idyew+mb81lEZwnhI74TMUYJGUl4Tm+2rPsrW1vbuhAeQUKNZwtlsfqmndMBYTRTPGuvAfEQwUYERBHxMFxLSBJDE+C78D1zPuFUvNhxVo5XTnKbjZn7UiK79TityraHn3QmegCyCQ76+uBFzSxjqyjGKCCjpqYwB6hlctWa1ZV6kvEhzCBrwfCAzu6at/3v9/7ZBqzBmULyYjzcr6zFAwERoBwHhAQpJCUUTvETML5/oeX8hHa28vzkqfpXSNz9fNuhLaenPth2tq9d/YXoM/2C+JwUEY+ORzvGqCSjxvrQTl9968s3IA1XfDFEpIgB6xEmTbxQ8Wf/55MufRUi6y+vNi1GGeIBAAvHcYSQYELCMkCQPODnOeuo4CXbmtyR99W+Z56/7cztq5//xYfe93+9nx74YGfIUD8uFuRSQD/iueQecjFiXG0yIrRApuClCi//+jdAOiCiiEhAABkDy5VOpd+NBiD4EtaDQmH7GCNKce8f53FcRwhhnCcUO8kTgrybU4G3kzFhh5fN7kzW5J/y2qceSCw7c14hH20Am6JPfRQivfV6sn59eCoKxFZPjDFKRoV40Q8++hGpm9C+ED4DYXFqyFQMKyyc70k/BARfiqOdw7N4onG1CJuiECeJ4QJwSMEDjJ/o8brlbEYlnwi67A630r4YZB7Z5T77ubO0tt309RI4U/hcB80AWhoFjU22qOVSjBjjg4zWR33J3vyJGbNM2/YZ1hcQ9QtUE3mE6pquxVFQW8dxoyLioSKrByDFpMgVgiuAC0ZAyHdngGxwPFWZeDrXWbOTpX17cu6Htmz8P9vOf2jDk/nQixIAnws/d6NRqAehofc/0BfnaYpneoxxSkbN4A2A9c//7O5EtXWCDrLFfcIIUNazAnZXPPOlm24CtrxY1NXy+nK1Co+QhMBEDruWkCDAJcAITM722Dyfy7ZnjrW2Tt47bfKJx7730/s6neyrfrV2w1/4QHf0Mf+vuLU2owmCRsQWT4zrl4yao7cSV94NbgczmdJsbmthnUpO1U5ufw2AF5vD4lp7HWQvF1KiBATHcYXgEuCG397krWdM6jx5uR1s+KlcR/JgelL2BbXgf+yro7+wQBZ9AeYf9xEP+jS94wBzjJiM+jSG9JbP3OQq9fLqKL9IXZxNxABpTK8/t2whfpxswBvMeHO3BBDqi/Ww4wojCUCF0gKmG7BIHEcuv5+pYovfXbktkTy9A1VPHaBpN2fRL3a8AUSAteDmZnBLS6M0NjbZmHiuz0JkWBgIjBCYrpMCcecSSzNk+esnzjFZ50aYoE9XrrRRYkDwjfvq+27YlKA16BrLcSMBTMHpEgK7jhCSQlAcTpUewFLyRL6VWzK19gljZr/QeuHMofrbP/si0SPdoavVFX3azX09rprDOE+UpFhk9cRxnusVBkg4daIcDQVD0L5I34ZEFPXwo+uejAruFmefut2tDFh3ky3X2odYYD1g8sT2mn9/8qmqz9WjC+vHZtyISKDSpKAQ1mzlBZ2daQ9dfEgp/cK+g4tPzpu2/ye1y353e8X8v74Qull7onevvYh4irKX4zhPjH7RDQBITn3LC+j61afyXfl7EhXBTCfBc5EhBStAoCG+grHR5tgnM8vXHRk1NBSsI30LEgwiMeWq/wkgoyFcydXoOXIrgB+MxXwjIkBbpR0PW4yxB92MaYaX2P3k47d0vvF3N+8BKABejjj2U4iKgxn1YS4WGmFj4okxfK13gCZ99wSAPwUAeRG1OTVpaTrlrsieb33Q8+vurqzqqEtUSAZKwjwbj2B8iEhkPRUqRMeY9eSMtFdZ4bhYyN6DPAaIF/UOrkFCnJ4zbXcD+AG2hiUkYyguZFQlFDrp+2qR986+/8kDeBxEBPtNKDRK6FXFxBPjCrXkKhxaEKEdOPdrAL8G8K9vX/mZyX/3f/54wtSZndNTFdk7gnzFXZwyi4jNYlVJCrCADglKa7EQGBCIIHZ86RmtW0cA8MU/f9cqmOQq+MYOkdBI0IRUdX45AcAPx+AiJSCR9lplHVgErgiUbISK/k1h40iY6Gdc8hLjilhIRDBRHJFkI5RI+Pjutvefm/e603vSK7K/onn4ZGKp9yaVefPqCy01tzz31NI/1138zzAVj3ua252My6igFGrJsUKZceamNTMAe+etTyxPVvqu7mE7mClIBEIeEMOrW56ZV013HOgck0FsC5c2wMr63gBzjBhX03UzfVaThEe1TSA0AmjSoClN3QBeBM6/WPDRTv5i0uzpSxfOhH3hVflz6m7XDV4GgLq2Njs+yGj9ZmADY9Hi3FwkNdCjLCCDWVdstAU7ztSqmfULgANjNfkxtnhijJaGaFI6H0VATU3gxkYAzUJoCAzR6WPA6WMAngay/wB8DQCwtqnJjBfZWQsIwLkbYBmgodeotSTkaiT0r6fHqo0xYgyzjfsmOIVQwHCsp7WFcMEaaCKIrAMXuXfOunXreBzmGQlAuQSsC4gMN14vsHF31xgxRuCa6SgXNgxoN0frp3/t4YDWAG0oDSdsGF+naYUcIxvQWU5JQVdHDdkDXDNQc8MZYFfs8sSIMUQH5bNPz1xYVXP2znRd8PiRvXPOEh3NA6xLE/F7SWqYBDWuyCjKMUIuX/dSRWUXwQoP5uiJQNgRZLuT2Z1Prj4Yk1GMGEOGTUxN5bkVyZnyJXvO6Z4+5VS7HOKXfL9+r8LZl9WUu7a3bckcfs1rGnuIficAAl2y5hQAam4GGpphsX7syAPzyDPVgYrZf/Y9k1VnOAHuTbQqR0aWLFeCzpyf9Mw7PvCfezZuhIqPv2PEGBxJ1+TQTcZqZBIpmQmX35SoPf8xVaG+pM9v2Vox/YnDv3zpD7cc3zztu/ltzu/JyUn3du94w1TZCEXkGCLoNWugaUOY9yYCNe5iRoUvRvSHrfrwxD/jdNu/SzsbEeHSxEcRGCclyvRQ64Kbjn7oJN2Va2yMO8LGiDEUtAU7BAVCEHgg8mABEhFixZadpNQlKnVdzZTsSlh+G7wOJNRjWdxKO+XwxL25bNf+nbvnt5w9O/GZ1Yv27Cc6mx0LMSO+hOCakY2inHnnP4cu+9eqzjqOsr5YmKjzqLUW2klAWVbS2Vb5AZqEE9ZCxTk6MWKMbLkxgYigiOAwCwsgOiDRPWSDdja6E0Z7AtcxFWDnNiTPP5qe6P/5rbfv/5fXrHn+xamLWp6Tw7Xf+Nvf/cDrBKCNjY1qfHWUbYTduLFR0SL57z0tiU+goirhVEM5KctOWtidCAeuPZ3vSL5hwq3t/7Ep7CprLiPp0IkTAmLE6C2KJSIwhySliACtSXROrO4kHbTD6KyxjuMBkGXIOI8oJbcTIG11dTyuxNVCd63JhtH/nv/59Ddv2/aqV73wFraVtzDEz2f1Y9Im/69ydefRqHZNX2YGdOzexYgx1Kl1mMPXGzIRIcDAQ6dVFKr2YVy2KioEopkJdz2CjQA2inQwUcIW+nBF+tdx0WiMGNfW+3EExOMuZnRxhjVo07r7nZB4yAoCEgkLSeMYUYwYMV5xy6gIsmbDZl3IFCWCILaGYsSIcbUto3KuW4wYMWJcUzKKESNGjJiMYsSIEZNRjBgxYsRkFAPXpLo8HoYYGH2naTHGX2fc4qMIQhOouR5UVQVavTrUZo5HKUZMRjGuVPcJYD2oaXkj1dc3UUMDZOtW8OouCBr6NReQ/u9OAPCSTOTZ+Ow0RkxGMQYBifTr/lv60xZZNlLSudYUtPJkk0kdyS6rnfuq2RUInphrurNz29snLmOnYpqvptxcm6p4LrW054MiQnFKR4yYjK53y6bIhWpogEQdawexagAgicbVX67Z+N21/oUTMyccabnnBrY7l6y6a3u240T1qpoaVWlVfo61+amTs4cXmfaDrkoYVpUKE2s7Ad0GpATnDtSmgZ74ZsSIyeh6Ihs0Rv9qDrvUFtX7lSGbBH73tj+t/sdnN9jjzQumTpkztSKR3DEPPR2zfC85P5AJ87t7fmclLHVV1pxbtHrK91JwBQgUamb0hK1IfQLIQSbtw1pA50gkR8IsxkKJ0uIQpDu+UzFiMhoPZLMehOVFRFNAU9SJd0CycSGbPu50qQ11LV03TA2Ss2d62VOrVt62s6vrdOUtQZCeA/fvZ+MY6cmTT92QkOOAtUDGQaLSICFnUVElgDhIJgy0bwQ+iQhFPeEIIBCi/lxEIGIQRRXhELHMwqD4JDZGTEZjm2zClsV2YC1wByJBAtup7uSF6dNmzKuvAB1fAL91VkfHhJsqq02ldT4xJWN58hx9YqZKHQ7vojiompYHpCcUTTAOXMeH9iHwo15bhEiUkyj88yHZRBo56JfqEZ/dx4jJaAyQzbp1jPUb0M+FKrJkBicbF3LyoUyu9T8mnju3YFYiMWlqS3vPnStv2d7Wfb7ilkyKq+3hiqmo4IlTk63TwecBZQHXQU1FJyACBASIgkFedB4CiRrYEQTCoa4NCSDERTo3hfrBuCdCjJiMMJZPqDaGXRdEIEQbbH9J4eImuQrS8skqnP/jiefOT5s5YVq6ykl0zEdwYVZ7e83NVVVSafM/m5RI88Q5c09PQuI4prEFyEFlvReRDQCtYCQQnS3qIEoQCFFfY1HiyKlCWYsmtm5ixGQ0nmgIACFPa2HCf7j41z/9vZW/8Vt/k+06XzlDY8HsE2dsw403bT/f05q+KZngCbZrw0QkuG7yjNYJSNqw867joDaVBawAmkKy0Z6VgKS/oULoRzalbTJjgokRk9F1ahF5gBi6XQ7J/+3qqLo9nZbK7tznFlvN+aparwbpXaibZgE4yEwMQrIJAFgFY7QVr6QHeBiuIUCIiJhigokRIyajYegzsc0DKqFWIY1VVW4WsECtYyHGSWojggAmcp2KgzIEiciGBrC2YsSIEZPRSN208EQqOvYGCHBC8yZ0ocp3LokJJ0aMcUlGMgo6L6hRcjkxYiCWELl2V+nGsrYxYsRkdO3QHDk7gspC/WZ8y2LEiMkoRowYMWIyihEjRkxGMWLEiBGTUYwYMWIyihEjRoyYjGLEiBGTUYwYMWLEZBQjRoyYjGLEiBEjJqMYMWLEZBQjRowYMRnFiBEjRkxGMWLEiMkoRowYMWIyihEjBmKlxxgY5ZKa/buVUL9/CwALgUDIxKMVIyajGIN1s5UiuVwR6WMR6i9OJwIiCvvfRg1nQQRWxAAzAFhACYF7m1sDQgrVBJyR2ni0Y8RkdB2QSUQkBJCErSPLvTRkk4IBA4CYWREAYgBkCUpCZiGJCIXQ22NWTPhvYUAcIBAYPzCWKBCRHDihoVXWau35QYqI8i2ZKu+E7SavsiK/LRbejBGT0ViwTPq6v0rIGwN3GiCCEAkgIZlwaIUQyAJsCI4KX0lRK6QCmfTaOxSSiQZs4HsW0AL0ECUCChJZE+TzflABIa+jsrrnkDXkc1JO79yxbNG8WT3Njpzp6MhOosA3uenTT58AwYOHTkx6xMPkL7Q6RH7YDE6KrjqPWJc8RkxG14ZgLAbrOouwt71SRFQgEwThT9fpTyblGMm6gGFYnc8Zgq8IXd3ZVIWYTE/S7Tzt+UnK5ZMyoa5tp5M0nUjgzM5ty+ZPm45nK+hwS1fPRGR7OJgz59hxBPAh6MT0Rg/VX+pQRDokk9LuJnui3wXAiTJf7IvRAyCysLaPBiMisvHsiBGT0VWM6DouCOmoJQCVI5LQMhFPIBx0W0FeOeg6dWLKvHQSp6oybYc8P0XacK6mrn2/1dTDNXJm59YlsyZNrNo+sXrb8bb2idzd6Zp5846cAOBhEdq++78fqHly1193ffbrS86HZNJd0pNgd9FFlCOTLwP4chQVktKrJ8AKmvtOVJsBNDREBLMewPp+LmPBCootoRgxGV0Li4gdkNY47bekdynXO5dM+ee1pQ6nSs7v3LJwcvWkRafqK361M5+vQT6H3NTpZ1tzOeTTC9D5Tx9/94Jj537nxFd+sfDcxW4OAOwt+v1kmSv4YSvwQ4iAe1/XBEJjiYXTDIqIRC7+IwIiKv3DxRjYutkQz4EYMRmNFliugOKc/qG7pOs3L3ZzDkQPADhb5u1//wLw95CNUGgU6U8kZbihCUBjH5msXw9av16EiOxltcSNEQNx0uPY7ykb/t2ECJQI3OjnxY+N0UPAsg4sAmpsbFQiQrQWhgg2+jnwo/C68CEbNsAWWTUxYsSWUQwIEYyE52PDs1I2AECTIYotkxgx4nKQGDFixGQUI0aMGDEZxYgRIyajGDFixIjJKEaMGDEZxYgRI0ZMRjFixIjJKEaMGDFiMooRI0ZMRjFixIgRk1GMGDFiMooRI0aMmIxixIgRk1GMGDFixGQUI0aMmIxixIgRIyajGDFixGQUI0aMGDEZxYgRIyajGDFixIjJKEaMGDEZjfKrjNsox4gRk9G1w9aqsAPh+fP19VAKgMQ9xGLEiMno2iHvpSpBBKKYjGLEiMnoGoJIYjctRoyYjGLEiBEjJqMYMWLEZBQjRowYMRmNNpCsA6P5fhYREkH4QPhA+IgRI0ZMRq8wBJo2wNKazZqIhAjhA+EDgPQSVPjgoocSgSNb4G4pemzaBCf6PyUboQqv37ixUYms45LPKyW/GKNqekT3ptw9k3W8sbFRxaM0NJx4CIaABSxQK/uxEPV/Jqh5bzt2LuvaiUbsagJ27lqGDU3rNRHZ/vMTkcHkAgj6nhoSTcNbANJrkYlSEPNLOIjysrZGr1ndBUFD0R9uAtAIQVMjoXGZYD2A9RsGvjACIrKFAETD/xLXBOvXh+NRMkaDYB2haRehsUnQBEJj0X81gwp5bqsLz4XjafpGp29T6n3mImyQeBHFZHQFUgqgTBYQqLeLwhuk5f8Knft7X5TjL7I/wLyHE/LQ235Of/g//qqjsgrHrCUBi89EbVYkYJXUUEuzJnf4PHSPn89XUM5zRHuMCRNajicythuAgNANiywq4f/gW2+bd+dbP7KrvuJL584ce1yfPbsSZ88Cpw765kMbNueLrk3ChccAUqA1vgb0yAlvw2ADAIgNlxgxRCwYzWBUgZq7IGvWDPsPvoI3CSSb4KAFgkbYiJCKx2gQjJQoHAAJAHkA9qL3blp3f8pfkFBTpgBTpmzD1JseVOfPv2H69z+9efJvbPjs4yKgoa8pJqMYg/qypEgoQ/AAkgokGIBGgnRkoNMUsLuYqc/5DX/XAL0EVa0AAiqkGxUSGTQ+ATa03sUARmCoG/YNr/mFi57H8qbHy09MQGqnPyULpzDhZp394KN03BJsZGp1sIOejrZkTWf3osSs+Z0vBu3Hs9ampCefgNaMmsqO04lM0AEfQBLdQYCsOwH5TT9omDv/jnfvn7P03AW89DcdR9pr0d5eC687a2+feaAHLRDshNAG2HDxEABbRZTpArzQVhwVuwUAwKc1rEML1AHQg2JDxW6EQiPw1L/flamYmFW1tUBt7RHU3nyne3LfwzO2b/724tc9/LMjuIAUXKRhUA0F+Dm3uqOjboaT0EglNBynh9zaGZkTR+purkzvN7WTetpsgAwDtRC4ADjX88wsa9wKpYwopcns32gm1Pyg6q1vSvz4NzbgcQAKGAUEHpPRmI4JwBopiVVTVJxC0Q7cPzucCv8Np6iMRUDRQhYhJUIUvZaIoAhQQE6YkCLmlFKAS16B4OrAzsxiwgMBNZMC1NS/DBA/6E5iQDwk4YX/GUhIeE7objoKMO2QhvueI22et3a/8W1K6+mTfZkysYWErIcUncQsaNwKbR5FJyvk/UCpnTtXrl5249xfJPn0GXAQ5Dv1/vRK73PXbLcXsPUEVvOSYE/13ztVE1LHD6eWT6zbn81UBR40XAhqAKRwCLTqthdnApxmslCOgd3/S5pCT6amv9oq066EHBATgFR4wxM1gvqJ7eFmU2A2cxwz5xyN7qkDTqCPlwVIV2rARlwjBKMBliyqMl5PvIpiMrqSLhuVea7/Hl1245ayzxIBRMXhjcIrmYyF9Bkf1PuCQjkMEaQ/9bkR04n0WQUCkT4bDQICCRGILHlWQZhAKcchgPzCn6qEciYW/iw74c+EK1h163ZA4b2AAqoJ3S0VxwH/c9cqjEQEEh9wXJqFys7fh23HrHkCSEgUcCOiiC4vU+kXEUcU5bE9sJYshFkg0EKCXmIVIbK23x0UJkARICASiYi4NzYlQkTU71ZrWHaMUfFBUUxGY4nr+sdBBngBlX+DDPKhUsKMAoDYgkLCs6Vc2o/men+31mVWMCJiXS0khttHg5umAwjayICckHAhxZdNAw0xokAYAYxekpfSNA3Vf9D7j3XhE0t/Fp+ylbuXMWIyitF/XQ20TMo+q5QAgCMhfTFI1CiyWB3gspIeYsJAnGcUI0aMGDEZxYgRIyajGDFixIjJKEaMGDEZxYgRI0ZMRjFixIjJKEaMGDFiMooRI0ZMRjFixIgxnsjIxncqRoyYjK49EgkbVU/HWfsxYsRkFCNGjBgxGcWIESMmoxgxYsRALCGCSBjGwsJAYELRZ4oac1ys8xMjRoyLhUpFRr/29qgmo96uDMpmUAelfKhQRVgDmgBRMEYg0tuxAaWCigjV+GKyijF+2UZ6FeWkzBpgOMRgScZkdHlsZACgYsLqb6PrV57Oy6xcT+USIlVvEEypqcnmITzZybAC29K9AAgIMARjBIAYEer3EgKRQIhDqdHYZY0xesmGIJBQTLifsi0JOQ4zHCG40qsyDADQDAQmbxGcUwpHAODUtGkSkxEuScXPAkDFwp9sAbAlfLYDq1dL5nff9q5pH/iDb+a8g6lpCS9d7UyYNB35vXOtpRn5bHphqpIrhPKTiU01iTOZ0wgJq/hO6gDQCrBMRlsRod7dRQqtbvr6k8UWVoyr5VgJBIYEBiTsqIhsOAASRUvWEpBXsBS0QBIXkHXP9vRQR2Vt50tQ0451t7lHKhPHzrHbefb3/uZL5wBgw4YNOiajy7k368BYDyq0+6K11PPBrTj4wf8JAD2nwvY0F4psnh4AScjuBVXI7K1qP1M9pWJidYWbyc2BPT3N604ssCY1O2/S8xynu7aqqseSTc1QSUNQQK+VRQCMAAGHzRy1hbWFBqKhWHRMWDHKWDJhpi7BQmBAZcIIg0HBRS2U0qRgFawOOgJfdXZ2TJeKVMe2VDq7h1PVR8Fzdp85d65r6qSzp1Dx/laa/7mevk5Ip8sFLiR20y7XQtoAW9xsUCC0ft16Wo8NaFoOamws86b1ntDSvV0AuoDzp4DzAPBk+J9+9OjIfO0TD1S9+8O/kmNHJk9PpGbWnzrh33Nrw/Nn2o7Wrk6nbF2qQiqt9EyH2DpjEjPctBAcS+Aix04LYBgwAqsF1kIIZG0Yr7IgQISYw44SHJFWjLEcnyk00ZSi2CSLAFBKAeQwA0igxkLOS80Igs1wEmavd9b8z5e2rDGrVh37WcI/eOHIS1Oyv/33z8kvn58Z7bqdALYXvfWzkKhHXJnPlLHQPJLG+cQhrAc1LQc1AihtX0zD6oiagByelkLb0arzPdMnTJo7PQM5Oh+6ZUquO7XQ4eRkN2MmWcnWi+XJxkvMTKQtQv/dRv0lBPANIC6gQ8ISgYiQhC2IeutdCiRFhTY4o+0eWYF1K4RbTlftmnx7x3IRobB1khCF/XtqzIGa3Yq7p5mA7ViJxRWdNkWGDUnU+q7X6mUWYgbgMKAEcCzAKoxPWoQ96jygx2OTSucPg6iFK6vOdxyjn9Xe2v5PIlA0Uiup9Do3wbmoZflOCNaPDcK5bruD9LWAHmgCCq1fT7R+fRTPbgI114MaGiBojkig2bc072geQB441QKcAoAXw0/IA/AAOJAt4naaTHVHz+S6ttzSOcY/umLVPdvbWw/Vra6u5qozLZk7Z8460eb57lwYZ0oyaQhJS2ALOMwgCZsuRhaWaIFYitzCvu6PIsTEImLBYe+12C0cLtEQwVobnlsQiYWARcBMIKUkJH+Xo3tSRDRGAM0wnpK8Tz0p9o5YOK0cVJ/o6aYeX9uztdM7tj+5+Z4pixcEzW0dLZ03zN53Htulh9b2mLABMDBcIhIBNTdDNTRA0ASgsTCPBURUfgPdMI5a18QYwsLqP15UsK7QAKxfD7thw2DVvAzAVIhQbu8PF0+oqtOZF1+cf+PKVdtqZs0+lzh7YvItdRM85SRlOlNXvfbVTKPd6Y6rlUpYDhuYclgwHNiwUaG2gAGMERFhhHEsseGpCziKEPT2AbtSVtYosozCFr8SNrQkhhVLRCSWCGItFIGY2IpSFMYCHQLIhFaNckL3WgtsoGACCvJewlTVdO9o76iQbGfF+dpq/yDgnayo7TmAxMxzeX/e8bO7j+bn1Bxrp7soF+7lwVAXyWgC0drLs4gQJz1eaxIQiibzRRYOFbVjvUoWFga3svqIqqkJVF+wsAACLIgoGxLCvvPhyw4d63v3uS+EPKEgEGp/sqbSBpUVk29cVIfOx2Yhh6mt7bVL0ulEXUure8fsucfP53qSyxRTrXI447ge4FiCS6GFpcOUBphwVxdDsJYgEEsEIwISIY461FJx20gaBRuU9MVi+sU8oucJIAbAREaUS2H8zmEF0gjHQEEFFggENkiQ1rZHjLnguvrQudOTKhgVR5JO5+FUKnvUzXhHObPyTK7VObFzF8sd0569ULemS4CkCeOKBZyIHkWRSwkUtoLRBUEDpLn5fmpo2GyxHsD6PmvsGq6dYqODwnEkG1tGIx9MRURmkIFWRScExWQl14KwRmBdIYxjNVJjY3g8uHUreDUA/BCGBrWwFADtAKSf/Ku7qlbc2+5ufnn1vffc/m1/wsSeqmxb5YJ0ZaqK3fwcmOyUwFezYZ3J7NgkKZNiF0CCAZjw0EVUaGFZwGoRsYoktK4MQkOncN1UsLSEYN2MqEu0jKQvb6KXcAotb4XIirXsMAkRW7ATdZNWBLCELSSFAd/CBoAN0oDojkBzd7o2t/PEsRkTqit5CwWdZzKZziOq2p743jcfqF16y/HNNX5HbtpDZ7Phl06Z0L0e4n5thVMgmoK7tH49sL6PaGQUEU3x73aQtcPR2rAxGQ090L2DtWXLFnf16tX3Aug4fbrr2LRpVXkAuQH95jKEVsay6vdzNBHWRaQVxbHQGBFWF4RfDS0ynHJDix0blyWmTK9NTlo0eTLy35tucjy9u6turqiaGV1Z/5ZZc0+09rRlbky4UmngTnLcrFUJZiQIEB0u/IKFZUOLy9ckiQor505X7ZpyR8eNZcnoYM1Ohe5pRrMRIe79VkKKCcTKRiSD8CeZkGzIBTwD7RMCLw2XgxYrciGR9g5bqmhhW3m4u6Onq7Km64j2ceE/fv6+qre9J9H86y/t0nd97JlceMGuxWDnEgSIBWMrVC/RlFreoXkoo4BkypGNGS6RiEiyo6MjU1NTUwVgfrR2ni1aG3Y0zX8abS5ZgdFF5E06MH/uuGqVtRBjjKcUnWfmcwDOATjS3e13V1YmjiNMqjida8sdC+rS2Wqgh4hywyW/rVu3qtWrV48VwiIpusKmpkZuRFPhpJB60+EGdQ+c6KUBPvPRj7of/cwNzrf+fkfDO9/2+bbujoo5VqenVdfXT7ByZAbr3GTPT8xzmWutI1UQnXJqkbhwuOLopNu65paSUZtIbfWB6oNc2T0BRgEUEY9VQN5AW/gMp9v4lCPSZ51Kvf/Ekek1xNX7U+r8oYk1bYfOtKc6n9nyQdy8YsczX1gPvWHzZl1MsgN601GsqEDcaIE0oRGNjU12FBHNQFYNIqKRYW6ymXPnshWTJ1ekACwCMA3AVD+vpzgJZxozpgGoD3w9XSmnkhVcEcD39ZdF9J+n0+kDo42UaLSRUFdr18pUZebPHJfXorhyYxgwxhoC2ljxOWvtBWY+lu32OlNp54RS6hSA056Ho8agM5NBFkB2OFZWkVuIcmQ1Bqys/hbWalhmGGvDBTwwYZk+n0qsg7Y3T0frf9R7fmK2Dpx85U09Pym4ykWWUVV+1+RfGdudrJiQ23Jo34LJE2v5GeOfPzOhru0oHJzDvN87g6Z7ztPaR0z4+YXQpR7se1CR2SdoAoqJJvoe1ySxrwzRlP6UgdymctYMgIozR9qrp86trYiIZqq1mKYDPSWRdKYBmAKLel/raYmEkxzOIYFIoQAKQJgh/H8AfJqIeqLrp9EcT7oqcaGi3+tE5JO+F+QlhIkeIiK26GFERItIED20iBhrZdgIAt1tjDlkjHneGPP9bJf/hSAwnxSR/yIiD4vI6vb23HwRmSQiqRF8Hyd6qMJj40ZRIsJRUhGNwpJuEgFt3NioRMCbNsHZsgWubIIj4dH3JVxz8YbvDLpW1q0L/4YI1JYtcEWgZCNUdD0k13jDjO4bRw9V8nAKYYVhfk6liExraem4QURuF5H3isjHAs/8XeDLl0XkMWPMyyJywssHZvgzeuB1UbRueqd/729Gdnmefn9hXm7aNPzvM24so8JZNBEZEXFNYD6sXPVHABYUjJwSS2S4n1uwTkrjAFTyGBJBYLRS6hxgWwGcC3x7LplyTkcu4akgwImuru7zEyZUtgPoIqLOkRJwuezbaBeV0UhaWAfC+r55M1jeDBFgbRSva47uZVF8ZjQk6BUsgsHWwnAsGhFxAVTlO/K1Oc9U1U2uqAcwD8DUwNOzmLleuTzFWjtRBJOYeAINc8lba6MxY2GGDBCwviRZkaI19ssgwJ8kErTlWrpudI3jQg8BWAfgzgIJRVmqV0PjRUp+pzLENfiHhHW3FyxsGzOfD3xzTjnqDDMKpLX3/Pme7kmTMm0A2gF0ElEwXLIea4Q1CtNCBruPdpjxmQyAGgDVPT1BdSbjzgIwC8A0Lx/Mdl13EitMAjDBaFuvHM6McA6W3TSLMvDxCne6EADKWmsCz3whmXbXE9GJoU60xzQZFWIK0e8Lg0Cvd13nvUWWEI2y0gEpM2lKd1Ee3u6GbsC2AWgzWlqUQ2eZ+SSAMwAOtLXk2urq060A2gB0EFH2UhZbc3MzNTQ0FFkf44+whrBmZCTH1iJSC6DG9/06Y6gmnXbnAJgBYHouF8xJp90KANOstRMA1DFzYoQkg8uxzq8i+jwRixYw/hLAZwvzsHjtjnkyKj72BfAxa/E7zKgrilg6Y1xJrxxhjYi0rIXPHJKRMfaCtdLiuupEZGEdzuf16VTK6QDQCqCdiNouceFS6WIZLaRVTLARsQKANDUBjY0jJpopAGqDIJhgLdUlk85cANOttTPyOT0nU5HIWGunAFwDoJZ5WGvBDhAgv1y3abTMYw3ABYDAN3tYqXVKoSlau684IdFVig8JgFfrwPyb46q5Q9xoKbKSaBxJfw6Vxa2GGT/oYOYOWLT5QdCaSLrHIgvrqJfVJ5IVTltkYV0gorOXaG1Qc3MzrqSVVWLJUTkrYphuUwrAFAC1+W49yU07E5XC3Ohoe7oxdqpSXAdgkrW2mpkrRmAdDBWNp3ExE2n4a81a+z1m/u2CJskrSUhX002bnm33J1fUJqoB3OZ5enky6cyy1i4GaBYzDbwbWQi4V42RxmlNnZQhrhETVmRl9TDQCcZ5L697kinnaDSZTuRy/jHX5VbHcc5HpHV8BMfOgxFK6cK1I7W8RKTW87zJyWRyQk+nNzlTncwAWGytncXMU7W2Ux2H66y1dQAqR+A22euCaEoL96j3uw+DdNDDjKPW4jBg9zPz9lwu2KWU25VI4AgRdV8PeUYTPA+Tk0ksAbBMB3opK17IzHMBTB3CZLZFbtB4JSkMld9U8rsazjhYawOAu5nRmuvx8ulM8qi19jQzn/R9HBXxWpPJ5LkoJ+Xk5U5GEZkKoB5AfUdbbmpldbpCKSy21k5n5qk6MFMdpWosbDXAlSNwm2yZ7zse3KZLmROhKgHAA41f4GtRDh8GsJ/B+8DYD2AbgMMAWq8G6YyKAPYAqe0ygGs3wfcxJZHASmtxAwOLLOwSZp4DYOIQ5raM8oDhtSYsHl4cy0aymdzh5YN8MuUeZ8ZJAGeCwBzT2pxPpxNnESrXuQAmd7Xnp1XVpqqttYuYeYo1drq1MpkVVQNcwYzUCNwmGSJr+Xq9r3ao+2iMtQScZsV7PU/vZ6aDrqtebm/P76utTbUOlIoSrT0uiSna6ykDux9pDJQVLSJuVxdqqqowE8BN+R69NJVx5llrlxlj57uukxkk/+h6J6nhklYxAQzXLfQBq5hZDfPvmgGsGFynRDOYu26ttYqZecDhN/Y8Kz4Ai/2BMftcV+3M5XIveV66o66O2oeoKpD+6gjX7jCDRvHxbelxqAxSiZzsOtVVVTW9apExuFGMvcFJ8GJr7WIIZrHi9DAWBltrKbrnsc7T0IQlRTszFSwpZjbDsGLi8R04daQsoVtjBYRWZj4MYK8xZrdS6gCAXQCOIUy8tYMkZfY79R2NaR80BnNMeid5VGdlBrkJSfSgHhksNcYsUkotArAcFgst7FTmAUnKRiTF17FbMNJFFY/PCBIcRcQpl9UoAoigXcSeUop3+Xm9S7l0SCm168KFC3snTpyYHWRTLiurM1byzWgcJcKhJHFywApoEUkAmAlgaXe3t7iyMrnQGHujNXahcriOmVMjiEfFizDGQCkchZILHmDL6zLWnlEO7wGwx8/7+xKpxF4A25ubm7vXrFmjhxHXGXOkc50K8guVnLYNWj29ZYu4q1djodZ6iTE0K5lUN1ljVwA8B2QnMLMbk1SMXgIIpeOGdLEAdFtjz7HiA9ba3VrLzkRCHQKwH8CJQSx72rp1qxPJ29jxQjpXnIyKJGGpnA88mgesTNB8UJKKMscXaI35joPFAFZYa29g5hnG2HqlygYXpajMBXHQfMy7VxgyrmNtTgTnROSE46htQWC2WyvHkklnX1NT06G1a9eaYayl3tOy0bqGysR0S7S0Lu30ja60JOxAR4RNTU1obGwc1Rq8ZUhq0IEVkUmR0sBMADcaY28yxi52HJ7MzJOGmRsTk9ToIR5bfJN4QNKBz4wW7ZuTTkLtAvB8T493IpNJHgKwd6Bi6DKkM6o37gGKjWkoDbAodjXitU6XUtpBRLJu3Tr++B//z3eRoncoB0eYeV8QYLvNeS3J6uTZQfIYyhXEjpWbwsOZRCIyIwgwnwXTVQK3BIFZqZSaAdhZzFw7zLqnmKSujrWDgTKTwzZR9qwIThJhHzPv9Dy9I5l0jgE4MlB9YLn5MoY24WHJp4jIZM/zJiWTyXkAbvC84CYG+W7S+Rsi2nsppEQj1aWO/v1Ga+2fMvPdFwVPtPGUo47B4pS29pDj8F4AO9rbs6dqaytOE9GZEWj9jAWSGvZOJyLzc7lgVjrtLgawwhi7VCmeE2UhVw6zZorGSmPEUUg6g41dCyxO+H5wIpFyX9IaLzkOjkUxnTNXYpMaJfryFykdDHoaDUwNAkxxXSwGsCSfC5al0u5UALOtsdNZldZx2Zy1+FxXl/9/a2vTB0eij0TDFUGL/n0fLP4EjNeXCdwOerPFAgJ7mpmPmsCeVi7vMQa7rQ0OuK57dudOnFixgvzByLA4xjOad5tyJDXIDU8DmBUEwTRmXqmUWmEtFgB2nghmKTVg0Hw8FxaPtAbLDpd0rLUdzHw48M0pN3SxtuQ6g2PpavcEER0fpuUwakmnv/JBb7ssGSLcUAdgWr5bT05VOku0tisDXy9OppxpzDwNQB2Gr2SgoryoTj+wn0ulnL8t1kcajJSovBSo8Pr1/UjoZgAfB/COKDmwoDzHw9yRMMRiabfWntaBnEkk1R4Ae/J5vTeVck4irItqGwbbj3o/vNzONEjOSE13tz8zlUpMdRysCgK90nWdmQAWWiuDFxb3T0qkcaZ+YEtOLnmQYuHjRuwRpXgvgJ25XLAznXZPATg2RK7OiEXYRoFrNaTEiojMRIDpntVTk0lnJYAbjLHzFfEMAFMwYKmOjXq1D8tC76ciaa09z8z/DOCfCyoSA8WcaTAlxnw+vzSZTP5XAI8CSJeRq8QlKssVP8PgAeULPADnfN+ecxw+4Di8zfP0LmY567oD72RlTOjevz36RPNH5q+LyCTf96ckEolFAFbowC51XF4AizngAQuLpUxN02gmqWGTjg6MsKsOw9pDAA4w8+4gwMuuixMAzg5U+FkuJDAaLe2RbraRMuXM7u78nMrK1DQAN1mLRWLtfGKezIT6Qe66GUDV4EpI254C8A8IRdvay5ESlSOh9vbcwoqKxO8z44NFsQxzGSR0Kf79wJIZYRuvC4A9w8xHAOwzBi8HgT6TSjlHjx8/fnT27Nm5EbhRdvQ1fSxbWFz2dC967WTfR30igRUAllttF7GDRTqQhY6rqgcphrXMbK9RzZ4Mt/AzdPNxArD7A88eTaad3QBeOH+y8/ikGdVnCxN8LMYhy6WaDGWRiUg1gMWRjtNCAMuNsYuJeBaznQhw1SB/UqN88TG9QvfYoE9A8YAx5n8rpb5CRCbsYxeSUqllNA3A71hrf5uZa4pI6FrFI8pLeAqcga7GWpuF8AWQPcbM+40x2/2cOZmuTBxCeAJyfhjHkqM2pb4cSQ1WWHzhwoXJEydOrAdwc77HvzGVScyyFkuttfOdgfWay1kmlzNZS8shBlUNsBbnmHEo8PQhdmi3UmpXV5e3p6oqeZaILgy32nwUqliWujdD5uSIyCwA840xM5VSSwAs0YFZzIomAVzPDHeEKSTXKhnXRrWLhZjSC9rov0omkxv7GgKGgzQLwIcA/FakISQAgqJufzQGhMiGmuSBteiA2FOFTNhs1j9aVZU6BGB3ZNKbYeRNYbRlw5ZTahxC/SB9/nxP3aSazEy4WOXn9dJEylkEYIHRZp5yVGIYhcXFi6qccmOhtfWA1rTv6Wwi6ewFsNdau5+Z9/i+vzORSJwE0DaIFahK/94oug/lLI1BmzMePiypuXOxEMDcIDDzXFfdYC0WG20WKkfVMaMWw5PMGe0pIYV5oQEkoznwfCLpfALAr0hEHAAbrMWHGJhaLn5jLQyPHaXFEWXNRujQgWlzXHXAWrtfRHYrpY4D2H/8OA7NmoX8ID562cUxGohqAJIaTP0gk8vlJqbT6SUAbtBa3+A4zhJrsRCw0wdSVox2vAF3XB2YLCt1BMDufN4/mMkk9gLYdvDgmeMLFkxtGzBJcJM4aBi144oRZvGrrq6uuqqqqsXGYJ61ZqHrqoVamxsgNNtxuQYoH0COJHD0ABYOjfICajuEoRBE4m5/RSUyA7MBvMparADs7UbLKuXQBC45urEWwtxb6jBWkvPKSTYMWD0dLTLfGnSwwhFmPhAEZq/rqkMADnV2Ys/Zs/u7Fy9e7A3W1HEMkNRwCoszACYDuDGX9ZalK5JzAKwIfH2Dcri2iKR6jLGniLDHamwjJceUUjs7Ojp21dTUdBMNmLox6lzjMn3veTi97k+elMz06ZgKYFEQmIWuUjPAuNFaOx9h55FqHuAotESCZazVOZbG/8o12fCMsceV4hdyWW97uiL5LIDno444UujPVPamtx5srambX7fUGLNKKXUTgFuttQuL4knlzEXG2CoULUtSkaAVDZTbYo3tBuGkUnzAahwUMQeUqw4C2HXhwoXW+vr6zrClcPnFt3XrVl69erUtdTdHwQIcltAdAJx+6XTF1JumzgSwLFSExK79+/efG4igI1dXlcSkRgvpDNu1EhGno6OjqqamZi6ARV4uWJRMu7MALLXGzgNhMjMnR6hGOpYKq4eMAVprxWjbyoq3keKnONRd2rp/P44uXkxe2Q5C0eJibF2tgNXYmXqQli+fL8yvCkoXExHBWjsZGrd5QXBzMu3ebLRdRYzpA8hu6DGurHgRUVkLHiC/qmA1BkabC25C7QewKwjMSddV+wHs6QJOVIUiWN4wqrRHhZVwiS4JRTvjaCOdizqgDCTTEb2nsqUlW1VfXzEXwI093f6iTGViTlg0beY5jqodZE4PdAgw1tQcpMTlGijk0WatPQxgqzGyxXXV9rZDbbsmLJjQMcRhQ+9JNslZVNIUp7u/5DAgAmfr1tW0Gh/FzlQdLV/eaMpNwMjEXhY9Vmpt7ndYLRSSKWXcn/Ei/TqQSt+gp47G2Dal+BiAffm8PpFKhcFbAAciU7VrBC7fNe15NkDlth1l1h2GKniOFkZdviNfk6pJLQ9jZXae4/AiazHXWjPbcVRymI0hygX1x7QQXNkwhkXeiD2pFL9sDLaK6O2O4zw/SNmMc1Ge4XoiLEeY9dQAIYKh3O703kTaOWTz/tZnt6y4UFXZ/eOV/l8coLXvNsU5UBs3QjU23h9d1XsI+KisXw+7YUPZE486AMuNMcuUUndai5WAncfMdUMkWo2Huispk+A56FG2MdZThBMWfNjLB8cSSd6nlNrred6+ZDLZEnVtGI66H8ZzN9lhNKccjHQyra25iZWV6YmJBFYCWKQDvdBxnXnWYjZBptHAWe3F+VgYg6GIkeT3qTJ0ezqqM30cwAsA9gHYOYBxUpjrUZIxS78NohmEBphyoSHK76yTZF17eA1GIdcBSVZgC7Sz/dCRScdPnZj9/MK5B56dseb8+TDwPWSxoB2g48dsz9M3JpPOzdbiNgDLmDEbQGKIPlfjsZnjsDOhrcUZZhzzfXsMsIcTCWd7NuvvYE60ptM4P1Ar7LGojnCFqsknnD/fNXnSpKppAG601i4CeAEzZmlt5jqOqhxkrIX5iuZXjTbYoYjHWrQBOMSMHcbgaWuDXa7r7i6X31XqbhU6zwLUb8yISjO7E7iwuWLWtsPL71m2Ys/qiRPazzjz9d9Q54s1JpPpErEMgoAYilMEuAIIA56DINAnmFO7errNjpf3rji+Yu7R79fdcfbwMDOcy5ZhRBXBSwHMA3Cv9s3t7NC8qDBvKOtpvElrlGuRPaiVaI3tYsUnjLHHlOKDAPZrjZeM8c4lk8lzgyV3jras5EsoiSEA0xG2rFoEYJnWdrHj8HQA8wPfzHETikYw1uOxyLi/PpMt00vNIgDjsLV2LzM/l816L1RUJHcR0ZGh1nRo2fTNFxFEVRylxKMgp/9rRdvRf1lYN8NbpHu4wUmkb9R+7kYnoepQZ2Bb9YvOfLmFOl+skYqKLojlwocKCAF6P1xIucRIhuXRUIygg8669R+4gSZ8tmOw07iiC1XY+lEOg+ONZqA6IBGZEgRY4Lq4CcCdAJYaY5coVVZew4xT6+mysqGNsUYpPgngpNX2MDu8D8D2no7gRKbGPQ3gzCDiX6XjeMVIaiDCGazsQUQqAUwLgmCK67pLASzxfbPYcWg6M89C2BQSsT7URd+37EYWFaMfdlzawszNAApicPkh7tWwi4UfmP6dif/0//23+gUrKuc4tHeVySdup7QsgRcs4croE7UAHsEYCVSa2Wq92VkgD/QnIwGUA6ACQI6gfZG+AF0YlnCUsBHOq6lvnEM137swHDIqDmkQAdZCAesEWN8ve3cAglroZfXiZIXzKmPMrYrUDRZ2QZk+UlKSYDXehclGqtdTqKA+EwTmmOuqvcZgd64rf7CyNnUawFEi6hlB7ZQMkiFNI5F7EZEpAKZ5np6VTDpLrMWSINALk0lnWqT1VDFIMuBFpCMA0/WjSjkQ8WSZeZe1dg8zPxME2Oq6OFKonB9kE5I+3TIQmsBoLOdq9RoaTATbfvRtC1xv87pcJ99XUdFdn6q0Gaiw1Qk8wPgkItH6jPiCAFEZUjbQzzkL5K5eMrJGCTtCJuAOkDzBrl6uxJmHjIRf1TMQT4EI1li0qbyeQzcjOxQZ/dtf/VvVzUs2rl992+Yffv1f13S853/98sVysacB4hy2jHtXjbB8ZbnWtoEZK5h5MYApl7JbXCckhcH7rNsegE9Za844jtoPYK/n6V3JpHMKobjY2WEGkwerJlcA5gS5YAa57uRQFsUsZ1KzlYOp1mIK84BZ8naEkjTj8X7aQVxKa609BMEuVvyi1nhWa+xPp+nAUMRTfM9EwGgGo6EQWoEMQ0/KIYLO7aj43dRC/x9xUkOMgjH9iEei35gYrBIEpCT8RhkF2+5/m+dLYy8ZGa2sW225syWztWZV961yWGr94NZ5idTB1e0twas9nbq3vq6tkitUremxRomeQIvRORAZiQiFAa3OenNo+kmVyLrtFyoDsrSnarreHORu/OfUvGd3F5h1uBpAA0TwpyLAHLi4CxYrwbhRa3OjU77Gyg5xY69HolIDUICxsC3GyFml1CFm7DW+2a0S6iiAEwAODbBZzImsnBkAbo6CyLMBO2UQ2d0rLWEx5q2e8ADvYiPPAucY2K19u8tJ8OMAXgJwqpzUc0l80BYRT6/V0xcDKuZ5CxGksROr/YplsxJzd36PiHIDkZG/O/NRty74Z90GDUiCqJA0K+AMhVlnlmC7AXb03iBI7PQ8Z++WHTeearjhmS+v/yG6nDKH0q5sus+heZvbgS0vAngRoH979FV/OfFL//apNGqqlinsWQzAG97YdgOWWpGj+ppM1iWHbkQN3Zj0ns0D+KOhJlqpeV/GDTBRfsMZAM8W8hq0VrMcByusxW3MWAlgpbWYEyUs8hDZ4+N18g/03cqTFEMxeCqHOkk3AYBKqEJAtAOClsDTJ52E2gsgY4xdDIvpljExmXR6G2T2edRcrmtK8XUp4LpsAlDanVcVxs1o4ytH7bAWLzJjZxAEv3Zd9/AA7pYqE+8zIqCmpkZurG9SIlFODxXuQyFWbAiHZyw+cpjv8oLEGxbOPzLBHlLzOWPnOvYAcHrZXABHZR2YNpQzHoRAUCCxBJAIhBWRF7g2GQTN+Tb3YKau8okgOW9rsvu5Y4kVXndIIc/0foIzUJ6MbEQC9fdbYDPQICD63QtfvgmIdsSfFx3byTCWgALARrOFgXZaoXI9Kg2Yka+mkNmlvPXUTEBDoYThcPT4YUE5kRmTAdzl+/a2RIJvNMYuV4onlC6Cohqh8ZDEdtkkFZXfF4+7YkYNgBpWaiGA+wFAKS4udhusmtwBrltN7uLarX4EbC3EWnPKcdTz1mI7M7b4gf9y2kmfUqr/oUNRgXaxcoEpPTgSKVg9Tf3/r+OTE7sPfuKWc63TX11V1braHkjNsGznzF1CFSANGAY8gWgFUcEF5HbLyNYpLCehus9X/GZm+fl/C4sxcgBaoiLocA40A2iI8o6cMkNmac3jOvzH5t43ypbV7tatwOrFW8Pg0xroS5n0IqRAWh05tmoqsB1AcNknNcXWk2yCI3K/g+YGoGG9FCXDdQDoQNg474tFrYaWeF5wTzLpLrLAbTYwNziucsssmLFae3fZJMXDaNeMixMQFXDdt/wuZ/VwUXpGKyve5Xt6WyLpbGHGk52dXS11dXXtQ2QxF+JzevB1wQYQ/Mmjfzzxgfs337Hmni11KoXlxjf32pa/WFxZG9RXTj8cnm4FAPkE0yXaWiaKmlM6JAQhwsgOVEWElAQG9VPPbxcBYT8SWFTEGc0AGmDXFIVonCImI5snZCry8/Re9Ye7di44uvXlO7Z/aMOX9tAa1sBWlOQUXCJxhEkDS1fRi+gNql8uGQGnfrqyYtpD27O0hnRIopsBbBjQvSMiHeXiPBk9ICLJzmwwvbZW3aK1vdFx+JbA17cphycys1PmJCcoce2ul9hG3DG3fGlQae2WKs6yB3BIKX46l/UOpCuST7Pi7eX03cu1ryYiXbTuODyIhgx6sHBsyn8y3Pn6bMun70tV2Amq0gKKoZgB34f2SODBhKsfROHZlwBQDoPgAKgUSCfVwOLSjAZPZQDDR06C5i6C9I8POwACBpQFbDEZCYkGHEdqUYG/vvHmo1iw4JT/nve4W1jVPNvTkd/xy8fvOT1f68eJNmVxSYZRcUMTJC57FkT+q92HWb7Z82Sw3z0FqnuadMtLKmN/jVk4WCDAUveujPKeRAWsBffu2wBw9qxUTp6MOUFg7nZddSNgbzWGb1CK6oD+KnvWwkYZvIS479n1cAhgSwQIOXLzA6PtBTfhbA0C87zrqh1BwC+kUjhZTkaltHYrsvT7W/ubAKLeRTdokXI414/XGb/7H1W1n6yuDmA0RHeSBYmFgAHiqOTMKXwrlQRQSQo9FibgbpPH8US66knrB09haddJACgfLxoEyuSitAADAMc2zkzPemj57OyhJ+5quTDloQnTaxZXz178G1S55wWndL/TGoJOaEKgMhk/gSTfBbf1ruoU442v2wxk6Hjw8Nz/5i448G3ZBOcS3bVCj/LLw/rI+BEkHFdP5KSaDXX+DvgEuMr3dzn/Jbnc+/dy11l0CtTrxw8QHO8GsDN69NbeaY1b8z3eysrq5E1amzuYaQYzZ8oEx/UYEcGPMYQ7Gp1uFbvphQ4Yrcy8D8AW3zfbEgn17MmzJ/eX02EvqiUsVjMY3N1aAw0obFr3P5ylr/uXiVNmnrsbHvbRQuwYOKDMBFHt6MRErcN0aSJYhKdfVCopzwmw0bIPrYl/F+vtdyqd5/79r5ed+83PvhgA9hIsZ7FwmDvbZiyR80p6jp99Q2aCv0DnT99hzrXMrqg3bsWUY4AjwLk99WUD2MwgJnKNhdaaTCgCQgIRpdgzqpZm5Y+evAPAt1E1ShaWQEQQIAurLRkAxslwyvdS8wAPw73OAYLjVGI9mci0/kX0wMaNohobMR/hidNyY+y9YrGEFaaWunclqQWx9TS6y3Kc4nvDzLDWZq2RU46rnuvp9p5LpJJ7HIe3EFHrICqgFwWZZR0Y6yOCGDTGCtX1cvV/qqrLrDbBp1ZqX5ajyslYrf8fgN/DelBRNKJkPouA4DgJAZIEuKSQFQQ+9bMFxAKcBuDJX9K8ni+Ez+YAbIVshEI9aKRGBxHYekAmde5z0mEpM00Ay3CMwAYauouMCFuVEmKy/sVkRIBAtFE2qzJODRwJ48u+wAQEseTbHtLGprvDi72c8gAlVziKQaDI+iAABmKs61+B4LiUsZ4AgCOBtIK0yv7o8a0i5cxVft7cmEip1bBYDcY8hCUMfJ3V3o0lgbDicTfW4ISx5pDrqs2A3s7s7GTGvgGKwVWZekxdXLslm0BogCWCHYhEijObcQA3VNVl/xmpHigBEIhFNwvLAJnDRZeuDU1ykhyYfPKEQs+LbJO/znbwNnJkTaYu+JOgE7ZXm0sAsMWWLXBXrwZFcrADZl4Pd4SZNVmfIAECSCFGTBCAFVmHK4TQE+phO33xDrJupeVsW3JfRarnzV3tlauqJrQvCfLcoBLJRcLBHCeNNOoAuuBVXDZzUFYBr2BdJr0yC7poEhoARgQs0qiARgCNFJ0SmCi4/Vz0+PdCcmY2662qqEjOA7BGa3OTw2oGGJkBNI/pOss2xlWuWC+VU26B2EOs+CU/b55LpNROVnhBOU4wnIr1wdQE+vJ6QnRvwbSKionVWHL+wGDvg4KjfeQoR65ACCALFneg+dA7P2lO+4Un6h+ZNImPukvaXw7nU1iCJscwcaDsiltvRSACNayUnWG1BAnjXwS4KmGAJAOKgcCiqyMlctY9BG0OAl0XW0baKJ9uoENA66Fo2D8hLf9Y1X74j2488vLchxasOHBjTXXXrwEAq2EvbUNisNmZGQ8zPDSzmwA09ZreAFhEirO8CzvlGQA/id76z5F7d4PWWOA4uMP39D2Oy7OYed4AqQWx9XQJFetRs0AuoaacEXuMiLcz49lsNr+9oiK1jUidHrpinQq6SVYEFN3zAcpgQEQkL//4j2b6wY9+45Yle2o5wUut0bdoG6QcnFkA4Fxf4PniEAQRmMLoimCYOzgBgntbvlP4lwgY++FiEbQ5hPSgcnFX8C44GWEkmHWnSGt7bU9CeS9UTkr8HH5q6zO/XtD22o9+/WVgdg4AOWUWF8m6/8V48wYVko0I0W90AXgaaH+65LXmup3tURmMnMzcAjtnCs5mX6Jbz57GBq/41Lt0UZROaoNQG3gX+pIzK4MAK1wXywHcaa1dAWARM0+4DoTprqRAmCqRSz5utRx2EupprfVTjuMcUuB9pcHjQfS5jIT+BYlEn93UuwZkqCrxZUv+db0zKfsRdFBk6jIEuAD00NBTLVIIGqGtsmkTnIa+OjMrAk0EI4dhr8L6sCrF7PeYxxNC/+j3OMf/v883dv7Zp/91TyiXDoRFE7N711J5W239LkJz4UaEXkNYxyJFaeYQXN8Ip4fO/TfUHHyfzsvpYF/6ADv+y9a6P3EX+j+ORFekxIQ2pRO/ubmZGxoaCgHOboQ58s8UuXdzstn8koqK1KogMLdFzfwWMF9XwnSDVaxTiYxKO4A9SvEuAE8jwDZ2+ZBKDigQViqVIb1WTxM4koIPc2T6zXsFafudWpz4hyq6EccHu2SH2hx0OkZ3wwDCjhIFllf03qxZc5n5N5d1pEQkYuHl0x9PLu1+Knz6s6GFFo13U1Mj1q5t6q2LK5+BTd8ypaJJUYduGxNRqVMsHnqsYYtpnMpOQ4bvNW2JD4l4M4ioY0Dzuyg4vnFjIwFrBM1g2dhIaNxYqvdzFMBRAD8rNGFEKEq3UGu7Bha3sIMFzDwDF2c+25IgLY2xLhS2jAiaKhYIs7AHjMFu1+Ut+Wx+K1RqXzpdViCsXMW6jf5BENCmTVANDX0bcbh5hPvOa5f9dMLffeIPZi+/NTtd++fuyHe696PnX+d0I9MCZG/DYGnKIZGp3k2CxrmLTWH2DlNQJQKFJqj1O9dpog298iSNjU0ckZMQwfZPeswTMpncXDnofDjIqX3u9Px2InQAZErE+hnrLyEBanwOOgFQ1kLbHMHxLCniLqDLHe5HrF3bFBUs2ij+RL07SGiZXqRckCty734QLbT6IAhmu677KgC3IpRYudFxymoBjUblgoGkMkrJ9aS12Ku13pFIOJvA2MPgY0r112IaQI6mf9H1RqjI6rFRZYAUa3fJPlQHXupGt3b6Cq/r5Bov/9673FTPVMB3nQyh0vUBJmRS+jSGqpew11V8jxxlfaQSiZO7p8+64eaDRnZAra/fwOvX91qZ/YgeAByRcNchAlkNKIU6VODfHdEw7ep4frs6mayr3Ox1pbckUy07MNc7SMQBBs9Gvz5pScDg6CdEhhd3EufwpgUfy5PckQhM0/x55jlacOJAYeGsWwceQrmgUKfUgrAKsbduJ9eWm+vUphYDuN0EdpVyeZkxdqFSrEaBcoEMVbulA5NzXPUywo6jL8PHM0jguFLUMlTFejRmg8Y0aW2hal0gYh2cTC7QnTXLnVq72mvtajCOnelwMBvOcSRrBMlMG8Qj6G4yIAiExKkgYgx1zH79xfG0YdfJ+Zg968RhAKAV8IunlByWqTpbfbNTW7nCz517jQT8/xzXIRILEQllHYwBoU0sAOUkaJaqtbOgOu9IVnXCeJK1eyrOmlPulo72W/55wrJfPx56IZdgIdnr/iSoUIyYOX229i/vfMMLQHvyrTqwXcGeipPOCTxvclN+5Cw6/00R008zqjg5UwQKzffzpk3ruCEsDEah9i5dlz4C4AgilYUwOO5PVip1m5fz70qmE8ustSuYeUoZC6RY6uNyT++kTO1WacW6ZsYha7GdBS9D4bmg29/t1KVPlCHjcrVbpsjdGsbGIWjbOqnhzIXJD0+bfHyB2VexEMpMd6rbKkBAsgaAD+iAgHbRBccj2skFAoaAkCKCj5qYf8of6KUSXg4gyH65xbfTVjqprlv9Tv8+Y/VUp7KnHqoHiVoB2v2vOETeBZXBRLhwYATwCca3JMJWBzDwe71bUsQVyvHmo1rmt+0+PgvAfRhxrjiFc9xd2SPyMsWn0xAS24Y2VAdZsa4jVUh5S8DuElXR8ejmf7vLAZ74WpT7YcqcfpriwuDopMeUk3+NguPdCLWPvxEt7IkAFgC43VosB/Aqa8xyx1XJ0phiUbuewaRVSpMJFco0GDDGnlOKt/t5vTORcp5lxq8BtChF3QPUbklJnKc3iL1xY2OYTFgonaChkwllD62WCc6vamd1hHZNIBCfobvERAqFVPAYADi9ksxJAyQICAhBVmn4wT64+HrxCevVPD8ZxUQkYom0dT+f36kczf7MRMU5FwBS1QB8hvbFIkfGSQpBwXdSdbkbYLA631p1T6rKLs/n/LsTieQUlfYUXFLwAHgWOiBYJT4MadWh3PlLTr4IkL6k42QSGKrOO+SKCFQhK7WvVuf68v8EUGAoEbA2EBgS5EU7lb5z0y17P0LkfnXjxgGkeg+otx85MTn92M9es+M//eUXtxO5pq+R74ClLcW1dxcAXECYnAkRcb12f6ozIb3SGKxSCqsA3AxgFjO7g9TeocTq6UXgG085tJuZn4niXM8pxfsGqFgv7gMnw5DKkDDmVvRE5z/Uo6q1jWjDxe9riq5NoVKshb6gNLNAQpmMQtxIUdH3LAiFgeX82VMTzlrffXby9OwvTOb+Le4vfniCPhRmE17deSs0yvPvyBqCm5ZFQADrKWhfdL9ZTxCxUHCEEcB1aCYuhGZ8588Bwr4vz6/edWHhAw89+PikVMosBvm3BTpxk5u2NUhLAgElkBR0n0pOBfKXYtkQLEGZfdO3fOafXKL/4pe69r15HBfJYV4PvlsvUbgmy1JT33aHtN17C9X96oWCddSb4wSQZfvnc5e1rnhP3Xe9Rz/4jR3JyrrN6Mr9JS3pPl+6U5dTLijJqynIohyPHj8qNEAEMMMY3C3GrnISvNJou0IpnhQJTRTDs9aeYuYXg8BsdV21ravbf3nChPTpcqRSxurp5241NTXyABrYAIAP3P+B1CPvPfKm1973dA2lsBSBvhsX/ngpzuu3AHhcNkKFsSGUFmprkdCKIpCjkhJqMCQA9AAmX0ypIuwq0rTyXVPveO4JQPnhJf2wf+nGVZskAjjT82Gejh3dsaM8LEBhdhbAiqEoAcC1gMNAXqD9ZLfxTbtTlENEWC+WHj3QCRz4bvEndpz4bxNd/bmbs6c7b03XeEtswA+eO7cERdnFI1hsokwnC+jCb624/7fvl2O1TwddXTvcWv/JttN1B1fd+h2P6ME8rt98yt6hspZEkUm37Nv9z69b+OXXNjU9mr3ILRK0o8faTDrrwqXVqGhf3X2q6qcIi3h5sCDuEMoFXHQK1YO+2rsvAICcl2pMxE1Ar6SvJ9q8oBLq18x8tLT9zUBtjgtlL1G4n0TAW7eCsRq6nEJh8YZFROYf/un599fUH/0MPAndJ3EA9oG8TQxhjrqqVhzlAyZng3yP0+6m6QW/p/5xybU8nJ6gV5ssLBXqHQ3Qcmr3aYB8EbjFKRNXlYgKYY7kIh84N6rISMItxUrvYQg5jisqJPlQgN/kKUeBnDxzuv5ckEs+P3V62690+t3PVyz4zBmntGamSC+X0BBqqNTM/NQFAL+MHpCNNyQWvXu7j0iRaRh+iEEUIJfeSjmiZArL4bYvd2sJJudIdVVXy3PPvbPF65n24qSprT9P3/DQJqLvnrhOM7yFWdhmyUyc3Hb7f/2Df33n69bic5vW3e8Am02/bGMCG8taPDFOp6KsOHIpGeUhARFxaDVY2QIXq8FbtqxWq7veJGhYXyAxTZOoE8AT0QODVayvX79e1q9f38/dikpnIJug1APQ0TyKrpsM4KD96fSEXz3/mnv37Jv65Mf/6Z8ulFuYNXVuLSRrdbcbEAtbS8pNEkENsEp3Rn+jetUJ65/5J9OZ3+ZWtT13/PjMPfPWHMsDJ9G6pXp2Jtm9GlnYYrc0lXBc6XVvryULEBC0B6MpZmQsyGURx7FJZDgctR4La1WLzsmhBE95wnSe26ZqgmexH4dmrLmg+zJMPgvgs3DKF/T17Ua9pxNN4K3zwatXwxDtGnY1fCeszRDqUAnlZC1MwBCChgA6ByBPIgJmglIOJk+e2jYZTvtyKLzP2/2zk/t+vHDZ4jcc6Ly6wcFrD8cBGQMxhshVvixftv9j99dv3Niwfm3P+v61UFIkeEkQKHjOyEXqwsUV3Xdxb67cX0u3Lo6O0LcC2AqRDYzm+3ndunW8fv364jSA4nZQA1Ssb6CoFU6h13qhat0CSXz1Tx6se89/bptg/J23dHW691dPDOZz0LXqLa9/bureva/7CIDPrVu3ztmwoSQOJKJFmKOEQhVqFg4c2y3kxtGUlw4A/Dt9+/BR7NiBxPK8SDtTpuz7w0pVkat56uIC8IpOCEkESiHfsq8luvZRETtKVdhAmxTlunE0zebXhEnPKTn+Mk+s3pqc0N4BnO5nxRHpqH9iXzjGGdb5HPVVqQ/31CBsUwQimnlBH3B+L9eRfFeQS96SqeipdiqjZMsgPL3TBkYEWgcAAgWBiKusyuedaacvTKsADnReZ+dryPZUHcikOxdCQLaHzbS5rUv/dMNnHyXCv4jc72zYsNliI1wmVEIu/SSnIM4lG5cl9Kv2vsn0uK9r65q3OtuVnDFvVuVPtPVadu1fdCHIOT8i2rYD2GyBzVi/foMarDZRNkI114Ma0KtQ2O/aup/NTK2YuXRBrm33vZ0dE16bqdy80OS9qSoDt7ZKAB8AWzG+Jzy06vAl1StgowkrC6LDk61bIXQrgratV9PqqRhU2jffpiYnKsm1OlqHAoYnEKC1V0v6GhtFAAFzvO888flbTvzRn/3pE1tPv7Un7NsBAG19BxPNfWNNdHFtq3PJOtYjeJ2zUH8GMJ/55Ed+f+EH3/+F6ZNnJBdYe/ZO7SfuTGa8KU7C1CNJkTC4hckTwNBW4Oe7Uub6qi6BdSssJ0j9vSH8gUpivvEgjjJ0x53PvR+gf0HT5nD8bwZZi8Sltk8tBF5bnpq4xE7f+wUnSbc7KY2p1UfCTSzpfjAhgptvPQDdJRvkMD229YXlO9vOT/0k0WMdQycUoiBZkfZyy+cmq9tWZs+1rklX6wWivZsQbK9PT7BITzgF5Ak2IOju0HYXENwEAhFK4JVKgikJbG/ZcrVLGy0h+1R5rm0GiQh1bZs3P1VximxgAwgcxaRM3ubSU3IvAkC0uK9ALdmQBb+DrHEBEdqAX/8MeEtfM8gWCBpDq2c4RfXOVYp/KEAs0acOfPzfcQCgxwH5PGAgx++a2XHu+RU1k/M3mCy/mpKpGyz7C1QNO5UaTu2kdr7OTtMsUmDXnX0EPee/hUr138UDmW7Y6rrcHRe2THqIbm35WdRxod/xvUQnLU5SDzdGBNmDST5lf8IpnqvbRIer1A1P1nIS7ceWmZGEq964+s69b7S5nW+Wows+ha7kN7B8V1C8Oa1bt443bNhgf/aZez+w+tadK2oruuZarZcq2bsMhqhisgCaAAPonBXkYCMN4kLyLIFAiqCQYCep8pg27fwpAFi+fJeM8bKhInVFBjifxLl3VAM4fVFdfgMsEYu/b8LdsAYQCmu4kgK/O3ksMyV/ALC4pNiV9JKPFQEUk0KVAO1IXo6KRVNTI0eFr/ZSIuvOVVpgpjBR1y/fQM31QqG0QSBEm08gtOl+Csg/iHQnOp+vXV6b6lkM6lkwDac7hrTGwsEdP3VyAsCdX9929uxX/v/2zj24ruo649/ae59z75V0JdmWLRsbhLANNpiXTQcDSYwaSAgNpRAkmIZnGNJ2JkknKWlnSuBKDdOZEh4lcZuQSVKYQluuk9ChLQ6v2sSEYGEojm1Zlm35gfFLsqX7fpy99+of59zrB3ash8GWdPc/nvHMvXN15uy111r7W7+vztl3vyAmy2CpmKurE99CMDCLD0E4c4Q9g5WQ1CI1b3W/7tYUztYHhEciMBhgX3UjXXLBgPGstZa0TYEBJlWl5rPZ/gwp00mE7rKQ0JfjW+bBSfnuph+GG9IRFAkoKjAYOskWAhbB3FggY5BgQEkA1RClhMHkbAJW9hQy9F4iOel3AKi1NW7HsEg2X/rpRCBj2cowqlBAE8exBVhCfgnsA/iJoPvenHwGU/ImmyEu34yGSbm6+NPA8VWOEOMTQh2kA0hYgtVmr+4PbUtla1YDgxh5hrRsVFXMJ2qm19HRYTuO0bMI4FTw2UlUBBA42QKHas/fW7UqKIqUBkCZYawlNSaH5zjg4hVeaZh8ZWKd1+2sUjVYwikYm2YbqkbLaz/+9N1Eq57mFyEEwRvu/gz6S5pXvKYsrrte5ARTgB9lBiuXyRrAku1hRkQ67pmIaIEioHPwwNCmaDcqjd7gu446CLLKdU0KA+xqS7Ys0KPAb52OFBSSBGlGyjvorpYh7hSy6S2V7+6muXarvzl+VuYSjc2xCILBWTuk2AX46nEJgiVFwsupL7tt+hWiN3zedCuYCJoBMtMSS2WEanUKBgRSCsKm6aCsbXsWeA4jyD4CGAp6c3vEq5FQ9SuebXzHKXZvlvNzu0so6VN1U3jKnT2p40gWcFA+lOegThD5/ZuNEBIkbRccuVBJFmBWqNIw9uPpN3wybcFEiBmke+gRZl4CgCzICqmdlmu6/ghwnkbeK4CQHnGycE5LFB4aYRwK5r2YpIVBzWAu13BLTbF3dVpXVxVyNc1TGvddbVncpqrFJagyUFy7guYlixxn+VEtk6dh/A1EgJQuBEIB3akImNyhOyBmsKoGeVn8bdWF2aX+/3YfOXlPbIfrInjarJV+4Zs+ONBb1yhAQWAmQOkksXTs7Yk1M9+95o9/8By13XwAcME7py2A2RWTDm7SSbbkq/M91JJjBtAhpz23ZyRZUSnI0Gy8BhRf828JBg6ROE4xHkidhj2ToaM1AxUyzcF+fptbEjXz59VUbb10YJ/7WVsrWqbVF/y0KjUWJQHCEFlmLrxuNte8p6ryC3WO2KQEk5u8kXdetoDO+u160wsIKj+L4a09MJjqa3+Cz1sZJZXtV69EL97xOjMoSpk0kNkPYDWvsY9jUuTWguc8YjK1q4Ckj/7+yHIdFjQVNRCUENCMLZyOdDsqsQLAPFGl7jNZX1BIgRjAUbo3UN6XghsfkhuM4fnFq/2AUTc5+YaXVmklqMYYvwwueRXWTk88+dIL932jYSreyGfd+dbbf6kIqbBOwpKAYCZPTYZjk/rnzrn8g6AsNqPp75T1U8sAbPikhZvHcy8bD6PBAGgxkvUL1naqc9JPTb1isO173777QsxN/gQjt+I+ZThbBNKLoDQpwJ3xOKRPOmCGEVXs6HznV3GY3TGP4CYNi5Fig164ZSdRgTyxG0pdtDM+IwIAvAZO3Of+SLoMHs3OPdu16qaLq/p2/ndwi2KOVnSvXPmrZC4rHkHe3jFwsOb8RN8li9zzsjfQbDwOwmukDgOscFmp1FAy+yM61aLCk3u4MkNQM/aS4F9SlBEQMoI/n8iks7ph+sBshNVXwrW5K0ibcFCaMTMbNcU4yOkXheQ7cBLYPaXbLSIYaoM5XbhkYjwxqUubhtnKR196dO9hDpxj+e8SsmnzL4qp6s0qYokEgVMAs7wnvRwzAE6VYRrDyT5XQhDAUp2xDI5P5xEEoXNgVU3zZi7c8yO0L5F0GbzW1kB1wCBmKxe2/UsftSCP4+JO78lHL0o8QGfj2YYrDm5sWNyZ5PWeG2Q+kcN/Kx+CxzoYr2uZP4KrhHy4kFLGcaEswwtYYgwIpbPS6AS0zlLRMHlETCrKUlW7UmcalqKTb6Zm5EvAvfH4mMQ4uhLntrbyqWpiMYhxASfZAEUk8mvfb14Ol4gNhDHQziRbw03n3iqcul6oERxsLb7NEqpvfM4keZ2qJmUMDEkIk7JGhOlOc9dbq3iTc3HwTHnlyiXlQd0TqZB5BZR/MEAwg9AHSwQDQuSYn+Txq66nNphlyyBojrc5PVDb6ilVcOrhKAckYEkKo6WwUrmsVDVcVQdHOGHh5eXL6cHI55zmwa/TreUB6XFLVx23Gp6ODlj+ZJ6gVxaMfQwn1rv5RczMtHLFZ76f6avrU1XaH0ooWA6pvTcU83Uy6JzxiMrbxn9OW4t7LWxKuSTZwACQXgJWKl5sJTpNb+hh7nmytqXlDR30K5hOkItRi+9EQfQR8kIENPEwMW1tMBxn2XD5/hcyu0NXIs/PaI19GhGGrFNWuIVcVh60NrQ83T/1u/+1fMmt7hzvuuhFB19lLoqJMA41oQSFH0fHKpUMz0QUUkko8oVpGiexPFy06F0LgP76x0u3dm2a8R9whASDOCsIJndVIZX8ok0L4Ejs6pBvV5gh3Hn6HVE0t5Jj0irC0jJpIUE6A8OaXRGxD9jwt99Kblj0J0TClrOdkYsXJubb0gbDcchJVybeo2Zz92B/3dxtB751+dPPfel+Oefv5+364Kxm2ZS/Pnrh3odu/NpLcWYmjkMSwdIEeG6VYDQqRZDA+u7PvIyMeilfEHtZ2SJqoSzzVKD2pFWJ7e0xxGIs3lx57T9m+mv7VMRAG2JJHIpG0zNZlzlIGGFAkjQHyz1u/rwW0V6nzigO+ucMsB5kLYy5IFq34QXejlipVBhFQMKEDkgMwXHIqZ86kJp31Xffueehnz5G9M3t/kC4IV7BKh5vlUTgY7KYxulSlddjNBIEgytveWUpQEvXr5/vXiC75ucP1F7hVtXNBLanj2IGDSlbKKfi4lBvoKOjw/rl0ZO9n2o5//k/uCr1NZFnw4DUGkyjtL0J+kCSaNtbyTVzLo/Up55QVXw7CKSz0ESQOk8WBc2qntozG2qa2yh1b5x9DNEwT20ao0cPn1wX4lIwj9HKdoir22GBjpLOR/t37hNrVTKjUS7/Bo9pwYKuIp2DtZH5qR/Jpl0PEjXnh0G+lGBo+Poae6wXv709Bmaml3993eOZ/uh+GbZkmUYdiI4ISHEray/r6Xfm2DugzroGJFereijmkv4UUg+QVzVd3/XM+sijRLCIt4oh6m1KQXbA9yk+fYMSl2Bz7NMkABg4IBIsTvaBRtRhWzo6NFGHneh+hJVghNE3Jkuuu8wQvIJVoEo+8UvvO6QY5egsJgvlRlkph93A7oiPHqUBWsWDS5/Ytm7DrDhCQhDYngxJBMd9bnVQQhAzC5q17XVsnX61ySAmQgYkQez7vivT73mROv2N3LpQC7UtM8Hnh7rTT/uygy0UHAgV4ZCqh1JRUmDe78HJVt74SjAaE2UbESy1QA+xzuf2dhCDMrOm9V2NtPgLW7D/rk1kvbGkC3byR0ZZlrUBzJZ+9fL1j2X6aversIVlGr0ArhRQY8FNGcFynCW17MirOfrvBNvbpWvLjgBsSIBYWIS+AyigdRgn+hhwUg2FvQQ4vDM5GF4FHenIDsz8ElC8eNrlB3rG+/V6ZVXWob0qQkj/X90lvb/506ZjNYk53ioBgdXPL/gn3q3Y63IK3kalvY3K6k3S450h7u+cds1RxgbHR4gwGg90nvsFgF0AWLECiuOQsVhMMIN4DRxAwutpfIZ3S9bdytPdyvAWxXqzu5cHF08eSjO79Ft4B+7kXYqLXcrobv9f/lAxb8NXTvSbP/p9Arzror/iPYK9jY6nu5X1NjrMvZJ5C/6wBHkbRmD2v3sXpvC2J+orNlqVzAgTkHctygJBW0DNpYn3z7nq33YcC53SvuF85pgVazs//2g+0bBPNRpX1bBUri0Z7RgeWrNVAoC3JXz75PP2vbT/nalPcQ9mtbSQpjYYvywEbU9BAga5TPFNCOHPjTDIamISpj679d3m06gxXeK5l72ajj0793uA8gBoFg5Q8zcHmVkwQ67wBZyVyITKbdrEAKodPTd2nAnqjo4O286gr9Jj2+77zqev0Mm+u1J99ddAeRdMqk5Xo044Yi+rod7gmSIWO9mUmTqd7oYWX/jg142dH+ye8fzLL37ut0T/0AtwnnsQ8kz6Zi6WDD1AIKOFEwnt3D19JrD13VMWjARZMDQYlgSUDBEQJSAp1UgdZkqBp1KOVYJRJTidYBMQgWMxCJq0ahuAdiDV/uwDX2z68p+9H0Uhe2lYJdbhsCHa4/CMzOBbsyY77t7FNiNhiqwdhxpnzem7YdZZ/TfMm7sjcf/fVL1dU535UBvnKidizzMZAhEkM5ggJHQu03jGge2nUsxoLKrkFFKqSCjm4Cl46/L7JvVkqm/5ne86MfyAMtFvtU7h0HtljeXyrgxTHsYGKkH4s+vCZzohs0NVMekkLEpBkCCUawRCwdcXAZ0ve4iBAaNCLNLp2t01Cw6eA5B3ok1cNqDcgTsh1TNeElYICGthnToIFPW91IyfDZXTU6JL9r8351rX3XNbdEr9L/O76zaFF3ZtHw8D0pWeUWWNuQyqNMQai0Ec1nuiEwHtmEGRBfld2oprbVH+RtWSUFFSQkCxBeuC8nSSPJ2E1vnA847BzNCCYBEBbdzYFCcSxVFPkvPQGVZHZ48NC7e8Wrsgcy/N+PB/Iou6tvgEy0qPp5IZVdZYFRdTtid6c5VbuNcU7WdllHzCkScAHVBjmX2KW5gB5QLJ/MM0lx8cqrXzEZmRUE97aWgCBDPgTLESefvn1ISnhkswDLJDcaRFdqXMqmRGlTUmSz0CcfW56V/Q2d710jXzzKD4S+hJ/2q1XpPLhhJekVLaqFSxiF3g2p+/sXzRAzSXHozFYiPzmFcgJ0yOikJKV8p8MlJMp6u3jqT3FGSHxyMEVFYlM6qssQamCw6mwzazAj+lnU0zFtWdce4mIFtDfQcKxdnXphKAxlAzoqMzI71Z3IEQvi89/K/xxNquntn7ut4//+3bHvrPtQG4vxJMJuj6fx9UDS8HN5QiAAAAAElFTkSuQmCC";
  function styleLogoImg(el, isHeader){
    el.removeAttribute("onerror");
    el.removeAttribute("srcset");
    el.src = NEW_LOGO;
    el.style.setProperty("display", "block", "important");
    el.style.setProperty("visibility", "visible", "important");
    el.style.setProperty("opacity", "1", "important");
    el.style.setProperty("background", "transparent", "important");
    el.style.setProperty("background-color", "transparent", "important");
    el.style.setProperty("box-shadow", "none", "important");
    el.style.setProperty("border", "none", "important");
    el.style.setProperty("border-radius", "0", "important");
    el.style.setProperty("padding", "0", "important");
    el.style.setProperty("object-fit", "contain", "important");
    if (isHeader) {
      el.classList.add("eli-header-logo-big");
      el.style.removeProperty("height");
      el.style.removeProperty("max-width");
      el.style.removeProperty("max-height");
      el.style.setProperty("width", "auto", "important");
      el.style.setProperty("flex-shrink", "0", "important");
    } else if (el.closest("footer")) {
      el.classList.add("eli-footer-logo-big");
    } else if (el.closest("section")) {
      el.classList.add("eli-section-logo-big");
    }
  }
  function replaceAllLogos(){
    document.querySelectorAll('link[rel*="icon"]').forEach(function(lk){
      lk.href = NEW_LOGO;
    });
    document.querySelectorAll("img").forEach(function(el){
      if (el.closest("#eliOrbitStage")) return;
      var src = (el.getAttribute("src") || "").toLowerCase();
      var alt = (el.getAttribute("alt") || "").toLowerCase();
      var cls = (el.className || "").toLowerCase();
      if (alt.indexOf("course") !== -1 || alt.indexOf("student") !== -1 || alt.indexOf("instructor") !== -1 || alt.indexOf("teacher") !== -1) return;
      var inHeader = el.closest("header") !== null;
      var isLogo =
        src.indexOf("logo") !== -1 ||
        cls.indexOf("logo") !== -1 ||
        alt.indexOf("logo") !== -1 ||
        (alt.indexOf("eli") !== -1 && el.closest("header, footer, nav, section") !== null) ||
        (el.closest("header a, footer a, .brand, .logo, .navbar-brand, [class*=\"emblem\"], [class*=\"brand\"]") !== null && !el.closest("[class*=\"avatar\"], [class*=\"profile\"]"));
      if (isLogo) styleLogoImg(el, inHeader);
    });
    document.querySelectorAll("svg").forEach(function(svg){
      if (svg.closest("button, .eli-globe-wrap, #eliThemeFloat, #eliPromoBubble, #eliOrbitStage, .eli-fac-stat-pill, #eliChatWidget, .eli-auth-crest, .eli-pw-eye, .eli-auth-trust")) return;
      var txt = (svg.textContent || "").toUpperCase();
      var cls = ((svg.getAttribute("class") || "") + " " + (svg.getAttribute("id") || "")).toLowerCase();
      var inHeader = svg.closest("header") !== null;
      var inBrand = svg.closest("header a, footer a, .brand, .logo, [class*=\"logo\"], [class*=\"emblem\"], [class*=\"brand\"]") !== null;
      var r = svg.getBoundingClientRect();
      if (txt.indexOf("ELI") !== -1 || cls.indexOf("logo") !== -1 || (inBrand && r.width >= 32)) {
        var im = document.createElement("img");
        im.alt = "ELI Institute Logo";
        styleLogoImg(im, inHeader);
        if (!inHeader) {
          var wpx = r.width >= 32 ? Math.round(r.width) + "px" : "46px";
          im.style.setProperty("width", wpx, "important");
          im.style.setProperty("height", "auto", "important");
        }
        if (svg.parentNode) svg.parentNode.replaceChild(im, svg);
      }
    });
    // Guarantee the logo is placed right next to ELI INSTITUTE in the header
    var header = document.querySelector("header");
    if (header) {
      var brand = null;
      header.querySelectorAll("a, .brand, [class*=\"brand\"], [class*=\"logo\"]").forEach(function(el){
        if (brand) return;
        var t = (el.textContent || "").toUpperCase();
        if (t.indexOf("ELI INSTITUTE") !== -1) brand = el;
      });
      if (brand) {
        var existingImg = brand.querySelector("img");
        if (existingImg) {
          styleLogoImg(existingImg, true);
        } else {
          if (brand.children.length > 1 || (brand.children.length === 0 && brand.textContent.trim())) {
            var stack = document.createElement("span");
            stack.style.cssText = "display:flex;flex-direction:column;line-height:1.15;";
            while (brand.firstChild) stack.appendChild(brand.firstChild);
            brand.appendChild(stack);
          }
          var logoEl = document.createElement("img");
          logoEl.className = "eli-header-brand-logo";
          logoEl.alt = "ELI Institute Logo";
          styleLogoImg(logoEl, true);
          brand.style.setProperty("display", "inline-flex", "important");
          brand.style.setProperty("flex-direction", "row", "important");
          brand.style.setProperty("align-items", "center", "important");
          brand.style.setProperty("gap", "10px", "important");
          brand.insertBefore(logoEl, brand.firstChild);
        }
      }
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", replaceAllLogos);
  else replaceAllLogos();
})();
</script>

<script>
/* ELI: Enlarge Brand Logo Everywhere */
(function(){
  if (document.getElementById('eliLogoSizeCSS')) return;
  var st = document.createElement('style');
  st.id = 'eliLogoSizeCSS';
  st.textContent = `
    header a:has(img.eli-header-logo-big),
    header a:has(img.eli-header-brand-logo) {
      gap: 12px !important;
      overflow: visible !important;
      max-height: none !important;
    }
    header img.eli-header-logo-big,
    header img.eli-header-brand-logo {
      height: 64px !important;
      max-height: 64px !important;
      width: auto !important;
      max-width: 92px !important;
      object-fit: contain !important;
    }
    footer img.eli-footer-logo-big {
      height: 70px !important;
      max-height: 70px !important;
      width: auto !important;
      max-width: 100px !important;
      object-fit: contain !important;
    }
    section img.eli-section-logo-big {
      width: 145px !important;
      max-width: 85% !important;
      height: auto !important;
      object-fit: contain !important;
    }
    @media (max-width: 640px) {
      header img.eli-header-logo-big,
      header img.eli-header-brand-logo {
        height: 50px !important;
        max-height: 50px !important;
        max-width: 72px !important;
      }
      section img.eli-section-logo-big {
        width: 118px !important;
      }
    }
  `;
  (document.head || document.documentElement).appendChild(st);
})();
</script>



<script>
/* ELI: Clean Instructor Text (No Purple Box) */
(function(){
  if (!document.getElementById('eliCleanInstCSS')) {
    var st = document.createElement('style');
    st.id = 'eliCleanInstCSS';
    st.textContent = `
      /* إزالة أي خلفية أو إطار خلف نصوص بطاقات الأساتذة في الوضعين */
      #eliOrbitStage#eliOrbitStage#eliOrbitStage .eli-txt-name,
      #eliOrbitStage#eliOrbitStage#eliOrbitStage .eli-txt-role,
      #eliOrbitStage#eliOrbitStage#eliOrbitStage .eli-txt-desc,
      #eliOrbitStage#eliOrbitStage#eliOrbitStage p,
      #eliOrbitStage#eliOrbitStage#eliOrbitStage h3,
      #eliOrbitStage#eliOrbitStage#eliOrbitStage h4 {
        background: transparent !important;
        background-color: transparent !important;
        background-image: none !important;
        box-shadow: none !important;
        border: none !important;
        padding-left: 0 !important;
        padding-right: 0 !important;
      }

      /* الوضع الفاتح (Light Mode): كتابة بنفسجية عادية بدون أي خلفية */
      html:not([data-theme="dark"]) #eliOrbitStage#eliOrbitStage#eliOrbitStage .eli-txt-name,
      html:not([data-theme="dark"]) #eliOrbitStage#eliOrbitStage#eliOrbitStage h3,
      html:not([data-theme="dark"]) #eliOrbitStage#eliOrbitStage#eliOrbitStage h4 {
        color: #2e1065 !important;
      }
      html:not([data-theme="dark"]) #eliOrbitStage#eliOrbitStage#eliOrbitStage .eli-txt-role {
        color: #4c1d95 !important;
      }
      html:not([data-theme="dark"]) #eliOrbitStage#eliOrbitStage#eliOrbitStage .eli-txt-desc,
      html:not([data-theme="dark"]) #eliOrbitStage#eliOrbitStage#eliOrbitStage p {
        color: #4c1d95 !important;
      }

      /* الوضع الداكن (Dark Mode): الاسم أصفر والكتابة بيضاء فقط بدون أي خلفية */
      html[data-theme="dark"] #eliOrbitStage#eliOrbitStage#eliOrbitStage .eli-txt-name,
      html[data-theme="dark"] #eliOrbitStage#eliOrbitStage#eliOrbitStage h3,
      html[data-theme="dark"] #eliOrbitStage#eliOrbitStage#eliOrbitStage h4 {
        color: #facc15 !important;
      }
      html[data-theme="dark"] #eliOrbitStage#eliOrbitStage#eliOrbitStage .eli-txt-role,
      html[data-theme="dark"] #eliOrbitStage#eliOrbitStage#eliOrbitStage .eli-txt-desc,
      html[data-theme="dark"] #eliOrbitStage#eliOrbitStage#eliOrbitStage p {
        color: #ffffff !important;
      }

      /* إبقاء شارة سنوات الخبرة بشكلها الأصلي المقروء */
      #eliOrbitStage#eliOrbitStage#eliOrbitStage .eli-txt-badge {
        color: #2e1065 !important;
      }
    `;
    (document.head || document.documentElement).appendChild(st);
  }

  function cleanCards(){
    var stage = document.getElementById('eliOrbitStage');
    if (!stage) return;

    stage.querySelectorAll('h2, h3, h4, h5, p, span, div, strong, small').forEach(function(el){
      // استثناء الأزرار والحاويات التي تحتوي على صور أو عناوين فرعية (مثل جسم البطاقة نفسه)
      if (el.closest('button')) return;
      if (el.parentElement === stage) return;
      if (el.querySelector('img, svg, h1, h2, h3, h4, p')) return;

      var txt = (el.textContent || '').replace(/\s+/g, ' ').trim();
      if (!txt) return;

      var cls = (el.className || '').toLowerCase();
      var tag = el.tagName;

      // شارة سنوات الخبرة تُترك بخلفيتها الصفراء الفاتحة
      if (/experience|سنوات|خبرة|\+\s*year/i.test(txt) || /(badge|exp|pill)/.test(cls)) {
        el.classList.add('eli-txt-badge');
        return;
      }

      // تنظيف أي خلفية أو لون inline مفروض على النص
      el.style.removeProperty('background');
      el.style.removeProperty('background-color');
      el.style.removeProperty('color');

      if (tag === 'H3' || tag === 'H4' || /(^|\s|[-_])name($|\s|[-_])/.test(cls)) {
        el.classList.add('eli-txt-name');
      } else if (tag === 'H5' || tag === 'STRONG' || /(role|title|spec|sub)/.test(cls) || txt.length <= 58) {
        el.classList.add('eli-txt-role');
      } else {
        el.classList.add('eli-txt-desc');
      }
    });
  }

  function init(){
    cleanCards();
    var stage = document.getElementById('eliOrbitStage');
    if (stage && stage.parentElement) {
      stage.parentElement.addEventListener('click', function(){
        setTimeout(cleanCards, 50);
      });
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
</script>

<script>
/* ELI: Yellow Eyebrow Pills + Lag-Free Arabic Countdown + Bigger Animated Floats */
(function(){
  if (!document.getElementById('eliPolishV6CSS')) {
    var st = document.createElement('style');
    st.id = 'eliPolishV6CSS';
    st.textContent = `
      /* 1) توحيد الكتابة الصغيرة فوق Meet Our Expert Instructors و What Our Students Say باللون الأصفر */
      .eli-eyebrow-yellow-pill {
        background: #3b1578 !important;
        color: #facc15 !important;
        border: 1.5px solid rgba(250, 204, 21, 0.65) !important;
        box-shadow: 0 4px 14px rgba(46, 16, 101, 0.18) !important;
      }
      .eli-eyebrow-yellow-pill * {
        color: #facc15 !important;
      }
      html[data-theme="dark"] .eli-eyebrow-yellow-pill {
        background: rgba(76, 29, 149, 0.65) !important;
        color: #facc15 !important;
        border-color: rgba(250, 204, 21, 0.70) !important;
      }

      /* 2) ثبات أرقام العد التنازلي بدون اهتزاز أو لاغ */
      [id*="countdown"], [class*="countdown"], [id*="timer"], [class*="timer"] {
        font-variant-numeric: tabular-nums !important;
      }
      [id*="countdown"] *, [class*="countdown"] *, [id*="timer"] *, [class*="timer"] * {
        transition: none !important;
      }

      /* 3) تكبير زر الدارك مود العائم ليكون واضحاً جداً */
      #eliThemeFloat {
        position: fixed !important;
        right: 20px !important;
        bottom: 22px !important;
        z-index: 2147483000 !important;
        min-width: 136px !important;
        height: 56px !important;
        padding: 0 22px !important;
        border-radius: 999px !important;
        font-size: 16.5px !important;
        font-weight: 800 !important;
        border: 2.5px solid #4c1d95 !important;
        background: #ffffff !important;
        color: #2e1065 !important;
        box-shadow: 0 10px 28px rgba(46, 16, 101, 0.30) !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 9px !important;
      }
      #eliThemeFloat svg,
      #eliThemeFloat .eli-theme-icon {
        width: 22px !important;
        height: 22px !important;
        font-size: 21px !important;
      }
      html[data-theme="dark"] #eliThemeFloat {
        background: #2e1065 !important;
        color: #facc15 !important;
        border-color: #facc15 !important;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.55) !important;
      }

      /* 4) تكبير زر التخفيضات العائم وحركة أكثر حيوية مع دعم التثبيت */
      @keyframes eliPromoFloatActive {
        0%, 100% {
          transform: translate3d(0, 0, 0) rotate(0deg) scale(1);
          box-shadow: 0 12px 30px rgba(46, 16, 101, 0.48), 0 0 0 4px rgba(250, 204, 21, 0.32);
        }
        25% {
          transform: translate3d(4px, -14px, 0) rotate(-6deg) scale(1.06);
          box-shadow: 0 18px 38px rgba(46, 16, 101, 0.58), 0 0 0 10px rgba(250, 204, 21, 0.14);
        }
        50% {
          transform: translate3d(0, -5px, 0) rotate(4deg) scale(1.02);
          box-shadow: 0 14px 32px rgba(46, 16, 101, 0.50), 0 0 0 6px rgba(250, 204, 21, 0.25);
        }
        75% {
          transform: translate3d(-4px, -12px, 0) rotate(6deg) scale(1.06);
          box-shadow: 0 18px 36px rgba(46, 16, 101, 0.56), 0 0 0 9px rgba(250, 204, 21, 0.16);
        }
      }

      #eliPromoBubble {
        position: fixed !important;
        left: 20px !important;
        bottom: 22px !important;
        z-index: 2147483000 !important;
        width: 86px !important;
        height: 86px !important;
        border-radius: 999px !important;
        border: 3.5px solid #facc15 !important;
        animation: eliPromoFloatActive 2.4s ease-in-out infinite !important;
        will-change: transform !important;
      }

      #eliPromoBubble:hover {
        animation-play-state: paused !important;
      }

      /* عند الضغط على التثبيت: يتوقف عن الحركة تماماً */
      #eliPromoBubble.eli-bubble-pinned,
      #eliPromoBubble.is-pinned,
      #eliPromoBubble.pinned,
      #eliPromoBubble[data-pinned="true"],
      #eliPromoBubble[data-pinned="1"] {
        animation: none !important;
        transform: none !important;
        will-change: auto !important;
        box-shadow: 0 10px 26px rgba(46, 16, 101, 0.45), 0 0 0 3px rgba(250, 204, 21, 0.45) !important;
      }

      #eliPromoBubble svg {
        width: 38px !important;
        height: 38px !important;
      }
      #eliPromoBubble .eli-promo-badge {
        width: 30px !important;
        height: 30px !important;
        font-size: 14.5px !important;
        font-weight: 900 !important;
        top: -6px !important;
        right: -6px !important;
      }
      #eliPromoBubble .eli-promo-close {
        width: 26px !important;
        height: 26px !important;
        font-size: 15px !important;
        top: -7px !important;
        left: -7px !important;
      }
      #eliPromoBubble .eli-promo-pin {
        width: 28px !important;
        height: 28px !important;
        font-size: 14px !important;
        bottom: -7px !important;
        right: -7px !important;
        cursor: pointer !important;
      }
      #eliPromoBubble.eli-bubble-pinned .eli-promo-pin {
        background: #facc15 !important;
        color: #2e1065 !important;
        border: 2px solid #2e1065 !important;
      }
      #eliPromoCard {
        z-index: 2147483001 !important;
      }

      @media (max-width: 640px) {
        #eliThemeFloat {
          right: 14px !important;
          bottom: 16px !important;
          min-width: 124px !important;
          height: 52px !important;
          padding: 0 18px !important;
          font-size: 15.5px !important;
        }
        #eliPromoBubble {
          left: 14px !important;
          bottom: 16px !important;
          width: 78px !important;
          height: 78px !important;
        }
        #eliPromoBubble svg {
          width: 34px !important;
          height: 34px !important;
        }
      }
    `;
    (document.head || document.documentElement).appendChild(st);
  }

  // 1) تطبيق اللون الأصفر على الكتابة الصغيرة فوق قسمي الأساتذة وآراء الطلاب فقط
  function styleSectionEyebrows(){
    document.querySelectorAll('section').forEach(function(sec){
      var t = sec.textContent || '';
      var isTarget =
        t.indexOf('Meet Our Expert Instructors') !== -1 ||
        t.indexOf('تعرّف على أساتذتنا') !== -1 ||
        t.indexOf('أساتذتنا') !== -1 ||
        t.indexOf('What Our Students Say') !== -1 ||
        t.indexOf('ماذا يقول طلابنا') !== -1;
      if (!isTarget) return;

      // الشارة التي تسبق العنوان الرئيسي h2 مباشرةً أو تحمل نصها المعروف
      sec.querySelectorAll('span, div, p').forEach(function(el){
        if (el.closest('#eliOrbitStage, button, a, blockquote')) return;
        if (el.querySelector('h1, h2, h3, p, section, img')) return;
        var txt = (el.textContent || '').replace(/\s+/g, ' ').trim();
        if (!txt || txt.length > 70) return;

        if (/ELI ACADEMIC TEAM|ACADEMIC TEAM|الفريق الأكاديمي|AVERAGE RATING|VERIFIED REVIEWS|تقييم.*مراجع|مراجعات موثقة/i.test(txt)) {
          el.classList.add('eli-eyebrow-yellow-pill');
        }
      });

      var h2 = sec.querySelector('h2');
      if (h2 && h2.previousElementSibling) {
        var prev = h2.previousElementSibling;
        var pt = (prev.textContent || '').trim();
        if (pt && pt.length <= 75 && !prev.querySelector('h1, h2, h3, img')) {
          prev.classList.add('eli-eyebrow-yellow-pill');
        }
      }
    });
  }

  // 2) ترجمة العد التنازلي للعربية بشكل خفيف وثابت وبدون أي لاغ
  var cdMap = {
    'days': 'أيام', 'day': 'يوم',
    'hours': 'ساعات', 'hour': 'ساعة', 'hrs': 'ساعات',
    'minutes': 'دقائق', 'minute': 'دقيقة', 'mins': 'دقائق', 'min': 'دقيقة',
    'seconds': 'ثوانٍ', 'second': 'ثانية', 'secs': 'ثوانٍ', 'sec': 'ثانية'
  };

  function isArabic(){
    var l = (document.documentElement.getAttribute('lang') || '').toLowerCase();
    var d = (document.documentElement.getAttribute('dir') || '').toLowerCase();
    return l.startsWith('ar') || d === 'rtl';
  }

  var cdLock = false;
  function localizeCountdown(root){
    return; /* countdown handled by V9 */
    cdLock = true;
    try {
      var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
      var node;
      while ((node = walker.nextNode())) {
        var raw = node.nodeValue;
        if (!raw || !/[a-zA-Z]/.test(raw)) continue;
        var trimmed = raw.trim().toLowerCase();
        if (cdMap[trimmed]) {
          node.nodeValue = raw.replace(raw.trim(), cdMap[trimmed]);
        } else if (/\d+\s*[dhms]\b/i.test(raw)) {
          var updated = raw
            .replace(/(\d+)\s*d\b/gi, '$1 يوم')
            .replace(/(\d+)\s*h\b/gi, '$1 س')
            .replace(/(\d+)\s*m\b/gi, '$1 د')
            .replace(/(\d+)\s*s\b/gi, '$1 ث');
          if (updated !== raw) node.nodeValue = updated;
        }
      }
    } finally {
      cdLock = false;
    }
  }

  function setupSmoothCountdown(){
    var boxes = document.querySelectorAll('[id*="countdown"], [class*="countdown"], [id*="timer"], [class*="timer"]');
    boxes.forEach(function(box){
      if (box.dataset.eliCdBound) return;
      box.dataset.eliCdBound = '1';
      localizeCountdown(box);
      // مراقبة خفيفة محصورة فقط داخل صندوق العد التنازلي
      var obs = new MutationObserver(function(){
        if (isArabic()) localizeCountdown(box);
      });
      obs.observe(box, { characterData: true, childList: true, subtree: true });
    });
  }

  // 3) تفعيل زر التثبيت لفقاعة التخفيضات (إيقاف/تشغيل الحركة)
  function setupPromoPin(){
    var bubble = document.getElementById('eliPromoBubble');
    if (!bubble) return;

    try {
      if (localStorage.getItem('eli_promo_bubble_pinned') === '1') {
        bubble.classList.add('eli-bubble-pinned');
      }
    } catch(e){}

    var pinBtn = bubble.querySelector('.eli-promo-pin');
    if (pinBtn && !pinBtn.dataset.eliPinBound) {
      pinBtn.dataset.eliPinBound = '1';
      pinBtn.title = 'تثبيت / تحريك الزر';
      pinBtn.addEventListener('click', function(e){
        e.stopPropagation();
        var pinned = bubble.classList.toggle('eli-bubble-pinned');
        try { localStorage.setItem('eli_promo_bubble_pinned', pinned ? '1' : '0'); } catch(err){}
      });
    }
  }

  function init(){
    styleSectionEyebrows();
    /* countdown handled by V9 */
    setupPromoPin();

    // عند تغيّر اللغة فقط نعيد تنسيق الشارات وترجمة العد التنازلي
    var langObs = new MutationObserver(function(){
      styleSectionEyebrows();
      if (isArabic()) {
        document.querySelectorAll('[id*="countdown"], [class*="countdown"], [id*="timer"], [class*="timer"]').forEach(localizeCountdown);
      }
    });
    langObs.observe(document.documentElement, { attributes: true, attributeFilter: ['lang', 'dir'] });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
</script>





<script>
/* ELI: Unified Bilingual Engine & Zero-Conflict Campaign Lock V9 */
(function(){
  if (window.__ELI_V9_LOADED) return;
  window.__ELI_V9_LOADED = true;

  // 1) CSS موحّد للشارات الصفراء وعنوان آراء الطلاب الأبيض وزر التقييم الأصفر
  if (!document.getElementById('eliUnifiedV9CSS')) {
    var st = document.createElement('style');
    st.id = 'eliUnifiedV9CSS';
    st.textContent = `
      html .eli-yellow-eyebrow,
      html[data-theme="dark"] .eli-yellow-eyebrow,
      html[data-theme="light"] .eli-yellow-eyebrow {
        background: #3b1578 !important;
        color: #facc15 !important;
        border: 1.5px solid rgba(250, 204, 21, 0.72) !important;
        box-shadow: 0 4px 14px rgba(46, 16, 101, 0.22) !important;
      }
      html .eli-yellow-eyebrow *,
      html[data-theme="dark"] .eli-yellow-eyebrow *,
      html[data-theme="light"] .eli-yellow-eyebrow * {
        color: #facc15 !important;
      }
      html .eli-students-heading-white,
      html[data-theme="dark"] .eli-students-heading-white,
      html[data-theme="light"] .eli-students-heading-white {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
      }
      html .eli-students-sub-white,
      html[data-theme="dark"] .eli-students-sub-white,
      html[data-theme="light"] .eli-students-sub-white {
        color: rgba(255, 255, 255, 0.92) !important;
      }
      html .eli-yellow-cta-btn,
      html[data-theme="dark"] .eli-yellow-cta-btn,
      html[data-theme="light"] .eli-yellow-cta-btn {
        background: #facc15 !important;
        background-image: linear-gradient(135deg, #ffe01b 0%, #facc15 100%) !important;
        color: #2e1065 !important;
        border: 1.5px solid #facc15 !important;
        font-weight: 800 !important;
        box-shadow: 0 8px 22px rgba(250, 204, 21, 0.35) !important;
      }
      html .eli-yellow-cta-btn *,
      html[data-theme="dark"] .eli-yellow-cta-btn *,
      html[data-theme="light"] .eli-yellow-cta-btn * {
        color: #2e1065 !important;
      }
      html .eli-yellow-cta-btn:hover,
      html[data-theme="dark"] .eli-yellow-cta-btn:hover {
        filter: brightness(1.06) !important;
        transform: translateY(-1px) !important;
      }
    `;
    (document.head || document.documentElement).appendChild(st);
  }

  // 2) قاموس ثنائي الاتجاه متوافق مع النصوص العربية الأصلية في القالب
  var PAIRS = [
    ['Home', 'الرئيسية'],
    ['Courses', 'الدورات'],
    ['Test', 'الاختبار'],
    ['Placement Test', 'اختبار تحديد المستوى'],
    ['Events', 'الفعاليات'],
    ['Contact Us', 'اتصل بنا'],
    ['Contact', 'اتصل بنا'],
    ['Profile', 'حسابي'],
    ['My Profile', 'حسابي'],
    ['Login', 'تسجيل الدخول'],
    ['Sign Up', 'إنشاء حساب'],
    ['Register', 'التسجيل'],
    ['Logout', 'تسجيل الخروج'],
    ['Dashboard', 'لوحة التحكم'],
    ['Dark', 'داكن'],
    ['Light', 'فاتح'],
    ['Dark Mode', 'الوضع الداكن'],
    ['Light Mode', 'الوضع الفاتح'],

    ['YOUR ENGLISH JOURNEY STARTS HERE', 'رحلتك في تعلم الإنجليزية تبدأ من هنا'],
    ['Welcome to ELI Institute.', 'مرحباً بكم في معهد ELI.'],
    ['Welcome to ELI Institute', 'مرحباً بكم في معهد ELI'],
    ['Build your confidence, improve your communication, and find the English course that fits your goals.', 'ابنِ ثقتك بنفسك، طوّر مهارات تواصلك، واختر دورة اللغة الإنجليزية المناسبة لأهدافك.'],
    ['Register Now →', 'سجّل الآن ←'],
    ['Register Now ↓', 'سجّل الآن ↓'],
    ['Register Now', 'سجّل الآن'],
    ['Enroll Now', 'سجّل الآن'],
    ['View Details →', 'عرض التفاصيل ←'],
    ['View Details', 'عرض التفاصيل'],
    ['Start Test', 'ابدأ الاختبار'],
    ['Start Placement Test', 'ابدأ اختبار تحديد المستوى'],
    ['Take the Placement Test', 'ابدأ اختبار تحديد المستوى'],

    ['ELI Institute · Next Course', 'معهد ELI · الدورة القادمة'],
    ['Special registration discounts are live!', 'تخفيضات التسجيل الخاصة متاحة الآن!'],
    ['Register for the next course while the special discount is available.', 'سجّل الآن في الدورة القادمة واستفد من التخفيض الخاص المتاح حالياً.'],
    ['DAYS', 'أيام'],
    ['HOURS', 'ساعات'],
    ['MINUTES', 'دقائق'],
    ['SECONDS', 'ثوانٍ'],
    ['Registration opens:', 'بداية التسجيلات:'],
    ['Discount ends:', 'نهاية التخفيض:'],

    ['FIND YOUR LEARNING PATH', 'اكتشف مسارك التعليمي'],
    ['Choose Your English Learning Path', 'اختر مسارك في تعلم الإنجليزية'],
    ['Explore our courses for adults, teens, and kids, and choose the learning path that best fits your goals.', 'استكشف دوراتنا للكبار والمراهقين والأطفال، واختر المسار التعليمي الأنسب لأهدافك.'],
    ['English for Adults', 'اللغة الإنجليزية للكبار'],
    ['English for Teens', 'اللغة الإنجليزية للمراهقين'],
    ['English for Kids', 'اللغة الإنجليزية للأطفال'],
    ['Online English', 'اللغة الإنجليزية أونلاين'],
    ['English for Adults', 'الإنجليزية للكبار'],
    ['English for Teens', 'الإنجليزية للمراهقين'],
    ['English for Kids', 'الإنجليزية للأطفال'],
    ['Online Courses', 'الدورات الأونلاين'],
    ['Build confidence for work, study, travel, and everyday communication.', 'ابنِ ثقتك للعمل والدراسة والسفر والتواصل اليومي.'],
    ['Develop stronger English skills for school and beyond.', 'طوّر مهاراتك في الإنجليزية للدراسة والمستقبل.'],
    ['Discover English through engaging, age-appropriate learning.', 'اكتشف الإنجليزية من خلال تعلم ممتع ومناسب للعمر.'],

    ['BEYOND IMAGINATION', 'ما وراء الخيال'],
    ['Why Choose ELI Institute?', 'لماذا تختار معهد ELI؟'],
    ['Why Choose ELI?', 'لماذا تختار معهد ELI؟'],
    ['Why Choose ELI Institute', 'لماذا تختار معهد ELI'],

    ['TAKE THE TEST, DISCOVER YOUR LEVEL', 'اجتز الاختبار واكتشف مستواك'],
    ['Take the Test, Discover Your Level', 'اجتز الاختبار واكتشف مستواك'],
    ['Take the Test. Discover Your Level.', 'اجتز الاختبار. اكتشف مستواك.'],
    ['Discover Your English Level', 'اكتشف مستواك في الإنجليزية'],
    ['Free Online Placement Test', 'اختبار تحديد مستوى مجاني أونلاين'],
    ['Not sure which level is right for you? Take our quick placement test and get instant results.', 'غير متأكد من المستوى المناسب لك؟ اجتز اختبار تحديد المستوى السريع واحصل على نتيجتك فوراً.'],
    ['Get instant CEFR level evaluation and personalized course recommendations.', 'احصل على تقييم فوري لمستواك وفق CEFR وتوصيات مخصصة للدورات.'],
    ['Instant Results', 'نتائج فورية'],
    ['CEFR Levels', 'مستويات CEFR'],
    ['100% Free', 'مجاني 100%'],

    ['ELI ACADEMIC TEAM', 'هيئة تدريس المعهد'],
    ['Meet Our Expert Instructors', 'تعرّف على نخبة أساتذة معهد ELI'],
    ["Take your first step toward mastering the language of the world.", "اخطُ خطوتك الأولى نحو إتقان لغة العالم."],
    ["Take your first step toward speaking the world's language with confidence.", "اخطُ خطوتك الأولى نحو التحدث بلغة العالم بثقة."],
    ["Take your first step toward the language of the world — and open doors to new opportunities.", "اخطُ خطوتك الأولى نحو لغة العالم، وافتح أمامك أبواب فرص جديدة."],
    ["Take your first step into the world's language — your future speaks English.", "اخطُ خطوتك الأولى نحو لغة العالم — مستقبلك يتحدث الإنجليزية."],
    ['Experienced educators dedicated to guiding every student to English fluency.', 'أساتذة ذوو خبرة ملتزمون بمرافقة كل طالب نحو إتقان اللغة الإنجليزية بطلاقة.'],
    ['Ms. Lina Khelifi', 'الأستاذة لينا خليفي'],
    ['Kids Phonics & Early Learners Coordinator', 'منسقة الصوتيات وتعليم الصغار'],
    ['Creates playful, visual storytelling lessons that help young learners master pronunciation naturally.', 'تصمّم دروساً تفاعلية بالقصص المصورة واللعب لمساعدة الصغار على إتقان النطق بشكل طبيعي.'],
    ['Ms. Sara Mansouri', 'الأستاذة سارة منصوري'],
    ['Teens & Interactive Communication Specialist', 'أخصائية المراهقين والتواصل التفاعلي'],
    ['Focuses on confidence-building conversation labs, listening skills, and modern grammar for teens.', 'تركّز على ورشات المحادثة لبناء الثقة، ومهارات الاستماع، والقواعد الحديثة للمراهقين.'],
    ['Mr. Yacine Benali', 'الأستاذ ياسين بن علي'],
    ['Senior IELTS & Academic English Lead', 'المشرف الأول على IELTS والإنجليزية الأكاديمية'],
    ['Specializes in spoken fluency, academic writing, and CEFR B1-C1 exam preparation for adults.', 'متخصص في الطلاقة الشفوية، والكتابة الأكاديمية، والتحضير لامتحانات CEFR B1–C1 للكبار.'],
    ['Mr. Adam Zerrouki', 'الأستاذ آدم زروقي'],
    ['Business English & Executive Coaching', 'الإنجليزية للأعمال والتدريب المهني'],
    ['Trains professionals and university students in presentations, interviews, and workplace fluency.', 'يدرّب المهنيين والطلبة الجامعيين على العروض التقديمية ومقابلات العمل والطلاقة المهنية.'],

    ['What Our Students Say', 'ماذا يقول طلابنا'],
    ['Real ratings and comments from learners studying Adults, Teens, Kids, and Online English programs at ELI Institute Biskra.', 'تقييمات وتعليقات حقيقية من طلابنا في برامج الكبار والمراهقين والأطفال والدورات الأونلاين في معهد ELI بسكرة.'],
    ['Leave a Star Rating & Comment', 'أضف تقييمك وتعليقك'],
    ['Yasmine K.', 'ياسمين ك.'],
    ['Lina M.', 'لينا م.'],
    ['Amine B.', 'أمين ب.'],
    ['"My son loves his Saturday English group at ELI Institute! He learned phonics and speaking so quickly."', '«ابني يحب مجموعته للغة الإنجليزية يوم السبت في معهد ELI! تعلّم الصوتيات والتحدث بسرعة كبيرة.»'],
    ['"Interactive lessons, supportive teachers, and a great atmosphere. The placement test put me in the exact right level."', '«دروس تفاعلية، أساتذة داعمون، وأجواء رائعة. اختبار تحديد المستوى وضعني في المستوى المناسب تماماً.»'],
    ['"The speaking sessions at ELI Biskra completely changed my confidence in English interviews. Highly recommended!"', '«حصص المحادثة في معهد ELI بسكرة غيّرت ثقتي تماماً في مقابلات العمل بالإنجليزية. أنصح به بشدة!»']
  ];

  var EXTRA_AR_TO_EN = [
    ['سجّل في الدورة القادمة الآن واستفد من التخفيض الخاص قبل انتهائه.', 'Register for the next course while the special discount is available.'],
    ['يبدأ التسجيل:', 'Registration opens:'],
    ['ينتهي التخفيض:', 'Discount ends:'],
    ['بداية التسجيلات:', 'Registration opens:'],
    ['نهاية التخفيض:', 'Discount ends:'],
    ['اللغة الإنجليزية للكبار (Adults)', 'English for Adults'],
    ['اللغة الإنجليزية للمراهقين (Teens)', 'English for Teens'],
    ['اللغة الإنجليزية للأطفال (Kids)', 'English for Kids'],
    ['اللغة الإنجليزية أونلاين (Online)', 'Online English'],
    ['الإنجليزية للكبار', 'English for Adults'],
    ['الإنجليزية للمراهقين', 'English for Teens'],
    ['الإنجليزية للأطفال', 'English for Kids'],
    ['دورات أونلاين (Online)', 'Online Courses'],
    ['مرحبا بكم في معهد إيلي', 'Welcome to ELI Institute.'],
    ['مرحباً بكم في معهد إيلي', 'Welcome to ELI Institute.'],
    ['لماذا تختار معهد إيلي؟', 'Why Choose ELI Institute?'],
    ['لماذا معهد ELI؟', 'Why Choose ELI Institute?'],
    ['هيئة تدريس معهد ELI', 'ELI ACADEMIC TEAM'],
    ['الفريق الأكاديمي لمعهد ELI', 'ELI ACADEMIC TEAM'],
    ['تعرف على أساتذتنا الخبراء', 'Meet Our Expert Instructors'],
    ['اترك تقييماً وتعليقاً', 'Leave a Star Rating & Comment']
  ];

  var MONTHS_EN_TO_AR = {
    'january': 'جانفي', 'jan': 'جانفي', 'february': 'فيفري', 'feb': 'فيفري',
    'march': 'مارس', 'mar': 'مارس', 'april': 'أفريل', 'apr': 'أفريل',
    'may': 'ماي', 'june': 'جوان', 'jun': 'جوان', 'july': 'جويلية', 'jul': 'جويلية',
    'august': 'أوت', 'aug': 'أوت', 'september': 'سبتمبر', 'sep': 'سبتمبر',
    'october': 'أكتوبر', 'oct': 'أكتوبر', 'november': 'نوفمبر', 'nov': 'نوفمبر',
    'december': 'ديسمبر', 'dec': 'ديسمبر'
  };
  var MONTHS_AR_TO_EN = {
    'جانفي': 'January', 'يناير': 'January', 'فيفري': 'February', 'فبراير': 'February',
    'مارس': 'March', 'أفريل': 'April', 'أبريل': 'April', 'ماي': 'May', 'مايو': 'May',
    'جوان': 'June', 'يونيو': 'June', 'جويلية': 'July', 'يوليو': 'July',
    'أوت': 'August', 'أغسطس': 'August', 'سبتمبر': 'September',
    'أكتوبر': 'October', 'نوفمبر': 'November', 'ديسمبر': 'December'
  };

  function normEn(s){
    return s.replace(/[\u2018\u2019]/g, "'").replace(/[\u201C\u201D]/g, '"').replace(/[\u2013\u2014]/g, '-').replace(/\s+/g, ' ').trim().toLowerCase();
  }
  function normAr(s){
    return s.replace(/[\u064B-\u065F\u0670]/g, '').replace(/[أإآ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي').replace(/[«»""'']/g, '"').replace(/[\u2013\u2014]/g, '-').replace(/\s+/g, ' ').trim().toLowerCase();
  }

  var EN_MAP = {};
  var AR_MAP = {};
  PAIRS.forEach(function(p){ EN_MAP[normEn(p[0])] = p[1]; AR_MAP[normAr(p[1])] = p[0]; });
  EXTRA_AR_TO_EN.forEach(function(p){ AR_MAP[normAr(p[0])] = p[1]; });

  function hasArabic(s){ return /[\u0600-\u06FF]/.test(s); }
  function hasLatin(s){ return /[a-zA-Z]/.test(s); }

  function translateText(raw, targetLang){
    if (!raw || !raw.trim()) return raw;
    // تجاهل الأرقام والرموز البحتة (مثل أرقام العدّ التنازلي 10, 07, 40)
    if (!hasArabic(raw) && !hasLatin(raw)) return raw;

    var lead = (raw.match(/^\s*/) || [''])[0];
    var trail = (raw.match(/\s*$/) || [''])[0];
    var core = raw.trim();
    var pm = core.match(/^([✨✦★⭐🔥🎉🎁📌•·✓✔←→↓]+\s*)/);
    var prefix = pm ? pm[1] : '';
    var body = prefix ? core.slice(prefix.length).trim() : core;
    var m;

    if (targetLang === 'ar') {
      if (!hasLatin(body)) return raw;
      var kEn = normEn(body);
      if (EN_MAP[kEn]) return lead + prefix + EN_MAP[kEn] + trail;

      var cleanMixedAr = body.replace(/\s*\((Adults|Teens|Kids|Online)\)\s*/gi, '').trim();
      if (hasArabic(cleanMixedAr) && cleanMixedAr !== body) return lead + prefix + cleanMixedAr + trail;

      m = body.match(/^(\d+)\s*\+\s*years?\s*experience$/i);
      if (m) return lead + prefix + '+' + m[1] + ' سنوات خبرة' + trail;
      m = body.match(/^([\d.]+)\s*\/\s*5(?:\.0)?\s*average\s*rating\s*[·•-]\s*(\d+)\s*verified\s*reviews?$/i);
      if (m) return lead + prefix + 'تقييم ' + m[1] + ' / 5.0 · ' + m[2] + ' مراجعات موثقة' + trail;
      m = body.match(/^(\d+)\s*\+\s*years?$/i);
      if (m) return lead + prefix + '+' + m[1] + ' سنة' + trail;
      m = body.match(/^(\d+)\s*[-–]\s*(\d+)\s*years?$/i);
      if (m) return lead + prefix + m[1] + '–' + m[2] + ' سنة' + trail;

      var repAr = body
        .replace(/Registration opens\s*:/gi, 'بداية التسجيلات:')
        .replace(/Discount ends\s*:/gi, 'نهاية التخفيض:')
        .replace(/\b(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b/gi, function(w){
          return MONTHS_EN_TO_AR[w.toLowerCase()] || w;
        });
      if (repAr !== body) return lead + prefix + repAr + trail;
      return raw;
    } else {
      if (!hasArabic(body)) return raw;
      var kAr = normAr(body);
      if (AR_MAP[kAr]) return lead + prefix + AR_MAP[kAr] + trail;

      m = body.match(/^\+?\s*(\d+)\s*\+?\s*سنوات?\s*خبر[ةه]$/);
      if (m) return lead + prefix + m[1] + '+ Years Experience' + trail;
      m = body.match(/([\d.]+)\s*\/\s*5(?:\.0)?.*?(\d+)\s*(?:مراجع|تقييم)/);
      if (m) return lead + prefix + m[1] + ' / 5.0 AVERAGE RATING · ' + m[2] + ' VERIFIED REVIEWS' + trail;
      m = body.match(/^\+?\s*(\d+)\s*\+?\s*سن[ةه]$/);
      if (m) return lead + prefix + m[1] + '+ YEARS' + trail;
      m = body.match(/^(\d+)\s*[-–]\s*(\d+)\s*سن[ةه]$/);
      if (m) return lead + prefix + m[1] + '–' + m[2] + ' YEARS' + trail;

      if (/(?:دورات الكبار|الإنجليزية للكبار)/i.test(body)) return lead + prefix + 'English for Adults' + trail;
      if (/(?:دورات المراهقين|الإنجليزية للمراهقين)/i.test(body)) return lead + prefix + 'English for Teens' + trail;
      if (/دورات ال[أا]طفال/i.test(body)) return lead + prefix + 'English for Kids' + trail;
      if (/دورات.*[أا]ونلاين/i.test(body)) return lead + prefix + 'Online Courses' + trail;
      if (/ال[إا]نجليزي[ةه]\s*للكبار/i.test(body)) return lead + prefix + 'English for Adults' + trail;
      if (/ال[إا]نجليزي[ةه]\s*للمراهقين/i.test(body)) return lead + prefix + 'English for Teens' + trail;
      if (/ال[إا]نجليزي[ةه]\s*لل[أا]طفال/i.test(body)) return lead + prefix + 'English for Kids' + trail;

      var repEn = body
        .replace(/(?:بداية التسجيلات|يبدأ التسجيل)\s*:/g, 'Registration opens:')
        .replace(/(?:نهاية التخفيض|ينتهي التخفيض)\s*:/g, 'Discount ends:')
        .replace(/(جانفي|يناير|فيفري|فبراير|مارس|أفريل|أبريل|ماي|مايو|جوان|يونيو|جويلية|يوليو|أوت|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر)/g, function(w){
          return MONTHS_AR_TO_EN[w] || w;
        });
      if (repEn !== body) return lead + prefix + repEn + trail;
      return raw;
    }
  }

  var enMem = new WeakMap();
  var arMem = new WeakMap();

  function isSkipped(el){
    if (!el || el.nodeType !== 1) return false;
    var tag = el.tagName;
    if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'NOSCRIPT' || tag === 'CODE' || tag === 'PRE' || tag === 'TEXTAREA') return true;
    if (el.closest('.eli-globe-menu')) return true;
    return false;
  }

  function applyBilingual(root, lang){
    if (!root) return;
    if (root.querySelectorAll) {
      root.querySelectorAll('[data-en][data-ar]').forEach(function(el){
        if (isSkipped(el)) return;
        var val = el.getAttribute(lang === 'ar' ? 'data-ar' : 'data-en');
        if (val && el.children.length === 0 && el.textContent !== val) {
          el.textContent = val;
        }
      });
    }

    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function(n){
        if (!n.nodeValue || !n.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        if (!hasArabic(n.nodeValue) && !hasLatin(n.nodeValue)) return NodeFilter.FILTER_REJECT;
        if (isSkipped(n.parentElement)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });

    var nodes = [];
    var cur;
    while ((cur = walker.nextNode())) nodes.push(cur);

    nodes.forEach(function(node){
      var v = node.nodeValue;
      if (hasLatin(v) && !hasArabic(v) && !enMem.has(node)) enMem.set(node, v);
      if (hasArabic(v) && !hasLatin(v) && !arMem.has(node)) arMem.set(node, v);

      if (lang === 'en') {
        if (enMem.has(node)) {
          var savedEn = enMem.get(node);
          if (node.nodeValue !== savedEn) node.nodeValue = savedEn;
        } else if (hasArabic(v)) {
          var trEn = translateText(v, 'en');
          if (trEn !== v) { enMem.set(node, trEn); node.nodeValue = trEn; }
        }
      } else {
        if (arMem.has(node)) {
          var savedAr = arMem.get(node);
          if (node.nodeValue !== savedAr) node.nodeValue = savedAr;
        } else if (hasLatin(v)) {
          var trAr = translateText(v, 'ar');
          if (trAr !== v) { arMem.set(node, trAr); node.nodeValue = trAr; }
        }
      }
    });
  }

  function applyVisualPolishes(){
    var eyebrowPatterns = [
      /ELI Institute\s*[·•-]\s*Next Course|معهد\s*ELI\s*[·•-]\s*الدورة القادمة/i,
      /FIND YOUR LEARNING PATH|اكتشف مسارك التعليمي/i,
      /^[\s✨✦★⭐•·]*BEYOND IMAGINATION[\s✨✦★⭐•·]*$|^[\s✨✦★⭐•·]*ما وراء الخيال[\s✨✦★⭐•·]*$/i,
      /ELI ACADEMIC TEAM|هيئة تدريس المعهد|الفريق الأكاديمي/i,
      /AVERAGE RATING|VERIFIED REVIEWS|تقييم.*5\.0|مراجعات موثقة/i,
      /YOUR ENGLISH JOURNEY STARTS HERE|رحلتك في تعلم الإنجليزية/i
    ];

    document.querySelectorAll('section span, section div, section p, main span, main div').forEach(function(el){
      if (el.closest('header, footer, nav, #eliOrbitStage, button, a, blockquote')) return;
      if (el.querySelector('h1, h2, h3, p, section, img')) return;
      var txt = (el.textContent || '').replace(/\s+/g, ' ').trim();
      if (!txt || txt.length > 78) return;
      for (var i = 0; i < eyebrowPatterns.length; i++) {
        if (eyebrowPatterns[i].test(txt)) {
          el.classList.add('eli-yellow-eyebrow');
          break;
        }
      }
    });

    document.querySelectorAll('section h2, main h2').forEach(function(h2){
      var ht = (h2.textContent || '').trim();
      if (/Special registration discount|Choose Your English Learning Path|Why Choose ELI|Meet Our Expert Instructors|What Our Students Say|تخفيضات التسجيل|اختر مسارك|لماذا تختار معهد|نخبة أساتذة|ماذا يقول طلابنا/i.test(ht)) {
        var prev = h2.previousElementSibling;
        if (prev && (prev.textContent || '').trim().length <= 80 && !prev.querySelector('h1, h2, h3, img')) {
          prev.classList.add('eli-yellow-eyebrow');
        }
      }
    });

    document.querySelectorAll('section').forEach(function(sec){
      if (!/What Our Students Say|ماذا يقول طلابنا/i.test(sec.textContent || '')) return;
      sec.querySelectorAll('h1, h2').forEach(function(h){
        if (/What Our Students Say|ماذا يقول طلابنا/i.test(h.textContent || '')) {
          h.classList.add('eli-students-heading-white');
        }
      });
      sec.querySelectorAll('p').forEach(function(p){
        if (/Real ratings and comments|تقييمات وتعليقات حقيقية|تقييمات وآراء حقيقية/i.test((p.textContent || '').trim())) {
          p.classList.add('eli-students-sub-white');
        }
      });
      sec.querySelectorAll('a, button').forEach(function(btn){
        if (/Leave a Star Rating|أضف تقييمك|اترك تقييما|اترك تقييماً/i.test((btn.textContent || '').trim())) {
          btn.classList.add('eli-yellow-cta-btn');
        }
      });
    });
  }

  function currentLang(){
    var l = (document.documentElement.getAttribute('lang') || '').toLowerCase();
    var d = (document.documentElement.getAttribute('dir') || '').toLowerCase();
    return (l.startsWith('ar') || d === 'rtl') ? 'ar' : 'en';
  }

  // حارس واحد فقط وخفيف لقسم التخفيضات: لا يتدخل إطلاقاً عند تغيّر الأرقام فقط، ويعالج أي نص مخالف فورياً قبل الرسم
  function guardCampaignSection(){
    document.querySelectorAll('h1, h2, h3').forEach(function(h){
      if (!/Special registration discount|تخفيض(?:ات)? التسجيل الخاص/i.test(h.textContent || '')) return;
      var sec = h.closest('section') || h.parentElement;
      if (!sec || sec.dataset.eliV9Guard === '1') return;
      sec.dataset.eliV9Guard = '1';

      var busy = false;
      var campObs = new MutationObserver(function(){
        if (busy) return;
        var lang = currentLang();
        busy = true;
        campObs.disconnect();
        try {
          applyBilingual(sec, lang);
          var prev = h.previousElementSibling;
          if (prev && (prev.textContent || '').trim().length <= 75) {
            prev.classList.add('eli-yellow-eyebrow');
          }
        } finally {
          campObs.observe(sec, { childList: true, subtree: true, characterData: true });
          busy = false;
        }
      });
      campObs.observe(sec, { childList: true, subtree: true, characterData: true });
    });
  }

  function runAll(lang){
    var target = lang || currentLang();
    applyBilingual(document.body, target);
    applyVisualPolishes();
    guardCampaignSection();
  }

  function init(){
    runAll(currentLang());

    document.addEventListener('click', function(e){
      var item = e.target && e.target.closest ? e.target.closest('.eli-globe-item') : null;
      if (item) {
        var target = item.getAttribute('data-target') || item.getAttribute('data-lang');
        if (target === 'ar' || target === 'en') {
          // نترك Globe V5 ينقر زر اللغة الأصلي أولاً دون تعديل lang مسبقاً حتى يتزامن كود الموقع الأصلي
          setTimeout(function(){
            try {
              localStorage.setItem('eli_lang', target);
              localStorage.setItem('lang', target);
            } catch(err){}
            document.cookie = 'lang=' + target + '; path=/; max-age=31536000';
            document.cookie = 'eli_lang=' + target + '; path=/; max-age=31536000';
            if ((document.documentElement.getAttribute('lang') || '').toLowerCase() !== target) {
              document.documentElement.setAttribute('lang', target);
            }
            document.documentElement.setAttribute('dir', target === 'ar' ? 'rtl' : 'ltr');
            runAll(target);
          }, 120);
          setTimeout(function(){ runAll(target); }, 350);
        }
        return;
      }

      var themeBtn = e.target && e.target.closest ? e.target.closest('#eliThemeFloat') : null;
      if (themeBtn) {
        setTimeout(function(){
          applyBilingual(themeBtn, currentLang());
          applyVisualPolishes();
        }, 60);
      }
    }, true);

    var obs = new MutationObserver(function(){
      runAll(currentLang());
    });
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ['lang', 'dir', 'data-theme'] });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
</script>


<script>/* ELI: Adaptive Students Title Contrast */(function(){if(!document.getElementById("eliStuContrastCSS")){var s=document.createElement("style");s.id="eliStuContrastCSS";s.textContent="html body .eli-students-heading-white,html[data-theme=light] body .eli-students-heading-white{color:#4c1d95!important;-webkit-text-fill-color:#4c1d95!important;}html body .eli-students-sub-white,html[data-theme=light] body .eli-students-sub-white{color:#475569!important;-webkit-text-fill-color:#475569!important;}html[data-theme=dark] body .eli-students-heading-white,html.dark body .eli-students-heading-white,html body .eli-students-dark-bg .eli-students-heading-white{color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;}html[data-theme=dark] body .eli-students-sub-white,html.dark body .eli-students-sub-white,html body .eli-students-dark-bg .eli-students-sub-white{color:rgba(255,255,255,0.92)!important;-webkit-text-fill-color:rgba(255,255,255,0.92)!important;}";(document.head||document.documentElement).appendChild(s);}function isDark(el){var cs=getComputedStyle(el),bi=cs.backgroundImage||"";if(bi&&bi!=="none"&&bi.indexOf("rgb")!==-1){var parts=bi.split("rgb").slice(1),sum=0,cnt=0;parts.forEach(function(x){var n=x.split(")")[0].split(/[^0-9.]+/).filter(Boolean).map(Number);if(n.length>=3){sum+=0.299*n[0]+0.587*n[1]+0.114*n[2];cnt++;}});if(cnt)return(sum/cnt)<145;}var n=(cs.backgroundColor||"").split(/[^0-9.]+/).filter(Boolean).map(Number);if(n.length<3||(n.length>=4&&n[3]<0.25))return false;return(0.299*n[0]+0.587*n[1]+0.114*n[2])<145;}function sync(){document.querySelectorAll("section").forEach(function(sec){if(/What Our Students Say|ماذا يقول طلابنا/i.test(sec.textContent||"")){sec.classList.toggle("eli-students-dark-bg",isDark(sec));}});}if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",sync);else sync();setTimeout(sync,300);new MutationObserver(sync).observe(document.documentElement,{attributes:true,attributeFilter:["data-theme","class"]});})();</script>
<script>
/* ELI: Placement Test Section Split Redesign V1 */
(function(){
  if (window.__ELI_TEST_V1_LOADED) return;
  window.__ELI_TEST_V1_LOADED = true;

  if (!document.getElementById('eliTestRedesignCSS')) {
    var st = document.createElement('style');
    st.id = 'eliTestRedesignCSS';
    st.textContent = `
      @keyframes eliFloatSoft {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-7px); }
      }
      @keyframes eliBtnSheen {
        0% { left: -75%; }
        45%, 100% { left: 130%; }
      }
      .eli-test-v2-section {
        position: relative !important;
        overflow: hidden !important;
        padding-top: 78px !important;
        padding-bottom: 78px !important;
        background-image:
          radial-gradient(circle at 82% 28%, rgba(250, 204, 21, 0.16) 0%, rgba(250, 204, 21, 0) 44%),
          radial-gradient(circle at 14% 78%, rgba(168, 85, 247, 0.28) 0%, rgba(59, 7, 100, 0) 50%),
          linear-gradient(135deg, #2b0f5c 0%, #4c1d95 52%, #6d28d9 100%) !important;
      }
      .eli-test-v2-grid {
        position: relative !important;
        z-index: 2 !important;
        max-width: 1160px !important;
        margin: 0 auto !important;
        padding: 0 24px !important;
        display: grid !important;
        grid-template-columns: minmax(0, 1.08fr) minmax(0, 0.92fr) !important;
        gap: 44px !important;
        align-items: center !important;
      }
      .eli-test-v2-left {
        text-align: start !important;
        margin: 0 !important;
        max-width: 100% !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: flex-start !important;
      }
      .eli-test-v2-left h1,
      .eli-test-v2-left h2 {
        text-align: start !important;
        line-height: 1.12 !important;
        margin-bottom: 14px !important;
        text-shadow: 0 6px 26px rgba(15, 5, 36, 0.35) !important;
      }
      .eli-test-v2-left p {
        text-align: start !important;
        max-width: 520px !important;
        color: rgba(255, 255, 255, 0.9) !important;
      }
      .eli-test-v2-left .eli-accent-line,
      .eli-test-v2-left > div:empty {
        margin-inline: 0 !important;
      }
      .eli-test-v2-left .eli-pills-row {
        justify-content: flex-start !important;
        gap: 10px !important;
      }
      .eli-test-v2-left a[href*="test"],
      .eli-test-v2-left a[href*="placement"],
      .eli-test-v2-left a[href*="login"],
      .eli-test-v2-left button {
        position: relative !important;
        overflow: hidden !important;
        transition: transform 0.22s ease, box-shadow 0.22s ease !important;
        box-shadow: 0 12px 30px rgba(250, 204, 21, 0.38) !important;
      }
      .eli-test-v2-left a[href*="test"]::after,
      .eli-test-v2-left a[href*="placement"]::after,
      .eli-test-v2-left a[href*="login"]::after {
        content: "" !important;
        position: absolute !important;
        top: 0 !important;
        left: -75% !important;
        width: 45% !important;
        height: 100% !important;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.55), transparent) !important;
        transform: skewX(-20deg) !important;
        animation: eliBtnSheen 3.6s ease-in-out infinite !important;
        pointer-events: none !important;
      }
      .eli-test-v2-left a[href*="test"]:hover,
      .eli-test-v2-left a[href*="placement"]:hover,
      .eli-test-v2-left a[href*="login"]:hover {
        transform: translateY(-2px) scale(1.02) !important;
        box-shadow: 0 16px 36px rgba(250, 204, 21, 0.5) !important;
      }

      /* البطاقة التفاعلية لمستويات CEFR */
      .eli-test-v2-right {
        position: relative !important;
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
      }
      .eli-cefr-glow {
        position: absolute !important;
        width: 320px !important;
        height: 320px !important;
        border-radius: 999px !important;
        background: radial-gradient(circle, rgba(250, 204, 21, 0.28) 0%, rgba(168, 85, 247, 0.14) 52%, transparent 72%) !important;
        filter: blur(22px) !important;
        pointer-events: none !important;
      }
      .eli-cefr-card {
        position: relative !important;
        z-index: 2 !important;
        width: 100% !important;
        max-width: 440px !important;
        border-radius: 24px !important;
        padding: 24px !important;
        background: rgba(255, 255, 255, 0.1) !important;
        border: 1.5px solid rgba(250, 204, 21, 0.35) !important;
        backdrop-filter: blur(16px) !important;
        -webkit-backdrop-filter: blur(16px) !important;
        box-shadow: 0 24px 55px rgba(17, 5, 42, 0.45), inset 0 1px 0 rgba(255,255,255,0.22) !important;
        color: #ffffff !important;
        text-align: start !important;
      }
      .eli-cefr-head {
        display: flex !important;
        align-items: center !important;
        justify-content: space-between !important;
        gap: 10px !important;
        margin-bottom: 18px !important;
      }
      .eli-cefr-head-title {
        font-size: 13px !important;
        font-weight: 800 !important;
        letter-spacing: 0.4px !important;
        color: #facc15 !important;
        text-transform: uppercase !important;
      }
      .eli-cefr-live {
        display: inline-flex !important;
        align-items: center !important;
        gap: 6px !important;
        font-size: 11px !important;
        font-weight: 700 !important;
        padding: 4px 10px !important;
        border-radius: 999px !important;
        background: rgba(34, 197, 94, 0.18) !important;
        border: 1px solid rgba(74, 222, 128, 0.45) !important;
        color: #bbf7d0 !important;
      }
      .eli-cefr-live-dot {
        width: 7px !important;
        height: 7px !important;
        border-radius: 999px !important;
        background: #4ade80 !important;
        box-shadow: 0 0 8px #4ade80 !important;
      }
      .eli-cefr-main {
        display: flex !important;
        align-items: center !important;
        gap: 18px !important;
        margin-bottom: 18px !important;
      }
      .eli-cefr-ring {
        width: 86px !important;
        height: 86px !important;
        border-radius: 999px !important;
        flex-shrink: 0 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        background: conic-gradient(#facc15 var(--eli-pct, 74%), rgba(255,255,255,0.14) 0) !important;
        padding: 6px !important;
        box-shadow: 0 8px 24px rgba(250, 204, 21, 0.25) !important;
        transition: all 0.35s ease !important;
      }
      .eli-cefr-ring-in {
        width: 100% !important;
        height: 100% !important;
        border-radius: 999px !important;
        background: #35126e !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        justify-content: center !important;
        line-height: 1.05 !important;
      }
      .eli-cefr-code {
        font-size: 23px !important;
        font-weight: 900 !important;
        color: #facc15 !important;
      }
      .eli-cefr-score {
        font-size: 11px !important;
        font-weight: 700 !important;
        color: rgba(255,255,255,0.8) !important;
      }
      .eli-cefr-name {
        font-size: 18px !important;
        font-weight: 800 !important;
        color: #ffffff !important;
        margin-bottom: 4px !important;
      }
      .eli-cefr-desc {
        font-size: 12.5px !important;
        line-height: 1.45 !important;
        color: rgba(255,255,255,0.82) !important;
      }
      .eli-cefr-chips {
        display: grid !important;
        grid-template-columns: repeat(6, 1fr) !important;
        gap: 6px !important;
        margin-bottom: 18px !important;
      }
      .eli-cefr-chip {
        border: 1px solid rgba(255,255,255,0.22) !important;
        background: rgba(255,255,255,0.08) !important;
        color: rgba(255,255,255,0.88) !important;
        border-radius: 10px !important;
        padding: 7px 0 !important;
        font-size: 12px !important;
        font-weight: 800 !important;
        cursor: pointer !important;
        transition: all 0.2s ease !important;
      }
      .eli-cefr-chip:hover {
        background: rgba(250, 204, 21, 0.2) !important;
        border-color: rgba(250, 204, 21, 0.7) !important;
      }
      .eli-cefr-chip.is-active {
        background: #facc15 !important;
        color: #2e1065 !important;
        border-color: #facc15 !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 14px rgba(250, 204, 21, 0.35) !important;
      }
      .eli-cefr-bars {
        display: flex !important;
        flex-direction: column !important;
        gap: 10px !important;
        margin-bottom: 16px !important;
      }
      .eli-cefr-bar-row {
        display: flex !important;
        flex-direction: column !important;
        gap: 4px !important;
      }
      .eli-cefr-bar-lbl {
        display: flex !important;
        justify-content: space-between !important;
        font-size: 11.5px !important;
        font-weight: 700 !important;
        color: rgba(255,255,255,0.88) !important;
      }
      .eli-cefr-track {
        height: 7px !important;
        border-radius: 999px !important;
        background: rgba(255,255,255,0.14) !important;
        overflow: hidden !important;
      }
      .eli-cefr-fill {
        height: 100% !important;
        border-radius: 999px !important;
        background: linear-gradient(90deg, #facc15 0%, #fb7185 100%) !important;
        transition: width 0.45s cubic-bezier(.22,1,.36,1) !important;
      }
      .eli-cefr-foot {
        display: flex !important;
        align-items: center !important;
        justify-content: space-between !important;
        gap: 8px !important;
        padding-top: 12px !important;
        border-top: 1px solid rgba(255,255,255,0.14) !important;
        font-size: 12px !important;
      }
      .eli-cefr-foot-lbl { color: rgba(255,255,255,0.75) !important; font-weight: 600 !important; }
      .eli-cefr-foot-val {
        color: #2e1065 !important;
        background: #facc15 !important;
        padding: 4px 10px !important;
        border-radius: 999px !important;
        font-weight: 800 !important;
        font-size: 11.5px !important;
      }
      .eli-cefr-float-top {
        position: absolute !important;
        top: -16px !important;
        inset-inline-end: 14px !important;
        z-index: 4 !important;
        background: #2e1065 !important;
        color: #facc15 !important;
        border: 1.5px solid #facc15 !important;
        border-radius: 999px !important;
        padding: 5px 12px !important;
        font-size: 11.5px !important;
        font-weight: 800 !important;
        box-shadow: 0 10px 24px rgba(17, 5, 42, 0.4) !important;
        animation: eliFloatSoft 4s ease-in-out infinite !important;
      }
      @media (max-width: 920px) {
        .eli-test-v2-grid {
          grid-template-columns: 1fr !important;
          gap: 34px !important;
        }
        .eli-test-v2-left {
          align-items: center !important;
          text-align: center !important;
        }
        .eli-test-v2-left h1,
        .eli-test-v2-left h2,
        .eli-test-v2-left p {
          text-align: center !important;
        }
        .eli-test-v2-left .eli-accent-line,
        .eli-test-v2-left > div:empty {
          margin-inline: auto !important;
        }
        .eli-test-v2-left .eli-pills-row {
          justify-content: center !important;
        }
      }
    `;
    (document.head || document.documentElement).appendChild(st);
  }

  var LEVELS = [
    { code:'A0', pct:18, g:22, v:18, r:15,
      enName:'Absolute Beginner', arName:'مبتدئ تأسيسي',
      enDesc:'Start from the alphabet, phonics, and everyday basics.', arDesc:'ابدأ من الأساسيات والنطق والجمل اليومية البسيطة.',
      enCourse:'ELI Starter Foundation', arCourse:'مسار التأسيس ELI' },
    { code:'A1', pct:34, g:38, v:35, r:30,
      enName:'Elementary', arName:'أساسي A1',
      enDesc:'Introduce yourself and handle simple daily conversations.', arDesc:'التعريف بالنفس وإدارة المحادثات اليومية البسيطة.',
      enCourse:'ELI Elementary Track', arCourse:'المسار الأساسي A1' },
    { code:'A2', pct:52, g:55, v:50, r:54,
      enName:'Pre-Intermediate', arName:'ما قبل المتوسط A2',
      enDesc:'Communicate clearly in familiar travel, study, and work topics.', arDesc:'التواصل بوضوح في مواقف الدراسة والعمل والسفر.',
      enCourse:'ELI Pre-Intermediate', arCourse:'ما قبل المتوسط A2' },
    { code:'B1', pct:74, g:76, v:72, r:75,
      enName:'Intermediate', arName:'متوسط B1',
      enDesc:'Speak with growing fluency and express ideas confidently.', arDesc:'التحدث بطلاقة متنامية والتعبير عن أفكارك بثقة.',
      enCourse:'ELI Fluency Builder B1', arCourse:'تطوير الطلاقة B1' },
    { code:'B2', pct:88, g:86, v:90, r:88,
      enName:'Upper-Intermediate', arName:'فوق المتوسط B2',
      enDesc:'Debate, present, and succeed in academic or job interviews.', arDesc:'المناقشة والعروض التقديمية ومقابلات العمل بثقة.',
      enCourse:'ELI Pro & IELTS Prep', arCourse:'التحضير المهني و IELTS' },
    { code:'C1', pct:96, g:95, v:97, r:96,
      enName:'Advanced Fluency', arName:'متقدم C1',
      enDesc:'Master nuanced expression, leadership, and executive English.', arDesc:'إتقان التعبير الدقيق والإنجليزية الأكاديمية والمهنية.',
      enCourse:'ELI Executive Mastery', arCourse:'الإتقان المتقدم C1' }
  ];

  var STATIC_DICT = [
    ['FREE ONLINE ASSESSMENT · 10–15 MIN', 'تقييم مجاني أونلاين · 10–15 دقيقة'],
    ['FREE ONLINE ASSESSMENT · 10-15 MIN', 'تقييم مجاني أونلاين · 10–15 دقيقة'],
    ['Take the Test...', 'اجتز الاختبار...'],
    ['Discover Your Level', 'اكتشف مستواك'],
    ['Sign in to your ELI account, choose your age group, and discover your English level.', 'سجّل الدخول إلى حسابك في معهد ELI، اختر فئتك العمرية، واكتشف مستواك في الإنجليزية.'],
    ['Kids, Teens & Adults Tracks', 'مسارات الأطفال والمراهقين والكبار'],
    ['CEFR Levels A0 to C1', 'مستويات CEFR من A0 إلى C1'],
    ['Instant Score & Course Match', 'نتيجة فورية وتوجيه للدورة المناسبة'],
    ['Continue to Placement Test →', 'المتابعة إلى اختبار تحديد المستوى ←'],
    ['Continue to Placement Test', 'المتابعة إلى اختبار تحديد المستوى']
  ];

  function isAr(){
    var l = (document.documentElement.getAttribute('lang') || '').toLowerCase();
    var d = (document.documentElement.getAttribute('dir') || '').toLowerCase();
    return l.startsWith('ar') || d === 'rtl';
  }

  function translateLeft(left){
    var ar = isAr();
    var walker = document.createTreeWalker(left, NodeFilter.SHOW_TEXT, null);
    var nodes = [], n;
    while ((n = walker.nextNode())) {
      if (n.nodeValue && n.nodeValue.trim()) nodes.push(n);
    }
    nodes.forEach(function(node){
      var raw = node.nodeValue;
      var trimmed = raw.trim();
      var prefixMatch = trimmed.match(/^([✦✨✓✔•·]+\s*)/);
      var prefix = prefixMatch ? prefixMatch[1] : '';
      var body = prefix ? trimmed.slice(prefix.length).trim() : trimmed;
      for (var i = 0; i < STATIC_DICT.length; i++) {
        var en = STATIC_DICT[i][0], arTxt = STATIC_DICT[i][1];
        if (ar && body.toLowerCase() === en.toLowerCase()) {
          node.nodeValue = raw.replace(trimmed, prefix + arTxt);
          break;
        }
        if (!ar && body === arTxt) {
          node.nodeValue = raw.replace(trimmed, prefix + en);
          break;
        }
      }
    });
  }

  function buildSection(){
    var targetSec = null, targetH = null;
    document.querySelectorAll('section').forEach(function(sec){
      if (targetSec) return;
      var h = sec.querySelector('h1, h2, h3');
      if (h && /Take the Test|Discover Your Level|اجتز الاختبار/i.test(sec.textContent || '')) {
        targetSec = sec;
        targetH = h;
      }
    });
    if (!targetSec || targetSec.dataset.eliTestV2 === '1') return;
    targetSec.dataset.eliTestV2 = '1';
    targetSec.classList.add('eli-test-v2-section');

    // إيجاد الحاوية المباشرة للعنوان داخل السكشن دون المساس بطبقات الخلفية
    var inner = targetH;
    while (inner && inner.parentElement && inner.parentElement !== targetSec) {
      inner = inner.parentElement;
    }

    var grid = document.createElement('div');
    grid.className = 'eli-test-v2-grid';

    var left;
    if (inner && inner !== targetH) {
      left = inner;
      left.classList.add('eli-test-v2-left');
      targetSec.insertBefore(grid, left);
      grid.appendChild(left);
    } else {
      left = document.createElement('div');
      left.className = 'eli-test-v2-left';
      Array.prototype.slice.call(targetSec.children).forEach(function(ch){
        var pos = getComputedStyle(ch).position;
        if (pos !== 'absolute' && ch.tagName !== 'SCRIPT' && ch.tagName !== 'STYLE') {
          left.appendChild(ch);
        }
      });
      targetSec.appendChild(grid);
      grid.appendChild(left);
    }

    // تحديد صف الشارات الصغيرة لتنسيق محاذاته
    left.querySelectorAll('div').forEach(function(d){
      if (/Kids, Teens|CEFR Levels|مسارات الأطفال/i.test(d.textContent || '') && d.children.length >= 2) {
        d.classList.add('eli-pills-row');
      }
    });

    // بناء البطاقة التفاعلية لمستويات CEFR
    var right = document.createElement('div');
    right.className = 'eli-test-v2-right';
    right.innerHTML =
      '<div class="eli-cefr-glow"></div>' +
      '<div class="eli-cefr-card">' +
        '<div class="eli-cefr-float-top" data-role="floatBadge">✨ CEFR Official Scale</div>' +
        '<div class="eli-cefr-head">' +
          '<span class="eli-cefr-head-title" data-role="headTitle">Live Level Preview</span>' +
          '<span class="eli-cefr-live"><span class="eli-cefr-live-dot"></span><span data-role="liveTxt">Instant Result</span></span>' +
        '</div>' +
        '<div class="eli-cefr-main">' +
          '<div class="eli-cefr-ring" data-role="ring">' +
            '<div class="eli-cefr-ring-in">' +
              '<span class="eli-cefr-code" data-role="code">B1</span>' +
              '<span class="eli-cefr-score" data-role="score">74%</span>' +
            '</div>' +
          '</div>' +
          '<div>' +
            '<div class="eli-cefr-name" data-role="lvlName">Intermediate</div>' +
            '<div class="eli-cefr-desc" data-role="lvlDesc"></div>' +
          '</div>' +
        '</div>' +
        '<div class="eli-cefr-chips">' +
          LEVELS.map(function(lv, idx){
            return '<button type="button" class="eli-cefr-chip" data-idx="' + idx + '">' + lv.code + '</button>';
          }).join('') +
        '</div>' +
        '<div class="eli-cefr-bars">' +
          '<div class="eli-cefr-bar-row"><div class="eli-cefr-bar-lbl"><span data-role="b1">Grammar & Structure</span><span data-role="b1v">76%</span></div><div class="eli-cefr-track"><div class="eli-cefr-fill" data-role="b1f"></div></div></div>' +
          '<div class="eli-cefr-bar-row"><div class="eli-cefr-bar-lbl"><span data-role="b2">Vocabulary & Usage</span><span data-role="b2v">72%</span></div><div class="eli-cefr-track"><div class="eli-cefr-fill" data-role="b2f"></div></div></div>' +
          '<div class="eli-cefr-bar-row"><div class="eli-cefr-bar-lbl"><span data-role="b3">Reading Comprehension</span><span data-role="b3v">75%</span></div><div class="eli-cefr-track"><div class="eli-cefr-fill" data-role="b3f"></div></div></div>' +
        '</div>' +
        '<div class="eli-cefr-foot">' +
          '<span class="eli-cefr-foot-lbl" data-role="footLbl">Matched Course</span>' +
          '<span class="eli-cefr-foot-val" data-role="footVal">ELI Fluency Builder B1</span>' +
        '</div>' +
      '</div>';

    grid.appendChild(right);

    var curIdx = 3; // نبدأ بعرض مستوى B1
    var userClicked = false;

    function renderCard(){
      var ar = isAr();
      var lv = LEVELS[curIdx];
      var q = function(r){ return right.querySelector('[data-role="' + r + '"]'); };

      q('floatBadge').textContent = ar ? '✨ مقياس CEFR المعتمد' : '✨ CEFR Official Scale';
      q('headTitle').textContent = ar ? 'معاينة نتيجة الاختبار' : 'Live Level Preview';
      q('liveTxt').textContent = ar ? 'نتيجة فورية' : 'Instant Result';
      q('ring').style.setProperty('--eli-pct', lv.pct + '%');
      q('code').textContent = lv.code;
      q('score').textContent = lv.pct + '%';
      q('lvlName').textContent = ar ? lv.arName : lv.enName;
      q('lvlDesc').textContent = ar ? lv.arDesc : lv.enDesc;
      q('b1').textContent = ar ? 'القواعد والتراكيب' : 'Grammar & Structure';
      q('b2').textContent = ar ? 'المفردات والاستخدام' : 'Vocabulary & Usage';
      q('b3').textContent = ar ? 'الفهم القرائي' : 'Reading Comprehension';
      q('b1v').textContent = lv.g + '%'; q('b1f').style.width = lv.g + '%';
      q('b2v').textContent = lv.v + '%'; q('b2f').style.width = lv.v + '%';
      q('b3v').textContent = lv.r + '%'; q('b3f').style.width = lv.r + '%';
      q('footLbl').textContent = ar ? 'الدورة المقترحة لك' : 'Matched Course';
      q('footVal').textContent = ar ? lv.arCourse : lv.enCourse;

      right.querySelectorAll('.eli-cefr-chip').forEach(function(btn){
        btn.classList.toggle('is-active', Number(btn.getAttribute('data-idx')) === curIdx);
      });
      translateLeft(left);
    }

    right.addEventListener('click', function(e){
      var chip = e.target && e.target.closest ? e.target.closest('.eli-cefr-chip') : null;
      if (!chip) return;
      userClicked = true;
      curIdx = Number(chip.getAttribute('data-idx'));
      renderCard();
    });

    renderCard();
    setInterval(function(){
      if (userClicked || document.hidden) return;
      curIdx = (curIdx + 1) % LEVELS.length;
      renderCard();
    }, 3400);

    new MutationObserver(renderCard).observe(document.documentElement, {
      attributes: true, attributeFilter: ['lang', 'dir', 'data-theme']
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', buildSection);
  else buildSection();
})();
</script>



<script>
/* ELI: High-Converting Marketing Promo Bubble V3 (Grand Swim Entrance + Gentle Float) */
(function(){
  if (window.__ELI_PROMO_MKT_V3) return;
  window.__ELI_PROMO_MKT_V3 = true;

  function isHiddenContext(){
    if (window.__ELI_HIDE_PROMO === true) return true;
    try {
      if (sessionStorage.getItem('eli_promo_dismissed') === '1') return true;
    } catch(e) {}
    var p = (window.location.pathname || '/').toLowerCase();
    var exact = ['/admin', '/superadmin', '/teacher', '/test', '/submit', '/register', '/signup', '/login', '/payment', '/checkout', '/learn'];
    var prefixes = ['/admin/', '/superadmin/', '/test/', '/submit/', '/register/', '/login/', '/payment/', '/pay/', '/checkout/', '/chargily/', '/learn/'];
    if (exact.indexOf(p) !== -1) return true;
    for (var i = 0; i < prefixes.length; i++) {
      if (p.indexOf(prefixes[i]) === 0) return true;
    }
    if (p.indexOf('/teacher/') === 0 && p.indexOf('/teacher/profile/') !== 0) return true;
    return false;
  }

  function forceHidePromo(){
    if (!document.getElementById('eliPromoForceHideClient')) {
      var hs = document.createElement('style');
      hs.id = 'eliPromoForceHideClient';
      hs.textContent = 'html body #eliPromoBubble#eliPromoBubble#eliPromoBubble, html body #eliPromoCard { display: none !important; visibility: hidden !important; opacity: 0 !important; pointer-events: none !important; }';
      (document.head || document.documentElement).appendChild(hs);
    }
    var b = document.getElementById('eliPromoBubble');
    if (b) { b.hidden = true; b.style.setProperty('display', 'none', 'important'); }
    var c = document.getElementById('eliPromoCard');
    if (c) { c.hidden = true; c.style.setProperty('display', 'none', 'important'); }
  }

  document.addEventListener('click', function(ev){
    if (ev.target && ev.target.closest && ev.target.closest('#eliPromoBubble .eli-promo-close')) {
      try { sessionStorage.setItem('eli_promo_dismissed', '1'); } catch(e) {}
      forceHidePromo();
    }
  }, true);

  if (isHiddenContext()) {
    forceHidePromo();
    document.addEventListener('DOMContentLoaded', forceHidePromo);
    return;
  }

  var CSS_TEXT = `
    @keyframes eliPromoRadar {
      0% { transform: scale(1); opacity: 0.78; }
      100% { transform: scale(1.52); opacity: 0; }
    }
    @keyframes eliDotPulse {
      0%, 100% { transform: scale(1); opacity: 1; }
      50% { transform: scale(1.38); opacity: 0.5; }
    }
    /* أنيميشن الدخول التسويقية: فقاعة كبيرة تسبح بحركة بارزة ثم تستقر في مكانها */
    @keyframes eliBubbleGrandSwim {
      0% {
        transform: translate3d(34vw, -36vh, 0) scale(0.35) rotate(-14deg);
        opacity: 0;
      }
      14% {
        transform: translate3d(32vw, -40vh, 0) scale(1.92) rotate(7deg);
        opacity: 1;
      }
      32% {
        transform: translate3d(18vw, -48vh, 0) scale(1.78) rotate(-9deg);
        opacity: 1;
      }
      50% {
        transform: translate3d(26vw, -26vh, 0) scale(1.62) rotate(8deg);
        opacity: 1;
      }
      68% {
        transform: translate3d(9vw, -18vh, 0) scale(1.34) rotate(-6deg);
        opacity: 1;
      }
      84% {
        transform: translate3d(3vw, -6vh, 0) scale(1.12) rotate(3deg);
        opacity: 1;
      }
      94% {
        transform: translate3d(0, 4px, 0) scale(0.95) rotate(-1.5deg);
        opacity: 1;
      }
      100% {
        transform: translate3d(0, 0, 0) scale(1) rotate(0deg);
        opacity: 1;
      }
    }
    @keyframes eliBubbleGrandSwimMobile {
      0% {
        transform: translate3d(24vw, -30vh, 0) scale(0.4) rotate(-12deg);
        opacity: 0;
      }
      16% {
        transform: translate3d(22vw, -34vh, 0) scale(1.62) rotate(7deg);
        opacity: 1;
      }
      36% {
        transform: translate3d(10vw, -40vh, 0) scale(1.52) rotate(-8deg);
        opacity: 1;
      }
      56% {
        transform: translate3d(18vw, -22vh, 0) scale(1.36) rotate(6deg);
        opacity: 1;
      }
      76% {
        transform: translate3d(5vw, -10vh, 0) scale(1.14) rotate(-4deg);
        opacity: 1;
      }
      93% {
        transform: translate3d(0, 4px, 0) scale(0.95) rotate(1deg);
        opacity: 1;
      }
      100% {
        transform: translate3d(0, 0, 0) scale(1) rotate(0deg);
        opacity: 1;
      }
    }
    /* حركة طفو هادئة وجميلة بعد الاستقرار */
    @keyframes eliPromoGentleFloat {
      0%, 100% { transform: translate3d(0, 0, 0) rotate(0deg); }
      25% { transform: translate3d(1.5px, -6px, 0) rotate(-1.6deg); }
      50% { transform: translate3d(0, -9px, 0) rotate(0deg); }
      75% { transform: translate3d(-1.5px, -5px, 0) rotate(1.6deg); }
    }
    @keyframes eliCalloutPop {
      0% { opacity: 0; transform: translateY(-50%) scale(0.75); }
      70% { opacity: 1; transform: translateY(-50%) scale(1.05); }
      100% { opacity: 1; transform: translateY(-50%) scale(1); }
    }

    html body #eliPromoBubble#eliPromoBubble {
      position: fixed !important;
      bottom: 24px;
      left: 22px;
      width: 72px !important;
      height: 72px !important;
      min-width: 72px !important;
      min-height: 72px !important;
      max-width: 72px !important;
      max-height: 72px !important;
      padding: 0 !important;
      margin: 0 !important;
      box-sizing: border-box !important;
      border-radius: 999px !important;
      border: 2.5px solid #facc15 !important;
      background: linear-gradient(145deg, #6d28d9 0%, #3b0764 100%) !important;
      color: #facc15 !important;
      box-shadow: 0 12px 30px rgba(46, 16, 101, 0.38) !important;
      flex-direction: column !important;
      align-items: center !important;
      justify-content: center !important;
      gap: 2px !important;
      overflow: visible !important;
      z-index: 9999 !important;
      cursor: pointer !important;
      text-decoration: none !important;
      line-height: 1 !important;
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif !important;
      -webkit-tap-highlight-color: transparent !important;
    }
    html body #eliPromoBubble#eliPromoBubble:not([style*="display: none"]):not([style*="display:none"]):not([hidden]) {
      display: flex !important;
    }
    html body #eliPromoBubble#eliPromoBubble.eli-promo-grand-enter {
      animation: eliBubbleGrandSwim 2.85s cubic-bezier(0.22, 1, 0.36, 1) forwards !important;
      box-shadow: 0 18px 54px rgba(250, 204, 21, 0.56), 0 14px 36px rgba(59, 7, 100, 0.5) !important;
      z-index: 10005 !important;
    }
    html body #eliPromoBubble#eliPromoBubble.eli-promo-grand-enter::after {
      animation: eliPromoRadar 1.05s ease-out infinite !important;
    }
    html body #eliPromoBubble#eliPromoBubble.eli-promo-grand-enter .eli-promo-callout {
      opacity: 0 !important;
      pointer-events: none !important;
    }
    html body #eliPromoBubble#eliPromoBubble.eli-promo-callout-pop .eli-promo-callout {
      animation: eliCalloutPop 0.45s cubic-bezier(0.22, 1, 0.36, 1) forwards !important;
    }
    html body #eliPromoBubble#eliPromoBubble.eli-promo-idle-float:not(.eli-bubble-pinned):not(.eli-promo-dragging):not(:hover) {
      animation: eliPromoGentleFloat 3.8s ease-in-out infinite !important;
    }
    html body #eliPromoBubble#eliPromoBubble::after {
      content: "" !important;
      position: absolute !important;
      inset: -5px !important;
      border-radius: 999px !important;
      border: 2.5px solid #facc15 !important;
      pointer-events: none !important;
      animation: eliPromoRadar 2s ease-out infinite !important;
    }
    html body #eliPromoBubble#eliPromoBubble.eli-bubble-pinned::after {
      animation: none !important;
      opacity: 0 !important;
    }
    html body #eliPromoBubble#eliPromoBubble > svg,
    html body #eliPromoBubble#eliPromoBubble svg {
      width: 26px !important;
      height: 26px !important;
      min-width: 26px !important;
      min-height: 26px !important;
      margin: 2px 0 0 0 !important;
      padding: 0 !important;
      display: block !important;
      flex-shrink: 0 !important;
      color: #facc15 !important;
      pointer-events: none !important;
    }
    html body #eliPromoBubble#eliPromoBubble .eli-promo-inner-lbl {
      display: block !important;
      margin: 0 !important;
      padding: 0 !important;
      font-size: 11px !important;
      font-weight: 900 !important;
      letter-spacing: 0.4px !important;
      color: #facc15 !important;
      line-height: 1.05 !important;
      text-transform: uppercase !important;
      text-shadow: 0 1px 4px rgba(0, 0, 0, 0.45) !important;
      pointer-events: none !important;
      white-space: nowrap !important;
    }
    html body #eliPromoBubble#eliPromoBubble .eli-promo-badge {
      position: absolute !important;
      top: -5px !important;
      right: -5px !important;
      left: auto !important;
      bottom: auto !important;
      width: 24px !important;
      height: 24px !important;
      min-width: 24px !important;
      min-height: 24px !important;
      max-width: 24px !important;
      max-height: 24px !important;
      padding: 0 !important;
      margin: 0 !important;
      border-radius: 999px !important;
      display: flex !important;
      align-items: center !important;
      justify-content: center !important;
      background: linear-gradient(135deg, #ef4444 0%, #f59e0b 100%) !important;
      color: #ffffff !important;
      border: 2px solid #facc15 !important;
      font-size: 12px !important;
      font-weight: 900 !important;
      line-height: 1 !important;
      box-shadow: 0 4px 12px rgba(239, 68, 68, 0.45) !important;
      z-index: 4 !important;
      pointer-events: none !important;
    }
    html body #eliPromoBubble#eliPromoBubble .eli-promo-close {
      position: absolute !important;
      top: -6px !important;
      left: -6px !important;
      right: auto !important;
      bottom: auto !important;
      width: 22px !important;
      height: 22px !important;
      min-width: 22px !important;
      min-height: 22px !important;
      max-width: 22px !important;
      max-height: 22px !important;
      padding: 0 !important;
      margin: 0 !important;
      border-radius: 999px !important;
      display: flex !important;
      align-items: center !important;
      justify-content: center !important;
      background: #1e1b4b !important;
      color: #ffffff !important;
      border: 1.5px solid #ffffff !important;
      font-size: 12px !important;
      font-weight: 900 !important;
      line-height: 1 !important;
      cursor: pointer !important;
      box-shadow: 0 3px 8px rgba(0, 0, 0, 0.3) !important;
      z-index: 5 !important;
    }
    html body #eliPromoBubble#eliPromoBubble .eli-promo-pin {
      position: absolute !important;
      bottom: -6px !important;
      left: -6px !important;
      top: auto !important;
      right: auto !important;
      width: 22px !important;
      height: 22px !important;
      min-width: 22px !important;
      min-height: 22px !important;
      max-width: 22px !important;
      max-height: 22px !important;
      padding: 0 !important;
      margin: 0 !important;
      border-radius: 999px !important;
      display: flex !important;
      align-items: center !important;
      justify-content: center !important;
      background: #ffffff !important;
      color: #2e1065 !important;
      border: 1.5px solid #facc15 !important;
      font-size: 11px !important;
      line-height: 1 !important;
      cursor: pointer !important;
      box-shadow: 0 3px 8px rgba(0, 0, 0, 0.25) !important;
      z-index: 5 !important;
    }
    html body #eliPromoBubble#eliPromoBubble .eli-promo-callout {
      position: absolute !important;
      left: calc(100% + 14px) !important;
      right: auto !important;
      top: 50% !important;
      bottom: auto !important;
      transform: translateY(-50%) !important;
      width: auto !important;
      max-width: none !important;
      min-height: 0 !important;
      margin: 0 !important;
      box-sizing: border-box !important;
      background: #ffffff !important;
      color: #2e1065 !important;
      border: 2px solid #facc15 !important;
      border-radius: 14px !important;
      padding: 8px 14px !important;
      box-shadow: 0 10px 28px rgba(46, 16, 101, 0.26) !important;
      white-space: nowrap !important;
      text-align: start !important;
      cursor: pointer !important;
      z-index: 2 !important;
      display: block !important;
      transition: opacity 0.25s ease !important;
    }
    html[data-theme="dark"] body #eliPromoBubble#eliPromoBubble .eli-promo-callout,
    html.dark body #eliPromoBubble#eliPromoBubble .eli-promo-callout {
      background: #2e1065 !important;
      color: #ffffff !important;
      box-shadow: 0 10px 28px rgba(0, 0, 0, 0.55) !important;
    }
    html body #eliPromoBubble#eliPromoBubble .eli-promo-callout::before {
      content: "" !important;
      position: absolute !important;
      left: -7px !important;
      right: auto !important;
      top: 50% !important;
      bottom: auto !important;
      width: 11px !important;
      height: 11px !important;
      background: inherit !important;
      border-left: 2px solid #facc15 !important;
      border-bottom: 2px solid #facc15 !important;
      border-right: none !important;
      border-top: none !important;
      transform: translateY(-50%) rotate(45deg) !important;
    }
    html body #eliPromoBubble#eliPromoBubble.eli-callout-left .eli-promo-callout {
      left: auto !important;
      right: calc(100% + 14px) !important;
    }
    html body #eliPromoBubble#eliPromoBubble.eli-callout-left .eli-promo-callout::before {
      left: auto !important;
      right: -7px !important;
      border-left: none !important;
      border-bottom: none !important;
      border-right: 2px solid #facc15 !important;
      border-top: 2px solid #facc15 !important;
    }
    html body #eliPromoBubble#eliPromoBubble .eli-pc-top {
      display: flex !important;
      align-items: center !important;
      gap: 6px !important;
      margin: 0 !important;
      padding: 0 !important;
      font-size: 13px !important;
      font-weight: 900 !important;
      line-height: 1.2 !important;
      color: #3b0764 !important;
    }
    html[data-theme="dark"] body #eliPromoBubble#eliPromoBubble .eli-pc-top,
    html.dark body #eliPromoBubble#eliPromoBubble .eli-pc-top {
      color: #facc15 !important;
    }
    html body #eliPromoBubble#eliPromoBubble .eli-pc-dot {
      width: 8px !important;
      height: 8px !important;
      border-radius: 999px !important;
      background: #ef4444 !important;
      box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.25) !important;
      flex-shrink: 0 !important;
      display: inline-block !important;
      animation: eliDotPulse 1.4s ease-in-out infinite !important;
    }
    html body #eliPromoBubble#eliPromoBubble.eli-bubble-pinned .eli-pc-dot {
      animation: none !important;
    }
    html body #eliPromoBubble#eliPromoBubble .eli-pc-sub {
      display: block !important;
      margin: 2px 0 0 0 !important;
      padding: 0 !important;
      font-size: 11px !important;
      font-weight: 700 !important;
      line-height: 1.25 !important;
      color: #6b21a8 !important;
    }
    html[data-theme="dark"] body #eliPromoBubble#eliPromoBubble .eli-pc-sub,
    html.dark body #eliPromoBubble#eliPromoBubble .eli-pc-sub {
      color: rgba(255, 255, 255, 0.88) !important;
    }
    @media (max-width: 640px) {
      html body #eliPromoBubble#eliPromoBubble {
        width: 62px !important;
        height: 62px !important;
        min-width: 62px !important;
        min-height: 62px !important;
        max-width: 62px !important;
        max-height: 62px !important;
      }
      html body #eliPromoBubble#eliPromoBubble.eli-promo-grand-enter {
        animation-name: eliBubbleGrandSwimMobile !important;
      }
      html body #eliPromoBubble#eliPromoBubble > svg,
      html body #eliPromoBubble#eliPromoBubble svg {
        width: 22px !important;
        height: 22px !important;
        min-width: 22px !important;
        min-height: 22px !important;
      }
      html body #eliPromoBubble#eliPromoBubble .eli-promo-inner-lbl { font-size: 10px !important; }
      html body #eliPromoBubble#eliPromoBubble .eli-promo-callout,
      html body #eliPromoBubble#eliPromoBubble.eli-callout-left .eli-promo-callout {
        left: 0 !important;
        right: auto !important;
        top: auto !important;
        bottom: calc(100% + 12px) !important;
        transform: none !important;
        padding: 6px 11px !important;
      }
      html body #eliPromoBubble#eliPromoBubble.eli-promo-callout-pop .eli-promo-callout {
        animation: none !important;
        opacity: 1 !important;
      }
      html body #eliPromoBubble#eliPromoBubble .eli-promo-callout::before,
      html body #eliPromoBubble#eliPromoBubble.eli-callout-left .eli-promo-callout::before {
        left: 24px !important;
        right: auto !important;
        top: auto !important;
        bottom: -7px !important;
        border-left: 2px solid #facc15 !important;
        border-bottom: 2px solid #facc15 !important;
        border-right: none !important;
        border-top: none !important;
        transform: rotate(-45deg) !important;
      }
      html body #eliPromoBubble#eliPromoBubble .eli-pc-top { font-size: 12px !important; }
      html body #eliPromoBubble#eliPromoBubble .eli-pc-sub { font-size: 10px !important; }
    }
    @media (prefers-reduced-motion: reduce) {
      html body #eliPromoBubble#eliPromoBubble.eli-promo-grand-enter,
      html body #eliPromoBubble#eliPromoBubble.eli-promo-idle-float {
        animation: none !important;
      }
    }
  `;

  function ensureStyleAtEnd(){
    var st = document.getElementById('eliPromoMktCSS');
    if (!st) {
      st = document.createElement('style');
      st.id = 'eliPromoMktCSS';
    }
    st.textContent = CSS_TEXT;
    var host = document.body || document.head || document.documentElement;
    if (st.parentNode !== host || host.lastElementChild !== st) host.appendChild(st);
  }

  function isAr(){
    var l = (document.documentElement.getAttribute('lang') || '').toLowerCase();
    var d = (document.documentElement.getAttribute('dir') || '').toLowerCase();
    return l.indexOf('ar') === 0 || d === 'rtl';
  }

  function updateSide(){
    var b = document.getElementById('eliPromoBubble');
    if (!b || window.innerWidth <= 640) return;
    if (b.classList.contains('eli-promo-grand-enter')) return;
    var r = b.getBoundingClientRect();
    if (r.width > 0) b.classList.toggle('eli-callout-left', r.left + r.width / 2 > window.innerWidth * 0.55);
  }

  function getCachedPct(){
    var cardTxt = (document.getElementById('eliPromoCard') || {}).textContent || '';
    var m = cardTxt.match(/(\d{1,2}\s*%)/);
    if (m) {
      var pct = m[1].replace(/\s+/g, '');
      try { sessionStorage.setItem('eli_promo_pct', pct); } catch(e) {}
      return pct;
    }
    try { return sessionStorage.getItem('eli_promo_pct') || ''; } catch(e) { return ''; }
  }

  var introStarted = false;
  function playGrandEntrance(b){
    if (introStarted || !b) return;
    introStarted = true;
    var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var alreadySeen = false;
    try { alreadySeen = sessionStorage.getItem('eli_promo_swim_done') === '1'; } catch(e) {}
    var navEntry = (window.performance && performance.getEntriesByType) ? performance.getEntriesByType('navigation')[0] : null;
    var isHomeReload = navEntry && navEntry.type === 'reload' && (window.location.pathname === '/' || window.location.pathname === '');

    if (reduced || (alreadySeen && !isHomeReload) || b.classList.contains('eli-bubble-pinned')) {
      b.classList.add('eli-promo-idle-float');
      return;
    }
    try { sessionStorage.setItem('eli_promo_swim_done', '1'); } catch(e) {}
    b.classList.remove('eli-promo-idle-float');
    b.classList.add('eli-promo-grand-enter');

    var finishEntrance = function(){
      if (!b.classList.contains('eli-promo-grand-enter')) return;
      b.classList.remove('eli-promo-grand-enter');
      b.classList.add('eli-promo-callout-pop');
      b.classList.add('eli-promo-idle-float');
      updateSide();
      setTimeout(function(){ b.classList.remove('eli-promo-callout-pop'); }, 600);
    };
    b.addEventListener('animationend', function onEnd(ev){
      if (ev.animationName === 'eliBubbleGrandSwim' || ev.animationName === 'eliBubbleGrandSwimMobile') {
        b.removeEventListener('animationend', onEnd);
        finishEntrance();
      }
    });
    b.addEventListener('mousedown', finishEntrance, { once: true });
    b.addEventListener('touchstart', finishEntrance, { once: true, passive: true });
    setTimeout(finishEntrance, 3050);
  }

  function upgradePromo(){
    if (isHiddenContext()) { forceHidePromo(); return; }
    ensureStyleAtEnd();
    var b = document.getElementById('eliPromoBubble');
    if (!b) return;

    var lbl = b.querySelector('.eli-promo-inner-lbl');
    if (!lbl) {
      lbl = document.createElement('span');
      lbl.className = 'eli-promo-inner-lbl';
      var svg = b.querySelector('svg');
      if (svg && svg.parentNode === b) svg.insertAdjacentElement('afterend', lbl);
      else b.appendChild(lbl);
    }

    var callout = b.querySelector('.eli-promo-callout');
    if (!callout) {
      callout = document.createElement('div');
      callout.className = 'eli-promo-callout';
      callout.innerHTML =
        '<div class="eli-pc-top"><span class="eli-pc-dot"></span><span class="eli-pc-title"></span></div>' +
        '<div class="eli-pc-sub"></div>';
      b.appendChild(callout);
    }

    if (!b.__eliDragWired) {
      b.__eliDragWired = true;
      b.addEventListener('mousedown', function(){ b.classList.add('eli-promo-dragging'); });
      b.addEventListener('touchstart', function(){ b.classList.add('eli-promo-dragging'); }, { passive: true });
      window.addEventListener('mouseup', function(){ b.classList.remove('eli-promo-dragging'); updateSide(); });
      window.addEventListener('touchend', function(){ b.classList.remove('eli-promo-dragging'); updateSide(); });
    }

    var ar = isAr();
    var pct = getCachedPct();

    lbl.textContent = ar ? (pct ? ('خصم ' + pct) : 'تخفيض') : (pct ? (pct + ' OFF') : 'SALE');
    callout.querySelector('.eli-pc-title').textContent = ar
      ? (pct ? ('تخفيض ' + pct + ' متاح الآن!') : 'تخفيض خاص متاح الآن!')
      : (pct ? (pct + ' Discount Live!') : 'Special Discount Live!');
    callout.querySelector('.eli-pc-sub').textContent = ar
      ? 'عرض لفترة محدودة · اضغط هنا'
      : 'Limited offer · Tap to claim';
    callout.setAttribute('dir', ar ? 'rtl' : 'ltr');

    playGrandEntrance(b);
    updateSide();
  }

  function init(){
    upgradePromo();
    setTimeout(upgradePromo, 350);
    setTimeout(upgradePromo, 1200);
    window.addEventListener('resize', updateSide);
    var _pmTmr = null;
    new MutationObserver(function(){
      clearTimeout(_pmTmr);
      _pmTmr = setTimeout(upgradePromo, 90);
    }).observe(document.documentElement, {
      attributes: true, attributeFilter: ['lang', 'dir', 'data-theme', 'class']
    });
  }

  ensureStyleAtEnd();
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
</script>

<style id="eliLightPurpleGlowCSS">
  /* ELI: Fancy Purple Glow on Light/White Sections (Light Mode Only) */
  html:not([data-theme="dark"]):not(.dark) .eli-light-glow-head {
    position: relative !important;
    isolation: isolate !important;
  }
  html:not([data-theme="dark"]):not(.dark) .eli-light-glow-head::before {
    content: "" !important;
    position: absolute !important;
    left: 50% !important;
    top: 50% !important;
    transform: translate(-50%, -52%) !important;
    width: min(880px, 96vw) !important;
    height: calc(100% + 76px) !important;
    background: radial-gradient(
      ellipse 64% 88% at 50% 44%,
      rgba(124, 58, 237, 0.14) 0%,
      rgba(139, 92, 246, 0.07) 44%,
      rgba(255, 255, 255, 0) 76%
    ) !important;
    pointer-events: none !important;
    z-index: -1 !important;
  }
  html:not([data-theme="dark"]):not(.dark) .eli-light-glow-title {
    color: #2e1065 !important;
    text-shadow:
      0 6px 24px rgba(109, 40, 217, 0.22),
      0 2px 7px rgba(76, 29, 149, 0.12) !important;
  }
  html:not([data-theme="dark"]):not(.dark) .eli-light-glow-sub {
    text-shadow: 0 2px 14px rgba(109, 40, 217, 0.13) !important;
  }
  html:not([data-theme="dark"]):not(.dark) .eli-light-glow-card-title {
    text-shadow:
      0 4px 16px rgba(109, 40, 217, 0.15),
      0 1px 3px rgba(76, 29, 149, 0.08) !important;
  }
</style>
<script>
/* ELI: Apply Fancy Purple Glow Automatically to All White/Light Sections */
(function(){
  if (window.__ELI_LIGHT_GLOW_V1) return;
  window.__ELI_LIGHT_GLOW_V1 = true;

  function parseRgba(str){
    var m = String(str || '').match(/rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)(?:\s*,\s*([\d.]+))?\s*\)/i);
    if (!m) return null;
    return { r: +m[1], g: +m[2], b: +m[3], a: m[4] === undefined ? 1 : +m[4] };
  }
  function lum(c){ return 0.299 * c.r + 0.587 * c.g + 0.114 * c.b; }

  function hasDarkBgImage(bgImg){
    if (!bgImg || bgImg === 'none') return false;
    if (/url\(/i.test(bgImg)) return true;
    var matches = bgImg.match(/rgba?\([^)]+\)/gi);
    if (!matches || !matches.length) return false;
    for (var i = 0; i < matches.length; i++) {
      var c = parseRgba(matches[i]);
      if (c && c.a > 0.35 && lum(c) < 175) return true;
    }
    return false;
  }

  function isOnLightBg(el){
    var cur = el;
    while (cur && cur.nodeType === 1) {
      var cs = window.getComputedStyle(cur);
      if (hasDarkBgImage(cs.backgroundImage)) return false;
      var c = parseRgba(cs.backgroundColor);
      if (c && c.a > 0.18) return lum(c) >= 205;
      if (cur === document.body) break;
      cur = cur.parentElement;
    }
    return true;
  }

  function applyGlow(){
    var p = (window.location.pathname || '/').toLowerCase();
    if (p.indexOf('/admin') === 0 || p.indexOf('/superadmin') === 0) return;

    var isDark = document.documentElement.getAttribute('data-theme') === 'dark' ||
                 document.documentElement.classList.contains('dark');
    if (isDark) return;

    // 1) تطبيق الهالة البنفسجية الناعمة على كل رؤوس الأقسام ذات الخلفية البيضاء/الفاتحة
    var heads = document.querySelectorAll(
      '.eli-section-heading, .eli-home-section > header, section > .section-header, section > .section-head'
    );
    heads.forEach(function(h){
      if (!isOnLightBg(h)) return;
      h.classList.add('eli-light-glow-head');
      h.querySelectorAll('h1, h2').forEach(function(t){
        if (!t.closest('a, button, .eli-eyebrow, .badge, .pill') && isOnLightBg(t)) {
          t.classList.add('eli-light-glow-title');
        }
      });
      h.querySelectorAll('p').forEach(function(sub){
        if (!sub.closest('a, button, .eli-eyebrow, .badge, .pill') && isOnLightBg(sub)) {
          sub.classList.add('eli-light-glow-sub');
        }
      });
    });

    // 2) تطبيق الظل البنفسجي الناعم على بقية عناوين الأقسام والبطاقات فوق الخلفية البيضاء
    document.querySelectorAll('main h1, main h2, section h1, section h2').forEach(function(el){
      if (el.closest('header, nav, footer, a, button, #eliPromoBubble, #eliPromoCard, .hero, .eli-hero, .eli-eyebrow')) return;
      if (!isOnLightBg(el)) return;
      el.classList.add('eli-light-glow-title');
      var par = el.parentElement;
      if (par && par.tagName !== 'BODY' && par.tagName !== 'MAIN' && !par.classList.contains('eli-light-glow-head')) {
        var pcs = window.getComputedStyle(par);
        if (pcs.textAlign === 'center' && isOnLightBg(par) && par.children.length <= 5) {
          par.classList.add('eli-light-glow-head');
        }
      }
    });

    document.querySelectorAll('.eli-home-section h3, section .card h3, .eli-fac-name').forEach(function(el){
      if (el.closest('header, nav, footer, a, button, .hero, .eli-hero')) return;
      if (isOnLightBg(el)) el.classList.add('eli-light-glow-card-title');
    });
  }

  function run(){
    applyGlow();
    setTimeout(applyGlow, 350);
    setTimeout(applyGlow, 1200);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run);
  else run();

  var _eliGlowTmr = null;
  new MutationObserver(function(){ clearTimeout(_eliGlowTmr); _eliGlowTmr = setTimeout(applyGlow, 180); }).observe(document.documentElement, {
    attributes: true, attributeFilter: ['data-theme', 'class']
  });
})();
</script>

<!-- ELI_CHATBOT_WIDGET_START -->
{% if eli_show_chatbot is not defined or eli_show_chatbot() %}
{% set _cbcfg = eli_chatbot_public_cfg() if eli_chatbot_public_cfg is defined else {} %}
<style id="eliChatbotCSS">
  #eliChatWidget, #eliChatWidget * {
    box-sizing: border-box;
    font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  }
  #eliChatToggle {
    position: fixed !important;
    {{ 'left: 22px !important; right: auto !important;' if _cbcfg.get('position') == 'left' else 'right: 22px !important; left: auto !important;' }}
    bottom: {{ _cbcfg.get('bottom_offset', 84) }}px !important;
    width: 54px !important;
    height: 54px !important;
    border-radius: 999px !important;
    border: 2px solid #facc15 !important;
    background: linear-gradient(135deg, #4c1d95 0%, #6d28d9 100%) !important;
    color: #facc15 !important;
    box-shadow: 0 12px 28px rgba(46, 16, 101, 0.34) !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    cursor: pointer !important;
    z-index: 9995 !important;
    padding: 0 !important;
    margin: 0 !important;
    transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.22s ease !important;
  }
  #eliChatToggle:hover {
    transform: translateY(-3px) scale(1.05) !important;
    box-shadow: 0 16px 34px rgba(46, 16, 101, 0.44) !important;
  }
  #eliChatToggle svg {
    width: 24px !important;
    height: 24px !important;
    stroke: #facc15 !important;
    fill: none !important;
    display: block !important;
  }
  #eliChatToggle .eli-chat-online-dot {
    position: absolute;
    top: 1px;
    right: 1px;
    width: 12px;
    height: 12px;
    border-radius: 999px;
    background: #22c55e;
    border: 2px solid #ffffff;
    box-shadow: 0 0 0 2px rgba(34, 197, 94, 0.25);
    display: {{ 'block' if _cbcfg.get('show_online_dot', True) else 'none' }};
  }
  #eliChatPanel {
    position: fixed !important;
    {{ 'left: 22px !important; right: auto !important;' if _cbcfg.get('position') == 'left' else 'right: 22px !important; left: auto !important;' }}
    bottom: {{ (_cbcfg.get('bottom_offset', 84) | int) + 64 }}px !important;
    width: 360px !important;
    max-width: calc(100vw - 24px) !important;
    height: 490px !important;
    max-height: calc(100vh - 175px) !important;
    border-radius: 20px !important;
    background: #ffffff !important;
    border: 1.5px solid rgba(109, 40, 217, 0.2) !important;
    box-shadow: 0 22px 54px rgba(30, 12, 66, 0.28) !important;
    display: flex !important;
    flex-direction: column !important;
    overflow: hidden !important;
    z-index: 9998 !important;
    opacity: 0 !important;
    transform: translateY(14px) scale(0.96) !important;
    pointer-events: none !important;
    visibility: hidden !important;
    transition: opacity 0.24s cubic-bezier(0.22, 1, 0.36, 1), transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), visibility 0.24s ease !important;
  }
  #eliChatPanel.eli-chat-open {
    opacity: 1 !important;
    transform: translateY(0) scale(1) !important;
    pointer-events: auto !important;
    visibility: visible !important;
  }
  html[data-theme="dark"] #eliChatPanel,
  html.dark #eliChatPanel {
    background: #1b0b33 !important;
    border-color: rgba(250, 204, 21, 0.34) !important;
    box-shadow: 0 24px 58px rgba(0, 0, 0, 0.62) !important;
  }
  .eli-chat-head {
    background: linear-gradient(135deg, #3b0764 0%, #5b21b6 100%);
    color: #ffffff;
    padding: 13px 15px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    border-bottom: 2px solid #facc15;
    flex-shrink: 0;
  }
  .eli-chat-head-left { display: flex; align-items: center; gap: 10px; min-width: 0; }
  .eli-chat-avatar {
    width: 36px; height: 36px; border-radius: 999px;
    background: rgba(250, 204, 21, 0.16); border: 1.5px solid #facc15;
    display: flex; align-items: center; justify-content: center; flex-shrink: 0;
  }
  .eli-chat-avatar svg { width: 19px !important; height: 19px !important; stroke: #facc15 !important; fill: none !important; }
  .eli-chat-title { font-size: 14px; font-weight: 900; color: #ffffff; line-height: 1.2; }
  .eli-chat-sub { font-size: 11px; font-weight: 600; color: rgba(255, 255, 255, 0.85); display: flex; align-items: center; gap: 5px; margin-top: 2px; }
  .eli-chat-sub-dot { width: 7px; height: 7px; border-radius: 999px; background: #4ade80; display: inline-block; }
  .eli-chat-close {
    width: 30px !important; height: 30px !important; border-radius: 999px !important;
    border: 1px solid rgba(255, 255, 255, 0.28) !important; background: rgba(255, 255, 255, 0.12) !important;
    color: #ffffff !important; display: flex !important; align-items: center !important; justify-content: center !important;
    cursor: pointer !important; padding: 0 !important; flex-shrink: 0;
  }
  .eli-chat-close svg { width: 16px !important; height: 16px !important; stroke: #ffffff !important; fill: none !important; }
  .eli-chat-body { flex: 1; overflow-y: auto; padding: 14px; display: flex; flex-direction: column; gap: 10px; background: #faf8ff; scroll-behavior: smooth; }
  html[data-theme="dark"] .eli-chat-body, html.dark .eli-chat-body { background: #140726; }
  @keyframes eliMsgPop { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }
  .eli-msg { max-width: 86%; padding: 10px 13px; border-radius: 15px; font-size: 13px; line-height: 1.5; word-wrap: break-word; animation: eliMsgPop 0.2s ease-out; }
  .eli-msg-bot { align-self: flex-start; background: #ffffff; color: #2e1065; border: 1px solid rgba(109, 40, 217, 0.14); border-bottom-left-radius: 4px; box-shadow: 0 4px 12px rgba(46, 16, 101, 0.06); }
  html[data-theme="dark"] .eli-msg-bot, html.dark .eli-msg-bot { background: #28124d; color: #f8fafc; border-color: rgba(250, 204, 21, 0.22); }
  .eli-msg-user { align-self: flex-end; background: linear-gradient(135deg, #4c1d95 0%, #6d28d9 100%); color: #ffffff; border-bottom-right-radius: 4px; box-shadow: 0 4px 12px rgba(76, 29, 149, 0.22); }
  .eli-typing-dots { display: inline-flex; align-items: center; gap: 5px; height: 16px; padding: 0 2px; }
  .eli-typing-dots span { width: 6px; height: 6px; border-radius: 999px; background: #6d28d9; animation: eliTypingBounce 1.1s infinite ease-in-out; }
  html[data-theme="dark"] .eli-typing-dots span, html.dark .eli-typing-dots span { background: #facc15; }
  .eli-typing-dots span:nth-child(2) { animation-delay: 0.16s; }
  .eli-typing-dots span:nth-child(3) { animation-delay: 0.32s; }
  @keyframes eliTypingBounce { 0%, 80%, 100% { transform: scale(0.7); opacity: 0.4; } 40% { transform: scale(1.1); opacity: 1; } }
  .eli-msg-links { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
  .eli-msg-link { display: inline-flex; align-items: center; padding: 5px 11px; border-radius: 999px; background: #f3e8ff; color: #4c1d95 !important; border: 1px solid rgba(109, 40, 217, 0.25); font-size: 11.5px; font-weight: 800; text-decoration: none !important; transition: background 0.18s ease, color 0.18s ease; }
  .eli-msg-link:hover { background: #4c1d95; color: #facc15 !important; }
  html[data-theme="dark"] .eli-msg-link, html.dark .eli-msg-link { background: rgba(250, 204, 21, 0.14); color: #facc15 !important; border-color: rgba(250, 204, 21, 0.4); }
  html[data-theme="dark"] .eli-msg-link:hover, html.dark .eli-msg-link:hover { background: #facc15; color: #2e1065 !important; }
  .eli-chat-chips { padding: 8px 12px; display: flex; flex-wrap: wrap; gap: 6px; background: #ffffff; border-top: 1px solid rgba(109, 40, 217, 0.1); flex-shrink: 0; }
  html[data-theme="dark"] .eli-chat-chips, html.dark .eli-chat-chips { background: #1b0b33; border-top-color: rgba(250, 204, 21, 0.16); }
  .eli-chat-chip { padding: 6px 11px !important; border-radius: 999px !important; border: 1px solid rgba(109, 40, 217, 0.24) !important; background: #faf5ff !important; color: #3b0764 !important; font-size: 11.5px !important; font-weight: 700 !important; cursor: pointer !important; line-height: 1.2 !important; min-height: 0 !important; user-select: none !important; transition: transform 0.15s ease, background 0.18s ease, color 0.18s ease !important; }
  .eli-chat-chip:hover { background: #4c1d95 !important; color: #facc15 !important; border-color: #4c1d95 !important; transform: translateY(-1px) !important; }
  html[data-theme="dark"] .eli-chat-chip, html.dark .eli-chat-chip { background: rgba(109, 40, 217, 0.24) !important; color: #f3e8ff !important; border-color: rgba(250, 204, 21, 0.3) !important; }
  html[data-theme="dark"] .eli-chat-chip:hover, html.dark .eli-chat-chip:hover { background: #facc15 !important; color: #2e1065 !important; }
  .eli-chat-form { display: flex; align-items: center; gap: 8px; padding: 10px 12px; background: #ffffff; border-top: 1px solid rgba(109, 40, 217, 0.12); flex-shrink: 0; }
  html[data-theme="dark"] .eli-chat-form, html.dark .eli-chat-form { background: #1b0b33; border-top-color: rgba(250, 204, 21, 0.2); }
  #eliChatInput { flex: 1; min-width: 0; height: 38px !important; padding: 0 13px !important; border-radius: 999px !important; border: 1.5px solid rgba(109, 40, 217, 0.24) !important; background: #faf8ff !important; color: #2e1065 !important; font-size: 13px !important; outline: none !important; margin: 0 !important; }
  #eliChatInput:focus { border-color: #6d28d9 !important; }
  html[data-theme="dark"] #eliChatInput, html.dark #eliChatInput { background: #28124d !important; color: #ffffff !important; border-color: rgba(250, 204, 21, 0.32) !important; }
  #eliChatSend { width: 38px !important; height: 38px !important; border-radius: 999px !important; border: none !important; background: linear-gradient(135deg, #4c1d95 0%, #6d28d9 100%) !important; color: #facc15 !important; display: flex !important; align-items: center !important; justify-content: center !important; cursor: pointer !important; flex-shrink: 0 !important; padding: 0 !important; margin: 0 !important; }
  #eliChatSend svg { width: 17px !important; height: 17px !important; stroke: #facc15 !important; fill: none !important; }
  @media (max-width: 640px) {
    #eliChatToggle { {{ 'left: 14px !important; right: auto !important;' if _cbcfg.get('position') == 'left' else 'right: 14px !important; left: auto !important;' }} bottom: {{ (_cbcfg.get('bottom_offset', 84) | int) - 6 }}px !important; width: 50px !important; height: 50px !important; }
    #eliChatPanel { {{ 'left: 12px !important; right: auto !important;' if _cbcfg.get('position') == 'left' else 'right: 12px !important; left: auto !important;' }} bottom: {{ (_cbcfg.get('bottom_offset', 84) | int) + 52 }}px !important; height: 430px !important; }
  }
</style>

<div id="eliChatWidget" class="notranslate" translate="no" data-no-translate="1">
  <button type="button" id="eliChatToggle" aria-label="Open ELI Assistant" title="{{ _cbcfg.get('title_en', 'ELI Smart Assistant') }}">
    <span class="eli-chat-online-dot" aria-hidden="true"></span>
    <svg viewBox="0 0 24 24" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>
    </svg>
  </button>

  <div id="eliChatPanel" role="dialog" aria-label="ELI Smart Assistant">
    <div class="eli-chat-head">
      <div class="eli-chat-head-left">
        <div class="eli-chat-avatar" aria-hidden="true">
          <svg viewBox="0 0 24 24" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M22 10L12 5 2 10l10 5 10-5z"/>
            <path d="M6 12.5V17c0 1.4 2.7 2.5 6 2.5s6-1.1 6-2.5v-4.5"/>
          </svg>
        </div>
        <div>
          <div class="eli-chat-title" id="eliChatTitle">{{ _cbcfg.get('title_en', 'ELI Smart Assistant') }}</div>
          <div class="eli-chat-sub"><span class="eli-chat-sub-dot"></span><span id="eliChatSub">{{ _cbcfg.get('subtitle_en', 'Online · Instant Answers') }}</span></div>
        </div>
      </div>
      <button type="button" class="eli-chat-close" id="eliChatClose" aria-label="Close">
        <svg viewBox="0 0 24 24" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
          <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
        </svg>
      </button>
    </div>

    <div class="eli-chat-body" id="eliChatBody"></div>
    <div class="eli-chat-chips" id="eliChatChips"></div>

    <form class="eli-chat-form" id="eliChatForm" autocomplete="off">
      <input type="text" id="eliChatInput" maxlength="400" placeholder="{{ _cbcfg.get('placeholder_en', 'Ask about courses, levels, registration...') }}" />
      <button type="submit" id="eliChatSend" aria-label="Send">
        <svg viewBox="0 0 24 24" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
          <line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/>
        </svg>
      </button>
    </form>
  </div>
</div>

<script>
/* ELI: Smart Hybrid Chatbot Widget V3 (Admin-Controlled Config) */
(function(){
  if (window.__ELI_CHAT_V3) return;
  window.__ELI_CHAT_V3 = true;

  var CFG = {{ _cbcfg | tojson }};
  var widget = document.getElementById('eliChatWidget');
  var toggle = document.getElementById('eliChatToggle');
  var panel = document.getElementById('eliChatPanel');
  var closeBtn = document.getElementById('eliChatClose');
  var body = document.getElementById('eliChatBody');
  var chipsEl = document.getElementById('eliChatChips');
  var form = document.getElementById('eliChatForm');
  var input = document.getElementById('eliChatInput');
  var titleEl = document.getElementById('eliChatTitle');
  var subEl = document.getElementById('eliChatSub');
  if (!widget || !toggle || !panel) return;

  var p = (window.location.pathname || '/').toLowerCase();
  var hiddenList = Array.isArray(CFG.hidden_paths) ? CFG.hidden_paths : ['/admin', '/superadmin', '/teacher', '/test', '/submit', '/register', '/login', '/payment', '/checkout'];
  var shouldHide = hiddenList.some(function(hp){
    if (hp === '/') return p === '/';
    if (hp === '/teacher') return p === '/teacher' || (p.indexOf('/teacher/') === 0 && p.indexOf('/teacher/profile/') !== 0);
    return p === hp || p.indexOf(hp + '/') === 0;
  });
  if (shouldHide) { widget.remove(); return; }

  function isAr(){
    var l = (document.documentElement.getAttribute('lang') || '').toLowerCase();
    var d = (document.documentElement.getAttribute('dir') || document.body.getAttribute('dir') || '').toLowerCase();
    return l.indexOf('ar') === 0 || d === 'rtl';
  }

  var lastLang = null;
  var greeted = false;
  var reqSeq = 0;

  function scrollBottom(){ requestAnimationFrame(function(){ body.scrollTop = body.scrollHeight; }); }

  function addMessage(text, who, links, isTyping){
    var div = document.createElement('div');
    div.className = 'eli-msg ' + (who === 'user' ? 'eli-msg-user' : 'eli-msg-bot');
    if (isTyping) {
      div.innerHTML = '<span class="eli-typing-dots" aria-label="typing"><span></span><span></span><span></span></span>';
    } else {
      var pEl = document.createElement('div');
      pEl.textContent = text;
      div.appendChild(pEl);
      if (links && links.length) {
        var lw = document.createElement('div');
        lw.className = 'eli-msg-links';
        links.forEach(function(lk){
          var a = document.createElement('a');
          a.className = 'eli-msg-link';
          a.href = lk.url;
          if (/^https?:\/\//i.test(lk.url)) { a.target = '_blank'; a.rel = 'noopener'; }
          a.textContent = lk.label;
          lw.appendChild(a);
        });
        div.appendChild(lw);
      }
    }
    body.appendChild(div);
    scrollBottom();
    return div;
  }

  function syncLang(force){
    var curLang = isAr() ? 'ar' : 'en';
    if (!force && lastLang === curLang) return;
    lastLang = curLang;
    var ar = curLang === 'ar';

    panel.setAttribute('dir', ar ? 'rtl' : 'ltr');
    titleEl.textContent = ar ? (CFG.title_ar || 'مساعد معهد ELI الذكي') : (CFG.title_en || 'ELI Smart Assistant');
    subEl.textContent = ar ? (CFG.subtitle_ar || 'متصل الآن · إجابات فورية') : (CFG.subtitle_en || 'Online · Instant Answers');
    input.placeholder = ar ? (CFG.placeholder_ar || 'اسأل عن الدورات، المستوى، التسجيل...') : (CFG.placeholder_en || 'Ask about courses, levels, registration...');
    toggle.setAttribute('title', titleEl.textContent);

    var chips = Array.isArray(CFG.chips) ? CFG.chips : [];
    chipsEl.innerHTML = '';
    chipsEl.style.display = chips.length ? 'flex' : 'none';
    chips.forEach(function(item){
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'eli-chat-chip notranslate';
      b.setAttribute('translate', 'no');
      b.setAttribute('data-q', ar ? (item.q_ar || item.label_ar || item.q_en || '') : (item.q_en || item.label_en || item.q_ar || ''));
      b.textContent = ar ? (item.label_ar || item.label_en || '') : (item.label_en || item.label_ar || '');
      chipsEl.appendChild(b);
    });

    if (greeted && body.children.length === 1 && body.firstElementChild.classList.contains('eli-msg-bot')) {
      body.firstElementChild.firstElementChild.textContent = ar ? (CFG.welcome_ar || '') : (CFG.welcome_en || '');
    }
  }

  function ensureGreeting(){
    if (greeted) return;
    greeted = true;
    var ar = isAr();
    addMessage(ar ? (CFG.welcome_ar || '') : (CFG.welcome_en || ''), 'bot', []);
  }

  function sendQuestion(text){
    var q = String(text || '').trim();
    if (!q) return;
    ensureGreeting();
    var mySeq = ++reqSeq;
    addMessage(q, 'user');
    input.value = '';
    var ar = isAr() || /[\u0600-\u06FF]/.test(q);
    var typing = addMessage('', 'bot', null, true);

    var ctrl = (typeof AbortController !== 'undefined') ? new AbortController() : null;
    var timer = setTimeout(function(){ if (ctrl) try { ctrl.abort(); } catch(e) {} }, 9000);
    var url = '/api/eli-chat?q=' + encodeURIComponent(q) + '&lang=' + (ar ? 'ar' : 'en');
    fetch(url, { method: 'GET', cache: 'no-store', signal: ctrl ? ctrl.signal : undefined })
      .then(function(r){ return r.json(); })
      .then(function(data){
        clearTimeout(timer);
        if (typing && typing.parentNode) typing.remove();
        if (data && data.reply) addMessage(data.reply, 'bot', data.links || []);
      })
      .catch(function(){
        clearTimeout(timer);
        if (typing && typing.parentNode) typing.remove();
        if (mySeq === reqSeq) {
          addMessage(ar ? 'تعذر الاتصال مؤقتاً، يرجى المحاولة مجدداً.' : 'Connection interrupted. Please try again.', 'bot', [{ label: ar ? 'تواصل معنا' : 'Contact Us', url: '/contact' }]);
        }
      });
  }

  chipsEl.addEventListener('click', function(ev){
    var btn = ev.target && ev.target.closest ? ev.target.closest('.eli-chat-chip') : null;
    if (!btn) return;
    ev.preventDefault();
    ev.stopPropagation();
    sendQuestion(btn.getAttribute('data-q') || btn.textContent || '');
  });

  function openPanel(focusInput){
    panel.classList.add('eli-chat-open');
    syncLang(false);
    ensureGreeting();
    if (focusInput) setTimeout(function(){ input.focus(); }, 160);
  }

  toggle.addEventListener('click', function(){
    if (panel.classList.contains('eli-chat-open')) panel.classList.remove('eli-chat-open');
    else openPanel(true);
  });
  closeBtn.addEventListener('click', function(){ panel.classList.remove('eli-chat-open'); });
  form.addEventListener('submit', function(e){ e.preventDefault(); sendQuestion(input.value); });

  syncLang(true);
  var _obsTmr = null;
  new MutationObserver(function(){
    clearTimeout(_obsTmr);
    _obsTmr = setTimeout(function(){ syncLang(false); }, 80);
  }).observe(document.documentElement, { attributes: true, attributeFilter: ['lang', 'dir'] });

  // الفتح التلقائي الاختياري من إعدادات الأدمن (مرة واحدة في الجلسة)
  var autoSec = parseInt(CFG.auto_open_seconds || 0, 10);
  if (autoSec > 0) {
    try {
      if (sessionStorage.getItem('eli_chat_auto_opened') !== '1') {
        setTimeout(function(){
          if (!panel.classList.contains('eli-chat-open')) {
            sessionStorage.setItem('eli_chat_auto_opened', '1');
            openPanel(false);
          }
        }, autoSec * 1000);
      }
    } catch(e) {}
  }
})();
</script>
{% endif %}
<!-- ELI_CHATBOT_WIDGET_END -->


<!-- ELI_SMOOTH_FX_START -->
<div id="eliTopProgress" aria-hidden="true"></div>
<script>
/* ELI: Smooth Navigation Progress Bar & Scroll Reveal Animations */
(function(){
  if (window.__ELI_SMOOTH_FX_V1) return;
  window.__ELI_SMOOTH_FX_V1 = true;

  var bar = document.getElementById('eliTopProgress');
  var progTimer = null;

  function startBar(){
    if (!bar) return;
    clearTimeout(progTimer);
    bar.classList.add('eli-prog-on');
    bar.style.width = '28%';
    progTimer = setTimeout(function(){ bar.style.width = '74%'; }, 160);
  }
  function finishBar(){
    if (!bar) return;
    clearTimeout(progTimer);
    bar.style.width = '0%';
    bar.classList.remove('eli-prog-on');
  }

  document.addEventListener('click', function(ev){
    var a = ev.target && ev.target.closest ? ev.target.closest('a[href]') : null;
    if (!a || ev.defaultPrevented || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    var href = a.getAttribute('href') || '';
    if (!href || href.charAt(0) === '#' || href.indexOf('javascript:') === 0 || href.indexOf('mailto:') === 0 || href.indexOf('tel:') === 0) return;
    if (a.target === '_blank' || a.hasAttribute('download')) return;
    try {
      var u = new URL(href, window.location.origin);
      if (u.origin === window.location.origin && (u.pathname !== window.location.pathname || u.search !== window.location.search)) {
        startBar();
      }
    } catch(e) {}
  }, true);

  window.addEventListener('pageshow', finishBar);

  // أنيميشن ظهور ناعم لأقسام الموقع العام أثناء التمرير (تُستثنى لوحة الأدمن لتبقى فورية)
  var p = (window.location.pathname || '/').toLowerCase();
  if (p.indexOf('/admin') === 0 || p.indexOf('/superadmin') === 0) return;
  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (typeof IntersectionObserver === 'undefined') return;

  function initScrollReveal(){
    var targets = Array.prototype.slice.call(document.querySelectorAll(
      '.eli-home-section, main > section, .eli-fac-stage, .eli-pt-card, .course-card, .review-card'
    ));
    var pending = [];
    var vh = window.innerHeight || 800;

    targets.forEach(function(el){
      if (el.closest('header, nav, footer, .hero, .eli-hero, #eliChatWidget, #eliPromoBubble')) return;
      var rect = el.getBoundingClientRect();
      if (rect.top > vh * 0.92 && rect.height > 30) {
        el.classList.add('eli-reveal-pending');
        pending.push(el);
      }
    });

    if (!pending.length) return;

    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(entry){
        if (entry.isIntersecting) {
          entry.target.classList.remove('eli-reveal-pending');
          entry.target.classList.add('eli-reveal-visible');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.06, rootMargin: '0px 0px -30px 0px' });

    pending.forEach(function(el){ io.observe(el); });

    // ضمان أمان حتى لا يبقى أي قسم مخفياً أبداً
    setTimeout(function(){
      pending.forEach(function(el){
        var r = el.getBoundingClientRect();
        if (r.top < (window.innerHeight || 800) * 1.15) {
          el.classList.remove('eli-reveal-pending');
          el.classList.add('eli-reveal-visible');
        }
      });
    }, 1500);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initScrollReveal);
  else initScrollReveal();
})();
</script>
<!-- ELI_SMOOTH_FX_END -->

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
      radial-gradient(circle at 15% 20%, rgba(250, 204, 21, 0.22) 0%, transparent 38%),
      radial-gradient(circle at 85% 78%, rgba(168, 85, 247, 0.34) 0%, transparent 44%),
      radial-gradient(circle at 50% 0%, rgba(124, 58, 237, 0.42) 0%, transparent 55%),
      linear-gradient(145deg, #24084a 0%, #3b0764 46%, #1e073b 100%) !important;
  }
  html[data-theme="dark"] body.eli-luxury-auth,
  html.dark body.eli-luxury-auth {
    background:
      radial-gradient(circle at 16% 18%, rgba(250, 204, 21, 0.16) 0%, transparent 40%),
      radial-gradient(circle at 84% 82%, rgba(124, 58, 237, 0.34) 0%, transparent 44%),
      linear-gradient(150deg, #0d041c 0%, #1d093d 50%, #110524 100%) !important;
  }
  body.eli-luxury-auth::before {
    content: "";
    position: fixed;
    inset: 0;
    background-image: radial-gradient(rgba(250, 204, 21, 0.11) 1px, transparent 1px);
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

<!-- ELI_ADMIN_CB_NAV_START -->
<script>
(function(){
  var p = (window.location.pathname || '').toLowerCase();
  if (p.indexOf('/admin') !== 0 || p.indexOf('/admin/chatbot') === 0) return;
  function addBtn(){
    if (document.querySelector('a[href="/admin/chatbot"]')) return;
    var ref = document.querySelector('a[href="/admin/site-content"]');
    if (ref && ref.parentNode) {
      var a = ref.cloneNode(false);
      a.href = '/admin/chatbot';
      a.textContent = 'Chatbot Manager';
      ref.insertAdjacentElement('afterend', a);
      return;
    }
    var fb = document.createElement('a');
    fb.href = '/admin/chatbot';
    fb.textContent = 'Chatbot Manager';
    fb.style.cssText = 'position:fixed;bottom:18px;right:18px;z-index:99999;'
      + 'padding:10px 16px;border-radius:12px;background:#4c1d95;color:#facc15;'
      + 'border:2px solid #facc15;font-weight:800;font-size:13px;'
      + 'text-decoration:none;box-shadow:0 8px 22px rgba(46,16,101,0.35);';
    document.body.appendChild(fb);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', addBtn);
  else addBtn();
})();
</script>
<!-- ELI_ADMIN_CB_NAV_END -->

<!-- ELI_PT_UX_V2_START -->
<style id="eliPtUxV2CSS">
  /* إخفاء أي شارات متبقية داخل هيرو صفحة الاختبار وتقليل ارتفاعه لتظهر البطاقات الأصلية فوراً */
  body.eli-pt-clean .eli-pt-hero-pills-hide {
    display: none !important;
  }
  body.eli-pt-clean .eli-pt-clean-hero {
    min-height: 0 !important;
    padding-top: 26px !important;
    padding-bottom: 26px !important;
    margin-bottom: 14px !important;
  }

  /* الإبقاء على تصميم 4 Simple Steps النظيف فقط (بدون المساس ببطاقات الفئات الأصلية) */
  .eli-test-steps-section {
    position: relative !important;
    margin: 42px auto 28px !important;
    padding: 36px 26px !important;
    border-radius: 28px !important;
    background: linear-gradient(155deg, rgba(255,255,255,0.94) 0%, rgba(247,242,255,0.92) 100%) !important;
    border: 1.5px solid rgba(109, 40, 217, 0.14) !important;
    box-shadow: 0 18px 46px rgba(46, 16, 101, 0.08) !important;
  }
  html[data-theme="dark"] .eli-test-steps-section,
  html.dark .eli-test-steps-section {
    background: linear-gradient(155deg, rgba(28,11,56,0.92) 0%, rgba(19,7,39,0.94) 100%) !important;
    border-color: rgba(250, 204, 21, 0.22) !important;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45) !important;
  }
  .eli-test-steps-section .eli-section-heading {
    text-align: center !important;
    margin-bottom: 28px !important;
  }
  .eli-test-steps-section .eli-section-heading h2 {
    font-size: clamp(1.45rem, 2.5vw, 2rem) !important;
    font-weight: 900 !important;
    letter-spacing: -0.02em !important;
    color: #2e1065 !important;
    margin: 10px 0 6px !important;
  }
  html[data-theme="dark"] .eli-test-steps-section .eli-section-heading h2,
  html.dark .eli-test-steps-section .eli-section-heading h2 { color: #ffffff !important; }
  .eli-test-steps-section .eli-section-heading p {
    max-width: 520px !important;
    margin: 0 auto !important;
    font-size: 13.5px !important;
    color: #64537c !important;
  }
  html[data-theme="dark"] .eli-test-steps-section .eli-section-heading p,
  html.dark .eli-test-steps-section .eli-section-heading p { color: rgba(241, 236, 255, 0.78) !important; }
  .eli-test-steps-grid {
    position: relative !important;
    display: grid !important;
    grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
    gap: 18px !important;
  }
  @media (min-width: 961px) {
    .eli-test-steps-grid::before {
      content: "";
      position: absolute;
      top: 42px;
      left: 10%;
      right: 10%;
      height: 2px;
      background: linear-gradient(90deg, rgba(109,40,217,0.25), rgba(250,204,21,0.85), rgba(109,40,217,0.25));
      z-index: 0;
      pointer-events: none;
    }
  }
  @media (max-width: 960px) {
    .eli-test-steps-grid { grid-template-columns: repeat(2, minmax(0, 1fr)) !important; }
  }
  @media (max-width: 560px) {
    .eli-test-steps-grid { grid-template-columns: 1fr !important; }
  }
  .eli-test-step-card {
    position: relative !important;
    z-index: 1 !important;
    background: #ffffff !important;
    border: 1.5px solid rgba(109, 40, 217, 0.13) !important;
    border-radius: 20px !important;
    padding: 22px 18px 20px !important;
    text-align: center !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    box-shadow: 0 8px 22px rgba(46, 16, 101, 0.05) !important;
    transition: transform 0.24s ease, border-color 0.24s ease, box-shadow 0.24s ease !important;
  }
  .eli-test-step-card:hover {
    transform: translateY(-5px) !important;
    border-color: rgba(250, 204, 21, 0.9) !important;
    box-shadow: 0 16px 34px rgba(46, 16, 101, 0.12) !important;
  }
  html[data-theme="dark"] .eli-test-step-card,
  html.dark .eli-test-step-card {
    background: rgba(39, 17, 77, 0.92) !important;
    border-color: rgba(250, 204, 21, 0.20) !important;
  }
  .eli-test-step-card .step-num {
    position: absolute !important;
    top: 12px !important;
    inset-inline-end: 14px !important;
    font-size: 11px !important;
    font-weight: 900 !important;
    padding: 3px 9px !important;
    border-radius: 999px !important;
    background: rgba(109, 40, 217, 0.09) !important;
    color: #5b21b6 !important;
  }
  html[data-theme="dark"] .eli-test-step-card .step-num,
  html.dark .eli-test-step-card .step-num {
    background: rgba(250, 204, 21, 0.14) !important;
    color: #facc15 !important;
  }
  .eli-test-step-card .step-icon {
    width: 48px !important;
    height: 48px !important;
    border-radius: 15px !important;
    background: linear-gradient(145deg, #3b0764 0%, #6d28d9 100%) !important;
    border: 2px solid #facc15 !important;
    color: #facc15 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    margin: 0 auto 14px !important;
    box-shadow: 0 10px 22px rgba(59, 7, 100, 0.24) !important;
  }
  .eli-test-step-card .step-icon svg {
    width: 22px !important;
    height: 22px !important;
    stroke: #facc15 !important;
    fill: none !important;
  }
  .eli-test-step-card h3 {
    font-size: 15px !important;
    font-weight: 900 !important;
    color: #2e1065 !important;
    margin: 0 0 6px !important;
  }
  html[data-theme="dark"] .eli-test-step-card h3,
  html.dark .eli-test-step-card h3 { color: #ffffff !important; }
  .eli-test-step-card p {
    margin: 0 !important;
    font-size: 12.5px !important;
    line-height: 1.5 !important;
    color: #6b5b82 !important;
    display: -webkit-box !important;
    -webkit-line-clamp: 2 !important;
    -webkit-box-orient: vertical !important;
    overflow: hidden !important;
  }
  html[data-theme="dark"] .eli-test-step-card p,
  html.dark .eli-test-step-card p { color: rgba(241, 236, 255, 0.78) !important; }

  /* === ELI Placement Test Smooth Animations === */
  @keyframes eliPtHeroIn {
    from { opacity: 0; transform: translateY(-10px) scale(0.99); }
    to { opacity: 1; transform: translateY(0) scale(1); }
  }
  @keyframes eliPtCardRise {
    from { opacity: 0; transform: translateY(22px); }
    to { opacity: 1; transform: translateY(0); }
  }
100% { transform: translateX(260%) skewX(-20deg); }
  }

  body.eli-pt-clean .eli-pt-clean-hero {
    animation: eliPtHeroIn 0.6s cubic-bezier(0.22, 1, 0.36, 1) both;
  }
  body.eli-pt-clean .eli-pt-clean-hero .eli-eyebrow,
  body.eli-pt-clean .eli-pt-clean-hero .kicker {
    position: relative;
    overflow: hidden;
  }
/* حركة دخول متتالية + Hover ناعم لبطاقات الصور الأصلية */
  body.eli-pt-clean .eli-pt-anim-card {
    animation: eliPtCardRise 0.58s cubic-bezier(0.22, 1, 0.36, 1) both;
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1),
                box-shadow 0.28s ease !important;
  }
  body.eli-pt-clean .eli-pt-anim-card:nth-child(1) { animation-delay: 0.08s; }
  body.eli-pt-clean .eli-pt-anim-card:nth-child(2) { animation-delay: 0.20s; }
  body.eli-pt-clean .eli-pt-anim-card:nth-child(3) { animation-delay: 0.32s; }
  body.eli-pt-clean .eli-pt-anim-card:hover {
    transform: translateY(-6px) !important;
    box-shadow: 0 20px 42px rgba(46, 16, 101, 0.14) !important;
  }
  body.eli-pt-clean .eli-pt-anim-card img {
    transition: transform 0.45s cubic-bezier(0.22, 1, 0.36, 1) !important;
  }
  body.eli-pt-clean .eli-pt-anim-card:hover img {
    transform: scale(1.04) !important;
  }

  /* ظهور متدرّج للخطوات الأربع عند التمرير */
  body.eli-pt-clean .eli-test-step-card.eli-step-wait {
    opacity: 0;
    transform: translateY(20px);
  }
  body.eli-pt-clean .eli-test-step-card.eli-step-in {
    opacity: 1;
    transform: translateY(0);
    transition: opacity 0.5s cubic-bezier(0.22, 1, 0.36, 1),
                transform 0.5s cubic-bezier(0.22, 1, 0.36, 1),
                border-color 0.24s ease,
                box-shadow 0.24s ease !important;
  }

  @media (prefers-reduced-motion: reduce) {
    body.eli-pt-clean .eli-pt-clean-hero,
    body.eli-pt-clean .eli-pt-anim-card,
    body.eli-pt-clean .eli-test-step-card {
      animation: none !important;
      transition: none !important;
      opacity: 1 !important;
      transform: none !important;
    }
  }

</style>
<script>
(function(){
  var p = (window.location.pathname || '/').toLowerCase().replace(/\/+$/, '') || '/';
  if (p !== '/placement-test' && p !== '/test') return;

  function cleanHero() {
    document.body.classList.add('eli-pt-clean');
    var h1 = document.querySelector('main h1, .hero h1, section h1');
    if (!h1) return;
    var hero = h1.closest('section, .hero, .eli-hero, header, div');
    if (!hero || hero === document.body) return;
    hero.classList.add('eli-pt-clean-hero');

    var hideRe = /(interactive speaking|instant level|reading|grammar|vocabulary|audio|listening|تحدث تفاعلي|نتيجة فورية)/i;
    hero.querySelectorAll('span, div, li, p').forEach(function(el) {
      if (el === h1 || el.contains(h1)) return;
      if (el.tagName === 'P') return;
      var txt = (el.textContent || '').trim();
      if (txt && txt.length < 90 && hideRe.test(txt)) {
        el.classList.add('eli-pt-hero-pills-hide');
      }
    });
  }


  function initPtAnimations() {
    // 1) تطبيق حركة الدخول المتتالي والـ Hover على البطاقات الثلاث الأصلية
    var els = Array.prototype.slice.call(
      document.querySelectorAll('main article, main .card, main label, section article, section .card, form label')
    );
    var groups = new Map();
    els.forEach(function(el) {
      if (el.closest('header, nav, footer, .eli-test-steps-section')) return;
      var txt = (el.textContent || '').toLowerCase();
      if (!/(kids|teens|adults|أطفال|مراهق|كبار)/.test(txt)) return;
      var par = el.parentElement;
      if (!par) return;
      if (!groups.has(par)) groups.set(par, []);
      groups.get(par).push(el);
    });
    groups.forEach(function(arr) {
      if (arr.length === 3) {
        arr.forEach(function(card) { card.classList.add('eli-pt-anim-card'); });
      }
    });

    // 2) ظهور متدرّج للخطوات الأربع عند التمرير
    var steps = Array.prototype.slice.call(document.querySelectorAll('.eli-test-step-card'));
    if (!steps.length || typeof IntersectionObserver === 'undefined') return;
    steps.forEach(function(st) { st.classList.add('eli-step-wait'); });

    var io = new IntersectionObserver(function(entries) {
      entries.forEach(function(en) {
        if (!en.isIntersecting) return;
        var idx = steps.indexOf(en.target);
        setTimeout(function() {
          en.target.classList.remove('eli-step-wait');
          en.target.classList.add('eli-step-in');
        }, Math.max(0, idx) * 90);
        io.unobserve(en.target);
      });
    }, { threshold: 0.15 });
    steps.forEach(function(st) { io.observe(st); });
  }

  function startPt(){ cleanHero(); initPtAnimations(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', startPt);
  else startPt();
})();
</script>
<!-- ELI_PT_UX_V2_END -->

<!-- ELI_UNIFORM_DARK_BTN_START -->
<style id="eliUniformDarkBtnCSS">
  /* === 1) توحيد حجم زر Dark وحركة شقلبة الهلال في كل الصفحات === */
  @keyframes eliMoonFlipClick {
    0% { transform: rotate(0deg) scale(1); }
    50% { transform: rotate(200deg) scale(1.22); }
    100% { transform: rotate(360deg) scale(1); }
  }

  button.eli-uniform-dark-btn,
  a.eli-uniform-dark-btn {
    position: fixed !important;
    right: 22px !important;
    bottom: 22px !important;
    left: auto !important;
    top: auto !important;
    width: auto !important;
    min-width: 86px !important;
    max-width: 132px !important;
    height: 38px !important;
    min-height: 38px !important;
    max-height: 38px !important;
    padding: 0 14px !important;
    margin: 0 !important;
    border-radius: 999px !important;
    border: 1.5px solid rgba(109, 40, 217, 0.28) !important;
    background: rgba(255, 255, 255, 0.95) !important;
    color: #2e1065 !important;
    font-size: 13px !important;
    font-weight: 800 !important;
    letter-spacing: 0.2px !important;
    line-height: 1 !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 7px !important;
    box-shadow: 0 8px 20px rgba(46, 16, 101, 0.16) !important;
    backdrop-filter: blur(10px) !important;
    cursor: pointer !important;
    z-index: 9994 !important;
    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1),
                box-shadow 0.24s ease,
                border-color 0.24s ease,
                background 0.24s ease !important;
  }
  button.eli-uniform-dark-btn:hover,
  a.eli-uniform-dark-btn:hover {
    transform: translateY(-2px) scale(1.03) !important;
    border-color: #facc15 !important;
    box-shadow: 0 12px 26px rgba(76, 29, 149, 0.26), 0 0 0 3px rgba(250, 204, 21, 0.20) !important;
  }
  button.eli-uniform-dark-btn:active,
  a.eli-uniform-dark-btn:active {
    transform: scale(0.96) !important;
  }
  /* حركة شقلبة الهلال عند التمرير والنقر */
  button.eli-uniform-dark-btn svg,
  a.eli-uniform-dark-btn svg,
  button.eli-uniform-dark-btn .eli-moon-glyph,
  a.eli-uniform-dark-btn .eli-moon-glyph {
    width: 16px !important;
    height: 16px !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    flex-shrink: 0 !important;
    transform-origin: center center !important;
    transition: transform 0.55s cubic-bezier(0.34, 1.56, 0.64, 1) !important;
  }
  button.eli-uniform-dark-btn:hover svg,
  a.eli-uniform-dark-btn:hover svg,
  button.eli-uniform-dark-btn:hover .eli-moon-glyph,
  a.eli-uniform-dark-btn:hover .eli-moon-glyph {
    transform: rotate(360deg) scale(1.14) !important;
  }
  button.eli-uniform-dark-btn.eli-moon-flipping svg,
  a.eli-uniform-dark-btn.eli-moon-flipping svg,
  button.eli-uniform-dark-btn.eli-moon-flipping .eli-moon-glyph,
  a.eli-uniform-dark-btn.eli-moon-flipping .eli-moon-glyph {
    animation: eliMoonFlipClick 0.55s cubic-bezier(0.34, 1.56, 0.64, 1) !important;
  }
  html[data-theme="dark"] button.eli-uniform-dark-btn,
  html.dark button.eli-uniform-dark-btn,
  html[data-theme="dark"] a.eli-uniform-dark-btn,
  html.dark a.eli-uniform-dark-btn {
    background: linear-gradient(135deg, #2e1065 0%, #4c1d95 100%) !important;
    color: #facc15 !important;
    border-color: rgba(250, 204, 21, 0.55) !important;
    box-shadow: 0 10px 24px rgba(0, 0, 0, 0.45) !important;
  }
  @media (max-width: 640px) {
    button.eli-uniform-dark-btn,
    a.eli-uniform-dark-btn {
      right: 14px !important;
      bottom: 18px !important;
      height: 36px !important;
      min-height: 36px !important;
      max-height: 36px !important;
      padding: 0 12px !important;
      font-size: 12.5px !important;
    }
  }

  /* === 2) هيرو عصري وفخم موحّد لكل الصفحات + ارتفاع أكبر لـ Events و Contact Us === */
  @keyframes eliHeroContentIn {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
  }

  body.eli-unified-inner-hero {
    overflow-x: clip !important;
  }
  body.eli-unified-inner-hero :is(section.hero, .hero, .page-intro, .eli-hero, .tinfo-hero, .eli-pt-clean-hero, .events-hero, .contact-hero) {
    position: relative !important;
    width: 100vw !important;
    max-width: 100vw !important;
    min-height: 170px !important;
    max-height: none !important;
    margin-top: 0 !important;
    margin-bottom: 18px !important;
    margin-left: calc(50% - 50vw) !important;
    margin-right: calc(50% - 50vw) !important;
    padding: 24px 24px 28px !important;
    border-radius: 0 !important;
    border-left: none !important;
    border-right: none !important;
    border-bottom: 1.5px solid rgba(250, 204, 21, 0.42) !important;
    box-shadow: 0 12px 32px rgba(24, 8, 49, 0.14) !important;
    box-sizing: border-box !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 10px !important;
    text-align: center !important;
  }

  /* ارتفاع أكبر ومساحة تنفس مريحة لصفحتي Events و Contact Us فقط */
  body.eli-unified-inner-hero.eli-tall-hero :is(section.hero, .hero, .page-intro, .eli-hero, .events-hero, .contact-hero) {
    min-height: 255px !important;
    padding: 38px 24px 44px !important;
    gap: 14px !important;
  }

  /* منع أي أشعة أو لمعات دخيلة */
  body.eli-unified-inner-hero :is(section.hero, .hero, .page-intro, .eli-hero, .tinfo-hero, .eli-pt-clean-hero, .events-hero, .contact-hero)::before,
  body.eli-unified-inner-hero :is(section.hero, .hero, .page-intro, .eli-hero, .tinfo-hero, .eli-pt-clean-hero, .events-hero, .contact-hero)::after {
    display: none !important;
    content: none !important;
  }

  /* حركة دخول ناعمة لمحتوى الهيرو */
  body.eli-unified-inner-hero :is(section.hero, .hero, .page-intro, .eli-hero, .tinfo-hero, .eli-pt-clean-hero, .events-hero, .contact-hero) > * {
    animation: eliHeroContentIn 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
  }

  /* الشارة الصفراء الزجاجية العصرية */
  body.eli-unified-inner-hero :is(section.hero, .hero, .page-intro, .eli-hero, .tinfo-hero, .eli-pt-clean-hero, .events-hero, .contact-hero) :is(.kicker, .eli-eyebrow, .hero-eyebrow, .hero-badge, .eyebrow, .badge) {
    margin: 0 auto !important;
    align-self: center !important;
    text-align: center !important;
    padding: 6px 16px !important;
    border-radius: 999px !important;
    background: rgba(250, 204, 21, 0.13) !important;
    border: 1px solid rgba(250, 204, 21, 0.55) !important;
    backdrop-filter: blur(10px) !important;
    -webkit-backdrop-filter: blur(10px) !important;
    color: #ffde00 !important;
    font-size: 11px !important;
    font-weight: 900 !important;
    line-height: 1.2 !important;
    text-transform: uppercase !important;
    letter-spacing: 1.3px !important;
    box-shadow: 0 4px 16px rgba(15, 5, 34, 0.18) !important;
  }
  body.eli-unified-inner-hero :is(section.hero, .hero, .page-intro, .eli-hero, .tinfo-hero, .eli-pt-clean-hero, .events-hero, .contact-hero) :is(.kicker, .eli-eyebrow)::after {
    display: none !important;
    animation: none !important;
  }

  /* العنوان الرئيسي بتباين واضح وفخم */
  body.eli-unified-inner-hero :is(section.hero, .hero, .page-intro, .eli-hero, .tinfo-hero, .eli-pt-clean-hero, .events-hero, .contact-hero) h1 {
    font-size: clamp(1.7rem, 2.9vw, 2.4rem) !important;
    line-height: 1.18 !important;
    letter-spacing: -0.02em !important;
    margin: 0 auto !important;
    text-align: center !important;
    text-shadow: 0 4px 18px rgba(18, 5, 38, 0.42) !important;
  }

  /* النص التوضيحي أسفل العنوان */
  body.eli-unified-inner-hero :is(section.hero, .hero, .page-intro, .eli-hero, .tinfo-hero, .eli-pt-clean-hero, .events-hero, .contact-hero) p {
    font-size: clamp(0.93rem, 1.25vw, 1.04rem) !important;
    line-height: 1.62 !important;
    margin: 0 auto !important;
    max-width: 680px !important;
    text-align: center !important;
    text-shadow: 0 2px 10px rgba(18, 5, 38, 0.35) !important;
  }

  /* الشارات والأزرار أسفل النص (Events / Contact Us) بتأثير زجاجي أنيق بدون تداخل */
  body.eli-unified-inner-hero :is(section.hero, .hero, .page-intro, .eli-hero, .events-hero, .contact-hero) p + :is(div, ul) {
    margin-top: 10px !important;
    display: flex !important;
    flex-wrap: wrap !important;
    justify-content: center !important;
    gap: 10px !important;
  }
  body.eli-unified-inner-hero.eli-tall-hero :is(section.hero, .hero, .page-intro, .eli-hero, .events-hero, .contact-hero) p + :is(div, ul) > * {
    backdrop-filter: blur(12px) !important;
    -webkit-backdrop-filter: blur(12px) !important;
    border-color: rgba(255, 255, 255, 0.28) !important;
    transition: transform 0.22s ease, border-color 0.22s ease, background 0.22s ease !important;
  }
  body.eli-unified-inner-hero.eli-tall-hero :is(section.hero, .hero, .page-intro, .eli-hero, .events-hero, .contact-hero) p + :is(div, ul) > *:hover {
    transform: translateY(-2px) !important;
    border-color: rgba(250, 204, 21, 0.7) !important;
  }

  /* مسافة نظيفة للقسم الذي يلي الهيرو */
  body.eli-unified-inner-hero :is(section.hero, .hero, .page-intro, .eli-hero, .tinfo-hero, .eli-pt-clean-hero, .events-hero, .contact-hero) + * {
    margin-top: 0 !important;
    padding-top: 10px !important;
  }

  @media (max-width: 640px) {
    body.eli-unified-inner-hero :is(section.hero, .hero, .page-intro, .eli-hero, .tinfo-hero, .eli-pt-clean-hero, .events-hero, .contact-hero) {
      min-height: 150px !important;
      padding: 20px 16px 24px !important;
    }
    body.eli-unified-inner-hero.eli-tall-hero :is(section.hero, .hero, .page-intro, .eli-hero, .events-hero, .contact-hero) {
      min-height: 220px !important;
      padding: 28px 16px 32px !important;
    }
  }

  /* === 3) لمسة فخامة إضافية لصفحة الاختبار وبطاقات الصور الأصلية === */
  body.eli-pt-clean .eli-pt-anim-card {
    border-radius: 22px !important;
    border: 1.5px solid rgba(109, 40, 217, 0.14) !important;
    box-shadow: 0 10px 28px rgba(46, 16, 101, 0.07) !important;
    overflow: hidden !important;
    background: #ffffff !important;
    transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1),
                box-shadow 0.3s ease,
                border-color 0.3s ease !important;
  }
  body.eli-pt-clean .eli-pt-anim-card:hover {
    border-color: rgba(250, 204, 21, 0.9) !important;
    box-shadow: 0 22px 48px rgba(46, 16, 101, 0.15), 0 0 0 3px rgba(250, 204, 21, 0.18) !important;
  }
  body.eli-pt-clean .eli-pt-anim-card:has(input:checked),
  body.eli-pt-clean .eli-pt-anim-card.selected,
  body.eli-pt-clean .eli-pt-anim-card.active {
    border-color: #facc15 !important;
    box-shadow: 0 20px 44px rgba(76, 29, 149, 0.22), 0 0 0 3px rgba(250, 204, 21, 0.42) !important;
  }
  html[data-theme="dark"] body.eli-pt-clean .eli-pt-anim-card,
  html.dark body.eli-pt-clean .eli-pt-anim-card {
    background: rgba(34, 14, 68, 0.92) !important;
    border-color: rgba(250, 204, 21, 0.22) !important;
  }
  body.eli-pt-clean .eli-pt-anim-card img {
    border-radius: 14px !important;
  }
  /* زر بدء الاختبار الرئيسي بلمسة ملكية */
  body.eli-pt-clean button[type="submit"],
  body.eli-pt-clean .eli-pt-start-btn {
    border-radius: 16px !important;
    min-height: 50px !important;
    padding: 12px 30px !important;
    font-weight: 900 !important;
    letter-spacing: 0.2px !important;
    border: 1.5px solid rgba(250, 204, 21, 0.6) !important;
    background: linear-gradient(135deg, #3b0764 0%, #5b21b6 55%, #7c3aed 100%) !important;
    color: #facc15 !important;
    box-shadow: 0 12px 28px rgba(59, 7, 100, 0.28) !important;
    transition: transform 0.22s ease, box-shadow 0.22s ease, filter 0.22s ease !important;
  }
  body.eli-pt-clean button[type="submit"]:hover,
  body.eli-pt-clean .eli-pt-start-btn:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 16px 34px rgba(59, 7, 100, 0.40), 0 0 0 3px rgba(250, 204, 21, 0.22) !important;
    filter: brightness(1.06);
  }
</style>
<script>
(function(){
  if (window.__ELI_UNIFORM_DARK_V2) return;
  window.__ELI_UNIFORM_DARK_V2 = true;

  var p = (window.location.pathname || '/').toLowerCase().replace(/\/+$/, '') || '/';
  var isHome = (p === '/' || p === '/home');
  var isEvents = (p === '/events' || p.indexOf('/events/') === 0);
  var isContact = (p === '/contact' || p === '/contact-us' || p.indexOf('/contact/') === 0);
  var isAdmin = (p.indexOf('/admin') === 0 || p.indexOf('/superadmin') === 0);

  if (!isHome && !isAdmin) {
    document.body.classList.add('eli-unified-inner-hero');
    if (isEvents) {
      document.body.classList.add('eli-tall-hero');
    }
  }

  function wrapMoonIfText(el) {
    if (el.querySelector('svg, .eli-moon-glyph')) return;
    var html = el.innerHTML;
    if (/[☾☽🌙☀☀️]/.test(html)) {
      el.innerHTML = html.replace(/([☾☽🌙☀☀️])/, '<span class="eli-moon-glyph">$1</span>');
    }
  }

  function lockDarkBtn() {
    var btns = Array.prototype.slice.call(document.querySelectorAll('button, a'));
    btns.forEach(function(el) {
      if (el.id === 'eliChatToggle' || el.closest('#eliChatWidget, #eliPromoBubble')) return;
      var txt = (el.textContent || '').trim().toLowerCase();
      var idCls = ((el.id || '') + ' ' + (el.className || '')).toLowerCase();
      var isThemeId = /theme|darkmode|dark-toggle|mode-toggle/.test(idCls);
      var isThemeTxt = /^[☾☽🌙☀☀️\s]*(dark|light|داكن|فاتح|ليلي|نهاري)$/.test(txt);
      if (!isThemeId && !isThemeTxt) return;

      var st = window.getComputedStyle(el);
      if (st.position === 'fixed' || isThemeId) {
        el.classList.add('eli-uniform-dark-btn');
        wrapMoonIfText(el);
        if (!el.__eliFlipWired) {
          el.__eliFlipWired = true;
          el.addEventListener('click', function() {
            el.classList.remove('eli-moon-flipping');
            void el.offsetWidth;
            el.classList.add('eli-moon-flipping');
            setTimeout(function(){ el.classList.remove('eli-moon-flipping'); }, 600);
          });
        }
      }
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', lockDarkBtn);
  else lockDarkBtn();
  setTimeout(lockDarkBtn, 300);
})();
</script>
<!-- ELI_UNIFORM_DARK_BTN_END -->
</body>
</html>


"""


HOME = r"""
<style>
/* ELI homepage polish: retain the original brand, imagery and content. */
.hero-home{
  background-image:linear-gradient(110deg,rgba(40,16,79,.70) 0%,rgba(77,42,135,.43) 58%,rgba(77,42,135,.24) 100%),url("{{ url_for('static', filename='big-ben.jpg') }}");
  background-position:center center;
  background-size:cover;
  background-repeat:no-repeat;
  overflow:hidden;
}
.hero-home .hero-copy{animation:eliHeroCopyIn .8s cubic-bezier(.2,.7,.2,1) both;}
.hero-home .hero-visual{animation:eliHeroImageIn 1s cubic-bezier(.2,.7,.2,1) .12s both;}
.hero-home .hero-visual img{width:100%;height:clamp(360px,38vw,620px);object-fit:cover;object-position:center;}
.eli-home-category,.eli-course-slide,.campaign-countdown-card,.take-test-section #take-test{transition:transform .28s ease,box-shadow .28s ease;}
.eli-home-category:hover,.eli-course-slide:hover,.take-test-section #take-test:hover{transform:translateY(-5px);box-shadow:0 18px 38px rgba(43,20,65,.16);}
.eli-home-category .eli-home-cta,.btn,.eli-carousel-arrow{transition:transform .22s ease,box-shadow .22s ease,filter .22s ease;}
.eli-home-category:hover .eli-home-cta,.btn:hover{transform:translateY(-2px);filter:brightness(1.04);}
.eli-reveal{opacity:1;transform:none;}
.eli-reveal.eli-visible{opacity:1;transform:translateY(0);}
@keyframes eliHeroCopyIn{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:translateY(0)}}
@keyframes eliHeroImageIn{from{opacity:0;transform:translateX(22px) scale(.985)}to{opacity:1;transform:translateX(0) scale(1)}}
@media(max-width:650px){.hero-home{background-position:center;background-size:cover;}.hero-home .hero-visual img{width:100%;height:auto;max-height:360px;object-fit:cover;}}
@media(prefers-reduced-motion:reduce){.hero-home .hero-copy,.hero-home .hero-visual{animation:none}.eli-reveal,.eli-home-category,.eli-course-slide,.campaign-countdown-card,.take-test-section #take-test,.btn,.eli-carousel-arrow{transition:none;transform:none}.eli-reveal{opacity:1}}
</style>
{% if student_logged_in %}
<div class="eli-notice-stack" id="eli-home-welcome-wrap">
  <div class="eli-united-notice {% if student_welcome_new %}is-register{% else %}is-welcome{% endif %}" id="eli-returning-student" role="status" aria-live="polite">
    <div class="eli-notice-icon" aria-hidden="true" style="background:#ffffff !important;padding:3px;border:1.5px solid #e5d8f4;box-shadow:0 4px 12px rgba(40,16,79,0.14)"><img src="{{ url_for('static', filename='eli-logo.png') }}" alt="ELI" style="width:100%;height:100%;object-fit:contain;border-radius:7px;display:block"></div>
    <div class="eli-notice-body">
      <span class="eli-notice-tag">{% if student_welcome_new %}NEW STUDENT{% else %}SIGNED IN{% endif %}</span>
      <strong>{% if student_welcome_new %}Welcome to the ELI Family, {{ student_name.split()[0] }}!{% else %}Welcome back, {{ student_name.split()[0] }}!{% endif %}</strong>
      <p>{% if student_welcome_new %}Your new student account is ready — start exploring your English courses today!{% else %}You are signed in — continue your English learning journey with ELI.{% endif %}</p>
    </div>
    <div class="eli-notice-actions">
      <a class="eli-notice-btn" href="{{ url_for('student_account') }}">My Dashboard →</a>
      <button type="button" class="eli-notice-close" aria-label="Dismiss message" onclick="window.eliDismissNotice(document.getElementById('eli-returning-student'))">×</button>
    </div>
    <span class="eli-notice-timer" aria-hidden="true"></span>
  </div>
</div>
<script>
(() => {
  const wrap = document.getElementById('eli-home-welcome-wrap');
  const welcome = document.getElementById('eli-returning-student');
  if (!wrap || !welcome) return;
  if (document.getElementById('eli-notice-stack')) {
    wrap.remove();
    return;
  }
  const welcomeType = {{ 'new' if student_welcome_new else 'returning'|tojson }};
  const welcomeKey = 'eli-home-welcome-shown:' + welcomeType + ':' + {{ student_name|tojson }};
  try {
    if (sessionStorage.getItem(welcomeKey) === '1') {
      wrap.remove();
      return;
    }
    sessionStorage.setItem(welcomeKey, '1');
  } catch (error) {}
  window.setTimeout(() => {
    if (window.eliDismissNotice) window.eliDismissNotice(welcome);
  }, 12000);
})();
</script>
{% endif %}
<section class="hero hero-home">
  <div class="hero-copy">
    <div class="kicker">{{ site_pages_cfg.hero_kicker if site_pages_cfg is defined else 'Your English Journey Starts Here' }}</div>
    <h1>{{ site_pages_cfg.hero_title if site_pages_cfg is defined else 'Welcome to ELI Institute.' }}</h1>
    <p>{{ site_pages_cfg.hero_subtitle if site_pages_cfg is defined else 'Build your confidence, improve your communication, and find the English course that fits your goals.' }}</p>
    <div class="actions"><a class="btn btn-yellow hero-cta-btn" href="#what-we-offer">{{ site_pages_cfg.hero_cta_text if site_pages_cfg is defined else 'Register Now →' }}</a></div>
  </div>
  <div class="hero-visual">
    <div class="hero-image-frame">
      <img src="{{ url_for('static', filename=(site_pages_cfg.hero_image if site_pages_cfg is defined and site_pages_cfg.hero_image else 'big-ben.jpg')) }}" alt="English learner holding a British flag and notebook" onerror="this.style.display='none'">
    </div>
  </div>
</section>

<style>
  /* Clean, Sleek & Luxury Royal Purple Hero Section Animation (No Yellow Overload) */
  .hero-home {
    position: relative;
    overflow: hidden;
    background-image:
      linear-gradient(115deg, rgba(38, 15, 76, 0.92) 0%, rgba(71, 37, 122, 0.84) 54%, rgba(58, 27, 106, 0.72) 100%),
      url("{{ url_for('static', filename='big-ben.jpg') }}");
    background-position: center center;
    background-size: cover;
    background-repeat: no-repeat;
    box-shadow: 0 22px 52px rgba(40, 16, 79, 0.24);
  }
  /* Subtle animated violet & soft lavender light sweep across the hero background */
  .hero-home::before {
    content: "";
    position: absolute;
    inset: -40%;
    background: radial-gradient(circle at 22% 35%, rgba(186, 142, 255, 0.20), transparent 45%),
                radial-gradient(circle at 80% 70%, rgba(140, 82, 230, 0.18), transparent 48%);
    animation: eliHeroAmbientShift 10s ease-in-out infinite alternate;
    pointer-events: none;
    z-index: 0;
  }
  @keyframes eliHeroAmbientShift {
    0% { transform: translate3d(-2%, -2%, 0) scale(1); }
    100% { transform: translate3d(3%, 3%, 0) scale(1.08); }
  }

  /* Staggered, Crisp Text Entrance on the Left — Royal Purple Background with Signature Yellow Accents */
  .hero-home .hero-copy .kicker {
    display: inline-block;
    padding: 7px 15px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 222, 0, 0.45);
    color: var(--yellow);
    backdrop-filter: blur(8px);
    margin-bottom: 14px;
    animation: eliHeroSlideLeft 0.75s cubic-bezier(0.22, 1, 0.36, 1) 0.08s both;
  }
  .hero-home .hero-copy h1 {
    color: #ffffff;
    animation: eliHeroSlideLeft 0.85s cubic-bezier(0.22, 1, 0.36, 1) 0.18s both;
    text-shadow: 0 8px 26px rgba(20, 6, 44, 0.35);
  }
  .hero-home .hero-copy p {
    color: rgba(246, 240, 255, 0.94);
    animation: eliHeroSlideLeft 0.85s cubic-bezier(0.22, 1, 0.36, 1) 0.30s both;
  }
  .hero-home .hero-copy .actions {
    margin-top: 24px;
    animation: eliHeroSlideLeft 0.85s cubic-bezier(0.22, 1, 0.36, 1) 0.42s both;
  }
  .hero-home .hero-cta-btn {
    padding: 15px 28px;
    font-size: 16px;
    border-radius: 14px;
    background: var(--yellow);
    color: #28104f !important;
    box-shadow: 0 12px 28px rgba(255, 222, 0, 0.30);
  }
  .hero-home .hero-cta-btn:hover {
    filter: brightness(1.05);
    box-shadow: 0 16px 34px rgba(255, 222, 0, 0.45);
  }

  /* Smooth, Unobstructed Right Image Entrance + Gentle Float & Hover Zoom */
  .hero-home .hero-image-frame {
    position: relative;
    width: 100%;
    max-width: 780px;
    border-radius: 30px;
    overflow: hidden;
    border: 2px solid rgba(255, 255, 255, 0.28);
    box-shadow: 0 22px 50px rgba(18, 6, 38, 0.45);
    animation:
      eliHeroRightReveal 0.95s cubic-bezier(0.22, 1, 0.36, 1) 0.16s both,
      eliHeroGentleFloat 6s ease-in-out 1.15s infinite;
    transition: transform 0.45s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.35s ease, box-shadow 0.45s ease;
  }
  .hero-home .hero-image-frame:hover {
    border-color: var(--yellow);
    box-shadow: 0 28px 60px rgba(18, 6, 38, 0.58), 0 0 28px rgba(255, 222, 0, 0.25);
  }
  .hero-home .hero-image-frame img {
    display: block;
    width: 100%;
    height: clamp(360px, 38vw, 620px);
    object-fit: cover;
    object-position: center;
    border-radius: 0;
    filter: none;
    transition: transform 0.7s cubic-bezier(0.22, 1, 0.36, 1);
  }
  .hero-home .hero-image-frame:hover img {
    transform: scale(1.035);
  }

  @keyframes eliHeroSlideLeft {
    from { opacity: 0; transform: translate3d(-28px, 14px, 0); }
    to { opacity: 1; transform: translate3d(0, 0, 0); }
  }
  @keyframes eliHeroRightReveal {
    from { opacity: 0; transform: translate3d(34px, 12px, 0) scale(0.96); }
    to { opacity: 1; transform: translate3d(0, 0, 0) scale(1); }
  }
  @keyframes eliHeroGentleFloat {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-8px); }
  }
</style>
<section class="eli-home-section why-eli-section" id="why-choose-eli" aria-labelledby="why-eli-title">
  <div class="eli-ambient-orb orb-1" aria-hidden="true"></div>
  <div class="eli-ambient-orb orb-2" aria-hidden="true"></div>
  <div class="eli-section-heading eli-why-heading">
    <span class="eli-eyebrow eli-pulse-badge">✦ Beyond Imagination</span>
    <h2 id="why-eli-title" class="eli-animated-title">Why Choose ELI</h2>
    <div class="eli-title-underline" aria-hidden="true"><span></span></div>
    <p>Build practical English skills in a supportive, inspiring learning environment.</p>
  </div>
  {% set why_video = (homepage_blocks | selectattr('media_type', 'equalto', 'video') | list | first) %}
  {% if why_video and why_video.media_url %}
  <div class="eli-why-content">
    {% if why_video.description %}<p class="eli-why-description">{{ why_video.description }}</p>{% endif %}
    <div class="eli-admin-video eli-cinema-frame">
      {% if why_video.media_url.split('?')[0].lower().endswith(('.mp4','.webm','.ogg','.mov','.m4v')) %}<video {% if why_video.auto_play_visible %}data-autoplay-when-visible="true" muted{% endif %} controls playsinline preload="metadata" src="{{ why_video.media_url }}">Your browser does not support video playback.</video>{% else %}<iframe src="{{ why_video.media_url }}" title="{{ why_video.title or 'Why Choose ELI' }}" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>{% endif %}
    </div>
  </div>
  {% else %}<div class="eli-video-empty eli-cinema-frame"><p>The institute introduction video will appear here soon.</p><p class="muted">The institute introduction video will be available here soon.</p></div>{% endif %}
  <script>
  (() => {
    const video = document.querySelector('.eli-admin-video video[data-autoplay-when-visible="true"]');
    if (!video) return;
    video.muted = true;
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.isIntersecting && entry.intersectionRatio >= 0.45) {
          const playPromise = video.play();
          if (playPromise && typeof playPromise.catch === 'function') playPromise.catch(() => {});
        } else {
          video.pause();
        }
      }
    }, { threshold: [0, 0.45, 1] });
    observer.observe(video);
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) video.pause();
    });
  })();
  </script>
</section>

<section class="eli-home-section what-offer-section" id="what-we-offer" style="scroll-margin-top:90px" aria-labelledby="what-we-offer-title">
  <div class="eli-ambient-orb orb-3" aria-hidden="true"></div>
  <div class="eli-section-heading eli-path-heading">
    <span class="eli-eyebrow eli-pulse-badge">✦ FIND YOUR LEARNING PATH</span>
    <h2 id="what-we-offer-title" class="eli-animated-title">Choose Your English Learning Path</h2>
    <div class="eli-title-underline" aria-hidden="true"><span></span></div>
    <p>Explore our courses for adults, teens, and kids, and choose the learning path that best fits your goals.</p>
  </div>
  <style>
    .eli-home-category-carousel{position:relative;max-width:1510px;margin:28px auto 30px;padding:0 24px}
    .eli-category-controls{position:absolute;z-index:5;top:50%;left:0;right:0;transform:translateY(-50%);display:flex;justify-content:space-between;align-items:center;pointer-events:none}
    .eli-home-category-grid{display:flex;gap:22px;overflow-x:auto;overflow-y:hidden;scroll-behavior:smooth;scroll-snap-type:x mandatory;padding:8px 3px 20px;scrollbar-width:none;-ms-overflow-style:none}
    .eli-home-category-grid::-webkit-scrollbar{display:none}
    .eli-home-category{position:relative;display:flex;flex:0 0 calc((100% - 44px)/3);min-width:0;min-height:395px;align-items:flex-end;overflow:hidden;padding:26px;border-radius:22px;color:#fff;text-decoration:none;background:#402064;isolation:isolate;box-shadow:0 14px 32px rgba(43,20,65,.15);scroll-snap-align:start;transition:transform .3s ease,box-shadow .3s ease}
    .eli-home-category:hover{transform:translateY(-4px);box-shadow:0 19px 38px rgba(43,20,65,.22);z-index:1}
    .eli-home-category::before{content:"";position:absolute;inset:0;z-index:-2;background-image:var(--home-category-image,linear-gradient(135deg,#9164bd,#4b2676));background-size:cover;background-position:center 22%;transition:transform .65s cubic-bezier(.2,.8,.2,1)}
    .eli-home-category:hover::before{transform:scale(1.05)}
    .eli-home-category::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(25,10,43,.03) 0%,rgba(36,15,62,.16) 46%,rgba(25,10,43,.93) 100%)}
    .eli-home-category>div{position:relative;width:100%;max-width:100%;transition:transform .3s ease}
    .eli-home-category:hover>div{transform:translateY(-3px)}
    .eli-home-category .eli-home-tag{display:inline-flex;padding:6px 10px;border-radius:99px;background:rgba(255,255,255,.18);font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase}
    .eli-home-category h3{margin:8px 0;color:#fff;font-size:clamp(20px,2vw,27px);line-height:1.2}
    .eli-home-category p{margin:0 0 14px;color:rgba(255,255,255,.9);font-size:15px;line-height:1.5}
    .eli-home-category .eli-home-cta{display:inline-flex;align-items:center;gap:8px;padding:10px 14px;border-radius:10px;background:#ffd84d;color:#31164e;font-weight:850;transition:transform .3s ease,box-shadow .3s ease}
    .eli-home-category:hover .eli-home-cta{transform:translateX(4px);box-shadow:0 5px 15px rgba(0,0,0,.18)}
    .eli-category-arrow{display:grid;width:40px;height:40px;place-items:center;border:1px solid rgba(87,48,135,.18);border-radius:50%;background:rgba(255,255,255,.10);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);color:#573087;box-shadow:0 3px 12px rgba(43,20,65,.06);cursor:pointer;pointer-events:auto;transition:background .2s,color .2s,opacity .2s,transform .2s}
    .eli-category-arrow span{font-size:25px;line-height:1;margin-top:-3px}
    .eli-category-arrow:hover{background:rgba(255,255,255,.72);color:#43206f;transform:scale(1.08)}
    .eli-category-arrow:disabled{opacity:.25;cursor:default;transform:none}
    .eli-home-category .eli-home-cta{border:0;cursor:pointer;font:inherit;font-weight:850}
    .eli-course-detail-backdrop{position:fixed;inset:0;z-index:9999;display:grid;place-items:center;padding:20px;background:rgba(20,10,30,.62);backdrop-filter:blur(4px)}
    .eli-course-detail-backdrop[hidden]{display:none}
    .eli-course-detail-box{position:relative;width:min(100%,520px);padding:32px;border-radius:22px;background:#fff;color:#38204f;box-shadow:0 24px 80px rgba(0,0,0,.28);animation:eliCoursePop .18s ease-out}
    .eli-course-detail-box h3{color:#432267;font-size:28px;margin:14px 0 10px}.eli-course-detail-box p{color:#655a70;line-height:1.7;margin:0 0 22px;white-space:pre-line}
    .eli-course-detail-close{position:absolute;right:14px;top:10px;border:0;background:transparent;color:#5c4770;font-size:30px;cursor:pointer}
    @keyframes eliCoursePop{from{opacity:0;transform:translateY(8px) scale(.98)}to{opacity:1;transform:none}}
    @media(prefers-reduced-motion:reduce){.eli-course-detail-box{animation:none}}
    @media(max-width:850px){.eli-home-category-carousel{padding:0 20px}.eli-home-category{flex-basis:calc((100% - 20px)/2);min-height:350px}.eli-category-controls{left:0;right:0}}
    @media(max-width:560px){.eli-home-category-carousel{padding:0 10px}.eli-home-category{flex-basis:88%;min-height:330px;padding:22px}.eli-category-controls{top:50%;left:0;right:0}.eli-category-arrow{width:34px;height:34px}}
    @media(prefers-reduced-motion:reduce){.eli-home-category-grid{scroll-behavior:auto}.eli-home-category,.eli-home-category::before,.eli-home-category>div,.eli-home-category .eli-home-cta,.eli-category-arrow{transition:none}}
  </style>
  <div class="eli-home-category-carousel" data-eli-category-carousel>
    <div class="eli-category-controls" aria-label="Category navigation">
      <button class="eli-category-arrow" type="button" aria-label="Scroll categories left" data-category-scroll="-1"><span aria-hidden="true">‹</span></button>
      <button class="eli-category-arrow" type="button" aria-label="Scroll categories right" data-category-scroll="1"><span aria-hidden="true">›</span></button>
    </div>
    <div class="eli-home-category-grid" tabindex="0" aria-label="Explore ELI categories">
      {% for card in homepage_category_cards %}
      <article class="eli-home-category {{ card.card_key }}" style="--home-category-image:{% if card.image_path %}url('{{ url_for('static', filename=card.image_path) }}'){% else %}linear-gradient(135deg,#9164bd,#4b2676){% endif %}">
        <div><span class="eli-home-tag">{{ card.subtitle }}</span><h3>{% if card.is_default and card.card_key == 'adults' %}English for Adults{% elif card.is_default and card.card_key == 'teens' %}English for Teens{% elif card.is_default and card.card_key == 'kids' %}English for Kids{% else %}{{ card.title }}{% endif %}</h3><p>{{ card.description }}</p><a class="eli-home-cta" style="text-decoration:none" href="{{ url_for('category_details', card_id=card.id) }}">View Details →</a></div>
      </article>
      {% endfor %}
    </div>
  </div>
  <script>
  (() => {
    let activeDialog=null;
    document.querySelectorAll('[data-course-details]').forEach(button=>button.addEventListener('click',()=>{
      activeDialog=document.getElementById('eli-course-detail-'+button.dataset.courseDetails);
      if(!activeDialog)return;
      activeDialog.hidden=false;
      activeDialog.querySelector('.eli-course-detail-close')?.focus();
    }));
    document.querySelectorAll('.eli-course-detail-backdrop').forEach(dialog=>{
      const close=()=>{dialog.hidden=true;activeDialog=null;};
      dialog.querySelector('.eli-course-detail-close')?.addEventListener('click',close);
      dialog.addEventListener('click',event=>{if(event.target===dialog)close();});
    });
    document.addEventListener('keydown',event=>{if(event.key==='Escape'&&activeDialog){activeDialog.hidden=true;activeDialog=null;}});
  })();
  (() => {
    document.querySelectorAll('[data-eli-category-carousel]').forEach(carousel => {
      const track=carousel.querySelector('.eli-home-category-grid');
      const buttons=carousel.querySelectorAll('[data-category-scroll]');
      if(!track)return;
      const update=()=>{const max=track.scrollWidth-track.clientWidth;buttons.forEach(button=>{button.disabled=button.dataset.categoryScroll==='-1'?track.scrollLeft<=2:track.scrollLeft>=max-2;});};
      buttons.forEach(button=>button.addEventListener('click',()=>track.scrollBy({left:Number(button.dataset.categoryScroll)*Math.max(220,(track.querySelector('.eli-home-category')?.getBoundingClientRect().width || track.clientWidth*.82)+20),behavior:'smooth'})));
      track.addEventListener('scroll',update,{passive:true});
      window.addEventListener('resize',update);update();
    });
  })();
  </script>
</section>
<section class="eli-home-section eli-home-reviews-section" id="student-reviews" aria-labelledby="home-reviews-title">
  <div class="eli-section-heading" style="margin-bottom:18px">
    <span class="eli-eyebrow eli-pulse-badge">★ {{ "%.1f"|format(homepage_reviews_data.avg) }} / 5.0 AVERAGE RATING · {{ homepage_reviews_data.count }} VERIFIED REVIEWS</span>
    <h2 id="home-reviews-title" class="eli-animated-title">What Our Students Say</h2>
    <div class="eli-title-underline" aria-hidden="true"><span></span></div>
    <p>Real ratings and comments from learners studying Adults, Teens, Kids, and Online English programs at ELI Institute Biskra.</p>
  </div>

  <div class="eli-home-reviews-grid">
    {% for rev in homepage_reviews_data.reviews %}
      <article class="eli-review-item eli-home-review-card">
        <div class="eli-review-top">
          <div class="eli-reviewer-id">
            <span class="eli-reviewer-avatar">{{ (rev.student_name or 'S')[0]|upper }}</span>
            <div>
              <strong>{{ rev.student_name }}</strong>
              <small>{{ rev.course_label }}</small>
            </div>
          </div>
          <div class="eli-review-stars" aria-label="{{ rev.rating }} out of 5 stars">{{ '★' * rev.rating }}{{ '☆' * (5 - rev.rating) }}</div>
        </div>
        <p>“{{ rev.comment }}”</p>
      </article>
    {% endfor %}
  </div>

  <div style="text-align:center;margin-top:22px">
    <button type="button" class="btn btn-purple" onclick="const box=document.getElementById('eli-home-review-drawer'); box.hidden=!box.hidden;">★ Leave a Star Rating &amp; Comment</button>
  </div>

  <div id="eli-home-review-drawer" hidden style="max-width:680px;margin:22px auto 0">
    <form class="eli-review-form-card" method="post" action="{{ url_for('submit_course_review') }}">
      <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">
      <input type="hidden" name="target_type" value="general">
      <input type="hidden" name="target_id" value="0">
      <input type="hidden" name="return_url" value="{{ url_for('home') }}#student-reviews">
      <input type="hidden" name="eli_form_ts" value="{{ review_challenge.ts }}">
      <div style="position:absolute;left:-9999px;top:auto;width:1px;height:1px;overflow:hidden" aria-hidden="true">
        <input type="text" name="eli_hp_website" tabindex="-1" autocomplete="off">
      </div>

      <h3 style="margin:0 0 6px;color:var(--purple)">Share Your ELI Experience</h3>
      <p class="muted" style="margin:0 0 12px;font-size:13px">Select your star rating, choose the program you are reviewing, and complete the anti-robot check.</p>

      <div class="eli-star-picker" role="radiogroup" aria-label="Choose star rating from 1 to 5">
        {% for s in [5, 4, 3, 2, 1] %}
          <input type="radio" id="home-star-{{ s }}" name="rating" value="{{ s }}" {% if s == 5 %}checked{% endif %}>
          <label for="home-star-{{ s }}" title="{{ s }} stars">★</label>
        {% endfor %}
      </div>

      <div class="grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:12px">
        <div class="field" style="margin-bottom:12px">
          <label for="home-rev-name">Your Name *</label>
          <input id="home-rev-name" type="text" name="student_name" required maxlength="80" value="{{ student_name if student_logged_in else '' }}" placeholder="e.g. Sara M.">
        </div>
        <div class="field" style="margin-bottom:12px">
          <label for="home-rev-course">Program</label>
          <select id="home-rev-course" name="course_label">
            <option value="ELI Institute Biskra">ELI Institute (General)</option>
            {% for card in homepage_category_cards %}
            <option value="{{ card.title }}">{{ card.title }}{% if card.subtitle %} ({{ card.subtitle }}){% endif %}</option>
            {% endfor %}
            <option value="Online English Course">Online English Course</option>
          </select>
        </div>
      </div>

      <div class="field" style="margin-bottom:12px">
        <label for="home-rev-comment">Your Review *</label>
        <textarea id="home-rev-comment" name="comment" rows="3" required minlength="5" maxlength="800" placeholder="Tell future students about your experience at ELI Institute..."></textarea>
      </div>

      <div class="eli-human-check-box">
        <label for="home-human-check">🛡️ Anti-Robot Check: What is <strong>{{ review_challenge.question }}</strong>? *</label>
        <input id="home-human-check" type="text" name="human_check" inputmode="numeric" required maxlength="10" placeholder="Answer">
      </div>

      <button type="submit" class="btn btn-yellow full" style="margin-top:14px">Publish Review ★</button>
    </form>
  </div>
  <style>
    .eli-home-reviews-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;max-width:1380px;margin:0 auto}
    .eli-home-review-card{display:flex;flex-direction:column;justify-content:space-between;border-top:4px solid var(--yellow,#ffde00)}
    @media(max-width:860px){.eli-home-reviews-grid{grid-template-columns:1fr}}
  </style>
</section>

<section class="campaign-countdown-card" id="eli-countdown" data-start="{{ campaign.registration_start }}" data-end="{{ campaign.discount_end }}">
  <div class="campaign-countdown-content">
    <span class="campaign-eyebrow">✨ ELI Institute · Next Course</span>
    <h2 id="campaign-title">New registrations are coming soon!</h2>
    <p id="campaign-description">Get ready for our next English course and special registration discounts.</p>
    <div class="countdown-grid" aria-label="Countdown timer">
      <div class="countdown-unit"><strong id="countdown-days">--</strong><span>Days</span></div>
      <div class="countdown-unit"><strong id="countdown-hours">--</strong><span>Hours</span></div>
      <div class="countdown-unit"><strong id="countdown-minutes">--</strong><span>Minutes</span></div>
      <div class="countdown-unit"><strong id="countdown-seconds">--</strong><span>Seconds</span></div>
    </div>
    <div class="campaign-dates"><span>Registration opens: <b id="registration-date-label">December 1, 2026</b></span><span>Discount ends: <b id="discount-date-label">December 30, 2026</b></span></div>
    <a class="btn btn-yellow campaign-cta" href="#what-we-offer">Register Now ↓</a>
  </div>
  <div class="campaign-decoration" aria-hidden="true"><span>ELI</span><span class="sparkle">✦</span><span class="circle-dot"></span></div>
</section>
<script>
(() => {
  const card = document.getElementById('eli-countdown');
  if (!card) return;
  const start = new Date(card.dataset.start + 'T00:00:00');
  const end = new Date(card.dataset.end + 'T23:59:59');
  const title = document.getElementById('campaign-title');
  const description = document.getElementById('campaign-description');
  const dateFormat = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
  document.getElementById('registration-date-label').textContent = dateFormat.format(start);
  document.getElementById('discount-date-label').textContent = dateFormat.format(end);
  const pad = value => String(value).padStart(2, '0');
  function tick() {
    const now = new Date();
    let target;
    if (now < start) {
      target = start;
      title.textContent = 'New registrations are coming soon!';
      description.textContent = 'Our next course registration and special discounts will begin soon. Save the date!';
    } else if (now <= end) {
      target = end;
      title.textContent = 'Special registration discounts are live!';
      description.textContent = 'Register for the next course while the special discount is available.';
    } else {
      card.style.display = 'none';
      return;
    }
    const remaining = Math.max(0, target.getTime() - now.getTime());
    const seconds = Math.floor(remaining / 1000);
    document.getElementById('countdown-days').textContent = Math.floor(seconds / 86400);
    document.getElementById('countdown-hours').textContent = pad(Math.floor((seconds % 86400) / 3600));
    document.getElementById('countdown-minutes').textContent = pad(Math.floor((seconds % 3600) / 60));
    document.getElementById('countdown-seconds').textContent = pad(seconds % 60);
  }
  tick(); window.setInterval(tick, 1000);
})();
</script>
<style>
.campaign-countdown-card{position:relative;isolation:isolate;overflow:hidden;display:flex;align-items:center;justify-content:space-between;gap:28px;margin:26px 0 32px;padding:clamp(24px,4vw,42px);border-radius:28px;background:linear-gradient(125deg,#32145c 0%,#5a2b91 54%,#7b4bb0 100%);color:#fff;box-shadow:0 18px 42px rgba(63,28,101,.17)}
.campaign-countdown-content{position:relative;z-index:1;max-width:760px}.campaign-eyebrow{display:inline-flex;padding:7px 12px;border:1px solid #ffffff40;background:#ffffff15;border-radius:100px;font-size:12px;font-weight:800;letter-spacing:.4px}.campaign-countdown-card h2{font-size:clamp(25px,3.5vw,38px);line-height:1.18;color:#fff;margin:17px 0 10px}.campaign-countdown-card p{color:#f0e8ff;line-height:1.7;max-width:650px;margin:0 0 20px}.countdown-grid{display:grid;grid-template-columns:repeat(4,minmax(68px,92px));gap:10px;margin:20px 0}.countdown-unit{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:82px;padding:12px 8px;border:1px solid #ffffff38;border-radius:16px;background:#ffffff14;backdrop-filter:blur(4px)}.countdown-unit strong{font-size:clamp(24px,3vw,34px);font-variant-numeric:tabular-nums;line-height:1.2}.countdown-unit span{font-size:11px;text-transform:uppercase;letter-spacing:1px;color:#e5d7f8;margin-top:5px}.campaign-dates{display:flex;flex-wrap:wrap;gap:9px 22px;color:#eee3ff;font-size:12px;margin:14px 0 22px}.campaign-dates b{color:#fff}.campaign-cta{color:#351653!important}.campaign-decoration{position:absolute;right:5%;top:50%;transform:translateY(-50%);width:210px;height:210px;border:1px solid #ffffff22;border-radius:50%;display:grid;place-items:center;color:#ffffff12;font-size:88px;font-weight:900;letter-spacing:-5px}.campaign-decoration:before{content:'';position:absolute;inset:20px;border:1px solid #ffffff1f;border-radius:50%}.campaign-decoration .sparkle{position:absolute;top:10px;right:16px;color:#ffd85c;font-size:34px}.campaign-decoration .circle-dot{position:absolute;width:13px;height:13px;background:#ffd85c;border-radius:50%;bottom:30px;left:20px;box-shadow:0 0 0 8px #ffd85c22}
@media(max-width:650px){.campaign-countdown-card{padding:24px 18px;border-radius:22px}.campaign-decoration{right:-85px;opacity:.55}.countdown-grid{grid-template-columns:repeat(4,minmax(0,1fr));gap:7px}.countdown-unit{min-height:70px;padding:10px 4px;border-radius:12px}.countdown-unit strong{font-size:23px}.countdown-unit span{font-size:9px;letter-spacing:.5px}.campaign-dates{flex-direction:column;gap:7px}.campaign-cta{width:100%;text-align:center}}
</style>

<section class="eli-home-section take-test-section" id="take-test" aria-labelledby="take-test-heading" style="position:relative;overflow:hidden;border:none;padding:clamp(44px,6vw,74px) clamp(22px,4vw,52px);background:linear-gradient(125deg,rgba(30,10,60,0.92) 0%,rgba(59,21,120,0.86) 55%,rgba(91,33,182,0.82) 100%),url('/static/placement-banner-bg.png') center/cover no-repeat;color:#ffffff;box-shadow:0 22px 48px rgba(35,12,70,0.22)">
  <div style="position:relative;z-index:2;max-width:820px;margin:0 auto;text-align:center">
    <span style="display:inline-flex;align-items:center;gap:8px;padding:7px 16px;border-radius:999px;background:rgba(255,255,255,0.14);border:1px solid rgba(255,255,255,0.25);backdrop-filter:blur(6px);color:#fde047;font-size:12px;font-weight:800;letter-spacing:0.9px;text-transform:uppercase;margin-bottom:16px">✦ Free Online Assessment · 10–15 Min</span>
    <h2 id="take-test-heading" style="font-family:Georgia,'Times New Roman',serif;font-size:clamp(32px,4.5vw,48px);line-height:1.15;color:#ffffff;margin:0 0 14px;text-shadow:0 4px 18px rgba(0,0,0,0.25)">Take the Test… Discover Your Level</h2>
    <p style="font-size:clamp(15px,1.8vw,18px);line-height:1.7;color:#ede9fe;max-width:650px;margin:0 auto 24px">Sign in to your ELI account, choose your age group, and discover your English level.</p>
    <div style="display:flex;flex-wrap:wrap;justify-content:center;gap:10px 14px;margin:0 auto 30px">
      <span style="padding:7px 14px;border-radius:999px;background:rgba(255,255,255,0.12);border:1px solid rgba(255,255,255,0.18);font-size:13px;font-weight:700;color:#ffffff">✓ Kids, Teens &amp; Adults Tracks</span>
      <span style="padding:7px 14px;border-radius:999px;background:rgba(255,255,255,0.12);border:1px solid rgba(255,255,255,0.18);font-size:13px;font-weight:700;color:#ffffff">✓ CEFR Levels A0 to C1</span>
      <span style="padding:7px 14px;border-radius:999px;background:rgba(255,255,255,0.12);border:1px solid rgba(255,255,255,0.18);font-size:13px;font-weight:700;color:#ffffff">✓ Instant Score &amp; Course Match</span>
    </div>
    <a class="btn btn-yellow placement-test-cta" href="{{ url_for('placement_test_page') }}" style="display:inline-flex;align-items:center;gap:10px;padding:16px 34px;border-radius:16px;background:#facc15;color:#2e1065!important;font-size:16px;font-weight:900;box-shadow:0 12px 28px rgba(250,204,21,0.38);text-decoration:none">Continue to Placement Test →</a>
  </div>
</section>

<section class="eli-home-section eli-teachers-section eli-fac-v2" id="eliFacultySection" aria-labelledby="eli-teachers-heading">
  <div class="eli-fac-orb eli-fac-orb-a"></div>
  <div class="eli-fac-orb eli-fac-orb-b"></div>
  <div class="eli-section-heading eli-fac-head">
    <span class="eli-eyebrow eli-yellow-eyebrow" id="eliFacEyebrow">ELI Academic Team</span>
    <h2 id="eli-teachers-heading">Meet Our Expert Instructors</h2>
    <p id="eliFacSub">Experienced educators dedicated to guiding every student to English fluency.</p>
    {% set _ib = eli_instructors_badge_cfg() %}
    {% if _ib.show %}
      <div class="eli-fac-stat-wrap">
        <div class="eli-fac-stat-pill" id="eliFacStatPill" data-raw-count="{{ _ib.count }}">
          <span class="eli-fac-stat-icon" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M22 10L12 5 2 10l10 5 10-5z"/>
              <path d="M6 12.5V17c0 1.4 2.7 2.5 6 2.5s6-1.1 6-2.5v-4.5"/>
              <path d="M22 10v5"/>
            </svg>
          </span>
          <span class="eli-fac-stat-num" id="eliFacStatNum" dir="ltr">{{ _ib.count }}</span>
          <span class="eli-fac-stat-divider" aria-hidden="true"></span>
          <span class="eli-fac-stat-txt" id="eliFacStatTxt">Certified Instructors at ELI Institute</span>
        </div>
      </div>
    {% endif %}
  </div>

  <div class="eli-fac-stage-wrap" id="eliFacStageWrap">
    <button type="button" class="eli-fac-nav eli-fac-prev" id="eliFacPrev" aria-label="Previous instructor">‹</button>
    <div class="eli-fac-stage" id="eliFacStage">
      <article class="eli-fac-card is-prev" id="eliFacSlotPrev" aria-hidden="true"></article>
      <article class="eli-fac-card is-active" id="eliFacSlotActive"></article>
      <article class="eli-fac-card is-next" id="eliFacSlotNext" aria-hidden="true"></article>
    </div>
    <button type="button" class="eli-fac-nav eli-fac-next" id="eliFacNext" aria-label="Next instructor">›</button>
  </div>

  <div class="eli-fac-controls">
    <div class="eli-fac-dots" id="eliFacDots"></div>
    <div class="eli-fac-jump-wrap" id="eliFacJumpWrap" style="display:none">
      <input type="search" id="eliFacSearch" class="eli-fac-search" placeholder="Find an instructor by name..." autocomplete="off">
      <div class="eli-fac-results" id="eliFacResults"></div>
    </div>
  </div>
</section>
<style>
  .eli-fac-v2 {
    position: relative !important;
    overflow: hidden !important;
    padding: 76px 16px 84px !important;
    background: linear-gradient(180deg, #faf7ff 0%, #f3ecff 50%, #faf7ff 100%) !important;
  }
  html[data-theme="dark"] .eli-fac-v2,
  html.dark .eli-fac-v2 {
    background: linear-gradient(180deg, #170a2e 0%, #241046 50%, #170a2e 100%) !important;
  }
  .eli-fac-orb {
    position: absolute;
    border-radius: 999px;
    filter: blur(60px);
    pointer-events: none;
    opacity: 0.45;
  }
  .eli-fac-orb-a {
    width: 340px; height: 340px; top: -70px; left: -60px;
    background: radial-gradient(circle, rgba(250,204,21,0.34), transparent 70%);
  }
  .eli-fac-orb-b {
    width: 380px; height: 380px; bottom: -90px; right: -70px;
    background: radial-gradient(circle, rgba(124,58,237,0.28), transparent 70%);
  }
  .eli-fac-head { position: relative; z-index: 2; }
  .eli-fac-stage-wrap {
    position: relative;
    z-index: 2;
    max-width: 1120px;
    margin: 22px auto 0;
    min-height: 445px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .eli-fac-stage {
    position: relative;
    width: 100%;
    height: 435px;
    display: flex;
    align-items: center;
    justify-content: center;
    perspective: 1200px;
  }
  .eli-fac-card {
    position: absolute;
    width: min(410px, 86vw);
    min-height: 392px;
    padding: 32px 28px 26px;
    border-radius: 28px;
    background: #ffffff;
    border: 2px solid rgba(96, 49, 139, 0.14);
    box-shadow: 0 22px 52px rgba(46, 16, 101, 0.14);
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    overflow: hidden;
    transition: transform 0.6s cubic-bezier(.22,1,.36,1), opacity 0.55s ease, box-shadow 0.4s ease;
    user-select: none;
  }
  html[data-theme="dark"] .eli-fac-card,
  html.dark .eli-fac-card {
    background: linear-gradient(160deg, #27114b 0%, #1d0c3a 100%);
    border-color: rgba(250, 204, 21, 0.28);
    box-shadow: 0 24px 55px rgba(0, 0, 0, 0.48);
  }
  .eli-fac-card::before {
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 6px;
    background: linear-gradient(90deg, #4c1d95 0%, #9333ea 50%, #facc15 100%);
  }
  .eli-fac-card.is-active {
    z-index: 6;
    opacity: 1;
    transform: translateX(0) scale(1);
    border-color: #facc15;
    box-shadow: 0 26px 64px rgba(76, 29, 149, 0.2), 0 0 0 4px rgba(250, 204, 21, 0.18);
  }
  .eli-fac-card.is-active.is-entering {
    animation: eliFacPop 0.48s cubic-bezier(.22,1,.36,1);
  }
  @keyframes eliFacPop {
    0% { opacity: 0.45; transform: scale(0.95) translateY(10px); }
    100% { opacity: 1; transform: scale(1) translateY(0); }
  }
  .eli-fac-card.is-prev {
    z-index: 3;
    opacity: 0.58;
    transform: translateX(-82%) scale(0.84) rotateY(10deg);
    cursor: pointer;
    filter: saturate(0.88);
  }
  .eli-fac-card.is-next {
    z-index: 3;
    opacity: 0.58;
    transform: translateX(82%) scale(0.84) rotateY(-10deg);
    cursor: pointer;
    filter: saturate(0.88);
  }
  .eli-fac-card.is-prev:hover,
  .eli-fac-card.is-next:hover { opacity: 0.85; }
  .eli-fac-card.is-hidden { opacity: 0 !important; pointer-events: none !important; transform: scale(0.75) !important; }
  @media (max-width: 960px) {
    .eli-fac-card.is-prev, .eli-fac-card.is-next { display: none !important; }
  }
  .eli-fac-avatar-wrap {
    position: relative;
    width: 126px;
    height: 126px;
    margin: 2px auto 14px;
    padding: 4px;
    border-radius: 999px;
    background: linear-gradient(135deg, #facc15 0%, #9333ea 55%, #4c1d95 100%);
    box-shadow: 0 12px 28px rgba(76, 29, 149, 0.28);
    flex-shrink: 0;
  }
  .eli-fac-avatar-img,
  .eli-fac-avatar-initials {
    width: 100%;
    height: 100%;
    border-radius: 999px;
    object-fit: cover;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 3px solid #ffffff;
    background: linear-gradient(135deg, #4c1d95, #7c3aed);
    color: #facc15;
    font-size: 38px;
    font-weight: 900;
  }
  html[data-theme="dark"] .eli-fac-avatar-img,
  html[data-theme="dark"] .eli-fac-avatar-initials { border-color: #241046; }
  .eli-fac-verified {
    position: absolute;
    bottom: 4px;
    right: 4px;
    width: 28px;
    height: 28px;
    border-radius: 999px;
    background: #facc15;
    color: #2e1065;
    border: 2.5px solid #ffffff;
    font-size: 13px;
    font-weight: 900;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 10px rgba(46, 16, 101, 0.25);
  }
  .eli-fac-badge {
    display: inline-block;
    padding: 5px 13px;
    border-radius: 999px;
    background: #fef9c3;
    color: #4c1d95;
    border: 1px solid rgba(250, 204, 21, 0.85);
    font-size: 11.5px;
    font-weight: 800;
    margin-bottom: 10px;
    max-width: 92%;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  html[data-theme="dark"] .eli-fac-badge,
  html.dark .eli-fac-badge {
    background: rgba(250, 204, 21, 0.16);
    color: #fde047;
    border-color: rgba(250, 204, 21, 0.55);
  }
  .eli-fac-name {
    margin: 0 0 5px;
    font-size: 22px;
    font-weight: 900;
    color: #2e1065;
    line-height: 1.2;
  }
  html[data-theme="dark"] .eli-fac-name,
  html.dark .eli-fac-name { color: #facc15; }
  .eli-fac-role {
    margin: 0 0 10px;
    font-size: 13.5px;
    font-weight: 800;
    color: #6d28d9;
  }
  html[data-theme="dark"] .eli-fac-role,
  html.dark .eli-fac-role { color: #e9d5ff; }
  .eli-fac-bio {
    margin: 0 0 14px;
    font-size: 13.5px;
    line-height: 1.55;
    color: #524763;
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
  html[data-theme="dark"] .eli-fac-bio,
  html.dark .eli-fac-bio { color: rgba(255, 255, 255, 0.86); }
  .eli-fac-profile-btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 8px 18px;
    border-radius: 999px;
    background: linear-gradient(135deg, #4c1d95 0%, #6d28d9 100%);
    color: #facc15 !important;
    font-size: 12.5px;
    font-weight: 800;
    text-decoration: none !important;
    box-shadow: 0 8px 18px rgba(76, 29, 149, 0.25);
    transition: transform 0.2s ease, filter 0.2s ease;
  }
  .eli-fac-profile-btn:hover { transform: translateY(-2px); filter: brightness(1.1); }
  .eli-fac-progress-track {
    position: absolute;
    bottom: 0; left: 0; right: 0;
    height: 5px;
    background: rgba(96, 49, 139, 0.12);
    overflow: hidden;
  }
  html[data-theme="dark"] .eli-fac-progress-track { background: rgba(255,255,255,0.12); }
  .eli-fac-progress-fill {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #facc15 0%, #f59e0b 60%, #9333ea 100%);
  }
  .eli-fac-nav {
    position: absolute;
    top: 50%;
    transform: translateY(-50%);
    z-index: 12;
    width: 48px;
    height: 48px;
    border-radius: 999px;
    border: 1.5px solid rgba(96, 49, 139, 0.22);
    background: #ffffff;
    color: #2e1065;
    font-size: 26px;
    font-weight: 900;
    line-height: 1;
    cursor: pointer;
    box-shadow: 0 10px 26px rgba(46, 16, 101, 0.15);
    transition: transform 0.2s ease, background 0.2s ease;
  }
  html[data-theme="dark"] .eli-fac-nav,
  html.dark .eli-fac-nav {
    background: #2e1065;
    color: #facc15;
    border-color: rgba(250, 204, 21, 0.45);
  }
  .eli-fac-nav:hover { background: #facc15; color: #2e1065; transform: translateY(-50%) scale(1.08); }
  .eli-fac-prev { left: 6px; }
  .eli-fac-next { right: 6px; }
  .eli-fac-controls {
    position: relative;
    z-index: 5;
    max-width: 720px;
    margin: 18px auto 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
  }
  .eli-fac-meta-pill {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 6px 14px;
    border-radius: 999px;
    background: #ffffff;
    border: 1.5px solid rgba(96, 49, 139, 0.18);
    color: #2e1065;
    font-size: 12.5px;
    font-weight: 800;
    box-shadow: 0 6px 18px rgba(46, 16, 101, 0.08);
  }
  html[data-theme="dark"] .eli-fac-meta-pill,
  html.dark .eli-fac-meta-pill {
    background: #27114b;
    color: #facc15;
    border-color: rgba(250, 204, 21, 0.35);
  }
  .eli-fac-playbtn {
    border: 0;
    background: #facc15;
    color: #2e1065;
    width: 26px;
    height: 26px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 900;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
  }
  .eli-fac-dots {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 7px;
    flex-wrap: wrap;
    max-width: 100%;
  }
  .eli-fac-dots button {
    width: 9px; height: 9px; border-radius: 999px; border: 0; padding: 0;
    background: rgba(96, 49, 139, 0.25); cursor: pointer; transition: all 0.25s ease;
  }
  html[data-theme="dark"] .eli-fac-dots button { background: rgba(255,255,255,0.28); }
  .eli-fac-dots button.active { width: 28px; background: #6d28d9; }
  html[data-theme="dark"] .eli-fac-dots button.active { background: #facc15; }
  .eli-fac-range {
    width: min(320px, 78vw);
    accent-color: #6d28d9;
    cursor: pointer;
  }
  html[data-theme="dark"] .eli-fac-range { accent-color: #facc15; }
  .eli-fac-jump-wrap { position: relative; width: min(360px, 90vw); }
  .eli-fac-search {
    width: 100%;
    padding: 9px 16px;
    border-radius: 999px;
    border: 1.5px solid rgba(96, 49, 139, 0.24);
    background: #ffffff;
    color: #2e1065;
    font-size: 13px;
    font-weight: 700;
    outline: none;
  }
  html[data-theme="dark"] .eli-fac-search,
  html.dark .eli-fac-search {
    background: #241046;
    color: #ffffff;
    border-color: rgba(250, 204, 21, 0.35);
  }
  .eli-fac-results {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 6px;
    margin-top: 8px;
  }
  .eli-fac-res-chip {
    border: 1px solid rgba(96, 49, 139, 0.25);
    background: #ffffff;
    color: #2e1065;
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 12px;
    font-weight: 800;
    cursor: pointer;
  }
  .eli-fac-res-chip:hover { background: #facc15; border-color: #facc15; }
  /* ELI: Stat Badge V2 */
  .eli-fac-stat-wrap {
    display: flex;
    justify-content: center;
    margin-top: 18px;
  }
  .eli-fac-stat-pill {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 11px;
    padding-block: 6px;
    padding-inline: 7px 18px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.94);
    border: 1px solid rgba(76, 29, 149, 0.16);
    box-shadow: 0 10px 28px rgba(46, 16, 101, 0.09), inset 0 1px 0 rgba(255, 255, 255, 0.9);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
  }
  .eli-fac-stat-pill:hover {
    transform: translateY(-2px);
    border-color: rgba(109, 40, 217, 0.34);
    box-shadow: 0 14px 32px rgba(46, 16, 101, 0.13);
  }
  html[data-theme="dark"] .eli-fac-stat-pill,
  html.dark .eli-fac-stat-pill {
    background: rgba(36, 16, 70, 0.9);
    border-color: rgba(250, 204, 21, 0.34);
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.42);
  }
  .eli-fac-stat-icon {
    width: 34px;
    height: 34px;
    border-radius: 999px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    background: linear-gradient(135deg, #3b0764 0%, #6d28d9 100%);
    color: #facc15 !important;
    box-shadow: 0 4px 12px rgba(76, 29, 149, 0.28), inset 0 0 0 1px rgba(250, 204, 21, 0.45);
  }
  html[data-theme="dark"] .eli-fac-stat-icon,
  html.dark .eli-fac-stat-icon {
    background: linear-gradient(135deg, #facc15 0%, #eab308 100%);
    color: #2e1065 !important;
    box-shadow: 0 4px 14px rgba(250, 204, 21, 0.3);
  }
  .eli-fac-stat-icon svg {
    width: 18px !important;
    height: 18px !important;
    display: block !important;
    fill: none !important;
    stroke: currentColor !important;
  }
  .eli-fac-stat-num {
    font-size: 16.5px;
    font-weight: 900;
    letter-spacing: -0.2px;
    color: #3b0764;
    line-height: 1;
  }
  html[data-theme="dark"] .eli-fac-stat-num,
  html.dark .eli-fac-stat-num {
    color: #facc15;
  }
  .eli-fac-stat-divider {
    width: 1px;
    height: 18px;
    background: rgba(76, 29, 149, 0.2);
    flex-shrink: 0;
  }
  html[data-theme="dark"] .eli-fac-stat-divider,
  html.dark .eli-fac-stat-divider {
    background: rgba(250, 204, 21, 0.3);
  }
  .eli-fac-stat-txt {
    font-size: 13.5px;
    font-weight: 700;
    color: #4b3b66;
    line-height: 1.25;
  }
  html[data-theme="dark"] .eli-fac-stat-txt,
  html.dark .eli-fac-stat-txt {
    color: rgba(255, 255, 255, 0.92);
  }
  @media (max-width: 520px) {
    .eli-fac-stat-pill { gap: 8px; padding-inline: 6px 14px; }
    .eli-fac-stat-txt { font-size: 12.5px; }
    .eli-fac-stat-num { font-size: 15px; }
  }
  /* /ELI: Stat Badge V2 */
</style>
<script>
/* ELI: Scalable Instructors Carousel V2 (Up to 250+ Instructors, Exact 10s Auto-Rotate) */
(function(){
  if (window.__ELI_FACULTY_V2) return;
  window.__ELI_FACULTY_V2 = true;

  var dbList = {{ (homepage_instructors or []) | tojson }};
  var fallbackList = [
    { name: "Mr. Yacine Benali", badge: "8+ Years Experience", role: "Senior IELTS & Academic English Lead", bio: "Specializes in spoken fluency, academic writing, and CEFR B1–C1 exam preparation for adults.", avatar: "/static/student-man.jpg", profile_url: "" },
    { name: "Ms. Sara Mansouri", badge: "6+ Years Experience", role: "Teens & Interactive Communication Specialist", bio: "Focuses on confidence-building conversation labs, listening skills, and modern grammar for teens.", avatar: "/static/course-options/take-a-test.jpg", profile_url: "" },
    { name: "Ms. Lina Khelifi", badge: "7+ Years Experience", role: "Kids Phonics & Early Learners Coordinator", bio: "Creates playful, visual storytelling lessons that help young learners master pronunciation naturally.", avatar: "/static/course-options/start-from-beginning.jpg", profile_url: "" },
    { name: "Mr. Adam Zerrouki", badge: "9+ Years Experience", role: "Business English & Executive Coaching", bio: "Trains professionals and university students in presentations, interviews, and workplace fluency.", avatar: "/static/big-ben.jpg", profile_url: "" }
  ];
  var items = (Array.isArray(dbList) && dbList.length > 0) ? dbList : fallbackList;

  var slotPrev = document.getElementById('eliFacSlotPrev');
  var slotActive = document.getElementById('eliFacSlotActive');
  var slotNext = document.getElementById('eliFacSlotNext');
  var stageWrap = document.getElementById('eliFacStageWrap');
  var prevBtn = document.getElementById('eliFacPrev');
  var nextBtn = document.getElementById('eliFacNext');
  var counterEl = document.getElementById('eliFacCounter');
  var timerLbl = document.getElementById('eliFacTimerLbl');
  var playBtn = document.getElementById('eliFacPlayBtn');
  var dotsWrap = document.getElementById('eliFacDots');
  var jumpWrap = document.getElementById('eliFacJumpWrap');
  var searchInput = document.getElementById('eliFacSearch');
  var resultsWrap = document.getElementById('eliFacResults');
  if (!slotActive) return;

  var DURATION = 5000;
  var idx = 0, paused = false, hovered = false, elapsed = 0, lastTs = 0;

  function isAr(){
    var l = (document.documentElement.getAttribute('lang') || '').toLowerCase();
    var d = (document.documentElement.getAttribute('dir') || '').toLowerCase();
    return l.startsWith('ar') || d === 'rtl';
  }
  function esc(s){
    return String(s || '').replace(/[&<>"']/g, function(c){
      return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c];
    });
  }
  function initials(name){
    var parts = String(name || 'EL').trim().split(/\s+/);
    return ((parts[0] ? parts[0][0] : '') + (parts[1] ? parts[1][0] : '')).toUpperCase() || 'EL';
  }

  function cardHTML(item, isActiveCard){
    var ar = isAr();
    var avatarHtml = item.avatar
      ? '<img class="eli-fac-avatar-img" src="' + esc(item.avatar) + '" alt="' + esc(item.name) + '" loading="lazy">'
      : '<div class="eli-fac-avatar-initials">' + esc(initials(item.name)) + '</div>';
    var ctaHtml = item.profile_url
      ? '<a class="eli-fac-profile-btn" href="' + esc(item.profile_url) + '">' + (ar ? 'عرض بروفايل الأستاذ ←' : 'View Instructor Profile →') + '</a>'
      : '';
    var barHtml = isActiveCard
      ? '<div class="eli-fac-progress-track"><div class="eli-fac-progress-fill" id="eliFacBarFill"></div></div>'
      : '';
    return (
      '<div style="width:100%">' +
        '<div class="eli-fac-avatar-wrap">' + avatarHtml + '<span class="eli-fac-verified" title="ELI Certified">✓</span></div>' +
        '<span class="eli-fac-badge">' + esc(item.badge || (ar ? 'أستاذ معتمد في ELI' : 'ELI Certified Instructor')) + '</span>' +
        '<h3 class="eli-fac-name">' + esc(item.name) + '</h3>' +
        '<p class="eli-fac-role">' + esc(item.role || (ar ? 'أستاذ لغة إنجليزية' : 'English Instructor')) + '</p>' +
        '<p class="eli-fac-bio">' + esc(item.bio || '') + '</p>' +
      '</div>' +
      '<div style="width:100%;padding-bottom:6px">' + ctaHtml + '</div>' +
      barHtml
    );
  }

  function renderControls(){
    var ar = isAr();
    var n = items.length;
    if (counterEl) counterEl.textContent = (idx + 1) + ' / ' + n;
    if (timerLbl) timerLbl.textContent = paused
      ? (ar ? 'متوقف مؤقتاً' : 'Paused')
      : (ar ? 'تغيير تلقائي كل 5 ثوانٍ' : 'Auto · 5s');
    if (playBtn) playBtn.textContent = paused ? '▶' : '❚❚';
    var statPill = document.getElementById('eliFacStatPill');
    var statNum = document.getElementById('eliFacStatNum');
    var statTxt = document.getElementById('eliFacStatTxt');
    if (statPill && statNum && statTxt) {
      var rawCnt = (statPill.getAttribute('data-raw-count') || '50+').trim();
      var dm = rawCnt.match(/^\+?\s*(\d[\d,.\s]*)\s*\+?$/);
      if (dm) {
        var cleanNum = dm[1].replace(/\s+/g, '');
        statNum.textContent = ar ? ('+' + cleanNum) : (cleanNum + '+');
      } else {
        statNum.textContent = rawCnt;
      }
      statTxt.textContent = ar
        ? 'أستاذ خبير ومعتمد في معهد ELI'
        : 'Certified Instructors at ELI Institute';
    }
    if (searchInput) {
      searchInput.placeholder = ar ? 'ابحث عن أستاذ بالاسم...' : 'Find an instructor by name...';
    }
    if (jumpWrap) jumpWrap.style.display = n >= 4 ? 'block' : 'none';

    dotsWrap.innerHTML = '';
    if (n <= 10) {
      for (var i = 0; i < n; i++) {
        (function(k){
          var b = document.createElement('button');
          b.type = 'button';
          if (k === idx) b.className = 'active';
          b.setAttribute('aria-label', 'Instructor ' + (k + 1));
          b.onclick = function(){ goTo(k); };
          dotsWrap.appendChild(b);
        })(i);
      }
    } else {
      var rng = document.createElement('input');
      rng.type = 'range';
      rng.className = 'eli-fac-range';
      rng.min = 0;
      rng.max = n - 1;
      rng.value = idx;
      rng.oninput = function(){ goTo(Number(this.value)); };
      dotsWrap.appendChild(rng);
    }
  }

  function render(animate){
    var n = items.length;
    var activeItem = items[idx];
    slotActive.innerHTML = cardHTML(activeItem, true);
    if (animate) {
      slotActive.classList.remove('is-entering');
      void slotActive.offsetWidth;
      slotActive.classList.add('is-entering');
    }
    if (n <= 1) {
      slotPrev.classList.add('is-hidden');
      slotNext.classList.add('is-hidden');
      prevBtn.style.display = 'none';
      nextBtn.style.display = 'none';
    } else if (n === 2) {
      var other = items[(idx + 1) % 2];
      slotPrev.classList.add('is-hidden');
      slotNext.classList.remove('is-hidden');
      slotNext.innerHTML = cardHTML(other, false);
    } else {
      slotPrev.classList.remove('is-hidden');
      slotNext.classList.remove('is-hidden');
      slotPrev.innerHTML = cardHTML(items[(idx - 1 + n) % n], false);
      slotNext.innerHTML = cardHTML(items[(idx + 1) % n], false);
    }
    renderControls();
  }

  function goTo(newIdx){
    var n = items.length;
    idx = ((newIdx % n) + n) % n;
    elapsed = 0;
    render(true);
  }
  function step(delta){ goTo(idx + delta); }

  prevBtn.onclick = function(){ step(-1); };
  nextBtn.onclick = function(){ step(1); };
  slotPrev.onclick = function(){ step(-1); };
  slotNext.onclick = function(){ step(1); };
  if (playBtn) playBtn.onclick = function(){ paused = !paused; renderControls(); };

  stageWrap.addEventListener('mouseenter', function(){ hovered = true; });
  stageWrap.addEventListener('mouseleave', function(){ hovered = false; });

  var touchX = 0;
  stageWrap.addEventListener('touchstart', function(e){
    hovered = true;
    touchX = e.touches && e.touches[0] ? e.touches[0].clientX : 0;
  }, { passive: true });
  stageWrap.addEventListener('touchend', function(e){
    hovered = false;
    var endX = e.changedTouches && e.changedTouches[0] ? e.changedTouches[0].clientX : 0;
    if (Math.abs(endX - touchX) > 45) step(endX < touchX ? 1 : -1);
  }, { passive: true });

  if (searchInput && resultsWrap) {
    searchInput.addEventListener('input', function(){
      var q = this.value.trim().toLowerCase();
      resultsWrap.innerHTML = '';
      if (!q) return;
      var found = [];
      for (var i = 0; i < items.length; i++) {
        var hay = ((items[i].name || '') + ' ' + (items[i].role || '') + ' ' + (items[i].badge || '')).toLowerCase();
        if (hay.indexOf(q) !== -1) found.push({ idx: i, item: items[i] });
        if (found.length >= 8) break;
      }
      found.forEach(function(entry){
        var chip = document.createElement('button');
        chip.type = 'button';
        chip.className = 'eli-fac-res-chip';
        chip.textContent = entry.item.name;
        chip.onclick = function(){
          goTo(entry.idx);
          searchInput.value = '';
          resultsWrap.innerHTML = '';
        };
        resultsWrap.appendChild(chip);
      });
    });
  }

  function tickLoop(ts){
    if (!lastTs) lastTs = ts;
    var dt = ts - lastTs;
    lastTs = ts;
    if (items.length > 1 && !paused && !hovered && !document.hidden) {
      elapsed += dt;
      if (elapsed >= DURATION) {
        elapsed = 0;
        idx = (idx + 1) % items.length;
        render(true);
      }
    }
    var bar = document.getElementById('eliFacBarFill');
    if (bar) bar.style.width = Math.min(100, (elapsed / DURATION) * 100) + '%';
    requestAnimationFrame(tickLoop);
  }

  render(false);
  requestAnimationFrame(tickLoop);
  new MutationObserver(function(){ render(false); }).observe(document.documentElement, {
    attributes: true, attributeFilter: ['lang', 'dir', 'data-theme']
  });
})();
</script>
<style>
  .eli-orbit-wrap{position:relative;max-width:1040px;margin:18px auto 0;height:400px;display:flex;align-items:center;justify-content:center;perspective:1200px;overflow:hidden}
  .eli-orbit-stage{position:relative;width:100%;height:100%;display:flex;align-items:center;justify-content:center}
  .eli-teacher-card{position:absolute;width:min(370px,84vw);padding:30px 26px;border-radius:24px;background:#ffffff;border:1.5px solid #e6d8f7;box-shadow:0 18px 40px rgba(46,16,101,0.12);text-align:center;transition:transform 0.65s cubic-bezier(0.22,1,0.36,1),opacity 0.65s ease,filter 0.65s ease;cursor:pointer;user-select:none}
  .eli-teacher-avatar-ring{width:112px;height:112px;margin:0 auto 16px;padding:4px;border-radius:50%;background:linear-gradient(135deg,#60318b,#facc15);box-shadow:0 8px 20px rgba(96,49,139,0.22)}
  .eli-teacher-avatar-ring img{width:100%;height:100%;object-fit:cover;border-radius:50%;display:block;background:#f3e8ff}
  .eli-teacher-exp{display:inline-block;padding:5px 12px;border-radius:999px;background:#fef9c3;color:#854d0e;font-size:11px;font-weight:800;letter-spacing:0.4px;margin-bottom:10px}
  .eli-teacher-card h3{margin:0 0 4px;font-size:20px;font-weight:800;color:#2e1065}
  .eli-teacher-role{margin:0 0 10px;font-size:13px;font-weight:700;color:#60318b}
  .eli-teacher-bio{margin:0;font-size:13.5px;line-height:1.55;color:#5b4d6e}
  .eli-orbit-nav{position:absolute;top:50%;transform:translateY(-50%);z-index:20;width:42px;height:42px;border-radius:50%;border:1px solid #dfd0f2;background:rgba(255,255,255,0.92);color:#2e1065;font-size:24px;font-weight:800;line-height:1;cursor:pointer;box-shadow:0 6px 18px rgba(46,16,101,0.12);transition:transform 0.2s,background 0.2s}
  .eli-orbit-nav:hover{background:#facc15;transform:translateY(-50%) scale(1.08)}
  .eli-orbit-prev{left:8px}.eli-orbit-next{right:8px}
  .eli-orbit-dots{display:flex;justify-content:center;gap:8px;margin-top:10px}
  .eli-orbit-dots button{width:9px;height:9px;border-radius:999px;border:0;background:#d8c7ee;cursor:pointer;transition:width 0.3s,background 0.3s;padding:0}
  .eli-orbit-dots button.active{width:26px;background:#60318b}
</style>
<script>
(function(){
  if (window.__eliOrbitInit) return;
  window.__eliOrbitInit = true;
  const cards = Array.from(document.querySelectorAll('#eliOrbitStage .eli-teacher-card'));
  const dotsWrap = document.getElementById('eliOrbitDots');
  const wrap = document.getElementById('eliOrbitWrap');
  if (!cards.length || !dotsWrap) return;
  let active = 0, timer = null;
  cards.forEach((c, i) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('aria-label', 'Instructor ' + (i + 1));
    b.onclick = () => { active = i; render(); };
    dotsWrap.appendChild(b);
    c.onclick = () => { active = i; render(); };
  });
  function render(){
    const n = cards.length;
    cards.forEach((card, i) => {
      let diff = (i - active + n) % n;
      if (diff > n / 2) diff -= n;
      if (diff === 0) {
        card.style.transform = 'translateX(0px) scale(1.06)';
        card.style.opacity = '1';
        card.style.filter = 'none';
        card.style.zIndex = '10';
        card.style.boxShadow = '0 32px 68px rgba(46,16,101,0.28), 0 0 0 2px #facc15';
      } else if (diff === 1 || diff === -1) {
        const dir = diff;
        const spread = Math.min(480, Math.max(350, Math.round(window.innerWidth * 0.33))); card.style.transform = `translateX(${dir * spread}px) scale(0.86) rotateY(${-dir * 12}deg)`;
        card.style.opacity = '0.62';
        card.style.filter = 'none';
        card.style.zIndex = '5';
        card.style.boxShadow = '0 14px 30px rgba(46,16,101,0.10)';
      } else {
        card.style.transform = 'translateX(0px) scale(0.65)';
        card.style.opacity = '0.16';
        card.style.filter = 'blur(2.5px)';
        card.style.zIndex = '1';
      }
    });
    Array.from(dotsWrap.children).forEach((d, i) => d.classList.toggle('active', i === active));
  }
  window.eliOrbitStep = function(step){ active = (active + step + cards.length) % cards.length; render(); };
  function start(){ timer = setInterval(() => window.eliOrbitStep(1), 10000); }
  function stop(){ if (timer) clearInterval(timer); }
  wrap.addEventListener('mouseenter', stop);
  wrap.addEventListener('mouseleave', start);
  render(); start();
})();
</script>
<style>
  .eli-orbit-wrap{position:relative;max-width:1040px;margin:18px auto 0;height:400px;display:flex;align-items:center;justify-content:center;perspective:1200px;overflow:hidden}
  .eli-orbit-stage{position:relative;width:100%;height:100%;display:flex;align-items:center;justify-content:center}
  .eli-teacher-card{position:absolute;width:min(370px,84vw);padding:30px 26px;border-radius:24px;background:#ffffff;border:1.5px solid #e6d8f7;box-shadow:0 18px 40px rgba(46,16,101,0.12);text-align:center;transition:transform 0.65s cubic-bezier(0.22,1,0.36,1),opacity 0.65s ease,filter 0.65s ease;cursor:pointer;user-select:none}
  .eli-teacher-avatar-ring{width:112px;height:112px;margin:0 auto 16px;padding:4px;border-radius:50%;background:linear-gradient(135deg,#60318b,#facc15);box-shadow:0 8px 20px rgba(96,49,139,0.22)}
  .eli-teacher-avatar-ring img{width:100%;height:100%;object-fit:cover;border-radius:50%;display:block;background:#f3e8ff}
  .eli-teacher-exp{display:inline-block;padding:5px 12px;border-radius:999px;background:#fef9c3;color:#854d0e;font-size:11px;font-weight:800;letter-spacing:0.4px;margin-bottom:10px}
  .eli-teacher-card h3{margin:0 0 4px;font-size:20px;font-weight:800;color:#2e1065}
  .eli-teacher-role{margin:0 0 10px;font-size:13px;font-weight:700;color:#60318b}
  .eli-teacher-bio{margin:0;font-size:13.5px;line-height:1.55;color:#5b4d6e}
  .eli-orbit-nav{position:absolute;top:50%;transform:translateY(-50%);z-index:20;width:42px;height:42px;border-radius:50%;border:1px solid #dfd0f2;background:rgba(255,255,255,0.92);color:#2e1065;font-size:24px;font-weight:800;line-height:1;cursor:pointer;box-shadow:0 6px 18px rgba(46,16,101,0.12);transition:transform 0.2s,background 0.2s}
  .eli-orbit-nav:hover{background:#facc15;transform:translateY(-50%) scale(1.08)}
  .eli-orbit-prev{left:8px}.eli-orbit-next{right:8px}
  .eli-orbit-dots{display:flex;justify-content:center;gap:8px;margin-top:10px}
  .eli-orbit-dots button{width:9px;height:9px;border-radius:999px;border:0;background:#d8c7ee;cursor:pointer;transition:width 0.3s,background 0.3s;padding:0}
  .eli-orbit-dots button.active{width:26px;background:#60318b}
</style>
<script>
(function(){
  if (window.__eliOrbitInit) return;
  window.__eliOrbitInit = true;
  const cards = Array.from(document.querySelectorAll('#eliOrbitStage .eli-teacher-card'));
  const dotsWrap = document.getElementById('eliOrbitDots');
  const wrap = document.getElementById('eliOrbitWrap');
  if (!cards.length || !dotsWrap) return;
  let active = 0, timer = null;
  cards.forEach((c, i) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('aria-label', 'Instructor ' + (i + 1));
    b.onclick = () => { active = i; render(); };
    dotsWrap.appendChild(b);
    c.onclick = () => { active = i; render(); };
  });
  function render(){
    const n = cards.length;
    cards.forEach((card, i) => {
      let diff = (i - active + n) % n;
      if (diff > n / 2) diff -= n;
      if (diff === 0) {
        card.style.transform = 'translateX(0px) scale(1.06)';
        card.style.opacity = '1';
        card.style.filter = 'none';
        card.style.zIndex = '10';
        card.style.boxShadow = '0 32px 68px rgba(46,16,101,0.28), 0 0 0 2px #facc15';
      } else if (diff === 1 || diff === -1) {
        const dir = diff;
        const spread = Math.min(480, Math.max(350, Math.round(window.innerWidth * 0.33))); card.style.transform = `translateX(${dir * spread}px) scale(0.86) rotateY(${-dir * 12}deg)`;
        card.style.opacity = '0.62';
        card.style.filter = 'none';
        card.style.zIndex = '5';
        card.style.boxShadow = '0 14px 30px rgba(46,16,101,0.10)';
      } else {
        card.style.transform = 'translateX(0px) scale(0.65)';
        card.style.opacity = '0.16';
        card.style.filter = 'blur(2.5px)';
        card.style.zIndex = '1';
      }
    });
    Array.from(dotsWrap.children).forEach((d, i) => d.classList.toggle('active', i === active));
  }
  window.eliOrbitStep = function(step){ active = (active + step + cards.length) % cards.length; render(); };
  function start(){ timer = setInterval(() => window.eliOrbitStep(1), 10000); }
  function stop(){ if (timer) clearInterval(timer); }
  wrap.addEventListener('mouseenter', stop);
  wrap.addEventListener('mouseleave', start);
  render(); start();
})();
</script>

<style>
.eli-home-section{margin:34px 0;padding:clamp(22px,4vw,42px);border:1px solid #e9def5;border-radius:26px;background:linear-gradient(135deg,#ffffff 0%,#faf6ff 60%,#f3ebff 100%);box-shadow:0 14px 38px rgba(55,24,90,.07)}
.eli-section-heading{max-width:820px;margin:0 auto 24px;text-align:center}.eli-section-heading h2{font-family:Georgia,'Times New Roman',serif;font-size:clamp(30px,4vw,44px);letter-spacing:-.6px;line-height:1.15;color:var(--purple);margin:12px 0}.eli-section-heading p{color:var(--muted);line-height:1.8;margin:0}.eli-eyebrow{display:inline-block;padding:7px 12px;border-radius:99px;background:#f0e7fb;color:#60318b;font-size:11px;font-weight:850;letter-spacing:1px;text-transform:uppercase}
.eli-why-content{max-width:1120px;margin:0 auto}.eli-why-description{text-align:center;line-height:1.8;color:var(--muted);white-space:pre-line}.eli-admin-video{position:relative;width:100%;aspect-ratio:16/9;max-height:620px;overflow:hidden;border-radius:20px;background:#160c22;box-shadow:0 14px 34px rgba(35,12,55,.17)}.eli-admin-video video,.eli-admin-video iframe{display:block;width:100%;height:100%;border:0;object-fit:contain}.eli-video-empty{padding:36px 20px;text-align:center;border:1px dashed #cbb8e3;border-radius:18px;background:#ffffffa8}.eli-video-empty p{margin:6px}.eli-offer-grid{align-items:stretch}.eli-offer-card{display:flex;flex-direction:column;align-items:flex-start;min-width:0}.eli-offer-card .btn{margin-top:auto}.homepage-course-image{width:100%;max-height:200px;object-fit:cover;border-radius:13px;margin-bottom:12px}.take-test-section #take-test{max-width:900px;margin:0 auto}.take-test-section #take-test>h2{display:none}.take-test-section .placement-test-cta{color:#60318b!important;text-decoration:none}.take-test-section .placement-test-cta:hover,.take-test-section .placement-test-cta:focus{color:#4b2375!important}
@media(max-width:760px){.eli-home-section{padding:20px;border-radius:20px}.eli-section-heading{text-align:left}.eli-admin-video{border-radius:13px}}
</style>
<style>
  /* Signature Animations for "Why Choose ELI" & "Choose Your English Learning Path" */
  .why-eli-section, .what-offer-section {
    position: relative;
    overflow: hidden;
    isolation: isolate;
  }
  .eli-ambient-orb {
    position: absolute;
    border-radius: 50%;
    filter: blur(55px);
    opacity: 0.35;
    pointer-events: none;
    z-index: -1;
    animation: eliOrbFloat 9s ease-in-out infinite alternate;
  }
  .eli-ambient-orb.orb-1 {
    width: 280px; height: 280px;
    top: -80px; left: -60px;
    background: radial-gradient(circle, #b589f7, transparent 70%);
  }
  .eli-ambient-orb.orb-2 {
    width: 320px; height: 320px;
    bottom: -100px; right: -70px;
    background: radial-gradient(circle, #ffde00, transparent 70%);
    animation-delay: -4s;
  }
  .eli-ambient-orb.orb-3 {
    width: 360px; height: 360px;
    top: -120px; right: 8%;
    background: radial-gradient(circle, #a875eb, rgba(255, 222, 0, 0.35), transparent 72%);
  }
  @keyframes eliOrbFloat {
    0% { transform: translate3d(0, 0, 0) scale(1); }
    100% { transform: translate3d(28px, 22px, 0) scale(1.14); }
  }

  /* Animated Gold Title Underline & Pulse Badge */
  .eli-pulse-badge {
    position: relative;
    box-shadow: 0 4px 16px rgba(96, 49, 139, 0.14);
    animation: eliBadgePulse 3.2s ease-in-out infinite;
  }
  @keyframes eliBadgePulse {
    0%, 100% { transform: translateY(0); box-shadow: 0 4px 14px rgba(96, 49, 139, 0.14); }
    50% { transform: translateY(-3px); box-shadow: 0 8px 22px rgba(96, 49, 139, 0.26); }
  }
  .eli-title-underline {
    width: 96px;
    height: 5px;
    margin: 10px auto 16px;
    border-radius: 99px;
    background: rgba(77, 42, 135, 0.14);
    overflow: hidden;
    position: relative;
  }
  .eli-title-underline span {
    display: block;
    width: 100%;
    height: 100%;
    border-radius: 99px;
    background: linear-gradient(90deg, var(--purple), var(--yellow), var(--pink), var(--purple));
    background-size: 300% 100%;
    animation: eliUnderlineFlow 4s linear infinite;
  }
  @keyframes eliUnderlineFlow {
    0% { background-position: 0% 50%; }
    100% { background-position: 300% 50%; }
  }

  /* 4 Feature Pillars & Cinema Frame — Always 100% Visible & Fast */
  .eli-why-pillars {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 16px;
    max-width: 1120px;
    margin: 0 auto 28px;
  }
  .eli-why-pillar {
    padding: 18px 16px;
    border-radius: 20px;
    background: rgba(255, 255, 255, 0.92);
    border: 1px solid #e9def5;
    text-align: center;
    box-shadow: 0 10px 26px rgba(55, 24, 90, 0.06);
    opacity: 1 !important;
    transform: none;
    transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
  }
  .eli-why-pillar:hover {
    transform: translateY(-5px) !important;
    border-color: var(--yellow);
    box-shadow: 0 16px 32px rgba(77, 42, 135, 0.14);
  }
  .eli-why-pillar .pillar-icon {
    width: 50px;
    height: 50px;
    margin: 0 auto 10px;
    border-radius: 16px;
    display: grid;
    place-items: center;
    background: linear-gradient(135deg, #f3eafa, #fff7d1);
    font-size: 24px;
  }
  .eli-why-pillar strong {
    display: block;
    color: var(--purple-dark);
    font-size: 15px;
    margin-bottom: 4px;
  }
  .eli-why-pillar small {
    display: block;
    color: var(--muted);
    font-size: 12.5px;
    line-height: 1.45;
  }
  html[data-theme="dark"] .eli-why-pillar {
    background: #2a2137;
    border-color: #493a5d;
  }
  html[data-theme="dark"] .eli-why-pillar strong { color: #f3eaff; }
  html[data-theme="dark"] .eli-why-pillar small { color: #c9bdd8; }
  html[data-theme="dark"] .eli-why-pillar .pillar-icon { background: #44305b; }

  /* Cinema Video Frame — Always Visible Immediately */
  .eli-cinema-frame {
    opacity: 1 !important;
    transform: none !important;
    border: 2px solid rgba(255, 222, 0, 0.35);
    box-shadow: 0 18px 44px rgba(45, 16, 84, 0.18);
    transition: box-shadow 0.3s ease;
  }
  .eli-cinema-frame:hover {
    box-shadow: 0 24px 56px rgba(45, 16, 84, 0.28);
  }

  /* "Choose Your English Learning Path" Cards — Always Visible Immediately */
  .eli-home-category {
    opacity: 1 !important;
    transform: none;
    border: 2px solid rgba(255, 255, 255, 0.16);
    transition: transform 0.28s ease, box-shadow 0.28s ease, border-color 0.28s ease !important;
  }
  .eli-home-category:hover {
    transform: translateY(-6px) !important;
    border-color: var(--yellow) !important;
    box-shadow: 0 22px 46px rgba(32, 10, 58, 0.28) !important;
  }
  .eli-home-category .eli-home-tag {
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.28);
    transition: background 0.25s ease, color 0.25s ease;
  }
  .eli-home-category:hover .eli-home-tag {
    background: var(--yellow);
    color: #28104f;
  }
  .eli-home-category .eli-home-cta {
    transition: transform 0.25s ease, background 0.25s ease !important;
  }
  .eli-home-category:hover .eli-home-cta {
    transform: translateX(4px) !important;
    background: #ffffff;
    color: #28104f;
  }

  @media (max-width: 850px) {
    .eli-why-pillars { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  }
  @media (max-width: 520px) {
    .eli-why-pillars { grid-template-columns: 1fr; }
  }

/* === ELI Visual Polish v2 === */
/* 1. موازنة القسم الأول (Hero) وسحب المحتوى قليلاً لليمين بعيداً عن الحافة */
.hero, .hero-home, section.hero {
  padding-left: clamp(32px, 7vw, 110px) !important;
  padding-right: clamp(28px, 5vw, 80px) !important;
  box-sizing: border-box !important;
}
.hero-home .hero-copy {
  padding-left: clamp(8px, 2vw, 28px) !important;
}

/* 2. توحيد لون القسم التالي باللون البنفسجي المعتمد في الموقع */
.hero + section,
.hero-home + section,
.placement-banner,
.placement-promo,
.eli-placement-banner {
  background: linear-gradient(120deg, #28104f 0%, #4d2a87 100%) !important;
  color: #ffffff !important;
}

/* 3. تكبير صور الأساتذة وإعطاء قسم الـ Instructors مساحة أوسع يميناً ويساراً */
.eli-instructors-section,
.instructors-section,
.eli-teachers-section {
  width: 100% !important;
  max-width: 100% !important;
  padding-left: clamp(16px, 3vw, 48px) !important;
  padding-right: clamp(16px, 3vw, 48px) !important;
  box-sizing: border-box !important;
}
.eli-teacher-card,
.instructor-card {
  padding: clamp(18px, 2vw, 28px) !important;
}
/* avatar shape restored to original */

/* 4. تكبير فيديو Why Choose ELI ليملأ المساحة العرضية بشكل أفضل */
.why-choose video,
.why-choose iframe,
.video-wrap,
.video-wrap video,
.video-wrap iframe,
.eli-video-wrap,
.eli-video-wrap video,
.eli-video-wrap iframe {
  width: 100% !important;
  max-width: 1200px !important;
  margin-left: auto !important;
  margin-right: auto !important;
  border-radius: 20px !important;
  box-shadow: 0 20px 48px rgba(21, 7, 38, 0.25) !important;
}
.why-choose video,
.why-choose iframe,
.video-wrap video,
.video-wrap iframe,
.eli-video-wrap video,
.eli-video-wrap iframe {
  min-height: clamp(320px, 42vw, 580px) !important;
  object-fit: cover !important;
}
/* === End ELI Visual Polish v2 === */

/* === ELI Wide & Smooth Instructors Carousel === */
.eli-instructors-section,
.instructors-section,
.eli-teachers-section {
  width: 100% !important;
  max-width: 100% !important;
  padding-left: clamp(20px, 4vw, 64px) !important;
  padding-right: clamp(20px, 4vw, 64px) !important;
  box-sizing: border-box !important;
}

/* توسيع حاوية السلايدر لتستغل العرض الكامل للشاشة */
.eli-carousel,
.eli-teachers-carousel,
.eli-teachers-stage,
.instructors-carousel,
.eli-carousel-viewport {
  width: 100% !important;
  max-width: 1380px !important;
  margin-left: auto !important;
  margin-right: auto !important;
}

/* انتقال دائري أكثر سلاسة واحترافية للبطاقات */
.eli-teacher-card,
.instructor-card {
  transition:
    transform 0.65s cubic-bezier(0.22, 1, 0.36, 1),
    opacity 0.55s ease,
    filter 0.55s ease,
    box-shadow 0.55s ease !important;
  will-change: transform, opacity;
}

/* الحفاظ على الشكل البيضاوي الأصلي للصورة ومنع تداخلها مع الاسم */
.eli-teacher-card img,
.eli-teacher-avatar,
.instructor-card img {
  margin-bottom: 14px !important;
  position: relative !important;
  z-index: 1 !important;
}
.eli-teacher-card h3,
.eli-teacher-card h4,
.eli-teacher-name,
.eli-teacher-exp,
.eli-teacher-role,
.eli-teacher-bio {
  position: relative !important;
  z-index: 2 !important;
}
/* === End ELI Wide & Smooth Instructors Carousel === */

/* === ELI Full-Bleed Instructors Stage === */
.eli-teachers-section,
.eli-instructors-section,
.instructors-section {
  width: 100% !important;
  max-width: 100% !important;
  padding-left: clamp(16px, 3vw, 48px) !important;
  padding-right: clamp(16px, 3vw, 48px) !important;
  overflow: hidden !important;
}

.eli-teachers-stage,
.eli-teachers-carousel,
.eli-carousel-viewport,
.instructors-carousel {
  width: 100% !important;
  max-width: 1600px !important;
  margin-left: auto !important;
  margin-right: auto !important;
  padding-left: 0 !important;
  padding-right: 0 !important;
}

/* مباعدة البطاقات الجانبية عن البطاقة الوسطى لتظهر كلها بوضوح */
.eli-teacher-card.is-prev,
.instructor-card.is-prev {
  transform: translateX(-118%) scale(0.88) !important;
  opacity: 0.72 !important;
}
.eli-teacher-card.is-next,
.instructor-card.is-next {
  transform: translateX(118%) scale(0.88) !important;
  opacity: 0.72 !important;
}
.eli-teacher-card.is-active,
.instructor-card.is-active {
  transform: translateX(0) scale(1.04) !important;
  opacity: 1 !important;
  z-index: 5 !important;
}

/* دفع أزرار الأسهم < > نحو الأطراف */
.eli-carousel-prev,
.eli-teachers-prev {
  left: clamp(8px, 2vw, 32px) !important;
}
.eli-carousel-next,
.eli-teachers-next {
  right: clamp(8px, 2vw, 32px) !important;
}

@media (max-width: 900px) {
  .eli-teacher-card.is-prev,
  .instructor-card.is-prev {
    transform: translateX(-92%) scale(0.82) !important;
    opacity: 0.35 !important;
  }
  .eli-teacher-card.is-next,
  .instructor-card.is-next {
    transform: translateX(92%) scale(0.82) !important;
    opacity: 0.35 !important;
  }
}
/* === End ELI Full-Bleed Instructors Stage === */

/* === ELI Orbit Stage Wide Override === */
.eli-teachers-section {
  width: 100% !important;
  max-width: 100% !important;
  padding-left: clamp(12px, 2.5vw, 40px) !important;
  padding-right: clamp(12px, 2.5vw, 40px) !important;
}
#eliOrbitStage {
  width: 100% !important;
  max-width: 1520px !important;
  margin: 0 auto !important;
}
/* === End ELI Orbit Stage Wide Override === */

/* === ELI Orbit 3D Polish === */
#eliOrbitWrap {
  position: relative !important;
  width: 100% !important;
  max-width: 1480px !important;
  margin: 0 auto !important;
  padding: 36px 56px 16px !important;
  box-sizing: border-box !important;
}
#eliOrbitStage {
  perspective: 1400px !important;
  transform-style: preserve-3d !important;
  overflow: visible !important;
}
#eliOrbitWrap .eli-orbit-arrow,
#eliOrbitWrap button[onclick*="eliOrbitStep"] {
  z-index: 25 !important;
  top: 50% !important;
  transform: translateY(-50%) !important;
}
/* === End ELI Orbit 3D Polish === */

/* === ELI Campaign Countdown Spacing Fix === */
.campaign-countdown-card,
.campaign-countdown-section,
.eli-campaign-section {
  padding-left: clamp(32px, 7vw, 110px) !important;
  padding-right: clamp(28px, 5vw, 80px) !important;
  box-sizing: border-box !important;
}
/* === End ELI Campaign Countdown Spacing Fix === */

/* === ELI Orbit Sharpness & Bottom Border Fix === */
#eliOrbitWrap {
  padding: 40px 56px 32px !important;
  overflow: visible !important;
}
#eliOrbitStage {
  min-height: 410px !important;
  padding-top: 24px !important;
  padding-bottom: 44px !important;
  overflow: visible !important;
}
.eli-teacher-card {
  backface-visibility: hidden !important;
  -webkit-font-smoothing: antialiased !important;
  text-rendering: geometricPrecision !important;
}
#eliOrbitDots {
  position: relative !important;
  z-index: 30 !important;
  margin-top: 18px !important;
}
/* === End ELI Orbit Sharpness & Bottom Border Fix === */

/* === ELI Beyond Imagination Tagline Font === */
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@1,600&family=Plus+Jakarta+Sans:wght@500;600&display=swap');

.brand-sub {
  font-family: 'Cormorant Garamond', Georgia, serif !important;
  font-style: italic !important;
  font-weight: 600 !important;
  font-size: 16px !important;
  letter-spacing: 1.6px !important;
  text-transform: none !important;
  color: #fde68a !important;
  margin-top: 3px !important;
  line-height: 1.1 !important;
}
/* === End ELI Beyond Imagination Tagline Font === */

/* === ELI Wider Why Choose ELI Video === */
.why-choose .video-wrap,
.why-choose-video,
.eli-why-video,
.eli-video-wrap,
section:has(video) .video-wrap,
section:has(iframe) .video-wrap {
  width: 100% !important;
  max-width: 1380px !important;
  margin-left: auto !important;
  margin-right: auto !important;
  padding-left: clamp(12px, 2.5vw, 32px) !important;
  padding-right: clamp(12px, 2.5vw, 32px) !important;
  box-sizing: border-box !important;
}
.why-choose video,
.why-choose iframe,
.eli-video-wrap video,
.eli-video-wrap iframe,
.eli-why-video video,
.eli-why-video iframe {
  width: 100% !important;
  max-width: 1360px !important;
  aspect-ratio: 16 / 9 !important;
  height: auto !important;
  min-height: clamp(360px, 48vw, 680px) !important;
  border-radius: 22px !important;
  display: block !important;
  margin-left: auto !important;
  margin-right: auto !important;
}
/* === End ELI Wider Why Choose ELI Video === */

/* === ELI Full-Width Why Choose ELI Video v2 === */
section:has(video),
.why-choose,
.eli-why-section {
  padding-left: clamp(8px, 1.5vw, 24px) !important;
  padding-right: clamp(8px, 1.5vw, 24px) !important;
  box-sizing: border-box !important;
}

section:has(video) > div,
section:has(video) .video-wrap,
section:has(video) .eli-video-wrap,
.why-choose .video-wrap,
.eli-why-video,
.eli-video-wrap {
  width: 94vw !important;
  max-width: 1520px !important;
  margin-left: auto !important;
  margin-right: auto !important;
  padding-left: 0 !important;
  padding-right: 0 !important;
}

section:has(video) video,
.why-choose video,
.eli-video-wrap video,
.eli-why-video video,
section:has(video) iframe {
  width: 100% !important;
  max-width: 100% !important;
  height: auto !important;
  aspect-ratio: 16 / 9 !important;
  max-height: 76vh !important;
  object-fit: cover !important;
  border-radius: 20px !important;
  display: block !important;
  margin-left: auto !important;
  margin-right: auto !important;
}
/* === End ELI Full-Width Why Choose ELI Video v2 === */

/* === ELI Professional Header Polish === */
header, .site-header, .eli-header {
  display: flex !important;
  align-items: center !important;
  justify-content: space-between !important;
  gap: 24px !important;
  padding: 12px clamp(20px, 4vw, 56px) !important;
  box-sizing: border-box !important;
}

/* Keep navigation links cleanly grouped with balanced breathing room */
header nav, .site-header nav, .eli-nav, .nav-links {
  display: flex !important;
  align-items: center !important;
  gap: clamp(18px, 2.2vw, 32px) !important;
  margin-left: auto !important;
  margin-right: 12px !important;
}

header nav a, .site-header nav a, .eli-nav a, .nav-links a {
  font-size: 14.5px !important;
  font-weight: 600 !important;
  letter-spacing: 0.2px !important;
  white-space: nowrap !important;
  padding: 6px 2px !important;
  opacity: 0.92 !important;
  transition: color 0.2s ease, opacity 0.2s ease !important;
}

header nav a:hover, .site-header nav a:hover, .eli-nav a:hover {
  opacity: 1 !important;
  color: #facc15 !important;
}

/* Subtle glass-style utility bar on the far right */
.header-actions, .header-tools, .nav-actions {
  display: flex !important;
  align-items: center !important;
  gap: 10px !important;
  padding-left: 18px !important;
  border-left: 1px solid rgba(255, 255, 255, 0.16) !important;
}

/* Soften circular icon buttons (bell, search) */
.header-icon-btn,
.nav-icon-btn,
header button[aria-label*="notif" i],
header button[aria-label*="search" i] {
  width: 38px !important;
  height: 38px !important;
  border-radius: 999px !important;
  border: 1px solid rgba(255, 255, 255, 0.18) !important;
  background: rgba(255, 255, 255, 0.06) !important;
  display: inline-flex !important;
  align-items: center !important;
  justify-content: center !important;
  transition: background 0.2s ease, border-color 0.2s ease !important;
}

.header-icon-btn:hover,
.nav-icon-btn:hover,
header button[aria-label*="notif" i]:hover,
header button[aria-label*="search" i]:hover {
  background: rgba(255, 255, 255, 0.14) !important;
  border-color: rgba(250, 204, 21, 0.55) !important;
}

/* Clean, refined language toggle */
.header-lang-pill {
  height: 38px !important;
  padding: 3px !important;
  border-radius: 999px !important;
  border: 1px solid rgba(250, 204, 21, 0.45) !important;
  background: rgba(255, 255, 255, 0.06) !important;
  display: inline-flex !important;
  align-items: center !important;
  gap: 2px !important;
  box-shadow: none !important;
}

.header-lang-pill .lang-seg {
  height: 30px !important;
  padding: 0 12px !important;
  border-radius: 999px !important;
  font-size: 12.5px !important;
  font-weight: 700 !important;
  box-shadow: none !important;
}

.header-lang-pill .lang-seg.is-active {
  background: #facc15 !important;
  color: #2e1065 !important;
  box-shadow: none !important;
}

/* Sleek Profile pill */
.header-profile-btn, .profile-menu-btn, .nav-profile {
  height: 38px !important;
  padding: 0 14px 0 6px !important;
  border-radius: 999px !important;
  border: 1px solid rgba(255, 255, 255, 0.18) !important;
  background: rgba(255, 255, 255, 0.07) !important;
  display: inline-flex !important;
  align-items: center !important;
  gap: 8px !important;
}
/* === End ELI Professional Header Polish === */

/* === ELI Professional Placement Banner Polish === */
.take-test-section,
#take-test-banner,
section:has(#take-test) {
  position: relative !important;
  overflow: hidden !important;
  padding: clamp(64px, 8vw, 96px) clamp(20px, 4vw, 56px) !important;
  background:
    radial-gradient(600px circle at 50% 88%, rgba(250, 204, 21, 0.16), transparent 65%),
    radial-gradient(700px circle at 15% 15%, rgba(168, 85, 247, 0.24), transparent 60%),
    linear-gradient(125deg, #2e1065 0%, #4c1d95 52%, #6b21a8 100%) !important;
}

.take-test-section::before,
section:has(#take-test)::before {
  content: "" !important;
  position: absolute !important;
  inset: 0 !important;
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.03) 1px, transparent 1px) !important;
  background-size: 48px 48px !important;
  mask-image: radial-gradient(ellipse at center, black 40%, transparent 80%) !important;
  pointer-events: none !important;
}

.take-test-section #take-test,
.take-test-section .take-test-inner {
  position: relative !important;
  z-index: 2 !important;
  max-width: 820px !important;
  margin: 0 auto !important;
  text-align: center !important;
}

/* Headline tightening */
.take-test-section h2,
.take-test-section #take-test h2 {
  font-size: clamp(32px, 4.4vw, 54px) !important;
  line-height: 1.12 !important;
  letter-spacing: -0.02em !important;
  margin: 18px 0 14px !important;
  text-shadow: 0 6px 24px rgba(0, 0, 0, 0.25) !important;
}

/* Prevent orphan word "level." on its own line */
.take-test-section p,
.take-test-section #take-test p {
  max-width: 680px !important;
  margin: 0 auto 26px !important;
  font-size: clamp(15px, 1.35vw, 18px) !important;
  line-height: 1.6 !important;
  color: rgba(245, 238, 255, 0.88) !important;
  text-wrap: balance !important;
}

/* Frosted glass pills */
.take-test-section .pill,
.take-test-section .badge,
.take-test-section span[class*="pill"],
.take-test-section div[class*="feature"] span {
  background: rgba(255, 255, 255, 0.08) !important;
  border: 1px solid rgba(255, 255, 255, 0.18) !important;
  backdrop-filter: blur(8px) !important;
  -webkit-backdrop-filter: blur(8px) !important;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12) !important;
}

/* Crisp, elevated CTA button */
.take-test-section a.btn,
.take-test-section button.btn,
.take-test-section .eli-home-cta,
.take-test-section #take-test a {
  padding: 15px 34px !important;
  border-radius: 14px !important;
  font-size: 16px !important;
  font-weight: 800 !important;
  letter-spacing: 0.2px !important;
  background: linear-gradient(135deg, #fde047 0%, #facc15 100%) !important;
  color: #1e0a3c !important;
  box-shadow:
    0 12px 28px rgba(250, 204, 21, 0.32),
    0 2px 0 rgba(255, 255, 255, 0.45) inset !important;
  transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.22s ease !important;
}

.take-test-section a.btn:hover,
.take-test-section button.btn:hover,
.take-test-section .eli-home-cta:hover,
.take-test-section #take-test a:hover {
  transform: translateY(-2px) scale(1.02) !important;
  box-shadow:
    0 18px 36px rgba(250, 204, 21, 0.42),
    0 2px 0 rgba(255, 255, 255, 0.55) inset !important;
}
/* === End ELI Professional Placement Banner Polish === */

/* === ELI Header Utility Order & Divider Polish === */
/* Add clear breathing room + subtle vertical divider before utility buttons */
.header-actions,
.header-tools,
.nav-actions {
  display: flex !important;
  align-items: center !important;
  gap: 10px !important;
  margin-left: 16px !important;
  padding-left: 20px !important;
  border-left: 1px solid rgba(255, 255, 255, 0.18) !important;
}

/* Reorder right-side controls: Search (1) -> Lang (2) -> Bell (3) -> Profile (4) */
.header-actions button[aria-label*="search" i],
.header-actions .header-search-btn,
.header-tools .header-search-btn,
.nav-actions .header-search-btn {
  order: 1 !important;
}
.header-actions .header-lang-pill,
.header-tools .header-lang-pill,
.nav-actions .header-lang-pill {
  order: 2 !important;
}
.header-actions button[aria-label*="notif" i],
.header-actions .header-notif-btn,
.header-actions .notif-wrap,
.header-tools .notif-wrap,
.nav-actions .notif-wrap {
  order: 3 !important;
}
.header-actions .header-profile-btn,
.header-actions .profile-menu-btn,
.header-actions .nav-profile,
.header-actions .profile-wrap,
.header-tools .profile-wrap,
.nav-actions .profile-wrap {
  order: 4 !important;
}

/* Hide notification badge automatically when its count is 0 */
.notif-badge[data-count="0"],
.notification-badge[data-count="0"],
.badge[data-count="0"] {
  display: none !important;
}
/* === End ELI Header Utility Order & Divider Polish === */



/* === ELI Logo Pure Dark Mode Override === */
html[data-theme="dark"] .brand,
html[data-theme="dark"] .brand a,
html[data-theme="dark"] .brand img,
html[data-theme="dark"] .site-logo,
html[data-theme="dark"] .site-logo img,
html[data-theme="dark"] .eli-logo,
html[data-theme="dark"] .eli-logo img,
html.dark .brand,
html.dark .brand img,
html.dark img[src*="logo" i],
body.dark-mode .brand,
body.dark-mode .brand img,
body.dark-mode img[src*="logo" i],
header .brand,
header .brand a,
header .brand img,
header .brand-mark,
header .brand-logo,
header img[src*="logo" i] {
  background: transparent !important;
  background-color: transparent !important;
  background-image: none !important;
  box-shadow: none !important;
  border: 0 !important;
  padding: 0 !important;
  filter: none !important;
  -webkit-filter: none !important;
  mix-blend-mode: normal !important;
}
/* === End ELI Logo Pure Dark Mode Override === */

/* === ELI Default Dark Mode & Contrast Polish === */
html[data-theme="dark"],
html[data-theme="dark"] body {
  color-scheme: dark;
  background-color: #120624 !important;
  color: #f8f6fc !important;
}

html[data-theme="dark"] main,
html[data-theme="dark"] main > section,
html[data-theme="dark"] .page-wrap,
html[data-theme="dark"] .content-wrap {
  background-color: #120624;
  color: #f8f6fc;
}

/* Ensure headings and body text remain sharp ONLY in dark mode */
html[data-theme="dark"] h1,
html[data-theme="dark"] h2,
html[data-theme="dark"] h3,
html[data-theme="dark"] h4,
html[data-theme="dark"] h5,
html[data-theme="dark"] h6 {
  color: #f8f6fc !important;
}

html[data-theme="dark"] p,
html[data-theme="dark"] li,
html[data-theme="dark"] label,
html[data-theme="dark"] .subtitle,
html[data-theme="dark"] .section-subtitle,
html[data-theme="dark"] .lead,
html[data-theme="dark"] small {
  color: #d8ccee !important;
}

/* Darken cards ONLY in dark mode */
html[data-theme="dark"] .card,
html[data-theme="dark"] .eli-card,
html[data-theme="dark"] .eli-teacher-card,
html[data-theme="dark"] .course-card,
html[data-theme="dark"] .track-card,
html[data-theme="dark"] .feature-card,
html[data-theme="dark"] .info-card {
  background: #1d0c36 !important;
  color: #f8f6fc !important;
  border-color: rgba(255, 255, 255, 0.14) !important;
}

html[data-theme="dark"] .card h1,
html[data-theme="dark"] .card h2,
html[data-theme="dark"] .card h3,
html[data-theme="dark"] .card h4,
html[data-theme="dark"] .eli-teacher-card h3,
html[data-theme="dark"] .eli-teacher-card h4,
html[data-theme="dark"] .course-card h3,
html[data-theme="dark"] .track-card h3 {
  color: #ffffff !important;
}

html[data-theme="dark"] .card p,
html[data-theme="dark"] .eli-teacher-card p,
html[data-theme="dark"] .course-card p,
html[data-theme="dark"] .track-card p {
  color: #d8ccee !important;
}

/* Form inputs ONLY in dark mode */
html[data-theme="dark"] input,
html[data-theme="dark"] select,
html[data-theme="dark"] textarea {
  background-color: #271147 !important;
  color: #ffffff !important;
  border-color: rgba(255, 255, 255, 0.14) !important;
}

html[data-theme="dark"] input::placeholder,
html[data-theme="dark"] textarea::placeholder {
  color: rgba(216, 204, 238, 0.65) !important;
}

/* Keep links clear ONLY in dark mode */
html[data-theme="dark"] a:not(.btn):not(.eli-home-cta) {
  color: #fde68a;
}
/* === End ELI Default Dark Mode & Contrast Polish === */





/* === ELI Unified Section Accent Line === */
.eli-unified-accent-line {
  display: block;
  width: 72px;
  height: 4px;
  border-radius: 999px;
  background: linear-gradient(90deg, #facc15 0%, #f97316 52%, #ec4899 100%);
  margin: 14px auto 18px;
}
.eli-unified-accent-line.is-left {
  margin-left: 0;
  margin-right: auto;
}
/* === End ELI Unified Section Accent Line === */



/* === ELI Clean Instructor Card Colors (Light & Dark) === */
/* الوضع العادي (الفاتح - الافتراضي) */
#eliOrbitStage .eli-teacher-card h3,
#eliOrbitStage .eli-teacher-card h4 {
  color: #2e1065 !important;
}
#eliOrbitStage .eli-teacher-card .eli-teacher-role,
#eliOrbitStage .eli-teacher-card .role {
  color: #4c1d95 !important;
}
#eliOrbitStage .eli-teacher-card p,
#eliOrbitStage .eli-teacher-card .eli-teacher-bio,
#eliOrbitStage .eli-teacher-card .bio {
  color: #475569 !important;
}
#eliOrbitStage .eli-teacher-card span[class*="exp"],
#eliOrbitStage .eli-teacher-card .eli-exp-badge,
#eliOrbitStage .eli-teacher-card .badge {
  color: #2e1065 !important;
}

/* الوضع الداكن (فقط عند تفعيله يدوياً) */
html[data-theme="dark"] #eliOrbitStage .eli-teacher-card h3,
html[data-theme="dark"] #eliOrbitStage .eli-teacher-card h4 {
  color: #facc15 !important;
}
html[data-theme="dark"] #eliOrbitStage .eli-teacher-card p,
html[data-theme="dark"] #eliOrbitStage .eli-teacher-card .eli-teacher-role,
html[data-theme="dark"] #eliOrbitStage .eli-teacher-card .eli-teacher-bio,
html[data-theme="dark"] #eliOrbitStage .eli-teacher-card .role,
html[data-theme="dark"] #eliOrbitStage .eli-teacher-card .bio {
  color: #ffffff !important;
}
html[data-theme="dark"] #eliOrbitStage .eli-teacher-card span[class*="exp"],
html[data-theme="dark"] #eliOrbitStage .eli-teacher-card .eli-exp-badge,
html[data-theme="dark"] #eliOrbitStage .eli-teacher-card .badge {
  color: #2e1065 !important;
}
/* === End ELI Clean Instructor Card Colors (Light & Dark) === */

/* === ELI Floating Dark Mode Pill === */
#eliThemeFloat {
  position: fixed;
  right: 22px;
  bottom: 22px;
  z-index: 9999;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 44px;
  padding: 0 16px 0 12px;
  border-radius: 999px;
  border: 1px solid rgba(76, 29, 149, 0.22);
  background: rgba(255, 255, 255, 0.88);
  color: #2e1065;
  font-family: inherit;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  box-shadow: 0 10px 28px rgba(46, 16, 101, 0.16);
  transition: transform 0.22s ease, background 0.25s ease, color 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
}

#eliThemeFloat:hover {
  transform: translateY(-2px);
  box-shadow: 0 14px 34px rgba(46, 16, 101, 0.24);
}

#eliThemeFloat .eli-theme-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  border-radius: 999px;
  background: #f3e8ff;
  color: #4c1d95;
  transition: transform 0.4s cubic-bezier(0.22, 1, 0.36, 1), background 0.25s ease, color 0.25s ease;
}

#eliThemeFloat .eli-theme-icon svg {
  width: 15px;
  height: 15px;
}

/* Dark Mode Appearance */
html[data-theme="dark"] #eliThemeFloat {
  background: rgba(29, 12, 54, 0.88);
  color: #f8f6fc;
  border-color: rgba(250, 204, 21, 0.42);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.42), 0 0 16px rgba(250, 204, 21, 0.12);
}

html[data-theme="dark"] #eliThemeFloat .eli-theme-icon {
  background: rgba(250, 204, 21, 0.18);
  color: #facc15;
  transform: rotate(180deg);
}

@media (max-width: 640px) {
  #eliThemeFloat {
    right: 14px;
    bottom: 14px;
    height: 40px;
    padding: 0 12px 0 9px;
    font-size: 12px;
  }
}
/* === End ELI Floating Dark Mode Pill === */

/* === ELI Campaign Arabic Translation & Logo Emblem === */
.eli-campaign-logo-img {
  width: 68% !important;
  height: 68% !important;
  object-fit: contain !important;
  background: transparent !important;
  border: 0 !important;
  box-shadow: none !important;
  display: block !important;
  margin: auto !important;
  filter: drop-shadow(0 6px 18px rgba(0, 0, 0, 0.25)) !important;
}
/* === End ELI Campaign Arabic Translation & Logo Emblem === */

/* === ELI Remove Dark Background Bars Inside Instructor Cards === */
#eliOrbitStage .eli-teacher-card p,
#eliOrbitStage .eli-teacher-card .eli-teacher-role,
#eliOrbitStage .eli-teacher-card .eli-teacher-bio,
#eliOrbitStage .eli-teacher-card .role,
#eliOrbitStage .eli-teacher-card .bio,
#eliOrbitStage .eli-teacher-card div:not([class*="exp"]):not([class*="badge"]):not([class*="avatar"]):not([class*="img"]) {
  background: transparent !important;
  background-color: transparent !important;
  box-shadow: none !important;
}
/* === End ELI Remove Dark Background Bars Inside Instructor Cards === */

/* === ELI Placement Banner Color Match === */
.take-test-section,
#take-test-banner,
section:has(#take-test) {
  background:
    radial-gradient(650px circle at 50% 88%, rgba(250, 204, 21, 0.16), transparent 65%),
    radial-gradient(800px circle at 85% 20%, rgba(168, 85, 247, 0.35), transparent 60%),
    linear-gradient(125deg, #3b1373 0%, #5b21b6 55%, #7e22ce 100%) !important;
}

/* إزالة المستطيل البنفسجي الغامق خلف عنوان Take the Test */
.take-test-section h1,
.take-test-section h2,
.take-test-section #take-test h2,
.take-test-section .take-test-inner {
  background: transparent !important;
  background-color: transparent !important;
  box-shadow: none !important;
}
/* === End ELI Placement Banner Color Match === */

/* === ELI Final Polish: No Text Bars + RTL Logo Flip === */
/* إزالة أي خلفية أو إطار خلف نصوص بطاقات الأساتذة في الوضعين الفاتح والداكن */
#eliOrbitStage .eli-teacher-card p,
#eliOrbitStage .eli-teacher-card .eli-teacher-role,
#eliOrbitStage .eli-teacher-card .eli-teacher-bio,
#eliOrbitStage .eli-teacher-card .role,
#eliOrbitStage .eli-teacher-card .bio,
html[data-theme="dark"] #eliOrbitStage .eli-teacher-card p,
html[data-theme="dark"] #eliOrbitStage .eli-teacher-card .eli-teacher-role,
html[data-theme="dark"] #eliOrbitStage .eli-teacher-card .eli-teacher-bio,
html[data-theme="dark"] #eliOrbitStage .eli-teacher-card .role,
html[data-theme="dark"] #eliOrbitStage .eli-teacher-card .bio {
  background: transparent !important;
  background-color: transparent !important;
  box-shadow: none !important;
  border: 0 !important;
}

/* تحريك دائرة شعار معهد ELI إلى الجهة اليسرى عند تفعيل اللغة العربية */
section[dir="rtl"] .eli-campaign-logo-wrap,
html[dir="rtl"] .eli-campaign-logo-wrap {
  right: auto !important;
  left: 5% !important;
}
/* === End ELI Final Polish === */

/* === ELI Smooth Theme Animation on Floating Pill & Hide Profile Toggle === */
/* انتقال ناعم وأنيق للألوان عند تفعيل أو إطفاء الدارك مود */
html.eli-theme-animating,
html.eli-theme-animating body,
html.eli-theme-animating section,
html.eli-theme-animating header,
html.eli-theme-animating main,
html.eli-theme-animating .card,
html.eli-theme-animating .eli-teacher-card,
html.eli-theme-animating .course-card,
html.eli-theme-animating .track-card {
  transition: background-color 0.5s cubic-bezier(0.22, 1, 0.36, 1),
              color 0.4s ease,
              border-color 0.45s ease,
              box-shadow 0.45s ease !important;
}

/* أنيميشن نبض ودوران على الزر العائم عند الضغط */
@keyframes eliThemePop {
  0%   { transform: scale(1); }
  45%  { transform: scale(0.92); }
  80%  { transform: scale(1.06); }
  100% { transform: scale(1); }
}

#eliThemeFloat.is-animating {
  animation: eliThemePop 0.45s cubic-bezier(0.22, 1, 0.36, 1);
}

#eliThemeFloat.is-animating .eli-theme-icon {
  transform: rotate(360deg) scale(1.15) !important;
  transition: transform 0.5s cubic-bezier(0.22, 1, 0.36, 1) !important;
}

/* إخفاء أي زر دارك مود داخل قائمة البروفايل فقط */
.profile-menu [id*="theme" i],
.profile-dropdown [id*="theme" i],
.user-menu [id*="theme" i],
.dropdown-menu [id*="theme" i],
.profile-menu [class*="theme" i],
.profile-dropdown [class*="theme" i],
.user-menu [class*="theme" i],
.dropdown-menu [class*="theme" i] {
  display: none !important;
}
/* === End ELI Smooth Theme Animation === */

/* === ELI Restore Campaign Logo & Exact Purple Match === */
.eli-campaign-logo-img {
  width: 68% !important;
  height: 68% !important;
  object-fit: contain !important;
  background: transparent !important;
  border: 0 !important;
  box-shadow: none !important;
  display: block !important;
  margin: auto !important;
  filter: drop-shadow(0 6px 18px rgba(0, 0, 0, 0.25)) !important;
}

/* توحيد درجة البنفسجي مع باقي الموقع */
.eli-matched-purple-section {
  background: linear-gradient(125deg, #3b1373 0%, #5b21b6 55%, #7e22ce 100%) !important;
}
.eli-matched-purple-section h1,
.eli-matched-purple-section h2,
.eli-matched-purple-section .take-test-inner {
  background: transparent !important;
  background-color: transparent !important;
  box-shadow: none !important;
}
/* === End ELI Restore Campaign Logo & Exact Purple Match === */

/* === ELI Slow Circular Theme Reveal === */
::view-transition-old(root),
::view-transition-new(root) {
  animation: none;
  mix-blend-mode: normal;
}

::view-transition-old(root) {
  z-index: 1;
}

::view-transition-new(root) {
  z-index: 999999;
}

/* انتقال ناعم وبطيء كبديل في المتصفحات التي لا تدعم View Transitions */
html.eli-theme-animating,
html.eli-theme-animating body,
html.eli-theme-animating section,
html.eli-theme-animating header,
html.eli-theme-animating main,
html.eli-theme-animating footer,
html.eli-theme-animating .card,
html.eli-theme-animating .eli-teacher-card,
html.eli-theme-animating .course-card,
html.eli-theme-animating .track-card {
  transition: background-color 0.85s cubic-bezier(0.22, 1, 0.36, 1),
              color 0.7s ease,
              border-color 0.75s ease,
              box-shadow 0.75s ease !important;
}
/* === End ELI Slow Circular Theme Reveal === */









/* === ELI Draggable Discount Floating Bubble (Messenger-style) === */
#eliPromoBubble {
  position: fixed;
  left: 22px;
  bottom: 22px;
  z-index: 9998;
  width: 60px;
  height: 60px;
  border-radius: 999px;
  background: linear-gradient(135deg, #4c1d95 0%, #7e22ce 100%);
  border: 2px solid #facc15;
  color: #facc15;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: grab;
  user-select: none;
  touch-action: none;
  box-shadow: 0 10px 28px rgba(76, 29, 149, 0.42), 0 0 0 0 rgba(250, 204, 21, 0.55);
  animation: eliPromoPulse 2.4s infinite;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

#eliPromoBubble:active {
  cursor: grabbing;
  transform: scale(0.95);
}

#eliPromoBubble svg {
  width: 26px;
  height: 26px;
  pointer-events: none;
}

@keyframes eliPromoPulse {
  0%   { box-shadow: 0 10px 28px rgba(76, 29, 149, 0.42), 0 0 0 0 rgba(250, 204, 21, 0.55); }
  70%  { box-shadow: 0 10px 28px rgba(76, 29, 149, 0.42), 0 0 0 14px rgba(250, 204, 21, 0); }
  100% { box-shadow: 0 10px 28px rgba(76, 29, 149, 0.42), 0 0 0 0 rgba(250, 204, 21, 0); }
}

/* شارة % الصغيرة فوق الفقاعة */
#eliPromoBubble .eli-promo-badge {
  position: absolute;
  top: -4px;
  right: -4px;
  background: #facc15;
  color: #2e1065;
  font-size: 11px;
  font-weight: 900;
  width: 22px;
  height: 22px;
  border-radius: 999px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.25);
  pointer-events: none;
}

/* زر الإغلاق الصغير */
#eliPromoBubble .eli-promo-close {
  position: absolute;
  top: -6px;
  left: -6px;
  width: 20px;
  height: 20px;
  border-radius: 999px;
  border: 1px solid rgba(255,255,255,0.4);
  background: #1e1b4b;
  color: #ffffff;
  font-size: 12px;
  line-height: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  padding: 0;
}

/* البطاقة المنبثقة عند الضغط */
#eliPromoCard {
  position: fixed;
  left: 22px;
  bottom: 94px;
  z-index: 9999;
  width: 280px;
  border-radius: 18px;
  padding: 18px;
  background: rgba(255, 255, 255, 0.96);
  border: 1px solid rgba(76, 29, 149, 0.2);
  box-shadow: 0 18px 42px rgba(46, 16, 101, 0.22);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  color: #1e1b4b;
  display: none;
  animation: eliPromoCardIn 0.25s cubic-bezier(0.22, 1, 0.36, 1);
}

#eliPromoCard.is-open {
  display: block;
}

html[data-theme="dark"] #eliPromoCard {
  background: rgba(29, 12, 54, 0.95);
  border-color: rgba(250, 204, 21, 0.35);
  color: #f8fafc;
}

@keyframes eliPromoCardIn {
  from { opacity: 0; transform: translateY(10px) scale(0.95); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

#eliPromoCard h4 {
  margin: 0 0 6px;
  font-size: 16px;
  font-weight: 800;
  color: #4c1d95;
}

html[data-theme="dark"] #eliPromoCard h4 {
  color: #facc15;
}

#eliPromoCard p {
  margin: 0 0 12px;
  font-size: 13px;
  line-height: 1.5;
  opacity: 0.88;
}

#eliPromoCard .eli-promo-cta {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 38px;
  border-radius: 10px;
  background: linear-gradient(135deg, #facc15 0%, #eab308 100%);
  color: #2e1065;
  font-weight: 800;
  font-size: 13px;
  text-decoration: none;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

#eliPromoCard .eli-promo-cta:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 16px rgba(250, 204, 21, 0.35);
}

@media (max-width: 640px) {
  #eliPromoBubble {
    width: 52px;
    height: 52px;
    left: 14px;
    bottom: 14px;
  }
  #eliPromoCard {
    left: 14px;
    bottom: 76px;
    width: calc(100vw - 28px);
    max-width: 280px;
  }
}
/* === End ELI Draggable Discount Floating Bubble === */



/* === ELI Gentle Float + Pin for Promo Bubble === */
@keyframes eliPromoGentleFloat {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50%      { transform: translateY(-7px) rotate(3deg); }
}

#eliPromoBubble {
  animation: eliPromoGentleFloat 4.2s ease-in-out infinite, eliPromoPulse 3.2s infinite !important;
}

/* إيقاف الحركة عند تمرير الفأرة أو السحب أو التثبيت */
#eliPromoBubble:hover,
#eliPromoBubble.is-dragging,
#eliPromoBubble.is-pinned {
  animation: none !important;
}

/* زر التثبيت الصغير (Pin) */
#eliPromoBubble .eli-promo-pin {
  position: absolute;
  bottom: -6px;
  right: -6px;
  width: 22px;
  height: 22px;
  border-radius: 999px;
  border: 1px solid rgba(250, 204, 21, 0.55);
  background: #2e1065;
  color: #facc15;
  font-size: 11px;
  line-height: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  padding: 0;
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.25);
  transition: background 0.2s ease, transform 0.2s ease;
}

#eliPromoBubble .eli-promo-pin:hover {
  transform: scale(1.1);
}

#eliPromoBubble.is-pinned .eli-promo-pin {
  background: #facc15;
  color: #2e1065;
  border-color: #2e1065;
}
/* === End ELI Gentle Float + Pin for Promo Bubble === */

/* === ELI Fix: Larger Floating Buttons (Mobile & Desktop) === */
#eliThemeFloat {
  min-width: 108px !important;
  height: 48px !important;
  padding: 0 18px !important;
  font-size: 15px !important;
  font-weight: 700 !important;
  border-radius: 999px !important;
  box-shadow: 0 10px 28px rgba(46, 16, 101, 0.28) !important;
}

#eliThemeFloat svg,
#eliThemeFloat .eli-theme-icon {
  width: 20px !important;
  height: 20px !important;
  font-size: 19px !important;
}

#eliPromoBubble {
  width: 72px !important;
  height: 72px !important;
  border-width: 2.5px !important;
}

#eliPromoBubble svg {
  width: 32px !important;
  height: 32px !important;
}

#eliPromoBubble .eli-promo-badge {
  width: 26px !important;
  height: 26px !important;
  font-size: 13px !important;
  top: -5px !important;
  right: -5px !important;
}

#eliPromoBubble .eli-promo-close {
  width: 24px !important;
  height: 24px !important;
  font-size: 14px !important;
  top: -6px !important;
  left: -6px !important;
}

#eliPromoBubble .eli-promo-pin {
  width: 26px !important;
  height: 26px !important;
  font-size: 13px !important;
  bottom: -6px !important;
  right: -6px !important;
}

@media (max-width: 640px) {
  #eliThemeFloat {
    min-width: 104px !important;
    height: 48px !important;
    padding: 0 16px !important;
    font-size: 14.5px !important;
    right: 16px !important;
    bottom: 18px !important;
  }

  #eliPromoBubble {
    width: 66px !important;
    height: 66px !important;
    left: 16px !important;
    bottom: 18px !important;
  }

  #eliPromoBubble svg {
    width: 30px !important;
    height: 30px !important;
  }
}
/* === End ELI Fix: Larger Floating Buttons === */




</style>
"""