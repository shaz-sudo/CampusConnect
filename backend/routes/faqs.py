from flask import Blueprint, Response, jsonify, request
import config
import database as db
from services import faq_service as svc
from .common import err, lang_arg

def create(engine, refresh):
    bp = Blueprint("faqs", __name__, url_prefix="/api")

    @bp.get("/categories")
    def categories():
        lang, bad = lang_arg()
        if bad: return bad
        with db.conn() as c: return jsonify(svc.categories(c, lang))

    @bp.get("/faqs")
    def faqs():
        lang, bad = lang_arg()
        if bad: return bad
        with db.conn() as c: return jsonify(svc.list_faqs(c, lang, request.args.get("category", ""), request.args.get("q", "")))

    @bp.get("/faqs/search")
    def search():
        lang, bad = lang_arg()
        if bad: return bad
        q = request.args.get("q", "")
        if not q.strip(): return err("q is required", 400)
        res = engine.search(q, lang); out = []
        with db.conn() as c:
            for fid, score in res["matches"]:
                f = svc.get_faq(c, fid, lang)
                if f: out.append(dict(f, score=round(score, 3)))
        return jsonify(matched=res["matched"], results=out)

    @bp.get("/faqs/popular")
    def popular():
        lang, bad = lang_arg()
        if bad: return bad
        with db.conn() as c: return jsonify(svc.popular(c, lang))  # real usage only; empty until people chat

    @bp.get("/faqs/recent")
    def recent():
        lang, bad = lang_arg()
        if bad: return bad
        with db.conn() as c: return jsonify(svc.recent(c, lang))

    @bp.get("/faqs/export")
    def export():
        with db.conn() as c: text = svc.export_csv(c)
        return Response("\ufeff" + text, mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=campusconnect_faqs.csv"})

    @bp.post("/faqs/import")
    def import_faqs():
        f = request.files.get("file")
        if not f or not f.filename.lower().endswith(".csv"): return err("a .csv file is required (form field 'file')", 400)
        rows, problem = svc.parse_csv(f.read())
        if problem: return err(problem, 400)
        with db.conn() as c: created, updated = svc.import_rows(c, rows)
        refresh()
        return jsonify(created=created, updated=updated), 201

    @bp.get("/faqs/<int:fid>")
    def faq(fid):
        lang, bad = lang_arg()
        if bad: return bad
        with db.conn() as c: f = svc.get_faq(c, fid, lang)
        return jsonify(f) if f else err("FAQ not found", 404)
    return bp
