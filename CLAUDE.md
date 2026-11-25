# HQ (HEADQUARTERS) — notes for Claude

Bailey's replacement for his Notion HEADQUARTERS dashboard. Single-file app on GitHub Pages.
Pages: HQ, Today, Habits, Goals, Journal, Library, Settings. Data lives in the browser (localStorage key `hq_data_v1`).

## Rules (same as Jot / COACH / Ledger)
- **Never wipe or break saved data.** Keep the storage key. Any data change goes in `migrate()` as a new
  `if(S.v<N)` step that only adds or fixes — never deletes. Bump `S.v` and the seed's `v`.
- Version lives in TWO places: `HQ_VERSION` in index.html and `const CACHE` on line 1 of sw.js. Bump both every push.
- Before any change: `git pull`, read the last commits (Muse may edit this repo too). Pull again right before pushing.
- Run `node tests/run.mjs` before every push. Commit message = the version, e.g. `hq-v3`.
- Push straight to `main`; GitHub Pages updates in about a minute. No zips, no handover unless asked.
- Repo is public: never commit backups, keys or personal exports.
- Bailey wants a short dot-point summary of changes + a demo/visual for big changes.

## How things work
- Reviews auto-create: daily 18:00, weekly Sunday 18:00, monthly 18:00 on the last day of the month (`autoJournal`).
- Goal chain (`recalc`): milestone at 100% → cleared; a Blocked milestone opens once every lower-Order milestone
  in its goal is cleared; goal at 100% → Achieved (with date). Manually reopening a milestone sets `hold`.
- Habit score = habits done ÷ habits due that day, worked out from the Habits list (no typed-in counts).
- Journal carry-over: each review shows the previous one's "Tomorrow's three" / focus with Hit / Partly / Missed.

## Data source
- Seeded from Notion on 25 Nov 2026. Library page text (and sub-pages) still to import — best route is a
  Notion export (Markdown & CSV, include sub-pages) uploaded to Claude, converted by script into `body`.
