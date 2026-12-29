"""Fetch Premier League results from football-data.org and write season.json for the Matchweek TV app.

The key comes from the FOOTBALL_DATA_KEY secret. Never write it in this repository.
If anything looks wrong the script stops and the last good season.json stays in place.
"""
import json, os, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone

URL = os.environ.get("FEED_URL", "https://api.football-data.org/v4/competitions/PL/matches")
OUT = "season.json"

# football-data.org club name (without FC / AFC) -> code used in the app. Update each summer.
CLUBS = {
    "Arsenal": "ARS", "Aston Villa": "AVL", "Bournemouth": "BOU", "Brentford": "BRE",
    "Brighton & Hove Albion": "BRI", "Chelsea": "CFC", "Coventry City": "COV", "Crystal Palace": "CRY",
    "Everton": "EVE", "Fulham": "FUL", "Hull City": "HUL", "Ipswich Town": "IPS", "Leeds United": "LEE",
    "Liverpool": "LIV", "Manchester City": "MCI", "Manchester United": "MUN", "Newcastle United": "NEW",
    "Nottingham Forest": "NFO", "Sunderland": "SUN", "Tottenham Hotspur": "TOT",
}


def stop(why):
    sys.exit("STOPPED, season.json not changed: " + why)


def code(team):
    name = " ".join(w for w in (team.get("name") or "").split() if w not in ("FC", "AFC"))
    if name not in CLUBS:
        stop("unknown club %r. Add it to CLUBS (and to the app)." % team.get("name"))
    return CLUBS[name]


def fetch():
    key = os.environ.get("FOOTBALL_DATA_KEY", "").strip()
    if not key:
        stop("the FOOTBALL_DATA_KEY secret is missing.")
    for attempt in range(3):
        try:
            req = urllib.request.Request(URL, headers={"X-Auth-Token": key})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403):
                stop("football-data.org refused the key (HTTP %d)." % e.code)
            err = "HTTP %d" % e.code
        except (urllib.error.URLError, TimeoutError, ValueError) as e:
            err = str(e)
        time.sleep(int(os.environ.get("RETRY_WAIT", "20")))
    stop("no answer from football-data.org (%s)." % err)


def build(data):
    games, fixtures = [], []
    for m in data.get("matches", []):
        week, home, away = m["matchday"], code(m["homeTeam"]), code(m["awayTeam"])
        full = (m.get("score") or {}).get("fullTime") or {}
        if m["status"] in ("FINISHED", "AWARDED"):
            if not isinstance(full.get("home"), int) or not isinstance(full.get("away"), int):
                stop("%s v %s is finished but has no score." % (home, away))
            games.append([week, home, full["home"], full["away"], away, m["utcDate"]])
        elif m["status"] != "CANCELLED":
            fixtures.append([week, home, away, m["utcDate"]])
    total = len(games) + len(fixtures)
    if total != 380:
        stop("expected 380 matches, got %d." % total)
    if len({(g[1], g[4]) for g in games} | {(f[1], f[2]) for f in fixtures}) != 380:
        stop("the same match appears twice.")
    games.sort()
    fixtures.sort(key=lambda f: (f[3], f[1]))
    season = (data["matches"][0].get("season") or {}).get("startDate", "")[:4]
    return {"v": 1, "season": season, "games": games, "fixtures": fixtures}


def main():
    new = build(fetch())
    try:
        with open(OUT, encoding="utf-8") as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {}
    if old.get("season") == new["season"]:
        if all(old.get(k) == new[k] for k in ("games", "fixtures")):
            print("Nothing new: %d results." % len(new["games"]))
            return
        if len(new["games"]) < len(old.get("games", [])) - 2:
            stop("results went down from %d to %d." % (len(old["games"]), len(new["games"])))
    new["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(new, f, separators=(",", ":"))
        f.write("\n")
    print("Saved %d results and %d fixtures." % (len(new["games"]), len(new["fixtures"])))


if __name__ == "__main__":
    main()
