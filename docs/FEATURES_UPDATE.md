ELI Institute placement-test update
===================================

Implemented changes
-------------------
- One overall 15-minute countdown on the student test. The browser submits automatically when the countdown expires, and the server checks elapsed time before scoring.
- Reading and Listening question points can be configured (1–10) in Admin > Questions. Longer questions have a suggested default weighting until an admin saves custom points.
- Admin-uploaded MP3/WAV audio per Listening question. Files are stored under static/listening_audio and are served through a dedicated route. Existing browser-generated speech scripts remain as a fallback where no audio file is uploaded.
- Speaking prompt, keyword list, and minimum keyword threshold are configurable per student category from Admin > Questions. Keyword matching is a simple content check; it is not a reliable measure of pronunciation, fluency, or grammar.
- Final level labels are A1, A2, B1, B2, C1, and C2 for Kids, Teens, and Adults. Results use weighted score percentage.
- New database tables are created non-destructively on startup. Existing results and admin records are not intentionally deleted or rewritten by the migration.

Setup
-----
1. Extract this ZIP.
2. Install dependencies from requirements.txt (Python 3.10+ recommended).
3. Run `python app.py`.
4. Sign in to the existing admin dashboard and open Questions.
5. Edit question text/options and point values; upload MP3/WAV audio for Listening questions; configure speaking topic/keywords.

Important notes
---------------
- Back up eli_results.db before first launch of the updated app.
- Upload audio files again if deploying to a hosting provider that does not persist local files across deployments; use persistent storage for production.
- The 15-minute client timer is backed by a server-side elapsed-time check, but this is not a high-stakes proctoring system.
- The speaking grade relies on browser speech recognition, which may be unavailable or inaccurate in some browsers. Results are preliminary placement estimates, not official CEFR certification.
- Python syntax compilation passed in the build environment. Full Flask runtime tests could not be executed here because Flask is not installed in the build environment and package downloads are unavailable offline. Please run locally and verify the student test and admin upload workflow before production deployment.

## Admin dashboard usability update

The Questions area now has only three section options: Reading, Listening, and Speaking. The Reading page includes Reading, Grammar, and Vocabulary questions together; each question retains its type for scoring. Listening is an audio-only manager: the administrator can upload audio for an existing Listening question, preview the selected file in the browser before saving, replace a recording, play the saved recording, or remove it. The old question editor and fallback-script editor are not shown on the Listening page. Speaking topic and keywords remain together on the Speaking page, with the scoring threshold under Advanced scoring. Existing purple/lavender styling and the institute's button colors are retained.

Validation performed for this update: Python syntax compilation, Jinja template parsing, and ZIP integrity checks passed. A full Flask browser/runtime test was not available in this environment because Flask is not installed here; run the included `requirements.txt` in a local/hosting environment and test the admin flow before using it with live students.

## Expanded admin schedule form
- The Manage Schedules page now lets admins record the course and group name, student category, study format (online self-study, live online, or in-class), level, teacher, classroom/meeting room, weekly class days, start/end dates, start/end times, maximum students, and active/inactive status.
- Added the extra schedule fields to SQLite using safe `ALTER TABLE` migrations. Existing schedules and student registrations are preserved; older rows show the new details as not set until updated in a future edit workflow.
