"""Vercel serverless entry point: serves the Flask API under /api."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from werkzeug.middleware.dispatcher import DispatcherMiddleware  # noqa: E402
from app import app as flask_app  # noqa: E402

app = DispatcherMiddleware(flask_app, {'/api': flask_app})
