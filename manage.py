#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
from django.core.management import execute_from_command_line


def main():
    """Run administrative tasks."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ncepu_django.settings")
    if 'runserver' in sys.argv:
        sys.argv.append('--noreload')
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
