"""Entry point for Render (or any WSGI server): gunicorn wsgi:app"""
from app import app, setup

setup()
