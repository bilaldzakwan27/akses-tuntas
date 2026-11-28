# v0.1.5 candidate — verification status

Previous historical reports: `TEST_REPORT_v0.1.4.md` (syntax and standalone image processing checks only), `TEST_REPORT_v0.1.3.md` (39 tests passed on that version). These are not current integration results.

Current checks: Python compileall and Node syntax check; archive integrity checked. Django was unavailable and dependency installation failed. Django integration, database migration and browser/assistive technology checks have not been run. The updated seed test and four new tests cover fixed credentials, role login, credential-only upgrade, privileged-account collision and disabling demo access. Run `python manage.py test` and manual login checks described in `UPDATE_v0.1.5.md` before using in the competition. No user or field research conducted; Final Day tasks are unchanged.
