"""Django settings for Kisan Kural.

Every setting has a safe default so the app starts with no .env file.
Blank API keys mean the app serves demo data.
"""
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Load root .env for local runs unless running unit tests (which expect deterministic defaults).
_ENV_PATH = BASE_DIR.parent / ".env"
if _ENV_PATH.exists() and "test" not in sys.argv:
    for _line in _ENV_PATH.read_text(encoding="utf-8").splitlines():
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _v = _line.split("=", 1)
            os.environ.setdefault(_k.strip(), _v.strip())


def env(name, default=""):
    value = os.environ.get(name)
    return value.strip() if value and value.strip() else default


def env_bool(name, default=False):
    return env(name, "1" if default else "0").lower() in ("1", "true", "yes", "on")


SECRET_KEY = env("DJANGO_SECRET_KEY", "insecure-dev-only-kisan-kural-key-change-me")
DEBUG = env_bool("DEBUG", False)
ALLOWED_HOSTS = [h.strip() for h in env("ALLOWED_HOSTS", "localhost").split(",") if h.strip()]
# nginx always forwards with Host: backend; local tools use 127.0.0.1.
for _host in ("localhost", "127.0.0.1", "backend", "testserver"):
    if _host not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(_host)

# External services (blank = demo data / browser speech fallback)
SARVAM_API_KEY = env("SARVAM_API_KEY")
SARVAM_BASE_URL = env("SARVAM_BASE_URL", "https://api.sarvam.ai")
SARVAM_STT_MODEL = env("SARVAM_STT_MODEL", "saarika:v2.5")
SARVAM_TTS_MODEL = env("SARVAM_TTS_MODEL", "bulbul:v3")
SARVAM_TTS_SPEAKER = env("SARVAM_TTS_SPEAKER", "priya")
SARVAM_CHAT_MODEL = env("SARVAM_CHAT_MODEL", "sarvam-105b-conversations")
SARVAM_VISION_MODEL = env("SARVAM_VISION_MODEL", "gemma4")
SARVAM_TIMEOUT = float(env("SARVAM_TIMEOUT", "12"))
WEATHER_API_KEY = env("WEATHER_API_KEY")
MANDI_API_KEY = env("MANDI_API_KEY")
VISION_API_KEY = env("VISION_API_KEY")
VISION_MODEL = env("VISION_MODEL", "gemini-2.0-flash")
EXTERNAL_TIMEOUT = float(env("EXTERNAL_TIMEOUT", "15"))
CALL_CENTER_NUMBER = env("CALL_CENTER_NUMBER", "1800-180-1551")

DATA_DIR = Path(env("DATA_DIR", str(BASE_DIR / "data")))
DATA_DIR.mkdir(parents=True, exist_ok=True)

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "core",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "kisankural.urls"
APPEND_SLASH = False

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "kisankural.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": DATA_DIR / "db.sqlite3",
    }
}

LANGUAGE_CODE = "en-us"
TIME_ZONE = env("TIME_ZONE", "Asia/Kolkata")
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = DATA_DIR / "static"
MEDIA_URL = "/api/media/"
MEDIA_ROOT = DATA_DIR / "media"
DATA_UPLOAD_MAX_MEMORY_SIZE = 15 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": [
        "rest_framework.parsers.JSONParser",
        "rest_framework.parsers.MultiPartParser",
        "rest_framework.parsers.FormParser",
    ],
    "UNAUTHENTICATED_USER": None,
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": env("LOG_LEVEL", "INFO")},
}
