# ONE EYE CLOSED | Synchronizacja VR i projekcji

[English](vr-osc-sync.md) · [Projekt VR](../../projects/one-eye-closed-vr/README.pl.md) · [Procedury](README.md)

**Paweł Sołoducha / Pablo Salafurka | 2026**  
Bezpłatny materiał edukacyjny, v0.4 · 15.12.2026

> Instrukcja referencyjna, opracowana na podstawie procesu produkcyjnego One Eye Closed. Komunikację Unreal–Unreal potwierdzono w trakcie prac 30 listopada 2026. Nie sprawdzono zawartości finalnych archiwów ani nie przeprowadzono ponownych testów w UE. Adresy OSC, port, częstotliwość i nazwy przykładowych aktorów poniżej tworzą nowy, spójny przykład szkoleniowy, nie są odczytane z oryginalnych Blueprintów.

## 1. Co budujemy i dlaczego?

Uczestnik ogląda Utopię przez gogle VR, podczas gdy publiczność obserwuje Dystopię na projekcji. Są to dwa osobno renderowane środowiska o odpowiadających sobie układach przestrzennych. Przesyłamy położenie i orientację kamery, a nie jej obraz. Rozdzielenie obrazu prywatnego i publicznego staje się częścią języka artystycznego instalacji.

```mermaid
flowchart LR
    H[Meta Quest 3] --> A[PC 1 / Utopia / UE5]
    A --> V[Obraz w goglach]
    A -->|OSC UDP: transform i stan gogli| B[PC 2 / Dystopia / UE5]
    B --> C[Kamera odbiorcza]
    C --> P[Projektor / ekran]
```

Możesz odtworzyć pełną instalację z archiwów albo wykonać samodzielny test na dwóch niewielkich scenach. Druga droga jest zalecana do nauki.

## 2. Pobieranie pełnych projektów

- Utopia: [OneEyeClosed_5_5_Utopia.zip](https://drive.google.com/file/d/1OpzTrafKkNS46reokULImDYMv8u-AjrG/view) – 7 487 792 106 bajtów (7,49 GB).
- Dystopia: [OneEyeClosed_5_5_Dystopia.zip](https://drive.google.com/file/d/1QeMHlUjbdz-B3-ndSAEi5QZNKmBHfmhd/view) – 8 396 042 320 bajtów (8,40 GB).
- [Folder Google Drive z oboma projektami](https://drive.google.com/drive/folders/1-YkbrJsKsH-Zq9v5rq20uiidBb73LbrS?usp=sharing)

Pobierz pliki na lokalny SSD, nie uruchamiaj UE bezpośrednio z archiwum ani folderu synchronizowanego. Zarezerwuj miejsce na oba ZIP-y, pełne rozpakowane projekty oraz cache i dane pochodne UE. 150–250 GB wolnej przestrzeni to orientacyjny zapas na dwa projekty; rzeczywisty rozmiar po rozpakowaniu pozostaje nieznany. Rozpakuj osobno, np. `D:\OEC\Utopia` i `D:\OEC\Dystopia`. Upewnij się, że pliki `.uproject` są obecne. Jeżeli ich nie ma, paczka może zawierać tylko build; nie da się go edytować jak projektu źródłowego.

Nazwa archiwum Utopii sugeruje UE 5.5. Otwórz `.uproject` w edytorze tekstu i odczytaj `EngineAssociation` oraz `Plugins`. Zainstaluj odpowiadającą wersję silnika i pluginów; nie konwertuj od razu do nowszej wersji. Brakujący plugin pozyskaj z legalnego źródła. Nie wyłączaj go w ciemno: może odpowiadać za renderowanie lub logikę sceny.

Pracuj na kopii projektu. Przed uruchomieniem sprawdź Blueprinty, ustawienia mapy, pliki konfiguracyjne i źródła mediów. Przed publicznym pobraniem autor musi zweryfikować prawo redystrybucji obu archiwów oraz uprawnienia Drive.

## 3. Sprzęt i przygotowanie

| Element | Zalecenie |
| --- | --- |
| PC 1 | Windows, GPU zdolne do PC-VR, Quest 3 przez Link; w produkcji rozważano RTX 4070 Ti |
| PC 2 | Windows, GPU zdolne do renderowania sceny Dystopii, projektor lub monitor |
| Sieć | Ethernet, najlepiej switch i prywatna sieć lokalna |
| UE | Ta sama zgodna wersja w obu projektach; plugin OSC włączony po obu stronach |
| VR | Działający runtime OpenXR/Meta Quest Link i poprawna konfiguracja tracking origin |

To konfiguracja referencyjna, nie zweryfikowane minima sprzętowe. Do testu bez VR wystarczy kamera lub aktor sterowany klawiaturą.

### Przykładowa konfiguracja sieci

| Ustawienie | PC 1 (Utopia) | PC 2 (Dystopia) |
| --- | --- | --- |
| IPv4 | 192.168.50.10 | 192.168.50.20 |
| Maska | 255.255.255.0 | 255.255.255.0 |
| Port odbiorczy | Niepotrzebny w komunikacji jednokierunkowej | UDP 9000 |

Wybierz wolną podsieć; jeśli komputery mają już działającą sieć, użyj ich istniejących adresów zamiast zmieniać ustawienia. W osobnej sieci Ethernet bez routera brama i DNS mogą pozostać puste. Nie zmieniaj ustawień interfejsu udostępniającego internet bez potrzeby. Poleceniem `ipconfig` sprawdź IPv4 właściwej karty. Z PC 1 wykonaj `ping 192.168.50.20`; brak odpowiedzi może oznaczać również blokadę ICMP, nie dowodzi braku UDP.

Na PC 2 dopuść przychodzący UDP 9000 w zaporze tylko dla sieci prywatnej i adresu PC 1. Możesz użyć interfejsu Windows Defender Firewall albo PowerShell jako administrator (przykładowe IP):

```powershell
New-NetFirewallRule -DisplayName 'OEC OSC UDP 9000' -Direction Inbound -Protocol UDP -LocalPort 9000 -RemoteAddress 192.168.50.10 -Profile Private -Action Allow
```

Nie wyłączaj zapory i nie przekierowuj portu na internet. OSC/UDP w tym przykładzie nie zapewnia uwierzytelnienia.

## 4. Protokół szkoleniowy

| Adres OSC | Argumenty (kolejność od indeksu 0) | Znaczenie |
| --- | --- | --- |
| `/oec/camera` | 6 × float: X, Y, Z, Roll, Pitch, Yaw | Pozycja w cm, rotacja w stopniach, world space UE |
| `/oec/presence` | 1 × int32: 1 = założone, 0 = zdjęte/nieznane | Czy wyświetlać projekcję |

Port: `9000`. Tempo początkowe: 30 Hz dla kamery; stan gogli co 0,25 s jako heartbeat. Przy utracie heartbeat przez 1 s projekcja przechodzi w czerń. To parametry projektowe przykładu, nie pomiar oryginału. Nie mieszaj ich z inną kolejnością osi lub istniejącą polaryzacją black screen w finalnym projekcie.

## 5. Sender — Utopia

1. `Edit > Plugins`: włącz OSC i uruchom ponownie edytor. Użyj VR Template lub własnego VR Pawn. Sprawdź, czy `VR Preview` działa przed konfiguracją sieci.
2. W Level Blueprint lub osobnym aktorze `BP_OSC_Sender`, `Event BeginPlay` → `Create OSC Client`. Ustaw IP odbiornika i port. Zachowaj Return Value jako zmienną `OSCClient` (referencję obiektu). Jeśli nie widzisz `Send OSC Message`, przeciągnij przewód z tej zmiennej i wyszukaj funkcję kontekstowo.
3. `Set Timer by Event` (Looping, Time `0.0333`) → zdarzenie `SendCamera`. Pobierz rzeczywistą kamerę VR, np. komponent Camera posiadanego VR Pawn, a następnie `Get World Location` i `Get World Rotation`. Nie wysyłaj transformacji samego Pawn, jeśli głowa porusza się w jego lokalnej przestrzeni. Dla kamery zarządzanej przez PlayerCameraManager można użyć jej pozycji/rotacji, po sprawdzeniu zgodności z ruchem HMD.
4. `Break Vector` oraz `Break Rotator`. Utwórz nową strukturę `OSC Message` na każde wysłanie, ustaw adres przez `Convert String to OSC Address` i `Set OSC Message Address`. Dodaj sześć argumentów przez `Add Float` dokładnie w kolejności z tabeli. UE5 może przechowywać składowe jako double: skonwertuj je do float zgodnie z wejściem node'a. `Send OSC Message` na zapisanym kliencie. Nie kumuluj argumentów w kolejnych tickach.
5. Do diagnostyki wypisz wartości z `Print String`, ograniczając częstotliwość wydruku. Po testach wyłącz wypisywanie co klatkę.

```mermaid
flowchart TD
    A[BeginPlay] --> B[Create OSC Client / zapisz referencję]
    B --> T[Timer 30 Hz]
    T --> C[VR Camera / World Location + Rotation]
    C --> D[Nowa OSC Message / adres oec/camera]
    D --> E[Add Float x6 / X Y Z Roll Pitch Yaw]
    E --> F[Send OSC Message / OSCClient]
```

## 6. Receiver — Dystopia

1. Dodaj do poziomu `Camera Actor` (lub własny `BP_RemoteCamera`). W `BeginPlay` ustaw go jako aktywną kamerę: `Get Player Controller` → `Set View Target with Blend` (Blend Time 0). Wyłącz automatyczną zmianę kamery przez GameMode/Pawn, jeśli przejmuje sterowanie.
2. `Create OSC Server`: adres nasłuchu `0.0.0.0` (lub lokalny IPv4 PC 2), port 9000, Start Listening włączone. Zachowaj referencję `OSCServer`. Podepnij `Bind Event to On OSC Message Received`. Jeśli serwer nie wystartował automatycznie, użyj `Listen` zgodnie z wersją pluginu.
3. W obsłudze zdarzenia odczytaj adres (`Get OSC Message Address` + konwersja do stringu, lub użyj bindowania wzorca adresu). Rozdziel wiadomości `/oec/camera` i `/oec/presence`. Odrzuć nieoczekiwane adresy i dane o złej liczbie lub typie argumentów.
4. Dla kamery: odczytaj argumenty 0–5 `Get Float` z wiadomości (lub odpowiedniego node'a odczytu floatów w danej wersji UE). `Make Vector`: X, Y, Z. `Make Rotator`: **Roll = 3, Pitch = 4, Yaw = 5**; dopasuj nazwane piny, a nie ich pozycję na ekranie. Po poprawnej walidacji wykonaj `Set Actor Location and Rotation` na kamerze odbiorczej, Sweep wyłączony.
5. Na początku nie dodawaj interpolacji. Sprawdź reakcję na ruch w każdym kierunku i obrót. Dopiero potem opcjonalnie wygładzaj pozycję `VInterp To` i rotację `RInterp To` w Tick odbiornika, używając Delta Seconds i docelowych wartości z ostatniej poprawnej wiadomości. Wygładzanie zwiększa opóźnienie.

```mermaid
flowchart TD
    A[BeginPlay] --> B[Set View Target / Remote Camera]
    B --> S[Create OSC Server / bind event]
    S --> M[On OSC Message Received]
    M --> V{Adres i poprawne dane?}
    V -->|camera| L[Get Float 0–5 / Make Vector + Rotator]
    L --> C[Set Actor Location and Rotation]
    V -->|presence| P[Get Int32 / aktualizacja stanu]
```

Nazwy node'ów mogą się nieznacznie różnić między wersjami. Korzystaj z kontekstowego wyszukiwania po wyjściach struktur i referencjach OSC. Białe przewody sterują wykonaniem, kolorowe przekazują dane. Samo połączenie danych nie uruchamia node'a z pinem wykonania.

## 7. Dopasowanie obu światów

Bezpośrednie kopiowanie pozycji działa, kiedy obie sceny używają tych samych współrzędnych, skali i orientacji. W przeciwnym razie zdefiniuj w obu scenach aktor `SharedOrigin`. Przelicz pozycję kamery do układu źródłowego `Inverse Transform Location`, a na odbiorniku z powrotem do świata `Transform Location` z originem docelowym. Analogicznie przelicz orientację względem rotacji obu originów (`Inverse Transform Rotation`, `Transform Rotation`). Używaj jednostkowej skali originów w tym przykładzie. Jeśli zmieniasz konwencję protokołu z world space na relative space, zmień ją na obu komputerach.

Test: ustaw znaczniki w trzech odpowiadających sobie miejscach, np. wejście, centrum sceny i charakterystyczny obiekt. Sprawdź wysokość kamery, kierunek osi, skalę i yaw po recenteringu VR. Pozycja 100 cm w jednej scenie ma odpowiadać 100 cm w drugiej. Kamera monoskopiczna projekcji jest przybliżeniem punktu widzenia głowy; nie odtwarza pary kamer stereo ani dokładnego pola widzenia gogli.

## 8. Black screen po zdjęciu gogli

W `BeginPlay` odbiornik powinien zacząć od czarnego ekranu. Na PC 1 co 0,25 s odczytaj stan headsetu przez `Get HMD Worn State` (jeżeli wspierany przez runtime) lub dostępne zdarzenia Meta XR. Sprawdź, czy sprzęt zgłasza `Worn`, `Not Worn`, `Unknown`. `Unknown` traktuj domyślnie jako brak aktywnej sesji; jeśli runtime nie obsługuje czujnika, przygotuj ręczny przełącznik operatora. `Is Head Mounted Display Enabled` nie oznacza, że gogle są na głowie. Przekonwertuj stan do int32 (Worn = 1, reszta = 0), ustaw adres `/oec/presence`, dodaj `Add Int32`, wyślij.

Na PC 2 przy poprawnej wiadomości zapisz `LastPresenceTime` (czas gry lub monotoniczny czas rzeczywisty) i `IsWorn`. Cyklicznie sprawdzaj, czy heartbeat nie jest starszy niż 1 s. Wyświetlaj obraz tylko gdy `IsWorn` i heartbeat jest aktualny; opcjonalnie wymagaj też świeżej wiadomości kamery. Najprościej: pełnoekranowy czarny `User Widget` dodany do viewportu na PC 2, widoczny domyślnie. Zmieniaj widoczność widgetu, nie wyłączaj całego procesu ani projektora. Daj operatorowi ręczne wymuszenie czerni.

Przetestuj zdjęcie i ponowne założenie gogli, odłączenie Ethernetu oraz zamknięcie nadawcy. Jeśli UE lub runtime wstrzymuje działanie po zdjęciu gogli, heartbeat ma zniknąć, a odbiornik wygasić obraz. Nie zakładaj, że wiadomość `0` zawsze dotrze po zdjęciu gogli.

## 9. Uruchomienie instalacji

1. Na PC 2 uruchom Dystopię w Standalone lub sprawdzonym buildzie Windows i ustaw ekran/projektor. Na PC 1 uruchom Quest Link, Utopię w VR Preview lub buildzie PC-VR.
2. Przed wejściem uczestnika przetestuj, czy odbiornik otrzymuje dane, reaguje na każdą oś, wygasza obraz i przywraca go po założeniu gogli.
3. Sprawdź płynność i stabilność przez dłuższą sesję. Użyj `stat unit`, `stat gpu` i narzędzi profilowania UE; w VR kontroluj czas klatki względem wybranego odświeżania. Nie zakładaj, że ustawienia Forward Shading, Instanced Stereo, Lumen lub Gaussian Splatting są uniwersalnie zgodne. Testuj pojedyncze zmiany na kopii projektu.
4. Zapewnij uczestnikowi bezpieczną przestrzeń, opiekę operatora i możliwość natychmiastowego przerwania doświadczenia.

## 10. Diagnostyka krok po kroku

| Objaw | Co sprawdzić |
| --- | --- |
| Brak pakietów | IPv4 odbiornika, port UDP, właściwa karta, zapora, klient uruchomiony po BeginPlay |
| Pakiety dochodzą, UE nie reaguje | OSC Server faktycznie nasłuchuje, bind event, adres, typ i liczba argumentów, brak konfliktu portu |
| Wartości się zmieniają, obraz stoi | Aktywny View Target, referencja RemoteCamera, białe przewody wykonania |
| Kamera ma offset lub zły obrót | World vs local, origin, kolejność Roll/Pitch/Yaw, jednostki |
| Projekcja migocze lub nie wraca | Polaryzacja stanu, wsparcie czujnika, heartbeat, timeout, widget |
| Opóźnienie | FPS obu PC, koszt renderingu, kolejka danych, zbyt duże wygładzanie; Ethernet zamiast zatłoczonego Wi-Fi |

### Niezależny test UDP w PowerShell

Zamknij odbiornik UE na PC 2, aby zwolnić port. W repo znajdziesz [skrypt nasłuchu](../../projects/one-eye-closed-vr/examples/Listen-OscUdp.ps1). W PowerShell przejdź do folderu skryptu i uruchom `powershell -NoProfile -File .\Listen-OscUdp.ps1 -Port 9000`. Jeżeli polityka uruchamiania skryptów blokuje plik, najpierw przeczytaj go i uruchom jego treść ręcznie w konsoli. Skrypt pokazuje pakiety UDP, nie dekoduje wartości OSC. Włącz nadawcę UE, porusz głową; powinny pojawić się adresy nadawcy, rozmiary i bajty pakietów. Zamknij nasłuch przed uruchomieniem odbiornika UE.

## 11. Ćwiczenie samodzielne (bez pełnych archiwów)

Utwórz dwa małe projekty UE. W pierwszym umieść kamerę sterowaną klawiaturą, w drugim kamerę zdalną. Zbuduj po dwa odpowiadające sobie proste obiekty w różnych materiałach. Na jednym komputerze użyj `127.0.0.1` i portu 9000; potem przenieś odbiornik na drugi PC. Ręcznym przełącznikiem symuluj stan gogli. Ćwiczenie zaliczone, gdy kamera podąża zgodnie we wszystkich osiach, a po zatrzymaniu heartbeat obraz staje się czarny. Dopiero wtedy podłącz prawdziwy VR. Nie wymaga pobierania 50+ GB.

## 12. Do uzupełnienia z finalnych projektów

- Dokładna wersja UE, lista pluginów i mapa startowa w obu projektach.
- Rzeczywiste adresy OSC, porty, typy argumentów, częstotliwość i Blueprinty wystawiennicze.
- Screenshoty nadawcy, odbiornika i układu black screen; pomiary FPS i opóźnienia.
- Prawa do assetów i możliwość pobierania obu archiwów bez logowania jako właściciel.

## Źródła i dalsza nauka

- [Epic Games: OSC Plugin Overview (wybierz UE 5.5)](https://dev.epicgames.com/documentation/en-us/unreal-engine/osc-plugin-overview-for-unreal-engine?application_version=5.5) – nazwy funkcji i sposób tworzenia klienta oraz serwera.
- Proces produkcyjny One Eye Closed, rozmowy z 30.11 i 4.12.2026; schemat referencyjny jest nowym materiałem szkoleniowym.

Projekt zrealizowany w ramach stypendium Ministra Kultury i Dziedzictwa Narodowego.
