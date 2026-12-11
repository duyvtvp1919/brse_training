import { handleChange } from "./changes.js";
import { handleClick } from "./actions.js";
import { handleSubmit } from "./forms.js";
import { handleWorkshopChange, handleWorkshopClick, handleWorkshopSubmit } from "./workshop.js";

export function registerEvents() {
  document.addEventListener("submit", (event) => {
    if (event.target.id === "practice-form") return handleWorkshopSubmit(event);
    return handleSubmit(event);
  });
  document.addEventListener("click", (event) => {
    const button = event.target.closest("[data-action]");
    if (!button || button.disabled) return;
    const workshopActions = [
      "practice-new",
      "practice-edit",
      "practice-delete",
      "practice-export",
      "db-connection",
      "read-source",
      "user-lock",
    ];
    return workshopActions.includes(button.dataset.action)
      ? handleWorkshopClick(event)
      : handleClick(event);
  });
  document.addEventListener("change", (event) => {
    if (event.target.id === "practice-filter") return handleWorkshopChange(event);
    return handleChange(event);
  });
}
