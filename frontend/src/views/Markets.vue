<template>
  <div class="markets-view">
    <div class="page-header">
      <h1>Markets</h1>
      <button class="btn" @click="load" :disabled="loading">Refresh</button>
    </div>
    <div v-if="markets.length === 0" class="empty">Loading markets...</div>
    <table class="table" v-if="markets.length > 0">
      <thead>
        <tr>
          <th>Symbol</th><th>Price</th><th>24h</th>
          <th>Funding 8h</th><th>Funding Ann</th><th>OI Imb</th><th>Basis</th><th>Venue</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="m in markets" :key="m.symbol">
          <td class="sym">{{ m.symbol }}</td>
          <td>${{ fmt(m.price) }}</td>
          <td :class="m.price_change_24h_pct >= 0 ? 'long' : 'short'">{{ pct(m.price_change_24h_pct) }}</td>
          <td :class="m.funding_rate_8h >= 0 ? 'long' : 'short'">{{ (m.funding_rate_8h * 100).toFixed(4) }}%</td>
          <td :class="m.funding_rate_ann >= 0 ? 'long' : 'short'">{{ m.funding_rate_ann.toFixed(1) }}%</td>
          <td :class="m.oi_imbalance >= 0 ? 'long' : 'short'">{{ (m.oi_imbalance * 100).toFixed(1) }}%</td>
          <td>{{ m.basis_pct.toFixed(4) }}%</td>
          <td class="venue">{{ m.best_venue }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { getMarkets } from "@/api/index.js";

const markets = ref([]), loading = ref(false);
const fmt = (v) => (v ?? 0).toLocaleString("en", { maximumFractionDigits: v >= 1000 ? 0 : 4 });
const pct = (v) => `${v >= 0 ? "+" : ""}${(v ?? 0).toFixed(2)}%`;

async function load() {
  loading.value = true;
  try { markets.value = (await getMarkets()).data.markets; } catch {}
  finally { loading.value = false; }
}
onMounted(load);
</script>

<style scoped>
.markets-view { display: flex; flex-direction: column; gap: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; }
.page-header h1 { font-size: 18px; color: var(--accent); }
.btn { background: var(--surface); border: 1px solid var(--border); color: var(--muted); padding: 6px 14px; border-radius: 6px; cursor: pointer; font-family: var(--font); font-size: 12px; }
.empty { color: var(--muted); text-align: center; padding: 60px 0; }
.table { width: 100%; border-collapse: collapse; font-size: 12px; }
.table th { text-align: left; color: var(--muted); font-size: 10px; text-transform: uppercase; letter-spacing: 0.5px; padding: 8px 12px; border-bottom: 1px solid var(--border); }
.table td { padding: 8px 12px; border-bottom: 1px solid var(--border); }
.sym { font-weight: 700; color: var(--text); }
.venue { color: var(--accent2); }
.long { color: var(--long); }
.short { color: var(--short); }
</style>
