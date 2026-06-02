<template>
  <div class="funding-view">
    <div class="page-header">
      <h1>Funding Opportunities</h1>
      <button class="btn" @click="load" :disabled="loading">Scan</button>
    </div>
    <p class="sub">Markets with funding rates above capture threshold. Capture carry by taking the opposite side.</p>
    <div v-if="opps.length === 0 && !loading" class="empty">No funding opportunities above threshold right now.</div>
    <div class="opps-list">
      <div v-for="o in opps" :key="o.symbol" class="opp-card" :class="o.confidence">
        <div class="oh">
          <span class="osym">{{ o.symbol }}</span>
          <span class="oside" :class="o.capture_side.toLowerCase()">capture: {{ o.capture_side }}</span>
          <span class="oconf" :class="o.confidence">{{ o.confidence }}</span>
        </div>
        <div class="ostats">
          <div class="os"><span class="ol">Rate 8h</span><span class="ov" :class="o.rate_8h >= 0 ? 'long' : 'short'">{{ o.rate_8h_pct }}%</span></div>
          <div class="os"><span class="ol">Annualized</span><span class="ov accent">{{ o.rate_ann.toFixed(1) }}%</span></div>
          <div class="os"><span class="ol">Est Daily Yield</span><span class="ov accent">{{ o.estimated_daily_yield.toFixed(4) }}%</span></div>
          <div class="os"><span class="ol">Direction</span><span class="ov muted">{{ o.direction }}</span></div>
          <div class="os"><span class="ol">Venue</span><span class="ov">{{ o.venue }}</span></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { scanFunding } from "@/api/index.js";

const opps = ref([]), loading = ref(false);

async function load() {
  loading.value = true;
  try { opps.value = (await scanFunding()).data.opportunities; } catch {}
  finally { loading.value = false; }
}
onMounted(load);
</script>

<style scoped>
.funding-view { display: flex; flex-direction: column; gap: 16px; }
.page-header { display: flex; justify-content: space-between; align-items: center; }
.page-header h1 { font-size: 18px; color: var(--accent); }
.sub { font-size: 11px; color: var(--muted); }
.btn { background: var(--surface); border: 1px solid var(--border); color: var(--muted); padding: 6px 14px; border-radius: 6px; cursor: pointer; font-family: var(--font); font-size: 12px; }
.empty { color: var(--muted); text-align: center; padding: 60px 0; }
.opps-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 12px; }
.opp-card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 16px; display: flex; flex-direction: column; gap: 10px; }
.opp-card.high { border-left: 3px solid var(--accent); }
.opp-card.medium { border-left: 3px solid var(--warn); }
.opp-card.low { border-left: 3px solid var(--muted); }
.oh { display: flex; gap: 10px; align-items: center; }
.osym { font-weight: 700; font-size: 14px; }
.oside { font-size: 10px; padding: 1px 6px; border-radius: 3px; }
.oside.long { background: rgba(45,212,191,0.1); color: var(--long); }
.oside.short { background: rgba(251,113,133,0.1); color: var(--short); }
.oconf { font-size: 10px; margin-left: auto; padding: 1px 6px; border-radius: 3px; text-transform: uppercase; }
.oconf.high { background: rgba(45,212,191,0.1); color: var(--accent); }
.oconf.medium { background: rgba(251,191,36,0.1); color: var(--warn); }
.oconf.low { background: var(--border); color: var(--muted); }
.ostats { display: flex; gap: 16px; flex-wrap: wrap; }
.os { display: flex; flex-direction: column; gap: 2px; }
.ol { font-size: 10px; color: var(--muted); text-transform: uppercase; }
.ov { font-size: 12px; }
.accent { color: var(--accent); }
.long { color: var(--long); }
.short { color: var(--short); }
.muted { color: var(--muted); }
</style>
