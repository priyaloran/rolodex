import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS people (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  url TEXT UNIQUE,
  company TEXT,
  position TEXT,
  connected_on TEXT,
  last_contact TEXT,
  tier TEXT DEFAULT 'normal'          -- 'close', 'normal' or 'mute'
);
CREATE TABLE IF NOT EXISTS updates (
  id INTEGER PRIMARY KEY,
  person_id INTEGER REFERENCES people(id),
  kind TEXT,                          -- new_job, promotion, launch, post, other
  detail TEXT,
  seen_on TEXT,
  UNIQUE(person_id, kind, detail)
);
CREATE TABLE IF NOT EXISTS touches (
  id INTEGER PRIMARY KEY,
  person_id INTEGER REFERENCES people(id),
  on_date TEXT,
  note TEXT
);
"""

def connect(path="rolodex.db"):
    con = sqlite3.connect(Path(path))
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con
