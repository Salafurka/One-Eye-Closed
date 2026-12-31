# Face Studio

**Paweł Sołoducha / Pablo Salafurka · 2026**  
Computer vision / Face tracking / OSC / RTSP

[English](README.md) | **Polski** · [Powrót do katalogu](../../README.pl.md)

## Art Note / Kontekst artystyczny

Face Studio konfrontuje człowieka z jego własnym obrazem przetworzonym przez systemy widzenia maszynowego. Twarz, mimika, obecność i zachowanie uczestnika stają się materiałem podlegającym detekcji, klasyfikacji oraz cyfrowej reprezentacji. Człowiek występuje jednocześnie jako obserwator i obiekt obserwacji.

Instalacja eksploruje rozdźwięk pomiędzy rzeczywistą tożsamością człowieka a jego algorytmicznym portretem. Maszyna próbuje zrozumieć ludzką obecność za pomocą ograniczonego zestawu danych, tworząc własną, fragmentaryczną interpretację jednostki. Praca podejmuje problem uprzedmiotowienia człowieka przez technologię, prywatności oraz granic automatycznej interpretacji ludzkich emocji i zachowań.

## Tech Note / Kontekst techniczny

Face Studio przetwarza obraz z kamery USB lub strumienia sieciowego RTSP za pomocą algorytmów widzenia komputerowego. MediaPipe odpowiada za wykrywanie twarzy i analizę punktów charakterystycznych, a opcjonalny moduł YOLO rozszerza możliwości detekcji obiektów. Aplikacja tworzy wizualne nakładki i indywidualne portrety, a wybrane dane liczbowe oraz tekst mogą być przesyłane przez OSC do TouchDesignera. System oferuje także syntezę mowy i niezależne wyjścia wideo, co umożliwia budowanie wieloekranowych oraz wielokanałowych instalacji. Klasyfikacje ekspresji są estymacjami algorytmicznymi, a nie pomiarem rzeczywistych emocji czy wiarygodną identyfikacją tożsamości.

## Interfejs i dokumentacja wizualna

![Pełny interfejs Face Studio](images/01-interface.png)

**Pełny interfejs aplikacji v9.1.2.** Po lewej ustawienia, w centrum podgląd z detekcjami, po prawej wybór kanałów OSC.

<table>
  <tr>
    <td width="20%" valign="top"><a href="images/02-settings-camera.png"><img src="images/02-settings-camera.png" alt="Camera" width="170"></a><br><b>Camera</b></td>
    <td width="20%" valign="top"><a href="images/03-settings-analysis.png"><img src="images/03-settings-analysis.png" alt="Analysis" width="170"></a><br><b>Analysis</b></td>
    <td width="20%" valign="top"><a href="images/04-settings-video.png"><img src="images/04-settings-video.png" alt="Video" width="170"></a><br><b>Video</b></td>
    <td width="20%" valign="top"><a href="images/05-settings-audio.png"><img src="images/05-settings-audio.png" alt="Audio" width="170"></a><br><b>Audio</b></td>
    <td width="20%" valign="top"><a href="images/06-settings-osc.png"><img src="images/06-settings-osc.png" alt="OSC" width="170"></a><br><b>OSC</b></td>
  </tr>
</table>

*Kliknij zrzut zakładki, aby otworzyć go w pełnej rozdzielczości.*

#### Integracja w TouchDesignerze

![TouchDesigner OSC / RTSP network](images/07-touchdesigner-network.png)

Przykład sieci operatorów odbierającej sygnały aplikacji.

## Ustawienia i możliwości techniczne

| Zakładka | Funkcje |
| --- | --- |
| **Camera** | Wybór kamery USB (indeks) lub strumienia RTSP. Niezależne nakładki: maska twarzy (Blob Fill), kontur, Face Mesh, bounding box, identyfikatory, klasy ekspresji, obiekty, punkty pozy i licznik. Kolory, grubość linii i przezroczystość maski są regulowane na żywo. |
| **Analysis** | MediaPipe analizuje twarze i punkty charakterystyczne. YOLO może zliczać ludzi, rozpoznawać wybrane spośród 80 klas COCO oraz estymować pozycję ciała i możliwy kontakt w obrazie 2D. Ustawienia obejmują limit twarzy (1-50), wariant modelu n/s/m, rozdzielczość inferencji, próg pewności i interwał detekcji. Większa dokładność wymaga więcej zasobów. |
| **Video** | Strumień główny z nakładkami, atlas portretów i do 50 indywidualnych slotów RTSP. Kadrowanie face/head/body, rozdzielczość, FPS, port i indywidualny zestaw nakładek dla każdego portretu. Liczba uruchomionych strumieni wpływa na obciążenie enkoderów. |
| **Audio** | Synteza mowy (TTS) do 15 niezależnych głosów, automatyczny przydział do wykrytych osób, indywidualna wysokość i tempo głosu, reakcje na obiekty lub ekspresje, wybór urządzenia Windows, osobne strumienie RTSP lub WAV HTTP. OSC może przekazywać aktualny tekst wypowiedzi. |
| **OSC** | Adres IP odbiorcy i port wyjściowy; panel po prawej umożliwia wybór pojedynczych kanałów, m.in. `/face_count`, `/people_count`, wejście/wyjście osoby, triggery oraz sygnały mowy. W TouchDesignerze OSC In CHOP odbiera wartości, a OSC In DAT tekst. Domyślne porty: 9000 i 9001. |

Dane z tych modułów mogą sterować obrazem, ruchem, dźwiękiem i tekstem w niezależnej sieci TouchDesignera. Identyfikatory są slotami śledzenia, nie rozpoznaniem tożsamości. Ekspresje, wiek i możliwy kontakt są szacunkami algorytmicznymi, a nie potwierdzonymi cechami lub stanami osoby. Osiągalna liczba jednoczesnych detekcji i strumieni zależy od sprzętu.

## Pobieranie

- **[Face Studio v9.1.2 (ZIP)](downloads/Face_Studio_v9.1.2_AGPL.zip)** - pełny kod i instalator z dołączoną oryginalną poprawką Python/Tk.
- **[Kod źródłowy i licencja AGPL-3.0](source/)** - wszystkie dostarczone pliki aplikacji, w tym launchery i testy.

Modele i zależności są pobierane osobno na warunkach ich dostawców. Nie wykonywano ponownego testu instalacji na Windows.

## Idea i funkcje

Face Studio wykorzystuje obraz z kamery, detekcję twarzy i analizę komputerową jako materiał instalacji. Oprogramowanie przekształca sygnały dotyczące obecności i mimiki w nakładki wizualne, dane OSC, strumienie wideo i wyjścia audio. Estymacje ekspresji nie są wiarygodnym pomiarem emocji wewnętrznych ani tożsamości.

```mermaid
flowchart LR
    A[Kamera USB / RTSP] --> B[Computer vision]
    B --> C[MediaPipe / opcjonalny YOLO]
    C --> D[Nakładki i RTSP]
    C --> E[OSC / synteza mowy]
    D --> F[TouchDesigner]
    E --> F
```

## Instalacja na Windows

1. Rozpakuj nowy ZIP do osobnego folderu i uruchom `INSTALL.bat`. Poprawka Python/Tk jest już zintegrowana.
2. W razie problemu z Pythonem/Tk uruchom dołączony `FIX_PYTHON_INSTALL.bat`.
3. Po sukcesie lub komunikacie CORE READY / YOLO FAILED uruchom `START.bat`. Drugi komunikat oznacza, że należy osobno rozwiązać problem opcjonalnego YOLO, nie że wszystkie moduły działają.
4. Wybierz kamerę USB lub RTSP i sprawdź podgląd. W przypadku Tapo C220 skonfiguruj własny lokalny stream i dane logowania; nie publikuj URL z hasłem. Jeśli strumień jest dostępny tylko na innym PC, sprawdź podsieć i ewentualny przekaźnik MediaMTX.
5. Włącz tracking i sprawdź jedną osobę, następnie wiele osób. Skonfiguruj nakładki, orientację i rozmiar portretów. Włącz wyłącznie potrzebne wyjścia.

## Integracja z TouchDesignerem

| Wyjście | Przykład z instrukcji paczki |
| --- | --- |
| RTSP główny | `rtsp://127.0.0.1:8555/facetrack` |
| Siatka portretów | `rtsp://127.0.0.1:8555/portraits` |
| Indywidualne portrety | `rtsp://127.0.0.1:8555/person1` do `/person50` |
| OSC dane liczbowe | UDP 9000, OSC In CHOP |
| OSC wypowiedzi | UDP 9001, OSC In DAT, `/voice1_speech_text` do `/voice15_speech_text` |

Włącz właściwe wyjścia RTSP i, jeśli potrzeba, `INSTALL_RTSP.bat`. Liczba 50 oznacza dostępne sloty, nie gwarantowaną liczbę jednocześnie śledzonych osób. Dla tekstu wykorzystaj `TouchDesigner_Live_15_Voices_Callback.py` oraz `TEST_TEXT_OSC.bat`. Zmień localhost na właściwy adres hosta przy pracy sieciowej.

## Diagnostyka i prywatność

Użyj `DIAGNOZA.bat`, `DIAGNOZA_VIDEO.bat`, `DIAGNOZA_PORTOW.bat`, `TEST_VIDEO_RTSP.bat`; problemy instalacji sprawdź w `install.log` i logach Pythona. Dla błędów YOLO zacznij od podstawowej detekcji. Nakładka Blob Fill nie jest certyfikowaną anonimizacją. Nie publikuj danych twarzy, nagrań uczestników, ustawień kamery ani danych dostępowych. Nie deklaruj braku zapisu lub wysyłania danych bez sprawdzenia konkretnej konfiguracji.

## Licencje i autorstwo

Projekt zrealizowany w ramach stypendium Ministra Kultury i Dziedzictwa Narodowego. Autor udostępnia materiały bezpłatnie do nauki i eksperymentowania. Zewnętrzne zależności i modele zachowują własne warunki licencyjne. Nie publikuj kluczy, haseł, danych osobowych ani plików cache.

**Licencja aplikacji:** [AGPL-3.0-only](source/LICENSE). Kod źródłowy jest dostępny w całości. Zdjęcie interfejsu przedstawia autora. Aplikacja służy analizie widocznej ekspresji w kontekście artystycznym, nie ocenie emocji wewnętrznych ani tożsamości. Nie wykorzystuj jej do wnioskowania o emocjach w miejscu pracy lub instytucjach edukacyjnych ani do innych zastosowań zabronionych przez AI Act. Informuj uczestników o pracy kamery i przetwarzaniu danych; nie udostępniaj rozpoznawalnych nagrań bez właściwej podstawy.
