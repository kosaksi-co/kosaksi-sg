"""Playtime stats from the play journal: this week, all time, per game, streaks, longest session, when you play."""
import time

DAY = 86400
TIMES = [("Morning", 5, 12), ("Afternoon", 12, 17), ("Evening", 17, 22), ("Night", 22, 29)]   # 29 = 5 am next day


def _midnight(ts, local=time.localtime):
    t = local(ts)
    return time.mktime((t.tm_year, t.tm_mon, t.tm_mday, 0, 0, 0, 0, 0, -1))


def _split_by_day(s, local=time.localtime):
    """A session's seconds per local day (a session past midnight counts on both days)."""
    out, t, end = {}, float(s["start"]), float(s["start"]) + s["secs"]
    while t < end:
        day = _midnight(t, local)
        nxt = _midnight(day + DAY + 3600, local)        # +1h copes with daylight-saving days
        piece = min(end, nxt) - t
        out[day] = out.get(day, 0) + piece
        t += piece
    return out


def playtime(sessions, library=(), now=None, local=time.localtime):
    now = time.time() if now is None else now
    if not sessions:
        return {"empty": True}
    posters = {}
    for g in library or ():
        posters[g.get("uid")] = g.get("poster")
        posters.setdefault(g.get("name"), g.get("poster"))
    today = _midnight(now, local)
    days = {}
    games = {}
    slots = {name: 0 for name, _, _ in TIMES}
    for s in sessions:
        for d, secs in _split_by_day(s, local).items():
            days[d] = days.get(d, 0) + secs
        key = s.get("uid") or s.get("name")
        g = games.setdefault(key, {"uid": s.get("uid"), "name": s.get("name") or key, "secs": 0, "sessions": 0,
                                   "last": 0, "week": 0})
        g["secs"] += s["secs"]
        g["sessions"] += 1
        g["last"] = max(g["last"], s["start"] + s["secs"])
        for d, secs in _split_by_day(s, local).items():
            if d > today - 7 * DAY + 3600:
                g["week"] += secs
        # when you play: in 15-minute steps
        t = s["start"]
        while t < s["start"] + s["secs"]:
            step = min(900, s["start"] + s["secs"] - t)
            h = local(t).tm_hour
            h = h + 24 if h < 5 else h
            for name, a, b in TIMES:
                if a <= h < b:
                    slots[name] += step
            t += step
    # the last 7 days, oldest first
    week = []
    for i in range(6, -1, -1):
        d = _midnight(today - i * DAY + 3600, local)
        week.append({"day": int(d), "label": time.strftime("%a", local(d)), "secs": int(days.get(d, 0)),
                     "today": i == 0})
    # streaks: days in a row with some play
    played = sorted(d for d, secs in days.items() if secs >= 60)
    best = run = 0
    prev = None
    for d in played:
        run = run + 1 if prev is not None and abs(d - prev - DAY) < 4000 else 1
        best = max(best, run)
        prev = d
    current = 0
    d = today if days.get(today, 0) >= 60 else _midnight(today - DAY + 3600, local)
    while days.get(d, 0) >= 60:
        current += 1
        d = _midnight(d - DAY + 3600, local)
    longest = max(sessions, key=lambda s: s["secs"])
    total = sum(s["secs"] for s in sessions)
    ranked = sorted(games.values(), key=lambda g: -g["secs"])
    for g in ranked:
        g["poster"] = posters.get(g["uid"]) or posters.get(g["name"])
        g["share"] = round(g["secs"] / total, 4)
        g["secs"], g["week"] = int(g["secs"]), int(g["week"])
    return {
        "empty": False,
        "total": int(total), "sessions": len(sessions), "avg": int(total / len(sessions)),
        "week_total": int(sum(w["secs"] for w in week)), "week": week,
        "longest": {"name": longest.get("name"), "secs": int(longest["secs"]), "start": int(longest["start"])},
        "streak": {"current": current, "best": best},
        "games": ranked[:30],
        "when": [{"name": n, "secs": int(slots[n])} for n, _, _ in TIMES],
        "since": int(min(s["start"] for s in sessions)),
    }
