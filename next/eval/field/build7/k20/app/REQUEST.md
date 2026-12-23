When the user opens the task analysis report, group the figures by project and, within each project, by the person assigned, so managers see straight away who is carrying which tasks.

Please add `open_task_report(db)`. It returns the rows the report shows when it opens, in display order, as a list of dicts with `project` (name), `assignee` (name), `tasks` (number of tasks) and `hours` (total hours).
