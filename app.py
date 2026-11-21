"""Crop Doctor - advanced Flask web app.

Run:  python app.py   then open http://127.0.0.1:5000
"""
import os
from datetime import datetime

from flask import Flask, Response, abort, jsonify, redirect, render_template, request, url_for

import db
from data import (CROPS, DISEASES, FAQ, MONTH_TIPS, PARTS, SPREAD, STAGES, SYMPTOMS, TYPES, WEATHER)
from engine import DISEASE_BY_ID, diagnose
from illustrations import KINDS, render

app = Flask(__name__)
db.init_db()

HELPLINE_NAME = "Kisan Call Centre"
HELPLINE_NUMBER = "1800-180-1551"
IMG_DIR = os.path.join(app.static_folder, "img")


def image_for(item_id, kind):
    """Use a real photo from static/img if present, else the generated illustration."""
    for ext in ("jpg", "jpeg", "png", "webp"):
        if os.path.exists(os.path.join(IMG_DIR, f"{item_id}.{ext}")):
            return url_for("static", filename=f"img/{item_id}.{ext}")
    return url_for("illustration", kind=kind)


@app.context_processor
def inject_globals():
    return dict(image_for=image_for, helpline_name=HELPLINE_NAME, helpline_number=HELPLINE_NUMBER,
                nav_endpoint=request.endpoint, year=datetime.now().year)


def _crop_diseases(crop_id):
    return [d for d in DISEASES if not d["crops"] or crop_id in d["crops"]]


@app.route("/illustration/<kind>.svg")
def illustration(kind):
    if kind not in KINDS:
        abort(404)
    return Response(render(kind), mimetype="image/svg+xml", headers={"Cache-Control": "public, max-age=86400"})


@app.route("/")
def home():
    month = datetime.now().month
    tips = next(t for t in MONTH_TIPS.values() if month in t["months"])
    type_counts = {t: sum(1 for d in DISEASES if d["kind"] == t) for t in TYPES}
    featured = [DISEASE_BY_ID[i] for i in ("early_blight", "yellow_rust", "whitefly", "rice_blast", "bollworm", "powdery_mildew")]
    return render_template("home.html", tips=tips, month_name=datetime.now().strftime("%B"), crops=[c for c in CROPS if c["id"] != "other"],
                           featured=featured, types=TYPES, type_counts=type_counts, faq=FAQ,
                           stats={"diseases": len(DISEASES), "symptoms": len(SYMPTOMS), "crops": len(CROPS) - 1, "types": len(TYPES)})


@app.route("/diagnose")
def diagnose_page():
    symptoms = [dict(s, image=image_for(s["id"], s["visual"])) for s in SYMPTOMS]
    return render_template("diagnose.html", crops=CROPS, stages=STAGES, weather=WEATHER, spread=SPREAD,
                           symptoms=symptoms, parts=PARTS)


@app.route("/api/diagnose", methods=["POST"])
def api_diagnose():
    data = request.get_json(silent=True) or {}
    try:
        result = diagnose(data.get("crop", ""), data.get("stage", ""), data.get("symptoms", []),
                          data.get("weather", ""), bool(data.get("rain")), data.get("spreading", "few"), image_for)
    except ValueError as err:
        return jsonify({"error": str(err)}), 400
    db.add_report(result)
    return jsonify(result)


@app.route("/library")
def library():
    return render_template("library.html", diseases=DISEASES, crops=[c for c in CROPS if c["id"] != "other"], types=TYPES)


@app.route("/library/<disease_id>")
def disease_detail(disease_id):
    d = DISEASE_BY_ID.get(disease_id)
    if not d:
        abort(404)
    mine = set(d["symptoms"])
    related = sorted((o for o in DISEASES if o["id"] != d["id"]),
                     key=lambda o: len(mine & set(o["symptoms"])) / len(mine | set(o["symptoms"])), reverse=True)[:3]
    sym = {s["id"]: s for s in SYMPTOMS}
    symptoms = [dict(sym[s], weight=w) for s, w in sorted(d["symptoms"].items(), key=lambda kv: -kv[1])]
    crop_names = [c["name"] for c in CROPS if c["id"] in d["crops"]] or ["All crops"]
    stage_names = [s["name"] for s in STAGES if s["id"] in d["stages"]]
    weather_names = [w["name"] for w in WEATHER if w["id"] in d["weather"]]
    return render_template("disease.html", d=d, related=related, symptoms=symptoms, crop_names=crop_names,
                           stage_names=stage_names, weather_names=weather_names, type_text=TYPES[d["kind"]])


@app.route("/crops")
def crops():
    guides = []
    for c in CROPS:
        if c["id"] == "other":
            continue
        problems = _crop_diseases(c["id"])
        watch = [{"stage": s, "items": [d for d in problems if s["id"] in d["stages"]]} for s in STAGES]
        guides.append({"crop": c, "problems": problems, "watch": [w for w in watch if w["items"]]})
    return render_template("crops.html", guides=guides)


@app.route("/history")
def history():
    return render_template("history.html", reports=db.list_reports(), stats=db.stats())


@app.route("/history/clear", methods=["POST"])
def history_clear():
    db.clear_reports()
    return redirect(url_for("history"))


@app.route("/about")
def about():
    return render_template("about.html", n_diseases=len(DISEASES), n_symptoms=len(SYMPTOMS))


@app.errorhandler(404)
def not_found(_):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
