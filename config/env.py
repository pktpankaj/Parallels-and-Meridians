"""Tiny typed environment reader, so settings never guess at a missing value."""

import os

from django.core.exceptions import ImproperlyConfigured

_MISSING = object()


def text(name, default=_MISSING):
    value = os.environ.get(name, "")
    if value:
        return value
    if default is _MISSING:
        raise ImproperlyConfigured(f"Environment variable {name} is required.")
    return default


def flag(name, default=False):
    value = os.environ.get(name, "")
    return default if not value else value.strip().lower() in {"1", "true", "yes", "on"}


def items(name, default=()):
    value = os.environ.get(name, "")
    return [part.strip() for part in value.split(",") if part.strip()] or list(default)
