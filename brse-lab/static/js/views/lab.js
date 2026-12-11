import { TRAINING_PLAN } from "../../curriculum.js";
import { tracePanel } from "../core/api.js";
import { $, date, e, money, readLocal } from "../core/dom.js";
import { canEdit, state } from "../core/state.js";
import { heading } from "./layout.js";

export const sqlExamples = TRAINING_PLAN.sql;

export function cacheView(offline) {
  const c = readLocal("brse-product-cache", null);
  $("#mobile-cache").innerHTML =
    "<strong>Product Pocket</strong>" +
    (!c
      ? '<p class="muted">Chưa có cache. Đồng bộ trước.</p>'
      : /* HTML */ `<p>
            <span class="badge ${offline ? "amber" : "green"}"
              >${offline ? "Đọc cache · không gọi API" : "Vừa đồng bộ API"}</span
            >
          </p>
          <p class="muted">Lưu lúc ${date(c.at)}</p>
          ${c.items
            .map(
              (p) =>
                `<div class="cache-item"><strong>${e(p.name)}</strong><br>${money(p.price)} · tồn ${p.stock}</div>`,
            )
            .join("")}
          <p class="muted">Cache có thể cũ; mọi thao tác ghi vẫn phải qua API.</p>`);
}

export function renderLab() {
  const maria = state.config.db_engine === "mariadb";
  $("#main").innerHTML =
    heading("API, MariaDB & DBeaver", "Ngày 3–4, 6–10 và 18–20 · quan sát, truy vấn và đối soát.") +
    (!maria
      ? '<div class="notice warn">Đang dùng SQLite dự phòng. Bài MariaDB/DBeaver cần chạy setup-mariadb.bat và chọn DB_ENGINE=mariadb; các hàm MariaDB riêng sẽ không chạy trên SQLite.</div>'
      : '<div class="notice success">Đang kết nối MariaDB thật. Phòng SQL sử dụng tài khoản chỉ đọc riêng.</div>') +
    /* HTML */ `<div class="grid2">
      <section class="panel">
        <h2>Thư viện SQL thực hành</h2>
        <p class="muted">
          SELECT, JOIN, GROUP BY/HAVING, COUNT/SUM/AVG, DISTINCT, LIKE, IN, BETWEEN và LIMIT.
        </p>
        ${canEdit()
          ? /* HTML */ `<form id="sql-form" class="stack">
              <select id="sql-example" aria-label="Ví dụ SQL">
                ${sqlExamples
                  .map((x, i) => `<option value="${i}">${e(x[0])}</option>`)
                  .join("")}</select
              ><label
                >Câu truy vấn<textarea name="sql" id="sql-input" class="mono" rows="6">
${e(sqlExamples[0][1])}</textarea
                ></label
              ><button class="primary">Chạy SELECT</button>
            </form>`
          : "<p>Editor/admin có quyền dùng phòng SQL.</p>"}
        <div id="sql-result"></div>
      </section>
      <section class="panel">
        <h2>Kết nối bằng DBeaver</h2>
        <p>
          DBMS: <strong>${maria ? "MariaDB" : "SQLite (dự phòng)"}</strong> · DBeaver là công cụ
          client, không phải database.
        </p>
        <p class="muted">
          Dùng tài khoản brse_reader để kiểm tra dữ liệu. Không sử dụng tài khoản ghi của ứng dụng
          trong bài đối soát.
        </p>
        <button data-action="db-connection" ${!canEdit() ? "disabled" : ""}>
          Xem thông số kết nối
        </button>
        <div id="db-connection"></div>
        <p>
          <a href="/handbook.html#database" target="_blank" rel="noopener"
            >Hướng dẫn DBeaver và ERD 5 bảng</a
          >
        </p>
        <div class="notice">
          Các tài khoản thực hành không được đọc password hash, OTP hoặc session. DB MariaDB chỉ mở
          tại máy server: 127.0.0.1:3307.
        </div>
      </section>
    </div>` +
    /* HTML */ `<div class="grid2">
      <section class="panel">
        <h2>Postman & Bearer token</h2>
        <p>
          Đăng nhập trong trình duyệt dùng cookie; bài ngày 4 dùng token trong header để so sánh hai
          cách xác thực.
        </p>
        <ol>
          <li>Tải collection và chạy <strong>Token login</strong>.</li>
          <li>Token được lưu vào biến accessToken của Postman.</li>
          <li>
            Gọi <code>GET /api/auth/me</code> với
            <code>Authorization: Bearer {{accessToken}}</code>.
          </li>
          <li>Thử token sai (401), giá âm (400), ID không tồn tại (404); đối chiếu DevTools.</li>
        </ol>
        <a href="/api/lab/postman" download>Tải Postman collection theo địa chỉ hiện tại</a>
        <div class="notice warn">
          Token là thông tin đăng nhập. Che token/cookie trước khi chụp ảnh hoặc đưa vào Issue
          Report.
        </div>
      </section>
      <section class="panel">
        <h2>HTTP & chẩn đoán lỗi</h2>
        <div class="row">
          ${["400", "401", "403", "404", "409", "413", "415", "422", "429", "500", "503"]
            .map(
              (code) =>
                /* HTML */ `<button
                  class="small"
                  data-action="http-error"
                  data-code="${code}"
                  ${!canEdit() ? "disabled" : ""}
                >
                  ${code}
                </button>`,
            )
            .join("")}
        </div>
        <p class="muted">
          Các nút mã lỗi trả response có chủ đích để học đọc log; không phải bằng chứng một sự cố
          đang xảy ra.
        </p>
        <div class="row">
          <button data-action="expire-session">Làm hết hạn phiên hiện tại</button
          ><button data-action="cors-test">Thử CORS khác origin</button>
        </div>
        <div id="http-result"></div>
      </section>
    </div>` +
    tracePanel();
}
