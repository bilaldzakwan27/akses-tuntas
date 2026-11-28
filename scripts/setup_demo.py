#!/usr/bin/env python3
"""Bootstrap a local demo without asking the user to edit source code."""
import argparse
from pathlib import Path
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description="Siapkan demo lokal AksesTuntas.")
    parser.add_argument("--skip-install", action="store_true", help="Gunakan dependensi yang telah terpasang di .venv.")
    args = parser.parse_args()
    if sys.version_info < (3, 12):
        raise SystemExit("Gunakan Python 3.12 atau lebih baru.")
    venv_path = ROOT / ".venv"
    python = venv_path / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    if not python.exists():
        print("Membuat lingkungan Python lokal...", flush=True)
        venv.EnvBuilder(with_pip=True).create(venv_path)
    commands = []
    if not args.skip_install:
        commands.append([str(python), "-m", "pip", "install", "-r", "requirements.txt"])
    commands += [[str(python), "manage.py", action] for action in ("migrate", "seed_demo", "check")]
    for cmd in commands:
        subprocess.run(cmd, cwd=ROOT, check=True)
    print("\nDemo siap. Jalankan server:")
    print("  .venv\\Scripts\\python manage.py runserver" if sys.platform == "win32" else "  .venv/bin/python manage.py runserver")
    print("Buka http://127.0.0.1:8000/ dan pilih akun demo pada halaman masuk petugas.")


if __name__ == "__main__":
    main()
