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
