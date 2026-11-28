"""Run under the supported managed preview daemon; no persistent host secrets."""
import os
import argparse
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
python = root / ".venv/bin/python"
parser = argparse.ArgumentParser()
parser.add_argument("--host", default="127.0.0.1")
parser.add_argument("--port", default=os.environ.get("PORT", "3000"))
parser.add_argument("--strictPort", action="store_true")
args = parser.parse_args()
subprocess.run([str(python), "manage.py", "runserver", f"{args.host}:{args.port}", "--noreload"], cwd=root, check=True)
