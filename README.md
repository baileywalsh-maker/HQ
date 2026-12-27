# HQ opening film
This branch only makes the film. The app is on `main`. Change `go.txt` and push: 40 jobs render the frames, `out/open_{wide,tall}.mp4` appears here.
The last frame is exactly the valley picture's camera (`CAMS`), so the film melts into the live valley.
`SEASON=autumn` also makes spring and summer from the same render (a season map per frame, painted in `finish.py`, same rule as `SEAGL` in the app): `out/{autumn,spring,summer}_{wide,tall}.mp4`.
