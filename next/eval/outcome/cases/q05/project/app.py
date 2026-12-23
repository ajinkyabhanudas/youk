"""Lesson booking and reminders for Lingua Loop."""
import datetime as dt
import itertools

REMINDER_LEAD = dt.timedelta(hours=24)


class Gateway:
    """Stand-in for the SMS provider. Delivery receipts arrive later by callback."""

    def __init__(self):
        self.outbox = []

    def send(self, phone, text):
        message_id = "m%d" % (len(self.outbox) + 1)
        self.outbox.append((message_id, phone, text))
        return message_id


class Studio:
    def __init__(self, gateway=None):
        self.gateway = gateway or Gateway()
        self.students = {}
        self.lessons = {}
        self.reminders = {}
        self._ids = itertools.count(1)

    def add_student(self, student_id, name, phone):
        if not phone.startswith("+"):
            raise ValueError("phone numbers include the country code")
        self.students[student_id] = {"name": name, "phone": phone}

    def book(self, student_id, tutor, start):
        if student_id not in self.students:
            raise KeyError(student_id)
        for lesson in self.lessons.values():
            if lesson["tutor"] == tutor and lesson["start"] == start:
                raise ValueError("tutor already booked")
        lesson_id = next(self._ids)
        self.lessons[lesson_id] = {
            "student": student_id, "tutor": tutor, "start": start, "attended": None,
        }
        return lesson_id

    def cancel(self, lesson_id, now):
        """Cancel a lesson. Returns True if the credit goes back to the student."""
        lesson = self.lessons.pop(lesson_id)
        self.reminders.pop(lesson_id, None)
        return lesson["start"] - now >= dt.timedelta(hours=12)

    def upcoming(self, student_id, now):
        return sorted(
            (l["start"], l["tutor"]) for l in self.lessons.values()
            if l["student"] == student_id and l["start"] > now
        )

    def timetable(self, tutor, day):
        return sorted(
            (l["start"], l["student"]) for l in self.lessons.values()
            if l["tutor"] == tutor and l["start"].date() == day
        )

    def due_reminders(self, now):
        return [
            lesson_id for lesson_id, lesson in self.lessons.items()
            if lesson_id not in self.reminders and now < lesson["start"] <= now + REMINDER_LEAD
        ]

    def send_reminders(self, now):
        for lesson_id in self.due_reminders(now):
            lesson = self.lessons[lesson_id]
            student = self.students[lesson["student"]]
            text = "Lesson with %s on %s UTC" % (lesson["tutor"], lesson["start"].strftime("%a %H:%M"))
            message_id = self.gateway.send(student["phone"], text)
            self.reminders[lesson_id] = {"message_id": message_id, "status": "sent", "delivered_at": None}

    def record_receipt(self, message_id, when):
        for reminder in self.reminders.values():
            if reminder["message_id"] == message_id:
                reminder["delivered_at"] = when
                return True
        return False

    def mark_attendance(self, lesson_id, attended):
        self.lessons[lesson_id]["attended"] = bool(attended)

    def no_show_rate(self, since):
        marked = [l for l in self.lessons.values() if l["start"] >= since and l["attended"] is not None]
        if not marked:
            return 0.0
        return sum(not l["attended"] for l in marked) / len(marked)
