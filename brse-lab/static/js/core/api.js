import { $, e } from "./dom.js";
import { state } from "./state.js";

export function sanitize(data) {
  if (!data || typeof data !== "object") return data;
  return Object.fromEntries(
    Object.entries(data).map(([k, v]) => [k, /password|code|base64|token/.test(k) ? "[đã ẩn]" : v]),
  );
}

export async function api(path, method = "GET", data) {
  const start = performance.now();
  let response, body;
  try {
    response = await fetch(path, {
      method,
      headers: data ? { "Content-Type": "application/json" } : {},
      body: data ? JSON.stringify(data) : undefined,
    });
    body = await response.json();
  } catch (err) {
    throw new Error(
      "Không kết nối được máy chủ hoặc phản hồi không phải JSON. Kiểm tra terminal và tab Network.",
    );
  }
  state.trace.unshift({
    method,
    path,
    status: response.status,
    ms: Math.round(performance.now() - start),
    request: sanitize(data),
    response: sanitize(body),
    id: response.headers.get("X-Request-ID"),
  });
  state.trace = state.trace.slice(0, 8);
  renderTrace();
  if (!response.ok) {
    const err = new Error(body.error || "Yêu cầu thất bại.");
    err.status = response.status;
    err.details = body.details;
    throw err;
  }
  return body;
}

export function traceHTML() {
  return (
    state.trace
      .map(
        (t) =>
          /* HTML */ `<div class="trace-line">
            <span class="badge ${t.status >= 400 ? "red" : "green"}">${t.status}</span> ${e(
              t.method,
            )}
            ${e(t.path)} · ${t.ms} ms · ID ${e(t.id)}
            <details>
              <summary>Request / Response</summary>
              <pre>${e(JSON.stringify({ request: t.request, response: t.response }, null, 2))}</pre>
            </details>
          </div>`,
      )
      .join("") || '<p class="muted">Thao tác trên giao diện để xem API thật tại đây.</p>'
  );
}

export function renderTrace() {
  if ($("#trace-body")) $("#trace-body").innerHTML = traceHTML();
}

export function tracePanel() {
  return (
    '<details class="api-trace"><summary>API Inspector · Request / Response gần nhất</summary><div id="trace-body" class="trace-body">' +
    traceHTML() +
    "</div></details>"
  );
}
