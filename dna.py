"""Character DNA: which video game character you are, from how you play.

Reads the play journal and works out five traits (0-100):
  grit        long, focused sessions
  loyalty     how much of your time goes to your favourite game
  curiosity   how many different games and kinds of games you play
  night       how much you play late at night
  dedication  how many hours you've put in overall
plus the kinds of games you play (open world, shooters, sports...). Each character has the kinds of games
they live in and the traits they're known for; the closest one is your match. The reasons and your story
arc are written from your own numbers.
"""
import math
import re
import time

READY_MINUTES = 60          # DNA forms after an hour of play
ARC_HOURS = [0, 10, 40, 120]

TRAITS = {
    "grit":       "Grit",
    "loyalty":    "Loyalty",
    "curiosity":  "Curiosity",
    "night":      "Night owl",
    "dedication": "Dedication",
}

# kinds of games, found in the genre names from Wikidata / Steam / RAWG
GENRE_WORDS = [
    ("open",      r"open[- ]world"),
    ("sandbox",   r"sandbox"),
    ("rpg",       r"role[- ]playing|\brpg\b"),
    ("shooter",   r"shooter|battle royale|\bfps\b|first-person|tactical"),
    ("sports",    r"sport|football|soccer|cricket|basketball|tennis|golf"),
    ("racing",    r"racing|driving"),
    ("strategy",  r"strategy|\b4x\b|tactics|real-time"),
    ("stealth",   r"stealth"),
    ("survival",  r"survival|horror"),
    ("adventure", r"adventure"),
    ("action",    r"action|hack and slash|fighting|beat 'em up"),
    ("platform",  r"platform"),
]
GENRE_NAMES = {"open": "open-world", "sandbox": "sandbox", "rpg": "role-playing", "shooter": "shooter",
               "sports": "sports", "racing": "racing", "strategy": "strategy", "stealth": "stealth",
               "survival": "survival", "adventure": "adventure", "action": "action", "platform": "platform"}
# games people often add without genres (custom games, mobile titles)
KNOWN = [
    (r"bgmi|battlegrounds mobile|pubg|free ?fire|valorant|call of duty|\bcod\b|apex|fortnite|counter[- ]strike|\bcs2?\b|overwatch|rainbow six|warzone|halo", "shooter"),
    (r"fifa|\bea (sports )?fc\b|efootball|\bpes\b|cricket|nba ?2k|\bwwe\b", "sports"),
    (r"minecraft|terraria|roblox", "sandbox"),
    (r"forza|need for speed|asphalt|gran turismo|\bf1\b|the crew", "racing"),
    (r"gta|grand theft auto|red dead|cyberpunk|skyrim|elden ring|zelda", "open"),
    (r"clash|age of empires|civilization|starcraft", "strategy"),
    (r"resident evil|last of us|dead by daylight|outlast", "survival"),
]

# -------------------------------------------------------------------------------------------------------------
# The cast. "why" gives each character's side of a trait; "arc" is four chapters, unlocked by hours played.
CHARACTERS = [
    {"id": "arthur", "name": "Arthur Morgan", "game": "Red Dead Redemption 2",
     "story": "Sunset to sunrise: an outlaw's road to redemption",
     "genres": {"open": 1.0, "adventure": 0.6, "shooter": 0.3, "action": 0.3},
     "traits": {"grit": 80, "loyalty": 90, "curiosity": 40, "night": 60, "dedication": 70},
     "why": {"loyalty": "Arthur rides for the people he cares about, no matter what.",
             "grit": "Arthur never quits a hard job halfway.",
             "night": "Arthur does his best thinking by the campfire.",
             "dedication": "Arthur fills his journal one long day at a time.",
             "curiosity": "Arthur can't pass a trail without seeing where it leads."},
     "arc": [("Riding with the gang", "You're learning the land and finding your place in it."),
             ("Questions on the trail", "The hours add up, and you start choosing your own way to play."),
             ("Your own code", "You know what you like and you stick to it, whatever anyone says."),
             ("Redemption", "The long road is behind you. This is the legend you've written.")]},
    {"id": "kratos", "name": "Kratos", "game": "God of War",
     "story": "The axe always comes back: power learning control",
     "genres": {"action": 1.0, "adventure": 0.5, "rpg": 0.3},
     "traits": {"grit": 95, "loyalty": 70, "curiosity": 30, "night": 40, "dedication": 75},
     "why": {"grit": "Kratos meets every fight head on and keeps going.",
             "dedication": "Kratos finishes every journey he starts.",
             "loyalty": "Kratos guards what is his with everything he has.",
             "night": "Kratos walks through the darkest realms without slowing down.",
             "curiosity": "Even Kratos stops to read the runes."},
     "arc": [("Raw power", "You hit hard and learn fast. Every fight teaches you something."),
             ("The long journey", "You're in it for the long haul now, realm after realm."),
             ("Restraint", "You've learned when to swing and when to wait. That's real strength."),
             ("The wise warrior", "Power and patience, both mastered. Others learn from how you play.")]},
    {"id": "lara", "name": "Lara Croft", "game": "Tomb Raider",
     "story": "Torchlight and a spinning compass: from survivor to explorer",
     "genres": {"adventure": 1.0, "action": 0.5, "platform": 0.4, "survival": 0.3},
     "traits": {"grit": 65, "loyalty": 35, "curiosity": 92, "night": 45, "dedication": 55},
     "why": {"curiosity": "Lara can't leave a tomb unexplored.",
             "grit": "Lara climbs one more ledge when anyone else would turn back.",
             "dedication": "Lara's expeditions take months, and she sees each one through.",
             "night": "Lara does some of her best work by torchlight.",
             "loyalty": "Lara always returns to the mystery that started it all."},
     "arc": [("Shipwrecked", "Everything's new. You're finding your feet and your favourite games."),
             ("Survivor", "You've made it through the hard parts. Now you look for more."),
             ("Explorer", "New worlds call and you answer. Few corners stay unexplored for long."),
             ("Legend", "You've seen more worlds than most players ever will.")]},
    {"id": "geralt", "name": "Geralt of Rivia", "game": "The Witcher 3",
     "story": "Silver under a changing moon: a hunter on the path",
     "genres": {"rpg": 1.0, "open": 0.8, "action": 0.4},
     "traits": {"grit": 80, "loyalty": 60, "curiosity": 60, "night": 88, "dedication": 95},
     "why": {"dedication": "Geralt has spent a lifetime mastering his craft.",
             "night": "Geralt works best when the moon is up.",
             "grit": "Geralt takes every contract to the very end.",
             "curiosity": "Geralt never turns down a strange new contract.",
             "loyalty": "Geralt always comes back for the people who matter."},
     "arc": [("Contract taken", "You've picked up your first jobs. The path is just beginning."),
             ("On the path", "Town after town, game after game, you keep moving forward."),
             ("Master of the craft", "You know your games inside out. Hard fights don't scare you."),
             ("The White Wolf", "Your name carries weight now. The path made you who you are.")]},
    {"id": "aloy", "name": "Aloy", "game": "Horizon Forbidden West",
     "story": "Draw, aim, release: an outcast who sees what others miss",
     "genres": {"open": 0.9, "rpg": 0.6, "action": 0.5, "adventure": 0.5},
     "traits": {"grit": 60, "loyalty": 45, "curiosity": 88, "night": 35, "dedication": 60},
     "why": {"curiosity": "Aloy wants to know how every machine works.",
             "dedication": "Aloy trains until every shot lands.",
             "grit": "Aloy faces machines ten times her size and stands her ground.",
             "loyalty": "Aloy keeps coming back to the people she calls family.",
             "night": "Aloy reads the stars as well as the land."},
     "arc": [("Outcast", "You're starting out on your own, finding your way."),
             ("The Proving", "You've shown what you can do. New lands open up."),
             ("Seeker", "You chase answers across every world you play."),
             ("Savior", "You know these worlds better than anyone. Others follow your lead.")]},
    {"id": "ezio", "name": "Ezio Auditore", "game": "Assassin's Creed II",
     "story": "A falling feather: the leap of faith",
     "genres": {"stealth": 1.0, "open": 0.7, "adventure": 0.6, "action": 0.4},
     "traits": {"grit": 60, "loyalty": 75, "curiosity": 60, "night": 80, "dedication": 65},
     "why": {"night": "Ezio moves across the rooftops after dark.",
             "loyalty": "Ezio's family and his creed always come first.",
             "curiosity": "Ezio has climbed every tower in sight.",
             "grit": "Ezio waits as long as it takes for the perfect moment.",
             "dedication": "Ezio spent a lifetime becoming a master."},
     "arc": [("Young blood", "You're quick and fearless, still learning the ropes."),
             ("Apprentice", "You're picking up the skills that matter, one city at a time."),
             ("Master", "You move through your games like you own the rooftops."),
             ("Mentor", "You've done it all. Now your play style is the one to learn from.")]},
    {"id": "shepard", "name": "Commander Shepard", "game": "Mass Effect",
     "story": "A ship in orbit: a commander charting the galaxy",
     "genres": {"strategy": 1.0, "rpg": 0.8, "shooter": 0.4},
     "traits": {"grit": 70, "loyalty": 70, "curiosity": 70, "night": 50, "dedication": 85},
     "why": {"dedication": "Shepard sees every mission through to the end.",
             "loyalty": "Shepard never leaves the crew behind.",
             "curiosity": "Shepard scans every planet on the galaxy map.",
             "grit": "Shepard makes the hard calls and lives with them.",
             "night": "Shepard keeps watch through the night shift."},
     "arc": [("New recruit", "You've just come aboard. Every system on the map is new."),
             ("Commander", "You're calling the shots now, and you're good at it."),
             ("Leader of the crew", "Your games feel like a crew you know by heart."),
             ("Hero of the galaxy", "You've charted the whole map. Your story is told across the stars.")]},
    {"id": "alex", "name": "Alex Hunter", "game": "FIFA 17: The Journey",
     "story": "The ball finds the net: from academy hopeful to star",
     "genres": {"sports": 1.0, "racing": 0.4},
     "traits": {"grit": 55, "loyalty": 85, "curiosity": 30, "night": 40, "dedication": 65},
     "why": {"loyalty": "Alex sticks with his club through every season.",
             "dedication": "Alex trains every day to earn his place.",
             "grit": "Alex plays the full ninety minutes and then some.",
             "night": "Alex lives for the floodlit evening match.",
             "curiosity": "Alex is always learning a new move."},
     "arc": [("Academy hopeful", "Boots on and ready. Your first matches are in the book."),
             ("First-team debut", "You're getting game time and getting better every week."),
             ("Matchday star", "You're the one everyone watches when it counts."),
             ("Club legend", "Seasons of play behind you. Your name is on the wall.")]},
    {"id": "price", "name": "Captain Price", "game": "Call of Duty: Modern Warfare",
     "story": "A scope finding its mark: the veteran who never misses",
     "genres": {"shooter": 1.0, "action": 0.5, "strategy": 0.2},
     "traits": {"grit": 70, "loyalty": 80, "curiosity": 35, "night": 82, "dedication": 70},
     "why": {"night": "Price runs his best operations after dark.",
             "loyalty": "Price trusts his squad and his favourite gear, every time.",
             "grit": "Price holds the line, however long it takes.",
             "dedication": "Price has more hours on the field than anyone.",
             "curiosity": "Price studies every new map before he drops in."},
     "arc": [("Boots on the ground", "First drops done. You're learning the maps and your loadout."),
             ("Squad leader", "Your squad knows they can count on you."),
             ("Veteran", "You read every match before it starts."),
             ("Task force legend", "Hundreds of drops later, you're the one people want on their team.")]},
    {"id": "steve", "name": "Steve", "game": "Minecraft",
     "story": "Pickaxe meets block: one world, built piece by piece",
     "genres": {"sandbox": 1.0, "survival": 0.6, "adventure": 0.3},
     "traits": {"grit": 75, "loyalty": 88, "curiosity": 65, "night": 50, "dedication": 82},
     "why": {"loyalty": "Steve builds one world and keeps coming back to it.",
             "dedication": "Steve's builds take hundreds of hours.",
             "grit": "Steve can mine for hours without stopping.",
             "curiosity": "Steve always wants to know what's in the next cave.",
             "night": "Steve keeps building long after the sun goes down."},
     "arc": [("The first night", "You've got your first tools. Night is coming and you're ready."),
             ("Builder", "Your world is taking shape, one block at a time."),
             ("Deep explorer", "You've been to the depths and back with stories to tell."),
             ("World shaper", "Whole worlds carry your mark now.")]},
    {"id": "ellie", "name": "Ellie", "game": "The Last of Us",
     "story": "Fireflies in the dark: holding on to hope",
     "genres": {"survival": 1.0, "adventure": 0.7, "action": 0.4, "stealth": 0.3},
     "traits": {"grit": 72, "loyalty": 60, "curiosity": 55, "night": 75, "dedication": 55},
     "why": {"night": "Ellie keeps going when the world goes dark.",
             "grit": "Ellie never gives up, however rough it gets.",
             "curiosity": "Ellie reads every comic and checks every room.",
             "loyalty": "Ellie stays with the people she trusts.",
             "dedication": "Ellie sees the whole journey through."},
     "arc": [("Wide-eyed", "Everything is new and a little dangerous. You're in."),
             ("Learning to survive", "You've found your rhythm in tough games."),
             ("Hardened", "Very little can surprise you now."),
             ("Holding on to hope", "A long road travelled, and you're still here, still playing.")]},
]
BY_ID = {c["id"]: c for c in CHARACTERS}


# -------------------------------------------------------------------------------------------------------------
def kinds_of(name, genres):
    """Kinds of game ('open', 'shooter'...) from a game's genre text, or from its name if it has none."""
    text = (genres or "").lower()
    found = [k for k, rx in GENRE_WORDS if re.search(rx, text)]
    if not found:
        n = (name or "").lower()
        found = [k for rx, k in KNOWN if re.search(rx, n)]
    return found[:3]


def _hours(secs):
    return secs / 3600.0


def fmt_time(secs):
    m = int(round(secs / 60.0))
    if m < 60:
        return "%d min" % m
    h, m = divmod(m, 60)
    return "%dh %02dm" % (h, m) if m else "%dh" % h


def profile(sessions, local=time.localtime):
    """Numbers and traits from the journal."""
    total = sum(s["secs"] for s in sessions)
    per_game, kinds, nights, names = {}, {}, 0.0, {}
    longest = None
    for s in sessions:
        key = s.get("uid") or s.get("name")
        per_game[key] = per_game.get(key, 0) + s["secs"]
        names[key] = s.get("name") or key
        ks = kinds_of(s.get("name"), s.get("genres"))
        for k in ks:
            kinds[k] = kinds.get(k, 0) + s["secs"] / len(ks)
        # time played between 10 pm and 5 am, counted in 15-minute steps
        t = s["start"]
        while t < s["start"] + s["secs"]:
            step = min(900, s["start"] + s["secs"] - t)
            if local(t).tm_hour >= 22 or local(t).tm_hour < 5:
                nights += step
            t += step
        if not longest or s["secs"] > longest["secs"]:
            longest = s
    if not total:
        return None
    top_key = max(per_game, key=per_game.get)
    avg = total / len(sessions)
    kind_share = {k: v / total for k, v in kinds.items()}
    traits = {
        "grit": min(100, avg / (2.5 * 3600) * 70 + longest["secs"] / (5 * 3600) * 30),
        "loyalty": min(100, per_game[top_key] / total * 100),
        "curiosity": min(100, len(per_game) / 8.0 * 70 + len(kinds) / 6.0 * 30),
        "night": min(100, nights / total * 200),
        "dedication": min(100, math.log1p(_hours(total)) / math.log1p(200) * 100),
    }
    return {
        "total": total, "sessions": len(sessions), "games": len(per_game), "avg": avg,
        "longest": {"name": longest.get("name"), "secs": longest["secs"]},
        "top": {"name": names[top_key], "secs": per_game[top_key], "share": per_game[top_key] / total},
        "night_share": nights / total, "kinds": kind_share,
        "first": {"name": min(sessions, key=lambda s: s["start"]).get("name"),
                  "start": min(s["start"] for s in sessions)},
        "traits": {k: round(v) for k, v in traits.items()},
    }


def score(char, prof):
    """0-1: how well the character fits. Kinds of games count a little more than traits."""
    w = char["genres"]
    genre_fit = sum(prof["kinds"].get(k, 0) * v for k, v in w.items()) / max(w.values())
    gap = sum(abs(prof["traits"][t] - char["traits"][t]) for t in TRAITS) / (100.0 * len(TRAITS))
    trait_fit = 1 - gap
    if not prof["kinds"]:                       # no idea what kinds of games: traits decide
        return trait_fit
    return 0.55 * genre_fit + 0.45 * trait_fit


def _why(char, prof):
    lines = []
    kinds = sorted(prof["kinds"].items(), key=lambda kv: -kv[1])
    shared = [(k, v) for k, v in kinds if k in char["genres"]][:2]
    if shared:
        names = " and ".join(GENRE_NAMES[k] for k, _ in shared)
        pct = round(sum(v for _, v in shared) * 100)
        lines.append({"trait": "genre", "text": "%d%% of your playtime goes to %s games, the kind of world %s "
                      "lives in." % (pct, names, char["name"].split()[0] if char["id"] != "shepard" else "Shepard")})
    t = prof["traits"]
    # the traits that matter most for this character, where you're strong too
    ranked = sorted(TRAITS, key=lambda k: -(char["traits"][k] * (t[k] + 10)))
    facts = {
        "grit": "Your sessions last %s on average, and your longest ran %s in %s." % (
            fmt_time(prof["avg"]), fmt_time(prof["longest"]["secs"]), prof["longest"]["name"]),
        "loyalty": "%d%% of all your playtime went to %s." % (round(prof["top"]["share"] * 100), prof["top"]["name"]),
        "curiosity": "You've played %d different game%s across %d kind%s of game." % (
            prof["games"], "" if prof["games"] == 1 else "s", len(prof["kinds"]) or 1,
            "" if len(prof["kinds"]) <= 1 else "s"),
        "night": "%d%% of your play happens between 10 pm and 5 am." % round(prof["night_share"] * 100),
        "dedication": "You've put in %s across %d session%s." % (
            fmt_time(prof["total"]), prof["sessions"], "" if prof["sessions"] == 1 else "s"),
    }
    for k in ranked[:2]:
        lines.append({"trait": k, "text": facts[k] + " " + char["why"][k]})
    return lines


def _arc(char, prof):
    h = _hours(prof["total"])
    stage = max(i for i, x in enumerate(ARC_HOURS) if h >= x)
    chapters = []
    for i, (title, text) in enumerate(char["arc"]):
        chapters.append({"n": i + 1, "title": title, "text": text, "from_hours": ARC_HOURS[i],
                         "state": "done" if i < stage else "now" if i == stage else "next"})
    nxt = ARC_HOURS[stage + 1] if stage + 1 < len(ARC_HOURS) else None
    progress = 1.0 if nxt is None else (h - ARC_HOURS[stage]) / (nxt - ARC_HOURS[stage])
    return {"stage": stage + 1, "chapters": chapters, "progress": round(min(1, progress), 3),
            "next_in": None if nxt is None else fmt_time((nxt - h) * 3600),
            "began": {"name": prof["first"]["name"], "start": prof["first"]["start"]}}


def character_dna(sessions, local=time.localtime):
    total = sum(s["secs"] for s in sessions)
    if total < READY_MINUTES * 60:
        return {"ready": False, "minutes": int(total // 60), "need": READY_MINUTES}
    prof = profile(sessions, local)
    ranked = sorted(CHARACTERS, key=lambda c: -score(c, prof))
    best = ranked[0]
    show = sorted(TRAITS, key=lambda k: -best["traits"][k])[:3]
    return {
        "ready": True,
        "character": {"id": best["id"], "name": best["name"], "game": best["game"], "story": best["story"]},
        "match": round(score(best, prof) * 100),
        "traits": [{"key": k, "label": TRAITS[k], "you": prof["traits"][k], "them": best["traits"][k]} for k in show],
        "why": _why(best, prof),
        "arc": _arc(best, prof),
        "close": [{"id": c["id"], "name": c["name"], "game": c["game"], "match": round(score(c, prof) * 100)}
                  for c in ranked[1:3]],
        "stats": {"total": fmt_time(prof["total"]), "sessions": prof["sessions"], "games": prof["games"],
                  "top": prof["top"]["name"]},
    }
