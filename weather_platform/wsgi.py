"""
WSGI config for weather_platform project.
"""
import os
import shutil
from pathlib import Path
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'weather_platform.settings')

# Ensure SQLite database is copied to writable /tmp on Vercel
if 'VERCEL' in os.environ:
    base_dir = Path(__file__).resolve().parent.parent
    base_db = base_dir / 'db.sqlite3'
    tmp_db = Path('/tmp/db.sqlite3')
    if base_db.exists() and not tmp_db.exists():
        try:
            shutil.copy2(base_db, tmp_db)
        except Exception:
            pass

application = get_wsgi_application()

# If running on Vercel and tables don't exist yet, run migrations
if 'VERCEL' in os.environ:
    try:
        from django.core.management import call_command
        call_command('migrate', interactive=False)
    except Exception:
        pass

app = application
