from .base import *  # noqa: F403
from .base import BASE_DIR, env, mysql_database

DEBUG = True
SECRET_KEY = "dev-only-not-a-secret"  # noqa: S105
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]

# MySQL 8.4 is the supported database. SQLite is a zero-setup local convenience.
if env.text("DB_NAME", ""):
    DATABASES = {"default": mysql_database()}
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "dev.sqlite3",
            "OPTIONS": {"transaction_mode": "IMMEDIATE", "timeout": 20},
        }
    }

# Without a broker, run tasks inline so agent workflows still complete locally.
CELERY_TASK_ALWAYS_EAGER = env.flag("CELERY_TASK_ALWAYS_EAGER", not env.text("REDIS_URL", ""))
