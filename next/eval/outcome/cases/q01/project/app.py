"""Online appointment booking for Harbourside Vets."""
import datetime as dt
import itertools

STEPS = ("pet", "service", "slot", "details", "confirm")

SERVICES = {
    "checkup": {"minutes": 20, "estimate": 48},
    "vaccination": {"minutes": 15, "estimate": 62},
    "dental": {"minutes": 40, "estimate": 95},
    "nail_trim": {"minutes": 10, "estimate": 14},
}


class BookingError(Exception):
    pass


class Clinic:
    def __init__(self):
        self.clients = {}
        self.slots = {}
        self.drafts = {}
        self.bookings = {}
        self._ids = itertools.count(1)

    def add_client(self, client_id, name, pets=()):
        self.clients[client_id] = {"name": name, "pets": list(pets)}

    def add_slot(self, slot_id, start):
        self.slots[slot_id] = {"start": start, "taken": False}

    def start(self, client_id, now):
        if client_id not in self.clients:
            raise BookingError("unknown client")
        draft_id = next(self._ids)
        self.drafts[draft_id] = {"client": client_id, "started": now, "data": {}}
        return draft_id

    def next_step(self, draft_id):
        data = self._draft(draft_id)["data"]
        for step in STEPS:
            if step not in data:
                return step
        return None

    def set_step(self, draft_id, step, value):
        draft = self._draft(draft_id)
        if step != self.next_step(draft_id):
            raise BookingError("steps must be done in order")
        if step == "pet" and value not in self.clients[draft["client"]]["pets"]:
            raise BookingError("unknown pet")
        if step == "service" and value not in SERVICES:
            raise BookingError("unknown service")
        if step == "slot" and (value not in self.slots or self.slots[value]["taken"]):
            raise BookingError("slot not available")
        if step == "details" and not str(value).strip():
            raise BookingError("a contact number is required")
        draft["data"][step] = value

    def summary(self, draft_id):
        data = self._draft(draft_id)["data"]
        service = SERVICES[data["service"]]
        return {
            "pet": data["pet"],
            "service": data["service"],
            "start": self.slots[data["slot"]]["start"],
            "estimate": service["estimate"],
            "policy": "Please give 24 hours notice to cancel or a fee applies.",
        }

    def confirm(self, draft_id):
        if self.next_step(draft_id) != "confirm":
            raise BookingError("booking is incomplete")
        draft = self.drafts.pop(draft_id)
        slot = self.slots[draft["data"]["slot"]]
        if slot["taken"]:
            raise BookingError("slot not available")
        slot["taken"] = True
        booking = dict(draft["data"], client=draft["client"])
        self.bookings[draft_id] = booking
        return booking

    def free_slots(self, day):
        return sorted(
            slot_id for slot_id, slot in self.slots.items()
            if not slot["taken"] and slot["start"].date() == day
        )

    def _draft(self, draft_id):
        if draft_id not in self.drafts:
            raise BookingError("no such booking in progress")
        return self.drafts[draft_id]
