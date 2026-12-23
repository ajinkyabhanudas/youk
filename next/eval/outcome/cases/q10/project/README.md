# Morning Post Coffee

Roasted-to-order coffee by post, on subscription. 250 g per bag.

## Layout
- `app.py`: subscriptions, delivery schedule and billing (in memory, standard library only)
- `test_app.py`: tests
- `data/subscriptions.csv`: one row per subscription since June (`first_rating` is 1-5, blank if not given)
- `support/`: customer messages
- `notes/`: team notes

## Tests
    python3 -m unittest
