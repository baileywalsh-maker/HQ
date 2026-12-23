# Cinematic look: how the pictures are made
- `art/*.webp` are Blender renders of `scenes.py` + `lib.py` (`pip install bpy`, Python 3.13). `render_all.sh` lists them; about 6 minutes a frame at 1600x900, then saved as WebP quality 86.
- Lit/unlit pairs (today, goals, journal, hq/hq_hot) are masked in the browser so ticks light the scene.
- `k.json` = outlines of the Japanese page names (Zen Maru Gothic, OFL), already embedded in index.html as `KJ`. Font: Nunito (OFL).
- The CSS and JS live in index.html ("CINEMATIC SKIN" blocks).
