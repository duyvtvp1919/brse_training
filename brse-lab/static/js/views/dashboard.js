import { api, tracePanel } from "../core/api.js";
import { $, readLocal } from "../core/dom.js";
import { state } from "../core/state.js";
import { heading } from "./layout.js";

export async function home() {
  const result = await api("/api/products?size=5");
  const orders = await api("/api/orders");
  const out = await api("/api/products?stock=out&size=1");
  const done = readLocal("brse-checks-v2", []).length;
  $("#main").innerHTML =
    heading(
      "Chào mừng đến BrSE Lab",
      "Một nghiệp vụ xuyên suốt: quản lý sản phẩm và duyệt đơn hàng.",
      `<a href="/handbook.html" target="_blank" rel="noopener">Mở sổ tay thực hành</a>`,
    ) +
    /* HTML */ `<section class="panel hero">
        <div>
          <span class="eyebrow">BẮT ĐẦU TỪ MỘT THAO TÁC NHỎ</span>
          <h2>Tạo một sản phẩm.<br />Theo dấu dữ liệu đến database.</h2>
          <p>
            Mở DevTools, quan sát request, kiểm tra response rồi dùng SQL đối chiếu. Mỗi thao tác là
            một bài tập phân tích hệ thống.
          </p>
          <div class="row">
            <button class="primary" data-action="nav" data-view="products">
              Thực hành sản phẩm</button
            ><button data-action="nav" data-view="lab">Khám phá API & SQL</button>
          </div>
        </div>
        <div class="hero-art">
          UI<br />↓ request / response<br />API<br />↓ query / transaction<br />DATABASE
        </div>
      </section>
      <div class="stats">
        <div class="stat"><span>SẢN PHẨM ĐANG HOẠT ĐỘNG</span><strong>${result.total}</strong></div>
        <div class="stat">
          <span>ĐƠN HÀNG ${state.user.role === "viewer" ? "CỦA BẠN" : ""}</span
          ><strong>${orders.length}</strong>
        </div>
        <div class="stat"><span>SẢN PHẨM HẾT HÀNG</span><strong>${out.total}</strong></div>
        <div class="stat">
          <span>NGÀY TỰ ĐÁNH DẤU HOÀN THÀNH</span><strong>${done}<span> / 25</span></strong>
        </div>
      </div>
      <div class="grid2">
        <section class="panel">
          <h2>Ba bài tập để bắt đầu</h2>
          ${[
            ["Quan sát API", "Tạo sản phẩm, tìm request POST /api/products trong tab Network."],
            [
              "Kiểm tra quy tắc nghiệp vụ",
              "Thử nhập giá âm, SKU trùng hoặc lưu bản ghi ở hai tab.",
            ],
            ["Đối soát database", "SELECT sản phẩm vừa tạo, kiểm tra giá, tồn kho và version."],
          ]
            .map(
              (a, i) =>
                /* HTML */ `<div class="step">
                  <span class="step-num">${i + 1}</span>
                  <div>
                    <strong>${a[0]}</strong>
                    <p>${a[1]}</p>
                  </div>
                </div>`,
            )
            .join("")}
        </section>
        <section class="panel">
          <h2>Tài liệu & bằng chứng</h2>
          <div class="guide-card">
            <h3>Kế hoạch mới & phạm vi demo</h3>
            <p>MariaDB/DBeaver, đọc code, Postman, Issue Report và bàn giao Dev/QA.</p>
            <a href="/plan-changes.html" target="_blank" rel="noopener"
              >Xem đối chiếu kế hoạch mới</a
            >
          </div>
          <div class="guide-card">
            <h3>Bộ hướng dẫn thực hành</h3>
            <p>Ma trận tính năng, ERD, SQL, Git, SRS và test cases để dùng cùng demo.</p>
            <a href="/handbook.html" target="_blank" rel="noopener">Mở sổ tay</a>
          </div>
        </section>
      </div>` +
    tracePanel();
}
