import { $, readLocal, writeLocal } from "../core/dom.js";
import { renderCurriculum } from "../views/curriculum.js";
import { sqlExamples } from "../views/lab.js";

export function handleChange(event) {
  if (event.target.id === "sql-example")
    $("#sql-input").value = sqlExamples[Number(event.target.value)][1];
  if (event.target.dataset.day) {
    let checked = readLocal("brse-checks-v2", []).filter(
      (x) => x !== Number(event.target.dataset.day),
    );
    if (event.target.checked) checked.push(Number(event.target.dataset.day));
    writeLocal("brse-checks-v2", checked);
    renderCurriculum();
  }
}
