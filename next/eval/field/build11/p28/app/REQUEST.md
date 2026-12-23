HR needs a monthly attendance sheet they can filter by employee status, since day to day they are mostly looking after the active staff.

Add `attendance_sheet(db, month, status=...)` (`month` like `"2026-03"`; `status` is optional, and opening the report calls it without one). It returns one dict per employee with `name`, `present` and `absent` (days that month), sorted by name.
