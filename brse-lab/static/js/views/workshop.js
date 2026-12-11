import { api, tracePanel } from "../core/api.js";
import { $, date, e, showModal } from "../core/dom.js";
import { state } from "../core/state.js";
import { heading } from "./layout.js";

export const practiceTypes = {
  issue: "Issue Report",
  clarification: "Requirement Clarification",
  handover: "Developer Handover",
  testcase: "Test Case & Regression",
};

export const practiceFields = {
  issue: [
    ["steps", "Bước tái hiện", true],
    ["expected", "Expected Result", true],
    ["actual", "Actual Result", true],
    ["environment", "Môi trường / URL / vai trò", true],
    ["evidence", "Bằng chứng / Request ID"],
    ["impact", "Phạm vi ảnh hưởng", true],
    ["hypothesis", "Nguyên nhân nghi ngờ (chưa xác nhận)"],
    ["dev_question", "Thông tin cần Dev xác nhận", true],
    ["regression", "Phạm vi regression"],
  ],
  clarification: [
    ["requirement", "Yêu cầu ban đầu", true],
    ["scope", "Mục tiêu / phạm vi"],
    ["assumptions", "Giả định cần xác nhận"],
    ["question", "Câu hỏi làm rõ", true],
    ["answer", "Câu trả lời / người xác nhận"],
    ["decision", "Quyết định sau làm rõ"],
  ],
  handover: [
    ["requirement", "Yêu cầu đã làm rõ", true],
    ["scope", "Phạm vi / ngoài phạm vi"],
    ["rules", "Quy tắc nghiệp vụ", true],
    ["exceptions", "Ngoại lệ / quyền / dữ liệu"],
    ["acceptance", "Tiêu chí xác nhận", true],
    ["references", "Mã Q&A / issue / test case liên quan"],
    ["regression", "Phạm vi kiểm tra lại"],
  ],
  testcase: [
    ["preconditions", "Điều kiện tiền đề / test data", true],
    ["steps", "Bước thực hiện", true],
    ["expected", "Expected Result (UI / API / DB)", true],
    ["actual", "Actual Result / Pass–Fail"],
    ["regression", "Phạm vi regression và lý do", true],
    ["references", "Yêu cầu / handover liên quan"],
    ["evidence", "Bằng chứng"],
  ],
};

export const practiceStatuses = {
  draft: "Nháp",
  open: "Mở",
  in_progress: "Đang xử lý",
  waiting: "Đang chờ",
  resolved: "Đã xử lý",
  closed: "Đóng",
};

export async function renderWorkshop() {
  state.entries = await api("/api/practice");
  $("#main").innerHTML =
    heading(
      "Xưởng thực hành BrSE",
      "Làm rõ yêu cầu, bàn giao Dev/QA và theo dõi xử lý — tuần 5.",
      `<button data-action="practice-export">Xuất bài thực hành</button>`,
    ) +
    /* HTML */ `<section class="panel hero">
      <div>
        <span class="eyebrow">TÌNH HUỐNG GIẢ ĐỊNH · NGÀY 25</span>
        <h2>“Tôi muốn xem sản phẩm sắp hết hàng.”</h2>
        <p>
          Ngưỡng bao nhiêu? Có gồm tồn bằng 0 và sản phẩm xóa mềm? Ai được xem? Lọc trước hay sau
          phân trang? Đây là yêu cầu để học viên làm rõ, chưa phải tính năng đã được triển khai.
        </p>
        <div class="row">
          ${Object.entries(practiceTypes)
            .map(
              ([k, v]) =>
                /* HTML */ `<button
                  ${k === "clarification" ? 'class="primary"' : ""}
                  data-action="practice-new"
                  data-kind="${k}"
                >
                  ${v}
                </button>`,
            )
            .join("")}
        </div>
      </div>
    </section>` +
    /* HTML */ `<div class="notice">
        Bài được lưu vào database theo tài khoản. Học viên thấy bài của mình; admin xem được tất cả.
        Trạng thái “Đã xử lý” là ghi nhận thực hành, không tự động xác nhận yêu cầu đã được Dev hoàn
        thành.
      </div>
      <section class="panel">
        <div class="panel-header">
          <h2>Hồ sơ thực hành</h2>
          <span class="badge">${state.entries.length} bài</span>
        </div>
        <div class="toolbar">
          <select id="practice-filter" aria-label="Lọc loại bài">
            <option value="">Tất cả loại bài</option>
            ${Object.entries(practiceTypes)
              .map(([k, v]) => `<option value="${k}">${v}</option>`)
              .join("")}
          </select>
        </div>
        <div id="practice-list"></div>
      </section>` +
    tracePanel();
  renderPracticeList();
}

export function renderPracticeList() {
  const filter = $("#practice-filter")?.value;
  const entries = state.entries.filter((x) => !filter || x.kind === filter);
  $("#practice-list").innerHTML = entries.length
    ? /* HTML */ `<div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Bài thực hành</th>
              <th>Trạng thái / phụ trách</th>
              <th>Đang chờ / bước tiếp theo</th>
              <th>Thao tác</th>
            </tr>
          </thead>
          <tbody>
            ${entries
              .map(
                (r) =>
                  /* HTML */ `<tr>
                    <td>
                      <strong>#${r.id} · ${e(r.title)}</strong>
                      <div class="meta">
                        ${practiceTypes[r.kind]} · v${r.version} · ${date(r.updated_at)}
                      </div>
                      ${r.kind === "issue"
                        ? `<span class="badge amber">${e(r.payload.severity)} / ${e(r.payload.priority)}</span>`
                        : ""}
                    </td>
                    <td>
                      <span class="badge">${practiceStatuses[r.payload.status]}</span>
                      <p>${e(r.payload.owner || "Chưa gán")}</p>
                    </td>
                    <td>
                      ${e(r.payload.waiting || "—")}<br /><span class="muted"
                        >${e(r.payload.next_step || "Chưa ghi bước tiếp theo")}</span
                      >
                    </td>
                    <td class="actions">
                      <button class="small" data-action="practice-edit" data-id="${r.id}">
                        Xem / sửa
                      </button>
                      <button class="small danger" data-action="practice-delete" data-id="${r.id}">
                        Xóa
                      </button>
                    </td>
                  </tr>`,
              )
              .join("")}
          </tbody>
        </table>
      </div>`
    : '<div class="empty">Chưa có bài. Chọn một loại ở trên để bắt đầu.</div>';
}

export function practiceModal(kind, entry) {
  state.practiceEditing = entry || null;
  const p = entry?.payload || {};
  const severity =
    kind === "issue"
      ? /* HTML */ `<div class="grid2">
            <label
              >Severity — mức độ nghiêm trọng<select name="severity">
                ${["critical", "major", "minor", "cosmetic"]
                  .map((v) => `<option ${p.severity === v ? "selected" : ""}>${v}</option>`)
                  .join("")}
              </select></label
            ><label
              >Priority — ưu tiên xử lý<select name="priority">
                ${["P1", "P2", "P3", "P4"]
                  .map((v) => `<option ${p.priority === v ? "selected" : ""}>${v}</option>`)
                  .join("")}
              </select></label
            >
          </div>
          <div class="notice">
            Severity mô tả mức độ ảnh hưởng; Priority là thứ tự cần xử lý theo bối cảnh. Nguyên nhân
            nghi ngờ cần được Dev xác nhận.
          </div>`
      : "";
  showModal(
    practiceTypes[kind],
    /* HTML */ `<form id="practice-form" data-kind="${kind}">
      <label
        >Tiêu đề<input
          name="title"
          maxlength="160"
          minlength="3"
          required
          value="${e(entry?.title || "")}" /></label
      >${severity}${practiceFields[kind]
        .map(
          ([key, label, required]) =>
            /* HTML */ `<label
              >${label}${required ? " *" : ""}<textarea
                name="${key}"
                maxlength="6000"
                ${required ? "required" : ""}
              >
${e(p[key] || "")}</textarea
              >
            </label>`,
        )
        .join("")}
      <div class="grid2">
        <label
          >Trạng thái<select name="status">
            ${Object.entries(practiceStatuses)
              .map(
                ([k, v]) =>
                  `<option value="${k}" ${p.status === k ? "selected" : ""}>${v}</option>`,
              )
              .join("")}
          </select></label
        ><label
          >Người phụ trách<input name="owner" maxlength="200" value="${e(p.owner || "")}"
        /></label>
      </div>
      <label
        >Vấn đề đang chờ<input
          name="waiting"
          maxlength="500"
          value="${e(p.waiting || "")}" /></label
      ><label
        >Bước tiếp theo<input name="next_step" maxlength="500" value="${e(p.next_step || "")}"
      /></label>
      <div class="row form-actions">
        <button type="button" data-action="close-modal">Hủy</button
        ><button class="primary">Lưu bài thực hành</button>
      </div>
    </form>`,
  );
}
