#!/bin/bash
# Writes what's installed and running to tools/diagnose.txt (for troubleshooting).
cd "$(dirname "$0")/.."
{
echo "== Applications"; ls -la /Applications | grep -i kosaksi
for a in /Applications/kosaksi.co.app /Applications/.kosaksi-update.app /Applications/.kosaksi-old.app; do
  [ -d "$a" ] && echo "$a -> version $("$a/Contents/MacOS/kosaksi.co" --version 2>&1 | tail -1)"; done
echo "== running"; pgrep -fl kosaksi || echo "none"
echo "== temp downloads"; ls -la /var/folders/*/*/T/ 2>/dev/null | grep -i kosaksi | head; ls -ld "${TMPDIR}"kosaksi-* 2>/dev/null | head
echo "== port 7878"; lsof -nP -iTCP:7878 -sTCP:LISTEN 2>/dev/null || echo "nothing listening"
echo "== crash reports"; ls -t ~/Library/Logs/DiagnosticReports 2>/dev/null | grep -i kosaksi | head -3
} > tools/diagnose.txt 2>&1
