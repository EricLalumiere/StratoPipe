"""
Django settings for stratopipe project.
"""
from pathlib import Path
from dotenv import load_dotenv
import os

from django.core.exceptions import ImproperlyConfigured

load_dotenv(Path(__file__).resolve().parent.parent / '.env')

# Base directory path
BASE_DIR = Path(__file__).resolve().parent.parent

# Debug mode: off unless explicitly enabled
DEBUG = os.getenv('DJANGO_DEBUG', 'false').lower() == 'true'

# Secret key: comes from the environment, with a throwaway value for local debugging only
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', '')
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured(
            'Set DJANGO_SECRET_KEY, or DJANGO_DEBUG=true for local development. '
            'Copying .env.example to .env is the quickest way to start.'
        )
    SECRET_KEY = 'insecure-local-development-key-do-not-use-in-production'

# Allowed hosts for the application (comma-separated in the environment)
ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')
    if host.strip()
]

# Installed apps for the project
INSTALLED_APPS = [
    'daphne',  # must come first so runserver serves ASGI/WebSockets
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Project apps
    'authentication',
    'assets',
    'tasks',
    'collaboration',
    'projects',
    # Third-party apps
    'corsheaders',  # Added for handling CORS
    'rest_framework',
    'channels',
    'versions',
]

# Middleware for request handling
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # Added for CORS
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# URL configuration
ROOT_URLCONF = 'stratopipe.urls'

# Template settings
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [
            BASE_DIR / "frontend" / "public"  # serve templates from frontend/public
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]
# Ensure Django can find templates in the frontend public directory.
# This allows references like 'registration/password_reset_*.html' to resolve to
# frontend/public/registration/*.html without moving any files.
TEMPLATES[0]["DIRS"] = list(TEMPLATES[0].get("DIRS", [])) + [BASE_DIR / "frontend" / "public"]

# WSGI application settings
WSGI_APPLICATION = 'stratopipe.wsgi.application'
ASGI_APPLICATION = 'stratopipe.asgi.application'

# Redis backs both Channels and Celery. Without it, Channels stays in-process
# and Celery tasks run inline, so the project still works on a bare checkout.
REDIS_URL = os.getenv('REDIS_URL', '')
if REDIS_URL:
    CHANNEL_LAYERS = {
        'default': {
            'BACKEND': 'channels_redis.core.RedisChannelLayer',
            'CONFIG': {'hosts': [REDIS_URL]},
        }
    }
    CELERY_BROKER_URL = REDIS_URL
    CELERY_RESULT_BACKEND = REDIS_URL
else:
    CHANNEL_LAYERS = {'default': {'BACKEND': 'channels.layers.InMemoryChannelLayer'}}
    CELERY_TASK_ALWAYS_EAGER = True

# Database configuration
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation settings
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization settings
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files configuration
STATIC_URL = '/static/'

STATICFILES_DIRS = [
    BASE_DIR / "frontend" / "public",
]

# Define the directory where static files will be collected
STATIC_ROOT = BASE_DIR / 'staticfiles'

# User uploads
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Authentication settings
AUTH_USER_MODEL = 'authentication.CustomUser'  # Custom user model

# CORS Configuration
CORS_ALLOWED_ORIGINS = [
    'http://localhost:3000',  # Frontend development server
    'http://127.0.0.1:3000',  # Alternate local address
    'http://localhost:3001',  # Frontend development server (alternative port)
    'http://127.0.0.1:3001',  # Alternate local address (alternative port)
    'http://localhost:8000',  # Django backend server
    'http://127.0.0.1:8000',  # Django backend server
    'http://localhost:8001',  # Django backend server (alternative port)
    'http://127.0.0.1:8001',  # Django backend server (alternative port)
    'http://localhost:63342',  # Allow requests from your frontend
    'http://127.0.0.1:63342',
]

CORS_ALLOW_METHODS = [
    'GET',
    'POST',
    'PUT',
    'DELETE',
    'OPTIONS',
]

CORS_ALLOW_CREDENTIALS = True

# Add (or extend) this list to trust the frontend origins for CSRF:
CSRF_TRUSTED_ORIGINS = [
    'http://localhost:3000',
    'http://127.0.0.1:3000',
    'http://localhost:3001',
    'http://127.0.0.1:3001',
    'http://localhost:8001',
    'http://127.0.0.1:8001',
]

# Email configuration
# For development, default to console backend (prints emails to stdout).
# To use a real SMTP server, set EMAIL_BACKEND and the SMTP vars in your .env.
EMAIL_BACKEND = os.getenv(
    "EMAIL_BACKEND",
    "django.core.mail.backends.console.EmailBackend" if DEBUG else "django.core.mail.backends.smtp.EmailBackend",
)

DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "no-reply@example.com")

# Route emails to console in development, so password reset "emails" show up in the runserver console.
if DEBUG:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
    # Ensure no accidental SMTP usage in dev
    EMAIL_HOST = ""
    EMAIL_PORT = ""
    EMAIL_HOST_USER = ""
    EMAIL_HOST_PASSWORD = ""
    EMAIL_USE_TLS = False
    EMAIL_USE_SSL = False
else:
    # SMTP settings (used when EMAIL_BACKEND is SMTP)
    EMAIL_HOST = os.getenv("EMAIL_HOST", "")
    EMAIL_PORT = int(os.getenv("EMAIL_PORT", "0") or 0)  # e.g., 587 for TLS, 465 for SSL
    EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
    EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
    EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "true").lower() == "true"
    EMAIL_USE_SSL = os.getenv("EMAIL_USE_SSL", "false").lower() == "true"
    EMAIL_TIMEOUT = int(os.getenv("EMAIL_TIMEOUT", "10"))

    # Optional: the address that error emails come from (if you use ADMINS/MAIL_ADMINs)
    SERVER_EMAIL = os.getenv("SERVER_EMAIL", DEFAULT_FROM_EMAIL)
