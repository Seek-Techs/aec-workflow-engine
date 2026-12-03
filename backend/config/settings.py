"""Django settings for the AEC Workflow Engine."""
import os
import json
from pathlib import Path
from dotenv import load_dotenv
BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "unsafe-development-key-change-before-deployment")
DEBUG = os.getenv("DJANGO_DEBUG", "0").lower() in {"1", "true", "yes"}
ALLOWED_HOSTS = [h.strip() for h in os.getenv("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if h.strip()]
INSTALLED_APPS = [
    "django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions",
    "django.contrib.staticfiles", "apps.health", "apps.evidence", "apps.decisions", "apps.history",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = []
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"
DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql",
    "NAME": os.getenv("DB_NAME", "aec_workflow"),
    "USER": os.getenv("DB_USER", "aec_workflow"),
    "PASSWORD": os.getenv("DB_PASSWORD", "change-this-password"),
    "HOST": os.getenv("DB_HOST", "127.0.0.1"),
    "PORT": os.getenv("DB_PORT", "5432"),
    "CONN_MAX_AGE": 60,
    "OPTIONS": {"connect_timeout": 5},
}}
EVIDENCE_MAX_UPLOAD_BYTES = 50 * 1024 * 1024
MEDIA_ROOT = os.getenv("MEDIA_ROOT", str(BASE_DIR / "var" / "media"))
MEDIA_URL = "/media/"
LANGUAGE_CODE = "en-gb"
TIME_ZONE = "Africa/Lagos"
USE_I18N = True
USE_TZ = True
STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Project-keyed, deployment-controlled authorisation manifests for the one-time
# trust-root bootstrap. Empty by default: bootstrap is unavailable until an
# external project authority has been reviewed and provisioned out of band.
AEC_TRUST_BOOTSTRAP_MANIFESTS = json.loads(
    os.getenv("AEC_TRUST_BOOTSTRAP_MANIFESTS", "{}")
)
if not isinstance(AEC_TRUST_BOOTSTRAP_MANIFESTS, dict):
    raise ValueError("AEC_TRUST_BOOTSTRAP_MANIFESTS must be a JSON object keyed by project UUID.")
