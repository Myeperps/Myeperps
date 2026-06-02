from flask import Blueprint, jsonify, request
from app.services.funding_engine import FundingEngine

bp = Blueprint("funding", __name__)
_engine = FundingEngine()


@bp.get("/scan")
def scan():
    symbol = request.args.get("symbol")
    opps = _engine.scan(symbol=symbol)
    return jsonify({"opportunities": [o.to_dict() for o in opps], "count": len(opps)})


@bp.get("/best")
def best():
    opp = _engine.best_opportunity()
    if not opp: return jsonify({"message": "No opportunities above threshold"}), 200
    return jsonify(opp.to_dict())
