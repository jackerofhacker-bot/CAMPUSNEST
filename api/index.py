"""
Vercel Serverless Function Entry Point for CAMPUSNEST API
Routes all /api/* requests to FastAPI application instance.
"""
import sys
import os

# Add root directory to python search path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from backend.api import app

# Export ASGI application for Vercel
# Vercel looks for 'app', 'application' or 'handler'
handler = app
