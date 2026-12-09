"""Central settings. Override any of these with environment variables."""
import os

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")   # or a MongoDB Atlas URI
DB_NAME = os.getenv("DB_NAME", "sjc_chatbot")

# IMPORTANT: set a long random value in production.
SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-before-deploying")

# Set RESULTS_ENABLED=false to switch OFF the exam-result lookup completely.
RESULTS_ENABLED = os.getenv("RESULTS_ENABLED", "true").lower() == "true"

# Login brute-force protection: max wrong passwords per roll number + IP
LOGIN_MAX_FAILS = int(os.getenv("LOGIN_MAX_FAILS", "5"))
LOGIN_LOCK_SECONDS = int(os.getenv("LOGIN_LOCK_SECONDS", "300"))
