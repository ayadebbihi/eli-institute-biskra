# ELI Student Account and Placement Test Flow Update

- Reworked the public Profile menu into a styled student-portal dropdown with Dashboard, My Profile, My Test Results, My Courses, My Bookings, Account Settings, and Log Out.
- Added a persistent Light/Dark appearance switch using the browser's local preference storage.
- Public student-facing pages now require a student session. Sign Up, Log In, static assets, and protected staff/admin URLs remain reachable as appropriate.
- Placement Test now starts with only three age-group cards (Kids, Teens, Adults). The personal details form is removed from the test journey.
- Starting a test copies the signed-in student's saved name and phone into the pending test record. Submitting the test stores the student's account ID with the result.
- Student dashboard now includes saved placement-test results alongside course registrations and bookings.
- Existing result rows remain unchanged; the new account-link column is added through a safe SQLite migration when the app starts.
