"""Lantern Box Office: calendar, seat map, holds and orders."""
import itertools
from datetime import datetime, timedelta

ROWS = "ABCDEFGH"
SEATS_PER_ROW = 12
HOLD_MINUTES = 10
BOOKING_FEE = 2.50
PRICES = {"front": 28.0, "middle": 22.0, "rear": 16.0}


def price_band(row):
    if row in "ABC":
        return "front"
    if row in "DEF":
        return "middle"
    return "rear"


class BoxOffice:
    def __init__(self):
        self.shows = {}
        self.holds = {}
        self.orders = {}
        self.sessions = []
        self._order_ids = itertools.count(1000)
        self._session_ids = itertools.count(1)

    def add_show(self, show_id, title, starts_at):
        self.shows[show_id] = {"title": title, "starts_at": starts_at, "sold": set()}

    def log_session(self, source, device, now=None):
        session = {"id": next(self._session_ids), "source": source, "device": device,
                   "at": now or datetime.now(), "order_id": None}
        self.sessions.append(session)
        return session["id"]

    def calendar(self, source="direct", device="desktop", now=None):
        now = now or datetime.now()
        session_id = self.log_session(source, device, now)
        upcoming = sorted((s["starts_at"], sid, s["title"])
                          for sid, s in self.shows.items() if s["starts_at"] > now)
        return session_id, [{"show_id": sid, "title": t, "starts_at": at} for at, sid, t in upcoming]

    def seat_map(self, show_id, now=None):
        now = now or datetime.now()
        sold = self.shows[show_id]["sold"]
        held = {seat for (sid, seat), h in self.holds.items()
                if sid == show_id and h["expires"] > now}
        result = {}
        for row in ROWS:
            for number in range(1, SEATS_PER_ROW + 1):
                seat = f"{row}{number}"
                result[seat] = "sold" if seat in sold else "held" if seat in held else "free"
        return result

    def hold(self, show_id, seats, session_id, now=None):
        now = now or datetime.now()
        current = self.seat_map(show_id, now)
        for seat in seats:
            if current.get(seat) != "free":
                raise ValueError(f"seat {seat} is not available")
        for seat in seats:
            self.holds[(show_id, seat)] = {"session": session_id,
                                           "expires": now + timedelta(minutes=HOLD_MINUTES)}

    def total(self, seats):
        return sum(PRICES[price_band(s[0])] for s in seats) + BOOKING_FEE

    def checkout(self, show_id, seats, session_id, email, now=None):
        now = now or datetime.now()
        for seat in seats:
            h = self.holds.get((show_id, seat))
            if not h or h["session"] != session_id or h["expires"] <= now:
                raise ValueError(f"hold on {seat} has expired")
        order_id = next(self._order_ids)
        self.orders[order_id] = {"show_id": show_id, "seats": list(seats),
                                 "email": email, "total": self.total(seats)}
        self.shows[show_id]["sold"].update(seats)
        for seat in seats:
            del self.holds[(show_id, seat)]
        for session in self.sessions:
            if session["id"] == session_id:
                session["order_id"] = order_id
        return order_id

    def conversion(self):
        if not self.sessions:
            return 0.0
        return sum(1 for s in self.sessions if s["order_id"]) / len(self.sessions)
