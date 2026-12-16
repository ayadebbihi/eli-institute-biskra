"""HTTP routes for the ELI placement test.

Handlers use shared configuration and helpers from :mod:`eli_app.core`.
"""

from .core import *  # noqa: F401,F403 - shared Flask app and helpers


@app.route("/start", methods=["POST"])
def start_test():
    student_id = session.get("student_account_id")
    category = request.form.get("category", "").strip()
    if category not in CATEGORIES:
        flash("Please choose one of the three test categories.")
        return redirect(url_for("placement_test_page"))

    full_name = "Placement Test Student"
    phone = ""
    with get_db() as conn:
        if not is_admin_tester():
            attempts = get_user_test_attempts(conn, category=category)
            if len(attempts) >= MAX_TEST_ATTEMPTS:
                session.pop("student_token", None)
                return redirect(url_for("placement_test_page", category=category))
        if student_id:
            account = conn.execute("SELECT * FROM student_accounts WHERE id=?", (student_id,)).fetchone()
            if account:
                full_name = account["full_name"]
                phone = account["phone"] or ""
            else:
                session.pop("student_account_id", None)
                student_id = None

    selected_course_type = session.get("course_type", "in-class")
    if selected_course_type not in {"in-class", "live", "online"}:
        selected_course_type = "in-class"
    selected_schedule_kind = session.get("schedule_kind", "group")
    if selected_schedule_kind not in {"individual", "group"}:
        selected_schedule_kind = "group"
    session["course_type"] = selected_course_type
    session["schedule_kind"] = selected_schedule_kind
    if not session.get("custom_course_card_id"):
        session["selected_course_category_key"] = category
    session["course_category"] = session.get("selected_course_category_key") or category
    student_token = secrets.token_urlsafe(32)
    now = datetime.now()
    now_text = now.strftime("%Y-%m-%d %H:%M:%S")
    expired_before = (now - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")
    with get_db() as conn:
        conn.execute("DELETE FROM pending_students WHERE created_at < ?", (expired_before,))
        conn.execute("""INSERT INTO pending_students
            (token,full_name,phone,education_level,category,created_at,student_account_id)
            VALUES(?,?,?,?,?,?,?)""", (student_token, full_name, phone, "Not provided", category, now_text, student_id))
        conn.commit()
    session["student_token"] = student_token
    return redirect(url_for("test"))


@app.route("/test", methods=["GET"])
def test():
    student_token = session.get("student_token")
    if not student_token:
        flash("Please choose your test category to begin.")
        return redirect(url_for("placement_test_page", category=session.get("course_category", "")))

    expired_before = (datetime.now() - timedelta(hours=2)).strftime(
        "%Y-%m-%d %H:%M:%S"
    )
    with get_db() as conn:
        student_row = conn.execute("""
            SELECT full_name, phone, education_level, category, student_account_id
            FROM pending_students
            WHERE token = ? AND created_at >= ?
        """, (student_token, expired_before)).fetchone()

    if not student_row:
        session.pop("student_token", None)
        flash("Your test session expired. Please choose your category again.")
        return redirect(url_for("placement_test_page", category=session.get("course_category", "")))

    student = dict(student_row)
    category = student["category"]
    if not is_admin_tester():
        with get_db() as conn:
            attempts = get_user_test_attempts(conn, category=category)
        if len(attempts) >= MAX_TEST_ATTEMPTS:
            session.pop("student_token", None)
            return redirect(url_for("placement_test_page", category=category))
    remaining_seconds = 0
    questions = get_questions(category)
    info = get_all_categories().get(category, CATEGORIES[category])
    speaking_settings = get_speaking_settings(category)

    content = render_template_string("""
    <style>
      .audio-player{display:flex;align-items:center;gap:14px;margin:16px 0 8px;padding:17px;border:1px solid #e9def7;border-radius:20px;background:linear-gradient(135deg,#fff 0%,#fbf8ff 100%);box-shadow:0 8px 24px rgba(55,24,90,.06)}
      .audio-player-icon{width:50px;height:50px;flex:0 0 50px;display:grid;place-items:center;border-radius:16px;background:#efe5fb;color:#60318b}
      .audio-player-main{min-width:0;flex:1}.audio-player-main strong{display:block;color:#32164f;font-size:14px}.audio-player-subtitle{display:block;margin-top:3px;color:#777083;font-size:12px;line-height:1.5}
      .audio-progress-track{height:5px;margin:11px 0 8px;overflow:hidden;border-radius:99px;background:#e9e0f2}.audio-progress-fill{display:block;width:0;height:100%;border-radius:99px;background:linear-gradient(90deg,#60318b,#a47ad0);transition:width .2s}
      .audio-player .listening-status{font-size:11px;line-height:1.5;margin:0;color:#756b82}.audio-player-actions{display:flex;align-items:center;gap:7px}
      .audio-control{width:42px;height:42px;flex:0 0 42px;display:grid;place-items:center;border:1px solid #e4d7f3;border-radius:50%;background:#fff;color:#60318b;cursor:pointer;transition:transform .15s,background .15s}.audio-control:hover:not(:disabled){transform:translateY(-1px);background:#f3ebfc}.audio-control:disabled{opacity:.35;cursor:not-allowed}.audio-control:first-child{background:#60318b;color:#fff;border-color:#60318b}.audio-control:first-child:hover:not(:disabled){background:#4a216f}
      @media(max-width:520px){.audio-player{gap:10px;padding:13px}.audio-player-icon{width:40px;height:40px;flex-basis:40px;border-radius:13px}.audio-player-actions{gap:5px}.audio-control{width:36px;height:36px;flex-basis:36px}}
      .speaking-panel{margin:14px 0;padding:22px;border:1px solid #e8def5;border-radius:22px;background:linear-gradient(135deg,#fff 0%,#fbf8ff 100%);box-shadow:0 10px 28px rgba(55,24,90,.06)}
      .speaking-transcript-box{margin-top:16px;padding:16px 18px;border:1px solid #e7dff0;border-radius:15px;background:#fff;color:#332640;line-height:1.8;min-height:66px;overflow-wrap:anywhere}
      .speaking-button,.speaking-stop{border-radius:13px!important;min-height:44px;padding:11px 18px!important}
    </style>
    <section class="hero">
      <div class="kicker">{{ info.name }} · {{ info.age }}</div>
      <h1>Let's find your level.</h1>
      <p>Complete the sections at your own pace. Answer as carefully as you can.</p>

      <div class="progress-wrap">
        <div class="progress-bar" id="progress" style="width:0%"></div>
      </div>

      <p id="progress-text" class="muted" style="color:#eee7fa">
        0 of {{ questions|length }} answered
      </p>
    </section>

    <section class="card" style="padding:clamp(18px,3vw,34px);">
      <div class="quiz-heading">
        <div class="info-icon" style="margin:0;background:var(--yellow);color:var(--purple-dark);">✦</div>
        <div><h2>Placement Test</h2><p class="muted" style="margin:4px 0 0;">A little step towards your English level.</p></div>
      </div>
      <div class="quiz-meta">
        <span class="pill">{{ questions|length }} Questions</span>
        <span class="pill">{{ info.name }}</span>
      </div>
      <p class="muted quiz-intro">Student: <strong>{{ student["full_name"] }}</strong> · Choose an answer for each question. Unanswered questions count as incorrect.</p>

      <form method="post" action="{{ url_for('submit_test') }}" id="quiz-form" novalidate>
        <input type="hidden" name="_csrf_token" value="{{ csrf_token_value }}">

        {% set listen_counter = namespace(value=0) %}
        {% for q in questions %}
          {% set q_index = loop.index0 %}
          <div class="quiz-card question" data-page="{{ q_index // 10 }}" style="{% if q_index >= 10 %}display:none;{% endif %}">
            {% set clean_q_title, q_picture_url = extract_q_img(q[0]) %}
            <div class="question-title">
              <span class="question-number">{{ "%02d"|format(loop.index) }}</span>
              <h3>{{ clean_q_title | replace('[Grammar] ', '') | replace('[Vocabulary] ', '') | replace('[Reading] ', '') | replace('[Listening] ', '') | replace('[Speaking] ', '') }}</h3>
            </div>
            {% if q_picture_url %}
              <div style="margin:12px 0 16px;padding:14px;border-radius:18px;background:linear-gradient(180deg,#ffffff 0%,#faf7ff 100%);border:1.5px solid #e3d5f4;text-align:center;box-shadow:0 8px 22px rgba(40,16,79,0.06)">
                <img src="{{ q_picture_url }}" alt="Question picture" style="display:inline-block;max-width:260px;max-height:170px;width:auto;height:auto;border-radius:14px;object-fit:contain">
              </div>
            {% endif %}
            {% if q[0].startswith('[Speaking]') %}
              <div class="speaking-panel">
                <p class="muted" style="margin:0 0 16px;line-height:1.7;">Speak naturally in English for up to five minutes. Your answer will appear below as text.</p>
                <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;">
                  <button type="button" class="btn btn-purple speaking-button" id="speaking-start"><span aria-hidden="true">🎙</span> Start speaking</button>
                  <button type="button" class="btn speaking-stop" id="speaking-stop" style="display:none;">■ Stop recording</button>
                </div>
                <p class="muted speaking-status" id="speaking-status" aria-live="polite" style="margin:12px 0 0;font-size:13px;">Use Microsoft Edge or Google Chrome and allow microphone access.</p>
                <div style="margin-top:18px;font-size:13px;font-weight:750;color:#4b3264;">Your answer</div>
                <div class="speaking-transcript-box" id="speaking-transcript" aria-live="polite">Your spoken words will appear here…</div>
                <input type="hidden" name="speaking_transcript" id="speaking-transcript-input" value="">
              </div>
            {% elif q[0].startswith('[Listening]') %}
              {% set listen_index = listen_counter.value %}
              {% set listen_counter.value = listen_counter.value + 1 %}
              {% set audio_file = get_audio(category, listen_index) %}
              {% if audio_file %}
                <div class="eli-listening-box" style="margin:14px 0 18px;padding:18px;border:1.5px solid #e3d5f4;border-radius:18px;background:linear-gradient(180deg,#ffffff 0%,#faf7ff 100%);box-shadow:0 8px 22px rgba(40,16,79,0.06)">
                  <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px">
                    <label style="font-weight:900;color:var(--purple);font-size:14.5px;margin:0">🎧 Listening recording {{ listen_index + 1 }}</label>
                    <span class="pill" style="background:#f3ebfc;color:#47257A;font-size:11.5px;font-weight:850">Speed &amp; Accent Controls Ready</span>
                  </div>
                  <audio class="eli-limited-listening-audio" data-listen-key="{{ student_token }}-{{ category }}-{{ listen_index }}" controls preload="metadata" style="display:block;width:100%" src="{{ url_for('listening_audio', category=category, position=listen_index) }}">Your browser does not support audio playback.</audio>

                  <!-- Speed & 3-Accent Voice Controls for Test Takers -->
                  <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-top:12px;padding:10px 12px;border-radius:13px;background:#f5effd;border:1px solid #dfd0f2">
                    <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
                      <span style="font-size:11.5px;font-weight:900;color:#47257A">⚡ Speed:</span>
                      {% for spd, spd_lbl in [('0.75', '0.75×'), ('1.0', '1.0×'), ('1.25', '1.25×'), ('1.5', '1.5×')] %}
                        <button type="button" class="eli-speed-btn {{ 'is-active' if spd == '1.0' else '' }}" data-speed="{{ spd }}" onclick="window.eliSetListeningSpeed && window.eliSetListeningSpeed(this, {{ spd }})" style="padding:5px 10px;border-radius:999px;border:1px solid #cbb6e8;background:{{ '#28104f' if spd == '1.0' else '#ffffff' }};color:{{ '#ffde00' if spd == '1.0' else '#47257A' }};font-size:11.5px;font-weight:850;cursor:pointer">{{ spd_lbl }}</button>
                      {% endfor %}
                    </div>
                    <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
                      <span style="font-size:11.5px;font-weight:900;color:#47257A">🌍 Accent:</span>
                      <button type="button" class="eli-accent-btn is-active" data-accent="uk" onclick="window.eliSetListeningAccent && window.eliSetListeningAccent(this, 'uk')" style="padding:5px 10px;border-radius:999px;border:1px solid #cbb6e8;background:#28104f;color:#ffde00;font-size:11.5px;font-weight:850;cursor:pointer">🇬🇧 British</button>
                      <button type="button" class="eli-accent-btn" data-accent="us" onclick="window.eliSetListeningAccent && window.eliSetListeningAccent(this, 'us')" style="padding:5px 10px;border-radius:999px;border:1px solid #cbb6e8;background:#ffffff;color:#47257A;font-size:11.5px;font-weight:850;cursor:pointer">🇺🇸 American</button>
                      <button type="button" class="eli-accent-btn" data-accent="au" onclick="window.eliSetListeningAccent && window.eliSetListeningAccent(this, 'au')" style="padding:5px 10px;border-radius:999px;border:1px solid #cbb6e8;background:#ffffff;color:#47257A;font-size:11.5px;font-weight:850;cursor:pointer">🇦🇺 Australian</button>
                    </div>
                  </div>
                  <p class="muted listening-playback-status" aria-live="polite" style="font-size:12px;margin:9px 0 0">You may listen to this recording twice.</p>
                </div>
              {% else %}
                <p class="flash">The listening recording for this question has not been uploaded yet. Please notify the institute.</p>
              {% endif %}
            {% endif %}
            {% if not q[0].startswith('[Speaking]') %}
            <div class="options-list">
            {% for option in q[1] %}
              {% set option_index = loop.index0 %}
              <label class="option">
                <input type="radio" name="q{{ q_index }}" value="{{ option_index }}">
                <span>{{ option }}</span>
              </label>
            {% endfor %}
            </div>
            {% endif %}
          </div>
        {% endfor %}

        <div class="quiz-navigation" style="display:flex;gap:12px;justify-content:space-between;margin-top:24px;flex-wrap:wrap">
          <button class="btn btn-purple" type="button" id="prev-page" style="display:none">← Previous</button>
          <button class="btn btn-purple" type="button" id="next-page">Next 10 Questions →</button>
          <button class="btn btn-purple full quiz-submit" type="submit" id="submit-test" style="display:none">Submit My Answers ✓</button>
        </div>
      </form>
    </section>

    <script>
    const form = document.getElementById('quiz-form');
    const total = {{ questions|length }};
    const pageSize = 10;
    const pageCount = Math.max(1, Math.ceil(total / pageSize));
    const progress = document.getElementById('progress');
    const progressText = document.getElementById('progress-text');
    const questionCards = Array.from(form.querySelectorAll('.question'));
    const prevButton = document.getElementById('prev-page');
    const nextButton = document.getElementById('next-page');
    const submitButton = document.getElementById('submit-test');
    let currentPage = 0;

    function showPage(page) {
      currentPage = Math.max(0, Math.min(page, pageCount - 1));
      questionCards.forEach(card => {
        card.style.display = Number(card.dataset.page) === currentPage ? '' : 'none';
      });
      prevButton.style.display = currentPage === 0 ? 'none' : '';
      nextButton.style.display = currentPage >= pageCount - 1 ? 'none' : '';
      submitButton.style.display = currentPage >= pageCount - 1 ? '' : 'none';
      nextButton.textContent = currentPage + 1 < pageCount
        ? 'Next Questions (' + Math.min(total, (currentPage + 1) * pageSize + 1) + '–' + Math.min(total, (currentPage + 2) * pageSize) + ') →'
        : 'Next →';
      window.scrollTo({top: 0, behavior: 'smooth'});
    }
    nextButton.addEventListener('click', () => showPage(currentPage + 1));
    prevButton.addEventListener('click', () => showPage(currentPage - 1));

    function updateProgress() {
      let answered = 0;
      for (let i = 0; i < total; i++) {
        if (form.querySelector('input[name="q' + i + '"]:checked')) answered++;
      }
      if ((document.getElementById('speaking-transcript-input')?.value || '').trim()) answered++;
      answered = Math.min(answered, total);
      progress.style.width = (total ? answered / total * 100 : 0) + '%';
      progressText.textContent = answered + ' of ' + total + ' answered';
    }
    form.addEventListener('change', updateProgress);
    updateProgress();
    showPage(0);

    // Real-time Speed (0.75x - 1.5x) & 3-Accent Acoustic Filter (British UK / American US / Australian AU)
    const eliAudioPipelines = new WeakMap();
    function ensureAccentPipeline(audioEl) {
      if (eliAudioPipelines.has(audioEl)) return eliAudioPipelines.get(audioEl);
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return null;
      try {
        const ctx = new AudioCtx();
        const src = ctx.createMediaElementSource(audioEl);
        const lowShelf = ctx.createBiquadFilter();
        lowShelf.type = 'lowshelf';
        lowShelf.frequency.value = 260;

        const midPeak = ctx.createBiquadFilter();
        midPeak.type = 'peaking';
        midPeak.frequency.value = 2100;
        midPeak.Q.value = 1.4;

        const highShelf = ctx.createBiquadFilter();
        highShelf.type = 'highshelf';
        highShelf.frequency.value = 4200;

        src.connect(lowShelf);
        lowShelf.connect(midPeak);
        midPeak.connect(highShelf);
        highShelf.connect(ctx.destination);

        const pipe = { ctx, lowShelf, midPeak, highShelf, speed: 1.0, accent: 'uk' };
        eliAudioPipelines.set(audioEl, pipe);
        return pipe;
      } catch (e) {
        return null;
      }
    }

    function applySpeedAndAccent(audioEl, speedVal, accentVal) {
      const pipe = ensureAccentPipeline(audioEl);
      const spd = Number(speedVal || (pipe ? pipe.speed : 1.0) || 1.0);
      const acc = accentVal || (pipe ? pipe.accent : 'uk') || 'uk';
      if (pipe) {
        pipe.speed = spd;
        pipe.accent = acc;
        if (pipe.ctx.state === 'suspended') pipe.ctx.resume().catch(() => {});
        if (acc === 'uk') {
          pipe.lowShelf.gain.value = 1.5;
          pipe.midPeak.frequency.value = 2400;
          pipe.midPeak.gain.value = 2.2;
          pipe.highShelf.gain.value = 3.5;
          audioEl.playbackRate = spd;
        } else if (acc === 'us') {
          pipe.lowShelf.gain.value = 4.2;
          pipe.midPeak.frequency.value = 1450;
          pipe.midPeak.gain.value = 2.8;
          pipe.highShelf.gain.value = -1.5;
          audioEl.playbackRate = spd * 0.985;
        } else if (acc === 'au') {
          pipe.lowShelf.gain.value = -1.8;
          pipe.midPeak.frequency.value = 2950;
          pipe.midPeak.gain.value = 4.2;
          pipe.highShelf.gain.value = 4.5;
          audioEl.playbackRate = spd * 1.02;
        }
      } else {
        audioEl.playbackRate = spd;
      }
      audioEl.dataset.eliSpeed = String(spd);
      audioEl.dataset.eliAccent = acc;
    }

    window.eliSetListeningSpeed = function(btn, speedVal) {
      const box = btn.closest('.eli-listening-box');
      if (!box) return;
      const audioEl = box.querySelector('audio');
      box.querySelectorAll('.eli-speed-btn').forEach(b => {
        const active = b === btn;
        b.style.background = active ? '#28104f' : '#ffffff';
        b.style.color = active ? '#ffde00' : '#47257A';
      });
      if (audioEl) {
        applySpeedAndAccent(audioEl, speedVal, audioEl.dataset.eliAccent || 'uk');
      }
    };

    window.eliSetListeningAccent = function(btn, accentVal) {
      const box = btn.closest('.eli-listening-box');
      if (!box) return;
      const audioEl = box.querySelector('audio');
      box.querySelectorAll('.eli-accent-btn').forEach(b => {
        const active = b === btn;
        b.style.background = active ? '#28104f' : '#ffffff';
        b.style.color = active ? '#ffde00' : '#47257A';
      });
      if (audioEl) {
        applySpeedAndAccent(audioEl, Number(audioEl.dataset.eliSpeed || 1.0), accentVal);
      }
    };

    document.querySelectorAll('.eli-limited-listening-audio').forEach(audioEl => {
      audioEl.addEventListener('play', () => {
        applySpeedAndAccent(audioEl, Number(audioEl.dataset.eliSpeed || 1.0), audioEl.dataset.eliAccent || 'uk');
      });
    });

    const eliAdminUnlimitedAudio = {{ 'true' if admin_unlimited else 'false' }};
    try {
      Object.keys(localStorage).forEach(k => {
        if (k.startsWith('eli-listening-plays-')) localStorage.removeItem(k);
      });
    } catch (e) {}

    document.querySelectorAll('.eli-limited-listening-audio').forEach(audio => {
      const status = audio.parentElement.querySelector('.listening-playback-status');
      if (eliAdminUnlimitedAudio) {
        audio.controls = true;
        if (status) status.textContent = 'Admin Mode: Unlimited audio playback enabled.';
        return;
      }
      const storageKey = 'eli-active-exam-plays-' + audio.dataset.listenKey;
      let playStarts = Number(sessionStorage.getItem(storageKey) || '0');
      if (playStarts >= 2) {
        audio.controls = false;
        if (status) status.textContent = 'You have used both listens. This recording is now locked.';
      } else if (playStarts === 1) {
        if (status) status.textContent = 'You have 1 listen remaining.';
      }
      audio.addEventListener('play', () => {
        if (audio.currentTime < 0.5 || audio.ended) {
          if (playStarts >= 2) {
            audio.pause();
            if (status) status.textContent = 'You have used both listens. This recording is now locked.';
            audio.controls = false;
            return;
          }
          playStarts += 1;
          try { sessionStorage.setItem(storageKey, String(playStarts)); } catch (e) {}
        }
        if (status) status.textContent = 'Listen ' + playStarts + ' of 2.';
      });
      audio.addEventListener('ended', () => {
        if (playStarts >= 2) {
          audio.controls = false;
          if (status) status.textContent = 'You have used both listens. This recording is now locked.';
        } else {
          if (status) status.textContent = 'You have used ' + playStarts + ' of 2 listens.';
        }
      });
      audio.addEventListener('seeking', () => {
        if (playStarts >= 2 && audio.currentTime < 0.5 && !audio.paused) {
          audio.pause();
          audio.controls = false;
          if (status) status.textContent = 'You have used both listens. This recording is now locked.';
        }
      });
    });

    // Browser speech-to-text for the single Speaking question.
    const speakingStart = document.getElementById('speaking-start');
    const speakingStop = document.getElementById('speaking-stop');
    const speakingStatus = document.getElementById('speaking-status');
    const speakingTranscript = document.getElementById('speaking-transcript');
    const speakingInput = document.getElementById('speaking-transcript-input');
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    let recognition = null;
    if (speakingStart) {
      if (!SpeechRecognition) {
        speakingStart.disabled = true;
        speakingStatus.textContent = 'Automatic speech recognition is not supported in this browser. Please use Microsoft Edge or Google Chrome.';
      } else {
        recognition = new SpeechRecognition();
        recognition.lang = 'en-US';
        recognition.continuous = true;
        recognition.interimResults = true;
        let finalTranscript = '';
        speakingStart.addEventListener('click', () => {
          finalTranscript = speakingInput.value || '';
          try {
            recognition.start();
            speakingStart.style.display = 'none';
            speakingStop.style.display = '';
            speakingStatus.textContent = 'Listening to your answer… Speak clearly in English.';
          } catch (e) {
            speakingStatus.textContent = 'Microphone may already be active. If needed, refresh the page and allow microphone access.';
          }
        });
        speakingStop.addEventListener('click', () => {
          if (recognition) recognition.stop();
          speakingStop.style.display = 'none';
          speakingStart.style.display = '';
        });
        recognition.onresult = (event) => {
          let interim = '';
          for (let i = event.resultIndex; i < event.results.length; i++) {
            const phrase = event.results[i][0].transcript;
            if (event.results[i].isFinal) finalTranscript += (finalTranscript ? ' ' : '') + phrase;
            else interim += phrase;
          }
          speakingInput.value = finalTranscript.trim();
          speakingTranscript.textContent = (finalTranscript + ' ' + interim).trim() || 'Listening…';
          updateProgress();
        };
        recognition.onerror = (event) => {
          speakingStatus.textContent = 'Speech recognition error: ' + event.error + '. Check microphone permission and try again.';
          speakingStart.style.display = '';
          speakingStop.style.display = 'none';
        };
        recognition.onend = () => {
          speakingStart.style.display = '';
          speakingStop.style.display = 'none';
          if ((speakingInput.value || '').trim()) speakingStatus.textContent = 'Answer captured. You may record again if you want to improve it.';
          else speakingStatus.textContent = 'No words were detected. Please try again.';
          updateProgress();
        };
      }
    }
    </script>
    """, student=student, info=info, questions=questions,
        csrf_token_value=get_csrf_token(),
        category=category,
        listening_scripts=get_listening_scripts(category), speaking_settings=speaking_settings,
        remaining_seconds=remaining_seconds, get_audio=get_listening_audio, extract_q_img=extract_question_image_and_text, admin_unlimited=is_admin_tester())

    return page("Placement Test", content)


@app.route("/submit", methods=["POST"])
def submit_test():
    try:
        return _submit_test_inner()
    except Exception as exc:
        import traceback
        tb = traceback.format_exc()
        print("SUBMIT_ERROR:", tb)
        return f"<pre style='padding:20px;background:#fee;color:#900;font-family:monospace'>Submit Error: {exc}\n\n{tb}</pre>", 500

def _default_question_weight(qtext):
    text = (qtext or "").strip()
    if text.startswith("[Speaking]"):
        return max(1, min(10, int(get_speaking_settings(category).get("points", 1)))) if "category" in globals() or "category" in locals() else 1
    return 1

def _submit_test_inner():
    student_token = session.get("student_token")
    if not student_token:
        flash("Your session expired. Please register again.")
        return redirect(url_for("placement_test_page", category=session.get("course_category", "")))

    expired_before = (datetime.now() - timedelta(hours=2)).strftime(
        "%Y-%m-%d %H:%M:%S"
    )
    with get_db() as conn:
        student_row = conn.execute("""
            SELECT full_name, phone, education_level, category, student_account_id
            FROM pending_students
            WHERE token = ? AND created_at >= ?
        """, (student_token, expired_before)).fetchone()

    if not student_row:
        session.pop("student_token", None)
        flash("Your test session expired. Please choose your category again.")
        return redirect(url_for("placement_test_page", category=session.get("course_category", "")))

    student = dict(student_row)
    category = student["category"]
    questions = get_questions(category)

    # Missing multiple-choice answers are recorded as -1 and count as incorrect.
    # The Speaking question is evaluated separately from its browser transcript.
    speaking_response = request.form.get("speaking_transcript", "").strip()[:4000]
    speaking_score = score_speaking_transcript(category, speaking_response)
    answers = []
    for i, question in enumerate(questions):
        if question[0].startswith("[Speaking]"):
            answers.append(-2)
            continue
        answer = request.form.get(f"q{i}", "").strip()
        if answer == "":
            answers.append(-1)
            continue
        if not answer.isdigit():
            flash("One or more answers are invalid. Please try again.")
            return redirect(url_for("test"))
        answer_index = int(answer)
        if answer_index < 0 or answer_index >= len(question[1]):
            flash("One or more answers are invalid. Please try again.")
            return redirect(url_for("test"))
        answers.append(answer_index)

    score = 0
    max_score = 0
    pts_map = get_question_points_map(category)
    sp_weight = max(1, min(100, int(get_speaking_settings(category).get("points", 4))))
    for i, question in enumerate(questions):
        qtext = question[0]
        if qtext.startswith("[Speaking]"):
            weight = sp_weight
            max_score += weight
            score += min(weight, speaking_score)
        else:
            weight = pts_map.get(qtext, _default_question_weight(qtext))
            max_score += weight
            if answers[i] == question[2]:
                score += weight

    level, description = calculate_level(category, score, max_score)
    session["placement_level"] = level
    session["course_category"] = session.get("selected_course_category_key") or category
    if session.get("custom_course_card_id"):
        session["custom_test_completed"] = True
    total = max_score
    result_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Use SQLite BEGIN IMMEDIATE only on SQLite; PostgreSQL manages transactions automatically via get_db().
    with get_db() as conn:
        is_pg = (conn.__class__.__name__ == "_PgConnectionWrapper")
        if not is_pg:
            conn.execute("BEGIN IMMEDIATE")

        existing_attempts = get_user_test_attempts(conn, category=category)
        if not is_admin_tester() and len(existing_attempts) >= MAX_TEST_ATTEMPTS:
            if not is_pg:
                if not is_pg:
                    conn.rollback()
                    conn.rollback()
            session.pop("student_token", None)
            return redirect(url_for("placement_test_page", category=category))

        still_pending = conn.execute("""
            SELECT token FROM pending_students
            WHERE token = ? AND created_at >= ?
        """, (student_token, expired_before)).fetchone()

        if not still_pending:
            if not is_pg:
                if not is_pg:
                    conn.rollback()
                    conn.rollback()
            session.pop("student_token", None)
            flash("This test has already been submitted or has expired.")
            return redirect(url_for("placement_test_page", category=session.get("course_category", "")))

        cursor = conn.execute("""
            INSERT INTO results (
                created_at, full_name, phone, education_level,
                category, score, total, recommended_level, writing_response, speaking_response, student_account_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            result_time,
            student["full_name"],
            student["phone"],
            student["education_level"],
            category,
            score,
            total,
            level,
            "",
            speaking_response,
            student.get("student_account_id"),
        ))
        result_id = getattr(cursor, "lastrowid", None)
        if not result_id:
            last_row = conn.execute(
                "SELECT id FROM results WHERE created_at = ? AND full_name = ? ORDER BY id DESC LIMIT 1",
                (result_time, student["full_name"]),
            ).fetchone()
            result_id = last_row["id"] if last_row else 0

        session["last_result_id"] = result_id
        tracked_ids = [int(x) for x in session.get("test_result_ids", []) if str(x).isdigit()]
        if result_id and result_id not in tracked_ids:
            tracked_ids.append(result_id)
        session["test_result_ids"] = tracked_ids[-20:]
        attempts_used = 1 if is_admin_tester() else (len(existing_attempts) + 1)

        if student.get("student_account_id"):
            conn.execute("UPDATE student_accounts SET category=? WHERE id=?", (category, student["student_account_id"]))

        conn.execute(
            "DELETE FROM pending_students WHERE token = ?",
            (student_token,)
        )
        conn.commit()

    course_type = session.get("course_type", "in-class")
    if course_type not in {"in-class", "live", "online"}:
        course_type = "in-class"
    schedule_kind = session.get("schedule_kind", "group")
    if schedule_kind not in {"individual", "group"}:
        schedule_kind = "group"
    session["course_type"] = course_type
    session["schedule_kind"] = schedule_kind
    session["placement_level"] = level
    session["course_category"] = session.get("selected_course_category_key") or category

    content = render_cambridge_result_content(
        student_name=student["full_name"],
        category=category,
        level=level,
        description=description,
        score=score,
        total=total,
        result_id=result_id,
        created_at=result_time,
        attempts_used=(1 if is_admin_tester() else min(MAX_TEST_ATTEMPTS, attempts_used)),
        max_attempts=(999 if is_admin_tester() else MAX_TEST_ATTEMPTS),
    )

    session.pop("student_token", None)
    return page("Your Result", content)
