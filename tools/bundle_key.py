"""Build step: writes _bundled.py with kosaksi.co's SteamGridDB and ImgBB keys from the SGDB_API_KEY and
IMGBB_API_KEY environment variables (private GitHub secrets), so the keys are in the built app but never in the
public code. A tagged release stops if a secret is missing, so a version never goes out without posters or
uploads by mistake."""
import json
import os
import sys

keys = {"SGDB_KEY": ("SGDB_API_KEY", "SteamGridDB"), "IMGBB_KEY": ("IMGBB_API_KEY", "ImgBB")}
tag = os.environ.get("GITHUB_REF", "").startswith("refs/tags/")
lines = []
for name, (env, what) in keys.items():
    key = os.environ.get(env, "").strip()
    if not key and tag:
        sys.exit("The %s secret is missing. Add it in the repository's Settings, Secrets and variables, Actions, "
                 "before releasing." % env)
    lines.append("%s = %s\n" % (name, json.dumps(key)))
    print("%s key added to this build." % what if key else "No %s key for this build." % what)
with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_bundled.py"), "w") as f:
    f.writelines(lines)
