"""Flask backend for the St. Joseph's College chatbot.   Run:  python app.py"""
import time

from flask import Flask, jsonify, render_template, request, session
from pymongo.errors import PyMongoError
from werkzeug.security import check_password_hash

import config
import engine
from repo import MongoRepo

app = Flask(__name__)
app.config.update(SECRET_KEY=config.SECRET_KEY, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

repo = MongoRepo(config.MONGO_URI, config.DB_NAME)
try:
    repo.ensure_seeded()
except PyMongoError as exc:                      # app still starts; API returns a clear 503
    print(f"\n[!] Cannot reach MongoDB at {config.MONGO_URI}: {exc}\n    Start MongoDB (or set MONGO_URI) and restart.\n")

_fails = {}      # (ip, roll) -> [count, first_fail_time]


def _locked(key):
    rec = _fails.get(key)
    if not rec:
        return False
    if time.time() - rec[1] > config.LOGIN_LOCK_SECONDS:
        _fails.pop(key, None)
        return False
    return rec[0] >= config.LOGIN_MAX_FAILS


def _fail(key):
    rec = _fails.setdefault(key, [0, time.time()])
    rec[0] += 1


@app.errorhandler(PyMongoError)
def db_down(_exc):
    return jsonify(error="database_unavailable", message="Database is not reachable right now."), 503


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()[:300]
    lang = data.get("lang") if data.get("lang") in ("en", "ta") else "en"
    if not message:
        return jsonify(error="empty_message"), 400
    reply, new_state = engine.respond(message, lang, session.get("state"), repo,
                                      logged_in_roll=session.get("student"),
                                      results_enabled=config.RESULTS_ENABLED)
    session["state"] = new_state
    return jsonify(reply)


@app.get("/api/locations")
def locations():
    return jsonify(repo.locations())


@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    roll = (data.get("roll_no") or "").strip().upper()[:20]
    password = data.get("password") or ""
    key = (request.remote_addr, roll)
    if _locked(key):
        return jsonify(ok=False, error="locked", message="Too many wrong attempts. Try again in a few minutes."), 429
    student = repo.student_with_hash(roll) if roll else None
    if not student or not check_password_hash(student.get("password_hash", ""), password):
        _fail(key)
        return jsonify(ok=False, error="invalid", message="Wrong user ID or password."), 401
    _fails.pop(key, None)
    session["student"] = student["roll_no"]
    student.pop("password_hash", None)
    return jsonify(ok=True, student=student)


@app.post("/api/logout")
def logout():
    session.pop("student", None)
    return jsonify(ok=True)


@app.get("/api/me")
def me():
    roll = session.get("student")
    student = repo.student(roll) if roll else None
    return jsonify(logged_in=bool(student), student=student)


@app.get("/api/health")
def health():
    try:
        repo.ping()
        return jsonify(status="ok", mongo="connected")
    except PyMongoError:
        return jsonify(status="degraded", mongo="unreachable"), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
