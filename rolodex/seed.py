"""Import LinkedIn's Connections.csv export (Settings > Data privacy > Get a copy of your data)."""
import csv, io
from datetime import datetime

def _rows(path):
    text = open(path, encoding="utf-8-sig").read()
    lines = text.splitlines()
    # LinkedIn puts a few "Notes:" lines above the real header
    start = next(i for i, l in enumerate(lines) if l.startswith("First Name"))
    return csv.DictReader(io.StringIO("\n".join(lines[start:])))

def _date(s):
    for fmt in ("%d %b %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s.strip(), fmt).date().isoformat()
        except ValueError:
            pass
    return None

def seed(con, path):
    n = 0
    for r in _rows(path):
        name = f"{r.get('First Name','').strip()} {r.get('Last Name','').strip()}".strip()
        if not name:
            continue
        con.execute(
            """INSERT INTO people(name,url,company,position,connected_on)
               VALUES(?,?,?,?,?)
               ON CONFLICT(url) DO UPDATE SET company=excluded.company, position=excluded.position""",
            (name, r.get("URL"), r.get("Company"), r.get("Position"), _date(r.get("Connected On", ""))),
        )
        n += 1
    con.commit()
    return n
