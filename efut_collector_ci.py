#!/usr/bin/env python3
"""E-Futebol collector - runs in GitHub Actions every 5 minutes."""
import json, os, time, datetime, urllib.request

BASE = "https://www.bingoemcasa19.com/sb-app/api/sportsbook"
SPORT = "234"
DATA_DIR = "data"
LOG_FILE = os.path.join(DATA_DIR, "collector_log.jsonl")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
TIMEOUT = 25


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def http_json(url, method="GET", body=None, headers=None, retries=3, backoffs=(2, 5, 10)):
    h = {"User-Agent": UA, "Accept": "application/json"}
    if headers:
        h.update(headers)
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        h["Content-Type"] = "application/json"
    last_err = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, data=data, headers=h, method=method)
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            last_err = e
            if i < len(backoffs):
                time.sleep(backoffs[i])
    raise last_err


def authenticate():
    return http_json(BASE + "/v2/auth/anonymous", "POST", {},
                     retries=4, backoffs=(2, 5, 10, 20))["jwt"]


def fetch_events(jwt):
    d = http_json(f"{BASE}/v2/sportsdata/events?locale=br-pt&sportIds={SPORT}",
                  headers={"Authorization": "Bearer " + jwt}, retries=3)
    return d.get("Events") or d.get("events") or []


def compact(ev):
    home = away = None
    for p in ev.get("Participants", []):
        if p.get("VenueRole") == "Home":
            home = p
        elif p.get("VenueRole") == "Away":
            away = p
    stream = (ev.get("Metadata") or {}).get("StreamURL", "")
    ch = stream.rsplit("/", 1)[-1] if stream else ""
    sc = ev.get("Score") or {}
    lgs = ev.get("LiveGameState") or {}
    return {
        "id": ev.get("_id"),
        "ch": ch,
        "league": ev.get("LeagueName"),
        "name": ev.get("EventName"),
        "start": ev.get("StartEventDate"),
        "home": {"id": (home or {}).get("_id"), "name": (home or {}).get("Name")},
        "away": {"id": (away or {}).get("_id"), "name": (away or {}).get("Name")},
        "score": {"h": sc.get("HomeScore"), "a": sc.get("AwayScore")},
        "clock": lgs.get("GameTime"),
        "part": lgs.get("GamePart"),
        "clockRunning": lgs.get("ClockRunning"),
        "suspended": ev.get("IsSuspended"),
    }


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    try:
        jwt = authenticate()
    except Exception as e:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": now_iso(), "error": f"auth: {e}"}) + "\n")
        print(f"AUTH ERROR: {e}")
        return
    try:
        evs = fetch_events(jwt)
    except Exception as e:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": now_iso(), "error": f"events: {e}"}) + "\n")
        print(f"EVENTS ERROR: {e}")
        return
    rec = {"t": now_iso(), "n": len(evs), "events": [compact(e) for e in evs]}
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"OK: {len(evs)} events collected")


if __name__ == "__main__":
    main()
