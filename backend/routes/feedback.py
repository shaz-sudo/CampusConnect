from flask import Blueprint, jsonify, request
import database as db
from .common import err

def create(engine, refresh):
    bp = Blueprint("feedback", __name__, url_prefix="/api")

    @bp.post("/feedback")
    def feedback():
        d = request.get_json(silent=True) or {}
        if not isinstance(d.get("helpful"), bool) or not isinstance(d.get("message_id"), int): return err("message_id (int) and helpful (bool) required", 400)
        with db.conn() as c:
            if not c.execute("SELECT 1 FROM messages WHERE id=?", (d["message_id"],)).fetchone(): return err("message not found", 404)
            c.execute("INSERT INTO feedback(message_id,helpful) VALUES(?,?)", (d["message_id"], int(d["helpful"])))
        return jsonify(ok=True), 201
    return bp
