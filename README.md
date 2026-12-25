# Rolodex

A weekly digest that keeps your network warm. Every Monday it tells you who to congratulate, with a ready-to-send note for each win, and who you haven't talked to in too long.

LinkedIn has no public API for connection news, so Rolodex works from the data you already own:

1. **Seed:** load LinkedIn's `Connections.csv` export (Settings > Data privacy > Get a copy of your data) into a local SQLite database.
2. **Watch:** load a newer export, and Rolodex spots job changes and promotions by comparing it to the last one. You can also paste other news (launches, posts) into a small CSV.
3. **Touch:** log each time you reach out, so Rolodex knows how long it's been.
4. **Digest:** get the Monday list. Close friends go quiet after 30 days and everyone else after 90. Muted people never show up.

## Run it

```bash
pip install -e .            # add [ai] for Claude-written notes
rolodex seed Connections.csv
rolodex tier "Theo Park" close
rolodex touch "Maya Chen" --note "coffee"
rolodex watch Connections_new.csv --updates news.csv
rolodex digest              # Markdown; --json for the raw data
```

Set `ANTHROPIC_API_KEY` to have Claude write warmer one-line notes; without it, Rolodex uses built-in templates. Put `rolodex digest` in a Monday cron job to get it every week.

## Try it with sample data

The `sample/` folder has a made-up network of eight people and two exports two months apart:

```bash
rolodex --db /tmp/demo.db seed sample/Connections_oct.csv
rolodex --db /tmp/demo.db watch sample/Connections_dec.csv --updates sample/updates.csv --today 2026-12-21
rolodex --db /tmp/demo.db digest --today 2026-12-21
```

## Tests

```bash
python -m pytest
```

Your real exports and the database stay on your machine and are ignored by git.
