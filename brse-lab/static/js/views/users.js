import { tracePanel } from "../core/api.js";
import { $, e } from "../core/dom.js";
import { state } from "../core/state.js";
import { heading } from "./layout.js";

export function renderUsers() {
  $("#main").innerHTML =
    heading(
      "Người dùng & phân quyền",
      "Thực hành RBAC và trường hợp tài khoản bị khóa trong ngày 21.",
    ) +
    /* HTML */ `<section class="panel">
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Tài khoản</th>
              <th>Trạng thái</th>
              <th>Vai trò</th>
              <th>Thao tác</th>
            </tr>
          </thead>
          <tbody>
            ${state.users
              .map(
                (u) =>
                  /* HTML */ `<tr>
                    <td>
                      <strong>${e(u.name)}</strong>
                      <div class="meta">${e(u.email)}</div>
                    </td>
                    <td>
                      <span class="badge ${u.is_locked ? "red" : u.verified ? "green" : "amber"}"
                        >${u.is_locked
                          ? "Đang khóa"
                          : u.verified
                            ? "Đã xác thực"
                            : "Chưa xác thực"}</span
                      >
                    </td>
                    <td>
                      <select
                        id="role-${u.id}"
                        aria-label="Vai trò của ${e(u.name)}"
                        ${u.id === state.user.id ? "disabled" : ""}
                      >
                        ${["admin", "editor", "viewer"]
                          .map((r) => `<option ${u.role === r ? "selected" : ""}>${r}</option>`)
                          .join("")}
                      </select>
                    </td>
                    <td class="actions">
                      <button
                        class="small"
                        data-action="user-role"
                        data-id="${u.id}"
                        ${u.id === state.user.id ? "disabled" : ""}
                      >
                        Lưu quyền
                      </button>
                      <button
                        class="small ${u.is_locked ? "" : "danger"}"
                        data-action="user-lock"
                        data-id="${u.id}"
                        data-locked="${u.is_locked ? "false" : "true"}"
                        ${u.id === state.user.id ? "disabled" : ""}
                      >
                        ${u.is_locked ? "Mở khóa" : "Khóa"}
                      </button>
                    </td>
                  </tr>`,
              )
              .join("")}
          </tbody>
        </table>
      </div>
      <div class="notice">
        Khóa tài khoản thu hồi mọi session/token. Login đúng mật khẩu khi đang khóa trả 403; sau mở
        khóa phải đăng nhập lại. Không tự khóa tài khoản đang dùng.
      </div>
    </section>` +
    tracePanel();
}
