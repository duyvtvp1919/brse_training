import { $, e } from "../core/dom.js";
import { state } from "../core/state.js";

export const nav = [
  ["home", "◫", "Tổng quan"],
  ["products", "▤", "Sản phẩm"],
  ["orders", "▦", "Đơn hàng"],
  ["files", "▧", "Tệp & Excel"],
  ["inbox", "✉", "Thông báo"],
  ["lab", "⌘", "Phòng thực hành"],
  ["code", "⌨", "Phòng đọc code"],
  ["workshop", "▣", "Xưởng BrSE"],
  ["guide", "☷", "Lộ trình 25 ngày"],
  ["users", "♙", "Người dùng"],
];

export function shell() {
  $("#app").innerHTML = /* HTML */ `<div class="shell">
    <aside class="sidebar">
      <div class="brand"><span class="brandmark">B</span> BrSE LAB</div>
      <div class="side-label">KHÔNG GIAN THỰC HÀNH</div>
      <nav class="nav" aria-label="Điều hướng chính">
        ${nav
          .filter(([v]) => v !== "users" || state.user.role === "admin")
          .map(
            ([v, i, n]) =>
              /* HTML */ `<button
                data-action="nav"
                data-view="${v}"
                class="${state.view === v ? "active" : ""}"
              >
                <span class="nav-icon">${i}</span>${n}
              </button>`,
          )
          .join("")}
      </nav>
      <div class="side-footer">
        <strong>Kiến thức thành kỹ năng.</strong><br />25 ngày · 5 chặng thực hành<br /><br />API và
        ${e((state.config.db_engine || "sqlite").toUpperCase())} thật.<br />Email / SMS / push mô
        phỏng.
      </div>
    </aside>
    <section class="content">
      <header class="topbar">
        <span class="muted"
          >Đào tạo BrSE <span aria-hidden="true"> / </span
          ><strong>${e(nav.find((n) => n[0] === state.view)?.[2])}</strong></span
        >
        <div class="right">
          <span class="badge green">${e(state.config.environment.toUpperCase())} · LOCAL</span
          ><span>${e(state.user.name)} <span class="badge">${e(state.user.role)}</span></span
          ><button class="small" data-action="logout">Đăng xuất</button>
        </div>
      </header>
      <main id="main"><p>Đang tải dữ liệu…</p></main>
    </section>
  </div>`;
}

export function heading(title, subtitle, actions = "") {
  return /* HTML */ `<div class="page-head">
    <div>
      <span class="eyebrow">BRSE PRACTICE WORKSPACE</span>
      <h1>${title}</h1>
      <p>${subtitle}</p>
    </div>
    <div class="row">${actions}</div>
  </div>`;
}
