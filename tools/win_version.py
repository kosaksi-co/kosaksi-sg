"""Build step (Windows): writes the version information PyInstaller puts into kosaksi.co.exe, so Windows and
antivirus tools see who made it, what it is and which version (Properties > Details). A program with none of this
looks like an anonymous dropper to some scanners. Usage: python tools/win_version.py <out.txt>"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "app.py"), encoding="utf-8").read()
version = re.search(r'^APP_VERSION = "(\d+)\.(\d+)\.(\d+)"', src, re.M)
if not version:
    sys.exit("APP_VERSION not found in app.py")
v = tuple(int(x) for x in version.groups()) + (0,)
text = "%d.%d.%d" % v[:3]
strings = {
    "CompanyName": "kosaksi.co",
    "FileDescription": "kosaksi.co - live game activity for Discord",
    "FileVersion": text,
    "InternalName": "kosaksi.co",
    "LegalCopyright": "kosaksi.co (github.com/shanealvin1904/kosaksi.co)",
    "OriginalFilename": "kosaksi.co.exe",
    "ProductName": "kosaksi.co",
    "ProductVersion": text,
}
body = """# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(filevers=%r, prodvers=%r, mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0,
                    date=(0, 0)),
  kids=[
    StringFileInfo([StringTable(u'040904B0', [%s])]),
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
""" % (v, v, ", ".join("StringStruct(u'%s', u'%s')" % kv for kv in strings.items()))
with open(sys.argv[1] if len(sys.argv) > 1 else "version_info.txt", "w", encoding="utf-8") as f:
    f.write(body)
print("Version info for kosaksi.co", text)
