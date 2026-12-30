# Start here

This fork of `Wesmania/dspbp` holds two things:

1. The original Rust blueprint tool (`src/`), which cannot read the game's newest blueprint format.
2. The user's Dyson Sphere Program library (`blueprints/`), numbered in build order for a "perfect run": every
   blueprint set up from A to Z, Dark Fog off.

Read `docs/BLUEPRINT_FORMAT.md` before reading or generating blueprints, and `DSP_PERFECT_RUN_GUIDE.md` for the plan.

## Rules

- The game folder `F:\Documents\Dyson Sphere Program\Blueprint` is what the user plays from. Finished changes must be
  there as well as in `blueprints/`; compare hashes afterwards. Never copy or delete its `steam_autocloud.vdf`.
- Before renaming or overwriting, check both folders still match: the user may have saved new blueprints in the game.
- Numbers run 001 upwards with no gaps, across the main folder and the `Phase ...` folders together. After any change run `python tools/bp_install_order.py`, then copy the
  library's `.md` files to the game folder.
- File names can be wrong. Check contents with `python tools/bp_format.py "<file>"`.
- Generated blueprints cannot be tested here. Say so until the user has pasted them in the game.
- Git is not on PATH. GitHub Desktop bundles it at
  `%LOCALAPPDATA%\GitHubDesktop\app-*\resources\app\git\cmd\git.exe`.
