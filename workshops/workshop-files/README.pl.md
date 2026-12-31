[English](README.md) | **Polski** · [Kurs](../README.pl.md)

# Pliki szkoleniowe / UE + TouchDesigner

## Projekt Unreal Engine

**[Workshops_UE561_project.zip](https://drive.google.com/file/d/19lFNerCxS80eH8KuBtW1Ev4fvM2DMsLv/view)** (4 014 513 865 B, ok. 4,01 GB). To udostępniony przez autora projekt wypracowany podczas warsztatów, odrębny od wystawowych Utopii i Dystopii. Nazwa wskazuje Unreal Engine 5.6.1; dokładną wersję sprawdź w `.uproject` i dokumentacji dołączonej do archiwum. Z prezentacji wynika, że projekt szkoleniowy służył budowaniu sceny, animacji, reakcji na avatar i sterowaniu zewnętrznymi danymi. Nie zweryfikowano listy leveli, pluginów ani assetów w archiwum.

Podczas warsztatów wykorzystywano wybrane zasoby z Fab jako przykłady edukacyjne. Według autora ze zaktualizowanej wersji projektu warsztatowego do pobrania usunięto wszystkie zasoby Fab, a pozostałe modele zewnętrzne są objęte CC0. Dokumentacja i nagranie mogą przedstawiać pierwotną wersję warsztatową w celach poglądowych i edukacyjnych. Zasoby Fab nie są częścią publicznego archiwum ani licencji repozytorium; w razie potrzeby należy pozyskać je samodzielnie zgodnie z [umową EULA Fab](https://www.fab.com/eula?lang=pl). Modele CC0 pozostają dostępne na warunkach [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/deed.pl).

1. Pobierz ZIP z Drive i rozpakuj do krótkiej ścieżki, np. `D:\OEC_Workshop\` (nie do repozytorium Git). Zarezerwuj miejsce na rozpakowany projekt, cache i kopię zapasową, nie tylko 4,01 GB na ZIP.
2. Zainstaluj odpowiednią wersję UE przez Epic Games Launcher. Znajdź `.uproject`, otwórz jego kopię w zgodnym edytorze. Nie konwertuj jedynej kopii projektu do nowszej wersji.
3. Jeśli edytor zgłosi brak pluginu, sprawdź listę w `.uproject` i `Edit > Plugins`. OSC oraz Motion Design są omawiane na zajęciach, ale wymagania archiwum nie zostały sprawdzone.
4. Otwórz właściwy level (sprawdź `Project Settings > Maps & Modes` lub Content Browser) i naciśnij Play. Jeśli pojawia się brakujące wideo, sprawdź Media Source i `Content/Movies`.
5. Zrób kopię mapy przed modyfikacją. Wybierz jeden mechanizm z [modułu 01](../01-build-the-world/README.pl.md) lub [modułu 02](../02-inside-the-world/README.pl.md) i eksperymentuj.

## Projekt szkoleniowy w działaniu

**[▶ Zobacz projekt w Play Mode](https://drive.google.com/file/d/1MTKlSBRj1RCXzAawKJAbyLgdjvB7_xJx/view?usp=drivesdk)**

Nagranie ekranu z przejścia po scenie wypracowanej podczas warsztatów Unreal Engine (118,8 MB, MP4). Według opisu autora pokazuje ruch postaci, systemy cząsteczkowe Niagara, podążanie za celem (Follow Target), Cloner i reakcje środowiska. Jest to materiał poglądowy do udostępnionego projektu szkoleniowego, nie zapis zajęć z uczestnikami.

## Most OSC TouchDesigner → Unreal

**[OSC_to_UnrealEngine.toe](https://drive.google.com/file/d/140pn23zq74mSRQa40OFYoRWMVB3NSmWE/view?usp=drivesdk)** (87 530 B). Plik TouchDesignera służący jako most OSC do Unreal Engine. Jest małym projektem .toe, nie filmem ani instalatorem. Umożliwia eksperymentowanie z mapowaniem danych zewnętrznych na parametry sceny. Nie otwieraliśmy pliku w TD, dlatego schemat poniżej bazuje na zachowanych screenshotach i przykładach z prezentacji.

![Sieć audio do OSC](../03-generate-itself/images/Nodes_OSC_Out.png)

```mermaid
flowchart LR
 A[Audio File In] --> B[Audio Analysis] --> C[Null CHOP] --> D[Select low] --> E[OSC Out CHOP]
 E -->|UDP float| F[Unreal OSC Server]
 F --> G[Routing po adresie]
 G --> H[Light intensity]
 G --> I[Niagara User.Noise]
```

### 1. TouchDesigner: nadawca

Otwórz TOE w zgodnej wersji TouchDesignera. Jeśli brakuje pliku audio, wybierz własny w Audio File In. Upewnij się, że timeline działa i kanał `low` z Audio Analysis zmienia wartość. Zachowany screenshot pokazuje następujące ustawienia (niezweryfikowane jako zapisane w aktualnym TOE): UDP, `localhost`, port `10000`, Float 32 bit, Cook Every Frame On. W OSC Out ustaw adres docelowy odbiornika i port. Do testu możesz użyć Constant CHOP zamiast audio.

### 2. Unreal: odbiornik

Włącz OSC plugin i w razie potrzeby zrestartuj edytor. W Level Blueprint na BeginPlay utwórz OSC Server, zachowaj referencję i uruchom nasłuch. Na tym samym PC użyj `127.0.0.1` jako adresu nasłuchu i celu; na dwóch PC ustaw lokalny adres karty odbiornika lub odpowiedni bind na wszystkich interfejsach i wpisz w TD IP komputera z UE. Port musi się zgadzać po obu stronach (w przykładzie 10000). Zezwól na ruch UDP na tym porcie w prywatnej sieci lokalnej, nie wystawiaj serwera do internetu.

Podepnij zdarzenie odbierania wiadomości OSC, odczytaj adres i float z payloadu, wyświetl je przez Print String na czas diagnostyki. Nazwa kanału `low` widoczna w TD nie musi odpowiadać `/lvl/light1`. Zmień routing po stronie UE lub nazwę/adres wysyłanego kanału i potwierdź dokładny adres w logu. Dla każdej wiadomości sprawdzaj oczekiwany typ i liczbę argumentów.

### 3. Mapowanie sygnału

| Adres przykładowy z prezentacji | Payload | Akcja w UE |
| --- | --- | --- |
| `/lvl/light1` | float | Set Intensity na komponencie światła |
| `/lvl/noise` | float | Set Niagara Variable (Float), `User.Noise` |

Wartość audio zależy od sygnału. Jako dodatkowe ćwiczenie zmapuj ją na 0-1 przez Math CHOP lub Map Range Clamped, następnie na zakres intensywności dobrany do typu światła. Dla Niagara utwórz Float User Parameter `User.Noise` i powiąż go z wejściem modułu noise; samo Set nie wystarczy. Zachowaj domyślną wartość na wypadek utraty sygnału. To przykładowa rozbudowa szkoleniowa, nie deklaracja ustawień gotowego TOE.

### 4. Diagnostyka

| Objaw | Co sprawdzić |
| --- | --- |
| Brak danych | Czy OSC Server nasłuchuje, zgodność IP/portu, firewall, aktywny OSC Out |
| Dane są, ale brak reakcji | Adres, typ float, indeks argumentu, referencja do komponentu, nazwa User Parameter |
| Obraz lub światło migocze | Zakres sygnału, wygładzenie, automatyczna ekspozycja, częstotliwość aktualizacji |
| Nie działa na dwóch PC | `ipconfig`, wzajemna osiągalność, UDP i prywatny profil sieci |
| Konflikt portu | Inna aplikacja używa portu; ustaw nowy port po obu stronach |

Dodatkowe narzędzie: [nasłuch UDP PowerShell](../../projects/one-eye-closed-vr/examples/Listen-OscUdp.ps1). To diagnostyka pakietów, nie pełny dekoder OSC. Nie uruchamiaj go na tym samym porcie co działający odbiornik UE, jeśli oba programy rywalizują o bind.

**[Folder plików szkoleniowych na Drive](https://drive.google.com/drive/folders/10Nh_fjTEQIJ551poPxlDrW6cORWLPUq0?usp=sharing)** · [Program warsztatów](../workshop-program/One_Eye_Closed_Program_Warsztatow.pdf)

Status: pliki widoczne na Drive 15.12.2026, pobieranie anonimowe i licencje do sprawdzenia. Nie zmieniano ich zawartości ani ustawień udostępniania.
