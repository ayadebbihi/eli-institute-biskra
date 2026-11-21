ELI Courses update
==================

Student-facing flow
-------------------
- /courses displays three image-backed category cards: Adults, Teens, Kids.
- Each category offers Online Courses and In-Class Courses.
- Live Courses is intentionally shown as a coming-soon, non-clickable placeholder.
- Both active study formats offer Start from the beginning (A0) or Take a Test.
- Online: the student sees active online courses matching their category and level, then registers for a selected course.
- In-Class: the student sees active schedules matching their category and level, then books a schedule.

Student accounts
----------------
- Course registration creates a student account with a unique email and a hashed password.
- Existing students can log in at /student/login.
- Student profile and registrations are available at /student/account.
- Admins can review student accounts and online registrations under Admin > Manage Schedules.
- Existing course bookings gain an optional student_account_id column; existing booking records are preserved.
- New tables: student_accounts and online_course_registrations.

Notes
-----
- Online course content must be published by an administrator in Manage Courses with format Online and the matching category/level.
- In-class schedules must be published in Manage Schedules with format In-class and the matching category/level.
- Online card payment is not integrated; the existing in-person/card choice remains informational where shown.
- Live Courses are not available to students yet.
