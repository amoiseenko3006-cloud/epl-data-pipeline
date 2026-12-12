from dotenv import load_dotenv
import os
from pathlib import Path

load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env")
API_FOOTBALL_KEY = os.getenv("API_FOOTBALL_KEY")
PITCH_API_KEY = os.getenv("PITCH_API_KEY")
API_FOOTBALL_URL = os.getenv("API_FOOTBALL_URL")
PITCH_API_URL = os.getenv("PITCH_API_URL")

settings = {
    "API_FOOTBALL_KEY": API_FOOTBALL_KEY,
    "PITCH_API_KEY": PITCH_API_KEY, 
    "API_FOOTBALL_URL": API_FOOTBALL_URL,
    "PITCH_API_URL": PITCH_API_URL
}

for name, value in settings.items():
    if not value:
        raise ValueError(f"{name} не задан в .env")