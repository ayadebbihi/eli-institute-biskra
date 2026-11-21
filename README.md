# ELI Institute Placement Test

## Project layout

```text
eli_deploy_kit/
├── app.py                    # Small application entry point
├── eli_app/
│   ├── __init__.py            # Registers route modules and initializes database
│   ├── core.py                # Shared configuration, database, scoring, security helpers, shared templates
│   ├── public_routes.py       # Public pages and listening-audio delivery
│   ├── test_routes.py         # Test start, test page, and submission/scoring
│   ├── admin_auth_routes.py   # Admin setup, login, and password changes
│   └── admin_routes.py        # Admin dashboard, questions, homepage, news, results, audio uploads
├── static/                   # Images, CSS/JS assets, uploaded audio/news media
├── eli_results.db            # SQLite database (keep backups)
├── .eli_secret_key           # Local session secret; do not publish/share
├── requirements.txt          # Python dependencies
└── DEPLOY_AR.md              # Existing deployment guide
```

## Run locally

1. Install Python 3.10+ (a currently supported Python version is recommended).
2. Open a terminal in this folder.
3. Create and activate a virtual environment (recommended).
4. Install dependencies: `python -m pip install -r requirements.txt`.
5. Start the site: `python app.py`.
6. Open `http://127.0.0.1:5000`.

To reset the administrator password using the existing command-line workflow, run `python app.py --reset-admin-password`.

## Important maintenance notes

- Back up `eli_results.db` before replacing the project or deploying updates.
- Keep `.eli_secret_key` private and preserve it between restarts; changing it can invalidate existing sessions.
- Keep the `static/` directory alongside `app.py`; uploaded audio and media are stored there.
- Route modules import shared objects from `eli_app.core`. Put new URL handlers in the route module that matches their purpose rather than adding more routes to `app.py`.
- `core.py` still contains shared template strings and database/business logic used by multiple pages. The next safe stage would be to extract templates into Jinja files gradually, with browser tests after each change.

## Refactor validation

This refactor keeps the existing database and static files in place and separates URL handlers into focused modules. Run the application locally and test public pages, test submission, admin login, question editing, audio upload/preview/delete, news, homepage content, and results before using it with students.


## Course selection, schedules, and booking

- The public **Enroll Now** button opens `/courses`, where students choose Adults, Teens, or Kids, then Online, Live, or In-Class.
- Students can take the placement test or browse schedules at the starting level (Adults: A0; Teens: Teen 1; Kids: Kids Starter).
- Admins can manage schedule availability from **Admin Dashboard → Courses & Schedules** (`/admin/schedules`). Add a schedule for its category, format, level, date/time, and capacity. Students only see active schedules that match their selected category, course format, and level.
- Booking submissions are saved locally. Card payment is only a recorded choice at this stage; no card details are collected and no payment is processed.
- The placement test no longer has a timer. Listening questions and recordings are managed per listening question in the existing question editor.

## Student accounts / حسابات الطلاب
Student accounts are activated immediately after sign-up. No email confirmation or SMTP configuration is required.
