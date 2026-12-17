# Platform pages generator

`generate.py` writes the front page, the three `/start/*` walkthroughs, the roadmap, "Today vs coming",
"What we are building" and the Studio, safety, telemetry and keys pages. Edit the text in the script and run

    python3 tools/platform-pages/generate.py

then review `git diff`. Python 3 only, no dependencies. Do not edit those HTML files by hand: the next run overwrites them.

Before publishing a change to a walkthrough, run its commands from a fresh clone of
https://github.com/3IVIS/buildaharness and compare with the "You should see" text. Source of truth for status:
`docs/platform/README.md` in that repo.
