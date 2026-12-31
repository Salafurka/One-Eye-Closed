**English** | [Polski](README.pl.md) · [Course](../README.md)

# Workshop files / UE + TouchDesigner

## Unreal Engine project

**[Workshops_UE561_project.zip](https://drive.google.com/file/d/19lFNerCxS80eH8KuBtW1Ev4fvM2DMsLv/view)** (4,014,513,865 bytes, approx. 4.01 GB). The author-provided project developed during the workshops, separate from the exhibition Utopia and Dystopia projects. Its name indicates Unreal Engine 5.6.1; confirm the exact version in the `.uproject` and archive documentation. The slides cover scene construction, animation, avatar-driven responses and external data. The internal map, plugin and asset inventory has not been verified.

During the workshops, selected assets from Fab were used as educational examples. In the revised downloadable workshop project, the author reports that all Fab assets have been removed and the remaining third-party models are CC0. The documentation and walkthrough may show the original workshop edition for educational reference. Fab assets are not included in the public archive or covered by the repository's licence; obtain them separately under the [Fab EULA](https://www.fab.com/eula) if needed. CC0 models remain available under [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/).

1. Download and extract the ZIP to a short path such as `D:\OEC_Workshop\`, outside the Git repository. Reserve disk space for the extracted project, cache and backup, not only the 4.01 GB ZIP.
2. Install the matching Unreal Engine release through Epic Games Launcher. Find the `.uproject` and open a copy in the matching editor. Never upgrade the only copy.
3. If plugins are missing, inspect `.uproject` and Edit > Plugins. OSC and Motion Design are taught in the workshop, but actual archive requirements are unverified.
4. Open the intended level (see Project Settings > Maps & Modes or Content Browser), then Play. For missing media, inspect Media Source and `Content/Movies`.
5. Duplicate the map before changing it. Try one mechanism from [module 01](../01-build-the-world/README.md) or [module 02](../02-inside-the-world/README.md).

## Workshop project in action

**[▶ Watch the project in Play Mode](https://drive.google.com/file/d/1MTKlSBRj1RCXzAawKJAbyLgdjvB7_xJx/view?usp=drivesdk)**

A screen recording of a walkthrough in the Unreal Engine scene developed during the workshops (118.8 MB, MP4). According to the author, it demonstrates character movement, Niagara particles, target following, Cloners and environmental responses. It accompanies the downloadable workshop project, rather than documenting workshop participants.

## OSC bridge TouchDesigner → Unreal

**[OSC_to_UnrealEngine.toe](https://drive.google.com/file/d/140pn23zq74mSRQa40OFYoRWMVB3NSmWE/view?usp=drivesdk)** (87,530 bytes). A TouchDesigner OSC bridge to Unreal Engine, provided as a small `.toe` project, not a movie or installer. It is intended for experimenting with external data driving scene parameters. The TOE has not been opened in TD; the following is based on surviving screenshots and slide examples.

![Audio to OSC network](../03-generate-itself/images/Nodes_OSC_Out.png)

```mermaid
flowchart LR
 A[Audio File In] --> B[Audio Analysis] --> C[Null CHOP] --> D[Select low] --> E[OSC Out CHOP]
 E -->|UDP float| F[Unreal OSC Server]
 F --> G[Address routing]
 G --> H[Light intensity]
 G --> I[Niagara User.Noise]
```

### 1. TouchDesigner sender

Open the TOE in a compatible TD build. If the audio file is missing, choose your own in Audio File In. Ensure the timeline runs and Audio Analysis's `low` channel changes. The screenshot shows UDP, `localhost`, port `10000`, Float (32 bit), Cook Every Frame On; these are not independently verified as the current TOE settings. Set the destination address and port in OSC Out. A Constant CHOP can substitute for audio during testing.

### 2. Unreal receiver

Enable OSC and restart the editor if needed. On Level Blueprint BeginPlay create an OSC Server, retain its reference and start listening. On one PC, use `127.0.0.1` as bind and destination; on two PCs, bind to the receiver's local interface or an appropriate all-interface address and set TD's destination to the UE PC's IP. Use the same port on both sides (10000 in this example). Allow UDP on this port on a trusted private LAN; do not expose the server to the internet.

Bind an OSC message receive event, read its address and float payload, and display them using Print String for diagnosis. The `low` channel shown in TD is not necessarily `/lvl/light1`. Adapt routing on the UE side or rename the transmitted channel/address and verify the actual address in the log. Validate argument count and type.

### 3. Signal mapping

| Example address from slides | Payload | Action in UE |
| --- | --- | --- |
| `/lvl/light1` | float | Set Intensity on a light component |
| `/lvl/noise` | float | Set Niagara Variable (Float), `User.Noise` |

Audio ranges depend on the input. As an additional exercise, map to 0-1 using Math CHOP or Map Range Clamped and then to a suitable light-intensity range. Create a Niagara Float User Parameter `User.Noise` and bind it to a noise-module input; setting it alone does not affect the system. Keep a default value for signal loss. These are teaching extensions, not verified saved TOE settings.

### 4. Troubleshooting

| Symptom | Check |
| --- | --- |
| No messages | OSC Server listening, matching IP/port, firewall, active OSC Out |
| Messages but no effect | Address, float type, argument index, component reference, User Parameter name |
| Flickering image/light | Signal range, smoothing, auto-exposure, update rate |
| Two-PC setup fails | `ipconfig`, reachability, UDP and private network profile |
| Port conflict | Another process owns the port; change it on both ends |

Additional tool: [PowerShell UDP listener](../../projects/one-eye-closed-vr/examples/Listen-OscUdp.ps1). This diagnoses packet arrival; it is not a full OSC decoder. Avoid running it on the same port as a live UE receiver if both compete for the bind.

**[Workshop files on Drive](https://drive.google.com/drive/folders/10Nh_fjTEQIJ551poPxlDrW6cORWLPUq0?usp=sharing)** · [Workshop programme (PL)](../workshop-program/One_Eye_Closed_Program_Warsztatow.pdf)

Status: files visible on Drive on 15 December 2026; anonymous downloads and licences still need review. File contents and sharing settings have not been changed.
