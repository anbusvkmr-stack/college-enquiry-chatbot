# St. Joseph's College (Cuddalore) Chatbot

Flask + MongoDB backend, HTML/CSS/JavaScript frontend. Online use (map tiles and voice need internet).

## Run it

```bash
# 1. Start MongoDB (local install, Docker, or a MongoDB Atlas URI)
docker run -d -p 27017:27017 --name mongo mongo:7        # optional, if you use Docker

# 2. Install and run
pip install -r requirements.txt
python seed_data.py          # optional: app.py seeds an empty database by itself
python app.py                # open http://localhost:5000
```

Settings (environment variables): `MONGO_URI`, `DB_NAME`, `SECRET_KEY`, `RESULTS_ENABLED`.
Offline engine tests (no MongoDB needed): `python -m unittest discover tests`

## Features

| Feature | How it works |
|---|---|
| Fees | "CS fees", "computer science fees in ug", "ai fees", "bba fees", "pg fees", "CS fees evlo?" |
| Timing, blocks, students (boys/girls), schemes, hostel, canteen, admission, placements, contact | answered from MongoDB |
| Campus map | Leaflet map; pins for every block, canteen, hostel, gate and ground. "Where is canteen?" opens the map on that pin |
| Exam results | type `result` (or just a roll no.) -> bot shows the student name -> asks which semester -> shows marks, exam session and year |
| Student details | only after login with roll number + password (hashed, with brute-force lock) |
| Tamil / English | header toggle; also understands Tanglish ("college timing enna?") and Tamil script |
| Voice | 🎙️ speaks your question (Web Speech API), 🔊 on every bot reply reads it aloud. No API key needed. Chrome / Edge recommended |

## Demo logins (FAKE data)

| User ID | Password |
|---|---|
| 24CS001 | demo@123 |
| 24CS002 | demo@123 |
| 24BA001 | demo@123 |

Demo results exist for 24CS001 (sem 1, 2), 24CS002 (sem 1), 24BA001 (sem 1). They are flagged DEMO in the chat.

## Replace sample data with real data (important)

The bot shows exactly what is in MongoDB and never invents marks. Before real use:

1. **Results & students**: get the data from the Exam Cell, then
   ```bash
   python import_data.py remove-demo
   python import_data.py students students.csv
   python import_data.py results  results.csv --pass-percent 40
   ```
   CSV formats are described at the top of `import_data.py`. If you do not want results online at all: `RESULTS_ENABLED=false`.
2. **Fees**: collection `courses`, field `fee`; set `verified: true` once confirmed (the "approximate" note disappears).
3. **Timing, student strength, hostel text**: collection `college`.
4. **Map pins**: collection `locations`. Open the map, click the exact spot to read lat/lng, update `lat`/`lng`.
5. Set a strong `SECRET_KEY`, and serve with HTTPS (e.g. `gunicorn app:app`) when you deploy.

## Files

```
app.py            Flask routes (/api/chat, /api/login, /api/locations ...)
engine.py         intent + language engine, result flow
repo.py           MongoDB access
seed_data.py      initial data (courses, fees, schemes, map pins, demo students)
import_data.py    CSV importer for real students/results
templates/index.html, static/style.css, static/app.js    frontend
tests/test_engine.py                                       offline tests
```

## Privacy note

Result lookup by roll number alone shows the student's name and marks to anyone who knows the number. If the college
wants stricter privacy, require login (or date of birth) before showing marks.
