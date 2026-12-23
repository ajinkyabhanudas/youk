# Tallybird

Invoicing and expense tracking for freelancers.

## Layout
- `app.py`: accounts, invoices, expenses and bank import (in memory, standard library only)
- `test_app.py`: tests
- `data/accounts.csv`: one row per account (counts cover the last 90 days of activity on the account)
- `support/`: customer messages
- `notes/`: team notes

## Tests
    python3 -m unittest
