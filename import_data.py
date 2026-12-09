"""
Load REAL students and exam results from CSV files into MongoDB.
(Ask the college Exam Cell for the data. The bot shows exactly what is imported.)

  python import_data.py students students.csv
  python import_data.py results  results.csv  [--pass-percent 40]
  python import_data.py remove-demo            # delete the fake demo students/results

students.csv columns : roll_no,name,department,year,dob,email,phone,password
                       (password is stored hashed; suggest e.g. date of birth ddmmyyyy)
results.csv columns  : roll_no,semester,exam_session,academic_year,subject_code,subject_name,marks,max_marks,grade
                       (one row per subject; rows with the same roll_no+semester are grouped)
"""
import argparse
import csv
from collections import OrderedDict

from pymongo import MongoClient
from werkzeug.security import generate_password_hash

import config


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["students", "results", "remove-demo"])
    ap.add_argument("file", nargs="?")
    ap.add_argument("--pass-percent", type=float, default=40.0,
                    help="minimum %% per subject to count as PASS (adjust to the college's rule)")
    args = ap.parse_args()
    db = MongoClient(config.MONGO_URI)[config.DB_NAME]

    if args.kind == "remove-demo":
        a = db.students.delete_many({"demo": True}).deleted_count
        b = db.results.delete_many({"demo": True}).deleted_count
        print(f"Removed {a} demo students and {b} demo results.")
        return

    if not args.file:
        ap.error("CSV file required")

    with open(args.file, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    if args.kind == "students":
        for r in rows:
            roll = r["roll_no"].strip().upper()
            doc = {"roll_no": roll, "name": r["name"].strip(), "department": r.get("department", "").strip(),
                   "year": r.get("year", "").strip(), "dob": r.get("dob", "").strip(),
                   "email": r.get("email", "").strip(), "phone": r.get("phone", "").strip(), "demo": False,
                   "password_hash": generate_password_hash(r["password"])}
            db.students.replace_one({"roll_no": roll}, doc, upsert=True)
        print(f"Imported {len(rows)} students.")
    else:
        groups = OrderedDict()
        for r in rows:
            key = (r["roll_no"].strip().upper(), int(r["semester"]))
            g = groups.setdefault(key, {"meta": r, "subjects": []})
            g["subjects"].append({"code": r["subject_code"].strip(), "name": r["subject_name"].strip(),
                                  "marks": float(r["marks"]) if "." in r["marks"] else int(r["marks"]),
                                  "max": int(r["max_marks"]), "grade": r.get("grade", "").strip()})
        for (roll, sem), g in groups.items():
            subs, m = g["subjects"], g["meta"]
            total, mx = sum(s["marks"] for s in subs), sum(s["max"] for s in subs)
            passed = all(s["marks"] >= args.pass_percent / 100 * s["max"] for s in subs)
            db.results.replace_one({"roll_no": roll, "semester": sem}, {
                "roll_no": roll, "semester": sem, "exam_session": m["exam_session"].strip(),
                "academic_year": m["academic_year"].strip(), "subjects": subs, "total": total,
                "max_total": mx, "result": "PASS" if passed else "FAIL", "demo": False}, upsert=True)
        print(f"Imported {len(groups)} semester results.")


if __name__ == "__main__":
    main()
