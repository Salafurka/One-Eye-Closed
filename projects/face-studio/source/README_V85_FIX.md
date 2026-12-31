# FaceTrack Studio v8.5 — naprawa konfliktu portu 8892 (MediaMTX)

## Dlaczego nie działało wideo?

MediaMTX 1.21.4 domyślnie włącza protokół **MoQ** na porcie **8892**,
którego FaceTrack Studio nie używa. W v8.4 oddzielne serwery audio i wideo
próbowały jednocześnie uruchomić MoQ i drugi serwer kończył pracę po błędzie
`listen tcp :8892: bind: Only one usage of each socket address ...`.

## Naprawa

- `audio_rtsp.py` i `video_rtsp.py` generują konfigurację MediaMTX z `moq: false`.
- Audio zostaje na porcie 8554, wideo na 8555, test wideo na 8655.
- Nie zmienia się OSC, TTS, YOLO, obraz portretów ani trwałość strumieni STOP/START z v8.4.
- Wideo raportuje błąd, gdy MediaMTX otworzy RTSP, ale zakończy działanie chwilę później.

## Instalacja poprawki na istniejące v8.4

1. **Zamknij CAŁĄ aplikację FaceTrack Studio**, nie tylko kliknij STOP.
2. Rozpakuj paczkę v8.5 PATCH. Skopiuj `audio_rtsp.py` i `video_rtsp.py` do folderu FaceTrack z v8.4, zastępując pliki.
3. Uruchom `START.bat`. Upewnij się, że `VIDEO RTSP LIVE` jest włączone i kliknij START.
4. W TouchDesignerze `Video Stream In TOP` → `rtsp://127.0.0.1:8555/facetrack` → `Reload` Pulse **jeden raz**.
5. Po potwierdzeniu obrazu sprawdź portrety `rtsp://127.0.0.1:8555/portraits` i `rtsp://127.0.0.1:8555/person1`.
6. Dla testu STOP/START uruchom `TEST_RESTART_RTSP.bat` przy zamkniętej aplikacji.

Nie trzeba ponownie instalować MediaPipe, YOLO ani FFmpeg. Istniejące `.venv` i `settings.json` pozostają bez zmian.

### Gdy nadal brak obrazu

Uruchom `DIAGNOZA_PORTOW.bat`, następnie `TEST_RESTART_RTSP.bat` przy zamkniętym FaceTrack.
Sprawdź logi `rtsp_runtime/logs/mediamtx_video.log` oraz `ffmpeg_facetrack.log`.
Port 8892 nie powinien już należeć do serwerów FaceTrack.
Jeśli port 8555 jest zajęty przez dawny osierocony serwer MediaMTX, użyj PID z diagnostyki,
sprawdź jego właściciela, zamknij tylko stary proces i ponownie uruchom aplikację.
Nie zamykaj wszystkich `mediamtx.exe` bez sprawdzenia, bo inne aplikacje mogą z nich korzystać.

### Adresy

- Video: `rtsp://127.0.0.1:8555/facetrack`
- Portrety: `rtsp://127.0.0.1:8555/portraits`, `/person1` ... `/person50`
- Audio: `rtsp://127.0.0.1:8554/voice1` ... `/voice5`
- Test: `rtsp://127.0.0.1:8655/facetrack` (tylko w czasie testu)

**Uwaga o testowaniu:** wprowadzona zmiana opiera się na jednoznacznym błędzie z logu i dokumentacji
MediaMTX. Testy Python mogą potwierdzić konfigurację i poprawność kodu, ale odbiór RTSP
na Windows + TouchDesigner należy sprawdzić lokalnie.
