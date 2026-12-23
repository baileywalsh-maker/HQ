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
- **COACH gym plan (hq-v22):** COACH writes `coach-plan.json` into HQ-sync (`{habit:'Gym', weeks:{<Mon>:{days:{date:time}, skip:[]}}, done:[dates trained]}`).
  `coachPlanSync()` reads it on open and every poll (ETag, cheap) into `S.coach`. `hDue(h,ds)`: the habit named Gym (or with "gym" in its name) is due
  only on planned days (and days trained) in a week COACH planned; skipped days aren't due; other weeks use its own days. Days trained get Gym ticked
  (added to `done`, removed from `missed`). hq-v23: weeks/done are merged into `S.coach`, never replaced (COACH only sends 5 weeks). Settings card "COACH gym plan" shows status and this week's plan.
- Repeating tasks (`S.repeats`, shown under the ↻ Repeating heading in the Task pool card): `genRepeats()` makes that day's copy for today and tomorrow
  with id `r-<repeatId>-<date>` (same on every device) and logs the date in `made` so a deleted copy never comes back. `mergeAll` stops a stale
  device's fresh copy from undoing a tick/delete made elsewhere. Copies carry `rep`.
- Tab badges: Today = overdue tasks, Journal = waiting reviews; they vanish at 0. Waiting reviews have ✕ delete; deleted ones are
  remembered in `S.jskip` (`'Daily-YYYY-MM-DD'`) so `autoJournal` doesn't remake them.
- Tasks: tap the name in Today, Plan tomorrow or Task pool → `editRow` (name, priority, area, day, time, Move to pool, Delete). `UI.editPool` = task being edited.
  Task rows (Today, Plan tomorrow, pool, repeating) show `metaLine()` under the name: area dot · ⚑ milestone (hover = goal → milestone) · time · overdue date.
  Pool rows have Today + Tomorrow buttons (`picktoday` / `pick`); on phone they sit on their own row.
- Edit anything: tap the name of a habit, repeating task, goal or milestone → `edPanel(kind,obj)` (UI.ed={k,id}); fields save on change via
  data-ch="ed" data-k data-f. Delete from the panel (goal delete removes its milestones and unlinks tasks). Repeat edits also update upcoming copies.
  Goals page has a "New goal" form. Every new thing added must get an edit path the same way.
- Tasks card has a Day / Week / Month switch (`UI.tview`, `UI.tOff`, `UI.selDay`; `planView()`): grid of days with task chips (phone: counts only),
  faint ↻ ghosts for future repeating copies (`repeatGhosts`), tapping a day lists its tasks below with an add box for that date (`taskd` form).
  Day view shows an "N planned ahead · next: …" line so future tasks are never hidden.
- Sync: every save() marks DIRTY and syncs ~2s later (6s while typing in a textarea). pollRemote() checks HQ-sync every 5s while visible
  (ETag → 304 is free), plus on focus/online; full merge only when the file sha changed. Screen redraws wait while a filled box is focused.
  Commits are labelled "phone sync" / "computer sync".
- render() wraps renderNow(): keeps the focused box (cursor position + unsaved text) and half-typed Add-box text across every redraw.
  Background redraws (safeRender) wait while any box is focused and only happen when data actually changed. Add forms clear their own boxes.
  Sync: save() always marks DIRTY; syncNow sets BASE to exactly what it uploaded (`sent`), so taps made mid-upload are sent next time, never lost.
- Wrapping boxes: `textarea.grow` (auto-height via fitBox + MutationObserver) for review Body + three, Library note fields/title, task editor name.
  `.grow.one` = one-line field: Enter finishes (blur) instead of new line.
- Phone (≤700px): bottom tab bar with icons (safe-area aware), all inputs 16px (no iOS zoom), priority shown as a coloured row edge,
  habit management as one card per habit, add forms = text box on top + choices/button below. Desktop styles untouched.
- Reviews have one id on every device (`j-<Type>-<date>`). With sync on, autoJournal waits for the first sync (JREADY, 20s fallback).
  `dedupeJ` (in migrate + mergeAll) keeps one review per type+date, preferring filed/rated/more writing; a fresh empty copy never beats a filled one.
- Habit calendar: past/today cells are buttons → `openDay(ds)` drawer to tick + "Confirm review". Log gets `reviewedOn` and `late` (true when
  confirmed on a later date). Unreviewed past days show dashed "Review"; late days show a LATE tag (dot on phone). "Change this day" reopens.
- Missed habits card (`missCard`, Habits page, stacked under the calendar via `.colstack`): for the month on screen, reviewed days only —
  totals, clean days, most missed, one strip per missed habit (tap a square → openDay), misses by weekday, last 3 "why" notes. Read-only, no new data.
- Jot link (`S.jot={on,base}`, synced): two-way between Jot to-dos (jot-sync.json, type "todo") and HQ tasks. Linked tasks carry `jot` (note id)
  + `jotKind`; Jot-made ones are `jot-<noteId>` and show under "✎ From Jot" in the pool; HQ pool adds get `toJot` → note id `hq<taskId>`.
  `jotReconcile` = 3-way vs `S.jot.base[noteId]` {title,done,date↔due,hq}. Writes keep every other Jot field and bump version;
  Jot's own syncMerge treats them as remote edits (checked with Jot's real merge code). Token must include jot-sync.
- Journal carry-over: each review shows the previous one's "Tomorrow's three" / focus with Hit / Partly / Missed.

## Goals you just tick off (hq-v27)
- `g.type==='Tick'` (missing = milestone goal). `recalc` leaves them alone; `goaltick` flips Active/Achieved + `achievedOn`.
  Type can only be changed while the goal has no milestones.

## Cinematic look (hq-v30, approved by Bailey 23 Dec 2026)
- The pages (`#app`) are unchanged. `#hero` sits above them: a rendered film scene per page + title + key numbers. All of it is in two marked blocks,
  "CINEMATIC SKIN", at the end of the `<style>` and just before `const commit`. Edit them there directly.
- `film()` runs at the end of `renderNow()`; it only READS state. `heroCopy(r)` = words, `embers()` = drifting sparks.
  hq: blade heats to the first active milestone goal's % (`mainGoal`). today: 8 lanterns light with habits done. goals: path lights with goal %. journal: candle lit while a review waits.
- Full view (hq-v31): `fullView(on)` puts `body.wide` on; opens with a fresh scroll-up / pull-down at the very top, the "Full view" button or ArrowUp; scroll down, swipe up, Esc or
  "Back to page" closes. Mouse moves the scene a little; on phone drag sideways to pan (`--fx`). Don't name a body class `full` (that's the lantern layer: opacity 0).
- HQ hero text is in normal flow (`.under`), and hero heights scale with `--w`: check 820, 1100, 1536, 1920 and 2560 wide after any hero change.
- Moments (`slash`, `flyLight`, `sealFx`) are overlays fired by one capture-phase click listener that compares `snap()` before/after. They never touch data. Off with reduced motion.
- hq-v34: ticking the last habit opens `dayPop()` (stays up): "Review day" (`ddrev` → `finish('')`), then "Write daily review" (`ddj` → today's Daily entry). Works with reduced motion. Not shown once the day is reviewed.
- `.todayh`/`.libraryh` hide the page's own count line because the hero shows it. New pages need an entry in film()'s list, heroCopy and a `.<route>h` CSS rule (desktop + phone).
- Pictures: `art/*.webp` (all listed in sw.js ASSETS), Blender renders; how to redo them is in `_source/cinema/README.md`. Changing a picture = bump the version.
- Style he likes: dark, orange/red, Japanese/samurai, realistic, rounded fonts (Nunito), easy to navigate. He'll tweak it as he uses it.
- An earlier 3D mountain page (hq-v27/28) was dropped as hard to navigate.

## The Hall (hq-v32, approved by Bailey 23 Dec 2026)
- `HALL` in index.html ("THE HALL" blocks in the style and script; edit them there). One rendered 360 room (`art/hall.webp`, 6144x1365, latitude +-40) with a depth map
  (`art/hall-depth.png`, log scale 1-60 m) so the camera really moves. Seven bays, 51.4 degrees apart, in menu order, HQ at 0. Loaded only when opened.
- hq-v33: HQ opens in the Hall (launch with no hash or `#hq`; `body.boothall` = dark cover while it loads, 7s limit). `#today`, `#journal` etc. (alerts) go straight to the page.
  No data yet, no WebGL, or the picture fails = the normal page. Also opens from the Hall button or a second scroll-up / pull-down in full view.
- Framing (hq-v33): `vf()` = lens, `BW()` = how far in you stand, `P0()` = resting tilt (keeps signs clear of the menu). `foc`/`ff` + shader `Z,B` dim the neighbours once settled; they come back while turning.
- Drag/arrow keys look, tap a bay/its number/Open/menu name walks in.
  `HALL.on` = open. It only reads state; `info()` = the live numbers under the signs. If WebGL fails: a toast, and the page stays as it was.
- Scene source `_source/cinema/hall.py` (52 min render, needs lib.py + scenes.py) and `signs.py` (sign lettering). Adding or renaming a section means rendering the room again.

## The Valley (PREVIEW only, `preview.html` + `preview/v/`, started 23 Dec 2026, waiting for Bailey's yes)
- Replaces the Hall: ONE cohesive landscape (mountain, torii at its foot, HQ hall, pagoda library, writing hut, bell tower = settings, masked samurai meditating = habits). Click a place, camera flies in.
- `preview.html` is BUILT: `_source/valley/mkprev.py` takes index.html and swaps in `valley.js` + `grounds.css`. Edit those, not preview.html.
- Pictures per layout (wide = laptop, tall = phone, its own arrangement): day, over, gold, night (all lamps out) + lamps (added on top) + mask (R depth, G wind, B water). Render `world.py` (Blender, ~4 min a picture), masks in a separate run (memory), then `post.py`.
- Light = real sun height; weather = open-meteo.com with his place rounded to ~10 km, asked by button, kept in localStorage `hq_sky` on that device only. Never put his location in this repo.
- He wants (agreed order): 1 this world, 2 a unique menu for every place + different rewards for tick-only goals and milestone goals, 3 gamify it (unlock things by consistency). Signs must never cover a building; must feel smooth like a top game.

## Alerts (reviews + tasks)
- hq-v26: tasks too. `taskTimes()`: open tasks with a HH:MM time → `t-<yyyymmddhhmm>-<taskId>` at that time; dated tasks without a time → one
  `a-<date>` alert at 9am (TASK_HOUR) listing them. Words go in cache `hq-rem` ('./hq-rem.json'), which sw.js reads on push (kept across updates).
  Alerts refresh 3s after any save or synced change (PUSH_HOOK → pushSoon) if the task list changed. Done/deleted tasks drop out on the next refresh.
  Limit: a device only refreshes its own list when HQ runs on it, so a task ticked elsewhere can still buzz a closed device once.
- Uses **Jot's** reminder helper (https://jot-push.bailey-walsh.workers.dev/, code in the jot repo). Bailey chose sharing it (25 Nov 2026).
  HQ sends review times for the next 40 days with ids like `d-2026-11-30-w-m` (w = weekly too, m = monthly too); HQ's sw.js turns them into words.
  If Jot's helper changes its API, HQ alerts must be checked too. HQ's own helper was removed.
- Sub-page edits are stored in synced data as `pageEdits[id] = {title, md}` over the imported `hq-pages.json`.

## Data source
- Seeded from Notion on 25 Nov 2026. Library page text (and sub-pages) still to import — best route is a
  Notion export (Markdown & CSV, include sub-pages) uploaded to Claude, converted by script into `body`.
