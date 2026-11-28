"""Intentionally public credentials for the synthetic, local demo only."""

DEMO_FACILITY_NAME = "Balai Layanan Melati (simulasi)"
DEMO_PASSWORD = "AksesDemo2026!"
DEMO_ACCOUNTS = (
    {"role": "manager", "label": "Pengelola", "username": "demo_pengelola", "first_name": "Nadia", "password": DEMO_PASSWORD},
    {"role": "worker", "label": "Petugas perbaikan", "username": "demo_petugas", "first_name": "Bima", "password": DEMO_PASSWORD},
    {"role": "checker", "label": "Pemeriksa", "username": "demo_pemeriksa", "first_name": "Sari", "password": DEMO_PASSWORD},
)
DEMO_USERNAMES = frozenset(account["username"] for account in DEMO_ACCOUNTS)
