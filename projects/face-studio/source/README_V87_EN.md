# FaceTrack Studio v8.7 — by Salafurka

Face tracking, YOLO object detection, 50 portrait RTSP outputs, 5 voice RTSP outputs, OSC and a fully English application interface.

## What's new in v8.7

- **CAMERA → VIDEO OVERLAYS:** independently turn off the face rectangle or the on-screen text (`F24 kiss_like`, smile, angry-like etc.). Additional switches hide/show person IDs, object names and voice tags without disabling their detections or OSC signals.
- **CAMERA → OVERLAY COLORS AND LINE WIDTHS:** choose colors for face, person and object bounding boxes; adjust their line thickness from 1 to 12 pixels. Blob, face-mesh and voice-tag colors are configurable. Changes apply without restarting the camera.
- **VIDEO → PORTRAIT CROPPING:** set independent **portrait WIDTH and HEIGHT**, e.g. 360 × 640 (vertical 9:16), 256 × 256 (square), 640 × 360 (horizontal 16:9). Both values must be even, from 64 to 1920. Portrait cropping preserves aspect ratio by using a matching viewport, instead of stretching people.
- **VIDEO → Configure overlays for /person1–/person50:** independent switches for **YOLO boxes**, **MediaPipe face boxes/contours**, and **expression labels** per output slot. Example: `/person1` clean, `/person2` with YOLO, `/person3` with MediaPipe and labels. A quick row can apply one combination to all 50 streams. Settings are saved in `settings.json`.
- The main `/facetrack` output and each portrait output have **independent overlay configuration**. The `/portraits` atlas still contains 50 square thumbnails, letterboxed when the individual portrait aspect ratio is not square.
- Existing audio RTSP, speech voices, OSC, object detection and tracking are retained.

## Installation / upgrade

If you already have v8.6:
1. Close FaceTrack Studio completely.
2. Copy `main.py` and `video_rtsp.py` from the patch archive into your existing v8.6 directory and overwrite them. **Do not overwrite `settings.json`.**
3. Run `START.bat` as before. There is no need to reinstall dependencies, YOLO models or the RTSP runtime.
4. Select the CAMERA tab for face-text and color/line-width controls.
5. Select the VIDEO tab for rectangular portrait dimensions and individual overlay controls.
6. Save settings. Changing portrait dimensions changes the FFmpeg video encoder, so click STOP then START and, if necessary, pulse Reload in TouchDesigner. Merely toggling overlays does not need an encoder restart.

For a fresh installation, extract the complete ZIP, run `INSTALL.bat`, optionally install YOLO with `INSTALUJ_YOLO.bat`, and start with `START.bat`. The RTSP runtime can be installed using `INSTALL_RTSP.bat` if unavailable.

## TouchDesigner (same computer)

| Data | Operator | Address |
| --- | --- | --- |
| Full annotated camera image | Video Stream In TOP | `rtsp://127.0.0.1:8555/facetrack` |
| 50-portrait atlas | Video Stream In TOP | `rtsp://127.0.0.1:8555/portraits` |
| Portrait 1 / 2 / 50 | Video Stream In TOP | `rtsp://127.0.0.1:8555/person1` / `person2` / `person50` |
| Voice 1–5 | Audio Stream In CHOP | `rtsp://127.0.0.1:8554/voice1` ... `/voice5` |
| Detection data | OSC In CHOP | UDP `9000` |

In each Video Stream In TOP use **Mode = Server**, **Active = On**, **Play = On**.

## Performance & important limitations

- Setting **50 slots** does not guarantee 50 detectable faces/people or 50 real-time encoders at high resolution. Start with **5 prewarmed streams**, **256 × 448** and **10 FPS**; increase based on CPU/GPU capacity.
- When a person's track is missing, its active RTSP slot shows black. It may be reassigned after the existing tracking grace period.
- “MediaPipe expression” descriptors are computed from visible facial motion and do not reliably identify a person's underlying feelings.
- RTSP/MediaMTX on Windows and real camera sources have to be tested on the user's machine. Code/unit tests are not a substitute for a successful camera-to-TouchDesigner check.
