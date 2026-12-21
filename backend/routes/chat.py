from flask import Blueprint, jsonify, request
import config
import database as db
from services import chat_service
from .common import err

def create(engine, refresh):
    bp = Blueprint("chat", __name__, url_prefix="/api")

    @bp.post("/chat")
    def chat():
        d = request.get_json(silent=True) or {}
        msg, lang = d.get("message"), d.get("language", "en")
        if not isinstance(msg, str) or not msg.strip(): return err("message is required", 400)
        if len(msg) > config.MAX_MESSAGE_LEN: return err(f"message too long (max {config.MAX_MESSAGE_LEN} characters)", 400)
        if lang not in config.LANGS: return err("unsupported language", 400)
        with db.conn() as c: return jsonify(chat_service.respond(c, engine, msg.strip(), lang, d.get("conversation_id")))
    return bp
