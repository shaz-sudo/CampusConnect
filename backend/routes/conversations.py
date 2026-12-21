from flask import Blueprint, jsonify
import database as db
from .common import err

def create(engine, refresh):
    bp = Blueprint("conversations", __name__, url_prefix="/api")

    @bp.get("/conversations")
    def conversations():
        with db.conn() as c: return jsonify([dict(r) for r in c.execute("SELECT * FROM conversations ORDER BY id DESC")])

    @bp.get("/conversations/<int:cid>")
    def conversation(cid):
        with db.conn() as c:
            if not c.execute("SELECT 1 FROM conversations WHERE id=?", (cid,)).fetchone(): return err("not found", 404)
            return jsonify(id=cid, messages=[dict(r) for r in c.execute("SELECT * FROM messages WHERE conversation_id=? ORDER BY id", (cid,))])

    @bp.delete("/conversations/<int:cid>")
    def delete_conversation(cid):
        with db.conn() as c:
            if not c.execute("DELETE FROM conversations WHERE id=?", (cid,)).rowcount: return err("not found", 404)
        return "", 204
    return bp
