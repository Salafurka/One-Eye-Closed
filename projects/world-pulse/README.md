# World Pulse

**Paweł Sołoducha / Pablo Salafurka · 2026**  
Generative audiovisual systems / Internet data / Game of Life / Sonification

**English** | [Polski](README.pl.md) · [Back to project catalogue](../../README.md)

## Art Note

World Pulse presents the contemporary world as a living organism whose condition manifests through constantly evolving audiovisual structures. Five generative environments represent different aspects of reality: human cooperation, information overload, financial market anxiety, artificial intelligence and its environmental costs, and global conflict.

Data is transformed into organic forms inspired by the Game of Life cellular automaton and accompanying sound compositions. Rather than presenting information through conventional charts, the installation invites participants to experience it on a sensory and emotional level. At the same time, it draws attention to the subjectivity of data selection and interpretation, questioning the apparent objectivity of the digital image of the world.

Interaction through the Leap Motion sensor introduces a game-like element, allowing individuals to influence the image and the parameters of global processes represented within it through their own gestures. This symbolic agency contrasts with everyday reality, where the actions of a single person rarely produce noticeable changes on a global scale and achieving such changes requires the involvement of many people.

## Tech Note

The application retrieves data from selected internet sources and maps values to the parameters of five independent generative systems. It uses a cellular automaton inspired by Game of Life, local pixel transformations and glitch effects whose intensity depends on the data. Changes in the visual structures are also interpreted through sound using sonification. Leap Motion enables local gesture-based manipulation of visualisation parameters without altering real-world source data; other sensor input modes are available depending on the software version. Each world can be presented independently and integrated with TouchDesigner. The system distinguishes directly retrieved data, cached data, and estimated or artistically modelled parameters.

## Interface and visual documentation

![World Pulse - interface with controls](images/01-interface.png)

**v3.4.69 operator interface.** Five worlds, sensor assignments, visualisation and audio controls.

#### Fullscreen examples

<table>
  <tr>
    <td width="50%" valign="top"><img src="images/02-human-cooperation.png" alt="Human Cooperation" width="440"><br><b>Human Cooperation</b></td>
    <td width="50%" valign="top"><img src="images/03-information-overload-example.png" alt="Information Overload" width="440"><br><b>Information Overload</b></td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="images/04-global-conflict.png" alt="Global Conflict" width="440"><br><b>Global Conflict</b></td>
    <td width="50%" valign="top"><img src="images/05-global-conflict-interaction.png" alt="Global Conflict (interaction)" width="440"><br><b>Global Conflict (interaction)</b></td>
  </tr>
</table>

*Information Overload: AI-assisted visual example based on the 6 December 2026 exhibition photograph. Example values come from the archival exhibition frame; this is not a current data feed or a new measurement.*

[Original exhibition reference photograph](images/06-information-overload-exhibition.webp).

## Controls and data flow

| Area | Operation |
| --- | --- |
| **Worlds and sensors** | Switch between five visualisations, assign available Leap Motion sensors and start or stop tracking. Gestures affect the local mask, distortion and image behaviour, not the underlying internet data. |
| **Image** | Adjustable lines, sphere lens, Human Liquid, Smooth Life, legend blocks and Symbol Blend. Independent fullscreen outputs and visual distortion controls. |
| **Data** | Values are retrieved from their sources, validated and mapped to cellular automaton parameters. Cell births and deaths, glitch and active cell count belong to the simulation layer. Missing data is not substituted with fabricated live readings. |
| **Audio** | Live synthesis, audio controls and output routing (including ASIO in later versions). Rhythm, cell density and changes influence the sound layer. |

**Information Overload** uses Bluesky post activity, repost share, dominance of the most frequent hashtag and changes in posting rate; GDELT supplies counts of distinct media documents within a time interval. The archival exhibition frame shows 36.40 posts/s, 701 URLs/15 min, 47.20% repost share, 0.37% hashtag dominance and -9.91% post-rate change. These are historical examples, not current values. Active cell count and glitch intensity are simulation outputs, not direct measurements of global reality.

## Downloads

| Archive | Role | Size |
| --- | --- | ---: |
| [WorldPulse_v3.4.55_CLEAN_GRIP_LEGEND_FULL_INSTALL.zip](https://drive.google.com/file/d/1oWGYM1BGBeojHeR6mybaipu-_N526xCu/view?usp=drivesdk) | Full installer v3.4.55 | 217.4 kB |

Archives contain code and launchers, not a fully provisioned runtime with all dependencies. Links were checked on 15 December 2026 through a connected Drive account; anonymous access and Windows runtime operation have not been independently retested.

## Concept and mechanism

World Pulse transforms information about the contemporary world into five generative audiovisual environments. Organic structures inspired by Game of Life, local visual disturbances and sonification form artistic interpretations of global processes.

| World | Theme |
| --- | --- |
| Human Cooperation (`coop`) | Cooperation and social processes |
| Information Overload (`info`) | Circulation and excess of information |
| Market Panic (`market`) | Market activity and volatility |
| AI Metabolism / Water (`ai`) | AI activity and modelled resource consumption |
| Global Conflict (`conflict`) | Conflict and tensions |

```mermaid
flowchart LR
    A[Data sources] --> B[Validation and buffer]
    B --> C[Mapping and model]
    S[Sensor or camera] --> C
    C --> V[GPU visualisation]
    C --> D[Sonification]
    V --> E[Displays / TouchDesigner]
    D --> F[Audio]
```

Version 3.4.55 uses a 1280 × 800 browser canvas with a 320 px legend overlay. Closing a hand reveals the legend; opening or removing the hand hides it. Press `L` or the Legend button to test manually. These are features of the distributed version, not a claim about final exhibition settings.

## Windows installation

1. Extract the full ZIP into a new folder, e.g. `D:\OEC\WorldPulse`.
2. Run `INSTALL_NEW_LAPTOP.bat` (Python 3.12 x64 and local `.venv`). Internet is needed for installation and live data updates. Do not transfer a virtual environment between computers.
3. Optionally install compatible Ultraleap Tracking Software / LeapSDK. If needed, use `FIX_PYTHON312_LEAP_R2.bat` and `TEST_LEAP.bat` after installing the SDK. Leap Motion is optional.
4. Run `START.bat`, leave its console open, and open http://127.0.0.1:8765/living in Chrome or Edge.
5. Select worlds, check source status, optionally assign sensors, and enable `Start sensors` and `Audio ON`. Begin with one world and one sensor. Press `D` for diagnostics.
6. For AI Metabolism, configure your own local `openrouter_key.txt` according to the package instructions. The key is not included; never share it.

## Outputs and integration

- `http://127.0.0.1:8765/combo/view/market` - world view; replace `market` with another world ID.
- `/gen/view/market` - generative view; `/combo/stream/market` and `/gen/stream/market` - MJPEG outputs for integration, e.g. TouchDesigner. The raw generative output does not contain the legend overlay.
- `/audio/pcm/master` - PCM output; world and stem endpoints are described in the package. Test audio before enabling all displays.
- Remote access: replace localhost with the server's actual IPv4 address on a trusted LAN. Do not expose the port to the internet.

## Data, limitations and troubleshooting

Distinguish directly retrieved data, buffered data, estimates and artistic simulation. The water consumption model is not a measurement of global AI water use. Check timestamps, units and source validity before interpreting outputs. Not every visual element is a direct live measurement. The archive contains inherited documentation; `UPDATE_3455.txt` describes the legend change.

Installation errors: `INSTALL_LOG.txt`. Leap issues: `LEAP_PYTHON312_R2_LOG.txt`, `LEAP_CONNECTION_LOG.txt`, `LEAP_WORKER_LOG.txt`. For performance, reduce active worlds and use a hardware-accelerated browser. Fixed FPS is not guaranteed.

**Release scope:** Drive contains full v3.4.55. Later recovered patches (through v3.4.70) are not part of this download; do not assume their later Focusrite routing or audio fixes are included. The exact exhibition configuration remains to be confirmed.

## Licensing and credits

Realised as part of a scholarship from the Polish Minister of Culture and National Heritage. The author shares these materials free of charge for learning and experimentation. Third-party dependencies retain their own licences. Do not publish keys, passwords, personal data or caches.
