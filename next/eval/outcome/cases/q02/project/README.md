# Lantern Box Office

Online ticketing for the Lantern Theatre: show calendar, seat map, holds and orders.

## Layout
- `app.py`: the booking service (in memory, standard library only)
- `test_app.py`: tests
- `data/sessions.csv`: one row per web session (`order_id` is blank when nothing was bought)
- `support/`: messages from patrons
- `notes/`: team notes

## Tests
    python3 -m unittest
