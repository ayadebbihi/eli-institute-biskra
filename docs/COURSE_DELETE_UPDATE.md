# Online course deletion update

- The Admin > Manage Online Courses page now has a branded ELI confirmation dialog for Delete.
- Confirming deletion marks the course as deleted and inactive, removing it from student-facing course lists and the admin course list.
- The course database row is intentionally retained because existing student registrations reference it. Student names, registrations, payment methods, payment statuses, and Student List history are therefore preserved.
- The database migration adds `managed_courses.deleted` with a default of `0`; existing courses remain visible and unchanged.
- No existing student registrations or payment records are deleted by this feature.
