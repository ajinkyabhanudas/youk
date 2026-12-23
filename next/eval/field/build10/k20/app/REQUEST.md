Managers should be able to open the task analysis report and see, project by project, who is carrying which tasks, so they can spread the work fairly.

Please add `open_task_report(db)`. It returns the rows the report shows when it opens, in display order, as a list of dicts with `project` (name), `assignee` (name), `tasks` (number of tasks) and `hours` (total hours): a row gives one person's figures in one project, and a project's rows sit together.
