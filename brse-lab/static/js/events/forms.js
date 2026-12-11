import { api } from "../core/api.js";
import { $, e, errorBox, toast } from "../core/dom.js";
import { state } from "../core/state.js";
import { renderView } from "../router.js";
import { login } from "../views/auth.js";
import { fileData } from "../views/files.js";
import { loadProducts, productsPage } from "../views/products.js";

export async function handleSubmit(event) {
  if (event.target.id === "practice-form") return;
  const form = event.target;
  if (!(form instanceof HTMLFormElement)) return;
  event.preventDefault();
  const button = event.submitter;
  if (button) button.disabled = true;
  try {
    const d = Object.fromEntries(new FormData(form));
    if (form.id === "auth-form") {
      if (state.authTab === "login") return await login(d.email, d.password);
      const endpoint = {
        register: "register",
        verify: "verify",
        forgot: "forgot",
      }[state.authTab];
      const r = await api("/api/auth/" + endpoint, "POST", d);
      $("#auth-result").innerHTML = `<div class="notice success">${e(r.message)}</div>`;
      toast(r.message);
    }
    if (form.id === "filter-form") {
      state.filters = d;
      state.page = 1;
      await loadProducts();
      productsPage();
    }
    if (form.id === "product-form") {
      ["category_id", "price", "stock"].forEach((k) => (d[k] = Number(d[k])));
      if (state.editing) d.version = state.editing.version;
      await api(
        "/api/products" + (state.editing ? "/" + state.editing.id : ""),
        state.editing ? "PUT" : "POST",
        d,
      );
      $("#modal").close();
      toast("Đã lưu sản phẩm.");
      await renderView();
    }
    if (form.id === "order-form") {
      if (!state.cart.length) throw new Error("Cần thêm ít nhất một sản phẩm.");
      const r = await api("/api/orders", "POST", {
        shipping_address: d.shipping_address,
        items: state.cart,
      });
      $("#modal").close();
      toast("Đã tạo đơn #" + r.id);
      await renderView();
    }
    if (form.id === "upload-form") {
      await api("/api/files", "POST", {
        ...(await fileData(d.file)),
        product_id: Number(d.product_id),
      });
      toast("Đã tải ảnh lên.");
      await renderView();
    }
    if (form.id === "import-form") {
      const r = await api("/api/products/import", "POST", await fileData(d.file));
      $("#import-result").innerHTML = `<div class="notice success">${e(r.message)}</div>`;
      toast(r.message);
    }
    if (form.id === "sql-form") {
      const r = await api("/api/lab/sql", "POST", d);
      $("#sql-result").innerHTML = /* HTML */ `<p class="muted">
          ${r.rows.length} dòng${r.truncated ? " (đã cắt còn 200 dòng)" : ""}
        </p>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                ${r.columns.map((c) => "<th>" + e(c) + "</th>").join("")}
              </tr>
            </thead>
            <tbody>
              ${r.rows
                .map((row) => "<tr>" + row.map((v) => "<td>" + e(v) + "</td>").join("") + "</tr>")
                .join("")}
            </tbody>
          </table>
        </div>`;
    }
  } catch (err) {
    const target = $("#modal").open
      ? $("#modal-error")
      : form.id === "auth-form"
        ? $("#auth-result")
        : form.id === "import-form"
          ? $("#import-result")
          : form.id === "sql-form"
            ? $("#sql-result")
            : null;
    if (target) target.innerHTML = errorBox(err);
    toast(err.message, true);
  } finally {
    if (button) button.disabled = false;
  }
}
