Schedule matching update
========================

Student schedule results now match the four admin-defined selections exactly:
student category, study format (In-Class or Live), CEFR level, and lesson type (Individual or Group).

The lookup trims accidental surrounding spaces and ignores letter case for these values. Only active schedules with remaining capacity are shown. The test pathway validates and preserves course type and lesson type, and a new test path resets an old placement level and stale lesson-type selection to Group when no type was selected.

No schedule rows or student booking records were changed by this update. Existing schedules remain in the SQLite database.
