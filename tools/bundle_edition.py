"""Build step for a special edition: copies editions/<id>.json to _edition.json, which the app reads at start.
Usage: python tools/bundle_edition.py SG-001. The ordinary build never runs this, so it has no edition."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import edition  # noqa: E402

ident = (sys.argv[1] if len(sys.argv) > 1 else "").lower()
src = os.path.join(ROOT, "editions", ident + ".json")
if not ident or not os.path.isfile(src):
    sys.exit("No edition file editions/%s.json" % ident)
with open(src, encoding="utf-8") as f:
    data = json.load(f)
if not edition._clean(data):
    sys.exit("editions/%s.json isn't a valid edition" % ident)
with open(os.path.join(ROOT, "_edition.json"), "w", encoding="utf-8") as f:
    json.dump(data, f)
print("Edition %s (%s) added to this build." % (data["id"], data["name"]))
