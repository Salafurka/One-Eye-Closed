# PingPong AI

**Paweł Sołoducha (Pablo Salafurka), 2026**  
Instalacja generatywna | Image-to-image / ComfyUI / LAN / screen capture

[Powrót do katalogu projektu](../../README.pl.md) · [English](README.md)


## Art Note / Kontekst artystyczny

PingPong AI rozwija ideę Utopii i Dystopii poprzez proces ciągłej, generatywnej reinterpretacji obrazu. Materiał wizualny pochodzący bezpośrednio ze świata Dystopii staje się punktem wyjścia dla dwóch przeciwstawnych narracji tworzonych przez sztuczną inteligencję. Kolejne iteracje obrazu mogą oddalać się od swojego pierwowzoru, tworząc autonomiczne wizje alternatywnych rzeczywistości.

Sztuczna inteligencja pełni tu funkcję nie tylko narzędzia kreacji, lecz również aktywnego pośrednika w procesie postrzegania świata. Instalacja zwraca uwagę na wpływ modeli, ich danych treningowych oraz instrukcji człowieka na kształt generowanych rzeczywistości. Stawia pytanie o to, kto jest autorem wizji przyszłości w świecie, w którym obrazy coraz częściej powstają poprzez algorytmiczną interpretację innych obrazów.

## Tech Note / Kontekst techniczny

PingPong AI wykorzystuje dwa równoległe procesy generowania obrazów typu image-to-image, oparte na modelach dyfuzyjnych uruchamianych poprzez ComfyUI. W konfiguracji wystawienniczej osobny moduł ScreenGrab Sender przechwytuje obraz Dystopii z Unreal Engine i przesyła klatki przez sieć lokalną do odbiornika aplikacji. Każdy proces generatywny wykorzystuje własny model i instrukcje tekstowe, a dostępne mechanizmy sprzężenia zwrotnego pozwalają wprowadzać wcześniejszy wynik do następnych iteracji oraz okresowo mieszać go z obrazem źródłowym. Interpolacja ruchu pomiędzy generowanymi klatkami wspiera płynność prezentacji. Procesy mogą działać na niezależnych kartach graficznych lub komputerach połączonych siecią, a oba strumienie można wyświetlać osobno.

## Interfejs i dokumentacja wizualna

![Oryginalny interfejs PingPong AI](images/01-operator-interface.png)

**Interfejs v1.8.1 Coherent Morph.** Autentyczny zrzut działającej aplikacji w trybie Strict PingPong; klucz odbiornika zasłonięto przed publikacją.

#### Utopia / Dystopia - przykłady generacji

Siedem zrzutów porównawczych, Utopia po lewej i Dystopia po prawej. Są to przykłady pracy programu, nie zewnętrzne rendery poglądowe.

![Utopia / Dystopia - przykład 01](images/comparison-01.png)

![Utopia / Dystopia - przykład 02](images/comparison-02.png)

![Utopia / Dystopia - przykład 03](images/comparison-03.png)

![Utopia / Dystopia - przykład 04](images/comparison-04.png)

![Utopia / Dystopia - przykład 05](images/comparison-05.png)

![Utopia / Dystopia - przykład 06](images/comparison-06.png)

![Utopia / Dystopia - przykład 07](images/comparison-07.png)

## Sprzężenie zwrotne i sterowanie generacją

W trybie **Strict PingPong** oba światy pracują naprzemiennie. Klatka Utopii staje się materiałem dla Dystopii, a wynik Dystopii wraca do procesu Utopii. Każdy model interpretuje obraz drugiego świata zgodnie z własnym promptem. W rezultacie kolejne obrazy reagują na siebie, utrzymując część geometrii poprzedniej klatki lub stopniowo ją zmieniając. To dialog dwóch modeli, a nie dwie niezależne, statyczne ilustracje. Tryby asynchroniczne pozwalają generować obrazy w niezależnym tempie.

| Obszar | Działanie |
| --- | --- |
| **Network input** | ScreenGrab Sender przechwytuje obraz Dystopii z Unreal Engine. Odbiornik LAN przyjmuje klatki; można wykorzystać je jako seed, mieszać z feedbackiem lub okresowo odświeżać. |
| **Per world / GPU & model** | Niezależny wybór GPU i modelu dla każdego świata. Na zrzucie v1.8.1: DreamShaper8 LCM dla Utopii oraz Realistic Vision V6 dla Dystopii. Regulacja rozdzielczości, steps, CFG, denoise, interwału, samplera, schedulera i opcjonalnego Canny ControlNet. |
| **Anti-stagnation** | Analiza podobieństwa i zmienności klatek, ponowne zasianie, domieszka wejścia na żywo oraz mutacja promptu pomagają przerwać powtarzanie się obrazu. |
| **Distributed worker** | Możliwość podziału pracy pomiędzy komputery z GPU w sieci Ethernet; tryb LAN Async lub LAN Strict. |
| **Motion Morph / output** | Interpolacja ruchu między kolejnymi obrazami, niezależne okna fullscreen i dopasowanie do wybranych ekranów. FPS prezentacji nie oznacza liczby inferencji na sekundę. |

Parametry widoczne na zrzucie opisują przykładową sesję, a nie potwierdzony preset z wystawy.

## Pobieranie

| Archiwum | Rola | Rozmiar |
| --- | --- | ---: |
| [Utopia_Dystopia_Studio_v1_8_MotionMorph_LAN.zip](https://drive.google.com/file/d/1ZlKBrR0eUK4q3ltRF0z332l4Sbr11iXw/view?usp=drivesdk) | Pełna paczka v1.8 | 62.6 kB |
| [Utopia_Dystopia_v1_8_2_Fullscreen_Performance_PATCH.zip](https://drive.google.com/file/d/18HyA1UWYaOqra4ElFkfNtb_Whw4OqL5K/view?usp=drivesdk) | Patch do v1.8 lub v1.8.1 | 26.3 kB |
| [ScreenGrab_Sender_v1.zip](https://drive.google.com/file/d/1ck_anCb-oviR1NQ9Hnywue1QEz5YcTvH/view?usp=drivesdk) | Osobny sender na laptop | 7.4 kB |

Archiwa zawierają kod i launchery, nie kompletną instalację ze wszystkimi zależnościami. Odnośniki sprawdzono 15.12.2026 w połączonym koncie Drive; nie przeprowadzono ponownych testów dostępu anonimowego ani działania na docelowym Windows.

**Kolejność:** wypakuj v1.8, a przed uruchomieniem nałóż v1.8.2 do tego samego folderu na obu PC; patch obejmuje v1.8, więc pośredni v1.8.1 nie jest wymagany. Na nowym komputerze użyj `INSTALL_AND_START.bat` dla mastera i `START_LAN_WORKER.bat` dla workera. Przy aktualizacji zachowaj runtime, ComfyUI, modele i output. ScreenGrab Sender instaluj oddzielnie na laptopie renderującym Dystopię. Na Drive nie ma samodzielnego v1.8.1, ale instrukcja v1.8.2 jawnie dopuszcza obie wersje bazowe.


## 1. Idea

PingPong AI rozwija motyw dwóch równoległych wizji rzeczywistości za pomocą generatywnej sztucznej inteligencji. Ten sam materiał wejściowy staje się punktem wyjścia dla przeciwstawnych obrazów utopii i dystopii. Model AI nie jest neutralnym narzędziem reprodukcji, lecz kolejnym filtrem percepcji.

## 2. Mechanizm wystawienniczy

Źródłem obrazu podczas wystawy był render świata Dystopii z Unreal Engine na laptopie. Osobna aplikacja ScreenGrab Sender przechwytywała widoczny obraz z ekranu i przesyłała klatki przez sieć lokalną do odbiornika PingPong AI. W rezultacie obraz jednej instalacji stawał się materiałem generatywnym następnej. Leap Motion, kamera i detekcja twarzy nie były źródłem obrazu w finalnej konfiguracji tej pracy.

```mermaid
flowchart LR
    A[Unreal Engine Dystopia - laptop] --> B[ScreenGrab Sender]
    B -->|LAN / Ethernet| C[PingPong AI Network Receiver]
    C --> D[Generator Utopia]
    C --> E[Generator Dystopia]
    D --> F[Wyjście Utopia]
    E --> G[Wyjście Dystopia]
    F -. Feedback .-> E
    G -. Feedback .-> D
```

Schemat pokazuje źródło potwierdzone przez autora oraz mechanizm dostępny w odzyskanej wersji LAN. Dokładne proporcje sprzężenia zwrotnego, tryb generowania i modele użyte na wystawie wymagają potwierdzenia.

## 3. Pakiety i wymagania

Odzyskane wydania produkcyjne opisano poniżej. Najnowszy patch nie dowodzi, że dokładnie ta wersja była użyta na wystawie.

| Element | Konfiguracja referencyjna odzyskanych pakietów |
|---|---|
| OS | Windows |
| Sender | Python 3.11, Pillow, mss; bez CUDA |
| Generator | ComfyUI, zgodny PyTorch/CUDA, modele image-to-image |
| GPU | GTX 1660 Ti (master), GTX Titan X (worker) w instrukcji v1.8.1; nie są to wymagania minimalne |
| Sieć | Zaufana lokalna sieć Ethernet |
| Wejście | Klatki ekranu Dystopii przez Network Input |
| Wyjścia | Utopia i Dystopia, okna pełnoekranowe; integracja TD zależnie od wydania |

## 4. Instrukcja referencyjna - ScreenGrab Sender

Poniższe parametry pochodzą z `README_LAN_PL.txt` odzyskanych pakietów, a nie z pomiaru konfiguracji wystawy.

1. Na PC generującym obraz wypakuj pakiet PingPong AI. Na nowym komputerze skorzystaj z `INSTALL_AND_START.bat`, a przy kolejnych uruchomieniach z `START.bat`. Pobierz zgodne modele według instrukcji i ich licencji.
2. W panelu NETWORK INPUT wybierz START RECEIVER. Domyślny port to TCP 8765. Odczytaj Key oraz adres IPv4 interfejsu Ethernet komputera AI (`ipconfig`).
3. Na laptopie z Unreal Engine wypakuj osobny ScreenGrab Sender. Uruchom `INSTALL_AND_START.bat`, później `START.bat`. Nie wymaga instalowania modeli AI ani CUDA.
4. Wpisz Receiver IP, Port i ten sam Key. Wybierz monitor oraz obszar Crop X/Y/W/H. `PREVIEW ONCE` pozwala sprawdzić kadr bez wysyłania. Aplikacja przechwytuje widoczny ekran, a nie zasłonięte okno działające w tle.
5. Ustaw parametry wysyłania. Domyślne wartości sendera v1: 640 × 400 px, 2 FPS, JPEG 85. Kliknij START SENDING. Na odbiorniku sprawdź stan LIVE.
6. Wybierz model, prompty i tryb wejścia, po czym START / RESUME. Wyświetl wyjścia obu światów na odpowiednich ekranach. FPS przesyłania klatek nie oznacza FPS generowania AI.

## 5. Tryby wejścia i sprzężenia zwrotnego

W odzyskanym wydaniu LAN dostępne są Network Seed (klatka sieciowa rozpoczyna pętlę), Live Blend (mieszanie aktualnej klatki z wynikiem poprzedniej generacji) i Periodic Reset (okresowe odświeżanie wejścia). Przy zaniku sendera odbiornik przechodzi w HOLD i zachowuje ostatnią klatkę. Ustawienia rzeczywiście użyte na wystawie nie zostały jeszcze odtworzone.

Wariant rozproszony pozwala uruchomić master przez `START.bat`, a worker przez `START_LAN_WORKER.bat`. Instrukcja v1.7 opisuje TCP 8776 jako domyślny port workera. Klucz połączenia workera jest odrębny od klucza ScreenGrab. Patch v1.8.2 zgodnie z własnym README można zastosować na v1.8 lub v1.8.1, na obu komputerach po zamknięciu aplikacji. Zachowaj runtime, ComfyUI, modele i output. Nie jest to zalecenie aktualizacji nieznanej wersji.

## 6. Diagnostyka i optymalizacja

- Brak LIVE: sprawdź faktyczny IPv4 Ethernet, port, Key, regułę zapory i stan odbiornika. Nie przekierowuj portów na routerze. HTTP bez szyfrowania przeznaczony jest tylko do zaufanej sieci lokalnej.
- Zły kadr: sprawdź monitor, crop i widoczność okna Unreal; przenieś sender poza przechwytywany obszar.
- Brak generacji: sprawdź backend, modele, zgodność CUDA i dostępność VRAM. Najpierw przetestuj jedną generację.
- Spadek płynności: oddziel pomiar generowania AI, przesyłania obrazu i prezentacji fullscreen. v1.8.2 zawiera poprawki wydajności wyjścia.

## 7. Licencje i prywatność

Przed wydaniem sprawdź prawa do modeli, kodu i zasobów. Usuń zapisane klucze, dane dostępowe i cache. Przechwytuj wyłącznie zamierzony obraz Unreal Engine; nie wysyłaj prywatnych okien i pulpitu. Wersje ZIP odzyskano, ale nie przeprowadzono ponownych testów na Windows. Projekt zrealizowany w ramach stypendium Ministra Kultury i Dziedzictwa Narodowego.
