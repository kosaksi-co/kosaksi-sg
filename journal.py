"""Play journal: every session kosaksi.co shows on Discord, saved to journal.json next to config.json.

A session is one game from start to stop. The running session is saved every few minutes, so if the
computer sleeps or the app is closed suddenly, the time played up to the last save is still kept.
Sessions shorter than a minute are ignored. Feeds Character DNA (and later, playtime stats).
"""
import json
import os
import threading
import time

MIN_SECONDS = 60
MAX_SESSIONS = 20000
CHECKPOINT_EVERY = 300


class Journal:
    def __init__(self, path):
        self.path = path
        self.lock = threading.Lock()
        self.data = {"sessions": [], "open": None}
        self._last_checkpoint = 0.0
        self._load()

    # ---- storage
    def _load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                d = json.load(f)
            if isinstance(d, dict) and isinstance(d.get("sessions"), list):
                self.data = {"sessions": [s for s in d["sessions"] if _valid(s)], "open": d.get("open")}
        except Exception:
            pass
        # a session left open by a crash or a hard quit ends at its last save
        o = self.data.get("open")
        self.data["open"] = None
        if isinstance(o, dict) and o.get("start") and o.get("saved"):
            self._close(o, float(o["saved"]))
        self._save()

    def _save(self):
        try:
            os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False)
            os.replace(tmp, self.path)
        except Exception:
            pass

    def _close(self, o, end):
        secs = end - float(o["start"])
        if secs >= MIN_SECONDS:
            self.data["sessions"].append({"uid": o.get("uid", ""), "name": o.get("name", ""),
                                          "genres": o.get("genres", ""), "start": int(o["start"]),
                                          "end": int(end), "secs": int(secs)})
            del self.data["sessions"][:-MAX_SESSIONS]

    # ---- events
    def begin(self, game, now=None):
        """A game started showing. Ends whatever was running before."""
        now = time.time() if now is None else now
        with self.lock:
            o = self.data.get("open")
            if o and o.get("uid") == game.get("uid") and o.get("name") == game.get("name"):
                return                                   # same game, same session
            if o:
                self._close(o, now)
            self.data["open"] = {"uid": str(game.get("uid") or game.get("name") or ""),
                                 "name": str(game.get("name") or "")[:120],
                                 "genres": str(game.get("genres") or "")[:200], "start": now, "saved": now}
            self._last_checkpoint = now
            self._save()

    def end(self, now=None):
        now = time.time() if now is None else now
        with self.lock:
            o = self.data.get("open")
            if not o:
                return
            self._close(o, now)
            self.data["open"] = None
            self._save()

    def gap(self, asleep_at, woke_at):
        """The computer slept from asleep_at to woke_at: end the session when it fell asleep,
        and if the game is still open after waking, carry on in a new session from now."""
        with self.lock:
            o = self.data.get("open")
            if not o:
                return
            self._close(o, max(float(o["start"]), asleep_at))
            self.data["open"] = dict(o, start=woke_at, saved=woke_at)
            self._last_checkpoint = woke_at
            self._save()

    def checkpoint(self, now=None):
        now = time.time() if now is None else now
        with self.lock:
            o = self.data.get("open")
            if o and now - self._last_checkpoint >= CHECKPOINT_EVERY:
                o["saved"] = now
                self._last_checkpoint = now
                self._save()

    def sessions(self, now=None):
        """Every finished session, plus the one running now (up to this moment)."""
        now = time.time() if now is None else now
        with self.lock:
            out = list(self.data["sessions"])
            o = self.data.get("open")
            if o and now - o["start"] >= MIN_SECONDS:
                out.append({"uid": o["uid"], "name": o["name"], "genres": o.get("genres", ""),
                            "start": int(o["start"]), "end": int(now), "secs": int(now - o["start"]), "live": True})
            return out


def _valid(s):
    return isinstance(s, dict) and isinstance(s.get("secs"), (int, float)) and s["secs"] > 0 \
        and isinstance(s.get("start"), (int, float))
