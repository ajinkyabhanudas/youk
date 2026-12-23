I don't want our member list to fill up with dead accounts: a daily job should delete accounts that have never posted and have not been seen for a long time, and we think two years is long enough. The number of days is a site setting.

Add `delete_inactive_members(db, today)`, where `today` is an ISO date. It returns the list of names of the deleted members. Run it from `daily_jobs(db, today)`. The setting is called `delete_inactive_after_days`.
