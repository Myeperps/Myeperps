# Myeperps 📈

<div align="center">

**Open-source perpetual trading infrastructure on Solana.**
*Multi-venue. Position-aware. Yield-optimized.*

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Node 18+](https://img.shields.io/badge/node-18+-green.svg)](https://nodejs.org/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)
[![CI](https://github.com/Myeperps/Myeperps/actions/workflows/ci.yml/badge.svg)](https://github.com/Myeperps/Myeperps/actions)
[![Solana](https://img.shields.io/badge/Solana-mainnet-9945FF.svg)](https://solana.com/)

</div>

---

## What is Myeperps?

Myeperps is an **open-source perpetual trading infrastructure layer for Solana** — a unified system for position management, multi-venue execution routing, funding rate yield capture, and real-time risk monitoring across the Solana perp ecosystem.

Most perp tools are single-venue and passive. You pick a protocol, open a position, hope for the best. Myeperps is the infrastructure layer above that — aggregating venues, monitoring exposure, capturing yield, and generating AI-powered market commentary so you always know what you're sitting in.

> *"We built Myeperps because managing perpetual positions across Drift, Zeta, and Mango simultaneously, while watching funding rates and liquidation levels, is a full-time job. It shouldn't be."*

### Core Features

- **Position Manager** — open, track, and close leveraged perp positions with PnL accounting
- **Venue Router** — finds best execution across Drift Protocol, Zeta Markets, and Mango v4
- **Funding Yield Engine** — identifies and captures funding rate carry across markets
- **Risk Monitor** — real-time liquidation distance, delta exposure, portfolio heat map
- **LLM Market Analyst** — AI-powered market regime commentary and position-level thesis
- **Portfolio Dashboard** — aggregated Vue3 UI across all open positions and venues

---

## Architecture

```
┌──────────────────────────────────────────────────────────┐
│                     Myeperps                              │
│                                                           │
│   ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│   │  Drift   │  │  Zeta    │  │  Mango   │              │
│   │ Protocol │  │ Markets  │  │    v4    │              │
│   └────┬─────┘  └────┬─────┘  └────┬─────┘              │
│        └─────────────┼─────────────┘                     │
│                      │                                    │
│             ┌────────▼────────┐                           │
│             │  Venue Router   │                           │
│             │  best execution │                           │
│             └────────┬────────┘                           │
│                      │                                    │
│    ┌─────────────────┼─────────────────┐                  │
│    │                 │                 │                  │
│ Position         Funding           Risk                   │
│ Manager          Yield             Monitor                │
│    │             Engine               │                   │
│    └─────────────────┼─────────────────┘                  │
│                      │                                    │
│             ┌────────▼────────┐                           │
│             │  LLM Analyst    │                           │
│             │  market + pos   │                           │
│             └─────────────────┘                           │
└──────────────────────────────────────────────────────────┘
```

---

## Narrative

Solana perps are the fastest, cheapest derivatives market in crypto.

$10B+ daily volume. Sub-cent fees. 400ms finality. Three major protocols fighting for liquidity.

The problem is fragmentation. Your positions are spread across Drift, Zeta, and Mango. Your funding yield is sitting uncaptured because watching three dashboards simultaneously is too much friction. Your liquidation level is one wick away and you're watching CT instead of your delta.

Myeperps fixes the infrastructure layer.

One unified system that aggregates your positions, routes new orders to the best venue, monitors your liquidation distance in real time, captures funding carry when the rate is favorable, and gives you an LLM-generated thesis on every position you're holding.

**Mye** — mine, personal, yours. Your positions.
**Perps** — perpetuals, the most efficient trading instrument ever built.

The Solana perp ecosystem deserves infrastructure this good.

---

## Quickstart

### Docker

```bash
git clone https://github.com/Myeperps/Myeperps.git
cd Myeperps
cp .env.example .env
docker compose up
```

Frontend: http://localhost:3000
Backend: http://localhost:5001

### Manual

```bash
cd backend && pip install -e . && python run.py
cd frontend && npm install && npm run dev
```

---

## Configuration

```env
LLM_API_KEY=your_key
LLM_MODEL_NAME=claude-sonnet-4-6
SOLANA_RPC_URL=https://api.mainnet-beta.solana.com
COINGECKO_API_KEY=optional
DEFAULT_LEVERAGE=5.0
MAX_LEVERAGE=20.0
LIQUIDATION_WARN_PCT=15.0
```

---

## Supported Venues

| Venue | Markets | Routing | Funding Data |
|-------|---------|---------|--------------|
| Drift Protocol | SOL, BTC, ETH, WIF, BONK, JUP | ✅ | ✅ |
| Zeta Markets | SOL, BTC, ETH | 🔄 Beta | ✅ |
| Mango v4 | SOL, BTC, ETH | 🔄 Beta | ✅ |

---

## Project Structure

```
myeperps/
├── backend/
│   ├── app/
│   │   ├── api/        # position, market, funding, portfolio endpoints
│   │   ├── models/     # Position, FundingOpportunity, RiskMetrics
│   │   ├── services/   # position mgr, venue router, funding engine, risk, LLM
│   │   └── utils/      # logger, cache, rate limiter, retry, helpers
│   └── scripts/        # run agent, backtest funding
├── frontend/
│   └── src/
│       ├── views/      # Dashboard, Positions, Markets, Funding
│       └── components/ # PositionCard, FundingMeter, RiskBadge
└── tests/
```

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

---

## License

MIT — see [LICENSE](LICENSE).

---

<div align="center">
<sub>Built on Solana. One infrastructure for every perp.</sub>
</div>
