# Contributing to Myeperps

PRs welcome.

## Setup
```bash
git clone https://github.com/Myeperps/Myeperps.git
cd Myeperps && cp .env.example .env
npm run setup
```

## Tests
```bash
pytest tests/ -v
```
All mocked — no API keys needed.

## Branches
`feature/`, `hotfix/`, `chore/`

## Commits
Conventional: `feat:`, `fix:`, `chore:`, `docs:`

## Roadmap
- Real Drift/Zeta/Mango SDK integration (live order placement)
- WebSocket live price + funding feeds
- Cross-venue arbitrage detection
- Automated funding harvest strategies
- Position-level stop-loss / take-profit automation
- Backtesting engine for funding capture
