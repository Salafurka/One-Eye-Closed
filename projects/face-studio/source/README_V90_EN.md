# FaceTrack Studio v9.0 — Box-attached labels in portrait RTSP feeds

This update fixes labels in `/person1` … `/person50` and `/portraits`:

- **Expression labels:** `F24 kiss_like:0.67 pout_like:0.63` now appear directly beside the corresponding **face bounding box**, not in a fixed banner at the very top of the portrait.
- **Person labels:** `PERSON 9` appears attached to the green person bounding box.
- **YOLO object labels:** objects now show their COCO name **and confidence**, such as `tv 0.38` or `chair 0.39`, attached to their orange object box. Previously the portrait compositor discarded the confidence value and did not draw object class labels.
- Positioning, font size, wrapping and clipping are recomputed for each portrait's own pixels, including tall 9:16 feeds and narrow crops.
- Text is drawn after all boxes/dots so that overlays cannot cover it. The face caption remains on a subtle dark background with a bright side marker; YOLO labels have the respective bounding-box color.
- Existing independent per-portrait switches are unchanged: **YOLO** controls person/object boxes and their labels, **Expression text** controls the face-expression label, **Mesh dots** controls MediaPipe dots. Blob Fill and its opacity remain unchanged.

## Upgrade v8.9 → v9.0

1. Close FaceTrack Studio completely.
2. Extract the PATCH ZIP, copy `video_rtsp.py` and (for the updated title) `main.py` into the existing application folder, and overwrite the old files.
3. Keep your `settings.json`, `.venv`, downloaded models and `blob_overlay.py` as they are.
4. Launch `START.bat`. Keep VIDEO RTSP LIVE and PORTRAIT RTSP enabled.
5. In VIDEO > **Configure overlays for /person1–/person50**, enable **YOLO** to see PERSON / chair / tv etc. name labels next to the relevant boxes, and **Expression text** to see the face's expression label next to the face box. They can be enabled independently. Use Apply to all for all slots if desired.
6. In ANALYSIS enable YOLO person counting and YOLO COCO object detection for the objects you want to display.
7. TouchDesigner streams are unchanged: `rtsp://127.0.0.1:8555/facetrack`, `/person1`, `/person2`, ..., `/person50`; audio remains on 8554. If the old image is cached, pulse Reload in Video Stream In TOP.

This update does not change the main camera overlay or the audio/OSC server.

## Validation

64 local automated tests passed, including tests for box-relative captions, confidence metadata and independent YOLO/face-label settings. A synthetic portrait was visually inspected at 360×640. Live RTSP playback from a Windows computer into TouchDesigner has not been verified in this environment.
