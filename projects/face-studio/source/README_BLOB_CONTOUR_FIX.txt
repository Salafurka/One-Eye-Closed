FaceTrack Studio by Salafurka — Blob Contour hotfix for v8.8

This fixes the large oval / egg-shaped Blob Fill introduced in v8.8.
The Blob Fill now uses ONLY the original MediaPipe FACE_OVAL outline,
just as v8.7 did. The slider still controls opacity 0–100% for
both the main video and individual /person1–/person50 streams.

INSTALL:
1. Close FaceTrack Studio completely.
2. Copy blob_overlay.py into the existing v8.8 application folder.
3. Confirm replacement of blob_overlay.py.
4. Launch START.bat. No reinstallation is needed.

IMPORTANT:
- Do not overwrite settings.json.
- No changes to RTSP or audio ports and no need to reconfigure TD.
- A face MUST be found by MediaPipe for the Blob Fill to be drawn.
  When face landmarks are lost, no generic ellipse will be drawn.
- This cosmetic overlay is not a certified face-anonymization mechanism.
- For a full-color polygon, choose Blob Fill Opacity = 100%.

Validation: 58 local Python tests passed, including portrait crop tests.
Windows/TouchDesigner integration was not available in this environment.
