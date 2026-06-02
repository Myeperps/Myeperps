import axios from "axios";
const api = axios.create({ baseURL: "/api", timeout: 60000, headers: { "Content-Type": "application/json" } });
export default api;

export const getMarkets = () => api.get("/market/");
export const getMarket = (symbol) => api.get(`/market/${symbol}`);
export const routeOrder = (data) => api.post("/market/route", data);
export const analyzeMarket = (data) => api.post("/market/analyze", data);

export const openPosition = (data) => api.post("/position/open", data);
export const closePosition = (id, exitPrice = null) =>
  api.post(`/position/${id}/close`, exitPrice ? { exit_price: exitPrice } : {});
export const listPositions = (status = "open") => api.get("/position/", { params: { status } });

export const scanFunding = (symbol = null) =>
  api.get("/funding/scan", { params: symbol ? { symbol } : {} });
export const bestFunding = () => api.get("/funding/best");

export const getRisk = () => api.get("/portfolio/risk");
export const getPortfolioSummary = () => api.get("/portfolio/summary");
