# Cinematic look (preview)
- `build.py` (run from this folder) wraps the real `index.html` with `cine.css` + `cine.js` and writes `/preview.html`. No page content is changed.
- `art/*.webp` are Blender renders: `scenes.py` + `lib.py`, rendered with `pip install bpy` (Python 3.13), see `render_all.sh`. About 6 minutes a frame.
- Lit/unlit pairs (today, goals, journal, hq/hq_hot) are masked in the browser so ticks light the scene.
- `k.json` = outlines of the Japanese page names (Zen Maru Gothic, OFL). Font: Nunito (OFL).
