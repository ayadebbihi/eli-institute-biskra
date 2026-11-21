# Custom Category Learning Paths Update

This update adds the expanded learning flow only to newly created custom categories. The built-in Kids, Teens, and Adults pages, placement-test content, existing course flows, and their admin content editor are kept on their existing paths.

## What changed

- A newly created custom category opens Online Courses, In-Class Courses, and Live Courses.
- Online Courses opens Take the Test or Start From the Beginning.
- In-Class and Live Courses first offer Individual or Group, then Take the Test or Start From the Beginning.
- Start From the Beginning uses the lowest level currently configured in the matching custom-category course/schedule content. It does not assume A1.
- The existing placement test is used for the selected custom category's configured test profile. After the result, the student returns to that custom category's matching courses or schedules.
- Content is filtered by the administrator's minimum required level. Higher-level items remain visible but locked until the student's level meets the requirement.
- The custom-category admin content editor lets the administrator add Online Courses/resources or In-Class/Live Schedules, select Individual/Group, set the minimum level, and optionally add an image and link. Schedule details such as days, time, teacher, and classroom can be entered in the description field.
- Database migration adds two optional columns to `course_category_resources`; existing rows receive safe defaults. Existing `course_schedules` and bookings are not changed by this update.

## Admin steps

1. Open Admin Dashboard → Manage Course Categories.
2. Add a new custom category and save its title, description, and image.
3. Select Manage content for that new category.
4. Add Online Course items with Learning path = Online Courses, or add Schedule items with Learning path = In-Class Courses / Live Courses and the appropriate Individual/Group format.
5. Set the minimum required level for each item. The first level in Start From the Beginning is derived from the lowest configured level for that learning path and format.

The expanded editor is intentionally limited to custom categories. The existing editor for Kids, Teens, and Adults remains unchanged.
