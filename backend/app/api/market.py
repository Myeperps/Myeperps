from flask import Blueprint, jsonify, request
from app.services.market_data import MarketDataService
from app.services.venue_router import VenueRouter
from app.services.llm_analyst import LLMAnalyst
from app.config import Config

bp = Blueprint("market", __name__)
_market = MarketDataService()
_router = VenueRouter(_market)
_analyst = LLMAnalyst()


@bp.get("/")
def list_markets():
    markets = _market.get_all_markets()
    return jsonify({"markets": [m.to_dict() for m in markets.values()], "total": len(markets)})


@bp.get("/<symbol>")
def get_market(symbol: str):
    symbol = symbol.upper()
    if symbol not in Config.SUPPORTED_MARKETS:
        return jsonify({"error": f"Unsupported: {symbol}"}), 400
    m = _market.get_market(symbol)
    if not m: return jsonify({"error": "Market unavailable"}), 503
    return jsonify(m.to_dict())


@bp.post("/route")
def route():
    body = request.get_json(silent=True) or {}
    symbol = body.get("symbol", "SOL-PERP").upper()
    side = body.get("side", "LONG")
    size_usd = float(body.get("size_usd", 1000))
    result = _router.route(symbol, side, size_usd)
    return jsonify(result.to_dict())


@bp.post("/analyze")
def analyze():
    body = request.get_json(silent=True) or {}
    symbol = body.get("symbol", "SOL-PERP").upper()
    m = _market.get_market(symbol)
    if not m: return jsonify({"error": "Market unavailable"}), 503
    summary = (
        f"{m.symbol} @ ${m.price:,.2f} | 24h: {m.price_change_24h_pct:+.2f}% | "
        f"Funding 8h: {m.funding_rate_8h*100:.4f}% ({m.funding_rate_ann:.1f}% ann) | "
        f"OI Imbalance: {m.oi_imbalance*100:+.1f}% | Basis: {m.basis_pct:+.4f}%"
    )
    try:
        analysis = _analyst.analyze(summary, body.get("position_context"))
        return jsonify(analysis.to_dict())
    except Exception as e:
        return jsonify({"error": str(e)}), 500
