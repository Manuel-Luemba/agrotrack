from .base import *  # noqa

DEBUG = True

ALLOWED_HOSTS = ["*"]

# Em desenvolvimento, usar ficheiros locais em vez de S3
DEFAULT_FILE_STORAGE = "django.core.files.storage.FileSystemStorage"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# CORS permissivo em dev
CORS_ALLOW_ALL_ORIGINS = True

# Email: print no terminal em dev
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
