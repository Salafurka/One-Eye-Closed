# World News

**Paweł Sołoducha / Pablo Salafurka · 2026**  
News media / Video grid / Depth and IR tracking

[English](README.md) | **Polski** · [Powrót do katalogu](../../README.pl.md)

## Art Note / Kontekst artystyczny

World News jest refleksją nad współczesnym krajobrazem medialnym, w którym nieustanny przepływ informacji staje się jednym z podstawowych sposobów doświadczania rzeczywistości. Fragmenty przekazów informacyjnych pochodzących z różnych części świata tworzą wielowarstwową strukturę konkurujących ze sobą narracji, obrazów i dźwięków.

Obecność i ruch uczestnika aktywują poszczególne fragmenty przekazu, czyniąc jego ciało narzędziem selekcji informacji. Widz, próbując dostrzec i zrozumieć poszczególne komunikaty, doświadcza jednocześnie niemożności objęcia całego obrazu. Instalacja podejmuje problem ekonomii uwagi, nadmiaru informacji oraz wpływu mediów na zbiorowe wyobrażenie o świecie.

## Tech Note / Kontekst techniczny

World News wykorzystuje lokalną bibliotekę materiałów informacyjnych, które aplikacja rozmieszcza w konfigurowalnej siatce kafelków wideo. Obraz głębi z Kinect v2 lub obraz podczerwieni z Leap Motion jest przekształcany w mapę interakcji. Jej lokalna jasność lub odległość uczestnika wpływa na aktywowanie klipów, ich skalę, widoczność, pozycję w głąb kompozycji oraz odtwarzanie dźwięku. Wydajność wielu jednocześnie odtwarzanych fragmentów zapewniają wersje proxy o obniżonej rozdzielczości, przygotowywane za pomocą FFmpeg. Program operuje na lokalnych materiałach, a nie na transmisji wszystkich kanałów telewizyjnych na żywo.

## Interfejs i widok instalacji

| Panel operatorski i interaktywna siatka | Siatka bez panelu |
| --- | --- |
| ![World News - panel operatorski](images/01-interactive-grid-controls-archive.png) | ![World News - siatka](images/02-news-grid-archive.png) |

*Kadry dokumentują wersję wystawową. Obszary ekranów informacyjnych miejscowo rozmyto na potrzeby publikacji dokumentacji.*

## Zakres publicznego wydania

Publiczne wydania One Eye Closed | VR oraz World News udostępniają mechanizmy generowania, odtwarzania i interakcji z obrazem, bez biblioteki nagrań informacyjnych wykorzystywanej na wystawie jako środek wyrazu artystycznego. Użytkownicy mogą podłączyć własne materiały, do których posiadają odpowiednie uprawnienia.

## Pobieranie

| Archiwum | Rola | Rozmiar |
| --- | --- | ---: |
| [OneEyeClosed_NEWS_v10_42_KINECT_FRAME_WATCHDOG.zip](https://drive.google.com/file/d/1n2L51FTKqe523U4pVuei2uTF_AMHqpD_/view?usp=drivesdk) | Pełna paczka v10.42 | 103.8 kB |

Archiwa zawierają kod i launchery, nie kompletną instalację ze wszystkimi zależnościami. Odnośniki sprawdzono 15.12.2026 w połączonym koncie Drive; dostęp anonimowy, licencje i działanie na docelowym Windows wymagają weryfikacji.

## Idea i mechanizm

World News konfrontuje odbiorcę z nadmiarem konkurujących przekazów informacyjnych. Udostępniona aplikacja v10.42 to interaktywna siatka wideo reagująca na obraz głębi lub podczerwieni. Jest to jeden z wariantów produkcyjnych World News; wieloekranowe pętle krajowe i wcześniejsze eksperymenty z napisami nie są automatycznie częścią tej paczki.

```mermaid
flowchart LR
    A[Legalna lokalna biblioteka wideo] --> B[Proxy FFmpeg]
    B --> C[Siatka kafelków]
    S[Kinect v2 / Leap IR] --> M[Mapa interakcji]
    M --> C
    C --> D[Obraz i audio]
```

Siatka odtwarza lokalne filmy z `STORAGE/recent_news`, a nie transmisję na żywo. Proxy są tworzone przy pierwszej aktywacji kafelka; domyślna specyfikacja opisana w README to maks. 160 × 90 px, 12 FPS, H.264 / AAC. Przy małej bibliotece klipy są powtarzane. Instalator siatki pomija Ollamę i modele AI; nie ma napisów.

## Instalacja na Windows

1. Rozpakuj ZIP do nowego folderu. Na nowym komputerze uruchom `INSTALL_AND_START_NEW_LAPTOP.bat`; w istniejącym środowisku `INSTALL_AND_START.bat`. Instalator preferuje Python 3.12, tworzy `.venv` i instaluje zależności.
2. Przy migracji zachowaj własny kompletny folder `STORAGE` (nie kopiuj starego `config.json`). Do pierwszego testu użyj wyłącznie materiałów, które wolno Ci odtwarzać. Napełnianie biblioteki jest domyślnie wstrzymane.
3. Otwórz http://127.0.0.1:8787/grid i kliknij `START GRID`, aby odblokować dźwięk.
4. Dla Kinect v2 zainstaluj osobno Kinect for Windows SDK 2.0 oraz podłącz sensor z właściwym adapterem i zasilaniem. Wybierz `KINECT V2 · DEPTH`. Kliknij `CALIBRATE EMPTY VIEW` i usuń się z kadru na czas kalibracji.
5. Ustaw próg odległości, wiersze/kolumny i parametry reakcji. W diagnostyce obserwuj mapę głębi, liczbę poprawnych pikseli, wiek klatki i restarty mostu.
6. Alternatywny tryb Leap IR wymaga odpowiedniego Ultraleap Tracking Service i zgody na dostęp do obrazów IR; wybierz lewe/prawe IR oraz skalibruj BLACK/WHITE i FLIP X/Y. Nie jest to tracking szkieletu.

## Diagnostyka

v10.42 zawiera watchdog klatek Kinect, mający ograniczać utrzymywanie zamrożonej sylwetki poprzez restart mostu. Nie gwarantuje to rozwiązania wszystkich problemów sprzętowych. Jeśli brakuje `Microsoft.Kinect.dll`, sprawdź SDK 2.0. Gdy obraz pozostaje czarny, sprawdź `STORAGE/recent_news`, generowanie proxy, uruchomienie siatki i stan sensora. Szczegóły: `README.txt`, `NEW_LAPTOP_README.txt` i instrukcje w ZIP.

Materiał telewizyjny nie jest dołączony jako publiczna biblioteka. Nie publikuj cache ani nagrań nadawców bez praw. Finalny układ 12 ekranów i ustawienia wystawy pozostają osobnym tematem dokumentacji.

## Licencje i autorstwo

Projekt zrealizowany w ramach stypendium Ministra Kultury i Dziedzictwa Narodowego. Materiały przygotowano do bezpłatnej nauki i eksperymentowania. Autorski kod w repozytorium podlega [warunkom licencji](../../LICENSING.md); nagrania nadawców oraz ich proxy nie są objęte tą licencją. Nie publikuj kluczy, haseł, danych osobowych ani plików cache.
