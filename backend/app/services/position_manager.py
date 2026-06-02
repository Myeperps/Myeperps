from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from app.config import Config
from app.services.market_data import MarketDataService
from app.utils.logger import get_logger
from app.utils.helpers import (
    new_id, utcnow_iso, pnl_usd, liquidation_price,
    distance_to_liquidation, format_usd, format_pct,
)

logger = get_logger(__name__)

_positions: dict[str, "Position"] = {}


class PositionSide(str, Enum):
    LONG = "LONG"
    SHORT = "SHORT"


class PositionStatus(str, Enum):
    OPEN = "open"
    CLOSED = "closed"
    LIQUIDATED = "liquidated"


@dataclass
class Position:
    id: str
    symbol: str
    side: PositionSide
    size_usd: float
    leverage: float
    entry_price: float
    venue: str
    wallet: str = ""
    status: PositionStatus = PositionStatus.OPEN
    opened_at: str = field(default_factory=utcnow_iso)
    closed_at: Optional[str] = None
    exit_price: Optional[float] = None
    realized_pnl_usd: Optional[float] = None
    notes: str = ""

    @property
    def liq_price(self) -> float:
        return liquidation_price(self.entry_price, self.leverage, self.side.value)

    def unrealized_pnl(self, current_price: float) -> float:
        return pnl_usd(self.entry_price, current_price, self.size_usd, self.leverage, self.side.value)

    def liq_distance_pct(self, current_price: float) -> float:
        return distance_to_liquidation(current_price, self.liq_price)

    def to_dict(self, current_price: Optional[float] = None) -> dict:
        d = {
            "id": self.id,
            "symbol": self.symbol,
            "side": self.side.value,
            "size_usd": self.size_usd,
            "leverage": self.leverage,
            "entry_price": self.entry_price,
            "liq_price": self.liq_price,
            "venue": self.venue,
            "wallet": self.wallet,
            "status": self.status.value,
            "opened_at": self.opened_at,
            "closed_at": self.closed_at,
            "exit_price": self.exit_price,
            "realized_pnl_usd": self.realized_pnl_usd,
            "notes": self.notes,
        }
        if current_price is not None:
            d["current_price"] = current_price
            d["unrealized_pnl_usd"] = round(self.unrealized_pnl(current_price), 4)
            d["liq_distance_pct"] = round(self.liq_distance_pct(current_price), 2)
        return d


class PositionManager:
    def __init__(self, market_data: Optional[MarketDataService] = None, config: type = Config):
        self._market = market_data or MarketDataService(config)
        self._config = config

    def open(
        self,
        symbol: str,
        side: str,
        size_usd: float,
        leverage: float,
        venue: str = "drift",
        wallet: str = "",
        notes: str = "",
    ) -> Position:
        if symbol not in self._config.SUPPORTED_MARKETS:
            raise ValueError(f"Unsupported market: {symbol}")
        if leverage > self._config.MAX_LEVERAGE:
            raise ValueError(f"Leverage exceeds max ({self._config.MAX_LEVERAGE}x)")
        if size_usd < self._config.MIN_POSITION_USD:
            raise ValueError(f"Size below minimum (${self._config.MIN_POSITION_USD})")
        if size_usd > self._config.MAX_POSITION_USD:
            raise ValueError(f"Size exceeds maximum (${self._config.MAX_POSITION_USD})")

        price = self._market.get_price(symbol) or 0.0
        position = Position(
            id=new_id(),
            symbol=symbol,
            side=PositionSide(side.upper()),
            size_usd=size_usd,
            leverage=leverage,
            entry_price=price,
            venue=venue.lower(),
            wallet=wallet,
            notes=notes,
        )
        _positions[position.id] = position
        logger.info(
            f"Position opened: {symbol} {side.upper()} ${size_usd} {leverage}x "
            f"@ ${price:.2f} [{venue}] liq=${position.liq_price:.2f}"
        )
        return position

    def close(self, position_id: str, exit_price: Optional[float] = None) -> Optional[Position]:
        pos = _positions.get(position_id)
        if not pos or pos.status != PositionStatus.OPEN:
            return pos
        current_price = exit_price or self._market.get_price(pos.symbol) or pos.entry_price
        pos.exit_price = current_price
        pos.realized_pnl_usd = pos.unrealized_pnl(current_price)
        pos.status = PositionStatus.CLOSED
        pos.closed_at = utcnow_iso()
        logger.info(f"Position closed: {position_id[:8]} pnl={format_usd(pos.realized_pnl_usd)}")
        return pos

    def get(self, position_id: str) -> Optional[Position]:
        return _positions.get(position_id)

    def list_open(self, symbol: Optional[str] = None, venue: Optional[str] = None) -> list[Position]:
        positions = [p for p in _positions.values() if p.status == PositionStatus.OPEN]
        if symbol: positions = [p for p in positions if p.symbol == symbol]
        if venue: positions = [p for p in positions if p.venue == venue]
        return positions

    def list_all(self, limit: int = 100) -> list[Position]:
        return list(reversed(list(_positions.values())))[:limit]

    def get_with_pnl(self, position_id: str) -> Optional[dict]:
        pos = _positions.get(position_id)
        if not pos: return None
        price = self._market.get_price(pos.symbol) if pos.status == PositionStatus.OPEN else pos.exit_price
        return pos.to_dict(current_price=price)
