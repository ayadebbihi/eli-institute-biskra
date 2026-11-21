ELI ONLINE COURSE PAYMENT AND ACCESS UPDATE

Student flow
1. Students browse the online course catalogue and course details.
2. A student signs in / creates an ELI student account before registering.
3. The student chooses Edahabia Card or Pay at ELI Institute.
4. The registration is stored with payment_status='pending'.
5. Course videos are NOT rendered on the course details page and the protected /course/<id>/learn route checks the student's registration and payment_status.
6. Only an admin approval changes payment_status to 'approved' and unlocks that course's video for that student.

Admin flow
- Open Admin Dashboard > Course Payments, or use the Course Payments tab.
- Review the student, course and payment method.
- Confirm that the payment has actually been received before choosing Approve & Unlock.
- Reject leaves access locked.

Important Edahabia note
The current Edahabia option records the student's selected payment method and leaves the registration pending. It does NOT collect card details or charge a card. Live online Edahabia payment processing requires ELI's approved merchant/payment-gateway onboarding and credentials (for example, the official acquiring/payment gateway integration). Do not ask students to enter card numbers into this website. Until the gateway is integrated, staff must verify the payment independently before approving it.

Database migration
On application startup, the app adds payment_method and payment_status columns to online_course_registrations if they do not already exist. Existing records are retained. Keep the live eli_results.db and .eli_secret_key; do not overwrite them during deployment.
