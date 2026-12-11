import { api } from "../core/api.js";
import { $, e } from "../core/dom.js";
import { state } from "../core/state.js";
import { renderView } from "../router.js";

export function authPage() {
  const tab = state.authTab;
  const forms = {
    login: /* HTML */ `<label
        >Email<input
          name="email"
          type="email"
          value="admin@brse.local"
          required
          autocomplete="username" /></label
      ><label
        >Mật khẩu<input
          name="password"
          type="password"
          value="Demo@12345"
          required
          autocomplete="current-password" /></label
      ><button class="primary">Đăng nhập</button>`,
    register: /* HTML */ `<label
        >Họ tên<input name="name" required minlength="2" maxlength="80" /></label
      ><label>Email<input name="email" type="email" required /></label
      ><label
        >Mật khẩu<input
          name="password"
          type="password"
          required
          minlength="8"
          maxlength="128"
          placeholder="Tối thiểu 8 ký tự, gồm chữ và số" /></label
      ><button class="primary">Tạo tài khoản viewer</button>`,
    verify: /* HTML */ `<label>Email<input name="email" type="email" required /></label
      ><label
        >OTP xác thực<input
          name="code"
          inputmode="numeric"
          pattern="[0-9]{6}"
          maxlength="6"
          required
      /></label>
      <div class="row">
        <button class="primary">Xác thực tài khoản</button
        ><button type="button" data-action="resend">Gửi lại OTP</button>
      </div>`,
    forgot: /* HTML */ `<label>Email<input name="email" type="email" required /></label
      ><button class="primary">Gửi OTP đặt lại mật khẩu</button>
      <hr />
      <label>OTP nhận được<input name="code" inputmode="numeric" maxlength="6" /></label
      ><label
        >Mật khẩu mới<input name="password" type="password" minlength="8" maxlength="128" /></label
      ><button type="button" data-action="reset-password">Đổi mật khẩu bằng OTP</button>`,
  };
  $("#app").innerHTML = /* HTML */ `<div class="auth">
    <section class="auth-brand">
      <div class="brand"><span class="brandmark">B</span> BrSE LAB</div>
      <span class="eyebrow">HỌC TỪ MỘT HỆ THỐNG THẬT</span>
      <h1>Hiểu luồng dữ liệu.<br />Tự tin làm BrSE.</h1>
      <p>Không gian thực hành kiến trúc, dữ liệu, API và kiểm thử trong 25 ngày.</p>
      <div class="architecture">
        BROWSER · giao diện<br />PYTHON API · nghiệp vụ<br />${e(
          (state.config.db_engine || "sqlite").toUpperCase(),
        )}
        · dữ liệu
      </div>
    </section>
    <section class="auth-main">
      <span class="badge green">LOCAL / ${e(state.config.environment.toUpperCase())}</span>
      <h2 class="auth-title">Bắt đầu phiên thực hành</h2>
      <div class="tabs">
        ${[
          ["login", "Đăng nhập"],
          ["register", "Đăng ký"],
          ["verify", "Xác thực OTP"],
          ["forgot", "Quên mật khẩu"],
        ]
          .map(
            ([id, text]) =>
              /* HTML */ `<button
                data-action="auth-tab"
                data-tab="${id}"
                class="${tab === id ? "active" : ""}"
              >
                ${text}
              </button>`,
          )
          .join("")}
      </div>
      <form id="auth-form" data-kind="${tab}">${forms[tab]}</form>
      <div id="auth-result"></div>
      <div class="demo-accounts">
        <p><strong>Tài khoản có sẵn</strong> · mật khẩu <code>Demo@12345</code></p>
        <div class="row">
          ${["admin", "editor", "viewer"]
            .map(
              (r) =>
                `<button class="small" data-action="quick-login" data-role="${r}">${r}</button>`,
            )
            .join("")}
        </div>
      </div>
      <details class="notice warn">
        <summary>Hộp thư OTP mô phỏng</summary>
        <p>
          Chỉ dùng trong mạng thực hành tin cậy. Không gửi email/SMS thật. Nhập email đã đăng ký để
          xem OTP.
        </p>
        <div class="row">
          <input
            id="inbox-email"
            type="email"
            placeholder="Email của bạn"
            aria-label="Email hộp thư"
          /><button type="button" data-action="public-inbox">Đọc hộp thư</button>
        </div>
        <div id="public-inbox"></div>
      </details>
      <a href="/plan-changes.html" target="_blank" rel="noopener">Đối chiếu kế hoạch mới</a>
    </section>
  </div>`;
}

export async function login(email, password) {
  await api("/api/auth/login", "POST", { email, password });
  state.user = await api("/api/auth/me");
  state.categories = await api("/api/categories");
  state.view = "home";
  await renderView();
}
