"""Ironleaf Studio: classes, bookings, waitlist and attendance."""
import itertools
from datetime import datetime, timedelta

CANCEL_WINDOW_HOURS = 2
NO_SHOW_FEE = 5.0


class Studio:
    def __init__(self):
        self.classes = {}
        self.bookings = {}
        self.waitlists = {}
        self.fees = {}
        self.outbox = []
        self._ids = itertools.count(1)

    def add_class(self, class_id, name, starts_at, capacity):
        self.classes[class_id] = {"name": name, "starts_at": starts_at, "capacity": capacity}
        self.waitlists[class_id] = []

    def booked(self, class_id):
        return [b for b in self.bookings.values()
                if b["class_id"] == class_id and b["status"] == "booked"]

    def book(self, member, class_id, channel="app", now=None):
        now = now or datetime.now()
        cls = self.classes[class_id]
        if now >= cls["starts_at"]:
            raise ValueError("class has started")
        if any(b["member"] == member for b in self.booked(class_id)):
            raise ValueError("already booked")
        if len(self.booked(class_id)) >= cls["capacity"]:
            raise ValueError("class is full")
        booking_id = next(self._ids)
        self.bookings[booking_id] = {"member": member, "class_id": class_id, "channel": channel,
                                     "created_at": now, "status": "booked"}
        return booking_id

    def join_waitlist(self, member, class_id):
        if member not in self.waitlists[class_id]:
            self.waitlists[class_id].append(member)

    def cancel(self, booking_id, now=None):
        now = now or datetime.now()
        booking = self.bookings[booking_id]
        cls = self.classes[booking["class_id"]]
        late = cls["starts_at"] - now < timedelta(hours=CANCEL_WINDOW_HOURS)
        booking["status"] = "late_cancel" if late else "cancelled"
        self.promote(booking["class_id"], now)
        return booking["status"]

    def promote(self, class_id, now):
        """Give a freed place to the next person on the waitlist."""
        queue = self.waitlists[class_id]
        if not queue or now >= self.classes[class_id]["starts_at"]:
            return None
        member = queue.pop(0)
        booking_id = self.book(member, class_id, channel="waitlist", now=now)
        self.outbox.append((member, f"You're in: {self.classes[class_id]['name']}"))
        return booking_id

    def check_in(self, booking_id):
        self.bookings[booking_id]["status"] = "attended"

    def close_class(self, class_id):
        for booking in self.booked(class_id):
            booking["status"] = "no_show"
            member = booking["member"]
            self.fees[member] = self.fees.get(member, 0) + NO_SHOW_FEE

    def no_show_rate(self):
        done = [b for b in self.bookings.values() if b["status"] in ("attended", "no_show")]
        if not done:
            return 0.0
        return sum(b["status"] == "no_show" for b in done) / len(done)

    def member_history(self, member):
        rows = [dict(b, id=i) for i, b in self.bookings.items() if b["member"] == member]
        return sorted(rows, key=lambda b: self.classes[b["class_id"]]["starts_at"])

    def pay_fees(self, member):
        return self.fees.pop(member, 0)

    def timetable(self, day):
        rows = []
        for class_id, cls in self.classes.items():
            if cls["starts_at"].date() == day:
                rows.append({"class_id": class_id, "name": cls["name"],
                             "starts_at": cls["starts_at"],
                             "free": cls["capacity"] - len(self.booked(class_id)),
                             "waiting": len(self.waitlists[class_id])})
        return sorted(rows, key=lambda r: r["starts_at"])
