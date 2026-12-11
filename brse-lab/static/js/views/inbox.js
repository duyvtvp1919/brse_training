import { date, e } from "../core/dom.js";

export function inboxHTML(list) {
  return list.length
    ? list
        .map(
          (n) =>
            /* HTML */ `<article class="inbox-item">
              <div class="row spread">
                <strong>${e(n.subject)}</strong
                ><span class="badge">${e(n.channel)} · mô phỏng</span>
              </div>
              <p>${e(n.body)}</p>
              <span class="muted">${date(n.created_at)}</span>
            </article>`,
        )
        .join("")
    : '<p class="empty">Hộp thư chưa có thông báo.</p>';
}
