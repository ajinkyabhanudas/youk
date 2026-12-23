"""Hire desk for Northfield Tool Hire."""
import datetime as dt
import itertools

LATE_FEE_FACTOR = 1.5


class HireError(Exception):
    pass


class HireDesk:
    def __init__(self):
        self.items = {}
        self.customers = {}
        self.hires = {}
        self._ids = itertools.count(1)

    def add_item(self, item_id, category, day_rate, depot):
        self.items[item_id] = {"category": category, "day_rate": day_rate, "depot": depot}

    def add_customer(self, customer_id, name, mobile="", email=""):
        self.customers[customer_id] = {"name": name, "mobile": mobile, "email": email}

    def is_available(self, item_id, start, due):
        for hire in self.hires.values():
            if hire["item"] != item_id or hire["returned"]:
                continue
            if start <= hire["due"] and due >= hire["start"]:
                return False
        return True

    def hire(self, customer_id, item_id, start, due):
        if customer_id not in self.customers or item_id not in self.items:
            raise HireError("unknown customer or item")
        if due < start:
            raise HireError("due date is before start")
        if not self.is_available(item_id, start, due):
            raise HireError("item already booked")
        hire_id = next(self._ids)
        self.hires[hire_id] = {
            "customer": customer_id, "item": item_id,
            "start": start, "due": due, "returned": None,
        }
        return hire_id

    def available_items(self, category, start, due, depot=None):
        return sorted(
            item_id for item_id, item in self.items.items()
            if item["category"] == category
            and (depot is None or item["depot"] == depot)
            and self.is_available(item_id, start, due)
        )

    def extend(self, hire_id, new_due):
        hire = self.hires[hire_id]
        if hire["returned"] or new_due <= hire["due"]:
            raise HireError("cannot extend this hire")
        for other_id, other in self.hires.items():
            if (other_id != hire_id and other["item"] == hire["item"] and not other["returned"]
                    and hire["due"] < other["start"] <= new_due):
                raise HireError("item is booked by someone else")
        hire["due"] = new_due

    def history(self, customer_id):
        return sorted(i for i, h in self.hires.items() if h["customer"] == customer_id)

    def due_on(self, day):
        return [i for i, h in self.hires.items() if h["due"] == day and not h["returned"]]

    def overdue(self, today):
        return [i for i, h in self.hires.items() if h["due"] < today and not h["returned"]]

    def return_item(self, hire_id, day):
        hire = self.hires[hire_id]
        if hire["returned"]:
            raise HireError("already returned")
        hire["returned"] = day
        return self.charge(hire_id)

    def charge(self, hire_id):
        hire = self.hires[hire_id]
        rate = self.items[hire["item"]]["day_rate"]
        booked = (hire["due"] - hire["start"]).days + 1
        late = max(0, (hire["returned"] - hire["due"]).days)
        return round(rate * booked + rate * LATE_FEE_FACTOR * late, 2)
