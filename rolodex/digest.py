"""Build the Monday digest: who to congratulate and who has gone quiet."""
import os, json
from datetime import date, timedelta

QUIET_DAYS = {"close": 30, "normal": 90}
TEMPLATES = {
    "new_job": "Congrats on the new role at {company}, {first}! How are the first weeks going?",
    "promotion": "Congrats on the promotion, {first}! Well deserved.",
    "launch": "Just saw the launch, {first}. Huge. What was the hardest part?",
    "post": "Loved your post, {first}. It got me thinking.",
}

def _draft(update, person):
    first = person["name"].split()[0]
    tpl = TEMPLATES.get(update["kind"], "Saw your news, {first}. Congrats!")
    company = update["detail"].split(" at ")[-1] if " at " in update["detail"] else person["company"]
    return tpl.format(first=first, company=company)

def _claude_drafts(items):
    """Optional: let Claude write warmer one-liners. Needs ANTHROPIC_API_KEY."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key or not items:
        return None
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=key)
        msg = client.messages.create(
            model=os.environ.get("ROLODEX_MODEL", "claude-opus-5-6"),
            max_tokens=800,
            messages=[{"role": "user", "content":
                "Write one short, warm, specific LinkedIn message (max 25 words) for each item. "
                "Return a JSON list of strings in the same order.\n" + json.dumps(items)}],
        )
        return json.loads(msg.content[0].text)
    except Exception:
        return None

def build(con, today=None, since_days=7):
    today = date.fromisoformat(today) if today else date.today()
    since = (today - timedelta(days=since_days)).isoformat()
    wins = con.execute(
        """SELECT u.*, p.name, p.company, p.tier FROM updates u JOIN people p ON p.id=u.person_id
           WHERE u.seen_on >= ? AND p.tier != 'mute' ORDER BY p.tier='close' DESC, u.seen_on DESC""",
        (since,)).fetchall()
    quiet = []
    congratulating = {w["person_id"] for w in wins}
    for p in con.execute("SELECT * FROM people WHERE tier != 'mute'"):
        if p["id"] in congratulating:   # you're already reaching out this week
            continue
        last = p["last_contact"] or p["connected_on"]
        if not last:
            continue
        gap = (today - date.fromisoformat(last)).days
        if gap >= QUIET_DAYS.get(p["tier"], 90):
            quiet.append((p, gap))
    quiet.sort(key=lambda x: (x[0]["tier"] != "close", -x[1]))
    drafts = [_draft(w, w) for w in wins]
    better = _claude_drafts([{"name": w["name"], "news": w["detail"], "kind": w["kind"]} for w in wins])
    if better and len(better) == len(drafts):
        drafts = better
    return {"date": today.isoformat(), "wins": [dict(w) | {"draft": d} for w, d in zip(wins, drafts)],
            "quiet": [{"name": p["name"], "company": p["company"], "days": g, "tier": p["tier"]} for p, g in quiet[:5]]}

def to_markdown(d):
    out = [f"# Rolodex · week of {d['date']}", ""]
    out.append(f"## Congratulate ({len(d['wins'])})")
    for w in d["wins"]:
        out += [f"- **{w['name']}**: {w['detail']}", f"  > {w['draft']}"]
    if not d["wins"]:
        out.append("- Quiet week.")
    out += ["", f"## Gone quiet ({len(d['quiet'])})"]
    for q in d["quiet"]:
        out.append(f"- **{q['name']}** ({q['company']}): {q['days']} days since you last talked")
    return "\n".join(out) + "\n"
