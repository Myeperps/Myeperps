from flask import Blueprint, jsonify
from app.services.risk_monitor import RiskMonitor

bp = Blueprint("portfolio", __name__)
_risk = RiskMonitor()


@bp.get("/risk")
def risk():
    metrics = _risk.compute()
    return jsonify(metrics.to_dict())


@bp.get("/summary")
def summary():
    metrics = _risk.compute()
    return jsonify({
        "total_notional_usd": metrics.total_notional_usd,
        "total_unrealized_pnl_usd": metrics.total_unrealized_pnl_usd,
        "net_delta_usd": metrics.net_delta_usd,
        "avg_leverage": metrics.avg_leverage,
        "liquidation_warnings": len(metrics.liquidation_warnings),
        "positions_at_risk": len(metrics.positions_at_risk),
    })
