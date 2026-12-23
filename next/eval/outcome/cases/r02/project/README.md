# Brightside Home Cleaning

Booking and cleaner assignment for a local home-cleaning company.

## Layout
- `app.py`: customers, cleaners, visits and assignment (in memory, standard library only)
- `test_app.py`: tests
- `data/visits.csv`: one row per completed visit (`rating` is 1-5, blank if not given; `next_visit_booked` says whether the customer booked again)
- `support/`: customer messages
- `notes/`: team notes

## Tests
    python3 -m unittest
