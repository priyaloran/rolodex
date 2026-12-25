import argparse, json
from . import db, seed, watch, digest

def main(argv=None):
    ap = argparse.ArgumentParser(prog="rolodex")
    ap.add_argument("--db", default="rolodex.db")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("seed"); s.add_argument("csv")
    w = sub.add_parser("watch"); w.add_argument("csv"); w.add_argument("--updates"); w.add_argument("--today")
    t = sub.add_parser("touch"); t.add_argument("name"); t.add_argument("--date"); t.add_argument("--note", default="")
    c = sub.add_parser("tier"); c.add_argument("name"); c.add_argument("tier", choices=["close", "normal", "mute"])
    g = sub.add_parser("digest"); g.add_argument("--today"); g.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    con = db.connect(a.db)
    if a.cmd == "seed":
        print(f"Imported {seed.seed(con, a.csv)} connections")
    elif a.cmd == "watch":
        for name, kind, detail in watch.diff_export(con, a.csv, a.today):
            print(f"{kind:10} {name}: {detail}")
        if a.updates:
            print(f"Added {watch.add_updates(con, a.updates, a.today)} manual updates")
    elif a.cmd == "touch":
        watch.touch(con, a.name, a.date, a.note); print(f"Logged a touch with {a.name}")
    elif a.cmd == "tier":
        con.execute("UPDATE people SET tier=? WHERE name=?", (a.tier, a.name)); con.commit()
    elif a.cmd == "digest":
        d = digest.build(con, a.today)
        print(json.dumps(d, indent=2) if a.json else digest.to_markdown(d))

if __name__ == "__main__":
    main()
