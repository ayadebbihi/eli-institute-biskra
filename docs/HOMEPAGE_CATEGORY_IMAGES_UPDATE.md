ELI Homepage Category Images Update

The homepage "What We Offer" cards now read their image_path, title, subtitle, description, and destination from the same course_page_cards records managed by Admin > Manage Course Categories.

Changing a default category image (Adults, Teens, or Kids) in Manage Course Categories therefore updates both the Courses page card and the homepage card. No database schema change is required. Keep the live eli_results.db and .eli_secret_key when deploying this code update.
