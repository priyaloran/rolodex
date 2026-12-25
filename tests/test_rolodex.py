from pathlib import Path
from rolodex import db, seed, watch, digest

S = Path(__file__).parent.parent / "sample"

def test_weekly_digest(tmp_path):
    con = db.connect(tmp_path / "r.db")
    assert seed.seed(con, S / "Connections_oct.csv") == 8
    watch.touch(con, "Maya Chen", "2026-12-01")
    found = watch.diff_export(con, S / "Connections_dec.csv", "2026-12-21")
    assert {k for _, k, _ in found} == {"promotion", "new_job"}
    watch.add_updates(con, S / "updates.csv", "2026-12-21")
    d = digest.build(con, "2026-12-21")
    assert [w["name"] for w in d["wins"]] == ["Maya Chen", "Sam Okafor", "Diego Santos"]
    assert "Maya Chen" not in [q["name"] for q in d["quiet"]]

def test_close_contacts_go_quiet_sooner(tmp_path):
    con = db.connect(tmp_path / "r.db")
    seed.seed(con, S / "Connections_oct.csv")
    con.execute("UPDATE people SET tier='close' WHERE name='Theo Park'")
    watch.touch(con, "Theo Park", "2026-11-01")
    d = digest.build(con, "2026-12-21")
    assert d["quiet"][0]["name"] == "Theo Park"
