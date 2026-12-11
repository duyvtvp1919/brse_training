"""API errors and reusable input validation for forms and imports."""

import json
import re


class ApiError(Exception):
    def __init__(self, status, message, details=None):
        self.status, self.message, self.details = status, message, details


def require(condition, message, status=400, details=None):
    if not condition:
        raise ApiError(status, message, details)


def integer(value, name, minimum=0, maximum=1000000000):
    require(
        type(value) is int and minimum <= value <= maximum,
        f"{name}: số nguyên từ {minimum} đến {maximum}.",
    )
    return value


def string(value, name, minimum=1, maximum=200):
    require(
        isinstance(value, str) and minimum <= len(value.strip()) <= maximum,
        f"{name}: cần {minimum}–{maximum} ký tự.",
    )
    return value.strip()


def email_value(value):
    value = string(value, "Email", 5, 120).lower()
    require(re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value), "Email không hợp lệ.")
    return value


def new_password(value):
    require(
        isinstance(value, str) and 8 <= len(value) <= 128,
        "Mật khẩu phải dài 8–128 ký tự.",
    )
    require(
        any(c.isalpha() for c in value) and any(c.isdigit() for c in value),
        "Mật khẩu cần chữ và số.",
    )
    return value


def product_values(data, db):
    sku = string(data.get("sku"), "SKU", 1, 30).upper()
    require(
        re.fullmatch(r"[A-Z0-9_-]+", sku), "SKU chỉ chứa chữ Latin, số, dấu - và _."
    )
    name = string(data.get("name"), "Tên sản phẩm", 2, 120)
    category = integer(data.get("category_id"), "Danh mục", 1)
    require(
        db.execute("SELECT 1 FROM categories WHERE id=?", (category,)).fetchone(),
        "Danh mục không tồn tại.",
    )
    return (
        sku,
        name,
        category,
        integer(data.get("price"), "Giá VND"),
        integer(data.get("stock"), "Tồn kho", 0, 1000000),
    )


def practice_values(data):
    kind = data.get("kind")
    require(
        kind in ("issue", "clarification", "handover", "testcase"),
        "Loại bài thực hành không hợp lệ.",
    )
    title = string(data.get("title"), "Tiêu đề", 3, 160)
    payload = data.get("payload")
    require(isinstance(payload, dict), "Nội dung phải là object JSON.")
    require(
        all(
            isinstance(k, str) and isinstance(v, str) and len(v) <= 6000
            for k, v in payload.items()
        ),
        "Mỗi trường nội dung phải là chuỗi tối đa 6000 ký tự.",
    )
    require(len(payload) <= 30, "Tối đa 30 trường nội dung.")
    required = {
        "issue": [
            "steps",
            "expected",
            "actual",
            "environment",
            "impact",
            "dev_question",
        ],
        "clarification": ["requirement", "question"],
        "handover": ["requirement", "rules", "acceptance"],
        "testcase": ["preconditions", "steps", "expected", "regression"],
    }[kind]
    for field in required:
        require(payload.get(field, "").strip(), "Thiếu nội dung: " + field)
    require(
        payload.get("status")
        in ("draft", "open", "in_progress", "waiting", "resolved", "closed"),
        "Trạng thái không hợp lệ.",
    )
    if kind == "issue":
        require(
            payload.get("severity") in ("critical", "major", "minor", "cosmetic"),
            "Severity không hợp lệ.",
        )
        require(
            payload.get("priority") in ("P1", "P2", "P3", "P4"),
            "Priority không hợp lệ.",
        )
    return kind, title, json.dumps(payload, ensure_ascii=False)
