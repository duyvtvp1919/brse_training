"""Compare all original fields before cutover; never print hashes/tokens/passwords."""

import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import server
from database import MariaConnection

source = sqlite3.connect(server.config.DB)
source.row_factory = sqlite3.Row
tables = {
    "users": "id",
    "profiles": "user_id",
    "categories": "id",
    "products": "id",
    "orders": "id",
    "order_items": "id",
    "files": "id",
    "notifications": "id",
    "sessions": "token_hash",
    "otps": "id",
    "audit_logs": "id",
}


def normalized(row, columns):
    values = list(row)
    for i, column in enumerate(columns):
        if column in ("created_at", "updated_at") and values[i]:
            values[i] = (
                datetime.fromisoformat(values[i])
                .astimezone(timezone.utc)
                .isoformat(timespec="seconds")
            )
    return tuple(values)


with MariaConnection() as target:
    for table, key in tables.items():
        columns = [row[1] for row in source.execute("PRAGMA table_info(" + table + ")")]
        query = (
            "SELECT "
            + ",".join("`" + c + "`" for c in columns)
            + " FROM "
            + table
            + " ORDER BY `"
            + key
            + "`"
        )
        left = [normalized(row, columns) for row in source.execute(query)]
        right = [normalized(row, columns) for row in target.execute(query)]
        if left != right:
            raise SystemExit(
                "Cutover blocked: data differs in "
                + table
                + ". Keep SQLite active and reconcile first."
            )
        print(table + ": all original fields match (" + str(len(left)) + " rows)")
backup = (
    server.config.ROOT
    / "data/backups"
    / ("cutover-" + datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S") + ".sqlite3")
)
with sqlite3.connect(backup) as destination:
    source.backup(destination)
source.close()
print("Verified all original rows/fields and created a final SQLite backup.")
