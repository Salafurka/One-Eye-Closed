# FaceTrack Studio v8.9 — Portrait Mesh Dots & Expression Captions

**Fixes for all individual portrait RTSP feeds:** `/person1` through `/person50` and the combined `/portraits` atlas.

- **Mesh dots:** per-portrait checkbox, independent of face outline and Blob Fill.
- **Expression text:** per-portrait checkbox; captions use the two strongest expression scores as in the master view, e.g. `F4 kiss_like:0.67 pout_like:0.63`.
- Captions use smaller type or multiple rows inside the cropped frame, including vertical portraits.
- Face tracking metadata now carries expression features into the portrait streaming compositor instead of discarding them.
- Existing v8.8.1 accurate `FACE_OVAL` Blob Fill opacity is preserved. Audio RTSP, video RTSP ports, OSC, YOLO and voice assignments are unchanged.

## Upgrade v8.8.1 → v8.9

1. Quit FaceTrack Studio completely.
2. Unzip the **patch** and replace **`main.py`** and **`video_rtsp.py`** in your FaceTrack Studio folder.
3. **Do not replace your `settings.json`.** Retain `blob_overlay.py` from the v8.8.1 contour fix.
4. Run `START.bat`.
5. In **ANALYSIS** ensure face detection is enabled. In **VIDEO**, turn on `VIDEO RTSP LIVE` and `PORTRAIT RTSP` if not already enabled.
6. Choose **Configure overlays for /person1–/person50**. Each row now has **YOLO**, **Outline**, **Mesh dots**, **Labels**, **Blob Fill**, and **Opacity**. Set Mesh dots and Labels for whichever portraits you want; use **Apply to all portrait streams** for all 50.
7. If you changed the code while TouchDesigner was connected, click `Reload > Pulse` once on the corresponding `Video Stream In TOP`.

**Local RTSP addresses:** `rtsp://127.0.0.1:8555/person1`, `.../person2`, through `.../person50`. Main output stays `rtsp://127.0.0.1:8555/facetrack`.

The **master CAMERA checkboxes** are independent of these per-portrait switches; enabling face dots only on the master does not automatically enable them on all 50 portraits.

## Caveats

A face must actually be detected and matched to that person's slot to draw landmarks and expressions. A temporarily occluded face will not have live mesh data. Portrait channels remain tied to tracking slots, not permanently identified individuals. Values such as `angry_like` are uncertain facial-expression heuristics, not proof of an internal emotion.

## Verification

Automated tests cover original functionality, portrait pixel changes, metadata preservation, adaptive caption drawing, all 50 per-slot settings, and a headless GUI smoke test. Windows/Tapo/TouchDesigner RTSP communication still needs confirmation on the target machine.
