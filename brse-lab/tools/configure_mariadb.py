"""Prepare local secrets without printing them. Does not change DB_ENGINE yet."""

import secrets
from pathlib import Path

root = Path(__file__).resolve().parents[1]
data = root / "data"
data.mkdir(exist_ok=True)
secrets_file = data / "mariadb.env"
if not secrets_file.exists():
    secrets_file.write_text(
        "\n".join(
            [
                "MARIADB_ROOT_PASSWORD=" + secrets.token_urlsafe(24),
                "MARIADB_ROOT_HOST=%",
                "MARIADB_DATABASE=brse_lab",
                "MARIADB_USER=brse_app",
                "MARIADB_PASSWORD=" + secrets.token_urlsafe(24),
                "BRSE_READER_PASSWORD=" + secrets.token_urlsafe(24),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
settings = dict(
    line.split("=", 1)
    for line in secrets_file.read_text(encoding="utf-8").splitlines()
    if "=" in line
)
envfile = root / ".env"
text = (
    envfile.read_text(encoding="utf-8")
    if envfile.exists()
    else (root / ".env.example").read_text(encoding="utf-8")
)
values = {
    "DB_HOST": "127.0.0.1",
    "DB_PORT": "3307",
    "DB_NAME": "brse_lab",
    "DB_USER": "brse_app",
    "DB_PASSWORD": settings["MARIADB_PASSWORD"],
    "DB_READONLY_USER": "brse_reader",
    "DB_READONLY_PASSWORD": settings["BRSE_READER_PASSWORD"],
}
lines = [line for line in text.splitlines() if line.split("=", 1)[0] not in values]
envfile.write_text(
    "\n".join(lines + [k + "=" + v for k, v in values.items()]) + "\n", encoding="utf-8"
)
(data / "dbeaver-connection.txt").write_text(
    "MariaDB training connection (local machine only)\nHost: 127.0.0.1\nPort: 3307\nDatabase: brse_lab\nUsername: brse_reader\nPassword: "
    + settings["BRSE_READER_PASSWORD"]
    + "\nPermissions: SELECT on training tables only. No write permission.\n",
    encoding="utf-8",
)
print(
    "Prepared local MariaDB credentials. DBeaver details: data/dbeaver-connection.txt. DB_ENGINE unchanged."
)
