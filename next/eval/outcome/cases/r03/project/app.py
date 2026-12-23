"""Term bookings for Blue Lane Swim School."""
import datetime as dt

CAPACITY = 6


class BookingError(Exception):
    pass


class SwimSchool:
    def __init__(self):
        self.classes = {}
        self.terms = {}
        self.places = {}
        self.attempts = []

    def add_class(self, slot, instructor, level):
        self.classes[slot] = {"instructor": instructor, "level": level}

    def add_term(self, term, opens, starts, fee):
        self.terms[term] = {"opens": opens, "starts": starts, "fee": fee}

    def roster(self, term, slot):
        return self.places.get((term, slot), [])

    def spaces_left(self, term, slot):
        return CAPACITY - len(self.roster(term, slot))

    def book(self, child_id, term, slot, now):
        if slot not in self.classes or term not in self.terms:
            raise BookingError("unknown class or term")
        if now < self.terms[term]["opens"]:
            raise BookingError("booking is not open yet")
        if child_id in self.roster(term, slot):
            raise BookingError("already booked")
        if self.spaces_left(term, slot) <= 0:
            self.attempts.append((now, child_id, term, slot, "full"))
            raise BookingError("class is full")
        self.places.setdefault((term, slot), []).append(child_id)
        self.attempts.append((now, child_id, term, slot, "booked"))

    def cancel(self, child_id, term, slot):
        if child_id not in self.roster(term, slot):
            raise BookingError("no such booking")
        self.places[(term, slot)].remove(child_id)

    def move(self, child_id, term, old_slot, new_slot, now):
        if self.spaces_left(term, new_slot) <= 0:
            raise BookingError("class is full")
        self.cancel(child_id, term, old_slot)
        self.book(child_id, term, new_slot, now)

    def open_classes(self, term, level=None):
        return sorted(
            slot for slot, info in self.classes.items()
            if (level is None or info["level"] == level) and self.spaces_left(term, slot) > 0
        )

    def child_slots(self, child_id, term):
        return sorted(s for (t, s), kids in self.places.items() if t == term and child_id in kids)

    def instructor_timetable(self, term, instructor):
        return {
            slot: list(self.roster(term, slot))
            for slot, info in self.classes.items() if info["instructor"] == instructor
        }

    def amount_due(self, child_id, term, sibling_discount=0.1, siblings=0):
        fee = self.terms[term]["fee"] * len(self.child_slots(child_id, term))
        if siblings:
            fee *= 1 - sibling_discount
        return round(fee, 2)

    def reenrolment_rate(self, previous, current):
        def children(term):
            return {c for (t, _), kids in self.places.items() if t == term for c in kids}
        before = children(previous)
        if not before:
            return 0.0
        return len(before & children(current)) / len(before)
