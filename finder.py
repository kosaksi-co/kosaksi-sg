"""Finding games on this computer, for the 'Add game' window: installed games, folders to browse.

Windows: Steam libraries (appmanifest files) and the Epic Games launcher's manifests, plus a folder browser
over every drive. Mac: /Applications and ~/Applications, Steam's game folders, plus a folder browser.
Everything here only reads names of files and folders; nothing is opened or run.
"""
import glob
import json
import os
import re
import string
import sys

IS_WIN = sys.platform == "win32"
IS_MAC = sys.platform == "darwin"

# programs inside a game's folder that aren't the game
NOT_THE_GAME = re.compile(r"unins|uninstall|setup|install|redist|vc_?redist|dxsetup|directx|crash|report|"
                          r"helper|update|patch|config|settings|benchmark|server|easyanticheat|battleye|"
                          r"cefprocess|ue4prereq|dotnet|vcredist|touchup|cleanup", re.I)
SKIP_DIRS = {"$recycle.bin", "system volume information", "windows", "$windows.~bt", "$winreagent", "recovery",
             "programdata\\microsoft", "appdata", "node_modules", ".git", "__pycache__", "library", "system",
             "private", "cores", "dev", "proc", "sys", "bin", "sbin", "usr", "etc", "var", "tmp", "opt"}
MAX_ITEMS = 400


# ---------------------------------------------------------------------------------------------- browsing
def roots():
    """Starting places for the folder browser."""
    out = []
    home = os.path.expanduser("~")
    if IS_WIN:
        for d in string.ascii_uppercase:
            p = "%s:\\" % d
            if os.path.isdir(p):
                out.append({"name": "Drive %s:" % d, "path": p})
        for env, label in (("ProgramFiles", "Program Files"), ("ProgramFiles(x86)", "Program Files (x86)")):
            p = os.environ.get(env)
            if p and os.path.isdir(p):
                out.append({"name": label, "path": p})
        for p, label in ((os.path.join(home, "Desktop"), "Desktop"), (os.path.join(home, "Downloads"), "Downloads")):
            if os.path.isdir(p):
                out.append({"name": label, "path": p})
    else:
        for p, label in (("/Applications", "Applications"), (os.path.join(home, "Applications"), "My Applications"),
                         (os.path.join(home, "Desktop"), "Desktop"), (os.path.join(home, "Downloads"), "Downloads"),
                         (home, "Home")):
            if os.path.isdir(p):
                out.append({"name": label, "path": p})
    for p in steam_common_dirs():
        out.append({"name": "Steam games", "path": p})
    seen, uniq = set(), []
    for r in out:
        k = os.path.normcase(os.path.normpath(r["path"]))
        if k not in seen:
            seen.add(k)
            uniq.append(r)
    return uniq


def is_program(path):
    if IS_WIN:
        return path.lower().endswith(".exe") and os.path.isfile(path)
    if IS_MAC:
        return path.endswith(".app") and os.path.isdir(path)
    return os.path.isfile(path) and os.access(path, os.X_OK)


def browse(path, running=()):
    """Folders and programs inside a folder. running: program names that are open now (lower case)."""
    path = os.path.normpath(os.path.expanduser(path or ""))
    if not os.path.isdir(path):
        raise FileNotFoundError("That folder doesn't exist any more.")
    dirs, progs = [], []
    try:
        names = sorted(os.listdir(path), key=str.lower)
    except PermissionError:
        raise PermissionError("kosaksi.co isn't allowed to look inside that folder.")
    for n in names:
        if n.startswith(".") or n.startswith("$"):
            continue
        full = os.path.join(path, n)
        try:
            if is_program(full):
                progs.append(program_entry(full, running))
            elif os.path.isdir(full) and n.lower() not in SKIP_DIRS:
                dirs.append({"name": n, "path": full})
        except OSError:
            continue
        if len(dirs) + len(progs) >= MAX_ITEMS:
            break
    parent = os.path.dirname(path.rstrip("\\/")) if path.rstrip("\\/") else ""
    if parent == path:
        parent = ""
    return {"path": path, "parent": parent, "dirs": dirs, "programs": progs,
            "crumbs": _crumbs(path), "truncated": len(dirs) + len(progs) >= MAX_ITEMS}


def _crumbs(path):
    parts, p = [], path
    while True:
        head, tail = os.path.split(p.rstrip("\\/"))
        if not tail:
            parts.append({"name": p, "path": p})
            break
        parts.append({"name": tail, "path": p})
        if head == p:
            break
        p = head
    return list(reversed(parts))[-6:]


def program_name(path):
    """The name the computer's process list shows for this program."""
    base = os.path.basename(path.rstrip("\\/"))
    if IS_MAC and base.endswith(".app"):
        exe = _mac_executable(path)
        return (exe or base[:-4])
    return base


def _mac_executable(app):
    try:
        import plistlib
        with open(os.path.join(app, "Contents", "Info.plist"), "rb") as f:
            return plistlib.load(f).get("CFBundleExecutable") or ""
    except Exception:
        return ""


def program_entry(path, running=(), name=None, source=None):
    exe = program_name(path)
    nice = name or re.sub(r"\.(exe|app)$", "", os.path.basename(path.rstrip("\\/")), flags=re.I)
    return {"name": nice, "path": path, "exe": exe, "running": exe.lower() in running, "source": source or ""}


# ---------------------------------------------------------------------------------------------- installed
def steam_roots():
    found = []
    if IS_WIN:
        try:
            import winreg
            for hive, key in ((winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam"),
                              (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam")):
                try:
                    with winreg.OpenKey(hive, key) as k:
                        for name in ("SteamPath", "InstallPath"):
                            try:
                                found.append(winreg.QueryValueEx(k, name)[0])
                            except OSError:
                                pass
                except OSError:
                    pass
        except ImportError:
            pass
        found += [r"C:\Program Files (x86)\Steam", r"C:\Program Files\Steam"]
    elif IS_MAC:
        found.append(os.path.expanduser("~/Library/Application Support/Steam"))
    libs = []
    for root in found:
        root = os.path.normpath(root)
        if not os.path.isdir(os.path.join(root, "steamapps")):
            continue
        libs.append(root)
        vdf = os.path.join(root, "steamapps", "libraryfolders.vdf")
        try:
            with open(vdf, encoding="utf-8", errors="ignore") as f:
                for p in re.findall(r'"path"\s+"([^"]+)"', f.read()):
                    libs.append(os.path.normpath(p.replace("\\\\", "\\")))
        except OSError:
            pass
    seen, out = set(), []
    for l in libs:
        k = os.path.normcase(l)
        if k not in seen and os.path.isdir(os.path.join(l, "steamapps")):
            seen.add(k)
            out.append(l)
    return out


def steam_common_dirs():
    return [os.path.join(l, "steamapps", "common") for l in steam_roots()
            if os.path.isdir(os.path.join(l, "steamapps", "common"))]


def best_program(folder, name=""):
    """The program in a game's folder most likely to be the game itself."""
    cands = []
    for depth_glob in ("*", "*/*", "*/*/*"):
        for p in glob.glob(os.path.join(folder, depth_glob)):
            if is_program(p) and not NOT_THE_GAME.search(os.path.basename(p)):
                cands.append(p)
        if cands and depth_glob != "*":
            break
    if not cands:
        return ""
    words = set(re.findall(r"[a-z0-9]+", (name or "").lower()))

    def rank(p):
        base = os.path.basename(p).lower()
        match = len(words & set(re.findall(r"[a-z0-9]+", base)))
        try:
            size = os.path.getsize(p) if os.path.isfile(p) else 0
        except OSError:
            size = 0
        return (-match, p.count(os.sep), -size)
    return sorted(cands, key=rank)[0]


def installed(running=()):
    games = []
    # Steam
    for lib in steam_roots():
        for acf in glob.glob(os.path.join(lib, "steamapps", "appmanifest_*.acf")):
            try:
                with open(acf, encoding="utf-8", errors="ignore") as f:
                    text = f.read()
                name = re.search(r'"name"\s+"([^"]+)"', text).group(1)
                folder = os.path.join(lib, "steamapps", "common", re.search(r'"installdir"\s+"([^"]+)"', text).group(1))
            except (OSError, AttributeError):
                continue
            if re.search(r"steamworks|redistributable|proton|runtime", name, re.I):
                continue
            prog = best_program(folder, name) if os.path.isdir(folder) else ""
            if prog:
                games.append(program_entry(prog, running, name=name, source="Steam"))
    # Epic Games
    if IS_WIN:
        man = os.path.join(os.environ.get("ProgramData", r"C:\ProgramData"), "Epic", "EpicGamesLauncher", "Data", "Manifests")
        for item in glob.glob(os.path.join(man, "*.item")):
            try:
                with open(item, encoding="utf-8", errors="ignore") as f:
                    m = json.load(f)
                prog = os.path.join(m["InstallLocation"], m["LaunchExecutable"])
                if os.path.isfile(prog):
                    games.append(program_entry(prog, running, name=m.get("DisplayName"), source="Epic Games"))
            except (OSError, KeyError, ValueError, TypeError):
                continue
        xbox = r"C:\XboxGames"
        if os.path.isdir(xbox):
            for d in sorted(os.listdir(xbox)):
                prog = best_program(os.path.join(xbox, d, "Content"), d)
                if prog:
                    games.append(program_entry(prog, running, name=d, source="Xbox"))
    # Mac apps
    if IS_MAC:
        for folder in ("/Applications", os.path.expanduser("~/Applications")):
            for app in sorted(glob.glob(os.path.join(folder, "*.app")) + glob.glob(os.path.join(folder, "*", "*.app"))):
                if _mac_is_game(app):
                    games.append(program_entry(app, running, source="Applications"))
    seen, out = set(), []
    for g in games:
        k = os.path.normcase(g["path"])
        if k not in seen:
            seen.add(k)
            out.append(g)
    return sorted(out, key=lambda g: (not g["running"], g["name"].lower()))


def _mac_is_game(app):
    try:
        import plistlib
        with open(os.path.join(app, "Contents", "Info.plist"), "rb") as f:
            cat = (plistlib.load(f).get("LSApplicationCategoryType") or "").lower()
        return "games" in cat
    except Exception:
        return False


def running_list(running):
    """Open programs worth showing (skips the computer's own background programs)."""
    noise = re.compile(r"^(svchost|system|registry|smss|csrss|wininit|services|lsass|winlogon|dwm|fontdrvhost|"
                       r"conhost|runtimebroker|searchhost|startmenuexperiencehost|sihost|taskhostw|ctfmon|"
                       r"explorer|textinputhost|shellexperiencehost|dllhost|audiodg|spoolsv|wudfhost|"
                       r"securityhealth.*|msmpeng|nissrv|smartscreen|applicationframehost|backgroundtaskhost|"
                       r"widgets|widgetservice|phoneexperiencehost|lockapp|useroobebroker|memory compression|"
                       r"idle|kernel_task|launchd|windowserver|mds.*|.*helper.*|.*agent|.*daemon|cfprefsd|distnoted|trustd|secd|syslogd|logd|configd|notifyd|powerd|coreaudiod|bluetoothd|airportd|nsurlsessiond|cloudd|bird|rapportd|sharingd|usernoted|lsd|tccd|opendirectoryd|diskarbitrationd|fseventsd|kextd|locationd|mdworker.*|corespotlightd|containermanagerd)$", re.I)
    out = []
    for n in sorted(set(running), key=str.lower):
        base = re.sub(r"\.exe$", "", n, flags=re.I)
        if not base or noise.match(base) or noise.match(n):
            continue
        out.append({"name": base, "exe": n, "running": True})
    return out[:300]
