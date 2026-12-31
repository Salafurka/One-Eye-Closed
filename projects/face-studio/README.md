# Face Studio

**Paweł Sołoducha / Pablo Salafurka · 2026**  
Computer vision / Face tracking / OSC / RTSP

**English** | [Polski](README.pl.md) · [Back to project catalogue](../../README.md)

## Art Note

Face Studio confronts people with their own image as processed by machine vision systems. The participant's face, facial expressions, presence and behaviour become material for detection, classification and digital representation. The human being is simultaneously the observer and the object of observation.

The installation explores the discrepancy between a person's actual identity and their algorithmic portrait. The machine attempts to understand human presence through a limited set of data, creating its own fragmentary interpretation of the individual. The work addresses technological objectification, privacy and the limits of automated interpretation of human emotions and behaviour.

## Tech Note

Face Studio processes video from a USB camera or an RTSP network stream using computer vision algorithms. MediaPipe handles face detection and facial landmark analysis, while an optional YOLO module extends object detection capabilities. The application creates visual overlays and individual portraits; selected numerical data and text can be transmitted via OSC to TouchDesigner. The system also offers speech synthesis and independent video outputs, enabling multi-screen and multichannel installations. Expression classifications are algorithmic estimates rather than measurements of actual emotions or reliable identification of a person's identity.

## Interface and visual documentation

![Complete Face Studio operator interface](images/01-interface.png)

**Complete v9.1.2 application interface.** Settings on the left, annotated camera preview in the centre and OSC channel selection on the right.

<table>
  <tr>
    <td width="20%" valign="top"><a href="images/02-settings-camera.png"><img src="images/02-settings-camera.png" alt="Camera" width="170"></a><br><b>Camera</b></td>
    <td width="20%" valign="top"><a href="images/03-settings-analysis.png"><img src="images/03-settings-analysis.png" alt="Analysis" width="170"></a><br><b>Analysis</b></td>
    <td width="20%" valign="top"><a href="images/04-settings-video.png"><img src="images/04-settings-video.png" alt="Video" width="170"></a><br><b>Video</b></td>
    <td width="20%" valign="top"><a href="images/05-settings-audio.png"><img src="images/05-settings-audio.png" alt="Audio" width="170"></a><br><b>Audio</b></td>
    <td width="20%" valign="top"><a href="images/06-settings-osc.png"><img src="images/06-settings-osc.png" alt="OSC" width="170"></a><br><b>OSC</b></td>
  </tr>
</table>

*Click a settings screenshot to open it at full resolution.*

#### TouchDesigner integration

![TouchDesigner OSC / RTSP network](images/07-touchdesigner-network.png)

Example operator network receiving signals from the application.

## Settings and technical capabilities

| Tab | Features |
| --- | --- |
| **Camera** | Select USB camera index or RTSP feed. Independent overlays: face blob fill, contours, Face Mesh, bounding boxes, IDs, expression labels, object labels, pose keypoints and counter HUD. Colours, line weights and mask opacity are adjustable live. |
| **Analysis** | MediaPipe analyses faces and landmarks. YOLO can count people, detect selected classes from the 80 COCO categories, and estimate body pose and possible contact in a 2D image. Settings include the face limit (1-50), n/s/m model size, inference resolution, confidence threshold and detection interval. Higher accuracy requires more resources. |
| **Video** | Main annotated stream, portrait atlas and up to 50 individual RTSP slots. Face/head/body cropping, resolution, FPS, port and separate overlays for each portrait. More active streams increase encoder load. |
| **Audio** | Text-to-speech (TTS) with up to 15 independent voices, automatic assignment to detected people, individual speech rate and pitch, reactions to objects or expressions, Windows output selection, separate RTSP streams or HTTP WAV. OSC can carry current spoken text. |
| **OSC** | Destination IP and output port; the right panel selects individual channels including `/face_count`, `/people_count`, person entry/exit, triggers and speech signals. TouchDesigner receives values via OSC In CHOP and text via OSC In DAT. Default ports: 9000 and 9001. |

These modules can drive image, movement, sound and text in an independent TouchDesigner network. Tracking IDs are slots, not identity recognition. Expressions, age and possible contact are algorithmic estimates rather than confirmed properties or internal states. Actual concurrent detection and stream capacity depends on hardware.

## Downloads

- **[Face Studio v9.1.2 (ZIP)](downloads/Face_Studio_v9.1.2_AGPL.zip)** - full source and installer including the original Python/Tk repair.
- **[Source code and AGPL-3.0 licence](source/)** - all supplied application files, including launchers and tests.

Models and dependencies are acquired separately under their providers' terms. The installer has not been re-tested on Windows.

## Concept and features

Face Studio uses camera input, face detection and computer vision as artistic material. The software turns presence and expression-related signals into overlays, OSC data, video streams and audio outputs. Expression estimates are not reliable measurements of internal emotions or identity.

```mermaid
flowchart LR
    A[USB / RTSP camera] --> B[Computer vision]
    B --> C[MediaPipe / optional YOLO]
    C --> D[Overlays and RTSP]
    C --> E[OSC / speech synthesis]
    D --> F[TouchDesigner]
    E --> F
```

## Windows installation

1. Extract the new ZIP to a separate directory and run `INSTALL.bat`. The Python/Tk fix is already integrated.
2. If Python/Tk installation fails, run the included `FIX_PYTHON_INSTALL.bat`.
3. After success or CORE READY / YOLO FAILED, run `START.bat`. The latter message means optional YOLO still needs attention, not that every module works.
4. Select a USB or RTSP camera and check its preview. For Tapo C220 configure your own local stream and credentials; never publish an RTSP URL with a password. If the stream is reachable only from another PC, check routing and a possible MediaMTX relay.
5. Enable tracking and test one person, then several. Configure overlays, orientation and portrait dimensions. Enable only required outputs.

## TouchDesigner integration

| Output | Example from the package documentation |
| --- | --- |
| Main RTSP | `rtsp://127.0.0.1:8555/facetrack` |
| Portrait grid | `rtsp://127.0.0.1:8555/portraits` |
| Individual portraits | `rtsp://127.0.0.1:8555/person1` through `/person50` |
| Numeric OSC | UDP 9000, OSC In CHOP |
| Spoken text OSC | UDP 9001, OSC In DAT, `/voice1_speech_text` through `/voice15_speech_text` |

Enable required RTSP outputs and use `INSTALL_RTSP.bat` if needed. Fifty denotes available slots, not a guaranteed simultaneous tracking capacity. For text use `TouchDesigner_Live_15_Voices_Callback.py` and `TEST_TEXT_OSC.bat`. Replace localhost with the actual host IP for network use.

## Troubleshooting and privacy

Use `DIAGNOZA.bat`, `DIAGNOZA_VIDEO.bat`, `DIAGNOZA_PORTOW.bat`, `TEST_VIDEO_RTSP.bat`; inspect `install.log` and Python setup logs. If YOLO fails, begin with core detection. Blob Fill is not certified anonymisation. Do not publish face data, participant recordings, camera credentials or local settings. Do not assert that nothing is stored or transmitted without verifying the actual configuration.

## Licensing and credits

Realised as part of a scholarship from the Polish Minister of Culture and National Heritage. The author shares these materials free of charge for learning and experimentation. Third-party dependencies retain their own licences. Do not publish keys, passwords, personal data or caches.

**Application licence:** [AGPL-3.0-only](source/LICENSE). Complete source is available. The interface photograph depicts the author. The application is intended for artistic tracking of visible expressions, not assessment of inner emotions or identity. Do not use it to infer emotions in workplaces or educational institutions or for other uses prohibited under the AI Act. Inform participants of camera operation and data processing; do not share identifiable footage without an appropriate legal basis.
