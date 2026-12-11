import { api, tracePanel } from "./core/api.js";
import { $, e } from "./core/dom.js";
import { state } from "./core/state.js";
import { renderCodeRoom } from "./views/code.js";
import { renderCurriculum } from "./views/curriculum.js";
import { home } from "./views/dashboard.js";
import { filesPage } from "./views/files.js";
import { inboxHTML } from "./views/inbox.js";
import { renderLab } from "./views/lab.js";
import { heading, shell } from "./views/layout.js";
import { ordersPage } from "./views/orders.js";
import { allProducts, loadProducts, productsPage } from "./views/products.js";
import { renderUsers } from "./views/users.js";
import { renderWorkshop } from "./views/workshop.js";

export async function renderView() {
  shell();
  try {
    if (state.view === "home") await home();
    if (state.view === "products") {
      await loadProducts();
      productsPage();
    }
    if (state.view === "orders") {
      await allProducts();
      state.orders = await api("/api/orders");
      ordersPage();
    }
    if (state.view === "files") {
      await allProducts();
      state.files = await api("/api/files");
      filesPage();
    }
    if (state.view === "inbox") {
      const list = await api("/api/notifications");
      $("#main").innerHTML =
        heading("Thông báo", "Theo dõi kết quả nghiệp vụ và phân biệt các kênh gửi.") +
        '<div class="notice warn">Các bản ghi dưới đây mô phỏng email, SMS và push. Không kết nối nhà cung cấp bên ngoài.</div><div class="panel">' +
        inboxHTML(list) +
        "</div>" +
        tracePanel();
    }
    if (state.view === "lab") renderLab();
    if (state.view === "code") await renderCodeRoom();
    if (state.view === "workshop") await renderWorkshop();
    if (state.view === "guide") renderCurriculum();
    if (state.view === "users") {
      state.users = await api("/api/users");
      renderUsers();
    }
  } catch (err) {
    $("#main").innerHTML =
      heading("Không tải được dữ liệu", e(err.message)) +
      /* HTML */ `<button data-action="retry">Thử lại</button>
        <button data-action="back-login">Về đăng nhập</button>` +
      tracePanel();
  }
}
