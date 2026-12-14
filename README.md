<div align="center">

# 🌿 Crop Doctor

### Crop Disease and Pest Detection System

**Pick your crop, tick what you see, and get ranked likely causes, an action plan and prevention tips.**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)
![Status](https://img.shields.io/badge/status-active-2E7D4F)

[Features](#-features) · [Screenshots](#-screenshots) · [Quick start](#-quick-start) · [How it works](#-how-it-works) · [API](#-api) · [Extend it](#-extend-it) · [Roadmap](#-roadmap)

</div>

---

## 📖 About

Crop Doctor is a Flask web app that helps farmers and students spot crop problems early. You describe what you see in the field, and a rule-based engine matches your crop, symptoms, affected plant parts and field conditions against a library of diseases, pests, nutrient gaps and stresses.

You get a ranked list of likely problems, a **Today / This week / Next season** plan, simple field tests to confirm the cause, and a printable report.

> ⚠️ **It guides, it does not diagnose.** No pesticide names or doses are given on purpose. Always confirm with a local agriculture officer or Krishi Vigyan Kendra before using any chemical.

## ✨ Features

| Area | What you get |
|---|---|
| 🩺 **Diagnose wizard** | 5 steps: crop, growth stage and plant part, symptoms (searchable), field context, review |
| 📊 **Smart report** | Urgency meter with reasons, ranked likely problems with match strength, symptom breakdown, action plan, prevention |
| 🌾 **Crop guides** | 8 crops with illustrations, quick facts, growth-stage timeline, nutrition tips, seasonal calendar, tick-off checklist |
| 📚 **Problem library** | 30 diseases, pests, deficiencies and stresses. Search, filter by type or crop, and open signs, causes, how to confirm, what to do, prevention |
| 📅 **Seasonal calendar** | Sowing, growing and harvest bars per crop, plus month-by-month field watch |
| 🛡️ **IPM guide** | Prevent, scout, identify, act gently, chemicals last. Scouting how-to, safe spraying do and don't |
| 🕘 **History** | Past checks saved in your browser only, reopen or delete any time |
| 🖨️ **Print and share** | Clean print layout and one-click copy summary |
| 📱 **Responsive and accessible** | Mobile menu, keyboard-friendly tabs, focus styles, reduced-motion support |

**Crops covered:** Tomato · Cotton · Rice · Wheat · Maize · Potato · Sugarcane · Chilli, plus an "Other crop" option for general advice.

## 🖼️ Screenshots

> Add your own images to `docs/screenshots/` and they will show up here.

| Home | Diagnose wizard |
|---|---|
| ![Home](docs/screenshots/home.png) | ![Wizard](docs/screenshots/wizard.png) |
| **Report** | **Crop guide** |
| ![Report](docs/screenshots/report.png) | ![Crop guide](docs/screenshots/crop.png) |

## 🚀 Quick start

```bash
# 1. Clone
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>

# 2. (Recommended) create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install
pip install -r requirements.txt

# 4. Run
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

<details>
<summary><b>Run in PyCharm</b></summary>

1. File > Open > select the project folder.
2. Settings > Project > Python Interpreter > Add Interpreter > Add Local Interpreter > Virtualenv Environment > OK.
3. In the terminal run `pip install -r requirements.txt`.
4. Right-click `app.py` > Run 'app'.

</details>

## 🧠 How it works

```
Crop + stage + plant parts + symptoms + conditions + spread + speed
                         │
                         ▼
        ┌──────────────────────────────────┐
        │  knowledge.analyze()             │
        │  1. Symptom advice (crop-aware)  │
        │  2. Symptom combo patterns       │
        │  3. Score every library problem  │
        │  4. Adjust urgency by context    │
        │  5. Build the 3-part action plan │
        └──────────────────────────────────┘
                         │
                         ▼
     JSON report → tabs: Overview · Likely problems ·
                   Symptom details · Action plan · Prevention
```

**Scoring** for each library problem combines: symptoms matched (and how much of the problem they explain), a bonus when the problem is specific to your crop, a bonus for matching weather or field conditions, plant-part overlap, and fast-spreading problems across a whole field. The result is shown as **Strong**, **Good** or **Possible** match, with the reason.

**Urgency** starts from symptom severity, then rises for high-concern combinations, a strong high-severity match, most of the field affected, or a problem getting worse. It falls when only a few plants are affected and it is not changing.

## 🗂️ Project structure

```
crop_doctor/
├── app.py                 Flask routes and JSON API
├── knowledge.py           Symptoms, combos and the scoring engine
├── crops_data.py          Crop catalogue, stages, calendar, month alerts
├── issues_data.py         Disease / pest / nutrient / stress library
├── requirements.txt
├── templates/
│   ├── base.html          Layout, nav, footer
│   ├── index.html         Home
│   ├── diagnose.html      Wizard and report
│   ├── crops.html         Crop list
│   ├── crop_detail.html   Crop guide (tabs)
│   ├── library.html       Problem library
│   ├── calendar.html      Seasonal calendar
│   ├── guide.html         IPM guide
│   ├── help.html          Helpline, FAQ, glossary
│   └── 404.html
└── static/
    ├── css/style.css
    ├── js/common.js       Nav, tabs, filters, checklist
    ├── js/diagnose.js     Wizard, report, history
    └── img/               Favicon and crop illustrations (SVG)
```

## 🔌 API

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/analyze` | Run a diagnosis and return the full report |
| `GET` | `/api/issues?crop=&kind=&q=` | Search the problem library |
| `GET` | `/api/crops` | List crops with basic facts |

<details>
<summary><b>Example request</b></summary>

```bash
curl -X POST http://127.0.0.1:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "crop": "tomato",
    "stage": "vegetative",
    "parts": ["leaf"],
    "symptoms": ["curled_leaves", "sticky_leaves", "yellow_leaves"],
    "conditions": ["hot_dry"],
    "spread": "patches",
    "progress": "growing"
  }'
```

Returns `urgency`, `reasons`, ranked `issues`, per-symptom `findings`, and a `plan` with `today`, `week` and `next`.

</details>

## 🧩 Extend it

- **Add a crop:** add an entry in `crops_data.py` and an illustration at `static/img/crops/<id>.svg`. It appears on every page, including the calendar.
- **Add a problem:** add one `_i(...)` entry in `issues_data.py`, listing its crops, symptoms and triggers.
- **Add a symptom:** add it to `SYMPTOMS` in `knowledge.py` with its plant parts.
- **Change the helpline:** edit `HELPLINE_NAME` and `HELPLINE_NUMBER` in `app.py`.

## 🛣️ Roadmap

- [ ] Photo upload with an image-classification model
- [ ] Hindi and regional language support
- [ ] Live weather and location-based alerts
- [ ] PDF export of reports
- [ ] Dark mode
- [ ] More crops (onion, soybean, groundnut, banana)
- [ ] Offline support (PWA)

## 🤝 Contributing

Contributions are welcome. Fork the repo, create a branch, make your change, and open a pull request. Agronomy content should be reviewed by a qualified expert before it is merged.

## 📄 Disclaimer

Crop Doctor is an educational decision-support tool. It gives general guidance from a rule-based system, cannot confirm a diagnosis, and does not replace an expert visiting your field. Confirm with a local agriculture officer or Krishi Vigyan Kendra before using any chemical.

Helpline used in the app: **Kisan Call Centre, 1800-180-1551** (India).

---

<div align="center">

Made with 🌱 for healthier crops.

</div>
