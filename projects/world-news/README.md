# World News

**Paweł Sołoducha / Pablo Salafurka · 2026**  
News media / Video grid / Depth and IR tracking

**English** | [Polski](README.pl.md) · [Back to project catalogue](../../README.md)

## Art Note

World News reflects on the contemporary media landscape, in which the constant flow of information has become one of the primary ways of experiencing reality. Fragments of news coverage from different parts of the world form a multilayered structure of competing narratives, images and sounds.

The participant's presence and movement activate individual fragments of the broadcast, turning the body into an instrument of information selection. In trying to perceive and understand individual messages, the viewer simultaneously encounters the impossibility of grasping the whole picture. The installation addresses the attention economy, information overload and the influence of media on our collective perception of the world.

## Tech Note

World News uses a local library of news footage arranged into a configurable grid of video tiles. Depth images from Kinect v2 or infrared images from Leap Motion are converted into an interaction map. Local brightness or the participant's distance affects clip activation, scale, visibility, depth within the composition and audio playback. Low-resolution proxies prepared with FFmpeg help support the simultaneous playback of many video fragments. The program works with local footage rather than a live broadcast of all television channels.

## Interface and installation view

| Operator controls and interactive grid | Grid without controls |
| --- | --- |
| ![World News operator controls](images/01-interactive-grid-controls-archive.png) | ![World News grid](images/02-news-grid-archive.png) |

*These images document the exhibition edition. News screen areas have been locally blurred for publication of the documentation.*

## Public release scope

The public editions of One Eye Closed | VR and World News share the mechanisms for image generation, playback and interaction, without the library of news recordings used at the exhibition as a means of artistic expression. Users can supply their own media for which they hold the necessary rights.

## Downloads

| Archive | Role | Size |
| --- | --- | ---: |
| [OneEyeClosed_NEWS_v10_42_KINECT_FRAME_WATCHDOG.zip](https://drive.google.com/file/d/1n2L51FTKqe523U4pVuei2uTF_AMHqpD_/view?usp=drivesdk) | Full v10.42 package | 103.8 kB |

Archives contain code and launchers, not a fully provisioned runtime with all dependencies. Links were checked on 15 December 2026 through a connected Drive account; anonymous access, licensing and Windows runtime operation still need verification.

## Concept and mechanism

World News confronts viewers with competing news narratives and information overload. The distributed v10.42 application is an interactive video grid driven by depth or infrared images. This is one production variant; the country-specific multichannel loops and earlier subtitle experiments are not automatically part of this archive.

```mermaid
flowchart LR
    A[Lawfully sourced local videos] --> B[FFmpeg proxies]
    B --> C[Video tile grid]
    S[Kinect v2 / Leap IR] --> M[Interaction map]
    M --> C
    C --> D[Video and audio]
```

The grid plays local clips from `STORAGE/recent_news`, not a live broadcast. Proxies are created when a tile first activates; the package documents a default maximum of 160 × 90 px, 12 FPS, H.264 / AAC. A small library repeats clips. The grid installer skips Ollama and AI model downloads; subtitles are not displayed.

## Windows installation

1. Extract the ZIP into a new directory. On a new computer run `INSTALL_AND_START_NEW_LAPTOP.bat`; for an existing environment use `INSTALL_AND_START.bat`. The installer prefers Python 3.12, creates `.venv` and installs dependencies.
2. For migration, copy your own complete `STORAGE` directory, but not the old `config.json`. For a first test, use only videos you are allowed to play. Library filling starts paused.
3. Open http://127.0.0.1:8787/grid and click `START GRID` to unlock audio.
4. For Kinect v2, separately install Kinect for Windows SDK 2.0 and connect the powered sensor with its adapter. Select `KINECT V2 · DEPTH`. Click `CALIBRATE EMPTY VIEW` and step out during calibration.
5. Adjust depth thresholds, grid rows/columns and response parameters. Observe the depth map, valid pixel count, frame age and bridge restarts in diagnostics.
6. Alternative Leap IR input requires a compatible Ultraleap Tracking Service and permission to access IR images; select left/right IR and calibrate BLACK/WHITE and FLIP X/Y. This is not skeleton tracking.

## Troubleshooting

v10.42 adds a Kinect frame watchdog intended to reduce frozen silhouettes by restarting the bridge. This does not guarantee hardware stability. If `Microsoft.Kinect.dll` is missing, check SDK 2.0. For a black grid, inspect `STORAGE/recent_news`, proxy generation, grid startup and sensor status. See `README.txt`, `NEW_LAPTOP_README.txt` and the guides inside the ZIP.

No public library of broadcast footage is included. Do not redistribute cached broadcaster videos without rights. The final 12-display arrangement and exhibition settings remain a separate documentation task.

## Licensing and credits

Realised as part of a scholarship from the Polish Minister of Culture and National Heritage. Materials are being prepared for free learning and experimentation. Repository code is covered by the [licence scope](../../LICENSING.md); broadcasters’ footage and proxies are excluded. Do not publish keys, passwords, personal data or caches.
