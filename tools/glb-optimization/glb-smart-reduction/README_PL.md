# GLB Smart Real Reduction v6 — Windows / Blender 5.3 / Unreal Engine 5

**Cel:** rzeczywiście zmniejszyć wagę dużych GLB i, jeśli możliwe, również liczbę trójkątów, chroniąc przypisania materiałów, tekstury i krawędzie otwartych powierzchni.

## Dlaczego v5 nie działała na Twoim OP_build_3.glb?

W źródle było 9 365 226 trójkątów, jeden mesh (z wieloma prymitywami), 15 materiałów i 42 obrazy. Wcześniejszy skrypt porównywał statystyki otwartych krawędzi przed i po *ponownym zapisaniu całej geometrii* przez gltfpack. Ten test odrzucał nawet wariant bez celowej redukcji, ponieważ źródło jest mocno otwarte. W efekcie zapisywał oryginał, a nie realnie lżejszą siatkę.

## Co nowego?

- gltfpack działa z **16-bitową kwantyzacją pozycji i UV** i nie wymusza 32-bitowych floatach (`-vpf -vtf -vnf`). Taki zapis daje mniejszą wagę **nawet bez agresywnego usuwania trójkątów**.
- Wszystkie operacje mają `-slb`: **nie ruszaj otwartych brzegów** podczas decymacji.
- Test kilku realnych poziomów redukcji, bez wymuszenia jednego procentu.
- Kontrola poprzez porównanie **losowo próbkowanych powierzchni w przestrzeni 3D**. Ta kontrola może wykryć zniknięcie dużych obszarów, których nie wychwytywał poprzedni test, ale **NIE gwarantuje, że nie ma żadnej nowej dziury**.
- Kontrola oryginalnych plików obrazów przed etapem ich zmniejszania, map UV i materiałów.
- Wynik musi być o **co najmniej 1% lżejszy od źródła**, inaczej aplikacja jawnie zgłasza brak poprawy i nie udaje, że optymalizacja się powiodła.
- Log i JSON z rzeczywistą redukcją procentową trójkątów i rozmiaru.
- Opcjonalne tekstury 1K, 2K lub oryginalne.

## Obsługa

1. Rozpakuj ZIP w osobnym folderze (nie nadpisuj v5).
2. Uruchom `INSTALL_ONCE.bat` — potrzebuje internetu tylko podczas pierwszej instalacji; instaluje bibliotekę Pythona oraz oficjalny `gltfpack.exe`.
3. Przeciągnij jeden GLB, wiele GLB lub folder na:
   - `01_SMART_2K.bat` — **polecane**, tekstury max 2048 px
   - `02_SMART_1K.bat` — max 1024 px, znacznie mniejsze i bardziej rozmyte obrazy
   - `03_SMART_ORIGINAL_TEXTURES.bat` — obrazy oryginalne (bez rekodowania)
   - `04_EXTRA_2K.bat` — testuje mocniejsze redukcje, ale nadal odrzuca wyniki z dużą zmianą powierzchni
4. Wynik znajdziesz obok źródłowego GLB, w `SMART_REAL_REDUCTION_V6`.
5. Otwórz wynik w Blenderze. Porównaj newralgiczne miejsca: cienkie ramy, okna, dachy, ukryte powierzchnie i nakładanie tekstur. Skrypt nie wykonuje remeshu ani wypełniania dziur.

Ważne: **PLIK WYNIKOWY MOŻE MIEĆ MNIEJ MB, A TAKĄ SAMĄ LICZBĘ TRÓJKĄTÓW.** Jest to prawidłowa kompaktowa serializacja geometrii, ale nie niższe obciążenie renderingu. Prawdziwą redukcję liczby trójkątów pokazuje raport. Nie obiecujemy konkretnego procentu.

## Kompatybilność

W trybie domyślnym powstaje zwykły GLB bez `EXT_meshopt_compression` i bez KTX2. Kwantyzacja wymaga standardowej obsługi `KHR_mesh_quantization` przez importer. **Sprawdź import w Twojej wersji Blender / UE5**, zanim przetworzysz wszystkie Landy. Nie używamy `-cc`, ponieważ mógłby wymagać wtyczki dekodera.

## Ograniczenia

- GLB nie musi zawierać zamkniętej bryły. Konwerter nie naprawia istniejących dziur i nie wykonuje Boolean Union.
- Heurystyczne próbkowanie może nie wykryć cienkich uszkodzonych fragmentów. Jeśli obejmują mniej niż ok. 1/50 000 przypadkowo wybranych trójkątów, mogą zostać pominięte.
- Niektóre pliki z `sparse accessors`, zewnętrznymi buforami lub nietypowymi prymitywami wymagają osobnego konwertera.
- Redukcja obrazów 8K do 2K/1K zachowuje układ UV, ale zmniejsza szczegółowość obrazu.
- Nie zostawiaj jedynej kopii modelu w folderze wynikowym; oryginalny GLB nie jest modyfikowany.

## Wsparcie diagnostyczne

Jeśli wynik nie jest wyraźnie mniejszy, podeślij plik `*.report.json` i `*.log.txt` z folderu wynikowego. W raporcie znajdziesz `attempts[].reason`, `polygon_reduction_pct` i `file_reduction_pct`.

Silnik `gltfpack` jest rozwijany przez meshoptimizer: https://meshoptimizer.org/gltf/
