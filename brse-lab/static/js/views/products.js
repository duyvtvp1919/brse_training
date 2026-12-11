import { api, tracePanel } from "../core/api.js";
import { $, categoryOptions, e, money, showModal } from "../core/dom.js";
import { canEdit, state } from "../core/state.js";
import { heading } from "./layout.js";

export async function loadProducts() {
  const params = new URLSearchParams({
    ...state.filters,
    page: state.page,
    size: 5,
  });
  const result = await api("/api/products?" + params);
  state.products = result.items;
  state.total = result.total;
  return result;
}

export async function allProducts() {
  let page = 1,
    items = [],
    r;
  do {
    r = await api("/api/products?size=50&page=" + page++);
    items.push(...r.items);
  } while (items.length < r.total);
  state.allProducts = items;
  return items;
}

export function productsPage() {
  const f = state.filters;
  $("#main").innerHTML =
    heading(
      "Quản lý sản phẩm",
      "CRUD, validation, phân trang và xử lý sửa đồng thời.",
      canEdit()
        ? '<button class="primary" data-action="new-product">Thêm sản phẩm</button>'
        : '<span class="badge">Chế độ chỉ xem</span>',
    ) +
    /* HTML */ `<section class="panel">
        <form id="filter-form" class="toolbar">
          <input
            name="search"
            value="${e(f.search)}"
            placeholder="Tìm theo tên hoặc SKU…"
            aria-label="Tìm sản phẩm"
          /><select name="category" aria-label="Danh mục">
            <option value="">Tất cả danh mục</option>
            ${categoryOptions(f.category)}</select
          ><select name="stock" aria-label="Tồn kho">
            ${[
              ["", "Mọi tồn kho"],
              ["available", "Còn hàng"],
              ["out", "Hết hàng"],
            ]
              .map(
                ([v, t]) => `<option value="${v}" ${f.stock === v ? "selected" : ""}>${t}</option>`,
              )
              .join("")}</select
          ><select name="sort" aria-label="Sắp xếp">
            ${[
              ["newest", "Mới nhất"],
              ["name", "Tên A–Z"],
              ["price_asc", "Giá tăng dần"],
              ["price_desc", "Giá giảm dần"],
            ]
              .map(
                ([v, t]) => `<option value="${v}" ${f.sort === v ? "selected" : ""}>${t}</option>`,
              )
              .join("")}</select
          ><select name="deleted" aria-label="Trạng thái xóa">
            <option value="0" ${f.deleted === "0" ? "selected" : ""}>Đang hoạt động</option>
            <option value="1" ${f.deleted === "1" ? "selected" : ""}>Thùng rác</option></select
          ><button>Lọc</button><button type="button" data-action="clear-filter">Đặt lại</button>
        </form>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Sản phẩm</th>
                <th>Danh mục</th>
                <th>Đơn giá</th>
                <th>Tồn kho</th>
                <th>Phiên bản</th>
                <th>Thao tác</th>
              </tr>
            </thead>
            <tbody>
              ${state.products
                .map(
                  (p) =>
                    /* HTML */ `<tr>
                      <td>
                        <strong>${e(p.name)}</strong>
                        <div class="meta">${e(p.sku)} · #${p.id}</div>
                      </td>
                      <td>${e(p.category_name)}</td>
                      <td class="money">${money(p.price)}</td>
                      <td>
                        <span class="badge ${p.stock ? "green" : "amber"}"
                          >${p.stock} ${p.stock ? "sản phẩm" : "· hết hàng"}</span
                        >
                      </td>
                      <td><code>v${p.version}</code></td>
                      <td class="actions">
                        <button class="small" data-action="view-product" data-id="${p.id}">
                          Xem
                        </button>
                        ${canEdit()
                          ? p.is_deleted
                            ? /* HTML */ `<button
                                  class="small"
                                  data-action="restore-product"
                                  data-id="${p.id}"
                                >
                                  Khôi phục
                                </button>
                                ${state.user.role === "admin"
                                  ? `<button class="small danger" data-action="hard-product" data-id="${p.id}">Xóa hẳn</button>`
                                  : ""}`
                            : /* HTML */ `<button
                                  class="small"
                                  data-action="edit-product"
                                  data-id="${p.id}"
                                >
                                  Sửa
                                </button>
                                <button
                                  class="small danger"
                                  data-action="delete-product"
                                  data-id="${p.id}"
                                >
                                  Xóa
                                </button>`
                          : ""}
                      </td>
                    </tr>`,
                )
                .join("")}
            </tbody>
          </table>
        </div>
        ${!state.products.length
          ? '<div class="empty">Không có sản phẩm phù hợp. Hãy đổi bộ lọc hoặc thêm sản phẩm.</div>'
          : ""}
        <div class="pagination">
          <span>${state.total} sản phẩm · 5 dòng mỗi trang</span>
          <div class="row">
            <button
              class="small"
              data-action="page"
              data-page="${state.page - 1}"
              ${state.page <= 1 ? "disabled" : ""}
            >
              Trang trước</button
            ><span>${state.page} / ${Math.max(1, Math.ceil(state.total / 5))}</span
            ><button
              class="small"
              data-action="page"
              data-page="${state.page + 1}"
              ${state.page * 5 >= state.total ? "disabled" : ""}
            >
              Trang sau
            </button>
          </div>
        </div>
      </section>
      <div class="notice">
        Bài tập ngày 22: mở cùng một sản phẩm ở hai tab. Lưu ở tab A rồi lưu ở tab B để quan sát lỗi
        <strong>409 Conflict</strong>.
      </div>` +
    tracePanel();
}

export function productModal(product) {
  const p = product || {
    sku: "",
    name: "",
    category_id: 1,
    price: 0,
    stock: 0,
  };
  state.editing = product;
  showModal(
    product ? "Chỉnh sửa sản phẩm" : "Thêm sản phẩm",
    /* HTML */ `<form id="product-form">
      <div class="grid2">
        <label
          >SKU<input
            name="sku"
            value="${e(p.sku)}"
            required
            maxlength="30"
            pattern="[A-Za-z0-9_-]+" /></label
        ><label
          >Danh mục<select name="category_id">
            ${categoryOptions(p.category_id)}
          </select></label
        >
      </div>
      <label
        >Tên sản phẩm<input name="name" value="${e(p.name)}" required minlength="2" maxlength="120"
      /></label>
      <div class="grid2">
        <label
          >Giá bán (VND)<input
            name="price"
            type="number"
            min="0"
            max="1000000000"
            step="1"
            value="${p.price}"
            required /></label
        ><label
          >Tồn kho<input
            name="stock"
            type="number"
            min="0"
            max="1000000"
            step="1"
            value="${p.stock}"
            required
        /></label>
      </div>
      ${product
        ? /* HTML */ `<div class="notice">
            Đang chỉnh sửa phiên bản <strong>${p.version}</strong>. Máy chủ sẽ từ chối nếu bản ghi
            đã thay đổi.
          </div>`
        : ""}
      <div class="row form-actions">
        <button type="button" data-action="close-modal">Hủy</button
        ><button class="primary">${product ? "Lưu thay đổi" : "Tạo sản phẩm"}</button>
      </div>
    </form>`,
  );
}
