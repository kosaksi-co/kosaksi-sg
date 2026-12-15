#!/bin/bash
# Real update test on this Mac, in a throwaway folder (never touches /Applications):
# installs the previous build, then lets the updater swap in the new build exactly as it does for users.
cd "$(dirname "$0")/.."
{
set -e
OLD=dist/kosaksi.co-mac.dmg
NEW=dist/kosaksi.co-mac-$([ "$(uname -m)" = "arm64" ] && echo apple-silicon || echo intel).dmg
T=$(mktemp -d /tmp/kosaksi-updtest.XXXX)
M=$(mktemp -d /tmp/kosaksi-mnt.XXXX)
hdiutil attach -nobrowse -readonly -mountpoint "$M" "$OLD" >/dev/null
ditto "$M/kosaksi.co.app" "$T/kosaksi.co.app"
hdiutil detach "$M" -quiet
xattr -w com.apple.quarantine "0081;00000000;Safari;" "$T/kosaksi.co.app"     # as if downloaded in a browser
echo "installed old build: $(du -sh "$T/kosaksi.co.app" | cut -f1)"
python3 -c "import updater; print('updater installed:', updater.install_mac('$NEW', '$T/kosaksi.co.app', relaunch=False))"
echo "version of the installed app now: $("$T/kosaksi.co.app/Contents/MacOS/kosaksi.co" --version)"
echo "left in the folder: $(ls -A "$T" | tr '\n' ' ')"
echo "quarantine flag: $(xattr -p com.apple.quarantine "$T/kosaksi.co.app" 2>/dev/null || echo none)"
codesign --verify --deep "$T/kosaksi.co.app" && echo "app signature: valid"
echo "mounted update disks left: $(mount | grep -c kosaksi-dmg || true)"
echo "--- the packaged app's own internet check (clean environment, like a user's Mac) ---"
env -i HOME="$HOME" "$T/kosaksi.co.app/Contents/MacOS/kosaksi.co" --selftest
echo RESULT: OK
} > tools/update-test.txt 2>&1 || echo "RESULT: FAILED" >> tools/update-test.txt
