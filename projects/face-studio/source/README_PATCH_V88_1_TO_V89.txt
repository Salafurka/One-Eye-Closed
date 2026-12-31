FaceTrack Studio v8.9 - by Salafurka

PATCH (requires existing v8.8.1):
- CLOSE the application first.
- REPLACE main.py and video_rtsp.py in your installed FaceTrack directory.
- KEEP settings.json and blob_overlay.py (v8.8.1 contour fix).
- START.bat -> VIDEO -> Configure overlays for /person1-/person50.
- Enable Mesh dots and Labels for desired streams (or Apply to all).
- Keep using rtsp://127.0.0.1:8555/person1 ... /person50 in TD.
- Existing saved False checkboxes remain OFF until you turn them ON.

Read README_V89_EN.md for details.
