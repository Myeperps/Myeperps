import sys, os
from unittest.mock import MagicMock
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.services.funding_engine import FundingEngine
from app.services.market_data import PerpMarket


def make_market(symbol, funding):
    return PerpMarket(
        symbol=symbol, price=100.0, mark_price=100.0, index_price=100.0,
        funding_rate_8h=funding, funding_rate_ann=funding * 1095 * 100,
        open_interest_long=1e6, open_interest_short=9e5,
        volume_24h=1e6, price_change_24h_pct=0.0,
    )


def test_scan_detects_high_funding():
    mock = MagicMock()
    mock.get_market.return_value = make_market("SOL-PERP", 0.002)
    engine = FundingEngine(market_data=mock)
    opps = engine.scan("SOL-PERP")
    assert len(opps) == 1
    assert opps[0].capture_side == "SHORT"


def test_scan_skips_low_funding():
    mock = MagicMock()
    mock.get_market.return_value = make_market("SOL-PERP", 0.00001)
    engine = FundingEngine(market_data=mock)
    opps = engine.scan("SOL-PERP")
    assert len(opps) == 0


def test_negative_funding_capture_long():
    mock = MagicMock()
    mock.get_market.return_value = make_market("SOL-PERP", -0.002)
    engine = FundingEngine(market_data=mock)
    opps = engine.scan("SOL-PERP")
    assert opps[0].capture_side == "LONG"


def test_confidence_high():
    mock = MagicMock()
    mock.get_market.return_value = make_market("SOL-PERP", 0.0015)
    engine = FundingEngine(market_data=mock)
    opps = engine.scan("SOL-PERP")
    assert opps[0].confidence == "high"
