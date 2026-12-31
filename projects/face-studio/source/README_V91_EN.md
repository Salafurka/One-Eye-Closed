# FaceTrack Studio v9.1 – 15 Voices + Immediate Reactions + Live OSC Captions

This is an upgrade of **FaceTrack Studio v9.0** (not the separate exhibition application).

## New features

- **15 independent voices**, each independently enabled, configured and assigned to a person (auto mode supports 15 people). Voice selector on the left of the TTS settings window.
- Individual speech rate, pitch, local playback, per-person narration, OSC text and WAV are retained for each voice.
- Audio RTSP can publish **1–15 continuous streams**. The default is **5** to avoid immediately launching 15 FFmpeg encoders; change the count in the AUDIO tab to use voices 6–15 via RTSP.
- **Fast reactions** are ON by default. Meaningful changes in people count, visible expression, new objects and possible interaction generate a short reaction without waiting for the normal 5–9 second periodic interval. Default reaction cooldown: **0.65 s**. Very rapid/jittery detections are intentionally throttled.
- **Latest event wins:** a new urgent reaction replaces an older queued utterance and stops a currently playing phrase for that voice. SAPI5 must still synthesize the new WAV; this is not instantaneous phoneme-level synthesis.
- **Live OSC captions:** `voice1_speech_text` to `voice15_speech_text` are sent to **UDP 9001** *when playback starts*; an empty text is sent when playback stops. `voiceN_speech_state` is `speaking` or `idle`. Numerical `voiceN_speech_playing` remains on **UDP 9000**.
- The `TouchDesigner_Live_15_Voices_Callback.py` script maintains a persistent 15-row Table DAT (`live_voice_table`) and can mirror individual Text DATs (`voice1_text`, etc.).

## Upgrade from v9.0

1. Close FaceTrack completely.
2. Extract the `v9.0_to_v9.1_PATCH` archive and replace `main.py`, `speech_engine.py`, `audio_rtsp.py`, and `voice_assignment.py`.
3. **Do not overwrite** your `settings.json` or `.venv`; v9.1 reads the previous 5 saved voices and creates 10 additional default slots.
4. Run `START.bat` and open **AUDIO** → **CONFIGURE VOICES 1–15**.
5. Turn on MASTER TTS. Enable AUTO ASSIGN for one voice per tracked person; individual voice enable switches still work.
6. For 15 RTSP audio inputs, set **RTSP voice streams to encode** to 15. For a simple 1–5 setup leave the default at 5.

## TouchDesigner live text setup (same PC)

- Keep `OSC In CHOP` on UDP **9000** for numeric data.
- Add **OSC In DAT** with **Network Port 9001** and **Active ON**.
- Create a Text DAT called `live_voice_callbacks` and paste `TouchDesigner_Live_15_Voices_Callback.py`.
- In OSC In DAT, set **Callbacks DAT = live_voice_callbacks**.
- A Table DAT called `live_voice_table` is created on the first incoming caption. Its rows are `voice1`–`voice15`, columns `voice`, `text`, `state`. The current whole utterance is displayed while that voice is speaking; it clears on ending or preemption.
- Optional: make a Text DAT named `voice1_text` (etc.) to show the current text for a particular voice, auto-filled by the callback.
- Audio CHOP streams: `rtsp://127.0.0.1:8554/voice1` to `rtsp://127.0.0.1:8554/voice15`, **provided the active RTSP count is high enough**.
- Video outputs remain unchanged: `rtsp://127.0.0.1:8555/facetrack`, `/portraits` and `/person1` to `/person50`.

## Limitations

The text corresponds to the **whole currently playing utterance**, not exact word-by-word karaoke captions. SAPI5 synthesizes a WAV before playing it, and RTSP/TD buffering may add perceptual delay. There is no guarantee of zero latency. Running 15 SAPI threads plus 15 FFmpeg audio streams can be demanding; try 5 and increase in stages. Expression labels are descriptions of visible cues, not verified mental states. Test on your actual Windows machine before a public exhibition.
