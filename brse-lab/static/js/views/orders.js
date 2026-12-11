import { tracePanel } from "../core/api.js";
import { $, date, e, money, showModal } from "../core/dom.js";
import { canEdit, state } from "../core/state.js";
import { heading } from "./layout.js";

export function statusBadge(status) {
  return /* HTML */ `<span
    class="badge ${status === "approved" ? "green" : status === "rejected" ? "red" : "amber"}"
    >${{ pending: "Chờ duyệt", approved: "Đã duyệt", rejected: "Từ chối" }[status]}</span
  >`;
}

export function ordersPage() {
  $("#main").innerHTML =
    heading(
      "Đơn hàng",
      "Giữ hàng khi tạo đơn; snapshot giá và địa chỉ được lưu trong database.",
      '<button class="primary" data-action="new-order">Tạo đơn hàng</button>',
    ) +
    /* HTML */ `<div class="notice">
        Mỗi đơn bắt đầu ở trạng thái chờ duyệt. Editor/Admin có thể duyệt hoặc từ chối một lần. Từ
        chối sẽ trả lại tồn kho; đổi giá sản phẩm không làm đổi giá đơn cũ.
      </div>
      ${state.orders.length
        ? state.orders
            .map(
              (o) =>
                /* HTML */ `<section class="panel">
                  <div class="panel-header">
                    <div>
                      <h2>Đơn #${o.id} ${statusBadge(o.status)}</h2>
                      <span class="muted">${e(o.customer)} · ${date(o.created_at)}</span>
                    </div>
                    <strong>${money(o.total)}</strong>
                  </div>
                  <p>${e(o.shipping_address)}</p>
                  <div class="table-wrap">
                    <table>
                      <thead>
                        <tr>
                          <th>Sản phẩm (snapshot)</th>
                          <th>Giá lúc đặt</th>
                          <th>Số lượng</th>
                          <th>Thành tiền</th>
                        </tr>
                      </thead>
                      <tbody>
                        ${o.items
                          .map(
                            (i) =>
                              /* HTML */ `<tr>
                                <td>${e(i.product_name)}</td>
                                <td>${money(i.unit_price)}</td>
                                <td>${i.quantity}</td>
                                <td>${money(i.quantity * i.unit_price)}</td>
                              </tr>`,
                          )
                          .join("")}
                      </tbody>
                    </table>
                  </div>
                  ${canEdit() && o.status === "pending"
                    ? /* HTML */ `<div class="row">
                        <button
                          class="small primary"
                          data-action="order-status"
                          data-id="${o.id}"
                          data-status="approved"
                        >
                          Duyệt đơn</button
                        ><button
                          class="small danger"
                          data-action="order-status"
                          data-id="${o.id}"
                          data-status="rejected"
                        >
                          Từ chối & hoàn kho
                        </button>
                      </div>`
                    : ""}
                </section>`,
            )
            .join("")
        : '<div class="panel empty">Chưa có đơn hàng. Tạo đơn đầu tiên để thực hành quan hệ Orders – Order_Items.</div>'}` +
    tracePanel();
}

export function orderModal() {
  state.cart = [];
  showModal(
    "Tạo đơn hàng",
    /* HTML */ `<form id="order-form">
      <label
        >Địa chỉ giao hàng<textarea name="shipping_address" required minlength="5" maxlength="300">
Hà Nội, Việt Nam</textarea
        >
      </label>
      <div class="row">
        <select id="cart-product" aria-label="Chọn sản phẩm">
          ${state.allProducts
            .filter((p) => p.stock > 0)
            .map(
              (p) =>
                `<option value="${p.id}">${e(p.name)} · ${money(p.price)} · tồn ${p.stock}</option>`,
            )
            .join("")}</select
        ><input
          id="cart-qty"
          type="number"
          min="1"
          max="10000"
          value="1"
          aria-label="Số lượng"
        /><button type="button" data-action="cart-add">Thêm vào đơn</button>
      </div>
      <div id="cart-list" class="empty">Chưa chọn sản phẩm.</div>
      <div class="row form-actions">
        <button type="button" data-action="close-modal">Hủy</button
        ><button class="primary">Tạo đơn & giữ hàng</button>
      </div>
    </form>`,
  );
}

export function renderCart() {
  $("#cart-list").className = "";
  $("#cart-list").innerHTML =
    state.cart
      .map((item) => {
        const p = state.allProducts.find((p) => p.id === item.product_id);
        return /* HTML */ `<div class="row spread">
          <span>${e(p.name)} × ${item.quantity}</span
          ><button type="button" class="small danger" data-action="cart-remove" data-id="${p.id}">
            Bỏ
          </button>
        </div>`;
      })
      .join("") +
    /* HTML */ `<p>
        <strong
          >Tổng dự kiến:
          ${money(
            state.cart.reduce(
              (s, i) => s + state.allProducts.find((p) => p.id === i.product_id).price * i.quantity,
              0,
            ),
          )}</strong
        >
      </p>
      <p class="muted">Máy chủ sẽ kiểm tra lại giá và tồn kho khi tạo đơn.</p>`;
}
