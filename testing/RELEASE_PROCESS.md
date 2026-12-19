# DEAD SIGNAL release process

- `main`: production GitHub Pages source. No direct gameplay changes.
- `develop`: integration and testing branch. Batch up to ten increments here.
- Optional `feature/*`: isolated larger changes, merged into develop after review.
- Open a pull request from develop to main for each release. Require successful Mobile browser quality gate on the exact candidate commit, review screenshots and performance reports, and resolve failures before merging.
- After merging, verify Pages deployment and public version. If a regression is found, revert the release through a tested pull request.
- Never claim physical iPhone validation from emulation. Reports in this public repository are not private.
- Branch protection is not yet configured; this is a procedural gate until repository rules are enabled.
