[English](README.md) | **Polski** · [Kurs](../README.pl.md) · [Pliki szkoleniowe](../workshop-files/README.pl.md)

# 02 / PRESENCE - INSIDE THE WORLD

Jedna scena, kilka warstw kontroli: czas, logika, reakcja i dane z zewnątrz. Pozycja postaci staje się wejściem dla środowiska. Rozdział łączy oficjalną agendę z rozszerzonym zakresem prezentacji (media, Movie Render Queue, Motion Design, Niagara, OSC).

![Scena szkoleniowa](images/workshop-scene.jpg)

## Projekt szkoleniowy w działaniu

**[▶ Zobacz projekt w Play Mode](https://drive.google.com/file/d/1MTKlSBRj1RCXzAawKJAbyLgdjvB7_xJx/view?usp=drivesdk)**

Nagranie ekranu z przejścia po scenie wypracowanej podczas warsztatów Unreal Engine (118,8 MB, MP4). Według opisu autora pokazuje ruch postaci, systemy cząsteczkowe Niagara, podążanie za celem (Follow Target), Cloner i reakcje środowiska. Jest to materiał poglądowy do udostępnionego projektu szkoleniowego, nie zapis zajęć z uczestnikami.

Podczas oglądania zwróć uwagę na to, jak pozycja postaci wpływa na cząsteczki, ruch obiektów i lokalne zmiany środowiska. Następnie otwórz kopię projektu, odszukaj odpowiadające im aktory i Blueprinty, zmień pojedynczy parametr i porównaj efekt w Play Mode. Film jest punktem odniesienia, nie instrukcją krok po kroku.

**[Pobierz projekt UE (4,01 GB)](https://drive.google.com/file/d/19lFNerCxS80eH8KuBtW1Ev4fvM2DMsLv/view)** · [Instrukcja uruchomienia projektu](../workshop-files/README.pl.md)

## 1. Czas: Sequencer

![Sequencer](images/sequencer.jpg)

Level Sequence to asset w Content Browser. Tracks organizują kontrolowane właściwości, Keyframes zapisują wartości w czasie, Playback Range określa zakres odtwarzania i renderu. Dodaj aktora i Transform Track, ustaw dwie klatki Location/Rotation/Scale, następnie dodaj kamerę i Camera Cuts. Przetestuj odtwarzanie. Movie Render Queue (po włączeniu odpowiedniego pluginu) pozwala eksportować sekwencje z ustawioną mapą, zakresem, rozdzielczością i formatem. Starszy panel Render Movie Settings widoczny w prezentacji to inna ścieżka eksportu, nie identyczne UI MRQ.

## 2. Logika: Event, Flow, Data, Action

| Warstwa | Przykłady |
| --- | --- |
| Event | BeginPlay, Tick, Begin/End Overlap, Input, Custom Event |
| Flow | Branch, Sequence, pętla |
| Data | Float, Bool, Vector, Rotator, String, referencja do obiektu |
| Action | Play, Set, Spawn, Activate |

Białe przewody execution ustalają kolejność; kolorowe piny przenoszą typowane dane. Level Blueprint jest przypisany do mapy, Blueprint Class nadaje się do wielokrotnego wykorzystania.

![Uruchamianie sekwencji](images/level-blueprint.jpg)

**Ćwiczenie:** umieść Level Sequence Actor w scenie, pobierz jego Sequence Player i wywołaj Play po BeginPlay. Następnie steruj sekwencją po wejściu w Trigger Volume.

## 3. Media w przestrzeni

![Media Player i tekstura wideo](images/media.jpg)

`File Media Source → Media Player → Media Texture → Material → Mesh`

Utwórz źródło filmu i Media Player z Media Texture. Podłącz teksturę do materiału, przypisz go do płaszczyzny. Własne pliki wideo do pakowania przechowuj w `Content/Movies`. Uruchom Open Source i odtwarzanie z Blueprintu; sprawdź reakcję po wejściu do strefy. Używaj materiałów z prawami do wykorzystania.

## 4. Tracking: dystans, trigger i ruch

`Get Player Character → Get Actor Location` zwraca pozycję XYZ. `Get Velocity` pozwala uzyskać prędkość, a długość wektora daje jej wartość skalarną. Oblicz Distance do obiektu; zmapuj zakres dystansu na parametr 0-1 (Map Range Clamped). Box Collision/Trigger Volume z Begin/End Overlap daje zdarzenia wejścia/wyjścia. Połącz te dwa mechanizmy, aby uzyskać płynną reakcję w pobliżu i zdarzenie progowe w strefie.

## 5. Niagara: Target to Player

<table><tr><td><img src="images/niagara-blueprint.jpg" width="440" alt="Blueprint Niagara"></td><td><img src="images/niagara-output.jpg" width="440" alt="Efekt cząsteczek"></td></tr></table>

1. W systemie Niagara utwórz User Parameter typu Position `User.Target_Player`.
2. W Blueprint pobierz pozycję gracza i użyj Set Niagara Variable (Position) na właściwym komponencie Niagara.
3. W systemie powiąż parametr z modułem, który ma korzystać z pozycji jako celu lub centrum siły. Samo ustawienie zmiennej nie zmienia efektu bez tego powiązania.
4. Aktualizuj przy ruchu gracza, np. w Tick. Sprawdź zgodność przestrzeni lokalnej i świata.

## 6. Motion Design: Cloner + Effector

![Strefa wpływu Effectora](images/cloner-effector.jpg)

Cloner rozmieszcza instancje mesha, np. trawy; Mesh Layout może wykorzystać Sample Actor. Effector lokalnie zmienia ich transformacje, a Magnitude i falloff wpływają na siłę reakcji. Włącz plugin Motion Design, jeśli projekt go wymaga. Połącz Effector z Clonerem, ustaw Scale/Offset i przypnij go do postaci lub aktualizuj `Event Tick → Set Actor Location` z `Get Player Character → Get Actor Location`. Uzyskasz lokalny growth/reveal przesuwający się z avatarem.

## 7. Look At, Follow, Physics

![Obiekt reagujący na gracza](images/look-at-follow.jpg)

- Look At: Start = pozycja obiektu, Target = pozycja gracza, Find Look At Rotation → Set Actor Rotation. Ustal właściwą oś modelu.
- Follow: VInterp To (Current, Target, Delta Time, Interp Speed) → Set Actor Location. Unikaj skoków i ustaw docelowy offset.
- Physics: jeżeli Simulate Physics jest aktywne, nie narzucaj transformacji fizycznemu ciału co klatkę. Użyj siły, momentu lub constraint, albo wydziel obracany child mesh od fizycznego root.

## 8. OSC: dane z TouchDesignera

![OSC Server](images/osc-server.jpg)

![Routing wiadomości](images/osc-routing.jpg)

Włącz plugin OSC. Na BeginPlay utwórz OSC Server, ustaw Receive IP i port oraz Start Listening. Zachowaj referencję, podepnij zdarzenie odbioru wiadomości, sprawdź jej adres i odczytaj float. Przykłady z prezentacji: `/lvl/light1` → Set Intensity na komponencie światła; `/lvl/noise` → Set Niagara Variable (Float) z nazwą `User.Noise`. W systemie Niagara ten parametr musi sterować wybranym wejściem, np. siłą noise.

![OSC steruje parametrami Niagara](images/osc-niagara.jpg)

**Zadanie końcowe:** scena z animacją, materiałem wideo i cząsteczkami reagującymi na postać. Dodaj jeden parametr z zewnętrznego źródła. Zobacz [instrukcję bridge'a OSC](../workshop-files/README.pl.md#most-osc-touchdesigner--unreal) oraz moduł 03.

Źródła: prezentacja *INSIDE THE WORLD*, s. 2-11, program s. 3, wcześniejsze ustalenia techniczne z 21 i 25 października 2026 dotyczące `User.Noise` i śledzenia Effectora. Ćwiczenia są adaptacją szkoleniową, nie wykazem zweryfikowanych assetów w ZIP-ie.

**[ Następny moduł →](../03-generate-itself/README.pl.md)**
