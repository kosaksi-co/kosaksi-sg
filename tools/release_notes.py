"""Print the notes for one version from CHANGELOG.md (used for the GitHub release text).

    python tools/release_notes.py 1.2.0
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def notes(version, text):
    m = re.search(r"^##\s*\[?v?%s\]?[^\n]*\n(.*?)(?=^##\s|\Z)" % re.escape(version), text, re.M | re.S)
    if not m or not m.group(1).strip():
        raise SystemExit("CHANGELOG.md has no notes for %s. Add a '## %s' section first." % (version, version))
    return m.group(1).strip() + "\n"


if __name__ == "__main__":
    with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as f:
        sys.stdout.write(notes(sys.argv[1].lstrip("v"), f.read()))
