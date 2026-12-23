"""Practice tracking for Practice Pal."""
import datetime as dt


class Studio:
    def __init__(self):
        self.learners = {}
        self.log = []

    def add_learner(self, learner_id, name, teacher, joined):
        self.learners[learner_id] = {
            "name": name, "teacher": teacher, "joined": joined,
            "days_per_week": 3, "pieces": [],
        }

    def assign(self, learner_id, pieces, days_per_week):
        """Teacher sets the pieces and how many days a week to practise."""
        if not 1 <= days_per_week <= 7:
            raise ValueError("days_per_week must be 1 to 7")
        learner = self.learners[learner_id]
        learner["pieces"] = list(pieces)
        learner["days_per_week"] = days_per_week

    def record(self, learner_id, day, minutes):
        if learner_id not in self.learners:
            raise KeyError(learner_id)
        if minutes <= 0:
            raise ValueError("minutes must be positive")
        self.log.append({"learner": learner_id, "day": day, "minutes": minutes})

    def days_practised(self, learner_id, start, end):
        return sorted({
            e["day"] for e in self.log
            if e["learner"] == learner_id and start <= e["day"] <= end
        })

    def week_progress(self, learner_id, today):
        monday = today - dt.timedelta(days=today.weekday())
        done = len(self.days_practised(learner_id, monday, today))
        return done, self.learners[learner_id]["days_per_week"]

    def minutes_this_week(self, learner_id, today):
        monday = today - dt.timedelta(days=today.weekday())
        return sum(
            e["minutes"] for e in self.log
            if e["learner"] == learner_id and monday <= e["day"] <= today
        )

    def add_piece(self, learner_id, piece):
        pieces = self.learners[learner_id]["pieces"]
        if piece not in pieces:
            pieces.append(piece)

    def finish_piece(self, learner_id, piece):
        self.learners[learner_id]["pieces"].remove(piece)

    def pupils_of(self, teacher):
        return sorted(i for i, l in self.learners.items() if l["teacher"] == teacher)

    def teacher_overview(self, teacher, today):
        """What a teacher sees before the weekly lesson."""
        overview = []
        for learner_id in self.pupils_of(teacher):
            done, target = self.week_progress(learner_id, today)
            overview.append({
                "name": self.learners[learner_id]["name"],
                "days": done,
                "target": target,
                "minutes": self.minutes_this_week(learner_id, today),
            })
        return overview

    def home_screen(self, learner_id, today):
        learner = self.learners[learner_id]
        done, target = self.week_progress(learner_id, today)
        return {
            "greeting": "Hi %s" % learner["name"],
            "pieces": learner["pieces"],
            "week": "%d of %d days" % (done, target),
            "minutes": self.minutes_this_week(learner_id, today),
        }

    def active_in_week(self, learner_id, week_number):
        """True if the learner practised in the given week after joining (1 = first)."""
        joined = self.learners[learner_id]["joined"]
        start = joined + dt.timedelta(days=7 * (week_number - 1))
        return bool(self.days_practised(learner_id, start, start + dt.timedelta(days=6)))
