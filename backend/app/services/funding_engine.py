from dataclasses import dataclass, field
from typing import Optional

from app.config import Config
from app.services.market_data import MarketDataService
from app.utils.logger import get_logger
from app.utils.helpers import annualized_funding, utcnow_iso

logger = get_logger(__name__)


@dataclass
class FundingOpportunity:
    symbol: str
    venue: str
    rate_8h: float
    rate_ann: float
    direction: str        # "SHORT" captures positive funding, "LONG" captures negative
    capture_side: str
    estimated_daily_yield: float
    confidence: str       # "high" | "medium" | "low"
    detected_at: str = field(default_factory=utcnow_iso)

    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "venue": self.venue,
            "rate_8h": self.rate_8h,
            "rate_8h_pct": round(self.rate_8h * 100, 6),
            "rate_ann": self.rate_ann,
            "direction": self.direction,
            "capture_side": self.capture_side,
            "estimated_daily_yield": self.estimated_daily_yield,
            "confidence": self.confidence,
            "detected_at": self.detected_at,
        }


class FundingEngine:
    def __init__(self, market_data: Optional[MarketDataService] = None, config: type = Config):
        self._market = market_data or MarketDataService(config)
        self._threshold = config.FUNDING_CAPTURE_THRESHOLD

    def scan(self, symbol: Optional[str] = None) -> list[FundingOpportunity]:
        symbols = [symbol] if symbol else Config.SUPPORTED_MARKETS
        opportunities = []
        for sym in symbols:
            try:
                market = self._market.get_market(sym)
                if not market: continue
                fr = market.funding_rate_8h

                if abs(fr) >= self._threshold:
                    capture_side = "SHORT" if fr > 0 else "LONG"
                    direction = "shorts_paying" if fr > 0 else "longs_paying"
                    daily_yield = abs(fr) * 3 * 100

                    confidence = "high" if abs(fr) > 0.001 else "medium" if abs(fr) > 0.0005 else "low"

                    opp = FundingOpportunity(
                        symbol=sym,
                        venue="drift",
                        rate_8h=fr,
                        rate_ann=annualized_funding(fr),
                        direction=direction,
                        capture_side=capture_side,
                        estimated_daily_yield=daily_yield,
                        confidence=confidence,
                    )
                    opportunities.append(opp)
                    logger.info(
                        f"Funding opp: {sym} {capture_side} rate={fr*100:.4f}% "
                        f"daily={daily_yield:.4f}% [{confidence}]"
                    )
            except Exception as e:
                logger.warning(f"Funding scan failed for {sym}: {e}")

        return sorted(opportunities, key=lambda o: abs(o.rate_8h), reverse=True)

    def best_opportunity(self) -> Optional[FundingOpportunity]:
        opps = self.scan()
        return opps[0] if opps else None
