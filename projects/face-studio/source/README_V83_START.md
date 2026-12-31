# FaceTrack Studio v8.3 — by Salafurka

**Nowości względem v8.2:** diagnostyka publikacji RTSP obrazu, 50 indywidualnych kanałów portretowych, siatka 50 portretów w jednym strumieniu i stabilne przypisywanie slotów do śledzonych osób.

## Instalacja / aktualizacja

**Aktualizacja z v8.2:** zamknij aplikację, rozpakuj paczkę PATCH i przekopiuj pliki `main.py`, `video_rtsp.py`, `RTSP_TEST_SYNTHETIC.py`, `TEST_VIDEO_RTSP.bat` do folderu v8.2, zgadzając się na nadpisanie. Nie kopiuj `settings.json` — zachowaj własne ustawienia. Uruchom `START.bat` z dotychczasowego folderu. `INSTALL_RTSP.bat` jest wymagany tylko jeśli wcześniej nie zainstalowano MediaMTX/FFmpeg.

**Pełna instalacja:** rozpakuj ZIP do nowego folderu, `INSTALL.bat` → `START.bat`.

## W FaceTrack zaznacz

- **YOLO: liczba osób w kadrze** — ON (wymagane do stabilnych identyfikatorów sylwetek; w trybie bez YOLO aplikacja używa samych twarzy).
- **VIDEO RTSP LIVE** — ON, port **8555** (główny obraz z nakładkami).
- **RTSP PORTRETY** — ON (osobne obrazy osób, domyślnie do 50 slotów).
- `Maksymalna liczba slotów` = `50`; `wstępnie aktywne` = `5`; `Rozmiar` = `256`; `FPS portretów` = `10`; `Tryb` = `head`.
- Naciśnij **STOP → START**, jeśli zmieniasz parametry RTSP podczas pracy.

Uwaga: górny limit **50** oznacza gotowość do maksymalnie 50 osobnych slotów, a nie gwarantowaną detekcję 50 twarzy lub 50 stabilnych sesji RTSP na dowolnym sprzęcie. Każde indywidualne RTSP uruchamia **własny proces FFmpeg**; ustaw prewarm 5, a nie 50, aby uniknąć dużego obciążenia na starcie.

## TouchDesigner — dokładnie te URL na tym samym komputerze

| Kanał | Operator w TD | Adres |
|---|---|---|
| Główny obraz z FaceTrack | Video Stream In TOP | `rtsp://127.0.0.1:8555/facetrack` |
| Atlas 50 portretów, 10 kolumn × 5 rzędów | Video Stream In TOP | `rtsp://127.0.0.1:8555/portraits` |
| Portret osoby w slocie 1 | Video Stream In TOP | `rtsp://127.0.0.1:8555/person1` |
| Portret osoby w slocie 2 | Video Stream In TOP | `rtsp://127.0.0.1:8555/person2` |
| … do slotu 50 | Video Stream In TOP | `rtsp://127.0.0.1:8555/person50` |
| Głos 1, niezmieniony | Audio Stream In CHOP | `rtsp://127.0.0.1:8554/voice1` |
| Głos 2–5 | Audio Stream In CHOP | `rtsp://127.0.0.1:8554/voice2` … `/voice5` |
| Dane i triggery | OSC In CHOP | port `9000` (UDP) |

W `Video Stream In TOP` ustaw **Mode Server**, **Active On**, **Play On**. Jeśli strumień jeszcze nie był aktywny przy wstawieniu operatora, użyj **Reload Pulse**.

**Portrety: jak to działa?** YOLO nadaje ID śledzonym osobom. Pierwsza osoba otrzymuje slot person1, następna person2 itd., także gdy zmieniają kolejność w kadrze. Gdy osoba znika, jej slot pozostaje przypisany przez ~2,5 s. Potem zostaje zwolniony do ponownego użycia. Pierwsze pięć kanałów działa ciągle i pokazuje czerń, kiedy nikogo nie ma. Kolejne kanały aktywują się przy pierwszym użyciu i pozostają aktywne jako strumienie z czernią podczas nieobecności osoby. Wykrywanie może pomylić ID przy zasłonięciach i krzyżowaniu się osób.

**Kadrowanie:** trzy tryby `face` (zbliżenie twarzy), `head` (głowa i ramiona), `body` (cała sylwetka). To są **prostokątne wycinki obrazu**, nie przezroczyste maski postaci. RTSP kodowany H.264 nie zachowuje przezroczystości alfa.

**Atlas:** 10×5 portretów w rozdzielczości 1280×640. Każde pole zajmuje 128×128. Jest to dużo wydajniejszy sposób obsługi 50 portretów: jeden dekoder w TD i 50 `Crop TOP` dla niezależnego dostępu do każdej komórki. Przy licencji TouchDesigner Non-Commercial atlas mieści się w limicie 1280 px szerokości.

**OSC:** dodatkowe kanały `portrait1_visible`, `portrait1_person_id`, `portrait1_face_id`, `portrait1_stream_active` aż do `portrait50_*`. W panelu OSC włącz te, które chcesz wysyłać.

## Kiedy obraz nadal nie działa — uruchom TEST_VIDEO_RTSP.bat

Test tworzy syntetyczną klatkę, uruchamia osobny serwer RTSP na porcie **8655** i próbuje pobrać klatkę przez FFmpeg z 3 ścieżek: `/facetrack`, `/portraits`, `/person1`. Nie wymaga kamerki, MediaPipe ani YOLO. Nie używa portu 8555, więc można go uruchomić obok aplikacji. Zamknij inne narzędzia blokujące port 8655. Jeśli test nie przejdzie, wklej pełny komunikat z okna CMD wraz z logami.

Właściwe logi aplikacji znajdziesz w:

- `rtsp_runtime/logs/mediamtx_video.log`
- `rtsp_runtime/logs/ffmpeg_facetrack.log`
- `rtsp_runtime/logs/ffmpeg_portraits.log`
- `rtsp_runtime/logs/ffmpeg_person1.log`

To odróżnia brak publikacji FFmpeg, odmowę połączenia MediaMTX i problem w TouchDesignerze. Test nie wykrywa problemów specyficznych dla dekodera TD, dlatego pozytywny wynik nie daje gwarancji działania w każdej wersji TD.

## Wydajność

Na początek ustaw 1 główny film 960×540/15fps, atlas 1280×640/10fps, pierwszych 5 indywidualnych kanałów 256×256/10fps. Ustawienie 50 osobnych strumieni 512×512 przy 15fps może znacząco przeciążyć CPU i GPU. Jeśli interesuje Cię 50 aktywnych portretów, **polecam atlas zamiast 50 oddzielnych RTSP**.

Poprzednie funkcje — MediaPipe do 50 twarzy, YOLO COCO-80, nakładki, OSC, tryb Auto Assign 5 głosów, audio RTSP 8554 i znak duszka — pozostają.

## Zakres testów wykonanych przy przygotowaniu

Przeszły 36 testów Python (m.in. stany portretów, przypisania i atlas) oraz test interfejsu z symulowanym YOLO. Nie przeprowadzono testu końcowego na Windows z prawdziwym MediaMTX, kamerą i TouchDesignerem. Do tego służy dołączony test RTSP.
