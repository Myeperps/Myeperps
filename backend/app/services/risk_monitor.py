from dataclasses import dataclass
from typing import Optional

from app.config import Config
from app.services.position_manager import PositionManager, Position, PositionStatus
from app.services.market_data import MarketDataService
from app.utils.logger import get_logger
from app.utils.helpers import pnl_usd, distance_to_liquidation, safe_div, format_usd

logger = get_logger(__name__)


@dataclass
class RiskMetrics:
    total_notional_usd: float
    total_unrealized_pnl_usd: float
    positions_at_risk: list[dict]     # positions within warn threshold
    net_delta_usd: float              # long - short exposure
    largest_position_usd: float
    avg_leverage: float
    liquidation_warnings: list[dict]

    def to_dict(self) -> dict:
        return {
            "total_notional_usd": self.total_notional_usd,
            "total_unrealized_pnl_usd": self.total_unrealized_pnl_usd,
            "net_delta_usd": self.net_delta_usd,
            "largest_position_usd": self.largest_position_usd,
            "avg_leverage": self.avg_leverage,
            "positions_at_risk_count": len(self.positions_at_risk),
            "positions_at_risk": self.positions_at_risk,
            "liquidation_warnings": self.liquidation_warnings,
        }


class RiskMonitor:
    def __init__(
        self,
        position_manager: Optional[PositionManager] = None,
        market_data: Optional[MarketDataService] = None,
        config: type = Config,
    ):
        self._pm = position_manager or PositionManager(config=config)
        self._market = market_data or MarketDataService(config)
        self._warn_threshold = config.LIQUIDATION_WARN_PCT

    def compute(self) -> RiskMetrics:
        open_positions = self._pm.list_open()
        if not open_positions:
            return RiskMetrics(0, 0, [], 0, 0, 0, [])

        total_notional = 0.0
        total_pnl = 0.0
        net_delta = 0.0
        leverages = []
        at_risk = []
        liq_warnings = []

        for pos in open_positions:
            price = self._market.get_price(pos.symbol) or pos.entry_price
            notional = pos.size_usd * pos.leverage
            total_notional += notional
            leverages.append(pos.leverage)

            upnl = pos.unrealized_pnl(price)
            total_pnl += upnl

            delta = notional if pos.side.value == "LONG" else -notional
            net_delta += delta

            liq_dist = pos.liq_distance_pct(price)
            pos_data = {
                "id": pos.id,
                "symbol": pos.symbol,
                "side": pos.side.value,
                "size_usd": pos.size_usd,
                "leverage": pos.leverage,
                "entry_price": pos.entry_price,
                "current_price": price,
                "liq_price": pos.liq_price,
                "liq_distance_pct": round(liq_dist, 2),
                "unrealized_pnl_usd": round(upnl, 4),
            }

            if liq_dist < self._warn_threshold:
                at_risk.append(pos_data)
                liq_warnings.append({
                    "position_id": pos.id,
                    "symbol": pos.symbol,
                    "liq_distance_pct": round(liq_dist, 2),
                    "message": f"{pos.symbol} {pos.side.value} is {liq_dist:.1f}% from liquidation",
                })
                logger.warning(f"LIQUIDATION WARNING: {pos.symbol} {pos.side.value} dist={liq_dist:.1f}%")

        largest = max((p.size_usd for p in open_positions), default=0)
        avg_lev = safe_div(sum(leverages), len(leverages))

        return RiskMetrics(
            total_notional_usd=round(total_notional, 2),
            total_unrealized_pnl_usd=round(total_pnl, 4),
            positions_at_risk=at_risk,
            net_delta_usd=round(net_delta, 2),
            largest_position_usd=largest,
            avg_leverage=round(avg_lev, 2),
            liquidation_warnings=liq_warnings,
        )
