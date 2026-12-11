"""Integration tests against the real HTTP server and a separate SQLite database."""

import base64
import http.cookiejar
import json
import os
import secrets
import sys
import threading
import time
import unittest
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import server


class Client:
    def __init__(self, origin):
        self.origin = origin
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
        )

    def call(self, path, method="GET", data=None, headers=None):
        encoded = json.dumps(data).encode() if data is not None else None
        req = urllib.request.Request(
            self.origin + path,
            data=encoded,
            method=method,
            headers={"Content-Type": "application/json", **(headers or {})},
        )
        try:
            response = self.opener.open(req)
        except urllib.error.HTTPError as error:
            response = error
        raw = response.read()
        body = (
            json.loads(raw)
            if response.headers.get("Content-Type", "").startswith("application/json")
            else raw
        )
        return response.status, body

    def login(self, role="admin"):
        return self.call(
            "/api/auth/login",
            "POST",
            {"email": role + "@brse.local", "password": "Demo@12345"},
        )


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server.config.DB_ENGINE = "sqlite"
        folder = server.config.ROOT / "test-results" / ("api-" + str(time.time_ns()))
        server.config.DB = folder / "test.sqlite3"
        server.config.UPLOADS = folder / "uploads"
        server.config.ENV = "test"
        server.initialize()
        server.Handler.log_message = lambda *args: None
        cls.http = server.LabHTTPServer(("127.0.0.1", 0), server.Handler)
        server.config.PORT = cls.http.server_address[1]
        cls.origin = "http://127.0.0.1:" + str(server.config.PORT)
        cls.thread = threading.Thread(target=cls.http.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()
        cls.thread.join()

    def setUp(self):
        server.RATE.clear()
        self.admin = Client(self.origin)
        self.assertEqual(self.admin.login()[0], 200)

    def product(self, **extra):
        d = {
            "sku": "TEST-" + secrets.token_hex(8),
            "name": "Sản phẩm kiểm thử",
            "category_id": 1,
            "price": 100000,
            "stock": 10,
            **extra,
        }
        status, p = self.admin.call("/api/products", "POST", d)
        self.assertEqual(status, 201, p)
        return p

    def test_01_registration_verify_and_password_reset_revokes_sessions(self):
        c = Client(self.origin)
        email = "learner@example.test"
        self.assertEqual(
            c.call(
                "/api/auth/register",
                "POST",
                {"email": email, "name": "Learner", "password": "Original123"},
            )[0],
            201,
        )
        self.assertEqual(
            c.call(
                "/api/auth/login", "POST", {"email": email, "password": "Original123"}
            )[0],
            403,
        )

        def otp():
            box = c.call("/api/demo/inbox?email=" + email)[1]["items"]
            return box[0]["body"].split(": ")[1].split(".")[0]

        code = otp()
        self.assertEqual(
            c.call("/api/auth/verify", "POST", {"email": email, "code": "wrong"})[0],
            400,
        )
        self.assertEqual(
            c.call("/api/auth/verify", "POST", {"email": email, "code": code})[0], 200
        )
        self.assertEqual(
            c.call("/api/auth/verify", "POST", {"email": email, "code": code})[0], 400
        )
        self.assertEqual(
            c.call(
                "/api/auth/login", "POST", {"email": email, "password": "Original123"}
            )[0],
            200,
        )
        self.assertEqual(c.call("/api/auth/me")[1]["role"], "viewer")
        self.assertEqual(c.call("/api/auth/forgot", "POST", {"email": email})[0], 200)
        self.assertEqual(
            c.call(
                "/api/auth/reset",
                "POST",
                {"email": email, "code": otp(), "password": "Changed123"},
            )[0],
            200,
        )
        self.assertEqual(c.call("/api/auth/me")[0], 401)
        self.assertEqual(
            c.call(
                "/api/auth/login", "POST", {"email": email, "password": "Original123"}
            )[0],
            401,
        )
        self.assertEqual(
            c.call(
                "/api/auth/login", "POST", {"email": email, "password": "Changed123"}
            )[0],
            200,
        )

    def test_02_rbac_is_enforced_by_backend(self):
        c = Client(self.origin)
        self.assertEqual(c.call("/api/products")[0], 401)
        c.login("viewer")
        self.assertEqual(c.call("/api/products")[0], 200)
        self.assertEqual(c.call("/api/products", "POST", {})[0], 403)
        self.assertEqual(c.call("/api/users")[0], 403)
        self.assertEqual(
            c.call("/api/lab/sql", "POST", {"sql": "SELECT * FROM products"})[0], 403
        )
        c.login("editor")
        self.assertEqual(c.call("/api/audit")[0], 403)

    def test_03_validation_uniqueness_and_search_pagination(self):
        p = self.product()
        self.assertEqual(self.admin.call("/api/products", "POST", p)[0], 409)
        self.assertEqual(
            self.admin.call("/api/products", "POST", {**p, "sku": "BAD", "price": -1})[
                0
            ],
            400,
        )
        self.assertEqual(
            self.admin.call(
                "/api/products", "POST", {**p, "sku": "BAD", "stock": True}
            )[0],
            400,
        )
        self.assertEqual(
            self.admin.call("/api/products?search=" + p["sku"])[1]["total"], 1
        )
        self.assertEqual(self.admin.call("/api/products?page=1&size=2")[1]["size"], 2)
        self.assertEqual(self.admin.call("/api/products?page=bad")[0], 400)
        self.assertEqual(
            self.admin.call("/api/products?search=not-present-xyz")[1]["total"], 0
        )

    def test_04_optimistic_locking_is_atomic(self):
        p = self.product()
        path = "/api/products/" + str(p["id"])
        other = Client(self.origin)
        other.login("editor")
        with ThreadPoolExecutor(2) as pool:
            futures = [
                pool.submit(client.call, path, "PUT", {**p, "price": price})
                for client, price in [(self.admin, 120000), (other, 130000)]
            ]
            codes = sorted(f.result()[0] for f in futures)
        self.assertEqual(codes, [200, 409])
        self.assertEqual(self.admin.call(path)[1]["version"], 2)

    def test_05_soft_restore_hard_delete(self):
        p = self.product()
        path = "/api/products/" + str(p["id"])
        self.assertEqual(
            self.admin.call(path + "/hard", "DELETE", {"version": 1})[0], 409
        )
        self.assertEqual(self.admin.call(path, "DELETE", {"version": 1})[0], 200)
        self.assertEqual(
            self.admin.call("/api/products?search=" + p["sku"])[1]["total"], 0
        )
        self.assertEqual(
            self.admin.call(path + "/restore", "POST", {"version": 2})[0], 200
        )
        self.assertEqual(self.admin.call(path, "DELETE", {"version": 3})[0], 200)
        self.assertEqual(
            self.admin.call(path + "/hard", "DELETE", {"version": 4})[0], 200
        )
        self.assertEqual(self.admin.call(path)[0], 404)

    def test_06_order_snapshots_stock_transitions_and_foreign_keys(self):
        p = self.product()
        path = "/api/products/" + str(p["id"])
        status, o = self.admin.call(
            "/api/orders",
            "POST",
            {
                "shipping_address": "Địa chỉ cũ",
                "items": [{"product_id": p["id"], "quantity": 2}],
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(o["total"], 200000)
        current = self.admin.call(path)[1]
        self.assertEqual(current["stock"], 8)
        self.assertEqual(
            self.admin.call(path, "PUT", {**current, "price": 150000})[0], 200
        )
        order = next(x for x in self.admin.call("/api/orders")[1] if x["id"] == o["id"])
        self.assertEqual(order["items"][0]["unit_price"], 100000)
        self.assertEqual(order["shipping_address"], "Địa chỉ cũ")
        self.assertEqual(
            self.admin.call(
                "/api/orders/" + str(o["id"]),
                "PUT",
                {"version": 1, "status": "rejected"},
            )[0],
            200,
        )
        self.assertEqual(self.admin.call(path)[1]["stock"], 10)
        self.assertEqual(
            self.admin.call(
                "/api/orders/" + str(o["id"]),
                "PUT",
                {"version": 2, "status": "approved"},
            )[0],
            409,
        )
        current = self.admin.call(path)[1]
        self.admin.call(path, "DELETE", {"version": current["version"]})
        self.assertEqual(
            self.admin.call(
                path + "/hard", "DELETE", {"version": current["version"] + 1}
            )[0],
            409,
        )
        notes = self.admin.call("/api/notifications")[1]
        self.assertTrue({"email", "sms", "push"} <= {n["channel"] for n in notes})

    def test_07_order_failure_rolls_back_stock_and_visibility(self):
        p = self.product()
        p2 = self.product(stock=0)
        status, _ = self.admin.call(
            "/api/orders",
            "POST",
            {
                "shipping_address": "Địa chỉ test",
                "items": [
                    {"product_id": p["id"], "quantity": 1},
                    {"product_id": p2["id"], "quantity": 1},
                ],
            },
        )
        self.assertEqual(status, 409)
        self.assertEqual(
            self.admin.call("/api/products/" + str(p["id"]))[1]["stock"], 10
        )
        viewer = Client(self.origin)
        viewer.login("viewer")
        self.assertTrue(all(o["user_id"] == 3 for o in viewer.call("/api/orders")[1]))

    def test_08_upload_download_and_file_validation(self):
        p = self.product()
        raw = base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aCt8AAAAASUVORK5CYII="
        )
        d = {
            "product_id": p["id"],
            "name": "test.png",
            "content_base64": base64.b64encode(raw).decode(),
        }
        status, f = self.admin.call("/api/files", "POST", d)
        self.assertEqual(status, 201)
        self.assertEqual(
            self.admin.call("/api/files/" + str(f["id"]) + "?download=1")[1], raw
        )
        self.assertEqual(
            self.admin.call(
                "/api/files",
                "POST",
                {**d, "content_base64": base64.b64encode(b"<script>").decode()},
            )[0],
            415,
        )
        self.assertEqual(
            self.admin.call("/api/files", "POST", {**d, "name": "test.svg"})[0], 415
        )
        self.assertEqual(
            self.admin.call("/api/files/" + str(f["id"]), "DELETE")[0], 200
        )
        self.assertEqual(self.admin.call("/api/files/" + str(f["id"]))[0], 404)

    def test_09_real_excel_import_atomicity_and_export(self):
        from openpyxl import Workbook, load_workbook

        sku = "XLSX-" + str(time.time_ns())

        def workbook(rows):
            wb = Workbook()
            ws = wb.active
            ws.append(["sku", "name", "category_id", "price", "stock"])
            for row in rows:
                ws.append(row)
            out = BytesIO()
            wb.save(out)
            return {
                "name": "import.xlsx",
                "content_base64": base64.b64encode(out.getvalue()).decode(),
            }

        d = workbook(
            [[sku, "Valid row", 1, 20000, 2], ["INVALID", "Bad row", 1, -1, 2]]
        )
        status, err = self.admin.call("/api/products/import", "POST", d)
        self.assertEqual(status, 422)
        self.assertEqual(err["details"][0]["row"], 3)
        self.assertEqual(self.admin.call("/api/products?search=" + sku)[1]["total"], 0)
        self.assertEqual(
            self.admin.call(
                "/api/products/import",
                "POST",
                workbook([[sku, "Valid row", 1, 20000, 2]]),
            )[0],
            201,
        )
        status, raw = self.admin.call("/api/products/export")
        self.assertEqual(status, 200)
        wb = load_workbook(BytesIO(raw))
        self.assertEqual(wb.active["A1"].value, "sku")
        self.assertGreater(wb.active.max_row, 10)
        wb.close()
        self.assertEqual(
            self.admin.call(
                "/api/products/import",
                "POST",
                workbook([["FORMULA", "=1+1", 1, 100, 1]]),
            )[0],
            422,
        )

    def test_10_sql_readonly_and_secret_tables_blocked(self):
        self.assertEqual(
            self.admin.call(
                "/api/lab/sql",
                "POST",
                {
                    "sql": "SELECT p.name,c.name FROM products p JOIN categories c ON c.id=p.category_id LIMIT 2"
                },
            )[0],
            200,
        )
        self.assertEqual(
            self.admin.call("/api/lab/sql", "POST", {"sql": "DELETE FROM products"})[0],
            400,
        )
        self.assertEqual(
            self.admin.call(
                "/api/lab/sql", "POST", {"sql": "SELECT password_hash FROM users"}
            )[0],
            400,
        )
        self.assertEqual(
            self.admin.call(
                "/api/lab/sql",
                "POST",
                {"sql": "SELECT * FROM products; DROP TABLE products;"},
            )[0],
            400,
        )

    def test_11_expiration_logout_and_host_origin(self):
        self.assertEqual(self.admin.call("/api/auth/logout", "POST", {})[0], 200)
        self.assertEqual(self.admin.call("/api/auth/me")[0], 401)
        self.admin.login()
        self.assertEqual(self.admin.call("/api/lab/expire", "POST", {})[0], 200)
        self.assertEqual(self.admin.call("/api/auth/me")[0], 401)
        self.admin.login()
        self.assertEqual(
            self.admin.call(
                "/api/products", "POST", {}, headers={"Origin": "http://evil.test"}
            )[0],
            403,
        )
        self.assertEqual(
            self.admin.call("/api/config", headers={"Host": "evil.test"})[0], 403
        )

    def test_12_otp_lockout_expiry_and_rate_limit(self):
        c = Client(self.origin)
        email = "limits@example.test"
        c.call(
            "/api/auth/register",
            "POST",
            {"name": "Limits", "email": email, "password": "Password123"},
        )
        for _ in range(5):
            self.assertEqual(
                c.call("/api/auth/verify", "POST", {"email": email, "code": "WRONG"})[
                    0
                ],
                400,
            )
        with server.connect() as db:
            otp = db.execute(
                "SELECT o.* FROM otps o JOIN users u ON o.user_id=u.id WHERE u.email=? ORDER BY o.id DESC",
                (email,),
            ).fetchone()
            self.assertEqual(otp["attempts"], 5)
        c.call("/api/auth/resend", "POST", {"email": email})
        with server.connect() as db:
            db.execute(
                "UPDATE otps SET expires_at=0 WHERE user_id=?", (otp["user_id"],)
            )
        code = (
            c.call("/api/demo/inbox?email=" + email)[1]["items"][0]["body"]
            .split(": ")[1]
            .split(".")[0]
        )
        self.assertEqual(
            c.call("/api/auth/verify", "POST", {"email": email, "code": code})[0], 400
        )
        for _ in range(2):
            c.call("/api/auth/resend", "POST", {"email": email})
        self.assertEqual(c.call("/api/auth/resend", "POST", {"email": email})[0], 429)

    def test_13_http_diagnostics_and_missing_resource(self):
        for code in [400, 401, 403, 404, 409, 413, 415, 422, 429, 500, 503]:
            self.assertEqual(
                self.admin.call("/api/lab/error?code=" + str(code))[0], code
            )
        self.assertEqual(self.admin.call("/api/not-found")[0], 404)

    def test_15_server_identity_and_exclusive_port(self):
        self.assertEqual(self.admin.call("/api/config")[1]["application"], "brse-lab")
        with self.assertRaises(OSError):
            server.LabHTTPServer(("127.0.0.1", server.config.PORT), server.Handler)

    def test_16_lan_host_and_same_origin_sql(self):
        from unittest.mock import patch

        lan_host = f"192.168.1.31:{server.config.PORT}"
        headers = {"Host": lan_host, "Origin": "http://" + lan_host}
        with patch.object(
            server.config, "ALLOWED_HOSTS", {"127.0.0.1", "localhost", "192.168.1.31"}
        ):
            status, result = self.admin.call(
                "/api/lab/sql",
                "POST",
                {"sql": "SELECT id FROM products LIMIT 1"},
                headers=headers,
            )
            self.assertEqual(status, 200, result)
            self.assertEqual(
                self.admin.call(
                    "/api/lab/sql",
                    "POST",
                    {"sql": "SELECT id FROM products"},
                    headers={**headers, "Origin": "http://evil.test"},
                )[0],
                403,
            )
            self.assertEqual(
                self.admin.call(
                    "/api/config",
                    headers={"Host": f"192.168.1.99:{server.config.PORT}"},
                )[0],
                403,
            )

    def test_14_role_changes_take_effect_immediately(self):
        c = Client(self.origin)
        c.login("viewer")
        self.assertEqual(
            self.admin.call("/api/users/3/role", "PUT", {"role": "editor"})[0], 200
        )
        self.assertEqual(c.call("/api/auth/me")[1]["role"], "editor")
        self.assertEqual(
            self.admin.call("/api/users/3/role", "PUT", {"role": "viewer"})[0], 200
        )
        self.assertEqual(c.call("/api/products", "POST", {})[0], 403)
        self.assertEqual(
            self.admin.call("/api/users/1/role", "PUT", {"role": "viewer"})[0], 400
        )

    def test_17_bearer_token_lock_and_revocation(self):
        token_client = Client(self.origin)
        status, result = token_client.call(
            "/api/auth/token",
            "POST",
            {"email": "editor@brse.local", "password": "Demo@12345"},
        )
        self.assertEqual(status, 200)
        header = {"Authorization": "Bearer " + result["access_token"]}
        self.assertEqual(
            token_client.call("/api/auth/me", headers=header)[1]["role"], "editor"
        )
        self.assertEqual(
            token_client.call(
                "/api/lab/sql",
                "POST",
                {"sql": "SELECT id FROM products LIMIT 1"},
                headers=header,
            )[0],
            200,
        )
        self.assertEqual(
            self.admin.call("/api/users/2/lock", "PUT", {"locked": True})[0], 200
        )
        self.assertEqual(token_client.call("/api/auth/me", headers=header)[0], 401)
        self.assertEqual(token_client.login("editor")[0], 403)
        self.assertEqual(
            self.admin.call("/api/users/2/lock", "PUT", {"locked": False})[0], 200
        )
        self.assertEqual(token_client.login("editor")[0], 200)
        self.assertEqual(
            self.admin.call("/api/users/1/lock", "PUT", {"locked": True})[0], 400
        )

    def test_18_practice_records_ownership_validation_versions(self):
        learner = Client(self.origin)
        learner.login("viewer")
        d = {
            "kind": "issue",
            "title": "Issue demo",
            "payload": {
                "steps": "POST product",
                "expected": "201",
                "actual": "400",
                "environment": "dev",
                "impact": "Cannot create",
                "dev_question": "Which validation?",
                "severity": "major",
                "priority": "P2",
                "status": "open",
            },
        }
        status, record = learner.call("/api/practice", "POST", d)
        self.assertEqual(status, 201, record)
        path = "/api/practice/" + str(record["id"])
        self.assertTrue(
            any(r["id"] == record["id"] for r in learner.call("/api/practice")[1])
        )
        editor = Client(self.origin)
        editor.login("editor")
        self.assertEqual(editor.call(path, "PUT", {**d, "version": 1})[0], 403)
        self.assertEqual(learner.call(path, "PUT", {**d, "version": 1})[0], 200)
        self.assertEqual(learner.call(path, "PUT", {**d, "version": 1})[0], 409)
        self.assertEqual(
            learner.call(
                "/api/practice",
                "POST",
                {**d, "payload": {**d["payload"], "severity": "P1"}},
            )[0],
            400,
        )
        self.assertEqual(learner.call(path, "DELETE")[0], 200)

    def test_19_code_reading_and_connection_metadata(self):
        for part in ["validation", "order", "auth"]:
            status, section = self.admin.call("/api/lab/source?part=" + part)
            self.assertEqual(status, 200)
            self.assertGreater(len(section["code"]), 40)
            source_path = (server.config.ROOT / section["file"]).resolve()
            self.assertTrue(source_path.is_relative_to(server.config.ROOT / "brse_app"))
            source_lines = source_path.read_text(encoding="utf-8").splitlines()
            start = section["start_line"] - 1
            excerpt = section["code"].splitlines()
            self.assertEqual(source_lines[start : start + len(excerpt)], excerpt)
        self.assertEqual(self.admin.call("/api/lab/source?part=.env")[0], 400)
        status, connection = self.admin.call("/api/lab/connection")
        self.assertEqual(status, 200)
        self.assertNotIn("password", connection)


if __name__ == "__main__":
    unittest.main(verbosity=2)
