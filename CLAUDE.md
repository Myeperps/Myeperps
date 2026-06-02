# Myeperps

## Overview
Open-source perpetual trading infrastructure on Solana.
Multi-venue execution routing, position management, funding yield capture, real-time risk monitoring, LLM market analysis.

## Stack
- **Backend**: Python 3.11, Flask 3.0, httpx
- **Frontend**: Vue 3 + Vite, Pinia, Axios
- **AI**: Anthropic Claude (primary), DeepInfra (fallback)
- **Data**: Solana RPC, CoinGecko, Drift/Zeta/Mango

## Structure
```
backend/app/
  config.py              — env config
  __init__.py            — Flask factory (4 blueprints)
  api/
    market.py            — markets, venue routing, LLM analyze
    position.py          — open/close/list positions with PnL
    funding.py           — funding opportunity scan
    portfolio.py         — risk metrics, summary
  services/
    market_data.py       — price + perp market data (CoinGecko)
    position_manager.py  — position lifecycle, liq price, PnL
    venue_router.py      — best execution across Drift/Zeta/Mango
    funding_engine.py    — funding carry opportunity detection
    risk_monitor.py      — portfolio risk, liquidation warnings, net delta
    llm_analyst.py       — LLM market regime commentary
  utils/
    logger, cache (TTL), rate_limiter, retry,
    helpers (pnl, liquidation_price, annualized_funding, distance_to_liq)

frontend/src/
  views/Dashboard.vue    — portfolio stats + LLM analyst + liq warnings
  views/Positions.vue    — open/close positions, live PnL
  views/Markets.vue      — all markets table (funding, OI, basis)
  views/Funding.vue      — funding carry opportunities

tests/
  test_utils.py          — math: pnl, liq price, funding
  test_position.py       — position lifecycle
  test_funding.py        — funding detection
```

## API
- `GET  /api/market/`           — all markets
- `GET  /api/market/<symbol>`
- `POST /api/market/route`      — `{symbol, side, size_usd}` → best venue
- `POST /api/market/analyze`    — `{symbol}` → LLM regime analysis
- `POST /api/position/open`     — `{symbol, side, size_usd, leverage, venue?}`
- `POST /api/position/<id>/close`
- `GET  /api/position/`         — `?status=open|all`
- `GET  /api/funding/scan`      — `?symbol=`
- `GET  /api/portfolio/risk`    — full risk metrics + liq warnings

## Dev
```bash
npm run dev      # both servers
pytest tests/ -v # no API keys needed
```
