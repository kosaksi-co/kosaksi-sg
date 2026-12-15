#!/bin/bash
# Real-internet check: synopsis, facts and poster choices for a mix of games (writes tools/info-check.txt).
cd "$(dirname "$0")/.."
python3 - <<'PY' 2>&1 | tee tools/info-check.txt
import time, games_db
for q in ["gta 5", "bgmi", "zelda tears of the kingdom", "elden ring", "free fire", "pokemon scarlet", "minecraft"]:
    t = time.time()
    g = games_db.search(q)[0][0]
    i = games_db.game_info(g)
    items, err = games_db.art_for(g)
    posters = [x for x in items if x["kind"] in ("official", "poster", "community")]
    regional = [x["source"] for x in items if x["source"].endswith(" cover")]
    print("%-28s %4.1fs | %s | dev: %s | synopsis from %s: %s..." % (g["name"][:28], time.time() - t, i.get("year"),
          ", ".join(i["developers"][:2]) or "-", i["source"] or "-", i["synopsis"][:70].replace("\n", " ")))
    print("%30s posters: %d (other countries: %s) %s" % ("", len(posters), ", ".join(regional) or "none", err or ""))
PY
