"""Record what changed. LinkedIn has no public API for this, so Rolodex diffs
each fresh Connections.csv export against the database (job and title changes),
and also reads a small updates file you can paste news into."""
import csv
from datetime import date
from .seed import _rows

def diff_export(con, path, today=None):
    today = today or date.today().isoformat()
    found = []
    for r in _rows(path):
        p = con.execute("SELECT * FROM people WHERE url=?", (r.get("URL"),)).fetchone()
        if not p:
            continue
        company, position = (r.get("Company") or "").strip(), (r.get("Position") or "").strip()
        kind = None
        if company and company != (p["company"] or ""):
            kind, detail = "new_job", f"{position} at {company}"
        elif position and position != (p["position"] or ""):
            kind, detail = "promotion", f"{position} at {company or p['company']}"
        if kind:
            con.execute("INSERT OR IGNORE INTO updates(person_id,kind,detail,seen_on) VALUES(?,?,?,?)",
                        (p["id"], kind, detail, today))
            con.execute("UPDATE people SET company=?, position=? WHERE id=?", (company, position, p["id"]))
            found.append((p["name"], kind, detail))
    con.commit()
    return found

def add_updates(con, path, today=None):
    """CSV with columns: name, kind, detail"""
    today = today or date.today().isoformat()
    n = 0
    for r in csv.DictReader(open(path, encoding="utf-8")):
        p = con.execute("SELECT id FROM people WHERE name=?", (r["name"].strip(),)).fetchone()
        if p:
            con.execute("INSERT OR IGNORE INTO updates(person_id,kind,detail,seen_on) VALUES(?,?,?,?)",
                        (p["id"], r["kind"].strip(), r["detail"].strip(), today))
            n += 1
    con.commit()
    return n

def touch(con, name, on_date=None, note=""):
    on_date = on_date or date.today().isoformat()
    p = con.execute("SELECT id FROM people WHERE name=?", (name,)).fetchone()
    if not p:
        raise SystemExit(f"No one named {name!r}")
    con.execute("INSERT INTO touches(person_id,on_date,note) VALUES(?,?,?)", (p["id"], on_date, note))
    con.execute("UPDATE people SET last_contact=? WHERE id=?", (on_date, p["id"]))
    con.commit()
