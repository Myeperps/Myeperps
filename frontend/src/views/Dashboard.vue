<template>
  <div class="dashboard">
    <div class="page-header">
      <div>
        <h1>Portfolio Dashboard</h1>
        <p class="sub">Multi-venue perpetual infrastructure on Solana</p>
      </div>
      <button class="btn" @click="load" :disabled="loading">{{ loading ? "Loading..." : "Refresh" }}</button>
    </div>

    <div class="stats-row">
      <div class="stat-card"><div class="sl">Notional</div><div class="sv accent">${{ fmt(summary.total_notional_usd) }}</div></div>
      <div class="stat-card"><div class="sl">Unrealized PnL</div><div class="sv" :class="pnlClass(summary.total_unrealized_pnl_usd)">${{ fmt(summary.total_unrealized_pnl_usd) }}</div></div>
      <div class="stat-card"><div class="sl">Net Delta</div><div class="sv">${{ fmt(summary.net_delta_usd) }}</div></div>
      <div class="stat-card"><div class="sl">Liq Warnings</div><div class="sv" :class="summary.liquidation_warnings > 0 ? 'short' : 'accent'">{{ summary.liquidation_warnings }}</div></div>
    </div>

    <div class="grid-2">
      <div class="panel">
        <div class="panel-hdr"><h2>Market Analyst</h2><span class="badge">LLM</span></div>
        <p class="pdesc">AI-powered regime commentary for any market.</p>
        <select v-model="analyzeSymbol" class="inp">
          <option v-for="s in markets" :key="s" :value="s">{{ s }}</option>
        </select>
        <button class="btn btn-accent" @click="runAnalyze" :disabled="analyzing">
          {{ analyzing ? "Analyzing..." : "Analyze Market" }}
        </button>
        <div v-if="analysis" class="analysis">
          <div class="a-row"><span class="al">Regime</span><span class="av accent">{{ analysis.regime }}</span></div>
          <div class="a-row"><span class="al">Conviction</span><span class="av">{{ (analysis.conviction * 100).toFixed(0) }}%</span></div>
          <div class="a-thesis">{{ analysis.thesis }}</div>
          <div class="a-meta">💰 {{ analysis.funding_view }}</div>
          <div class="a-meta warn">⚠ {{ analysis.key_risk }}</div>
        </div>
      </div>

      <div class="panel">
        <div class="panel-hdr"><h2>Liquidation Warnings</h2></div>
        <div v-if="warnings.length === 0" class="empty">No positions at risk. ✓</div>
        <div v-for="w in warnings" :key="w.position_id" class="warn-row">
          <span class="ws">{{ w.symbol }}</span>
          <span class="wd short">{{ w.liq_distance_pct }}% to liq</span>
          <span class="wm muted">{{ w.message }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { getPortfolioSummary, getRisk, analyzeMarket } from "@/api/index.js";

const loading = ref(false), analyzing = ref(false);
const analysis = ref(null), warnings = ref([]);
const analyzeSymbol = ref("SOL-PERP");
const markets = ["SOL-PERP", "BTC-PERP", "ETH-PERP", "WIF-PERP", "BONK-PERP", "JUP-PERP", "JTO-PERP"];
const summary = reactive({ total_notional_usd: 0, total_unrealized_pnl_usd: 0, net_delta_usd: 0, liquidation_warnings: 0 });

const fmt = (v) => (v ?? 0).toLocaleString("en", { maximumFractionDigits: 2 });
const pnlClass = (v) => (v >= 0 ? "accent" : "short");

async function load() {
  loading.value = true;
  try {
    const [sumRes, riskRes] = await Promise.all([getPortfolioSummary(), getRisk()]);
    Object.assign(summary, sumRes.data);
    warnings.value = riskRes.data.liquidation_warnings || [];
  } catch {} finally { loading.value = false; }
}

async function runAnalyze() {
  analyzing.value = true; analysis.value = null;
  try { analysis.value = (await analyzeMarket({ symbol: analyzeSymbol.value })).data; }
  catch (e) { analysis.value = { regime: "error", thesis: e.message, funding_view: "", key_risk: "", conviction: 0 }; }
  finally { analyzing.value = false; }
}

onMounted(load);
</script>

<style scoped>
.dashboard { display: flex; flex-direction: column; gap: 24px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; }
.page-header h1 { font-size: 18px; color: var(--accent); }
.sub { font-size: 11px; color: var(--muted); margin-top: 2px; }
.stats-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
.stat-card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 16px; }
.sl { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px; }
.sv { font-size: 22px; font-weight: 700; margin-top: 4px; }
.accent { color: var(--accent); }
.short { color: var(--short); }
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.panel { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 20px; display: flex; flex-direction: column; gap: 12px; }
.panel-hdr { display: flex; align-items: center; gap: 10px; }
.panel-hdr h2 { font-size: 14px; }
.badge { font-size: 10px; padding: 2px 8px; border-radius: 4px; background: rgba(129,140,248,0.2); color: var(--accent2); }
.pdesc { font-size: 11px; color: var(--muted); }
.inp { background: var(--bg); border: 1px solid var(--border); color: var(--text); font-family: var(--font); font-size: 12px; padding: 7px 12px; border-radius: 6px; }
.btn { background: var(--surface); border: 1px solid var(--border); color: var(--muted); padding: 7px 16px; border-radius: 6px; cursor: pointer; font-family: var(--font); font-size: 12px; }
.btn:hover { border-color: var(--accent); color: var(--accent); }
.btn:disabled { opacity: 0.4; cursor: not-allowed; }
.btn-accent { background: var(--accent); border-color: var(--accent); color: #000; font-weight: 700; }
.analysis { background: var(--bg); border: 1px solid var(--border); border-radius: 6px; padding: 12px; display: flex; flex-direction: column; gap: 6px; }
.a-row { display: flex; gap: 12px; font-size: 12px; }
.al { color: var(--muted); min-width: 80px; }
.a-thesis { font-size: 12px; line-height: 1.6; border-top: 1px solid var(--border); padding-top: 6px; }
.a-meta { font-size: 11px; color: var(--muted); }
.a-meta.warn { color: var(--warn); }
.empty { color: var(--muted); text-align: center; padding: 30px 0; font-size: 12px; }
.warn-row { display: flex; gap: 10px; align-items: center; font-size: 11px; padding: 6px 0; border-bottom: 1px solid var(--border); }
.ws { font-weight: 700; min-width: 80px; }
.wd { min-width: 90px; }
.wm { flex: 1; }
.muted { color: var(--muted); }
</style>
