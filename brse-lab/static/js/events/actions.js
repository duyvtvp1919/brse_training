import { api } from "../core/api.js";
import { $, e, errorBox, readLocal, showModal, toast, writeLocal } from "../core/dom.js";
import { state } from "../core/state.js";
import { renderView } from "../router.js";
import { authPage, login } from "../views/auth.js";
import { days } from "../views/curriculum.js";
import { inboxHTML } from "../views/inbox.js";
import { cacheView } from "../views/lab.js";
import { orderModal, renderCart } from "../views/orders.js";
import { allProducts, loadProducts, productModal, productsPage } from "../views/products.js";

export async function handleClick(event) {
  const b = event.target.closest("[data-action]");
  if (!b || b.disabled) return;
  const a = b.dataset.action;
  try {
    if (a === "auth-tab") {
      state.authTab = b.dataset.tab;
      authPage();
    }
    if (a === "quick-login") await login(b.dataset.role + "@brse.local", "Demo@12345");
    if (a === "public-inbox") {
      const email = $("#inbox-email").value;
      const r = await api("/api/demo/inbox?email=" + encodeURIComponent(email));
      $("#public-inbox").innerHTML = inboxHTML(r.items);
    }
    if (a === "reset-password" || a === "resend") {
      const d = Object.fromEntries(new FormData($("#auth-form")));
      const r = await api("/api/auth/" + (a === "resend" ? "resend" : "reset"), "POST", d);
      $("#auth-result").innerHTML = `<div class="notice success">${e(r.message)}</div>`;
      toast(r.message);
    }
    if (a === "nav") {
      state.view = b.dataset.view;
      await renderView();
    }
    if (a === "retry") await renderView();
    if (a === "back-login") {
      state.user = null;
      state.authTab = "login";
      authPage();
    }
    if (a === "logout") {
      await api("/api/auth/logout", "POST", {});
      state.user = null;
      state.trace = [];
      authPage();
    }
    if (a === "new-product") productModal();
    if (a === "edit-product") productModal(await api("/api/products/" + b.dataset.id));
    if (a === "view-product") {
      const p = await api("/api/products/" + b.dataset.id);
      showModal(
        "Chi tiết sản phẩm",
        /* HTML */ `<pre>${e(JSON.stringify(p, null, 2))}</pre>
          <p class="muted">Dùng id và version để đối chiếu với SQL.</p>`,
      );
    }
    if (a === "close-modal") $("#modal").close();
    if (["delete-product", "restore-product", "hard-product"].includes(a)) {
      const p = state.products.find((p) => p.id === Number(b.dataset.id));
      const restore = a === "restore-product";
      const hard = a === "hard-product";
      if (
        !confirm(
          (restore
            ? "Khôi phục "
            : hard
              ? "Xóa vĩnh viễn (không hoàn tác) "
              : "Chuyển vào thùng rác: ") +
            p.name +
            "?",
        )
      )
        return;
      const r = await api(
        "/api/products/" + p.id + (restore ? "/restore" : hard ? "/hard" : ""),
        restore ? "POST" : "DELETE",
        { version: p.version },
      );
      toast(r.message);
      await loadProducts();
      if (!state.products.length && state.page > 1) {
        state.page--;
        await loadProducts();
      }
      productsPage();
    }
    if (a === "page") {
      state.page = Number(b.dataset.page);
      await loadProducts();
      productsPage();
    }
    if (a === "clear-filter") {
      state.filters = {
        search: "",
        category: "",
        stock: "",
        sort: "newest",
        deleted: "0",
      };
      state.page = 1;
      await loadProducts();
      productsPage();
    }
    if (a === "new-order") orderModal();
    if (a === "cart-add") {
      const pid = Number($("#cart-product").value),
        qty = Number($("#cart-qty").value);
      const p = state.allProducts.find((p) => p.id === pid);
      if (!p || !Number.isInteger(qty) || qty < 1)
        throw new Error("Chọn sản phẩm và số lượng nguyên dương.");
      const item = state.cart.find((i) => i.product_id === pid);
      if ((item ? item.quantity : 0) + qty > p.stock) throw new Error("Số lượng vượt tồn kho.");
      if (item) item.quantity += qty;
      else state.cart.push({ product_id: pid, quantity: qty });
      renderCart();
    }
    if (a === "cart-remove") {
      state.cart = state.cart.filter((i) => i.product_id !== Number(b.dataset.id));
      renderCart();
    }
    if (a === "order-status") {
      const o = state.orders.find((o) => o.id === Number(b.dataset.id));
      const r = await api("/api/orders/" + o.id, "PUT", {
        status: b.dataset.status,
        version: o.version,
      });
      toast(r.message);
      await renderView();
    }
    if (a === "delete-file") {
      if (!confirm("Xóa ảnh này khỏi ổ đĩa và database?")) return;
      await api("/api/files/" + b.dataset.id, "DELETE");
      toast("Đã xóa ảnh.");
      await renderView();
    }
    if (a === "user-role") {
      const r = await api("/api/users/" + b.dataset.id + "/role", "PUT", {
        role: $("#role-" + b.dataset.id).value,
      });
      toast(r.message);
    }
    if (a === "http-error") {
      try {
        await api("/api/lab/error?code=" + b.dataset.code);
      } catch (err) {
        $("#http-result").innerHTML =
          `<div class="notice warn">Đã nhận HTTP ${err.status}: ${e(err.message)}</div>`;
      }
    }
    if (a === "expire-session") {
      await api("/api/lab/expire", "POST", {});
      try {
        await api("/api/auth/me");
      } catch (err) {
        $("#http-result").innerHTML =
          errorBox(err) + '<button data-action="back-login">Đăng nhập lại</button>';
      }
    }
    if (a === "cors-test") {
      const other = location.hostname === "localhost" ? "127.0.0.1" : "localhost";
      try {
        await fetch(`http://${other}:${location.port}/api/config`);
        $("#http-result").innerHTML =
          '<div class="notice">Trình duyệt cho phép request. Kiểm tra xem có đang tắt web security không.</div>';
      } catch {
        const msg =
          "Trình duyệt không cho JavaScript đọc response khác origin. Xem Console/Network để phân biệt CORS với lỗi kết nối; server không gửi Access-Control-Allow-Origin.";
        $("#http-result").innerHTML = '<div class="notice warn">' + msg + "</div>";
      }
    }
    if (a === "cache-sync") {
      const products = await allProducts();
      writeLocal("brse-product-cache", {
        at: new Date().toISOString(),
        items: products.slice(0, 5),
      });
      cacheView(false);
    }
    if (a === "cache-read") cacheView(true);
    if (a === "cache-clear") {
      localStorage.removeItem("brse-product-cache");
      cacheView(true);
    }
    if (a === "audit") {
      const rows = await api("/api/audit");
      $("#audit-result").innerHTML = "<pre>" + e(JSON.stringify(rows, null, 2)) + "</pre>";
    }
    if (a === "export-progress") {
      const checked = readLocal("brse-checks-v2", []);
      const text = JSON.stringify(
        {
          exported_at: new Date().toISOString(),
          self_reported: true,
          days: days.map((d, i) => ({
            day: i + 1,
            title: d[0],
            done: checked.includes(i + 1),
          })),
        },
        null,
        2,
      );
      const url = URL.createObjectURL(new Blob([text], { type: "application/json" }));
      const link = document.createElement("a");
      link.href = url;
      link.download = "brse-progress.json";
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }
  } catch (err) {
    toast(err.message, true);
    if ($("#modal").open) $("#modal-error").innerHTML = errorBox(err);
  }
}
