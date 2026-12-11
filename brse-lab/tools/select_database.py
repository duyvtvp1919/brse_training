"""Select the backend after setup, without printing connection secrets."""

import sys
from pathlib import Path

engine = sys.argv[1] if len(sys.argv) > 1 else ""
if engine not in ("sqlite", "mariadb"):
    raise SystemExit("Use: select_database.py mariadb|sqlite")
path = Path(__file__).resolve().parents[1] / ".env"
lines = path.read_text(encoding="utf-8").splitlines()
lines = [line for line in lines if not line.startswith("DB_ENGINE=")]
path.write_text("\n".join(lines + ["DB_ENGINE=" + engine]) + "\n", encoding="utf-8")
print("Selected " + engine + ". Restart the application to apply.")
