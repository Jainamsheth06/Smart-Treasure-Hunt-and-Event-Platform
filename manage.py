#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
from pathlib import Path

def main():
    """Run administrative tasks."""
    base_dir = Path(__file__).resolve().parent
    
    # Auto-detect local virtualenv (.env or .venv) site-packages if not active
    venv_site = base_dir / '.env' / 'Lib' / 'site-packages'
    if venv_site.is_dir() and str(venv_site) not in sys.path:
        sys.path.insert(0, str(venv_site))

    # Load environment variables (.env.local or config.env)
    for env_file in ['.env.local', 'config.env', '.env']:
        p = base_dir / env_file
        if p.is_file():
            try:
                from dotenv import load_dotenv
                load_dotenv(p)
                break
            except ImportError:
                pass

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

    # If user ran `python manage.py runserver` without specifying a port,
    # default to 127.0.0.1:8080 to prevent Windows port 8000 permission conflicts
    if len(sys.argv) == 2 and sys.argv[1] == 'runserver':
        sys.argv.append('127.0.0.1:8080')
        print("\n" + "="*62)
        print("  🚀 AegisEvents Platform Starting...")
        print("  🌐 Access URL: http://127.0.0.1:8080/")
        print("="*62 + "\n")

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
