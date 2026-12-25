# How the valley's pictures are made
Blender as a Python module (`pip install bpy`), CPU only, about 1 to 5 minutes a picture.
- `ronin.py` + `mhbody.py` (posed CC0 MakeHuman body) -> `monk.blend`; `mjoin.py` -> `monk_j.blend`, which world.py loads. `mk.sh` runs all of it with test shots.
- `world.py <out prefix> <size %> <samples> <cams> <variants> 1` renders. `CAMS` = every camera. `LAYOUT=tall` = the phone arrangement, `BOX=x0,x1,y0,y1` = only a window. Masks in a separate run (memory).
- `world_x.py` = the same world plus the unlockable things (`UNL=1`; `NOBAN=1` leaves the banners out).
- `all.sh`, `unl2.sh` = the exact runs used for hq-v36. `finish.py close|valley|unlock` = patch, grade and save into `art/v/`; writes `ub.json` (places of the cut-outs = `UB` in index.html).
- `anc.py` = where each place sits in the valley and in its close-up (`anc`, `CL`, `LAN` in index.html). Run again if a camera or a place moves.

## hq-v38
`lush.py` = materials + planting (imported by world.py). Unlockables are inside world.py now: `UNL=a` (blossom, bridge, cape, fire), `b` (banners, boat), `c` (carp streamers, laptop only). `sprites.py` = koi, cranes, lanterns. `snow` in the variants list = where snow lies. `finish38.py` replaces finish.py/compose.py. `shots.py`, `thumbs.py` = test screenshots and unlock pictures (Playwright).
