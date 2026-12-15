"""Build step: writes _bundled.py with kosaksi.co's SteamGridDB key from the SGDB_API_KEY environment variable
(a private GitHub secret), so the key is in the built app but never in the public code. A tagged release stops
if the secret is missing, so a version never goes out without community posters by mistake."""
import json
import os
import sys

key = os.environ.get("SGDB_API_KEY", "").strip()
if not key and os.environ.get("GITHUB_REF", "").startswith("refs/tags/"):
    sys.exit("The SGDB_API_KEY secret is missing. Add it in the repository's Settings, Secrets and variables, "
             "Actions, before releasing.")
with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_bundled.py"), "w") as f:
    f.write("SGDB_KEY = %s\n" % json.dumps(key))
print("SteamGridDB key added to this build." if key else "No SteamGridDB key for this build.")
