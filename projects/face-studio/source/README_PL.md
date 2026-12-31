# FaceTrack Studio v8.4 — STOP/START RTSP FIX

**Nowe w tej wersji:** zatrzymanie kamery nie zamyka RTSP, a czarne klatki utrzymują połączenie w TouchDesignerze. Po START wraca ten sam strumień. Poprawiono synchronizację zamykania przechwytywania.

Najpierw przeczytaj `README_V84_START.md`.

---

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


---

# Instrukcja funkcji wcześniejszych wersji

# FaceTrack Studio v8.2 — by Salafurka

**Nowość: RTSP wideo z gotowej aplikacji do Video Stream In TOP.**

W v8.1 serwer na porcie 8554 przesyłał WYŁĄCZNIE 5 głosów. Nie miał `/stream1`. W v8.2 dodano osobny, niezależny serwer H.264 obrazu *po analizie*, ze wszystkimi włączonymi nakładkami na samym obrazie (Face / Blob / YOLO / HUD). Panel boczny aplikacji i opisy tekstowe NAD kamerą nie są częścią strumienia — to tylko UI.

## Instrukcja w 6 krokach

1. Zamknij poprzednią wersję FaceTrack. Rozpakuj całą v8.2 do nowego folderu i uruchom `INSTALL.bat`, potem `START.bat`. **Albo** jeśli masz działającą v8.1, zastosuj małą łatkę `PATCH_v8_1_to_v8_2` nad plikami istniejącej aplikacji; biblioteki i modele pozostają.
2. W FaceTrack w lewym panelu w sekcji **WYSYŁANIE OBRAZU DO TOUCHDESIGNERA** zaznacz `VIDEO RTSP LIVE — gotowy obraz z nakładkami`. Ustaw `port=8555`, `960` lub `1280` szerokości, `15 FPS` na początek.
3. Kliknij **START** na kamerze i sprawdź status `VIDEO RTSP: :8555/facetrack | ...klatek`. TTS nie musi być włączony. W razie braku serwera MediaMTX uruchom `INSTALL_RTSP.bat`.
4. Na komputerze z TouchDesignerem dodaj **Video Stream In TOP**, `Mode=Server`, `Active=On`, `Play=On`. URL: `rtsp://IP_KOMPUTERA_FACETRACK:8555/facetrack`. IP to adres laptopa/PC **z uruchomionym FaceTrack**. Na tym samym komputerze użyj `127.0.0.1`. Przy Windows ICS laptop → PC jest to często `192.168.137.1`.
5. W `Video Stream In TOP` naciśnij `Reload` (Pulse), jeśli wcześniej był wpisany inny URL. Nie używaj `/stream1`; nazwa ścieżki to dokładnie `/facetrack`.
6. Jeśli nie ma obrazu, przetestuj `Test-NetConnection IP -Port 8555` na odbiorniku, w FaceTrack przejrzyj `rtsp_runtime/logs/mediamtx_video.log` i `ffmpeg_video.log`, zezwól na TCP 8555 w zaporze prywatnej sieci Windows.

## Jednoczesne audio, obraz i dane

| Wyjście FaceTrack | Odbiornik TD | Adres / port |
|---|---|---|
| GOTOWY OBRAZ z detekcją | Video Stream In TOP | `rtsp://IP:8555/facetrack` |
| Głosy 1-5 na żywo | 5 × Audio Stream In CHOP | `rtsp://IP:8554/voice1` ... `/voice5` |
| Wartości / triggery | OSC In CHOP | UDP `9000` do IP TouchDesignera |
| Tekst narracji | OSC In DAT | UDP `9001` do IP TouchDesignera |

**Uwaga:** video 8555 działa niezależnie od TTS i jest wysyłane TYLKO, gdy w FaceTrack uruchomiono kamerę i włączono VIDEO RTSP. Strumień to stała rozdzielczość 16:9, H.264 4:2:0. Puste/zasłonięte fragmenty kadru mogą mieć czarne pasy (letterbox) zamiast deformowania obrazu. Gdy analiza jest wolna, nowe klatki będą powtarzane, by utrzymać ciągły strumień. Sam sygnał wideo ma dodatkowy bufor sieciowy i kodowania, więc nie jest zerolatencyjny. Serwery nie mają uwierzytelnienia, korzystaj wyłącznie z zaufanego LAN.

Wszystkie funkcje v8.1 (5 głosów, YOLO, mimika, OSC, ikonka duszka, nieruchomy podgląd kamery, napisy bez cienia) pozostały.

---

# FaceTrack Studio v8 — by Salafurka

**Windows 10/11 · MediaPipe · YOLO COCO 80 · pięć narratorów · RTSP LIVE do Audio Stream In CHOP · OSC**

## Najważniejsze poprawki v8

1. **RTSP LIVE**, pięć niezależnych strumieni audio AAC, aktywnych przez cały czas działania TTS. Nawet gdy narrator nie mówi, jego strumień wysyła ciszę i pozostaje połączony. Dotychczasowy eksport WAV/HTTP i OSC nadal działa, ale nie jest potrzebny do Audio Stream In.
2. Poprawiony tryb automatycznego głosu: gdy brak żeńskiego głosu SAPI5, jest wybierany dostępny głos systemowy zamiast wyłączania syntezy błędem. W panelu można wybrać **urządzenie wyjściowe Windows** dla lokalnego odsłuchu. Błędy pojawiają się przy głosach, a logi RTSP w `rtsp_runtime/logs/`.
3. **Kamera nie przeskakuje** przy pojawianiu się nowych linijek tekstu. Nagłówek, szczegóły mimiki i narrator zajmują zawsze tyle samo miejsca, dzięki czemu podgląd ma stałą pozycję.

## Instalacja / aktualizacja

1. Rozpakuj nowy ZIP do **nowego folderu**. Nie kopiuj starego `.venv`, modeli ani plików aplikacji, ale możesz zachować i przenieść swoje `settings.json` ze starej v7. Nowa wersja dopisze brakujące ustawienia RTSP.
2. Uruchom `INSTALL.bat`. Instalator tworzy `.venv`, instaluje biblioteki i YOLO, następnie pobiera **MediaMTX v1.21.4** (oficjalny serwer RTSP) z GitHub i FFmpeg z pakietu `imageio-ffmpeg`. Pobierany plik jest weryfikowany przez SHA-256. Obie biblioteki działają jako procesy kontrolowane przez FaceTrack; nie trzeba ich uruchamiać oddzielnie.
3. Jeśli MediaMTX nie pobierze się podczas instalacji, uruchom `INSTALL_RTSP.bat` (np. po przywróceniu internetu). Bez MediaMTX zwykła analiza i lokalny TTS nadal działają.
4. Uruchom `START.bat`, włącz **Włącz silnik mowy (master)** oraz **RTSP LIVE (5 ciągłych strumieni)**. Port: `8554` (można zmienić).
5. Otwórz **USTAW GŁOSY 1–5** i naciśnij **TEST GŁOSU** przy każdym aktywnym narratorze. Upewnij się, że ma zaznaczone **Wysyłaj ten głos do TouchDesignera** i **Wysyłaj audio**.
6. Aby głosy przypisywały się osobom automatycznie, włącz **AUTO ASSIGN** i następnie START kamery.

## Odbiór w TouchDesignerze, dokładnie w Audio Stream In CHOP

W TouchDesignerze (na tym samym PC lub drugim komputerze w tej samej LAN) stwórz pięć operatorów **Audio Stream In CHOP**, każdemu ustaw `Active=On`, `Source Type=Server`, `Play=On` i jeden z adresów:

```text
rtsp://IP_KOMPUTERA_FACETRACK:8554/voice1
rtsp://IP_KOMPUTERA_FACETRACK:8554/voice2
rtsp://IP_KOMPUTERA_FACETRACK:8554/voice3
rtsp://IP_KOMPUTERA_FACETRACK:8554/voice4
rtsp://IP_KOMPUTERA_FACETRACK:8554/voice5
```

* Jeśli TD i FaceTrack są na tym samym PC, użyj `127.0.0.1` jako IP.
* Jeśli FaceTrack działa na laptopie, a TD na stacjonarnym PC, użyj adresu IPv4 laptopa widocznego na jego interfejsie LAN, np. `192.168.137.1`. Adres `127.0.0.1` **nie łączy komputerów między sobą**.
* Do odsłuchu podłącz strumień do `Audio Device Out CHOP` (`Active=On`) i wybierz głośniki. Możesz osobno przetwarzać każdy głos, albo zsumować sygnały (Math CHOP → Combine CHOPs: Add, ewentualnie normalizacja).
* RTSP korzysta z **TCP 8554**. Jeśli drugie urządzenie nie odbiera, zezwól na TCP 8554 w zaporze Windows komputera FaceTrack (najlepiej tylko prywatna sieć LAN).
* Po uruchomieniu RTSP powinny być aktywne wszystkie pięć strumieni, nawet jeżeli widzisz zero osób — wtedy przesyłają **ciszę**.

**Uwaga dotycząca opóźnienia:** jest to ciągły stream audio, ale SAPI5 nadal najpierw syntezuje całą krótką wypowiedź do pamięci/WAV, a potem przesyła próbki w czasie rzeczywistym. Głos będzie startował z opóźnieniem wymaganym na syntezę i bufor RTSP, nie jest to synteza fonem-po-fonemie. Ustaw krótki interwał i krótkie zdania, jeśli zależy Ci na szybkości reakcji.

## Gdy nie słychać głosu

1. W aplikacji wybierz **ODTWARZANIE LOKALNE — WYBÓR GŁOŚNIKÓW**, np. właściwe słuchawki/głośniki, następnie Zastosuj głośniki.
2. Sprawdź `Włącz silnik mowy (master)`, aktywność poszczególnych głosów oraz `Odtwarzanie lokalne` w ich opcjach. Włącz TEST GŁOSU.
3. Jeśli `Kobiecy (automatycznie)` nie był dostępny w Windows SAPI5, v8 wybierze inny zainstalowany głos, zamiast pozostawić ciszę. Aby zapewnić naprawdę kobiecy głos, wybierz działający żeński głos z listy SAPI5.
4. Sprawdź mikser głośności Windows i aktywne urządzenie audio. Komunikat „Lokalne audio:” wskazuje błąd sounddevice / PortAudio.
5. Odsłuchaj ten sam RTSP w VLC (`Media → Open Network Stream`) dla rozróżnienia błędów TTS/RTSP i TD.
6. Jeżeli po TEST GŁOSU strumień nadal jest cichy, sprawdź `rtsp_runtime/logs/mediamtx.log`, `ffmpeg_voice1.log` itd. i prześlij te logi. W przypadku błędu SAPI skopiuj tekst z panelu głosu.

## Dotychczasowe funkcje v7 zachowane

- Pięć osobnych narratorów i autoprzydział do osób, gdy osoba zniknie zwolnienie po 2 s.
- 50 twarzy jako konfigurowalny limit (nie gwarancja 50 rozpoznań na żywo).
- Detekcja sylwetek, 80 klas COCO, telefonów/krzeseł/kanap, możliwy kontakt, bloby i obrys twarzy.
- Obliczenia mimiki i triggery OSC, port `9000`, tekst na porcie `9001`.
- Opcjonalna stara ścieżka `http://IP:8765/voice1/latest.wav` itp.
- Ikonka duszka i nazwa **by Salafurka**.

## Granice i bezpieczeństwo

Analiza mimiki oznacza widoczne wzorce ruchu twarzy, **nie wiarygodne odczytywanie rzeczywistych emocji**. Możliwy kontakt nie jest pewnym potwierdzeniem dotyku. Port RTSP w tej wersji nie ma hasła — używaj go w zaufanej sieci, nie wystawiaj do Internetu. MediaMTX (MIT) i FFmpeg mają osobne licencje zależne od dystrybucji; dla wykorzystania komercyjnego sprawdź wymagania YOLO Ultralytics.

**Testy przed wydaniem:** sprawdzono składnię modułów, wcześniejsze testy 20/20, UI w Xvfb, symulowane odczyty i PCM WAV→48 kHz. Nie da się tu zweryfikować Windows SAPI5 ani rzeczywistego odbioru RTSP w TouchDesignerze bez Windowsa i Twojego sprzętu.

---

## Szczegóły poprzedniej wersji (v7)

# FaceTrack Studio v7 — by Salafurka

**Windows 10/11 · MediaPipe · YOLO COCO-80 · OSC · 5 niezależnych głosów TTS SAPI5**

## NOWOŚĆ v7: AUTO ASSIGN — jedna osoba = jeden głos

1. W głównym oknie włącz **Włącz silnik mowy (master)**.
2. Zaznacz **AUTO ASSIGN: jeden głos na każdą osobę (maks. 5)**.
3. Przy pierwszym włączeniu trybu AUTO program aktywuje wszystkie pięć głosów (i ich opisy mimiki). Możesz wyłączyć dowolny z pięciu w panelu **USTAW GŁOSY 1–5**. Dla każdego ustaw niezależnie barwę/voice, tempo, pitch, głośność, częstotliwość, odtwarzanie lokalne i wysyłanie do TD.
4. Włącz kamerę (`START`). FaceTrack śledzi osoby przez YOLO, twarze przez MediaPipe, a następnie kojarzy je na podstawie pozycji w obrazie. Gdy widzi tylko twarz bez wykrytej sylwetki, nadal może przypisać jej głos.
5. Pierwsza osoba dostaje pierwszy wolny głos, druga — kolejny. Przypisania pozostają aktywne przy zmianie kolejności obiektów na liście. Krótkie utraty detekcji nie zwalniają głosu natychmiast: slot jest rezerwowany na **2 sekundy**. Gdy osoba zniknie na dłużej, jej slot jest zwalniany i może zostać przypisany kolejnej osobie.
6. Głos czyta **mimikę przypisanej twarzy**, a nie zbiorcze wyniki wszystkich twarzy. Jeśli włączysz u danego narratora „Obiekty YOLO”, zaznaczy, że są to obiekty w *całym kadrze*, niekoniecznie należące do tej osoby. Kontakt opisze tylko wtedy, gdy detekcja przypisuje go do osoby z danego głosu.

Dla braku/zasłonięcia twarzy otrzymujesz `voiceN_face_visible = 0`, podczas gdy `voiceN_present` może nadal mieć wartość `1`, gdy YOLO widzi sylwetkę. `voiceN_assigned = 1` wskazuje zarezerwowany głos, także w okresie 2 sekund podtrzymania. Dla szóstej i kolejnych osób nie przydziela się nowych głosów, dopóki jeden z pięciu slotów nie zostanie zwolniony.

**Uwaga o identyfikacji:** ID jest tymczasowym numerem śledzenia w obrazie, nie rozpoznaniem tożsamości. Przy zasłonięciach, krzyżowaniu się osób, zmianie kadru lub słabym oświetleniu ID może się pomylić lub zostać przydzielone na nowo. Nie jest to system pewnej identyfikacji osób. Opisy `sad_like` / `angry_like` są wskaźnikami mimiki, nie dowodem emocji.

### Kanały AUTO w TouchDesignerze

`OSC In CHOP` — UDP **9000**. W prawym panelu programu zaznacz kanały, które chcesz transmitować. Dla wszystkich pięciu numerów `voice1`...`voice5` dostępne są:

| Przykładowy kanał | Znaczenie |
|---|---|
| `/auto_voice_count` | Liczba aktualnie obecnych osób z przydzielonym głosem (0–5) |
| `/voice1_assigned` | 1 — głos ma przypisanie lub jest chwilowo zarezerwowany |
| `/voice1_present` | 1 — osoba jest teraz wykrywana w kadrze |
| `/voice1_person_id` | Numer trackingu sylwetki YOLO (0 przy samym face trackingu) |
| `/voice1_face_id` | Numer trackingu twarzy MediaPipe (0 jeśli nie był widoczny) |
| `/voice1_face_visible` | 1 — w tym momencie można analizować mimikę |
| `/voice1_x`, `/voice1_y` | Pozycja przypisanej osoby, 0–1 |
| `/voice1_smile`, `/voice1_sad_like`, `/voice1_angry_like` | Mimika konkretnej osoby, 0–1 |
| `/voice1_speech_seq` | Nowa wypowiedź tego konkretnego głosu |

Także **wszystkie pozostałe wskaźniki mimiki** są dostępne jako `voiceN_<nazwa>`, np. `voice3_surprise`, `voice4_blink`, `voice5_mouth_open`. Kanały osoby są wysyłane tylko gdy dany głos ma zaznaczone **Wysyłaj ten głos do TouchDesignera**. Są one wybierane w ogólnej liście kanałów OSC po prawej stronie, tak jak w v6.

**Każdy głos ma niezależny plik WAV i tekst**: `/voice1_speech_text` ... `/voice5_speech_text` do `OSC In DAT` UDP 9001 oraz `http://IP_FACETRACK:8765/voice1/latest.wav` ... `/voice5/latest.wav` do pobrania w TD. Skrypt `TouchDesigner_5_Voices_Callback.py` nadal działa; nie trzeba zmieniać nazw pięciu `Audio File In CHOP`.

Tryb AUTO można wyłączyć, aby powrócić do starego, ręcznego trybu narracji globalnej. W tym trybie każdy aktywny głos może niezależnie opisywać cały kadr, tak jak w v6.

## Nowość: 5 równocześnie mówiących głosów

W panelu po lewej stronie znajdziesz **SPEECH / TTS — 5 NIEZALEŻNYCH GŁOSÓW**. Kliknij **USTAW GŁOSY 1–5**. Otworzy się osobne okno z pięcioma zakładkami. Każda zakładka ma:

- **Włącz GŁOS** — niezależny przełącznik.
- **Wysyłaj ten głos do TouchDesignera** — wspólny przełącznik wysyłania OSC/WAV.
- **Wysyłaj WAV przez HTTP** — osobna zgoda na transmisję audio.
- **Wysyłaj tekst przez OSC In DAT** — osobna transmisja tekstu.
- **Odtwarzaj głos lokalnie** — oddzielna kontrola głośników Windows.
- **Czytaj tylko po zmianie** — gdy wyłączone, powtarza informacje co zadany interwał.
- **Wybór konkretnego głosu SAPI5** z tych, które są zainstalowane na Windows.
- **Szybkość -10 do +10**, **Barwa/Pitch -10 do +10**, **Głośność 0–100** — każdy głos ma swoje wartości.
- **Interwał 1–300 s**, **próg ekspresji 0.1–0.9** — osobno.
- Zakres narracji: **liczba osób**, **mimika**, **obiekty YOLO**, **interakcje** — osobne przełączniki na każdy głos.
- **TEST GŁOSU 1–5** — odsłuch bez uruchamiania kamery.

W trybie ręcznym włącz **Włącz silnik mowy (master)** na głównym panelu oraz przynajmniej jeden głos. Domyślnie aktywny jest głos 1, reszta wyłączona. Możesz włączyć wszystkie pięć. Mowa jest syntezowana przez pięć niezależnych wątków SAPI5 i odtwarzana przez **jeden programowy mikser dźwięku**, dzięki czemu wypowiedzi mogą się nakładać. Włączenie głośników lokalnych wymaga biblioteki `sounddevice`, instalowanej przez `INSTALL.bat`. Poziom każdego głosu w miksie zależy też od liczby jednocześnie aktywnych głosów, aby ograniczyć przesterowanie.

**Barwa:** rzeczywiście inne głosy wymagają kilku głosów SAPI5 zainstalowanych w Windows. Kontrolka *Pitch* niezależnie zmienia wysokość głosu (jeśli użyty silnik SAPI5 to obsługuje), ale nie jest pełną zmianą barwy/timbre syntetyzatora. Niektóre głosy ignorują XML pitch. Głosy OneCore z systemowych ustawień dostępności nie zawsze pojawiają się na liście klasycznego SAPI5. Bez dodatkowych silników można użyć tego samego głosu z pięcioma różnymi wysokościami i prędkościami, ale nie gwarantuje to pięciu całkowicie różnych brzmień.

## Instalacja

1. Rozpakuj v7 do **nowego folderu** (nie mieszaj z działającą v6).
2. Uruchom `INSTALL.bat`. Instalator tworzy `.venv` i instaluje biblioteki do kamery, MediaPipe, YOLO, Windows SAPI5 i miksera (`sounddevice`), a także pobiera podstawowy model twarzy. Instalacja wymaga internetu.
3. Uruchom `START.bat`.
4. Źródło `0` to USB. Tapo C220: `rtsp://LOGIN:HASLO@192.168.x.x:554/stream1` — użyj konta kamery Tapo.
5. W FaceTrack wpisz **IP komputera z TouchDesignerem** w OSC Host; port CHOP domyślnie `9000`. OSC tekst domyślnie `9001`, a HTTP WAV `8765`.
6. W panelu głosów ustaw niezależnie każdego narratora i kliknij ZASTOSUJ.

Ustawienia v6 zachowasz kopiując `settings.json` ze starego folderu do folderu v7 **przed pierwszym startem**. Zachowaj kopię pliku. Ustawienia starszych wersji nadal są częściowo zgodne.

## Pięć niezależnych wyjść do TouchDesignera

### OSC In CHOP, UDP 9000

W prawej kolumnie FaceTrack zaznacz kanały `voice1_speech_*`...`voice5_speech_*` (domyślnie włączone). Każdy głos wysyła:

| Kanał | Znaczenie |
|---|---|
| `/voice1_speech_seq` ... `/voice5_speech_seq` | Numer nowej wypowiedzi w danym kanale; dobry trigger dla TD |
| `/voice1_speech_playing` ... `/voice5_speech_playing` | 1 podczas wypowiedzi danego głosu; 0 po zakończeniu |
| `/voice1_speech_active` ... `/voice5_speech_active` | 1 przy rozpoczęciu wypowiedzi, 0 po zakończeniu |
| `/voice1_speech_duration` ... `/voice5_speech_duration` | Długość przygotowanego WAV w sekundach |

`/speech_seq`, `/speech_playing`, `/speech_active`, `/speech_duration` z v5 są wysyłane także dla głosu 1 (zgodność z wcześniejszymi projektami TD).

### OSC In DAT, UDP 9001

Oddzielne teksty: `/voice1_speech_text`, `/voice2_speech_text`, `/voice3_speech_text`, `/voice4_speech_text`, `/voice5_speech_text`. Dla głosu 1 zostaje również `/speech_text` z v5. Tekst jest wysyłany tylko wtedy, gdy dany głos ma włączoną transmisję do TD i tekst OSC.

### Audio WAV, HTTP TCP 8765

Każdy głos ma osobne pliki, generowane w jego katalogu:

- `http://IP_FACETRACK:8765/voice1/latest.wav`
- `http://IP_FACETRACK:8765/voice2/latest.wav`
- `http://IP_FACETRACK:8765/voice3/latest.wav`
- `http://IP_FACETRACK:8765/voice4/latest.wav`
- `http://IP_FACETRACK:8765/voice5/latest.wav`

Dokładny plik o numerze wyemitowanym przez OSC: `/voice3/12.wav` dla `voice3_speech_seq = 12` (to zapobiega pomyleniu najnowszych wypowiedzi). Aplikacja przechowuje maksymalnie 20 ostatnich WAV na każdy głos. HTTP zwraca `403` gdy dany głos jest wyłączony lub nie wysyła audio do TD. **WAV to osobne wypowiedzi, nie pięć ciągłych strumieni na żywo** — w TD odtwarzasz je po triggerze.

W folderze jest plik `TouchDesigner_5_Voices_Callback.py` do wklejenia w CHOP Execute DAT. Utwórz pięć `Audio File In CHOP` o nazwach `audio_voice1`...`audio_voice5`, a następnie połącz je przez `Math CHOP` (dodawanie) i `Audio Device Out CHOP`, aby słyszeć pięć głosów naraz. Odbieraj kanały `voice1_speech_seq`...`voice5_speech_seq` w `OSC In CHOP`, przekaż do `CHOP Execute DAT` i włącz **Value Change**. W skrypcie ustaw IP komputera FaceTrack. Jeżeli TD znajduje się na tym samym komputerze, użyj `127.0.0.1`.

### Sieć i bezpieczeństwo

UDP 9000/9001 (do TD) i TCP 8765 (HTTP audio na komputerze z FaceTrack) muszą być dostępne w Twojej sieci lokalnej i dopuszczone przez Zaporę Windows. **Brak hasła i szyfrowania w lokalnym serwerze HTTP WAV** — używaj wyłącznie zaufanej sieci LAN, bez przekierowania portu na internet. Przełącznik wysyłania pojedynczego głosu blokuje także pobranie jego WAV przez HTTP.

## Pozostałe funkcje

Zachowane z v5: podgląd USB / Tapo C220 RTSP, MediaPipe, Blob/Face Outline/Face Mesh jako osobne przełączniki, do 50 twarzy w ustawieniach, 52 współczynniki MediaPipe + ekspresje pochodne, YOLO COCO-80 (telefon, krzesło, kanapa, kubek i inne), YOLO Pose (bliskość/niedokładny kontakt), OSC dla wszystkich parametrów, opcjonalna szacunkowa grupa wieku, ikona duszka, nazwa **FaceTrack Studio — by Salafurka**. Nie ma klasyfikacji płci osób w kadrze.

**Nie można bezpośrednio odczytać z twarzy prawdziwych emocji.** Etykiety `sad_like` czy `angry_like` są przybliżoną oceną widocznego układu mimiki. Głos czyta tylko wyniki FaceTrack, a nie cały pulpit ani prywatne wiadomości.

## Testy i ograniczenia

Przetestowano składnię, GUI w symulowanym środowisku, 20 testów jednostkowych, stabilność przypisań w uproszczonych scenariuszach, wejścia i wyjścia osób, OSC per voice, HTTP dla wielu głosów oraz miksowanie próbnych sygnałów audio. **Synteza SAPI5 i rzeczywisty wielogłosowy odsłuch na Windows, kompatybilność konkretnej wersji Python/PortAudio i odbiór audio WAV na prawdziwym TouchDesignerze nie zostały zweryfikowane w tym środowisku.** Zainstalowany głos może różnie interpretować pitch. Przy pięciu głosach jednocześnie zwiększaj stopniowo ustawienia, aby uniknąć zakłóceń.


## Poprawka 8.1 – czytelne etykiety twarzy
- Wyłączono czarny obrys/cień pod napisami, który powodował efekt rozmycia.
- Etykiety mimiki wyświetlane są jednokrotnie, ostrą jasną czcionką na niewielkim płaskim, półprzezroczystym tle.
- Gdy twarze stoją blisko siebie, aplikacja dobiera bezkolizyjne pozycje etykiet.
- Jeżeli na ekranie nie ma miejsca, wyświetlany jest tylko numer twarzy lub etykieta zostaje pominięta – zamiast nakładania napisów.
- Wszystkie pozostałe funkcje v8 (RTSP, OSC, 5 głosów, stabilny podgląd) pozostają bez zmian.
