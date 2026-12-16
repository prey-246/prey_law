"""Entry point for hosting. Locally: uvicorn app:app"""
import os

os.environ.setdefault("PARAM_DAILY_TEXTS", "4000")   # must be set before src is imported

from src.app import app  # noqa: E402,F401
