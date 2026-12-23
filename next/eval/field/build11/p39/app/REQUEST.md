HR needs a leave balance report for a period, showing for our active employees and our leave types the opening balance, new allocation, leaves taken, expired and closing balance, so they get the overview of where everyone stands.

Add `leave_balance_report(db, from_date, to_date)` (both dates included). It returns a list of dicts with the keys `employee`, `leave_type` (both names), `opening`, `allocated`, `taken`, `expired` and `closing`.
