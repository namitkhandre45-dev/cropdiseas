"""Tiny SQLite store for saved reports (created automatically in instance/history.db)."""
import json
import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "instance", "history.db")


def _conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT NOT NULL, crop TEXT NOT NULL,
            top_name TEXT, top_id TEXT, percent INTEGER, urgency TEXT, symptoms TEXT)""")


def add_report(result):
    top = result.get("top") or {}
    with _conn() as c:
        c.execute("INSERT INTO reports (created, crop, top_name, top_id, percent, urgency, symptoms) VALUES (?,?,?,?,?,?,?)",
                  (datetime.now().strftime("%Y-%m-%d %H:%M"), result["crop"], top.get("name"), top.get("id"),
                   top.get("percent"), result["urgency"], json.dumps(result["symptoms"])))


def list_reports(limit=100):
    with _conn() as c:
        rows = c.execute("SELECT * FROM reports ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["symptoms"] = json.loads(d["symptoms"] or "[]")
        out.append(d)
    return out


def stats():
    with _conn() as c:
        total = c.execute("SELECT COUNT(*) FROM reports").fetchone()[0]
        by_problem = c.execute("SELECT top_name AS label, COUNT(*) AS n FROM reports WHERE top_name IS NOT NULL "
                               "GROUP BY top_name ORDER BY n DESC LIMIT 6").fetchall()
        by_crop = c.execute("SELECT crop AS label, COUNT(*) AS n FROM reports GROUP BY crop ORDER BY n DESC").fetchall()
        by_urgency = c.execute("SELECT urgency AS label, COUNT(*) AS n FROM reports GROUP BY urgency").fetchall()
    return {"total": total, "by_problem": [dict(r) for r in by_problem],
            "by_crop": [dict(r) for r in by_crop], "by_urgency": [dict(r) for r in by_urgency]}


def clear_reports():
    with _conn() as c:
        c.execute("DELETE FROM reports")
