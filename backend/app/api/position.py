from flask import Blueprint, jsonify, request
from app.services.position_manager import PositionManager
from app.utils.logger import get_logger

bp = Blueprint("position", __name__)
logger = get_logger(__name__)
_pm = PositionManager()


@bp.post("/open")
def open_position():
    body = request.get_json(silent=True) or {}
    for f in ["symbol", "side", "size_usd", "leverage"]:
        if f not in body:
            return jsonify({"error": f"Missing: {f}"}), 400
    try:
        pos = _pm.open(
            symbol=body["symbol"].upper(),
            side=body["side"],
            size_usd=float(body["size_usd"]),
            leverage=float(body["leverage"]),
            venue=body.get("venue", "drift"),
            wallet=body.get("wallet", ""),
            notes=body.get("notes", ""),
        )
        return jsonify(_pm.get_with_pnl(pos.id)), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Open position error: {e}")
        return jsonify({"error": str(e)}), 500


@bp.post("/<position_id>/close")
def close_position(position_id: str):
    body = request.get_json(silent=True) or {}
    exit_price = body.get("exit_price")
    pos = _pm.close(position_id, exit_price=float(exit_price) if exit_price else None)
    if not pos: return jsonify({"error": "Position not found"}), 404
    return jsonify(pos.to_dict())


@bp.get("/")
def list_positions():
    symbol = request.args.get("symbol")
    venue = request.args.get("venue")
    status = request.args.get("status", "open")
    if status == "open":
        positions = _pm.list_open(symbol=symbol, venue=venue)
    else:
        positions = _pm.list_all()
    result = []
    for p in positions:
        d = _pm.get_with_pnl(p.id) if p.status.value == "open" else p.to_dict()
        if d: result.append(d)
    return jsonify({"positions": result, "total": len(result)})


@bp.get("/<position_id>")
def get_position(position_id: str):
    d = _pm.get_with_pnl(position_id)
    if not d: return jsonify({"error": "Not found"}), 404
    return jsonify(d)
