# ELI placement-test update (30 questions)

## What changed
- Added 10 Listening questions for each group (kids, teens, adults).
- The question ordering remains: 14 existing non-Listening questions, 15 Listening questions, then the single Speaking question.
- The test UI uses 10 questions per page: page 1 (1–10), page 2 (11–20), page 3 (21–30). Page 3 contains Listening questions 21–29 and Speaking question 30.
- Each Listening recording is limited in the browser to two playback starts. Counts are saved in localStorage for the current student registration token.
- The admin audio preview rejects files longer than 7 minutes (420 seconds).

## Important before deploying
- Back up the live `eli_results.db` before replacing or migrating any files.
- The app now has a non-destructive startup migration that appends the 10 new Listening questions to each category if they are not already present. Existing results are not deleted.
- There are now 15 Listening question/audio slots per group. Upload a recording for each slot in Admin → Questions → Listening. The new questions will show a “No audio saved yet” message until recordings are uploaded.
- The two-play limit is browser-side behavior, not tamper-proof security: a technically savvy user could bypass it with browser tools or another client.
- The seven-minute duration check runs in the admin browser preview. The upload endpoint still relies on the existing file-size limit and file-extension validation.
