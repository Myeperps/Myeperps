import sys, os
from unittest.mock import MagicMock
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.services.position_manager import PositionManager, PositionSide, PositionStatus, _positions


def setup_function():
    _positions.clear()


def make_pm(price=100.0):
    mock = MagicMock()
    mock.get_price.return_value = price
    return PositionManager(market_data=mock)


def test_open_long():
    pm = make_pm(150.0)
    pos = pm.open("SOL-PERP", "LONG", 1000.0, 5.0)
    assert pos.side == PositionSide.LONG
    assert pos.entry_price == 150.0
    assert pos.status == PositionStatus.OPEN


def test_open_unsupported_market():
    pm = make_pm()
    try:
        pm.open("FAKE-PERP", "LONG", 1000.0, 5.0)
        assert False
    except ValueError:
        pass


def test_open_exceeds_max_leverage():
    pm = make_pm()
    try:
        pm.open("SOL-PERP", "LONG", 1000.0, 999.0)
        assert False
    except ValueError:
        pass


def test_open_below_min_size():
    pm = make_pm()
    try:
        pm.open("SOL-PERP", "LONG", 0.01, 5.0)
        assert False
    except ValueError:
        pass


def test_long_liq_below_entry():
    pm = make_pm(100.0)
    pos = pm.open("SOL-PERP", "LONG", 1000.0, 10.0)
    assert pos.liq_price < pos.entry_price


def test_short_liq_above_entry():
    pm = make_pm(100.0)
    pos = pm.open("SOL-PERP", "SHORT", 1000.0, 10.0)
    assert pos.liq_price > pos.entry_price


def test_close_position():
    pm = make_pm(100.0)
    pos = pm.open("SOL-PERP", "LONG", 1000.0, 5.0)
    closed = pm.close(pos.id, exit_price=110.0)
    assert closed.status == PositionStatus.CLOSED
    assert closed.realized_pnl_usd > 0


def test_list_open():
    pm = make_pm()
    pm.open("SOL-PERP", "LONG", 1000.0, 5.0)
    pm.open("BTC-PERP", "SHORT", 2000.0, 3.0)
    assert len(pm.list_open()) == 2


def test_get_with_pnl():
    pm = make_pm(100.0)
    pos = pm.open("SOL-PERP", "LONG", 1000.0, 5.0)
    d = pm.get_with_pnl(pos.id)
    assert "unrealized_pnl_usd" in d
    assert "liq_distance_pct" in d
