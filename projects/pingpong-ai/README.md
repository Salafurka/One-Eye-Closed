# PingPong AI

**Paweł Sołoducha (Pablo Salafurka), 2026**  
Generative installation | Image-to-image / ComfyUI / LAN / screen capture

[Project catalogue](../../README.md) · [Polski](README.pl.md)


## Art Note

PingPong AI develops the idea of Utopia and Dystopia through a process of continuous generative reinterpretation of images. Visual material taken directly from the world of Dystopia becomes the starting point for two opposing narratives created by artificial intelligence. Successive iterations may drift away from the original image, producing autonomous visions of alternative realities.

Artificial intelligence acts not only as a creative tool but also as an active intermediary in the process of perceiving the world. The installation draws attention to how models, their training data and human instructions shape generated realities. It asks who authors visions of the future in a world where images increasingly emerge through the algorithmic interpretation of other images.

## Tech Note

PingPong AI uses two parallel image-to-image generation processes based on diffusion models running through ComfyUI. In the exhibition configuration, a separate ScreenGrab Sender module captures the Dystopia render from Unreal Engine and transmits frames over the local network to the application's receiver. Each generative process uses its own model and text prompts; the available feedback mechanisms allow earlier results to become inputs for subsequent iterations and to be periodically mixed with the source image. Motion interpolation between generated frames supports smoother presentation. The processes can run on separate GPUs or networked computers, and both streams can be displayed independently.

## Interface and visual documentation

![Original PingPong AI operator interface](images/01-operator-interface.png)

**v1.8.1 Coherent Morph interface.** Original capture of the running application in Strict PingPong mode; the receiver key is masked for publication.

#### Utopia / Dystopia - generation examples

Seven paired screenshots: Utopia on the left and Dystopia on the right. These document the application output rather than externally generated mock-ups.

![Utopia / Dystopia - example 01](images/comparison-01.png)

![Utopia / Dystopia - example 02](images/comparison-02.png)

![Utopia / Dystopia - example 03](images/comparison-03.png)

![Utopia / Dystopia - example 04](images/comparison-04.png)

![Utopia / Dystopia - example 05](images/comparison-05.png)

![Utopia / Dystopia - example 06](images/comparison-06.png)

![Utopia / Dystopia - example 07](images/comparison-07.png)

## Feedback loop and generation controls

In **Strict PingPong** mode the two worlds alternate. A Utopia frame becomes input for Dystopia, and the Dystopia result feeds back into Utopia. Each model interprets the other world's image under its own prompt. Subsequent images respond to one another, preserving parts of the preceding geometry or gradually transforming it. This is a dialogue between two models rather than two static independent illustrations. Asynchronous modes allow the two processes to generate at independent rates.

| Area | Operation |
| --- | --- |
| **Network input** | ScreenGrab Sender captures the Unreal Engine Dystopia render. A LAN receiver accepts frames as seeds, blends them with feedback, or refreshes the input periodically. |
| **Per world / GPU & model** | Independent GPU and model selection. The v1.8.1 screenshot shows DreamShaper8 LCM for Utopia and Realistic Vision V6 for Dystopia. Resolution, steps, CFG, denoise, interval, sampler, scheduler and optional Canny ControlNet can be adjusted. |
| **Anti-stagnation** | Frame similarity and variation analysis, reseeding, live input injection and prompt mutation help break repetitive cycles. |
| **Distributed worker** | GPU processing can be divided across Ethernet-connected computers in LAN Async or LAN Strict mode. |
| **Motion Morph / output** | Motion interpolation between successive frames, independent fullscreen output windows and display fitting. Presentation FPS is distinct from inference throughput. |

The settings visible in the screenshot document an example session rather than a verified exhibition preset.

## Downloads

| Archive | Role | Size |
| --- | --- | ---: |
| [Utopia_Dystopia_Studio_v1_8_MotionMorph_LAN.zip](https://drive.google.com/file/d/1ZlKBrR0eUK4q3ltRF0z332l4Sbr11iXw/view?usp=drivesdk) | Base v1.8 package | 62.6 kB |
| [Utopia_Dystopia_v1_8_2_Fullscreen_Performance_PATCH.zip](https://drive.google.com/file/d/18HyA1UWYaOqra4ElFkfNtb_Whw4OqL5K/view?usp=drivesdk) | Patch for v1.8 or v1.8.1 | 26.3 kB |
| [ScreenGrab_Sender_v1.zip](https://drive.google.com/file/d/1ck_anCb-oviR1NQ9Hnywue1QEz5YcTvH/view?usp=drivesdk) | Separate laptop sender | 7.4 kB |

Archives contain code and launchers, not a fully provisioned runtime with all dependencies. Links were checked on 15 December 2026 through a connected Drive account; anonymous access and Windows runtime operation have not been independently retested.

**Order:** extract v1.8, then apply v1.8.2 into the same folder on both PCs before launch; v1.8.1 is not required because the patch supports v1.8 directly. On a new PC use `INSTALL_AND_START.bat` for the master and `START_LAN_WORKER.bat` for the worker. When upgrading, preserve runtime, ComfyUI, models and output. Install ScreenGrab Sender separately on the laptop rendering Dystopia. The intermediate v1.8.1 is not on Drive, but the v1.8.2 instructions explicitly support both base versions.


## Concept and exhibition configuration

PingPong AI extends the opposing visions of utopia and dystopia through generative image-to-image processing. At the exhibition, its visual input was the Dystopia environment rendered in Unreal Engine on a laptop. A separate ScreenGrab Sender application captured the visible display and transmitted frames over the local network to the PingPong AI receiver. Leap Motion, camera input and face detection were not the input source of this exhibited work.

```mermaid
flowchart LR
    A[Unreal Engine Dystopia - laptop] --> B[ScreenGrab Sender]
    B -->|LAN / Ethernet| C[PingPong AI Network Receiver]
    C --> D[Utopia generator]
    C --> E[Dystopia generator]
    D --> F[Utopia output]
    E --> G[Dystopia output]
    F -. Feedback .-> E
    G -. Feedback .-> D
```

The diagram combines the author-confirmed input with the feedback mechanism documented in the recovered LAN release. Exact exhibition models, blending ratios and generation mode remain to be confirmed.

## Packages

Recovered production releases are listed below. The latest patch does not prove that the same version was used at the exhibition.

## Reference setup

Based on the original `README_LAN_PL.txt` bundled with the recovered archives:

1. On the AI computer, use the appropriate PingPong AI package. On a new Windows machine run `INSTALL_AND_START.bat`; subsequently run `START.bat`. Install compatible NVIDIA drivers and obtain model weights under their respective licences.
2. In NETWORK INPUT, start the receiver. Its documented default is TCP port 8765. Note the receiver Key and the actual Ethernet IPv4 address (`ipconfig`).
3. On the Unreal laptop, unpack the separate ScreenGrab Sender package. Run `INSTALL_AND_START.bat`, then `START.bat` on subsequent launches. The sender uses Python 3.11, Pillow and mss, not CUDA or AI models.
4. Set Receiver IP, Port and the matching Key. Select a display and crop rectangle. Use PREVIEW ONCE to inspect the intended capture before transmitting. The sender captures visible screen content, not an obscured background window.
5. Reference defaults: 640 × 400 px, 2 FPS, JPEG quality 85. Select START SENDING, and verify LIVE on the receiver.
6. Select model, prompts and input mode, then START / RESUME. Open the two output windows on their intended displays. Network capture FPS is not the AI generation rate.

Network Seed starts the feedback cycle with a network frame. Live Blend combines current network input with a previous generated result; Periodic Reset refreshes the input at intervals. If the sender disconnects, the receiver retains the last frame in HOLD. These are documented features, not verified exhibition settings.

Distributed processing: launch the master with `START.bat` and the worker with `START_LAN_WORKER.bat`. Version 1.7 documentation specifies TCP 8776 for the worker and a separate worker key. The v1.8.2 patch README permits updating v1.8 or v1.8.1 on both computers after closing the application. Preserve runtime, ComfyUI, models and output. Do not apply it to an unidentified version.

## Troubleshooting and responsible release

Check receiver state, IP, port, key and local firewall if the feed is missing. Confirm that the Unreal window is visible within the crop. Check CUDA, model compatibility and VRAM if generation fails. Keep the unencrypted HTTP bridge on a trusted local network; do not forward its ports to the internet. Capture only the intended artwork, never private desktop content. Respect licences of third-party models and remove credentials and caches before publication. No fresh Windows runtime tests have been performed on the recovered archives.

Project realised as part of a scholarship from the Polish Minister of Culture and National Heritage.
