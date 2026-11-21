ELI PAYMENT REVIEW UPDATE
=========================

What changed
------------
1. The Payment Approvals page now displays only registrations whose payment_status is 'pending'.
2. Approve and Reject both update the existing registration record; they do not delete the student account, course, or registration.
3. After either decision, the request leaves the pending approvals page.
4. The Student List · Online Course Registrations table in Manage Schedules now displays Payment Method and Payment Status (Pending / Approved / Rejected).
5. Permanent deletion of online courses has been disabled in Manage Online Courses. Use Hide to remove a course from the student-facing list while retaining the course and its history.
6. Existing database records and the database schema were not intentionally changed by this code update.

Important
---------
- Keep your current eli_results.db when installing this update. Do not overwrite it with the copy in the ZIP if your live database contains newer registrations.
- Edahabia and Visa remain payment-method selections that staff verify manually; this update does not connect a payment gateway or charge cards.
- Python syntax was checked. A live Flask request test could not be run in this packaging environment because Flask is not installed here.
