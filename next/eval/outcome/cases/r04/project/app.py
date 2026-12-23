"""Fernway Learning: courses, lessons and learner progress."""


class Fernway:
    def __init__(self):
        self.courses = {}
        self.lessons = {}
        self.enrolments = set()
        self.progress = {}

    def add_course(self, course_id, title, track):
        if track not in ("certificate", "leisure"):
            raise ValueError("unknown track")
        self.courses[course_id] = {"title": title, "track": track, "lessons": []}

    def add_lesson(self, lesson_id, course_id, title, seconds):
        if seconds <= 0:
            raise ValueError("lesson needs a duration")
        self.lessons[lesson_id] = {"course": course_id, "title": title, "seconds": seconds}
        self.courses[course_id]["lessons"].append(lesson_id)

    def enrol(self, learner, course_id):
        if course_id not in self.courses:
            raise KeyError(course_id)
        self.enrolments.add((learner, course_id))

    def watch(self, learner, lesson_id, seconds):
        """Record the furthest point reached. Playback restarts from the beginning."""
        lesson = self.lessons[lesson_id]
        if (learner, lesson["course"]) not in self.enrolments:
            raise PermissionError("not enrolled")
        furthest = max(self.progress.get((learner, lesson_id), 0), seconds)
        self.progress[(learner, lesson_id)] = min(furthest, lesson["seconds"])

    def completed(self, learner, lesson_id):
        seconds = self.lessons[lesson_id]["seconds"]
        return self.progress.get((learner, lesson_id), 0) >= seconds * 0.95

    def next_lesson(self, learner, course_id):
        for lesson_id in self.courses[course_id]["lessons"]:
            if not self.completed(learner, lesson_id):
                return lesson_id
        return None

    def course_progress(self, learner, course_id):
        lessons = self.courses[course_id]["lessons"]
        if not lessons:
            return 0.0
        return sum(self.completed(learner, x) for x in lessons) / len(lessons)

    def certificate_due(self, learner, course_id):
        return (self.courses[course_id]["track"] == "certificate"
                and self.course_progress(learner, course_id) == 1.0)

    def course_minutes(self, course_id):
        return round(sum(self.lessons[x]["seconds"] for x in self.courses[course_id]["lessons"]) / 60)

    def resume_course(self, learner):
        """Courses the learner has started but not finished."""
        return sorted(course for who, course in self.enrolments
                      if who == learner and 0 < self.course_progress(learner, course) < 1)

    def lesson_completion(self, lesson_id):
        started = [who for who, x in self.progress if x == lesson_id]
        if not started:
            return None
        return sum(self.completed(who, lesson_id) for who in started) / len(started)

    def catalogue(self, track=None):
        rows = [(cid, c["title"], len(c["lessons"]), self.course_minutes(cid))
                for cid, c in self.courses.items() if track in (None, c["track"])]
        return sorted(rows, key=lambda r: r[1])

    def transcript(self, learner):
        rows = []
        for who, course in sorted(self.enrolments):
            if who == learner:
                rows.append({"course": self.courses[course]["title"],
                             "progress": round(self.course_progress(learner, course), 2),
                             "certificate": self.certificate_due(learner, course)})
        return rows
