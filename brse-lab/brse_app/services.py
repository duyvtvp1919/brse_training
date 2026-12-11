"""Database initialization, timestamps, audit records and simulated notifications."""

import secrets
import sqlite3
import time
from datetime import datetime, timezone

from brse_app import config
from brse_app.security import digest, password_hash


def now():
    current = datetime.now(timezone.utc)
    return (
        current.strftime("%Y-%m-%d %H:%M:%S")
        if config.DB_ENGINE == "mariadb"
        else current.isoformat(timespec="seconds")
    )


def connect():
    if config.DB_ENGINE == "mariadb":
        from database import MariaConnection

        return MariaConnection()
    db = sqlite3.connect(config.DB, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


def initialize():
    config.DB.parent.mkdir(parents=True, exist_ok=True)
    config.UPLOADS.mkdir(parents=True, exist_ok=True)
    with connect() as db:
        db.executescript(
            (
                config.ROOT
                / (
                    "schema-mariadb.sql"
                    if config.DB_ENGINE == "mariadb"
                    else "schema.sql"
                )
            ).read_text(encoding="utf-8")
        )
        if config.DB_ENGINE == "sqlite" and "is_locked" not in [
            r["name"] for r in db.execute("PRAGMA table_info(users)")
        ]:
            db.execute(
                "ALTER TABLE users ADD COLUMN is_locked INTEGER NOT NULL DEFAULT 0"
            )
        for role, name in [
            ("admin", "Quản trị viên"),
            ("editor", "BrSE thực hành"),
            ("viewer", "Người xem"),
        ]:
            if not db.execute(
                "SELECT 1 FROM users WHERE email=?", (role + "@brse.local",)
            ).fetchone():
                uid = db.execute(
                    "INSERT INTO users(email,name,password_hash,role,verified,created_at) VALUES(?,?,?,?,1,?)",
                    (
                        role + "@brse.local",
                        name,
                        password_hash("Demo@12345"),
                        role,
                        now(),
                    ),
                ).lastrowid
                db.execute(
                    "INSERT INTO profiles(user_id,address) VALUES(?,?)",
                    (uid, "Hà Nội, Việt Nam"),
                )
        for name in ["Thiết bị", "Văn phòng", "Phụ kiện"]:
            db.execute("INSERT OR IGNORE INTO categories(name) VALUES(?)", (name,))
        if not db.execute("SELECT 1 FROM products").fetchone():
            names = [
                "Bàn phím cơ",
                "Chuột không dây",
                "Màn hình 24 inch",
                "Tai nghe USB",
                "Webcam HD",
                "Sổ tay A5",
                "Bút bi xanh",
                "Giá đỡ laptop",
                "Cáp USB-C",
                "Đèn bàn LED",
                "Balo laptop",
                "Hub chuyển đổi",
            ]
            for i, name in enumerate(names):
                db.execute(
                    "INSERT INTO products(sku,name,category_id,price,stock,created_at,updated_at) VALUES(?,?,?,?,?,?,?)",
                    (
                        f"SP-{i+1:03}",
                        name,
                        i % 3 + 1,
                        [
                            850000,
                            320000,
                            2800000,
                            450000,
                            650000,
                            45000,
                            12000,
                            220000,
                            95000,
                            360000,
                            590000,
                            420000,
                        ][i],
                        0 if i == 8 else 12 + i,
                        now(),
                        now(),
                    ),
                )


def audit(db, user, action, entity, entity_id=None, detail=""):
    db.execute(
        "INSERT INTO audit_logs(user_id,action,entity,entity_id,detail,created_at) VALUES(?,?,?,?,?,?)",
        (user["id"] if user else None, action, entity, entity_id, detail, now()),
    )


def notify(db, uid, recipient, channel, subject, body):
    db.execute(
        "INSERT INTO notifications(user_id,recipient,channel,subject,body,created_at) VALUES(?,?,?,?,?,?)",
        (uid, recipient, channel, subject, body, now()),
    )


def issue_otp(db, user, purpose):
    code = f"{secrets.randbelow(1000000):06}"
    db.execute(
        "UPDATE otps SET used=1 WHERE user_id=? AND purpose=?", (user["id"], purpose)
    )
    db.execute(
        "INSERT INTO otps(user_id,purpose,code_hash,expires_at) VALUES(?,?,?,?)",
        (user["id"], purpose, digest(code), time.time() + config.OTP_SECONDS),
    )
    notify(
        db,
        user["id"],
        user["email"],
        "email",
        "OTP " + purpose,
        f"Mã OTP: {code}. Hiệu lực {config.OTP_SECONDS} giây, dùng một lần. Đây là email mô phỏng.",
    )
