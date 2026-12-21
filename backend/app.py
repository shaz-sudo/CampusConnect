from flask import Flask
from flask_cors import CORS
import config
import database as db
from nlp_engine import Engine
from routes import register_routes

def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = config.MAX_UPLOAD_BYTES
    CORS(app, origins=config.CORS_ORIGINS)
    db.init(); engine = Engine()

    def refresh():  # rebuild TF-IDF models from the current FAQ data, no restart needed
        with db.conn() as c: engine.refresh(c)
    refresh(); app.refresh_engine = refresh
    register_routes(app, engine, refresh)
    return app

if __name__ == "__main__":
    create_app().run(port=5000, debug=True)
