<template>
  <div class="positions-view">
    <div class="page-header">
      <h1>Positions</h1>
      <button class="btn btn-accent" @click="show = !show">+ Open Position</button>
    </div>

    <div v-if="show" class="form-panel">
      <select v-model="form.symbol" class="inp">
        <option v-for="s in markets" :key="s" :value="s">{{ s }}</option>
      </select>
      <select v-model="form.side" class="inp">
        <option value="LONG">LONG</option>
        <option value="SHORT">SHORT</option>
      </select>
      <input v-model="form.size_usd" class="inp" placeholder="Size USD" />
      <input v-model="form.leverage" class="inp" placeholder="Leverage" />
      <select v-model="form.venue" class="inp">
        <option value="drift">Drift</option>
        <option value="zeta">Zeta</option>
        <option value="mango">Mango</option>
      </select>
      <button class="btn btn-accent" @click="open" :disabled="opening">{{ opening ? "Opening..." : "Open" }}</button>
      <span v-if="err" class="err">{{ err }}</span>
    </div>

    <div class="tabs">
      <button :class="{ active: tab === 'open' }" @click="tab = 'open'; load()">Open</button>
      <button :class="{ active: tab === 'all' }" @click="tab = 'all'; load()">All</button>
    </div>

    <div v-if="positions.length === 0" class="empty">No positions.</div>
    <div class="positions-list">
      <div v-for="p in positions" :key="p.id" class="pos-card" :class="p.side.toLowerCase()">
        <div class="ph">
          <span class="psym">{{ p.symbol }}</span>
          <span class="pside" :class="p.side.toLowerCase()">{{ p.side }}</span>
          <span class="plev">{{ p.leverage }}x</span>
          <span class="pvenue">{{ p.venue }}</span>
          <span class="pstatus" :class="p.status">{{ p.status }}</span>
        </div>
        <div class="pstats">
          <div class="ps"><span class="pl">Size</span><span class="pv">${{ fmt(p.size_usd) }}</span></div>
          <div class="ps"><span class="pl">Entry</span><span class="pv">${{ fmt(p.entry_price) }}</span></div>
          <div class="ps"><span class="pl">Liq</span><span class="pv short">${{ fmt(p.liq_price) }}</span></div>
          <div class="ps" v-if="p.unrealized_pnl_usd !== undefined"><span class="pl">uPnL</span><span class="pv" :class="p.unrealized_pnl_usd >= 0 ? 'long' : 'short'">${{ fmt(p.unrealized_pnl_usd) }}</span></div>
          <div class="ps" v-if="p.liq_distance_pct !== undefined"><span class="pl">Liq Dist</span><span class="pv" :class="p.liq_distance_pct < 15 ? 'short' : ''">{{ p.liq_distance_pct }}%</span></div>
          <div class="ps" v-if="p.realized_pnl_usd !== null && p.realized_pnl_usd !== undefined"><span class="pl">Realized</span><span class="pv" :class="p.realized_pnl_usd >= 0 ? 'long' : 'short'">${{ fmt(p.realized_pnl_usd) }}</span></div>
        </div>
        <button v-if="p.status === 'open'" class="btn-close" @click="close(p.id)">Close</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { listPositions, openPosition, closePosition } from "@/api/index.js";

const positions = ref([]), show = ref(false), opening = ref(false), err = ref(null), tab = ref("open");
const markets = ["SOL-PERP", "BTC-PERP", "ETH-PERP", "WIF-PERP", "BONK-PERP", "JUP-PERP", "JTO-PERP"];
const form = ref({ symbol: "SOL-PERP", side: "LONG", size_usd: "1000", leverage: "5", venue: "drift" });
const fmt = (v) => (v ?? 0).toLocaleString("en", { maximumFractionDigits: 2 });

async function load() {
  try { positions.value = (await listPositions(tab.value)).data.positions; } catch {}
}

async function open() {
  opening.value = true; err.value = null;
  try {
    await openPosition({
      symbol: form.value.symbol, side: form.value.side,
      size_usd: parseFloat(form.value.size_usd), leverage: parseFloat(form.value.leverage),
      venue: form.value.venue,
    });
    show.value = false; await load();
  } catch (e) { err.value = e.response?.data?.error || e.message; }
  finally { opening.value = false; }
}

async function close(id) {
  try { await closePosition(id); await load(); } catch {}
}

onMounted(load);
</script>

<style scoped>
.positions-view { display: flex; flex-direction: column; gap: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; }
.page-header h1 { font-size: 18px; color: var(--accent); }
.form-panel { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 16px; display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
.inp { background: var(--bg); border: 1px solid var(--border); color: var(--text); font-family: var(--font); font-size: 12px; padding: 7px 12px; border-radius: 6px; }
.err { color: var(--short); font-size: 11px; }
.btn { background: var(--surface); border: 1px solid var(--border); color: var(--muted); padding: 7px 16px; border-radius: 6px; cursor: pointer; font-family: var(--font); font-size: 12px; }
.btn-accent { background: var(--accent); border-color: var(--accent); color: #000; font-weight: 700; }
.btn:disabled { opacity: 0.4; cursor: not-allowed; }
.tabs { display: flex; gap: 8px; }
.tabs button { background: transparent; border: 1px solid var(--border); color: var(--muted); padding: 5px 14px; border-radius: 6px; cursor: pointer; font-family: var(--font); font-size: 11px; }
.tabs button.active { border-color: var(--accent); color: var(--accent); }
.empty { color: var(--muted); text-align: center; padding: 60px 0; }
.positions-list { display: flex; flex-direction: column; gap: 10px; }
.pos-card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 14px; display: flex; flex-direction: column; gap: 10px; }
.pos-card.long { border-left: 3px solid var(--long); }
.pos-card.short { border-left: 3px solid var(--short); }
.ph { display: flex; gap: 10px; align-items: center; font-size: 12px; }
.psym { font-weight: 700; }
.pside { font-size: 10px; padding: 1px 6px; border-radius: 3px; }
.pside.long { background: rgba(45,212,191,0.1); color: var(--long); }
.pside.short { background: rgba(251,113,133,0.1); color: var(--short); }
.plev, .pvenue { font-size: 11px; color: var(--muted); }
.pstatus { font-size: 10px; margin-left: auto; padding: 1px 6px; border-radius: 3px; background: var(--border); color: var(--muted); }
.pstats { display: flex; gap: 20px; flex-wrap: wrap; }
.ps { display: flex; flex-direction: column; gap: 2px; }
.pl { font-size: 10px; color: var(--muted); text-transform: uppercase; }
.pv { font-size: 12px; }
.long { color: var(--long); }
.short { color: var(--short); }
.btn-close { align-self: flex-start; background: transparent; border: 1px solid var(--border); color: var(--muted); padding: 4px 12px; border-radius: 4px; cursor: pointer; font-family: var(--font); font-size: 11px; }
.btn-close:hover { border-color: var(--short); color: var(--short); }
</style>
