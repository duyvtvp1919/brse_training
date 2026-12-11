export const state = {
  user: null,
  view: "home",
  authTab: "login",
  categories: [],
  products: [],
  allProducts: [],
  orders: [],
  files: [],
  trace: [],
  page: 1,
  total: 0,
  filters: {
    search: "",
    category: "",
    stock: "",
    sort: "newest",
    deleted: "0",
  },
  cart: [],
  config: { environment: "dev" },
  busy: false,
};

export const canEdit = () => state.user && ["admin", "editor"].includes(state.user.role);
