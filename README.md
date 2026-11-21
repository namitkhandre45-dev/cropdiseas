# Crop Doctor Pro

Flask web app for crop disease and pest diagnosis, with 19 diseases/pests, 20 illustrated
symptoms, a 5-step diagnosis wizard, a disease library, crop guides and saved reports.

## Run on a Mac (PyCharm Terminal)
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python app.py
Open http://127.0.0.1:5000  (if port 5000 is busy, change the last line of app.py to app.run(debug=True, port=5001))

Next time, only:  source .venv/bin/activate  then  python app.py

## Pages
- /            Home (month tips, how it works, featured problems, crops, FAQ)
- /diagnose    5-step wizard and ranked report with action plan
- /library     Searchable, filterable list of all problems
- /library/<id> Detail page: overview, identify, causes, management, prevention, look-alikes
- /crops       Crop guides with watch list by growth stage
- /history     Saved reports and simple charts
- /about       How the engine works (useful for your viva)

## Files
- app.py            Flask routes
- engine.py         Scoring and ranking logic
- data.py           All content: edit here to add crops, symptoms, diseases
- illustrations.py  Draws the SVG illustrations
- db.py             SQLite history (instance/history.db, created automatically)
- templates/        HTML pages
- static/           CSS, JS, and static/img for optional real photos
