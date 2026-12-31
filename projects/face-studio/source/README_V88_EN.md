# FaceTrack Studio v8.8 — by Salafurka

This release fixes missing Blob Fill in individual `/person1…/person50` RTSP portrait streams, adds adjustable opacity and scales expression captions within each portrait.

## Install over v8.7 without losing your configuration

1. Close FaceTrack Studio completely.
2. Back up the existing folder (recommended).
3. Extract the small v8.7 → v8.8 patch and copy **main.py**, **video_rtsp.py**, and the **NEW blob_overlay.py** into the existing FaceTrack Studio folder, replacing only the two existing Python files.
4. Keep your original `settings.json`, the `.venv` folder, downloaded MediaPipe/YOLO weights, FFmpeg and MediaMTX runtime.
5. Run `START.bat`; no reinstall is required.

## Main camera mask

In CAMERA → VIDEO OVERLAYS, turn on **Face blob fill**. Under **OVERLAY COLORS AND LINE WIDTHS**, choose **Blob fill** color and adjust **Blob fill opacity** from **0 to 100%**. At 100%, the detected face region is filled by a completely opaque color. Other annotations such as bounding boxes may still be drawn on top, but the underlying pixels inside the mask are no longer visible.

## 50 independent portrait feeds

In VIDEO, enable **VIDEO RTSP LIVE**, **STREAM INDIVIDUAL PORTRAITS** and person detection. Click **Configure overlays for /person1–/person50**. For each portrait you can independently enable **YOLO**, **MediaPipe**, **Labels** and **Blob Fill**. The new **Opacity** dropdown offers **Global, 0, 10, ... 100**. The Global choice follows the CAMERA opacity slider in real time. Use 100 to make a chosen portrait's face fully opaque regardless of global opacity.

Existing settings for portrait width and height still work (e.g., 360 × 640). Expression captions now scale down and shorten to remain inside the individual frame. The MediaPipe face contour for landmark objects was also fixed.

## RTSP paths unchanged

- Master video: `rtsp://127.0.0.1:8555/facetrack`
- 50-slot atlas: `rtsp://127.0.0.1:8555/portraits`
- Individuals: `rtsp://127.0.0.1:8555/person1` ... `person50`
- Audio voices: `rtsp://127.0.0.1:8554/voice1` ... `voice5`

The blob mask only covers regions estimated from detected faces; when a face is not detected, the system cannot guarantee masking that face. This is a creative overlay, not a certified privacy-anonymization solution. Large numbers of simultaneous RTSP encoders may impact performance.

## Verification

54 automated tests passed, including synthetic frame tests for 0%, 50% and 100% opacity, and a headless UI smoke test. Actual Windows RTSP delivery and real-camera performance are **not** verified in this environment.
