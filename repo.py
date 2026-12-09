"""MongoDB access layer. The chat engine only talks to this small interface,
so it can be tested with an in-memory fake (see tests/test_engine.py)."""
from pymongo import MongoClient

import seed_data


class MongoRepo:
    def __init__(self, uri, db_name):
        self.client = MongoClient(uri, serverSelectionTimeoutMS=4000)
        self.db = self.client[db_name]

    def ensure_seeded(self):
        """Fill an empty database so `python app.py` works out of the box."""
        if self.db.college.count_documents({}) == 0:
            seed_data.seed(self.db)

    def ping(self):
        self.client.admin.command("ping")

    # ---- public info ----
    def college(self):
        return self.db.college.find_one({}, {"_id": 0}) or {}

    def courses(self):
        return list(self.db.courses.find({}, {"_id": 0}))

    def schemes(self):
        return list(self.db.schemes.find({}, {"_id": 0}))

    def locations(self):
        return list(self.db.locations.find({}, {"_id": 0}))

    # ---- students / results ----
    def student(self, roll_no):
        return self.db.students.find_one({"roll_no": roll_no.upper()}, {"_id": 0, "password_hash": 0})

    def student_with_hash(self, roll_no):
        return self.db.students.find_one({"roll_no": roll_no.upper()}, {"_id": 0})

    def result(self, roll_no, semester):
        return self.db.results.find_one({"roll_no": roll_no.upper(), "semester": int(semester)}, {"_id": 0})

    def results_for(self, roll_no):
        return list(self.db.results.find({"roll_no": roll_no.upper()}, {"_id": 0}).sort("semester", 1))
