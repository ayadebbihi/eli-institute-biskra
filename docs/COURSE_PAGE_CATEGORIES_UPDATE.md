# Course Page Categories Update

- Added an admin page at `/admin/course-page`, linked from Admin > Manage Online Courses.
- The three existing Kids, Teens, and Adults cards are seeded into `course_page_cards` on startup without deleting existing records.
- Admins can edit each default card's title, subtitle, description, and uploaded image.
- Admins can add additional standalone category cards (for example, special programs) and choose whether each appears on the public Courses page reached from the Header.
- Custom card destinations are restricted to local paths; uploaded images accept JPG, PNG, and WEBP and are stored in `static/course_categories/`.
- Existing student-specific course matching and payment approval/video locking remain unchanged.

The database migration is additive. Keep the live `eli_results.db` and `.eli_secret_key` when updating an existing installation.
