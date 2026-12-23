"""Brightside Home Cleaning: bookings and cleaner assignment."""
import itertools
from datetime import date

PRICE_PER_VISIT = 64.0


def distance(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class Brightside:
    def __init__(self):
        self.cleaners = {}
        self.customers = {}
        self.visits = {}
        self._ids = itertools.count(1)

    def add_cleaner(self, cleaner_id, base, max_per_day=3):
        self.cleaners[cleaner_id] = {"base": base, "max": max_per_day}

    def add_customer(self, customer_id, location):
        self.customers[customer_id] = {"location": location}

    def load(self, cleaner_id, day):
        return sum(1 for v in self.visits.values()
                   if v["cleaner"] == cleaner_id and v["date"] == day)

    def available(self, day):
        return [c for c, info in self.cleaners.items() if self.load(c, day) < info["max"]]

    def assign(self, customer_id, day):
        """Route-optimised: the nearest cleaner with room that day."""
        free = self.available(day)
        if not free:
            raise ValueError("no cleaner available")
        location = self.customers[customer_id]["location"]
        return min(free, key=lambda c: (distance(self.cleaners[c]["base"], location),
                                        self.load(c, day), c))

    def book(self, customer_id, day: date):
        visit_id = next(self._ids)
        self.visits[visit_id] = {"customer": customer_id, "date": day,
                                 "cleaner": self.assign(customer_id, day),
                                 "price": PRICE_PER_VISIT, "rating": None, "done": False}
        return visit_id

    def complete(self, visit_id, rating=None):
        if rating is not None and not 1 <= rating <= 5:
            raise ValueError("rating must be 1 to 5")
        self.visits[visit_id].update(done=True, rating=rating)

    def history(self, customer_id):
        rows = [v for v in self.visits.values() if v["customer"] == customer_id and v["done"]]
        return sorted(rows, key=lambda v: v["date"])

    def rebooked(self, customer_id):
        return len([v for v in self.visits.values() if v["customer"] == customer_id]) > 1

    def revenue(self):
        return sum(v["price"] for v in self.visits.values() if v["done"])

    def cancel(self, visit_id):
        if self.visits[visit_id]["done"]:
            raise ValueError("visit already completed")
        del self.visits[visit_id]

    def day_route(self, cleaner_id, day):
        """Visits for one cleaner, ordered nearest-first from their base."""
        todo = [(i, self.customers[v["customer"]]["location"]) for i, v in self.visits.items()
                if v["cleaner"] == cleaner_id and v["date"] == day]
        here, route = self.cleaners[cleaner_id]["base"], []
        while todo:
            stop = min(todo, key=lambda t: (distance(here, t[1]), t[0]))
            todo.remove(stop)
            route.append(stop[0])
            here = stop[1]
        return route

    def cleaner_rating(self, cleaner_id):
        stars = [v["rating"] for v in self.visits.values()
                 if v["cleaner"] == cleaner_id and v["rating"]]
        return round(sum(stars) / len(stars), 2) if stars else None
