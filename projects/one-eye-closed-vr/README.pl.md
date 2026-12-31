# One Eye Closed | VR

**Paweł Sołoducha (Pablo Salafurka), 2026**  
Instalacja VR i projekcja | Unreal Engine 5 / Meta Quest 3 / OSC

[English](README.md) · [Powrót do katalogu projektu](../../README.pl.md)

> Status: praca prezentowana na wystawie One Eye Closed. Dokumentacja v0.4, 15.12.2026. Instrukcja odtwarza znane rozwiązanie produkcyjne; numery wersji, adresy komunikatów i finalne pliki wymagają porównania z wydaniem wystawienniczym.

![Ekran startowy aplikacji](images/cover-start-screen.jpg)

## Art Note / Kontekst artystyczny

Centralna instalacja wystawy opiera się na jednoczesnym istnieniu dwóch przeciwstawnych rzeczywistości. Uczestnik zanurzony w świecie Utopii doświadcza wyidealizowanej wizji przyszłości, podczas gdy publiczność obserwuje jego ruchy i perspektywę w świecie Dystopii. Obie rzeczywistości pozostają ze sobą przestrzennie zsynchronizowane, jednak żadna ze stron nie posiada pełnego obrazu sytuacji.

Tytułowe zamknięte oko stanowi metaforę ograniczonej i selektywnej percepcji. Instalacja podejmuje problem rozbieżności pomiędzy indywidualnym doświadczeniem a jego publiczną reprezentacją, prywatnością a inwigilacją oraz poczuciem autonomii a technologicznymi mechanizmami kontroli. Stawia pytanie o to, w jakim stopniu rzeczywistość, którą postrzegamy, jest wynikiem naszych własnych wyborów, a w jakim narzuconych nam filtrów.

## Tech Note / Kontekst techniczny

Instalacja składa się z dwóch niezależnych, odpowiednio dopasowanych środowisk 3D stworzonych w Unreal Engine. Pierwsze środowisko renderuje Utopię dla uczestnika korzystającego z gogli Meta Quest 3, a drugie generuje obraz Dystopii przeznaczony do publicznej projekcji. Dane pozycji i orientacji uczestnika są przesyłane pomiędzy systemami przez protokół OSC w sieci lokalnej, dzięki czemu wirtualne kamery zachowują wspólną perspektywę, mimo że renderują wizualnie odmienne światy. Rozdzielenie renderowania pozwala niezależnie projektować architekturę, oświetlenie, efekty i warstwę medialną obu środowisk.

## Wersja publiczna a wystawowa

Wersja publiczna instalacji jest adaptacją wersji wystawowej. Według autora wybrane elementy wizualne zastąpiono lub usunięto, a zbędne zasoby usunięto, aby zmniejszyć rozmiar archiwów i respektować warunki redystrybucji. Koncepcja artystyczna oraz mechanizmy działania i interakcji pozostają zachowane.

Publiczne wydania One Eye Closed | VR oraz World News udostępniają mechanizmy generowania, odtwarzania i interakcji z obrazem, bez biblioteki nagrań informacyjnych wykorzystywanej na wystawie jako środek wyrazu artystycznego. Użytkownicy mogą podłączyć własne materiały, do których posiadają odpowiednie uprawnienia.

## Pobieranie i nauka

| Projekt | Archiwum | Stan |
| --- | --- | --- |
| Utopia | [OneEyeClosed_5_5_Utopia.zip](https://drive.google.com/file/d/1OpzTrafKkNS46reokULImDYMv8u-AjrG/view) (7,49 GB) | Nowe archiwum (31.12.2026) |
| Dystopia | [OneEyeClosed_5_5_Dystopia.zip](https://drive.google.com/file/d/1QeMHlUjbdz-B3-ndSAEi5QZNKmBHfmhd/view) (8,40 GB) | Nowe archiwum (31.12.2026) |

**[Pełna instrukcja szkoleniowa UE5 / OSC](../../docs/technical-procedures/vr-osc-sync.pl.md)** · [English tutorial](../../docs/technical-procedures/vr-osc-sync.md)

Metadane nowych archiwów sprawdzono 31.12.2026 w połączonym koncie Drive; nie testowano anonimowego dostępu. Nazwy obu archiwów sugerują UE 5.5; dokładną wersję odczytaj z pliku `.uproject`. Archiwa nie zostały przeanalizowane. Tutorial zawiera niezależny przykład protokołu, a nie zrzut oryginalnego kodu.

## 1. Idea

One Eye Closed zestawia dwa przestrzennie odpowiadające sobie, lecz znaczeniowo przeciwstawne środowiska stworzone w Unreal Engine. Uczestnik w goglach VR doświadcza Utopii, podczas gdy publiczność ogląda Dystopię na projekcji z tego samego, zsynchronizowanego punktu widzenia. Oba obrazy wynikają z ruchu uczestnika, jednak żaden obserwator nie ma jednoczesnego dostępu do obu perspektyw. Rozdzielenie to nie jest jedynie rozwiązaniem technicznym, lecz centralnym mechanizmem artystycznym instalacji.

Tytuł odnosi się do selektywności percepcji: pozornie pełne doświadczenie może być kształtowane przez to, co pozostaje poza polem widzenia obserwatora. Instalacja stawia pytania o to, kto narzuca nam filtry postrzegania, jakie są koszty społecznej wymiany prywatnych informacji i jak AI oraz technologie wpływają na rozumienie utopii i dystopii. Kontrast światów nie jest tylko prognozą dwóch możliwych przyszłości, lecz sposobem na unaocznienie zapośredniczonego charakteru współczesnej rzeczywistości.

## Utopia

Utopia stanowi prywatny wymiar instalacji. Zaprojektowana jako wizja harmonii i naturalnych odniesień, łączy świetliste, opalizujące powierzchnie, płynne formy architektoniczne i bogato nawarstwione struktury organiczne. Jej język wizualny tworzy wyidealizowany obraz rzeczywistości, dostępny podczas doświadczenia wyłącznie uczestnikowi w goglach VR. Pozorna harmonia jest zarazem filtrem: doświadczenie uczestnika pozostaje niepełne, ponieważ jego przeciwstawna publiczna reprezentacja jest przed nim ukryta.

<table>
  <tr>
    <td width="50%"><img src="images/utopia/utopia-01.webp" width="440" alt="Utopia - widok 01"></td>
    <td width="50%"><img src="images/utopia/utopia-02.webp" width="440" alt="Utopia - widok 02"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/utopia/utopia-03.webp" width="440" alt="Utopia - widok 03"></td>
    <td width="50%"><img src="images/utopia/utopia-04.webp" width="440" alt="Utopia - widok 04"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/utopia/utopia-05.webp" width="440" alt="Utopia - widok 05"></td>
    <td width="50%"><img src="images/utopia/utopia-06.webp" width="440" alt="Utopia - widok 06"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/utopia/utopia-07.webp" width="440" alt="Utopia - widok 07"></td>
    <td width="50%"><img src="images/utopia/utopia-08.webp" width="440" alt="Utopia - widok 08"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/utopia/utopia-09.webp" width="440" alt="Utopia - widok 09"></td>
    <td width="50%"><img src="images/utopia/utopia-10.webp" width="440" alt="Utopia - widok 10"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/utopia/utopia-11.webp" width="440" alt="Utopia - widok 11"></td>
    <td width="50%"><img src="images/utopia/utopia-12.webp" width="440" alt="Utopia - widok 12"></td>
  </tr>
</table>

## Dystopia

Dystopia jest publicznym odpowiednikiem Utopii. Industrialna architektura, gęste pionowe struktury oraz wszechobecne ekrany informacyjne przywołują mechanizmy nadzoru, dehumanizacji i przeciążenia informacyjnego. Wielość konkurujących ze sobą przekazów medialnych przekształca przestrzeń w metaforę kontroli nad percepcją. Publiczność obserwuje ruch uczestnika przełożony na tę przeciwstawną rzeczywistość dzięki zsynchronizowanemu punktowi widzenia kamery, nie mając dostępu do prywatnego obrazu w goglach. Dystopia ujawnia tym samym napięcie między indywidualnym doświadczeniem a jego publiczną reprezentacją.

*Kadry dokumentują wersję wystawową. Obszary ekranów informacyjnych miejscowo rozmyto na potrzeby publikacji dokumentacji.*

<table>
  <tr>
    <td width="50%"><img src="images/dystopia/dystopia-01.webp" width="440" alt="Dystopia - widok 01"></td>
    <td width="50%"><img src="images/dystopia/dystopia-02.webp" width="440" alt="Dystopia - widok 02"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/dystopia/dystopia-03.webp" width="440" alt="Dystopia - widok 03"></td>
    <td width="50%"><img src="images/dystopia/dystopia-04.webp" width="440" alt="Dystopia - widok 04"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/dystopia/dystopia-05.webp" width="440" alt="Dystopia - widok 05"></td>
    <td width="50%"><img src="images/dystopia/dystopia-06.webp" width="440" alt="Dystopia - widok 06"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/dystopia/dystopia-07.webp" width="440" alt="Dystopia - widok 07"></td>
    <td width="50%"><img src="images/dystopia/dystopia-08.webp" width="440" alt="Dystopia - widok 08"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/dystopia/dystopia-09.webp" width="440" alt="Dystopia - widok 09"></td>
    <td width="50%"><img src="images/dystopia/dystopia-10.webp" width="440" alt="Dystopia - widok 10"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/dystopia/dystopia-11.webp" width="440" alt="Dystopia - widok 11"></td>
    <td width="50%"><img src="images/dystopia/dystopia-12.webp" width="440" alt="Dystopia - widok 12"></td>
  </tr>
</table>

## 2. Mechanizm i architektura

Dwa niezależne projekty Unreal Engine renderują własne środowiska. Zamiast przesyłać obraz VR, system przekazuje dane przestrzenne kamery przez OSC (Open Sound Control) w lokalnej sieci Ethernet. Odbiornik aktualizuje kamerę drugiej sceny. W pracach końcowych rozwijano także komunikat o stanie założenia gogli, służący do wygaszania projekcji.

```mermaid
flowchart LR
    H[Meta Quest 3] --> A[PC 1: UE5 / VR / Utopia]
    A --> V[Obraz VR]
    A -->|OSC / UDP: pozycja i rotacja| B[PC 2: UE5 / Dystopia]
    A -. Stan gogli .-> B
    B --> C[Remote OSC Camera]
    C --> P[Projekcja]
```

## 3. Wymagania

| Element | Konfiguracja referencyjna |
|---|---|
| Silnik | Unreal Engine 5; dokładne wydanie z pliku `.uproject` |
| VR | Meta Quest 3, PC-VR przez przewód Link |
| Komputery | Dwa komputery Windows z odpowiednimi GPU; RTX 4070 Ti był przewidziany dla VR |
| Sieć | Ethernet, switch lub połączenie bezpośrednie, komunikacja UDP |
| Pluginy | OSC; runtime XR i pluginy wymagane przez konkretne projekty |
| Wyświetlanie | Projektor lub ekran podłączony do komputera odbiorczego |

Konfiguracja GPU nie jest deklaracją minimalnych wymagań. W produkcji testowano również Meta XR, Gaussian Splatting (XV3DGS) i różne ustawienia renderingu; zależności finalnego projektu należy odczytać z jego plików.

## 4. Instalacja i uruchomienie

1. Pobierz oba projekty UE i pozyskaj wymagane zewnętrzne assety oraz pluginy zgodnie z ich licencjami.
2. Otwórz każdy projekt w zgodnej wersji UE. Sprawdź mapę startową, ustawienia GameMode i wymagane pluginy.
3. Podłącz gogle do PC 1, a projekcję do PC 2. Uruchom runtime XR.
4. Połącz komputery w jednej sieci. Sprawdź adresy IPv4 (`ipconfig`) i połączenie (`ping ADRES_PC2`). Zezwól na ruch UDP na porcie odbiornika w zaporze Windows.
5. W projekcie nadawczym skonfiguruj klienta OSC z IP i portem PC 2. W projekcie odbiorczym uruchom serwer OSC nasłuchujący na tym samym porcie.
6. Uruchom projekt odbiorczy i aktywuj kamerę zdalną. Następnie uruchom doświadczenie VR. Porównaj ruch i orientację obu kamer.
7. Sprawdź zachowanie po założeniu i zdjęciu gogli, zanim udostępnisz instalację publiczności.

## 5. Blueprinty i protokół

Poniższy schemat jest referencyjny, a nie eksportem finalnych Blueprintów.

**Sender:** `BeginPlay` → utworzenie klienta OSC; cykliczny odczyt transformacji kamery VR → zapis składowych do OSC Message → wysłanie wiadomości. W osobnej gałęzi można przesyłać stan gogli.

**Receiver:** `BeginPlay` → utworzenie serwera OSC → obsługa odebranej wiadomości → odczyt adresu i argumentów → `Set Actor Location and Rotation` na kamerze odbiorczej. Kamera musi być aktywnym View Target.

| Dane | Typ referencyjny | Uwagi |
|---|---|---|
| Pozycja X/Y/Z | 3 × float | Spójny układ współrzędnych obu scen |
| Rotacja | 3 × float | Sprawdzić kolejność osi oraz interpretację kątów |
| Stan gogli | bool lub wartość numeryczna | Ustalić polaryzację zgodnie z finalnym kodem |

Dokładne adresy OSC, kolejność argumentów, port i częstotliwość transmisji: do uzupełnienia z Blueprintów. Nie są narzucone przez tę instrukcję.

## 6. Testowanie i troubleshooting

- Brak ruchu kamery: sprawdź IP, port, zaporę, inicjalizację serwera i poprawność adresu OSC; sprawdź pakiety niezależnym nasłuchem UDP. Nie uruchamiaj dwóch odbiorników na tym samym porcie jednocześnie, jeśli kolidują.
- Ruch w złym kierunku: porównaj origin, transformacje lokalne/światowe, kolejność osi i rotację.
- Kamera jest nieruchoma mimo odbioru danych: sprawdź aktywny View Target i właściwy obiekt docelowy.
- Problemy z wydajnością lub różnicą między oczami: profiluj GPU, ustawienia stereo, cienie, odbicia i kompatybilność pluginów z VR; zmieniaj parametry pojedynczo.
- Black screen: zweryfikuj stan gogli oraz reakcję po ponownym założeniu. Ustal bezpieczne zachowanie przy utracie transmisji.

Komunikacja UE–UE została potwierdzona w rozmowie produkcyjnej 30.11.2026. Nie posiadamy jeszcze pomiarów opóźnienia, końcowego FPS ani logów długotrwałych testów.

## 7. Materiały do wydania

- [ ] Oba projekty lub przykładowe sceny pozwalające odtworzyć synchronizację.
- [ ] Screenshoty Blueprintów, wersje UE i pluginów, plik konfiguracji protokołu.
- [ ] Kadry odpowiadających sobie miejsc w obu światach oraz film pokazujący VR i projekcję równocześnie.
- [ ] Zestawienie assetów, autorów i licencji; instrukcja pozyskania zależności niepodlegających redystrybucji.

## 8. Licencje i bezpieczeństwo

Nie publikuj komercyjnych assetów, binariów pluginów ani innych zależności, jeśli licencja nie dopuszcza ich samodzielnej dystrybucji. Przed użyciem VR zapewnij odpowiednią przestrzeń, instruktaż i możliwość natychmiastowego przerwania doświadczenia. Nagrania uczestników wymagają właściwych zgód.

Kod w tym repozytorium udostępniono zgodnie z [warunkami licencji](../../LICENSING.md). Autorskie dzieła i zewnętrzne assety nie są objęte ogólną licencją.

## English summary

One Eye Closed is a VR and projection installation presenting two opposing versions of a shared 3D space. A participant explores one reality in VR while the audience observes its counterpart. Independent Unreal Engine instances exchange camera transforms over OSC rather than streaming the headset image. The work explores selective perception, privacy and the gap between individual experience and public representation.

Projekt zrealizowany w ramach stypendium Ministra Kultury i Dziedzictwa Narodowego.
