# Upgrade v0.1.4 — foto opsional

This AI-assisted candidate is not yet a verified competition release. Review, test and record actual team contributions before submission.

1. Stop the server. Back up the whole project and `var/demo.sqlite3` (or PostgreSQL database).
2. Extract this archive separately. Copy `core`, `templates`, `static`, `docs`, `requirements.txt`, `README.md` and `VERSION` into the existing project. Keep the old `.venv`, `.env` and `var` directory. Do not seed again.
3. In the existing virtual environment run:

```sh
python -m pip install -r requirements.txt
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py test
python manage.py runserver
```

Windows: use `.venv\Scripts\python.exe` in place of `python` if the environment is not activated. Linux/macOS: use `.venv/bin/python`.

Migration 0003 creates a separate photo table, with no required photo on existing reports. Test the upgrade on a copy of the database first. If anything fails, stop and use the backed-up version. Do not claim integration tests passed until they actually pass. Browser QA: submit with/without photo; preview/remove; reject invalid photo and reselect or submit without photo; confirm authorized staff view and trash/restore behavior. Use synthetic images only. For new installation, follow README setup.

Photo: optional, one JPEG/PNG/WebP, at most 5 MB and 16 megapixels; re-encoded to JPEG with longest edge at most 1600 px, removing source metadata, stored in the database. No public photo link. Authorized staff can view on case detail; photo access follows the case's active status and role/facility permissions. It is preserved in the trash for restoration. Production would need additional upstream upload limits, storage/retention policy and deployment review. Browser file selection must be repeated after server validation errors; text inputs remain populated.
