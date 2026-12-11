import { api } from "./core/api.js";
import { state } from "./core/state.js";
import { registerEvents } from "./events/index.js";
import { renderView } from "./router.js";
import { authPage } from "./views/auth.js";

registerEvents();

(async () => {
  try {
    state.config = await api("/api/config");
    state.user = await api("/api/auth/me");
    state.categories = await api("/api/categories");
    await renderView();
  } catch {
    authPage();
  }
})();
