# World Pulse

**Paweł Sołoducha / Pablo Salafurka · 2026**  
Generative audiovisual systems / Internet data / Game of Life / Sonification

[English](README.md) | **Polski** · [Powrót do katalogu](../../README.pl.md)

## Art Note / Kontekst artystyczny

World Pulse przedstawia współczesny świat jako żywy organizm, którego kondycja manifestuje się poprzez nieustannie zmieniające się struktury audiowizualne. Pięć generatywnych środowisk reprezentuje różne obszary rzeczywistości: współpracę międzyludzką, przeciążenie informacyjne, niepokój rynków finansowych, aktywność sztucznej inteligencji i jej koszty środowiskowe oraz globalne konflikty.

Dane zostają przekształcone w organiczne formy inspirowane automatem komórkowym Game of Life oraz towarzyszące im kompozycje dźwiękowe. Zamiast przedstawiać informacje w postaci konwencjonalnych wykresów, instalacja pozwala doświadczać ich w sposób sensoryczny i emocjonalny. Jednocześnie zwraca uwagę na subiektywność wyboru danych i metod ich interpretacji, podważając pozorną obiektywność cyfrowego obrazu świata.

Interakcja za pomocą sensora Leap Motion wprowadza element gry, pozwalając jednostce poprzez własne gesty wpływać na obraz i reprezentowane w nim parametry globalnych procesów. Ta symboliczna sprawczość kontrastuje z rzeczywistością, w której działania pojedynczego człowieka rzadko powodują zauważalne zmiany w skali globalnej, a ich osiągnięcie wymaga zaangażowania wielu ludzi.

## Tech Note / Kontekst techniczny

Aplikacja pobiera dane z wybranych źródeł internetowych i przypisuje ich wartości do parametrów pięciu niezależnych systemów generatywnych. Wykorzystuje automat komórkowy inspirowany Game of Life, lokalne przekształcenia pikseli i efekty glitch, których intensywność zależy od danych. Zmiany w strukturach wizualnych są również interpretowane dźwiękowo poprzez sonifikację. Leap Motion umożliwia lokalną ingerencję gestem w parametry wizualizacji, bez zmieniania danych źródłowych w świecie rzeczywistym; dostępne są również inne tryby wejścia sensorycznego zależnie od wersji programu. Każdy świat może być prezentowany oddzielnie i integrowany z TouchDesignerem. System rozróżnia dane pobierane bezpośrednio, dane buforowane oraz parametry estymowane lub modelowane artystycznie.

## Interfejs i dokumentacja wizualna

![World Pulse - interfejs z ustawieniami](images/01-interface.png)

**Interfejs operatorski v3.4.69.** Pięć światów, przypisanie sensorów, sterowanie wizualizacją i audio.

#### Przykłady widoków pełnoekranowych

<table>
  <tr>
    <td width="50%" valign="top"><img src="images/02-human-cooperation.png" alt="Human Cooperation" width="440"><br><b>Human Cooperation</b></td>
    <td width="50%" valign="top"><img src="images/03-information-overload-example.png" alt="Information Overload" width="440"><br><b>Information Overload</b></td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="images/04-global-conflict.png" alt="Global Conflict" width="440"><br><b>Global Conflict</b></td>
    <td width="50%" valign="top"><img src="images/05-global-conflict-interaction.png" alt="Global Conflict (interakcja)" width="440"><br><b>Global Conflict (interakcja)</b></td>
  </tr>
</table>

*Information Overload: przykładowa wizualizacja wspomagana AI na podstawie zdjęcia z 6 grudnia 2026; wartości przykładowe pochodzą z archiwalnego kadru wystawy. Nie jest to aktualny odczyt danych ani nowy pomiar.*

[Oryginalne zdjęcie referencyjne z wystawy](images/06-information-overload-exhibition.webp).

## Sterowanie i przepływ danych

| Obszar | Działanie |
| --- | --- |
| **Światy i sensory** | Przełączanie pięciu wizualizacji, przypisywanie dostępnych sensorów Leap Motion, uruchamianie i zatrzymywanie śledzenia. Gest wpływa na lokalną maskę, deformacje i zachowanie obrazu, nie na internetowe dane źródłowe. |
| **Obraz** | Regulowane linie, soczewka sferyczna, Human Liquid, Smooth Life, położenie bloków legendy i udział symboli (Symbol Blend). Osobne wyjścia pełnoekranowe i tryb falowania/deformacji. |
| **Dane** | Wartości są pobierane z poszczególnych źródeł, walidowane i mapowane na parametry automatu komórkowego. Powstawanie i zanikanie komórek, glitch oraz liczba aktywnych komórek należą do warstwy symulacji. Brak danych nie jest zastępowany udawanym odczytem live. |
| **Audio** | Synteza na żywo, kontrola audio i wyjść (w późniejszych wersjach routing ASIO). Rytm, gęstość i zmiany komórek wpływają na warstwę dźwiękową. |

**Information Overload** wykorzystuje aktywność postów na Bluesky, udział repostów, dominację najczęstszego hashtagu oraz zmianę tempa postów; GDELT dostarcza liczby odrębnych dokumentów medialnych w przedziale czasu. Na kadrze referencyjnym z wystawy zapisano 36,40 postów/s, 701 URL-i/15 min, 47,20% repostów, 0,37% dominacji hashtagu oraz -9,91% zmiany tempa. To archiwalne przykłady, nie aktualne wartości. Liczba komórek i intensywność glitcha są wynikami symulacji, a nie wskaźnikami bezpośrednio mierzonymi w świecie.

## Pobieranie

| Archiwum | Rola | Rozmiar |
| --- | --- | ---: |
| [WorldPulse_v3.4.55_CLEAN_GRIP_LEGEND_FULL_INSTALL.zip](https://drive.google.com/file/d/1oWGYM1BGBeojHeR6mybaipu-_N526xCu/view?usp=drivesdk) | Pełny instalator v3.4.55 | 217.4 kB |

Archiwa zawierają kod i launchery, nie kompletną instalację ze wszystkimi zależnościami. Odnośniki sprawdzono 15.12.2026 w połączonym koncie Drive; nie przeprowadzono ponownych testów dostępu anonimowego ani działania na docelowym Windows.

## Idea i mechanizm

World Pulse przekształca dane o współczesnym świecie w pięć generatywnych środowisk audiowizualnych. Organiczne struktury inspirowane Game of Life, lokalne zakłócenia obrazu i sonifikacja tworzą artystyczne interpretacje procesów globalnych.

| Świat | Tematyka |
| --- | --- |
| Human Cooperation (`coop`) | Współpraca i procesy społeczne |
| Information Overload (`info`) | Obieg i nadmiar informacji |
| Market Panic (`market`) | Aktywność i zmienność rynku |
| AI Metabolism / Water (`ai`) | Aktywność AI i modelowane zużycie zasobów |
| Global Conflict (`conflict`) | Konflikty i napięcia |

```mermaid
flowchart LR
    A[Źródła danych] --> B[Walidacja i bufor]
    B --> C[Mapowanie i model]
    S[Sensor / kamera] --> C
    C --> V[Wizualizacja GPU]
    C --> D[Sonifikacja]
    V --> E[Ekrany / TouchDesigner]
    D --> F[Audio]
```

W udostępnianej wersji 3.4.55 wizualizacja przeglądarkowa ma płótno 1280 × 800 i nakładkę legendy o szerokości 320 px. Zaciśnięcie dłoni odsłania legendę, a otwarcie lub odsunięcie dłoni ją ukrywa. Klawisz `L` / przycisk Legend umożliwia ręczny test. Jest to cecha tej wersji, nie deklaracja finalnych ustawień wystawy.

## Instalacja na Windows

1. Rozpakuj pełny ZIP do nowego folderu, np. `D:\OEC\WorldPulse`.
2. Uruchom `INSTALL_NEW_LAPTOP.bat` (Python 3.12 x64 i lokalne `.venv`). Internet jest potrzebny podczas instalacji oraz do aktualizacji danych. Nie kopiuj `.venv` między komputerami.
3. Opcjonalnie zainstaluj kompatybilne Ultraleap Tracking Software / LeapSDK. Jeśli potrzeba, po instalacji SDK użyj `FIX_PYTHON312_LEAP_R2.bat` i `TEST_LEAP.bat`. Aplikacja może pracować bez Leap Motion.
4. Uruchom `START.bat`, pozostaw konsolę otwartą i wejdź na http://127.0.0.1:8765/living w Chrome lub Edge.
5. Wybierz światy, sprawdź statusy źródeł, opcjonalnie przypisz sensory i uruchom `Start sensors` oraz `Audio ON`. Na początek używaj jednego świata i jednego sensora. `D` wyświetla diagnostykę.
6. Jeżeli używasz AI Metabolism, skonfiguruj własny `openrouter_key.txt` lokalnie według instrukcji. Klucz nie jest częścią paczki; nie udostępniaj go.

## Wyjścia i integracja

- `http://127.0.0.1:8765/combo/view/market` - widok świata; zastąp `market` identyfikatorem innego świata.
- `/gen/view/market` - widok generatywny; `/combo/stream/market` i `/gen/stream/market` - wyjścia MJPEG do integracji, np. z TouchDesignerem. Surowe wyjście generatywne nie zawiera nakładki legendy.
- `/audio/pcm/master` - wyjście PCM; osobne światy i stem-y opisano w instrukcji paczki. Testuj audio osobno przed uruchomieniem wielu wyświetlaczy.
- Zdalny dostęp: użyj adresu IPv4 serwera zamiast localhost, w zaufanej sieci lokalnej. Nie wystawiaj portu na internet.

## Dane, ograniczenia i diagnostyka

Rozróżniaj dane bezpośrednio pobierane, buforowane, estymacje i model artystyczny. W szczególności model zużycia wody nie jest pomiarem globalnego zużycia AI. Sprawdź aktualność źródeł, jednostki i ważność danych przed interpretacją. Nie każda wizualizacja jest bezpośrednim pomiarem na żywo. Dokumentacja v3.4.55 zawiera starsze notatki; aktualizację legendy opisuje `UPDATE_3455.txt`.

Błędy instalacji: `INSTALL_LOG.txt`. Problemy Leap: `LEAP_PYTHON312_R2_LOG.txt`, `LEAP_CONNECTION_LOG.txt`, `LEAP_WORKER_LOG.txt`. Dla wydajności ogranicz liczbę aktywnych światów i używaj przeglądarki z akceleracją GPU. Nie zakładaj stałego FPS.

**Zakres wydania:** na Drive znajduje się pełna wersja v3.4.55. Późniejsze odzyskane patche (do v3.4.70) nie są częścią tej publikacji. Nie przypisujemy temu instalatorowi ich zmian, w tym późniejszego routingu Focusrite i poprawek audio. Finalna konfiguracja wystawy pozostaje do potwierdzenia.

## Licencje i autorstwo

Projekt zrealizowany w ramach stypendium Ministra Kultury i Dziedzictwa Narodowego. Autor udostępnia materiały bezpłatnie do nauki i eksperymentowania. Zewnętrzne zależności i modele zachowują własne warunki licencyjne. Nie publikuj kluczy, haseł, danych osobowych ani plików cache.
