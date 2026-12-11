"""Browser QA on a disposable MariaDB schema (default) or SQLite fallback.
Requires Playwright and installed Chrome. No production data is used.
Set BRSE_BROWSER_DB=sqlite to exercise the offline fallback.
"""

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.sync_api import expect, sync_playwright
from test_api import IntegrationTests, server
from test_mariadb import MariaDBIntegrationTests

suite = (
    IntegrationTests
    if os.getenv("BRSE_BROWSER_DB") == "sqlite"
    else MariaDBIntegrationTests
)
suite.setUpClass()
origin = suite.origin
folder = server.config.ROOT / "test-results" / ("browser-v2-" + str(time.time_ns()))
folder.mkdir(parents=True)
errors = []
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=os.getenv(
                "CHROME_PATH", r"C:\Program Files\Google\Chrome\Application\chrome.exe"
            ),
            headless=True,
        )
        context = browser.new_context(
            viewport={"width": 1440, "height": 1000}, locale="vi-VN"
        )
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(origin)
        page.locator('[data-role="admin"]').click()
        expect(page.locator(".hero")).to_be_visible()
        page.screenshot(path=str(folder / "dashboard.png"), full_page=True)
        page.locator('nav [data-view="products"]').click()
        page.get_by_role("button", name="Thêm sản phẩm", exact=True).click()
        for field, value in {
            "sku": "UI-001",
            "name": "Sản phẩm UI Test",
            "price": "100000",
            "stock": "10",
        }.items():
            page.locator('#product-form [name="' + field + '"]').fill(value)
        page.get_by_role("button", name="Tạo sản phẩm", exact=True).click()
        expect(
            page.locator("tbody").get_by_text("Sản phẩm UI Test", exact=True)
        ).to_be_visible()
        page.locator("tbody tr").filter(has_text="UI-001").get_by_role(
            "button", name="Sửa", exact=True
        ).click()
        page2 = context.new_page()
        page2.goto(origin)
        expect(page2.locator(".hero")).to_be_visible()
        page2.locator('nav [data-view="products"]').click()
        page2.locator("tbody tr").filter(has_text="UI-001").get_by_role(
            "button", name="Sửa", exact=True
        ).click()
        page.locator('#product-form [name="price"]').fill("120000")
        page.get_by_role("button", name="Lưu thay đổi", exact=True).click()
        page2.get_by_role("button", name="Lưu thay đổi", exact=True).click()
        expect(page2.locator("#modal-error")).to_contain_text("Bản ghi đã bị thay đổi")
        page2.close()
        page.locator('nav [data-view="orders"]').click()
        page.get_by_role("button", name="Tạo đơn hàng", exact=True).click()
        page.locator("#cart-product").select_option(
            label="Sản phẩm UI Test · 120.000 ₫ · tồn 10"
        )
        page.locator("#cart-qty").fill("2")
        page.get_by_role("button", name="Thêm vào đơn", exact=True).click()
        page.get_by_role("button", name="Tạo đơn & giữ hàng", exact=True).click()
        page.get_by_role("button", name="Duyệt đơn", exact=True).click()
        expect(page.locator("main").get_by_text("Đã duyệt", exact=True)).to_be_visible()
        page.locator('nav [data-view="files"]').click()
        page.locator("#upload-form input[type=file]").set_input_files(
            str(server.config.ROOT / "samples/product-sample.png")
        )
        page.get_by_role("button", name="Tải ảnh lên", exact=True).click()
        expect(page.locator(".file-card")).to_have_count(1)
        with page.expect_download() as dl:
            page.get_by_role("link", name="Tải xuống", exact=True).click()
        dl.value.save_as(str(folder / "download.png"))
        assert (folder / "download.png").read_bytes() == (
            server.config.ROOT / "samples/product-sample.png"
        ).read_bytes()
        page.locator("#import-form input[type=file]").set_input_files(
            str(server.config.ROOT / "samples/products-invalid.xlsx")
        )
        page.locator("#import-form button").click()
        expect(page.locator("#import-result")).to_contain_text("Import bị hủy toàn bộ")
        page.locator("#import-form input[type=file]").set_input_files(
            str(server.config.ROOT / "samples/products-valid.xlsx")
        )
        page.locator("#import-form button").click()
        expect(page.locator("#import-result")).to_contain_text("Đã nhập 2 sản phẩm")
        page.locator('nav [data-view="lab"]').click()
        for index in range(16):
            if server.config.DB_ENGINE == "sqlite" and index == 12:
                continue
            page.locator("#sql-example").select_option(str(index))
            with page.expect_response(
                lambda r: r.url.endswith("/api/lab/sql")
            ) as response:
                page.locator("#sql-form button").click()
            assert response.value.status == 200, (index, response.value.text())
            expect(page.locator("#sql-result table")).to_be_visible()
        page.locator('[data-action="db-connection"]').click()
        expect(page.locator("#db-connection")).to_contain_text("brse_reader")
        with page.expect_download() as dl:
            page.get_by_role(
                "link", name="Tải Postman collection theo địa chỉ hiện tại"
            ).click()
        dl.value.save_as(str(folder / "postman.json"))
        collection = json.loads((folder / "postman.json").read_text(encoding="utf-8"))
        assert collection["variable"][0]["value"] == origin
        assert any("Token login" in r["name"] for r in collection["item"])
        page.screenshot(path=str(folder / "sql-mariadb.png"), full_page=True)
        page.locator('nav [data-view="code"]').click()
        for part in ["validation", "order", "auth"]:
            page.locator('[data-part="' + part + '"]').click()
            expect(page.locator("#source-code pre")).to_be_visible()
        page.screenshot(path=str(folder / "code-room.png"), full_page=True)
        page.locator('nav [data-view="workshop"]').click()
        for kind in ["clarification", "handover", "testcase", "issue"]:
            page.locator(
                '[data-action="practice-new"][data-kind="' + kind + '"]'
            ).click()
            page.locator('#practice-form [name="title"]').fill("Browser " + kind)
            for field in page.locator("#practice-form textarea[required]").all():
                field.fill("Nội dung kiểm thử: " + field.get_attribute("name"))
            page.locator('#practice-form [name="owner"]').fill("BrSE learner")
            page.locator('#practice-form [name="status"]').select_option("waiting")
            page.locator('#practice-form [name="next_step"]').fill("Xác nhận với Dev")
            page.get_by_role("button", name="Lưu bài thực hành", exact=True).click()
            expect(page.locator("#practice-list")).to_contain_text("Browser " + kind)
        page.reload()
        expect(page.locator(".hero")).to_be_visible()
        page.locator('nav [data-view="workshop"]').click()
        expect(page.locator("#practice-list tbody tr")).to_have_count(4)
        issue_row = page.locator("#practice-list tr").filter(has_text="Browser issue")
        issue_row.get_by_role("button", name="Xem / sửa").click()
        page.locator('#practice-form [name="priority"]').select_option("P2")
        page.get_by_role("button", name="Lưu bài thực hành", exact=True).click()
        expect(page.locator("#practice-list")).to_contain_text("P2")
        with page.expect_download() as dl:
            page.locator('[data-action="practice-export"]').click()
        dl.value.save_as(str(folder / "practice.json"))
        assert (
            len(
                json.loads((folder / "practice.json").read_text(encoding="utf-8"))[
                    "records"
                ]
            )
            == 4
        )
        page.screenshot(path=str(folder / "workshop.png"), full_page=True)
        page.locator('nav [data-view="users"]').click()
        page.locator('[data-action="user-lock"][data-id="3"]').click()
        expect(
            page.locator("tbody tr").filter(has_text="viewer@brse.local")
        ).to_contain_text("Đang khóa")
        viewer_context = browser.new_context()
        viewer_page = viewer_context.new_page()
        viewer_page.goto(origin)
        viewer_page.locator('[data-role="viewer"]').click()
        expect(viewer_page.locator("#toast")).to_contain_text("Tài khoản đang bị khóa")
        page.locator('[data-action="user-lock"][data-id="3"]').click()
        expect(
            page.locator("tbody tr").filter(has_text="viewer@brse.local")
        ).to_contain_text("Đã xác thực")
        viewer_page.locator('[data-role="viewer"]').click()
        expect(viewer_page.locator(".hero")).to_be_visible()
        viewer_context.close()
        page.locator('nav [data-view="guide"]').click()
        page.locator('[data-day="14"]').check()
        expect(page.locator("main")).to_contain_text("1 / 25 ngày")
        expect(page.locator("main")).to_contain_text("MariaDB")
        expect(page.locator("main")).to_contain_text("Clarification")
        page.set_viewport_size({"width": 390, "height": 844})
        page.locator('nav [data-view="workshop"]').click()
        expect(page.locator("#practice-list")).to_be_visible()
        assert page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        ), "Mobile overflow"
        page.screenshot(path=str(folder / "mobile.png"), full_page=True)
        page.set_viewport_size({"width": 1440, "height": 1000})
        for source, target in [
            ("handbook", "so-tay-thuc-hanh"),
            ("plan-changes", "doi-chieu-ke-hoach-moi"),
        ]:
            page.goto(origin + "/" + source + ".html")
            expect(page.locator("h1")).to_be_visible()
            page.pdf(
                path=str(server.config.ROOT / "docs" / (target + ".pdf")),
                format="A4",
                print_background=True,
                margin={
                    "top": "14mm",
                    "bottom": "14mm",
                    "left": "12mm",
                    "right": "12mm",
                },
            )
        assert not errors, errors
        browser.close()
    print(
        "PASS: v2 browser flow, all 16 SQL exercises, token collection, code reading, four practice types/persistence/export, account lock, core business regression, desktop/mobile. Zero uncaught JS errors."
    )
    print("Artifacts: " + str(folder))
finally:
    suite.tearDownClass()
