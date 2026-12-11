import { TRAINING_PLAN } from "../../curriculum.js";
import { api } from "../core/api.js";
import { $, e, errorBox, toast } from "../core/dom.js";
import { state } from "../core/state.js";
import { renderView } from "../router.js";
import { practiceModal, renderPracticeList, renderWorkshop } from "../views/workshop.js";

export async function handleWorkshopSubmit(event) {
  if (event.target.id !== "practice-form") return;
  event.preventDefault();
  const form = event.target;
  const button = event.submitter;
  if (button) button.disabled = true;
  try {
    const values = Object.fromEntries(new FormData(form));
    const title = values.title;
    delete values.title;
    const editing = state.practiceEditing;
    const d = { kind: form.dataset.kind, title, payload: values };
    if (editing) d.version = editing.version;
    const r = await api(
      "/api/practice" + (editing ? "/" + editing.id : ""),
      editing ? "PUT" : "POST",
      d,
    );
    $("#modal").close();
    toast(r.message);
    await renderWorkshop();
  } catch (err) {
    $("#modal-error").innerHTML = errorBox(err);
  } finally {
    if (button) button.disabled = false;
  }
}

export function handleWorkshopChange(event) {
  if (event.target.id === "practice-filter") renderPracticeList();
}

export async function handleWorkshopClick(event) {
  const b = event.target.closest("[data-action]");
  if (!b || b.disabled) return;
  try {
    if (b.dataset.action === "practice-new") practiceModal(b.dataset.kind);
    if (b.dataset.action === "practice-edit") {
      const r = state.entries.find((r) => r.id === Number(b.dataset.id));
      practiceModal(r.kind, r);
    }
    if (b.dataset.action === "practice-delete" && confirm("Xóa bài thực hành này?")) {
      await api("/api/practice/" + b.dataset.id, "DELETE");
      await renderWorkshop();
      toast("Đã xóa bài.");
    }
    if (b.dataset.action === "practice-export") {
      const rows = await api("/api/practice");
      const contents = JSON.stringify(
        {
          curriculum: TRAINING_PLAN.revision,
          exported_at: new Date().toISOString(),
          records: rows,
        },
        null,
        2,
      );
      const url = URL.createObjectURL(new Blob([contents], { type: "application/json" }));
      const a = document.createElement("a");
      a.href = url;
      a.download = "brse-practice.json";
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }
    if (b.dataset.action === "db-connection") {
      const c = await api("/api/lab/connection");
      $("#db-connection").innerHTML = "<pre>" + e(JSON.stringify(c, null, 2)) + "</pre>";
    }
    if (b.dataset.action === "read-source") {
      const s = await api("/api/lab/source?part=" + b.dataset.part);
      $("#source-code").innerHTML = /* HTML */ `<p>
          <code>${e(s.file)}</code> · từ dòng ${s.start_line} · mã nguồn thực tế
        </p>
        <pre>
${e(
            s.code
              .split("\n")
              .map((line, i) => String(s.start_line + i).padStart(3, " ") + "  " + line)
              .join("\n"),
          )}</pre
        >`;
    }
    if (b.dataset.action === "user-lock") {
      await api("/api/users/" + b.dataset.id + "/lock", "PUT", {
        locked: b.dataset.locked === "true",
      });
      toast("Đã cập nhật trạng thái tài khoản.");
      await renderView();
    }
  } catch (err) {
    toast(err.message, true);
  }
}
