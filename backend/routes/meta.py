from flask import Blueprint, jsonify
import config

def create(engine, refresh):
    bp = Blueprint("meta", __name__, url_prefix="/api")

    @bp.get("/health")
    def health(): return jsonify(status="ok", languages=list(engine.idx))

    @bp.get("/languages")
    def languages(): return jsonify([dict(code=k, name=v, greeting=config.GREETING[k]) for k, v in config.LANGS.items()])
    return bp
