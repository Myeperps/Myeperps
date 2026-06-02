#!/usr/bin/env python3
"""Run Myeperps market analysis and funding scan."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.config import Config
from app.services.market_data import MarketDataService
from app.services.funding_engine import FundingEngine
from app.services.risk_monitor import RiskMonitor
from app.utils.helpers import format_usd
from app.utils.logger import get_logger

logger = get_logger("agent")


def main():
    try: Config.validate()
    except ValueError as e:
        logger.error(str(e)); sys.exit(1)

    print("\n📈 Myeperps Agent\n" + "="*50)

    market = MarketDataService()
    funding = FundingEngine(market)
    risk = RiskMonitor(market_data=market)

    print("\n1. Market Overview")
    markets = market.get_all_markets()
    for sym, m in list(markets.items())[:4]:
        print(f"   {sym:<12} ${m.price:>10,.2f}  FR={m.funding_rate_8h*100:+.4f}%  OI={m.oi_imbalance*100:+.1f}%")

    print("\n2. Funding Opportunities")
    opps = funding.scan()
    if opps:
        for o in opps[:3]:
            print(f"   {o.symbol:<12} {o.capture_side:<6} rate={o.rate_8h*100:+.4f}% daily={o.estimated_daily_yield:.4f}% [{o.confidence}]")
    else:
        print("   No opportunities above threshold")

    print("\n3. Portfolio Risk")
    metrics = risk.compute()
    print(f"   Notional: {format_usd(metrics.total_notional_usd)}")
    print(f"   uPnL: {format_usd(metrics.total_unrealized_pnl_usd)}")
    print(f"   Liq Warnings: {len(metrics.liquidation_warnings)}")
    print(f"   Net Delta: {format_usd(metrics.net_delta_usd)}")
    print("\n✓ Done\n")


if __name__ == "__main__":
    main()
