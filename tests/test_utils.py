import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.utils.helpers import (
    pct_change, clamp, safe_div, annualized_funding,
    liquidation_price, pnl_usd, distance_to_liquidation,
    format_usd, format_pct, new_id,
)
from app.utils.cache import TTLCache
from app.utils.rate_limiter import RateLimiter, SlidingWindowLimiter


def test_pct_change():
    assert abs(pct_change(100, 110) - 10.0) < 0.001
    assert pct_change(0, 100) == 0.0

def test_clamp():
    assert clamp(5, 0, 1) == 1.0
    assert clamp(-1, 0, 1) == 0.0
    assert clamp(0.5, 0, 1) == 0.5

def test_safe_div():
    assert safe_div(10, 2) == 5.0
    assert safe_div(10, 0) == 0.0

def test_annualized_funding():
    assert annualized_funding(0.0001) > 0

def test_liquidation_price_long():
    liq = liquidation_price(100.0, 10.0, "LONG")
    assert liq < 100.0

def test_liquidation_price_short():
    liq = liquidation_price(100.0, 10.0, "SHORT")
    assert liq > 100.0

def test_pnl_long_profit():
    pnl = pnl_usd(100.0, 110.0, 1000.0, 5.0, "LONG")
    assert pnl > 0

def test_pnl_short_profit():
    pnl = pnl_usd(100.0, 90.0, 1000.0, 5.0, "SHORT")
    assert pnl > 0

def test_pnl_long_loss():
    pnl = pnl_usd(100.0, 90.0, 1000.0, 5.0, "LONG")
    assert pnl < 0

def test_distance_to_liquidation():
    d = distance_to_liquidation(100.0, 90.0)
    assert d == 10.0

def test_format_usd():
    assert format_usd(1234.5) == "$1,234.50"
    assert format_usd(-500) == "-$500.00"

def test_format_pct():
    assert format_pct(5.5) == "+5.50%"
    assert format_pct(-3.0) == "-3.00%"

def test_new_id_unique():
    assert len({new_id() for _ in range(100)}) == 100

def test_ttl_cache():
    c = TTLCache(ttl=60)
    c.set("k", "v"); assert c.get("k") == "v"
    c.delete("k"); assert c.get("k") is None

def test_ttl_expiry():
    import time
    c = TTLCache(ttl=1)
    c.set("k", "v", ttl=0.01)
    time.sleep(0.05)
    assert c.get("k") is None

def test_rate_limiter():
    r = RateLimiter(calls_per_second=100, burst=5)
    assert r.acquire(timeout=1.0) is True

def test_sliding_window():
    s = SlidingWindowLimiter(max_calls=2, window_seconds=60)
    assert s.acquire() is True
    assert s.acquire() is True
    assert s.acquire() is False
