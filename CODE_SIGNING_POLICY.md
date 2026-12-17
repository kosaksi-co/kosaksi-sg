# Code signing policy

kosaksi.co is applying to the [SignPath Foundation](https://signpath.org) open-source programme for free Windows
code signing. Until it's approved, Windows releases are **not signed**, and nothing here claims they are.

Once approved, Windows release files (`kosaksi.co.exe` and `kosaksi.co-Setup.exe`) will be signed with:
Free code signing provided by [SignPath.io](https://signpath.io), certificate by [SignPath Foundation](https://signpath.org).

## How a release is made

- Every release file is built by GitHub Actions (`.github/workflows/build.yml`) from a tagged commit in this public
  repository, on GitHub-hosted machines. Nothing is built or uploaded by hand.
- Each release lists the SHA-256 of every file in `SHA256SUMS.txt`, and the app's updater refuses a download
  whose checksum doesn't match.

## Team roles

| Role | Who |
|---|---|
| Author, reviewer and approver | [@shanealvin1904](https://github.com/shanealvin1904) |

Every signing request is approved by the approver. Team members use multi-factor authentication on GitHub and on
SignPath.

## Privacy

kosaksi.co doesn't send anything about you to anyone except the services you use through it, as described in
[SECURITY.md](SECURITY.md) and the README: Discord (your activity), and, for posters and GIFs, SteamGridDB, Steam,
Wikipedia, KLIPY and ImgBB.
