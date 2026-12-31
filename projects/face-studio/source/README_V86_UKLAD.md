# FaceTrack Studio v8.6 — by Salafurka

**Aktualizacja interfejsu (v8.5 → v8.6)**. Logika AI, audio RTSP, wideo RTSP, MediaMTX, przypisanie pięciu głosów i OSC pozostają z poprzedniej wersji.

## Co poprawiono

- Ustawienia zebrane w pięć czytelnych zakładek: **KAMERA, ANALIZA, VIDEO, AUDIO, OSC**.
- **VIDEO** zawiera zarówno główny obraz (`/facetrack`), jak i **PORTRETY** (`/person1`…`/person50`). Oba checkboxy znajdują się na samej górze zakładki; nie trzeba szukać portretów na końcu długiej listy.
- Pięć narratorów, automatyczne przypisywanie osób, port audio i lokalny odsłuch są wspólnie w zakładce **AUDIO**.
- Ustawienia portów/hosta OSC i opis połączeń znajdują się w **OSC**; szczegółowe checkboxy wysyłanych kanałów nadal są w panelu po prawej.
- Szerokość lewego panelu zwiększono z 310 do 425 px. Teksty checkboxów oraz etykiet zawijają się, są wyrównane **do lewej**, nie powinny być ucinane.
- START/STOP i zapis ustawień są stale widoczne pod zakładkami. Przewijanie kółkiem działa na panelach ustawień i liście OSC.
- Po otwarciu wyświetla się zakładka VIDEO, aby można było od razu znaleźć przycisk portretów.
- Zachowano nieruchomy podgląd kamery, ikonę duszka i podpis `by Salafurka`.

## Szybka instalacja poprawki

1. Zamknij FaceTrack Studio.
2. Zrób kopię starego `main.py` na wszelki wypadek.
3. Skopiuj **nowy `main.py`** do folderu aplikacji v8.5 i zgódź się na zastąpienie.
4. Uruchom istniejący `START.bat`. Nie trzeba ponownie instalować Pythona, YOLO ani bibliotek.

## Włączenie indywidualnych portretów

1. Zakładka **ANALIZA** → włącz `YOLO — liczba osób w kadrze`.
2. Zakładka **VIDEO** → zaznacz `WYSYŁAJ ODDZIELNE PORTRETY /person1 … /person50` oraz, jeżeli chcesz, `WYSYŁAJ GŁÓWNY OBRAZ Z NAKŁADKAMI`.
3. W zakładce VIDEO ustaw `Liczba kanałów uruchamianych od razu` na 5, `Liczba slotów` na 50, rozmiar 256 i 10 FPS jako punkt wyjścia.
4. Kliknij **STOP → START**. Przy zmianie zestawu strumieni może być potrzebne `Reload` w Video Stream In TOP TouchDesignera.
5. W TouchDesignerze użyj: `rtsp://127.0.0.1:8555/person1` (kolejne numery 2–50); cały obraz to `rtsp://127.0.0.1:8555/facetrack`; atlas 10×5 to `rtsp://127.0.0.1:8555/portraits`.

Status transmisji znajdziesz zaraz pod checkboxami w zakładce VIDEO. Jeżeli pokazuje `ATLAS OFF`, portrety nie są opublikowane. Jeśli pokazuje `ATLAS ON`, ale nie działa w TD, przyczyną może być serwer lub osobny enkoder. Użyj `DIAGNOZA_PORTOW.bat` i sprawdź `rtsp_runtime/logs/`.

**Uwaga o wydajności:** 50 wyjść to limit konfiguracji, a nie obietnica jednoczesnych 50 sprawnie działających transmisji. W razie spadku FPS użyj jednego strumienia `/portraits` i kadruj go w TD.

## Aktualne porty

| Przeznaczenie | Port |
|---|---|
| Wideo RTSP (`facetrack`, `portraits`, `person1`…`person50`) | 8555 |
| Audio RTSP (pięć głosów) | 8554 |
| OSC liczby, ekspresje, triggery | UDP 9000 |
| OSC tekst TTS | UDP 9001 |
| HTTP WAV (opcjonalne) | 8765 |

**Testy:** testy jednostkowe i test okna wykonane na środowisku testowym. Do ostatecznej weryfikacji poprawności odbioru wideo potrzebny jest działający serwer RTSP i TouchDesigner na komputerze użytkownika.
