"""Hero checks and migration generation against disposable SQLite, no network."""
import os
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.update({
    "APP_ENV": "development", "DJANGO_DEBUG": "False", "DATABASE_URL": "sqlite:///:memory:",
    "CACHE_ENABLED": "False", "USE_CLOUDINARY_MEDIA": "False", "USE_R2_MEDIA": "False",
    "R2_LOCAL_PILOT_MANIFEST": "", "BOG_PAYMENTS_ENABLED": "False", "META_CAPI_ENABLED": "False",
    "EMAIL_BACKEND": "django.core.mail.backends.locmem.EmailBackend", "DJANGO_SETTINGS_MODULE": "config.settings",
})
import django
django.setup()
from django.conf import settings
from django.core.management import call_command
from django.test.utils import get_runner

assert settings.DATABASES["default"]["NAME"] == ":memory:"
settings.DATABASES["default"]["TEST"]["NAME"] = ":memory:"
settings.ALLOWED_HOSTS = ["testserver", "localhost"]
settings.SECURE_SSL_REDIRECT = False
with patch("socket.socket.connect", side_effect=AssertionError("Network disabled in hero checks")):
    if sys.argv[1:] == ["makemigrations"]:
        call_command("makemigrations", "pages", name="hero_slides")
    elif sys.argv[1:] == ["drift"]:
        call_command("makemigrations", check=True, dry_run=True)
    else:
        labels = sys.argv[1:] or ["pages.test_hero_slides"]
        sys.exit(bool(get_runner(settings)(verbosity=1, interactive=False).run_tests(labels)))
