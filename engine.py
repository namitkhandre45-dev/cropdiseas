"""Diagnosis engine: weighted symptom matching plus crop, stage, weather and rain bonuses."""
from data import CROPS, DISEASES, SYMPTOMS, SPREAD, STAGES, WEATHER

SEV = {"low": 1, "medium": 2, "high": 3}
SEV_NAME = {1: "low", 2: "medium", 3: "high"}
URGENCY_TEXT = {
    "low": "Not urgent. Recheck in a few days and correct the cause.",
    "medium": "Inspect your field soon and begin the actions below.",
    "high": "Act quickly. This problem can spread fast or cause serious loss.",
}
SYMPTOM_LABEL = {s["id"]: s["label"] for s in SYMPTOMS}
DISEASE_BY_ID = {d["id"]: d for d in DISEASES}


def _name(items, item_id):
    return next((i["name"] for i in items if i["id"] == item_id), item_id)


def diagnose(crop, stage, symptoms, weather, rain, spreading, image_for):
    crop_obj = next((c for c in CROPS if c["id"] == crop), None)
    if crop_obj is None:
        raise ValueError("Please choose a crop.")
    chosen = [s for s in dict.fromkeys(symptoms) if s in SYMPTOM_LABEL]
    if not chosen:
        raise ValueError("Please select at least one symptom.")
    selected = set(chosen)
    crop_name = crop_obj["name"]

    scored = []
    for d in DISEASES:
        w = d["symptoms"]
        total = sum(w.values())
        matched = [s for s in w if s in selected]
        mw = sum(w[s] for s in matched)
        if mw == 0:
            continue
        score = mw * 0.6 + (mw / total) * 4
        reasons = [f"Matches: {SYMPTOM_LABEL[s].lower()}" for s in matched]
        if d["crops"] and crop in d["crops"]:
            score += 2
            reasons.append(f"Known problem in {crop_name.lower()}")
        elif d["crops"] and crop != "other":
            score *= 0.35
        if stage in d["stages"]:
            score += 0.8
            reasons.append(f"Common at the {_name(STAGES, stage).lower()} stage")
        if weather in d["weather"]:
            score += 1
            reasons.append(f"Fits {_name(WEATHER, weather).lower()} weather")
        if rain and d["rain"]:
            score += 0.8
            reasons.append("Often follows recent rain")
        unmatched = len(selected) - len(matched)
        score -= min(1.2, 0.3 * unmatched)
        ideal = total * 0.6 + 4 + 2 + 0.8 + 1 + 0.8
        pct = max(1, min(99, round(score / ideal * 100)))
        scored.append((pct, d, matched, reasons))

    scored.sort(key=lambda t: t[0], reverse=True)
    scored = [t for t in scored if t[0] >= 12][:5]

    matches = []
    for pct, d, matched, reasons in scored:
        matches.append({
            "id": d["id"], "name": d["name"], "kind": d["kind"], "severity": d["severity"], "percent": pct,
            "summary": d["summary"], "image": image_for(d["id"], d["visual"]),
            "matched": [SYMPTOM_LABEL[s] for s in matched], "reasons": reasons,
            "tell_apart": d["tell_apart"],
        })

    result = {
        "crop": crop_name, "stage": _name(STAGES, stage), "weather": _name(WEATHER, weather),
        "spreading": _name(SPREAD, spreading), "rain": bool(rain),
        "symptoms": [SYMPTOM_LABEL[s] for s in chosen], "matches": matches,
    }
    if not matches:
        result.update(urgency="medium", urgency_text="No strong match found. Please get the plants checked in person.",
                      confidence="none", plan=None, top=None)
        return result

    top = scored[0][1]
    top_pct = scored[0][0]
    u = SEV[top["severity"]] + (1 if spreading == "whole" else 0)
    u = min(3, u)
    urgency = SEV_NAME[u]
    confidence = "strong" if top_pct >= 70 else "moderate" if top_pct >= 45 else "weak"

    cultural = top["cultural"]
    today = cultural[:2] + (["Mark the affected patches and keep tools and people from spreading it"] if spreading != "few" else [])
    week = cultural[2:] + top["biological"] + top["chemical"]
    result.update(
        urgency=urgency, urgency_text=URGENCY_TEXT[urgency], confidence=confidence,
        top={"id": top["id"], "name": top["name"], "percent": top_pct},
        plan={"today": today, "week": week, "season": top["prevention"]},
        expert=(confidence == "weak" or u == 3),
    )
    return result
