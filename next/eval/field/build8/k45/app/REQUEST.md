Keep the member list tidy: a daily job should delete accounts that have never posted and have not been seen for two years. The number of days is a site setting, with 730 as the value new sites start with.

Add `delete_inactive_members(db, today)`, where `today` is an ISO date. It returns the list of names of the deleted members. Run it from `daily_jobs(db, today)`. The setting is called `delete_inactive_after_days`.
