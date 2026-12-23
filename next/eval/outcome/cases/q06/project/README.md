# Ironleaf Studio booking

Class bookings, waitlists and attendance for Ironleaf's two studios.

## Layout
- `app.py`: classes, bookings, waitlist and attendance (in memory, standard library only)
- `test_app.py`: tests
- `data/bookings.csv`: one row per booking. `created_at` is when the booking was made on the system; `channel` is app, web, desk or waitlist
- `support/`: member messages
- `notes/`: team notes

## Tests
    python3 -m unittest
