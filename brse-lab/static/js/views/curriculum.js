import { TRAINING_PLAN } from "../../curriculum.js";
import { $, e, readLocal } from "../core/dom.js";
import { heading } from "./layout.js";

export const days = TRAINING_PLAN.days.map((d) => [d.title, d.exercise]);

export function renderCurriculum() {
  const checks = readLocal("brse-checks-v2", []);
  $("#main").innerHTML =
    heading(
      "Lộ trình 25 ngày",
      "Theo kế hoạch mới: MariaDB, đọc code và trao đổi kỹ thuật BrSE.",
      `<button data-action="export-progress">Xuất tiến độ</button>`,
    ) +
    /* HTML */ `<div class="panel">
        <div class="row spread">
          <strong>${checks.length} / 25 ngày tự đánh dấu</strong
          ><a href="/handbook.html" target="_blank" rel="noopener">Sổ tay kế hoạch mới</a>
        </div>
        <p class="muted">
          Nguồn: ${e(TRAINING_PLAN.source)}. Tiến độ bản cũ được giữ riêng; không tự chuyển các ngày
          đã học sang nội dung mới.
        </p>
        <div class="progress-track"><div id="progress-bar"></div></div>
      </div>
      ${TRAINING_PLAN.weeks
        .map(
          (week, index) =>
            /* HTML */ `<section class="panel">
              <h2>Tuần ${index + 1} · ${e(week)}</h2>
              <div class="checklist">
                ${TRAINING_PLAN.days
                  .slice(index * 5, index * 5 + 5)
                  .map(
                    (d) =>
                      /* HTML */ `<div class="curriculum-day">
                        <label
                          ><input
                            type="checkbox"
                            data-day="${d.day}"
                            ${checks.includes(d.day) ? "checked" : ""}
                          /><span
                            ><strong>Ngày ${d.day} · ${e(d.title)}</strong><br /><span class="muted"
                              >${e(d.exercise)}</span
                            ></span
                          ></label
                        >
                        <details>
                          <summary>Nội dung học & đầu ra gợi ý</summary>
                          <p>${e(d.content)}</p>
                          <p><strong>Đầu ra của bài demo:</strong> ${e(d.output)}</p>
                        </details>
                      </div>`,
                  )
                  .join("")}
              </div>
            </section>`,
        )
        .join("")}`;
  $("#progress-bar").style.width = (checks.length / 25) * 100 + "%";
}
