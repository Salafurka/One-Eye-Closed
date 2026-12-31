[English](README.md) | **Polski** · [Kurs](../README.pl.md) · [Pliki szkoleniowe](../workshop-files/README.pl.md)

# 01 / SPACE - BUILD THE WORLD

Unreal Engine jako środowisko do budowania sztuki czasu rzeczywistego. Celem nie jest skończenie gry, lecz poznanie pełnego workflow od pustej mapy do działającej sceny. Avatar pozwala sprawdzić skalę, kompozycję, ruch i kolizję.

## Projekt szkoleniowy w działaniu

**[▶ Zobacz projekt w Play Mode](https://drive.google.com/file/d/1MTKlSBRj1RCXzAawKJAbyLgdjvB7_xJx/view?usp=drivesdk)**

Obejrzyj scenę przed rozpoczęciem ćwiczeń. Zwróć uwagę na skalę przestrzeni, sposób poruszania się avatara i kompozycję widoku w Play Mode. Rozwinięcie interakcji znajdziesz w [module 02](../02-inside-the-world/README.pl.md).

## 1. Silnik i organizacja projektu

Unreal łączy edytor, rendering, fizykę i logikę interakcji. Stosuje się go w filmie, wirtualnej produkcji, architekturze, XR i instalacjach. Blueprint umożliwia budowanie logiki węzłowej bez pisania tradycyjnego kodu. Nanite i Lumen to przykłady systemów renderingu UE5; ich wykorzystanie zależy od platformy i wydajności.

| Panel | Funkcja |
| --- | --- |
| Viewport | Praca w przestrzeni sceny |
| World Outliner | Lista i hierarchia aktorów |
| Details | Parametry zaznaczonego aktora |
| Content Browser | Zasoby projektu, np. modele, materiały i mapy |

## 2. Scena, obiekty i transformacje

![Scena i zasoby](images/scene-assets.jpg)

Zacznij od podłoża, prymitywów (cube, sphere, plane) i kilku assetów. Wstaw obiekty z Content Browser albo importuj własne FBX/glTF. Fab jest dodatkowym źródłem zasobów, ale warunki licencji mają znaczenie przy publikowaniu projektu. W/E/R przełączają przesunięcie, obrót i skalę. Porównaj World i Local, sprawdź pivot, snapping, duplikowanie i hierarchię. Zadbaj o skalę: 1 jednostka UE odpowiada domyślnie 1 cm.

**Ćwiczenie:** zbuduj małą przestrzeń z obiektem centralnym i przejściem. Zmieniaj punkt widzenia i skalę przed dodaniem dużej liczby detali.

## 3. Texture → Material → Material Instance

![Przykłady materiałów](images/materials.jpg)

Tekstura jest mapą danych (np. Base Color, Normal, Roughness); Material definiuje sposób cieniowania powierzchni. Material Instance pozwala zmieniać wystawione parametry materiału nadrzędnego bez modyfikacji całej sieci shaderowej.

Utwórz materiał, podłącz Base Color, Roughness i Metallic. Zamień wybrane wartości na parametry. Przygotuj dwie instancje tego samego materiału: jedną matową, drugą błyszczącą. Opcjonalnie dodaj Emissive, aby uzyskać element świecący wizualnie (nie zakładaj automatycznie, że oświetli całą scenę).

## 4. Światło i atmosfera

Directional Light, Sky Atmosphere, fog i Post Process tworzą charakter przestrzeni bez konieczności zmiany geometrii. Zrób dwa warianty tej samej sceny, zmieniając kolor, intensywność, mgłę i ekspozycję. Uważaj na automatyczną ekspozycję przy porównaniach. To odniesienie do Utopii i Dystopii w One Eye Closed.

<table><tr><td><img src="images/utopia.jpg" width="440" alt="Utopia"></td><td><img src="images/dystopia.jpg" width="440" alt="Dystopia"></td></tr></table>

## 5. Open World + Third Person

![Third Person jako narzędzie testowe](images/third-person.jpg)

Open World daje przestrzeń, krajobraz i atmosferę; World Partition pomaga zarządzać większymi światami. Third Person dostarcza Character, kamerę, input oraz GameMode / Default Pawn. Ustaw Player Start, uruchom Play, sprawdź poruszanie i proporcje. Nie trzeba tworzyć rozgrywki, żeby wykorzystać avatara do testowania instalacji.

## 6. Collision i Simulate Physics

![Kolizja i test avatara](images/collision.jpg)

Kolizja ustala, czy obiekty blokują się, przenikają lub generują zdarzenia overlap. Simulate Physics oddaje ruch ciała silnikowi fizycznemu. Ustaw kilka kul nad podłożem, włącz fizykę dla nich, a podłoże pozostaw nieruchome. Uruchom Play i sprawdź reakcję. Jeśli postać przenika przez podłogę, najpierw sprawdź collision mesh i collision presets.

## 7. Od sceny do doświadczenia

Workflow pokazany w prezentacji: level i assety → materiały i światło → Blueprinty → Timeline/Spline/Sequencer → VR Pawn i tracking → Niagara/media/Gaussian Splatting → optymalizacja. Wstęp do animacji i cząsteczek rozwijamy w module 02.

![Pierwszy Event BeginPlay](images/begin-play.jpg)

**Zadanie końcowe:** przygotuj dwie odmienne atmosfery w jednej scenie, poruszaj się po niej avatarem i przetestuj fizykę. Zapisz mapę i instancje materiałów. Rezultat ma działać w Play, nie musi być ukończonym dziełem.

Źródło: prezentacja *BUILD THE WORLD*, s. 2-13, oraz program warsztatów, s. 2. Ilustracje wybrano z prezentacji; ćwiczenia rozwijają jej treści.

**[ Następny moduł →](../02-inside-the-world/README.pl.md)**
