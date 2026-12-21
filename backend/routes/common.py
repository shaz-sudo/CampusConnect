from flask import jsonify, request
import config

def err(msg, code): return jsonify(error=msg), code

def lang_arg():
    """Return (lang, None) or (None, error_response) for the ?lang= query parameter."""
    lang = request.args.get("lang", "en")
    return (lang, None) if lang in config.LANGS else (None, err("unsupported language", 400))
