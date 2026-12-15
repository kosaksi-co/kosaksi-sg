#!/bin/bash
# Searches a mix of PC, console and mobile games against the real databases and writes what it found.
cd "$(dirname "$0")/.."
python3 - <<'PY' 2>&1 | tee tools/search-check.txt
import time, games_db
for q in ["bgmi", "gta6", "gta 6", "valorent", "spiderman 2", "pubg mobile", "BGMI", "Free Fire", "gta 5", "Grand Theft Auto VI", "Zelda Tears of the Kingdom", "Mario Kart 8",
          "God of War Ragnarok", "Spider-Man 2", "Clash of Clans", "Genshin Impact", "Valorant", "Pokemon Scarlet",
          "Halo Infinite", "minecraft", "Among Us", "subway surfers", "Call of Duty Mobile", "Gran Turismo 7"]:
    t = time.time()
    r, e = games_db.search(q, "")
    top = r[0] if r else {}
    print("%-28s %4.1fs  %-45s %-10s %s | %s  %s" % (q, time.time() - t, top.get("name", "-")[:45], top.get("source", ""),
          top.get("year", ""), ", ".join(top.get("platforms", [])[:5]), "cover" if top.get("poster") else "NO COVER"), e or "")
PY
