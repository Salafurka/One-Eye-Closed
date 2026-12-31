# 03 / SYSTEM - GENERATE ITSELF

[English](README.md) | **Polski** · [Kurs](../README.pl.md) · [Program warsztatów (PDF)](../workshop-program/One_Eye_Closed_Program_Warsztatow.pdf) · [Pliki szkoleniowe](../workshop-files/README.pl.md)

**TouchDesigner / Generatywność / Creative Coding / OSC / AI / Gaussian Splatting**

Moduł 4-godzinny poświęcony tworzeniu systemów audiowizualnych działających w czasie rzeczywistym i komunikacji między środowiskami cyfrowymi. Rozdział rozwija podstawy techniczne warsztatów One Eye Closed; przykładowe sieci ilustrują zasady działania.

## 1. Czym jest generatywność?

Generatywność polega na tworzeniu systemu, który wytwarza obrazy, dźwięk, geometrię lub inne rezultaty według określonych reguł. Twórca projektuje nie każdą klatkę z osobna, lecz zależności, warunki i ograniczenia, według których rozwija się dzieło. Wynik może zmieniać się wraz z czasem, danymi z internetu, dźwiękiem, ruchem uczestnika lub poprzednim stanem układu.

Generatywność nie jest tym samym co sztuczna inteligencja. Funkcje matematyczne, automaty komórkowe, szum i sprzężenia zwrotne mogą tworzyć złożone formy bez modeli AI. System generatywny może być deterministyczny, losowy lub interaktywny.

| Pojęcie | Znaczenie |
| --- | --- |
| Proceduralność | Forma wynika z reguł i parametrów, nie ręcznej edycji każdego elementu. |
| Parametryczność | Zmiana wartości wpływa na zachowanie lub wygląd systemu. |
| Emergentność | Złożone wzory wyłaniają się z prostych lokalnych zależności. |
| Interaktywność | Sygnały z otoczenia lub od uczestnika wpływają na proces. |
| Real-time | Wynik aktualizuje się w trakcie działania systemu. |

Przykładem jest [World Pulse](../../projects/world-pulse/README.pl.md), gdzie dane i gesty sterują strukturami generatywnymi. [PingPong AI](../../projects/pingpong-ai/README.pl.md) wykorzystuje rekurencyjną reinterpretację obrazu przez modele AI.

## 2. Czym jest TouchDesigner?

TouchDesigner to środowisko programowania wizualnego rozwijane przez firmę Derivative, przeznaczone do tworzenia systemów multimedialnych w czasie rzeczywistym. Łączy grafikę dwuwymiarową i trójwymiarową, audio, przetwarzanie danych, interfejsy, kamery, sensory i komunikację sieciową. Jest wykorzystywane m.in. w instalacjach artystycznych, scenografii cyfrowej, mappingu, wizualizacjach muzycznych i systemach interaktywnych.

Programowanie odbywa się przede wszystkim za pomocą **nodów (operatorów)**. Każdy operator tworzy, przetwarza, analizuje lub przekazuje określony rodzaj danych. Połączenia pomiędzy nimi tworzą sieć zależności. Python i GLSL umożliwiają rozszerzanie sieci własnym kodem.

![Przykładowa sieć TouchDesigner](images/TouchDesigner_NODES_2.png)

### Podstawy pracy z siecią

- **OP (Operator)** - ogólna nazwa noda, nie osobna rodzina. Nazwa, np. Noise TOP, określa funkcję i rodzaj danych.
- **Network Editor** - przestrzeń budowania sieci. Klawisz Tab otwiera okno tworzenia operatorów.
- **Parameter** - ustawienie operatora, np. rozdzielczość, pozycja lub siła efektu.
- **Input / Output** - wejście i wyjście danych. Przewody zwykle łączą operatory zgodnych typów; między rodzinami stosuje się konwersję lub zależności parametrów.
- **Viewer** - podgląd danych: obrazu, przebiegu kanałów, geometrii lub tabeli.
- **Cook** - przeliczenie operatora. Sieć aktualizuje potrzebne zależności, m.in. gdy zmieniają się wejścia, parametry lub czas.
- **Timeline** - czas projektu, który można wykorzystać do animacji i synchronizacji.
- **Null** - stabilny punkt wyjściowy sieci, ułatwiający dalsze połączenia i odwołania.
- **Flags** - przełączniki stanu, np. podglądu, wyświetlania, renderowania oraz pomijania działania; zależą od rodziny operatora.

![Widok połączeń operatorów](images/TouchDesigner_NODES.png)

## 3. Rodziny operatorów: TOP, CHOP, SOP, POP, COMP, MAT, DAT

| Rodzina | Rodzaj danych | Typowe operatory |
| --- | --- | --- |
| TOP (Texture Operator) | Obrazy 2D, tekstury, wideo | Noise, Movie File In, Composite, Feedback, Displace |
| CHOP (Channel Operator) | Kanały liczbowe, audio, sygnały sterujące | Constant, LFO, Audio File In, Math, Filter, Select |
| SOP (Surface Operator) | Punkty, wierzchołki i geometria 3D | Grid, Sphere, Transform, Merge |
| POP (Point Operator) | Punkty, prymitywy i atrybuty przetwarzane na GPU | Point Generator, Noise, Grid |
| COMP (Component) | Komponenty sceny, interfejsy i zagnieżdżone sieci | Base, Container, Geometry, Camera, Light, Window |
| MAT (Material Operator) | Materiały i shadery | Phong, PBR, Constant, GLSL |
| DAT (Data Operator) | Tekst, tabele, skrypty i komunikaty | Table, Text, Select, Script, Execute |

### TOP - obraz i tekstury

TOP-y tworzą i przetwarzają obrazy oraz tekstury, zwykle z wykorzystaniem GPU. Noise TOP generuje płynne pola szumu, Movie File In TOP wczytuje obrazy i filmy, Composite TOP łączy warstwy, Level TOP zmienia jasność i kontrast, a Displace TOP wykorzystuje drugą teksturę jako mapę przesunięcia pikseli. Render TOP przekształca scenę 3D w obraz, który może przejść dalszą obróbkę przez TOP-y.

![Menu TOP](images/TOP.png)

### CHOP - sygnały, audio i animacja

CHOP przechowuje nazwane kanały z wartościami liczbowymi w czasie. Kanałem może być np. pozycja X dłoni, poziom głośności lub wartość sterująca światłem. LFO tworzy cykliczny przebieg, Math przelicza zakresy, Select wybiera kanały, Lag i Filter wygładzają zmiany, a Trigger i Logic pomagają budować zdarzenia. Audio Device In odbiera dźwięk z urządzenia audio, a Audio Spectrum pozwala analizować jego częstotliwości. CHOP-y mogą sterować parametrami innych rodzin, nie są jednak obrazami.

![Menu CHOP](images/CHOP.png)

### SOP - geometria 3D

SOP-y służą do budowania i modyfikowania geometrii, przede wszystkim za pomocą operacji CPU. Grid lub Sphere tworzą powierzchnię, Transform ją przesuwa, obraca i skaluje, a Merge łączy geometrię. Dane mają punkty, wierzchołki, prymitywy i atrybuty, np. pozycję lub normalne. Aby uzyskać oświetlony obraz geometrii, umieszcza się ją w odpowiednim Geometry COMP i renderuje scenę.

![Menu SOP](images/SOP.png)

### POP - przetwarzanie geometrii na GPU

POP-y stanowią nowszą rodzinę operatorów do tworzenia i modyfikowania zbiorów punktów, prymitywów i atrybutów na GPU. Można wykorzystać je do systemów cząsteczek, chmur punktów, wizualizacji danych i dynamicznej geometrii. Point Generator POP tworzy rozkład punktów, a Noise POP może przekształcać ich pozycje. POP nie oznacza wyłącznie cząsteczek i nie jest automatycznie tym samym co Gaussian Splatting. Dostępność POP-ów zależy od wersji programu.

![Menu POP](images/POP.png)

### COMP - komponenty i struktura projektu

COMP-y organizują sieci w wielokrotnie używane moduły, mogą zawierać inne operatory i mieć własne parametry. Base COMP służy do grupowania logiki, Container COMP do budowania interfejsów, Geometry COMP reprezentuje obiekt sceny 3D, Camera COMP punkt widzenia, Light COMP oświetlenie, a Window COMP pozwala prezentować wynik w osobnym oknie.

![Menu COMP](images/COMP.png)

### MAT - materiały i shadery

MAT-y określają sposób renderowania powierzchni. Phong MAT pozwala uzyskać klasyczne oświetlenie i połysk, PBR MAT korzysta z parametrów fizycznie inspirowanych (roughness i metallic), Constant MAT daje kolor niezależny od światła, a GLSL MAT pozwala pisać własne shadery. Tekstura z TOP może zostać użyta przez materiał, na przykład jako mapa koloru.

![Menu MAT](images/MAT.png)

### DAT - dane, tekst i Python

DAT-y przechowują i przetwarzają tekst, tabele, skrypty oraz dane sieciowe. Table DAT działa jak niewielka tabela wartości, Text DAT może zawierać kod Python, Execute DAT reaguje na zdarzenia, a OSC In DAT przedstawia odebrane komunikaty. DAT-y są pomocne przy integracji API, konfiguracji, logowaniu, logice sterującej i automatyzacji. Odwołanie Python op('table1') pobiera operator po nazwie lub ścieżce.

![Menu DAT](images/DAT.png)

## 4. Jak połączyć sygnały i parametry?

Typowy system ma trzy etapy: **wejście → przetwarzanie → wyjście**. Dane z myszy, mikrofonu, czujnika lub sieci nie muszą od razu tworzyć obrazu. Najpierw można wybrać kanał, zmienić jego zakres, wygładzić skoki i dopiero potem podłączyć go do parametru wizualizacji.

| Tryb parametru | Działanie |
| --- | --- |
| Constant | Ręcznie ustawiona wartość. |
| Expression | Wartość obliczana przez wyrażenie, np. Python. |
| Export | Sygnał CHOP bezpośrednio steruje parametrem. |
| Bind | Parametr powiązany z inną wartością; umożliwia współdzielone sterowanie, w tym zapis zwrotny tam, gdzie jest obsługiwany. |

Przykładowe wyrażenia w parametrach:

    absTime.seconds * 0.1
    op('null1')['low'].eval()

Pierwsze wyrażenie zmienia wartość wraz z czasem, drugie pobiera aktualną wartość kanału low. Przeciągnięcie kanału CHOP na parametr i wybranie Export CHOP to alternatywna metoda sterowania.

Konwersje, np. TOP to CHOP, CHOP to TOP, DAT to CHOP lub CHOP to DAT, umożliwiają zmianę reprezentacji danych. Przykładowo obraz może stać się źródłem wartości liczbowych, a kanały liczbowe teksturą.

## 5. Mechanizmy generatywne

| Mechanizm | Działanie |
| --- | --- |
| Noise | Zmienne pole wartości, przydatne do organicznego ruchu i deformacji. |
| Feedback | Wcześniejszy wynik systemu staje się częścią następnego kroku: pamięć obrazu, smugi, wzory. |
| Displacement | Zmienia położenie pikseli lub geometrii zgodnie z mapą wartości. |
| Compositing | Łączy obrazy z różnych źródeł poprzez mieszanie i maskowanie. |
| Instancing | Tworzy wiele wystąpień geometrii, sterowanych np. pozycją i kolorem. |
| Sonifikacja | Mapuje dane na parametry dźwięku; analiza audio umożliwia odwrotny kierunek sterowania obrazem. |

Przykładowe przepływy:

    Noise TOP → Level TOP → Null TOP
    Obraz + Noise TOP → Displace TOP → Null TOP
    Feedback TOP → Transform TOP → Level TOP → Composite TOP → Null TOP

W ostatniej sieci końcowy Null jest wskazany jako Target TOP w Feedback TOP, a świeże źródło jest drugim wejściem Composite. Jest to mechanizm pamięci obrazu, nie zwykłe cykliczne połączenie przewodem. Reset Feedback i stopniowe osłabianie poprzedniego obrazu pomagają kontrolować nagromadzenie danych.

### Renderowanie 3D

Geometrię SOP lub POP umieszcza się w Geometry COMP. Materiał MAT nadaje jej wygląd, Camera COMP określa perspektywę, a Light COMP zapewnia oświetlenie. Render TOP tworzy obraz sceny. Wynik można połączyć z efektami TOP i pokazać w Window COMP lub zapisać przez Movie File Out TOP.

## 6. OSC - komunikacja TouchDesigner ↔ Unreal Engine

**Open Sound Control (OSC)** to protokół komunikacji między aplikacjami i urządzeniami. W typowym zastosowaniu przesyła wartości sterujące, takie jak pozycja, natężenie światła, parametr animacji, zdarzenie lub ciąg tekstowy, a nie gotowy obraz czy strumień audio. TouchDesigner wykorzystuje OSC CHOP-y z transportem UDP oraz OSC DAT-y do obsługi komunikatów.

Wiadomość OSC składa się z adresu i argumentów o określonych typach danych. Adres OSC opisuje znaczenie sygnału, np. /audio/low; jego argument float może przyjąć wartość 0.75. Adres OSC to nie adres IP. IP wskazuje komputer docelowy, a numer portu wskazuje punkt odbioru.

| Element | Przykład |
| --- | --- |
| IP docelowy | 127.0.0.1 (ten sam komputer) lub adres LAN odbiornika |
| Port UDP | 10000 (przykładowy, zgodny z archiwalnym zrzutem) |
| Adres OSC | /audio/low (przykładowa ścieżka) |
| Dane | Float 0.75, Int 1, String "start" |

![Sieć analizy audio i OSC Out](images/Nodes_OSC_Out_2.png)

Zachowany screenshot pokazuje sieć Audio File In → Audio Analysis → Null → Select → OSC Out. Wybrany kanał low reprezentuje analizę niskich częstotliwości. Parametry nadawcy na zrzucie to localhost, port 10000 i Float (32 bit). Odbiornik Unreal może wykorzystać taką wartość do sterowania intensywnością światła, parametrem materiału, emisją cząsteczek Niagara lub inną właściwością sceny.

![Ustawienia OSC Out CHOP](images/Nodes_OSC_Out.png)

### TouchDesigner → Unreal Engine

1. W TouchDesignerze przygotuj kanał sterujący, np. Constant CHOP → Math CHOP → Null CHOP → OSC Out CHOP. OSC Out DAT pozwala też samodzielnie definiować adresy i argumenty.
2. Ustaw IP komputera z Unrealem i port odbioru. Na jednym komputerze użyj localhost.
3. W Unreal Engine aktywuj plugin OSC (Edit → Plugins), a w Blueprint utwórz serwer OSC nasłuchujący na wybranym porcie. Ustaw adres nasłuchu odpowiednio do lokalnego interfejsu sieciowego.
4. Podepnij zdarzenie odbioru wiadomości, sprawdź adres i odczytaj argument zgodnie z typem. Przekaż wartość do funkcji lub zmiennej sterującej sceną.
5. Najpierw sprawdź odbiór stałej wartości, następnie podłącz rzeczywisty sygnał audio, tracking lub dane.

### Unreal Engine → TouchDesigner

W Unreal Engine tworzysz klienta OSC i wysyłasz komunikaty na adres IP TouchDesignera. W TouchDesignerze OSC In CHOP odbiera kanały liczbowe, a OSC In DAT pozwala analizować przychodzące komunikaty i argumenty. Do sterowania obrazem można wykorzystać np. pozycję kamery lub zdarzenia z Unreal Engine.

    TD: analiza danych → OSC Out → UDP → UE: OSC Server → Blueprint
    UE: kamera / stan sceny → OSC Client → UDP → TD: OSC In → efekty

Przy komunikacji dwukierunkowej ustal osobne porty odbioru i unikaj niezamierzonego odsyłania wiadomości w pętli. Dla synchronizacji pozycji uzgodnij jednostki, osie i format rotacji (Unreal standardowo używa centymetrów). UDP nie gwarantuje dostarczenia ani kolejności pakietów, dlatego warto uwzględnić wygładzanie, utratę sygnału i stan domyślny.

**Gdy sygnał nie dociera:** sprawdź IP, port, regułę zapory dla aplikacji i UDP, aktywność serwera, dokładną ścieżkę OSC i typ argumentu. Na kilku komputerach sprawdź też połączenie LAN. Nie wyłączaj trwale zapory.

[Pełna instrukcja i pliki szkoleniowe](../workshop-files/README.pl.md) · [Synchronizacja dwóch projektów UE przez OSC](../../docs/technical-procedures/vr-osc-sync.pl.md)

## 7. AI i Gaussian Splatting jako materiał generatywny

Wygenerowany obraz może być wejściem do sieci TOP, a nie wyłącznie gotowym rezultatem. Można go przekształcać przez feedback, displacement i kompozycję, a kolejne obrazy podawać ze źródła AI. Integracja na żywo wymaga osobnego źródła generacji oraz uwzględnienia opóźnień i tempa aktualizacji.

Gaussian Splatting reprezentuje przestrzeń za pomocą przestrzennych prymitywów Gaussa i różni się od klasycznej siatki polygonowej. Marble / World Labs stanowi przykład narzędzia generującego reprezentacje przestrzeni z materiału obrazowego. Do pracy z taką przestrzenią w TouchDesignerze lub Unreal Engine potrzebny jest odpowiedni renderer/importer lub konwersja na mesh. Chmura zwykłych punktów POP nie zapewnia automatycznie takiego samego renderingu jak Gaussian Splatting.

## 8. Wydajność i organizacja projektu

- Ustal docelową rozdzielczość oraz FPS projektu; renderowanie na żywo zależy od możliwości GPU/CPU.
- Zbyt duże tekstury, kosztowne operatory oraz wielokrotne transfery danych CPU ↔ GPU mogą obniżyć płynność.
- Użyj Performance Monitor do diagnozy kosztownych etapów i ogranicz niepotrzebne przeliczenia.
- Nadaj operatorom czytelne nazwy, grupuj etapy w Base COMP i kończ je operatorami Null lub Out.
- Plik .toe zawiera projekt TouchDesigner; .tox to zapis komponentu. Zewnętrzne filmy, modele i zasoby mogą wymagać osobnego dostarczenia.
- OP Snippets oraz dokumentacja operatorów pozwalają zobaczyć przykładowe sieci i zachowanie parametrów.

## Dokumentacja i źródła

- [TouchDesigner - oficjalna dokumentacja](https://docs.derivative.ca/)
- [Rodziny operatorów](https://docs.derivative.ca/Operator_Family) · [POPs](https://docs.derivative.ca/Learning_About_POPs) · [Renderowanie](https://docs.derivative.ca/Rendering)
- [Feedback TOP](https://docs.derivative.ca/Feedback_TOP) · [OSC](https://docs.derivative.ca/OSC) · [OSC Out CHOP](https://docs.derivative.ca/OSC_Out_CHOP) · [OSC In CHOP](https://docs.derivative.ca/OSC_In_CHOP)
- [Unreal Engine - OSC Plugin Overview](https://dev.epicgames.com/documentation/unreal-engine/osc-plugin-overview-for-unreal-engine)
- Program warsztatów One Eye Closed oraz archiwalne grafiki operatorów i sieci TouchDesigner.
