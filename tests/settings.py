"""Test settings: the real settings with an in-memory SQLite database."""

from project.settings import *

DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
