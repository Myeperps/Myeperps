import { createRouter, createWebHistory } from "vue-router";
import Dashboard from "@/views/Dashboard.vue";
import Positions from "@/views/Positions.vue";
import Markets from "@/views/Markets.vue";
import Funding from "@/views/Funding.vue";

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", name: "Dashboard", component: Dashboard },
    { path: "/positions", name: "Positions", component: Positions },
    { path: "/markets", name: "Markets", component: Markets },
    { path: "/funding", name: "Funding", component: Funding },
  ],
});
