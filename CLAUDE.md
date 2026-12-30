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

## Cinematic look + the Valley (hq-v30 to v36, approved by Bailey)
- HQ opens in ONE cohesive landscape: mountain, torii at its foot = Goals, great hall = HQ, lantern path = Today, pagoda = Library, writing hut = Journal, bell tower = Settings, black ronin standing on a rock = Habits.
  Launch with no hash or `#hq` opens it (`body.boothall` = dark cover while it loads, 7s limit). `#today` etc. (alerts) go straight to the page. No data yet, no WebGL, or a picture fails = the normal page.
- Code: blocks "PLACES" and "THE VALLEY" (style), "HONOUR", "CINEMATIC SKIN", "THE SKY", "THE VALLEY" (script; still called `HALL`/`#hall` inside). Edit index.html directly. They only read state, except `gameCheck` and the unlock on/off switch.
- Each page's top scene = `closeUp(page)`: `art/x/<page>_{day,gold,night}.webp` + `_lamps.webp` (light alone, added on top). Live state: hq blade heats to the main goal's % (`.blade`), today's 8 lanterns light with habits done (`LAN` = where they are), goals path, journal lamp dim unless a review waits. The library pictures are mirrored so the title sits clear.
- **The flight (v36, his words: "clean and uninterrupted all the way"):** `enter(k)` renders the page behind the valley first, then `flyView(e)` moves the valley picture and the page's own picture together about the same spot (`anc` in `MAPS` and `CL` = centre + size of a metre in each), melts one into the other and ends exactly on the page's picture; `land()` then shows the page. Back to the valley = the same in reverse. Never add a fade to black, a jump or a scale animation at the end (`body.flown` stops the slow push). If a scene moves on its page (`--ty`, `--fx`, `--sh`), nothing else needs changing: it is measured.
- Every place has its own table: Today = lantern ticks + tasks as path stones, Habits = `dojo()` name plates, Goals = `climb()` mountain trail, Journal = `openBook()`, Library = `shelves()` (area filter), Settings = `bellTower()` (ring = Sync now), HQ = banners + `record()`.
- Rewards (`REWQ`/`rewNext`, one at a time, never over a pop-up or while typing): milestone = you climb to the next lantern; goal with milestones = summit + sunrise; goal you tick = wooden wish plaque stamped and carried off with petals; unlock / new rank = seal + what is new.
- **Honour (v36):** points from what is already saved (`facts`, `honourOf`, `HON`), ranks `RANKS`, unlocks `UNL`. Stored in `S.game={top,got,off,hi}` only; `top` and `got` never go down (merge = max / union). To add an unlock: one line in `UNL`, plus either drawing in `earned()` / the aurora in the shader, or a cut-out picture (`UB` = its place).
- Pictures in `art/x/` per layout (wide = laptop, tall = phone): day, over, gold, night (lamps out) + lamps + mask (R depth, G wind, B water) + cut-outs of unlocks (`wide_day_banners.webp` ...). Any picture change = bump the version and list new files in sw.js.
- Redo a picture: `_source/valley/` (README there). Bailey rejected a clay-looking samurai and a seated one: keep real cloth, black lacquer, fine detail.
- Light = real sun height; weather = open-meteo.com with his place rounded to ~10 km, asked by button, kept in localStorage `hq_sky` on that device only. Never put his location in this repo. Frames too slow = it lowers its own resolution (`q`).
- Full view: `fullView(on)` puts `body.wide` on; fresh scroll-up / pull-down at the very top, the button or ArrowUp. Don't name a body class `full`. After any hero change check 820, 1100, 1536, 1920, 2560 wide and phone.
- hq-v34: ticking the last habit opens `dayPop()`: "Review day", then "Write daily review". Not shown once the day is reviewed.
- Style he likes: dark, orange/red, Japanese/samurai, realistic, rounded fonts (Nunito), easy to navigate, Ghost of Tsushima feel, no lag. Signs must never cover a building.
- Ideas for later: seasons (spring, summer), more ranks.

## Samurai on the Habits page (hq-v37)
- Design (his words: "keep it simple"): flat low hat, face in black shadow (no eyes or features), thin cloth mask over nose and mouth. Don't add a detailed face or hard mask; he rejected several.
- Cape moves with the real weather: `ronin()` + `blow()` (replaced in hq-v39 by `LIVE`). In the valley the cape and hakama are wind-moved through mask G.
- War banner cut-outs (`*_banners.webp`): the outer pairs were erased so they don't sit behind the signs. If re-rendered, erase them again.
- Source: `_source/valley/` (`ref2.py` builds the samurai, `compose.py <pages...> valley` pastes into art/v; restore the webps with git before re-running valley mode).

## Richer valley, weather and unlocks (hq-v38)
- **Pictures now live in `art/x/`** (new folder = an old saved copy can never mix with new pictures). Changing pictures again: new folder name + `VDIR` + run `_source/valley/swlist.py` (writes the lists in sw.js). sw.js: `CORE` must save or the update waits; `ART` is saved one by one and can never block an update.
- Each place has its own look: Today = kanji lanterns + spider lilies, Habits = samurai + maple, Goals = rope and paper streamers on the gate + wish rack, Journal = bamboo + raked stone garden, Library = golden ginkgo, Settings = blue hydrangea, HQ = red curtain with the house mark, pond = lily pads. `AIR` = what drifts through each page.
- Shader: cloud shadows, stars, real moon phase, sun rays, water glints, rings on touch (`rip`), rain rings, wet ground, lightning, settled snow. `*_snow.webp` = where snow lies (valley: grey map; pages: white cut-out via `snowOn`). `SKY.now().cover` = real snow depth from open-meteo, falls back if that field is refused.
- `film()` rebuilds the page scene by itself when the light or snow changes (`HLK`).
- Sound (`SND`): made in code, off until tapped, kept in localStorage `hq_snd` on that device.
- **Unlocks:** `UNL` = 24, last field = which section earns it. `S.game={top,got,off,hi}`; `hi` = best count ever for each stat, so deleting old tasks never sets progress back. Always go through `gameFix()` (repairs wrong shapes). Merge = max / union / earliest date. `HALL.peek(id)` shows one in the valley, earned or not (`PEEK`, never saved).
- A new unlock: line in `UNL`, picture `un_<id>.webp` (`_source/valley/thumbs.py` takes them), drawing in `earned()` or a cut-out (`UB`, `UNL=a|b|c` in world.py, `finish38.py unlock`), place in `SPT` if not a cut-out. The tests check the pictures exist.
- Class names already used elsewhere in the app: `ring`, `peek`, `sw`, `full`. Check before naming.
- Render: `full2.sh` then `finish38.py valley|unlock|close|snow`. About 4 hours on 2 cores.

## Real wind + the living samurai (hq-v39)
- Pictures are in `art/x/` now. `*_move.webp` = wind map (R how far it can travel, from its own root or hanging point; G one number per plant; B kind: .125 body, .25 leaves, .3125 trunk, .5 grass, .75 hanging cloth, 1 banner). Made by `motion` in world.py, then `move.py`. Keep them lossless. Unlock cut-outs have their own (`wide_move_banners.webp`).
- `WINDGL` = one wind function used by the valley and by every page (`LIVE`). Tune wind there only.
- `LIVE` draws each page's scene on `canvas.ronin` (one shared WebGL canvas, copied). The normal pictures sit underneath, so with no WebGL the page still looks right. It pauses while the valley covers it or the page is scrolled away, and lowers its own sharpness (`q`) if slow.
- Samurai: `body()` = breathing, weight shift, head turns (`mind`), hand; `Cloth` = cape and hakama, chains that keep their length. `habits_<light>.webp` has no man in it (`plate.py`); he is `habits_<light>_{man,cape}.webp` on top.
- Living unlocks (koi, cranes, lanterns) are drawn through the same camera as the picture (`VW`, `MP`) and melt with it in the flight. Never fade them separately. `front()` cuts out what stands in front of the pond.
- `film.py` = steps the clock and films it frame by frame.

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

## Seasons, living rooms, self-filling reviews, patterns, goal planning (hq-v40)
- **Seasons:** `SEASON()` = `S.season` (pinned in Settings, synced) or the month. Winter = its own pictures in `art/x/win/` (`PIC(name)` picks the folder; not saved up front, saved as they are seen).
  Spring / summer = the autumn picture repainted in the shader (`SEAGL`), using `<place>_sea.webp` (R maple and red flowers, G grass, B ginkgo and shrubs). Tune the colours there only.
  Changing any valley picture = also redo its winter version (`SEASON=winter` in `_source/valley/world.py`, then `winpost.py`) and its map (`world.py ... season`, then `sea.py`).
- **Rooms:** `ROOM` draws on `canvas.room`: HQ = bamboo and branch shadows on the paper wall (`hq_paper.webp` = where the paper is, `rooms.py` makes them), a glint on the blade, dust; Journal = live flame, steam from the cup.
- **Reviews:** `autoPanel(j)` / `draftFor` fill in from the logs; nothing is written into the review unless he taps "Use this". Filing a review stores `j.auto` (goal progress that day) so the next one can say what moved.
- **Patterns:** `patterns()` only speaks when there are 21+ reviewed days and the difference is far beyond chance (z > 2.4). Keep it that strict.
- **Goals:** optional fields `start`, `deadline`, `nowat`; `pace(g)` = on track / behind, `goalLine(g)` = the weekly nudge, `yearRoad()` = the year, `openPlan()` = the planning sheet.
- The morning brief (`briefHTML`) and ticking from the valley (`quickHTML`, `quick()`): on for everyone since hq-v41.
- He said no to: quick add in the valley, trading numbers in HQ.

## Live link, dated copies, fault log, weekly read (hq-v41)
- **Live link (`WIRE`):** worker `hq-live` (code `_source/live-worker/`, deployed by the `HQ live link` workflow in the **jot** repo, which holds the Cloudflare key; bump `hq-live-retry.txt` there, read `hq-live-status.txt`).
  It passes locked messages between his devices; key = `live.json` in HQ-sync, never in this repo. It stores nothing but the locked alert words. GitHub stays the real copy: if the link is down, sync works as before.
  Only changed records are sent (`flat` / `flush`). A record with an unsaved change here is skipped (`tag` = fingerprint of the old value lets clean follow-ons through). `fresh` / `over` / `rebase` stop a slow GitHub merge taking a live change away again. Don't simplify these without running the two-device test.
- **Dated copies:** `bkDaily` keeps the last copy of each day in `HQ-sync/backups/` (60 days, then one a month). `bkBack` saves `undo-…` first, then writes straight up as the agreed copy (a merge would drop old repeating copies).
- **Fault log:** `faults-phone.json` / `faults-computer.json` in HQ-sync: errors + frames per second per page (`fps`, `q` = own sharpness). Read these first when he says something is slow or broken. No personal data in them.
- **Alerts:** `devices.json` in HQ-sync = devices with alerts on. Any HQ device refreshes the list for all (`others` in jot-push `sync`). `a-<date>` at 9am is now the daily morning brief. sw.js reads the newest words from hq-live, then the list saved on the device.
- **Weekly read:** scheduled task "HQ weekly read" (Sundays) writes `ai-review.json` in HQ-sync: `weeks[<Sunday>]={at,summary,good[],watch[],change}`; `aiCard(j)` shows it in the weekly review.
- hq-v42: the lamp layer lies over the scene, so `unlit()` cuts the samurai's shape out of it (it shone through him at night).

## Outlook calendar and the opening film (hq-v43)
- **Calendar (`CAL`):** `S.cal.u` = his published Outlook ICS link (synced, private). hq-live `/cal` fetches it (Outlook links only, only for HQ, nothing kept). `CAL.on(date)` = events for a day; shown by `calList` on Today, tomorrow, week / month, brief and the 9am alert. Read only.
- **Opening film (`INTRO`):** `art/film/<season>_{wide,tall}.mp4`, played on EVERY open and refresh, whatever page it was on (hq-v45, his ask), then the valley. Saved copy (cache `hq-film`) or streamed; not ready in 4s = the valley's own move. Tap = skip. Exceptions: `?alert=1` (a tapped alert) and `sessionStorage hq_quiet` (HQ's own midnight refresh). The valley rests while the film covers it (`INTRO.covers`). It ends on the valley's own camera and melts into the live valley, so its box comes from `HALL.box()`.
  Rendered from the real 3D valley on GitHub's free computers: branch **film** (own README, `shot.py` = camera move, change `go.txt` to start). It uses up to 20 machines, so other workflows (Pages, Cloudflare helpers) wait while it runs. A new season = `SEASON=` in go.txt, copy the two mp4s here, add it to `HAVE`.
- CSS: `.cal` is the habit calendar; Outlook events use `.evs` / `.ce`.
- Alerts (hq-v45): sw.js only focuses a window inside its own scope (Jot, TRADER etc. share the web address) and posts `{go:'#page'}` to it.

## Sound, focus, touch, new unlocks (hq-v46)
- **Sound (`SND`):** all made in code. Three levels (nature, music, taps) in localStorage `hq_mix`, on/off in `hq_snd`. `PL` = how loud wind, leaves, water, brook, fire are at each place. `string()` = plucked koto (tuned to 0 cents, keep the `N`/`fr` maths). `FX` = one sound per action, call with `SND.fx(name,arg)`. Unlocks `flute` and `drums` join the music (`HEARD`).
- **Focus (`SIT`):** incense timer. Finished sittings (5+ min) in `S.sits` [{id,date,min,task}], merged like tasks and sent on the live link. The one burning now is `hq_sit` on the device. Opens from anything with class `sitb`.
- **Valley picture:** `glow()` = light hanging round lit lamps (texture 7), `uP` = the light that follows the pointer, `uE` = jade, moon, mist, film finish (finish fades out during a flight so it lands exactly on the page picture), `uR` rainbow, `uM` where the harvest moon rises. `touch()` = sparks / leaves / snow / a shooting star where he taps.
- **Page to page:** the old scene is moved into `.pgout` and glides off, `.glide` comes in, cards rise (`#app.pgin`, only on a page change). `ghost` is a button class: never reuse it.
- The brief is one line above 1060px wide so it can't cover a sign.

## Focus stats, search, send-off, idle, auto-update (hq-v47)
- **Focus stats:** `focusCard()` on Habits (28 days, tap a day to edit or delete a sitting), in the reviews through `autoFacts(j).sits`, and one pattern (`foc`). A sitting keeps the task's name in `what`, so deleting the task loses nothing.
- **Find (`FIND`):** Ctrl+K, `/` or `.fnk`. `index()` = everything that can be found; new kinds of record go there. `goTo(page, then)` waits for the flight to land first.
- **Send-off (`sendOff(j)`):** filing a daily review releases its lantern among one for each of the last 90 reviewed days (brightness = rating). Weekly and monthly keep the seal.
- **Page scenes:** `LIVE` has the light that follows the pointer (`PLT`), the film finish and `.glw` (glow round the lamps). A tap = `pageBurst` + that page's sound.
- **Idle cinema:** `idle()` in the valley after 45s (`body.vidle`); the first tap only wakes it.
- **Auto-update (`UPD`):** reads sw.js for a newer number every 10 min and on return. Away over a minute and nothing half typed = refreshes itself, once per version (`hq_upd`); otherwise a button. sw.js loads the page with `no-cache`.
- Fault log ignores errors from browser add-ons.
- **Films:** one autumn render on branch `film` also gives spring and summer (`finish.py`, same colours as `SEAGL`). Files `out/{autumn,spring,summer}_{wide,tall}.mp4` go to `art/film/<season>_<layout>.mp4`, then add the season to `HAVE`.
- **Scrolling (hq-v48):** the valley eats the wheel, except over something that can scroll (`scrolls()`). Any new pop-up: `overflow-y:auto`, and add its id to `POPS` so the page behind doesn't react.

## Year in lanterns, armour, focus from a task, sunrise film (hq-v49)
- **Year (`YEAR`):** one lantern per day of a year; laptop = weeks across, phone = weeks down with scrolling. Reads `S.journal` and `score()` only. Opened by anything with class `yrb`.
- **Armour (`ARMS`, `ARMOUR`):** a set per rank from Master (index 5) up. `arm_a.webp` / `arm_b.webp` say which part is what, so any colour set works on the existing pictures. `S.arm` = chosen (synced), empty = best earned. `ARMP` = preview, never saved. New set = one line in `ARMS`. Maps made with `ids.py` (branch film): the habits camera, one flat colour per material.
- **Focus from a task:** `data-sitgo=<task id>` → `SIT.begin(id)`.
- **Opening film by light:** `GOLD={season:1}` = that season has a sunrise film (`<season>_gold_<layout>.mp4`), used whenever it is light outside; night film after dark. Render: `LIGHT=gold` in go.txt on branch film.

## Evening walk, year film, streak guardian, festivals, weather on pages (hq-v50)
- **Evening walk (`WALK`, `#wlk`):** plans tomorrow one card at a time: left over today, six from the pool (next goal step first), anything new, then the day with editable times. Back undoes. Finishing ticks the habit whose name contains "plan tomorrow". Opened by anything with class `wkb`; the brief offers it from 6pm.
- **Year film (`RECAP`, `#rcp`):** slides built from saved data only (`build()`), a slide is skipped when there is nothing to say. Opened by class `rcg`; the brief offers it 31 Dec to 7 Jan. Early January plays the year before.
- **Streak guardian (`GUARD`):** from 8pm with 3+ perfect days at stake the valley dims to Habits and the brief lists what is left; one alert at 9pm (`t-<day>2100-guard`). `S.guard='off'` = off (synced, Settings).
- **Festivals (`FEST`):** dates that lend an unlock for the day. Add a line to `D`; harvest moon dates are listed to 2031. New Year's Eve also rings the temple bell from 23:45.
- **Weather on pages:** `pageBolt` (storm flash + thunder), rain and snow shadows on HQ's paper wall, roof drops indoors, snow hush.
- **Phone menu bar:** its real height is measured (`--nav`, `NT` in `fit()`); never assume it, iPhone's is taller. Anything above the bar uses `--nav`.
- More class names in use: `hb`, `wb`, `wl`, `wc`, `ghost`. `body` has `data-r`.

## Goal mountain, letters, week ahead, sword, undo (hq-v51)
- **Goal mountain (`climb()`):** a rendered mountain (`art/x/mount_{day,gold,night}.webp`, 1600x900) with the trail, a camp per milestone and the climber drawn over it. `TR` = the trail in picture pixels (from `trail.json`, made with the render). New picture = new `TR`. Rewards use the same drawing: the view follows the climber (`viewBox`), a finished goal pulls back and melts to sunrise. Source `_source/mountain/` (hgt.py = shape, er.c = rain erosion, mr.py `<light> <pct> <spp>`; needs `lib.py` from branch film).
- **Letters (`LETTER`, `#ltr`):** `S.letters=[{id,from,to,text,read}]`, merged and sent live like sittings. A sealed letter's words are never shown, searched or put in an alert. Half written one = `hq_letter` on the device. `sinceThen(from)` = what changed since it was written. Opened by anything with `data-ltr` (`new`, `due` or an id).
- **Week ahead:** `WALK.open('week')` or class `wkb` with `data-wm="week"`. Friday to Sunday plans the next week, otherwise the rest of this one. Asks for one step for any active goal with nothing planned. Offered by the brief on Sundays.
- **Sword (`SWORD`):** `art/film/sword.mp4` plays once a day when the last habit is ticked, then `dayPop()` over its last frame. Kept in cache `hq-film`. Not in the valley. Source `_source/mountain/sword.py` (needs `monk_j.blend`, built by the film scripts).
- **Undo (`UNDO`):** `commit('... deleted')` shows an Undo button for 8 seconds; it compares the saved copy with now, so any new delete gets it for free if its message contains "deleted" and its list is in `L`. Task deletes no longer ask first.
- Full-screen layers use `overflow:clip` (hidden ones can be scrolled by a focused box).
- More class names in use: `un`, `r`, `lts`, `ltp`, `camp`, `mcd`.

## Opening film for every season (hq-v52)
- All four seasons have a night film (`HAVE`). Only the season in use is kept on the device. Sunrise films (`GOLD`) are not made yet.
- Branch film: `git fetch origin film:refs/remotes/origin/film` (a plain fetch skips it).

## Typing must always work (hq-v53)
- The opening film's key listener was never removed, so no box took any typing after it played. A listener added with `true` must be removed with `true`. Anything that catches keys first must let go when `inBox(e)`.
- Test with the film ON (the old checks skipped it): `_source/tests/type_check.py` plays the film, then types in every box.
- A new sheet whose backdrop closes it: add its act to the `data-stop` line in the click handler.
- Reviews wait until they are filed. Filing stores `filedOn` and `late` (filed after its own date); reopening does not change them.

## Drawers stay put (hq-v54)
- A drawer that redraws itself keeps its scroll place and half typed text (observer after `fitAll`), keyed on `UI.openJ/openD/openPlan/stack`. A new kind of drawer must set one of those.

## Blade, wall shadows, full sweep (hq-v55)
- **HQ blade:** `.cold.blade` = `hq_steel_{day,gold,night}.webp`, real steel cut to the blade's outline, shown from the main goal's % to the tip. Made by `_source/rooms/steel.py` from the scene pictures: rerun it if those change. (The old tint was a straight-edged box and showed as a dark block on the stand.)
- Wall shadows (`sway`) are drawn in whole pixel rows with no overlap, or strips show.
- **Sweep scripts:** `_source/tests/sweep_*.py` = every page at 5 sizes, every button pressed, 54 journeys, two pretend devices syncing through a pretend GitHub. Run before a big release. They need `HQ_DATA` (private copy of hq-sync.json, never in this repo).

## Smooth (hq-v56)
- He asked for smoother birds, koi, lanterns and "overall feel". Rules now: everything moves by time (`dt`), at full screen rate (no 30 fps caps), turning and speed always ease, no `Math.random` in movement.
- **Cranes:** `sp_crane.webp` = 48 poses (8 x 6 cells, 240 x 228), made by `_source/birds/crane.py` then `sheet.py`. Each bird beats 3 to 4 times then glides (pose 13).
- **Koi:** steer by `WT.at` (how open the water is, 0 to 1), so they curve away from the bank. Drawn whole on `KC` first, then laid on the water.
- **Sprites:** always draw through `shr()` (a copy near the drawn size), never a big picture scaled down each frame: that shimmers. Glows = `glowS()`.
- **Wind:** pictures use `SKY.gust()`, which only changes while nothing is on show (clouds jump otherwise).
- **`GLIDE`:** `renderNow` takes a `snap()` before and `run()`s after: rows (`.item`, `.lc`, `.dueb`, `.edp`), cards and bars glide from their old place. A new kind of row needs a `data-id`. Close a sheet with `GLIDE.shut()`, not by emptying #modal.
- **Films** are 60 pictures a second: render at 24, then `_source/mountain/ip60.py in out`, named `<season>_<layout>_60.mp4` and `sword_60.mp4`.

## Travel mode and Light mode (hq-v57)
- **Travel mode:** card on Habits (`travelCard`, `tripFlip`, `tripDate`). `S.trips=[{id,from,to,plan?,off?,go?}]` (merged and sent live like sittings), `h.tr={on,days,from?}` = on the travel list, `h.tonly` = made for travelling only (`active:0`).
  Which list counts goes by the DATE: always ask `due(ds)`, `dueOn(h,ds)` or `hOn(h,ds)`, never `h.active` alone. A finished trip freezes its list in `plan`. COACH's gym plan is not used while away.
  Switching after today is reviewed takes effect tomorrow (`go` / `off`). A day away with nothing due doesn't break a run (`restDay`, `runsOn`).
- **Light mode (`LITE`):** this device only (`hq_lite`, never in `S`). `film()` draws only the words, `HALL.open` / `INTRO` / `SWORD` / `sendOff` step aside, the brief shows on the HQ page. All the counting is the normal code: never put rules about data behind `LITE`.
  sw.js knows through `./hq-lite` in cache `hq-rem`: opens the saved page at once, unsaved pictures get a blank, updates carry the old pictures over. Anything new that downloads or animates must check `LITE`.
- **Weak internet, everyone:** page not answered in 4s = saved copy; picture updates only fetch what changed; GitHub calls give up after 45s; the notes file is only downloaded when it changed. Boot over 5s offers Light mode (`#ltof`).
- **Sky when away:** clock more than 2.5h off the saved place = that place's sun and weather are ignored (`far`), and the place is refreshed only if the phone already allows it.
- Test the saved-copy behaviour with a server that hangs, not just one that is off.

## Goal cards and goal pages (hq-v59)
- Goals page = year road on top, then one card per goal (`gCard`), Achieved below. Tap a card = `gPage(g)` inside the Goals page (`UI.goal`, cleared on leaving). Road lanterns and list rows open the same page (`data-gopen`), hover shows `#yrtip`.
- **Card art (`gArt(g,w,h)`):** painted in code on a canvas, no picture files. World chosen from the title (`GTH`: voyage, harvest, summit, strength, hearth, grove; else by area, else lanterns). Seeded by the name; brightens with progress. He likes the ship (don't change it). Everything in a painting must be joined to the ground or water: he rejected a waterfall that came from nowhere.
- Delete on the goal page (`data-gdel`) keeps tasks and has Undo.
