# ONE EYE CLOSED | VR and projection synchronisation

[Polski](vr-osc-sync.pl.md) · [VR project](../../projects/one-eye-closed-vr/README.md) · [Technical procedures](README.md)

**Paweł Sołoducha / Pablo Salafurka | 2026**  
Free educational resource, v0.4 · 15 December 2026

> Reference tutorial reconstructed from production discussions. UE-to-UE communication was confirmed during development on 30 November 2026. The final archives have not been opened or retested. The protocol, port, rates and actor names below are new, internally consistent teaching examples, not values extracted from the exhibition Blueprints.

## 1. Artistic principle

The participant sees Utopia in VR while the audience sees Dystopia on a projection. Two independent Unreal Engine instances render spatially corresponding but visually and conceptually different environments. The transmitted information is the camera viewpoint, not a video stream. The split between private experience and its public representation is the artistic mechanism.

```mermaid
flowchart LR
    H[Meta Quest 3] --> A[PC 1 / Utopia / UE5]
    A --> V[Headset image]
    A -->|OSC UDP: camera and presence| B[PC 2 / Dystopia / UE5]
    B --> C[Remote camera]
    C --> P[Projection]
```

## 2. Download or build a small example

- Utopia: [OneEyeClosed_5_5_Utopia.zip](https://drive.google.com/file/d/1OpzTrafKkNS46reokULImDYMv8u-AjrG/view) — 7,487,792,106 bytes (7.49 GB).
- Dystopia: [OneEyeClosed_5_5_Dystopia.zip](https://drive.google.com/file/d/1QeMHlUjbdz-B3-ndSAEi5QZNKmBHfmhd/view) — 8,396,042,320 bytes (8.40 GB).
- [Google Drive folder with both projects](https://drive.google.com/drive/folders/1-YkbrJsKsH-Zq9v5rq20uiidBb73LbrS?usp=sharing)

Download to a local SSD, allow room for both archives, extracted projects and generated UE caches. 150–250 GB is a rough planning allowance, not a measured extracted size. Extract to separate paths such as `D:\OEC\Utopia` and `D:\OEC\Dystopia`. Confirm each contains a `.uproject`; a packaged executable alone is not editable source. Read `EngineAssociation` and `Plugins` in the `.uproject` before choosing an engine. Both archive filenames suggest UE 5.5, but this is not yet verified. Install matching dependencies from authorised sources. Work on a copy; do not upgrade or disable missing plugins indiscriminately. Public access and redistribution rights must be checked before release.

For learning, the full archives are optional. Start with two small scenes and a keyboard-controlled camera, then switch to a VR camera.

## 3. Reference hardware and network

Use two Windows PCs capable of rendering their respective scenes, a Quest 3 with a working PC-VR runtime, a projector or monitor, and a private wired Ethernet network. RTX 4070 Ti was considered for the VR workstation during production; this is not a tested minimum. Enable the OSC plugin in both UE projects and restart the editor. Verify VR Preview works before adding OSC.

| Setting | Sender | Receiver |
| --- | --- | --- |
| IPv4 (example) | 192.168.50.10 | 192.168.50.20 |
| Subnet mask | 255.255.255.0 | 255.255.255.0 |
| Receive port | Not needed for one-way communication | UDP 9000 |

Use existing LAN addresses if available; avoid conflicting subnets. No gateway or DNS is needed on an isolated local link without a router. `ipconfig` identifies the correct adapter; `ping 192.168.50.20` checks ICMP, not UDP. On the receiver allow UDP 9000 only from the sender on a private network. Example in elevated PowerShell:

```powershell
New-NetFirewallRule -DisplayName 'OEC OSC UDP 9000' -Direction Inbound -Protocol UDP -LocalPort 9000 -RemoteAddress 192.168.50.10 -Profile Private -Action Allow
```

Do not disable the firewall or expose this unauthenticated UDP protocol to the Internet.

## 4. Teaching protocol

| OSC address | Ordered arguments (zero-based) | Meaning |
| --- | --- | --- |
| `/oec/camera` | float ×6: X, Y, Z, Roll, Pitch, Yaw | UE world position in centimetres; rotation in degrees |
| `/oec/presence` | int32 ×1: 1 = worn; 0 = not worn/unknown | Projection visibility |

Receiver port 9000. Suggested starting rate: 30 Hz camera, 4 Hz presence heartbeat. Blank after 1 second without a heartbeat. These are example design choices, not measured exhibition values. Both ends must agree on address, type, order and polarity.

## 5. Sender: Utopia

1. In a Level Blueprint or `BP_OSC_Sender`, use `Event BeginPlay` → `Create OSC Client` with receiver IP and port; store the returned client object in an `OSCClient` variable.
2. Start a looping `Set Timer by Event` at 0.0333 seconds. On `SendCamera`, obtain the actual VR Pawn Camera component's world location and rotation. Do not send the Pawn root alone if head tracking is relative to it. Alternatively use PlayerCameraManager after verifying its pose matches the desired viewpoint.
3. Use `Break Vector` and `Break Rotator`. Create a fresh `OSC Message` structure for every send; set its address with `Convert String to OSC Address` and `Set OSC Message Address`. Add six floats in the table order using `Add Float` (convert UE doubles where necessary). Use `Send OSC Message` on the saved client. Do not append indefinitely to an old message.
4. If the send node is missing, drag from the saved OSC client reference and search contextually. Debug with occasional `Print String` output; remove per-frame logging after testing.

```mermaid
flowchart TD
    A[BeginPlay] --> B[Create OSC Client / store reference]
    B --> T[Looping timer 30 Hz]
    T --> C[VR Camera world location and rotation]
    C --> M[Fresh message / oec/camera]
    M --> F[Add Float x6]
    F --> S[Send OSC Message]
```

## 6. Receiver: Dystopia

1. Place a Camera Actor or `BP_RemoteCamera`. On BeginPlay use `Get Player Controller` and `Set View Target with Blend` (zero blend). Ensure GameMode or Pawn does not override this view.
2. `Create OSC Server`: listen on `0.0.0.0` or the receiver's local IPv4, port 9000; enable Start Listening. Save the server reference and `Bind Event to On OSC Message Received`. If needed, call `Listen` according to plugin version.
3. Route incoming messages by address using `Get OSC Message Address` and string conversion or address-pattern binding. Reject unexpected addresses, types and argument counts.
4. For `/oec/camera`, extract floats 0–5 using `Get Float` or the equivalent message-reading node. Build `Make Vector` from 0,1,2. Wire named pins of `Make Rotator`: **Roll = 3, Pitch = 4, Yaw = 5**. Execute `Set Actor Location and Rotation` on the remote Camera Actor, Sweep off.
5. Validate raw pose before smoothing. Optionally store the last received target and use `VInterp To` and `RInterp To` with Delta Seconds on Tick. Smoothing adds lag. White execution wires must be connected as well as data pins.

```mermaid
flowchart TD
    A[BeginPlay] --> B[Set View Target]
    B --> S[Create OSC Server / bind event]
    S --> M[On OSC Message Received]
    M --> V{Valid address and arguments?}
    V -->|camera| L[Get Float 0–5 / vector and rotator]
    L --> C[Set Actor Location and Rotation]
    V -->|presence| P[Get Int32 / update state]
```

Node labels can vary by UE/plugin version; use context-sensitive search and official documentation.

## 7. Align the worlds

Direct world-space copying assumes matching coordinate origins, scale and orientation. For differing origins, add a `SharedOrigin` actor in both scenes, use `Inverse Transform Location` on the sender and `Transform Location` on the receiver. Transform rotation with `Inverse Transform Rotation` and `Transform Rotation` relative to the corresponding origins. Keep origins at unit scale for this exercise. If switching the protocol to relative transforms, change both ends. Test matching landmarks, all axes, camera height, yaw and VR recentering. A monoscopic projection camera approximates the head viewpoint; it does not reproduce stereoscopic eye images or identical headset FOV.

## 8. Headset presence and blank projection

Start the receiver black. Poll `Get HMD Worn State` every 0.25 seconds if supported, or use appropriate Meta XR presence events with a periodic heartbeat. Map Worn to 1; Not Worn and Unknown to 0. `Is Head Mounted Display Enabled` is not a wear sensor. Provide an operator override if the runtime cannot report reliable presence. Send a new `/oec/presence` message with `Add Int32`.

On PC 2 store `IsWorn` and `LastPresenceTime` whenever a valid presence message arrives. Show projection only while worn and heartbeat age is under 1 second; optionally require a recent camera message too. Use a fullscreen black User Widget on the receiver, visible by default. Keep the receiver running and provide a manual black-out control. Test removing/replacing the headset, network disconnect and sender exit. Some runtimes pause when the headset is removed, so a final zero packet cannot be assumed; the receiver-side timeout is essential.

## 9. Launch and verify

Start Dystopia on PC 2 in Standalone or a tested Windows build, then activate Quest Link and Utopia in VR Preview or a PC-VR build. Confirm valid OSC packets, corresponding landmarks and projection blanking. Test extended operation before inviting visitors. Use `stat unit`, `stat gpu` and the UE profiler; check frame time against headset refresh rate. Forward Shading, Instanced Stereo, Lumen and splat rendering compatibility are project-specific: change one setting at a time on a copy. Provide safe physical space, an operator and a way to stop the experience immediately.

## 10. Troubleshooting

| Symptom | Check |
| --- | --- |
| No UDP packets | Receiver IP, adapter, UDP port, private firewall rule, BeginPlay client |
| UDP arrives but UE does not react | Server listening, event binding, addresses, argument types/counts, port conflict |
| Values change but image does not | View Target, Camera Actor reference, execution wires |
| Offset or wrong rotation | World/local coordinates, origins, units, Roll/Pitch/Yaw mapping |
| Black screen fails | Presence polarity, runtime support, heartbeat, timeout and widget |
| Lag | Rendering frame time, packet queue, excessive interpolation, network |

For an independent UDP test, close the UE receiver to free port 9000. Run the provided [PowerShell listener](../../projects/one-eye-closed-vr/examples/Listen-OscUdp.ps1): `powershell -NoProfile -File .\Listen-OscUdp.ps1 -Port 9000`. If local script policy blocks it, review and paste its contents into PowerShell. It displays packet metadata and bytes, not decoded OSC values. Move the sender camera and confirm receipt. Stop the listener before starting UE again.

## 11. Learning exercise

Build two small UE projects with corresponding landmarks but different materials. Use a keyboard-controlled camera in the sender; test on localhost (`127.0.0.1`) then two PCs. Simulate presence with a manual toggle. Success means all axes match and the receiver blanks when heartbeat stops. Only then add real headset tracking. No large archive download is required.

## 12. Verification before public release

Confirm exact UE versions, plugins, startup maps, actual exhibition OSC addresses, argument order, port, rates and Blueprint screenshots from the final source projects. Measure FPS and latency. Verify download access for non-owners to both archives and rights to all included third-party assets. The tutorial is untested against the final archives.

## References

- [Epic Games: OSC Plugin Overview (select UE 5.5)](https://dev.epicgames.com/documentation/en-us/unreal-engine/osc-plugin-overview-for-unreal-engine?application_version=5.5) — client/server and Blueprint API guidance.
- One Eye Closed production discussions, 30 November and 4 December 2026; the protocol is a new educational reference example.

Realised as part of a scholarship from the Polish Minister of Culture and National Heritage.
