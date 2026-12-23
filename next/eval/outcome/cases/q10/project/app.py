"""Morning Post Coffee: subscriptions, delivery schedule and billing."""
import itertools
from datetime import date, timedelta

ROASTS = {"house": 8.50, "dark": 8.50, "decaf": 9.00, "colombia": 9.50, "ethiopia": 10.50}
INTERVALS = (1, 2, 4)
DEFAULT_INTERVAL_WEEKS = 1
POSTAGE = 1.80


class Roastery:
    def __init__(self):
        self.subs = {}
        self.shipments = []
        self.ratings = []
        self._ids = itertools.count(1)

    def subscribe(self, email, roast, interval_weeks=DEFAULT_INTERVAL_WEEKS, start=None):
        if roast not in ROASTS:
            raise KeyError(roast)
        if interval_weeks not in INTERVALS:
            raise ValueError("interval must be 1, 2 or 4 weeks")
        sub_id = next(self._ids)
        self.subs[sub_id] = {"email": email, "roast": roast, "interval": interval_weeks,
                             "next": start or date.today(), "cancelled": None}
        return sub_id

    def due(self, day):
        return [i for i, s in self.subs.items() if not s["cancelled"] and s["next"] <= day]

    def ship(self, day):
        sent = []
        for sub_id in self.due(day):
            sub = self.subs[sub_id]
            charge = round(ROASTS[sub["roast"]] + POSTAGE, 2)
            self.shipments.append({"sub": sub_id, "date": day, "roast": sub["roast"], "charge": charge})
            sub["next"] = day + timedelta(weeks=sub["interval"])
            sent.append(sub_id)
        return sent

    def change_interval(self, sub_id, weeks):
        """Account page, under Settings > Delivery."""
        if weeks not in INTERVALS:
            raise ValueError("interval must be 1, 2 or 4 weeks")
        self.subs[sub_id]["interval"] = weeks

    def change_roast(self, sub_id, roast):
        if roast not in ROASTS:
            raise KeyError(roast)
        self.subs[sub_id]["roast"] = roast

    def rate(self, sub_id, stars):
        if not 1 <= stars <= 5:
            raise ValueError("stars must be 1 to 5")
        self.ratings.append((sub_id, stars))

    def cancel(self, sub_id, day=None):
        self.subs[sub_id]["cancelled"] = day or date.today()

    def bags_sent(self, sub_id):
        return sum(1 for s in self.shipments if s["sub"] == sub_id)

    def skip_next(self, sub_id):
        sub = self.subs[sub_id]
        if sub["cancelled"]:
            raise ValueError("subscription is cancelled")
        sub["next"] += timedelta(weeks=sub["interval"])
        return sub["next"]

    def roast_plan(self, start, days=7):
        """Bags to roast per roast for shipments due in the window."""
        end = start + timedelta(days=days)
        plan = {}
        for sub in self.subs.values():
            if not sub["cancelled"] and sub["next"] < end:
                plan[sub["roast"]] = plan.get(sub["roast"], 0) + 1
        return plan

    def revenue(self, year, month):
        return round(sum(s["charge"] for s in self.shipments
                         if (s["date"].year, s["date"].month) == (year, month)), 2)

    def average_rating(self, roast):
        stars = [n for sub_id, n in self.ratings if self.subs[sub_id]["roast"] == roast]
        return round(sum(stars) / len(stars), 2) if stars else None
