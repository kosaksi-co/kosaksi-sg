#!/bin/bash
# kosaksi.co launcher for macOS: double-click to open.
cd "$(dirname "$0")"
if command -v python3 >/dev/null 2>&1; then
  python3 app.py
else
  osascript -e 'display dialog "kosaksi.co needs Python 3. Install it from python.org, then open this again." buttons {"OK"} with icon caution'
  open "https://www.python.org/downloads/macos/"
fi
