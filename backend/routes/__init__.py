from . import chat, conversations, faqs, feedback, meta

def register_routes(app, engine, refresh):
    for module in (meta, faqs, chat, conversations, feedback):
        app.register_blueprint(module.create(engine, refresh))
