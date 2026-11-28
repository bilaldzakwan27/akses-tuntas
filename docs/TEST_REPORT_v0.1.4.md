# v0.1.4 candidate — verification status

Previous v0.1.3 report (39 historical passing tests): `TEST_REPORT_v0.1.3.md`. Do not treat this as a result for v0.1.4.

Checks actually run for v0.1.4:
- Python compileall for core/config/scripts: passed.
- Node syntax check for app.js: passed.
- Standalone Pillow normalization: JPEG, PNG and WebP converted to JPEG at longest edge 1600 px; output EXIF absent in tested samples; corrupt and >5 MB files rejected.

Not run: Django integration/regression tests, migration, browser/keyboard/screen-reader QA. Django was absent and package installation failed because network/DNS was unavailable. Five new Django test methods cover photo optionality, persisted JPEG, invalid upload, oversized upload, and permission/trash/restore behavior. Run `python manage.py test`, `python manage.py makemigrations --check --dry-run`, and manual tests described in UPDATE_v0.1.4.md before release. No user or field research was conducted. Verification and recurrence remain Final Day tasks.
