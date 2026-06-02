from dataclasses import dataclass
from typing import Optional

from app.config import Config
from app.services.market_data import MarketDataService, PerpMarket
from app.utils.logger import get_logger
from app.utils.helpers import annualized_funding

logger = get_logger(__name__)

VENUE_FEE_TAKER = {
    "drift": 0.0006,
    "zeta": 0.0005,
    "mango": 0.0004,
}

VENUE_LIQUIDITY_SCORE = {
    "drift": 1.0,
    "zeta": 0.7,
    "mango": 0.6,
}


@dataclass
class RouteResult:
    symbol: str
    recommended_venue: str
    reason: str
    fee_taker: float
    liquidity_score: float
    funding_rate_8h: float
    venues_compared: list[str]

    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "recommended_venue": self.recommended_venue,
            "reason": self.reason,
            "fee_taker": self.fee_taker,
            "liquidity_score": self.liquidity_score,
            "funding_rate_8h": self.funding_rate_8h,
            "venues_compared": self.venues_compared,
        }


class VenueRouter:
    def __init__(self, market_data: Optional[MarketDataService] = None, config: type = Config):
        self._market = market_data or MarketDataService(config)

    def route(self, symbol: str, side: str, size_usd: float) -> RouteResult:
        market = self._market.get_market(symbol)
        funding = market.funding_rate_8h if market else 0.0

        scores: dict[str, float] = {}
        for venue in Config.SUPPORTED_VENUES:
            fee_score = 1.0 - VENUE_FEE_TAKER.get(venue, 0.001) * 100
            liq_score = VENUE_LIQUIDITY_SCORE.get(venue, 0.5)
            funding_penalty = abs(funding) * 10 if side.upper() == "LONG" and funding > 0 else 0
            scores[venue] = fee_score * 0.4 + liq_score * 0.5 - funding_penalty * 0.1

        best = max(scores, key=scores.__getitem__)
        reason = (
            f"Best execution on {best}: "
            f"fee={VENUE_FEE_TAKER[best]*100:.2f}bp, "
            f"liquidity={VENUE_LIQUIDITY_SCORE[best]:.1f}"
        )
        logger.info(f"Route [{symbol} {side}]: {best} (score={scores[best]:.3f})")

        return RouteResult(
            symbol=symbol,
            recommended_venue=best,
            reason=reason,
            fee_taker=VENUE_FEE_TAKER[best],
            liquidity_score=VENUE_LIQUIDITY_SCORE[best],
            funding_rate_8h=funding,
            venues_compared=list(scores.keys()),
        )
