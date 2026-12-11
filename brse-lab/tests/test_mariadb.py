"""Run the API suite against a disposable MariaDB schema in our demo container."""

import os
import secrets
import sys
import threading
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pymysql
from test_api import IntegrationTests, server


class MariaDBIntegrationTests(IntegrationTests):
    @classmethod
    def setUpClass(cls):
        cls.previous_name = os.getenv("DB_NAME", "brse_lab")
        cls.database_name = "brse_test_" + secrets.token_hex(6)
        settings = dict(
            line.split("=", 1)
            for line in (server.config.ROOT / "data/mariadb.env")
            .read_text(encoding="utf-8")
            .splitlines()
            if "=" in line
        )
        cls.root = pymysql.connect(
            host="127.0.0.1",
            port=3307,
            user="root",
            password=settings["MARIADB_ROOT_PASSWORD"],
            autocommit=True,
        )
        with cls.root.cursor() as c:
            c.execute(
                "CREATE DATABASE "
                + cls.database_name
                + " CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            c.execute("GRANT ALL ON " + cls.database_name + ".* TO brse_app@'%'")
        os.environ["DB_NAME"] = cls.database_name
        server.config.DB_ENGINE = "mariadb"
        folder = (
            server.config.ROOT / "test-results" / ("mariadb-" + str(time.time_ns()))
        )
        server.config.DB = folder / "test.sqlite3"
        server.config.UPLOADS = folder / "uploads"
        server.config.ENV = "test"
        server.initialize()
        with cls.root.cursor() as c:
            for table in [
                "profiles",
                "categories",
                "products",
                "orders",
                "order_items",
                "files",
            ]:
                c.execute(
                    "GRANT SELECT ON "
                    + cls.database_name
                    + "."
                    + table
                    + " TO brse_reader@'%'"
                )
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
        # Drop only the random schema created by this test run, never the application DB.
        assert (
            cls.database_name.startswith("brse_test_")
            and cls.database_name != cls.previous_name
        )
        with cls.root.cursor() as c:
            c.execute("DROP DATABASE " + cls.database_name)
        cls.root.close()
        os.environ["DB_NAME"] = cls.previous_name
        server.config.DB_ENGINE = "sqlite"


if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(MariaDBIntegrationTests)
    )
    sys.exit(0 if result.wasSuccessful() else 1)
