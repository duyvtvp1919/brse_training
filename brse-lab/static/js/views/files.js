import { tracePanel } from "../core/api.js";
import { $, date, e } from "../core/dom.js";
import { canEdit, state } from "../core/state.js";
import { heading } from "./layout.js";

export function filesPage() {
  $("#main").innerHTML =
    heading("Tệp & Excel", "Thực hành upload/download và import/export dữ liệu có kiểm tra lỗi.") +
    /* HTML */ `<div class="grid2">
        <section class="panel">
          <h2>Ảnh sản phẩm</h2>
          <p class="muted">
            PNG/JPEG · tối đa 2 MB. File lưu trên ổ đĩa; metadata lưu trong bảng files.
          </p>
          ${canEdit()
            ? /* HTML */ `<form id="upload-form" class="stack">
                <label
                  >Sản phẩm<select name="product_id">
                    ${state.allProducts
                      .map((p) => `<option value="${p.id}">${e(p.sku + " · " + p.name)}</option>`)
                      .join("")}
                  </select></label
                ><label
                  >Chọn ảnh<input
                    name="file"
                    type="file"
                    accept="image/png,image/jpeg"
                    required /></label
                ><button class="primary">Tải ảnh lên</button>
              </form>`
            : '<span class="badge">Viewer chỉ xem và tải xuống.</span>'}
        </section>
        <section class="panel">
          <h2>Trao đổi dữ liệu Excel</h2>
          <p class="muted">
            File .xlsx thật, tối đa 500 dòng / 2 MB. Import chỉ tạo mới; có lỗi thì hủy toàn bộ.
          </p>
          <div class="row">
            <a href="/api/products/template" download>Tải mẫu Excel</a
            ><a href="/api/products/export" download>Xuất sản phẩm đang hoạt động</a>
          </div>
          ${canEdit()
            ? '<form id="import-form" class="stack"><label>File Excel<input name="file" type="file" accept=".xlsx" required></label><button>Kiểm tra & nhập Excel</button></form>'
            : ""}
          <div id="import-result"></div>
        </section>
      </div>
      <section class="panel">
        <div class="panel-header">
          <h2>Tệp đã tải lên</h2>
          <span class="badge">${state.files.length} tệp</span>
        </div>
        <div class="file-grid">
          ${state.files
            .map(
              (f) =>
                /* HTML */ `<article class="file-card">
                  <img src="/api/files/${f.id}" alt="${e(f.product_name)}" />
                  <div class="body">
                    <strong>${e(f.original_name)}</strong>
                    <p>${e(f.product_name)}</p>
                    <p class="muted">${Math.ceil(f.size / 1024)} KB · ${date(f.created_at)}</p>
                    <div class="row">
                      <a href="/api/files/${f.id}?download=1" download>Tải xuống</a>${canEdit()
                        ? `<button class="small danger" data-action="delete-file" data-id="${f.id}">Xóa ảnh</button>`
                        : ""}
                    </div>
                  </div>
                </article>`,
            )
            .join("")}
        </div>
        ${!state.files.length
          ? '<div class="empty">Chưa có ảnh. Tải một ảnh sản phẩm để bắt đầu.</div>'
          : ""}
      </section>` +
    tracePanel();
}

export async function fileData(file) {
  if (!file) throw new Error("Vui lòng chọn file.");
  if (file.size > 2 * 1024 * 1024) throw new Error("File tối đa 2 MB.");
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve({ name: file.name, content_base64: reader.result.split(",")[1] });
    reader.onerror = () => reject(new Error("Không đọc được file."));
    reader.readAsDataURL(file);
  });
}
