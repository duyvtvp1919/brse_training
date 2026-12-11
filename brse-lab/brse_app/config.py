"""Environment settings shared by the HTTP server, services and test harness."""

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

if (ROOT / ".env").exists():
    for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())
ENV = os.getenv("APP_ENV", "dev")
if ENV not in ("dev", "test", "staging", "uat"):
    raise SystemExit("Demo supports dev/test/staging/uat only; no production mode.")
DB = Path(os.getenv("DB_PATH", str(ROOT / "data" / f"{ENV}.sqlite3")))
DB_ENGINE = os.getenv("DB_ENGINE", "sqlite")
if DB_ENGINE not in ("sqlite", "mariadb"):
    raise SystemExit("DB_ENGINE must be mariadb or sqlite.")
if not DB.is_absolute():
    DB = ROOT / DB
UPLOADS = DB.parent / (DB.stem + "-uploads")
PORT = int(os.getenv("PORT", "8765"))
BIND_HOST = os.getenv("BIND_HOST", "127.0.0.1").strip()
ALLOWED_HOSTS = {
    host.strip().lower()
    for host in os.getenv("ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")
    if host.strip()
}
if not ALLOWED_HOSTS or any(
    not re.fullmatch(r"[a-z0-9.-]+", host) for host in ALLOWED_HOSTS
):
    raise SystemExit(
        "ALLOWED_HOSTS must list explicit hostnames/IPs without schemes, ports or wildcards."
    )
SESSION_MINUTES = int(os.getenv("SESSION_MINUTES", "60"))
OTP_SECONDS = int(os.getenv("OTP_SECONDS", "300"))
