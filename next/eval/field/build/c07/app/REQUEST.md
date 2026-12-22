# Book employer payroll contributions

Book employer payroll contributions as a journal entry, splitting the expense across cost centres by
percentage against a single liability credit. Many of our people work for more than one department.

Add to `app.py`:

`book_employer_contribution(db, posted_on, amount, splits)` books and submits the entry and returns its id.
`amount` is in cents. `splits` is a list of `(cost_centre, percent)` pairs whose percentages add up to 100.
Use one "Employer contributions" debit line per cost centre and one "Contributions payable" credit line.
