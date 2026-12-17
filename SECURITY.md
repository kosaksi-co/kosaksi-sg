# Security

## Reporting a problem

Please don't open a public issue for a security problem. Use GitHub's private report instead:
**Security** tab → **Report a vulnerability**. You'll get a reply as soon as possible, and a fixed version goes
out through the app's own updater.

Only the newest release gets security fixes, and every copy of kosaksi.co updates itself to it.

## How kosaksi.co keeps you safe

- **Your Discord login** never passes through kosaksi.co: you sign in on discord.com. The login kosaksi.co keeps is
  stored only on your computer, in a file only your user account can read.
- **The control panel** only answers your own computer (127.0.0.1). Requests from other websites are refused, the
  panel can't be shown inside another site, and it may only send data back to kosaksi.co itself.
- **Updates** come only from this repository's GitHub releases, over https. Every download is checked against the
  release's SHA-256 checksum, and an update without one is refused.
- **Builds** use pinned package versions (`requirements-build.txt`) and GitHub Actions pinned to exact commits.
  Dependabot proposes updates, and the Security checks workflow scans the code (CodeQL) and the packages
  (pip-audit) every week.
- **API keys** for kosaksi.co's own services are GitHub secrets added at build time, never in this code.
- **Windows builds** use kosaksi.co's own PyInstaller launcher, compiled from source for each release, instead of
  the shared ready-made one that antivirus tools often flag. They're never packed (no UPX), and they carry full
  version details (publisher, product, version). Start with Windows uses the standard per-user registry entry,
  not a script in the Startup folder.
- **Code signing:** releases aren't signed yet. Windows signing through the SignPath Foundation's free open-source
  programme is being set up; see [CODE_SIGNING_POLICY.md](CODE_SIGNING_POLICY.md).

## A false antivirus alarm?

Check that the file's SHA-256 matches `SHA256SUMS.txt` on the release, then report it to your antivirus as a false
positive (Microsoft Defender: https://www.microsoft.com/wdsi/filesubmission, choose "Incorrectly detected as
malware") and let us know in a private report.

