import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(os.getenv("OPENEVAL_DB", Path(__file__).resolve().parents[1] / "openeval.db"))


def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS datasets (
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, description TEXT NOT NULL,
          created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS examples (
          id INTEGER PRIMARY KEY AUTOINCREMENT, dataset_id INTEGER NOT NULL REFERENCES datasets(id) ON DELETE CASCADE,
          prompt TEXT NOT NULL, expected TEXT NOT NULL, required_terms TEXT NOT NULL,
          reference_context TEXT, metadata TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS runs (
          id INTEGER PRIMARY KEY AUTOINCREMENT, dataset_id INTEGER NOT NULL REFERENCES datasets(id),
          model_name TEXT NOT NULL, overall_score REAL NOT NULL, example_count INTEGER NOT NULL,
          results TEXT NOT NULL, created_at TEXT NOT NULL
        );
        PRAGMA foreign_keys=ON;
        """)


def now():
    return datetime.now(timezone.utc).isoformat()


def add_dataset(name, description):
    with connect() as con:
        cur = con.execute("INSERT INTO datasets(name,description,created_at) VALUES(?,?,?)", (name, description, now()))
        row = con.execute("SELECT * FROM datasets WHERE id=?", (cur.lastrowid,)).fetchone()
        return dict(row)


def list_datasets():
    with connect() as con:
        return [dict(r) for r in con.execute("SELECT * FROM datasets ORDER BY id DESC")]


def get_dataset(dataset_id):
    with connect() as con:
        row = con.execute("SELECT * FROM datasets WHERE id=?", (dataset_id,)).fetchone()
        if not row: return None
        data = dict(row)
        data["examples"] = [dict(r) for r in con.execute("SELECT * FROM examples WHERE dataset_id=? ORDER BY id", (dataset_id,))]
        for ex in data["examples"]:
            ex["required_terms"] = json.loads(ex.pop("required_terms"))
            ex["metadata"] = json.loads(ex.pop("metadata"))
        return data


def add_example(dataset_id, item):
    with connect() as con:
        cur = con.execute("INSERT INTO examples(dataset_id,prompt,expected,required_terms,reference_context,metadata) VALUES(?,?,?,?,?,?)",
          (dataset_id, item.prompt, item.expected, json.dumps(item.required_terms), item.reference_context, json.dumps(item.metadata)))
        return cur.lastrowid


def add_run(dataset_id, model_name, score, count, results):
    with connect() as con:
        cur = con.execute("INSERT INTO runs(dataset_id,model_name,overall_score,example_count,results,created_at) VALUES(?,?,?,?,?,?)",
          (dataset_id, model_name, score, count, json.dumps(results), now()))
        return cur.lastrowid


def list_runs():
    with connect() as con:
        return [dict(r) for r in con.execute("SELECT id,dataset_id,model_name,overall_score,example_count,created_at FROM runs ORDER BY id DESC")]


def get_run(run_id):
    with connect() as con:
        row = con.execute("SELECT * FROM runs WHERE id=?", (run_id,)).fetchone()
        if not row: return None
        data = dict(row); data["results"] = json.loads(data["results"]); return data
