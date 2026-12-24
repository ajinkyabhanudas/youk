# Command to delete checks nobody uses
`manage.py prunechecks --days N`
R1: It deletes checks that have had no ping for more than N days, and checks that never had a ping and were created more than N days ago. It keeps every other check.
R2: Paused checks are always kept.
R3: Without `--yes` it deletes nothing, and prints one line for each check it would delete, holding the check's code and name.
R4: With `--yes` it deletes them and returns a text ending in `Deleted 3 checks.` with the true number (and without `--yes`, one ending in `Would delete 3 checks.`).
R5: `--days` is required and must be at least 30; otherwise the command stops with a CommandError and deletes nothing.
