# FaceTrack Studio v8.4 — by Salafurka

## Naprawa wideo po STOP → START (22 listopada 2026)

W v8.3 przycisk STOP zamykał MediaMTX i wszystkie procesy FFmpeg.
Po ponownym START TouchDesigner nie zawsze nawiązywał nową sesję RTSP.

W v8.4:
- **STOP kamery nie zatrzymuje serwera RTSP ani enkoderów wideo.**
- Do TD nadal płyną czarne klatki, a po START wraca obraz i nakładki.
- Strumienie `/facetrack`, `/portraits`, `/person1`…`/person50` zachowują te same adresy.
- START z niezmienionymi parametrami ponownie wykorzystuje uruchomiony serwer, bez restartu.
- Poprzedni wątek przechwytywania kamery jest zatrzymywany przed nowym START.
- Wyłączenie obu checkboxów wideo lub zamknięcie aplikacji **zatrzymuje** serwer RTSP normalnie.
- Zmiana portu/rozdzielczości/FPS/portretów wymaga restartu publikacji i może wymagać jednorazowego Reload w TD.

## Instalacja poprawki do v8.3

1. ZAMKNIJ FaceTrack (całe okno aplikacji, nie tylko przycisk STOP).
2. Skopiuj `main.py`, `video_rtsp.py`, `RTSP_TEST_RESTART_V84.py` i `TEST_RESTART_RTSP.bat` do folderu v8.3; nadpisz dwa pierwsze.
3. Uruchom `START.bat`. Nie zmieniaj pozostałych ustawień ani modeli AI.
4. Włącz VIDEO RTSP LIVE. Kliknij START, w TD jeden raz **Reload Pulse**.
5. Sprawdź zwykłe STOP → START kilka razy: w TD powinno pojawić się chwilowo czarne wideo, a potem podgląd, bez kolejnego Reload.

## Lokalne adresy TouchDesignera

- Obraz FaceTrack: `rtsp://127.0.0.1:8555/facetrack` w **Video Stream In TOP**.
- Zbiorczy obraz 50 portretów: `rtsp://127.0.0.1:8555/portraits`.
- Wybrane portrety: `rtsp://127.0.0.1:8555/person1` … `/person50`.
- Pięć kanałów audio na niezmienionym porcie: `rtsp://127.0.0.1:8554/voice1` … `/voice5`.
- OSC: port UDP 9000.

## Test bez kamery i TouchDesignera

Zatrzymaj FaceTrack, następnie uruchom `TEST_RESTART_RTSP.bat`. Test używa
**portu 8655**, a nie 8555. Sprawdza rzeczywisty odbiór trzech klatek przez
FFmpeg: wideo → czerń po pauzie → wideo po wznowieniu, przy tych samych PID
MediaMTX i FFmpeg. Jeśli test zakończy się błędem, pokaż jego log.

## Ograniczenia

Zmiany zostały sprawdzone testami logiki na Linuxie. Rzeczywisty RTSP,
Windows SAPI, MediaMTX.exe i TouchDesigner trzeba potwierdzić na Windowsie.
Test synthetic wymaga już zainstalowanego MediaMTX i imageio-ffmpeg.
