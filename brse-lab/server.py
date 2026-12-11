"""CLI entry point. Application behavior lives in brse_app/."""

import os

from brse_app import config
from brse_app.http import RATE, Handler, LabHTTPServer
from brse_app.services import connect, initialize


def main():
    try:
        http = LabHTTPServer((config.BIND_HOST, config.PORT), Handler)
    except OSError as exc:
        raise SystemExit(
            f"Cannot start BrSE Lab on port {config.PORT}: {exc}\n"
            "Another application may be using this port. Set PORT in .env to an unused port "
            "(default: 8765), restart, and use that same port in your browser/Postman. "
            "Do not use an existing service at the old URL."
        )
    with http:
        initialize()
        print(f"Listening on {config.BIND_HOST}:{config.PORT}", flush=True)
        print(f"BrSE Lab | {config.ENV} | http://127.0.0.1:{config.PORT}", flush=True)
        if config.BIND_HOST != "127.0.0.1":
            for host in sorted(config.ALLOWED_HOSTS - {"127.0.0.1", "localhost"}):
                print(f"Trusted LAN URL: http://{host}:{config.PORT}", flush=True)
        print(
            (
                f'Database: MariaDB {os.getenv("DB_HOST","127.0.0.1")}:{os.getenv("DB_PORT","3307")}/{os.getenv("DB_NAME","brse_lab")}'
                if config.DB_ENGINE == "mariadb"
                else f"Database: SQLite {config.DB}"
            ),
            flush=True,
        )
        print(
            "Trusted training network only. Email/SMS/push are simulated. Ctrl+C to stop.",
            flush=True,
        )
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            print("Stopped.")


if __name__ == "__main__":
    main()
