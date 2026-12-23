# Fernway Learning

Online video courses: professional certificates and leisure courses.

## Layout
- `app.py`: courses, lessons and learner progress (in memory, standard library only)
- `test_app.py`: tests
- `data/courses.csv`: the catalogue
- `data/lesson_starts.csv`: one row each time a learner starts a lesson (`completed` = watched to the end)
- `support/`: learner messages
- `notes/`: team notes

## Tests
    python3 -m unittest
