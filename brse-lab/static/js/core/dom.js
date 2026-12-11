import { state } from "./state.js";

export const $ = (s) => document.querySelector(s);

export const escapeHTML = (v) =>
  String(v ?? "").replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
  );

export const e = escapeHTML;

export const money = (v) => new Intl.NumberFormat("vi-VN").format(v) + " ₫";

export const date = (v) => new Date(v).toLocaleString("vi-VN");

export let toastTimer;

export function toast(message, error = false) {
  const el = $("#toast");
  el.textContent = message;
  el.className = error ? "error" : "";
  el.style.display = "block";
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (el.style.display = "none"), 5000);
}

export const categoryOptions = (selected = "") =>
  state.categories
    .map(
      (c) =>
        /* HTML */ `<option value="${c.id}" ${String(c.id) === String(selected) ? "selected" : ""}>
          ${e(c.name)}
        </option>`,
    )
    .join("");

export function readLocal(key, fallback) {
  try {
    return JSON.parse(localStorage.getItem(key)) ?? fallback;
  } catch {
    return fallback;
  }
}

export function writeLocal(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    toast("Trình duyệt không lưu được dữ liệu thực hành.", true);
  }
}

export function showModal(title, html) {
  $("#modal").innerHTML = /* HTML */ `<div class="dialog-head">
      <h2>${title}</h2>
      <button class="small" data-action="close-modal" aria-label="Đóng">Đóng</button>
    </div>
    ${html}
    <div id="modal-error"></div>`;
  $("#modal").showModal();
}

export function errorBox(err) {
  return /* HTML */ `<div class="notice error">
    ${e(err.message)}${err.details
      ? "<pre>" + e(JSON.stringify(err.details, null, 2)) + "</pre>"
      : ""}
  </div>`;
}
