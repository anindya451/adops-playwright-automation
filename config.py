import os
from dotenv import load_dotenv

# Load variables from .env if it exists
load_dotenv()

# --- GENERAL CONFIGURATION ---
# Uses .env values if present, otherwise defaults to the strings below
BASE_URL = os.getenv("BASE_URL", "https://dsp.yahooinc.com/app/dashboard")
USER_IDENTIFIER = os.getenv("USER_IDENTIFIER", "YourUserName")

# --- ADVANCED CONFIGURATION ---
AUTH_FILE = os.getenv("AUTH_FILE", "auth.json")
VIEWPORT_WIDTH = 1600
VIEWPORT_HEIGHT = 900
