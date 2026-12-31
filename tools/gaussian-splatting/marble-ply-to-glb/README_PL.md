# Gaussian PLY -> GLB — konwerter eksperymentalny

**Status testów:** konwerter zapisuje działające GLB, ale próbka obiektu nadal ma dziury, dodatkowe powierzchnie i miejscowe błędy koloru. Nie osiągnięto jakości porównywalnej z oryginalnym splatem. Dołączone porównania pokazują faktyczny wynik, bez retuszu.

Konwerter przygotowany na podstawie pliku Utopian_Marble_Splats_PLY_.ply z Marble / World Labs. Tworzy rzeczywiste trójkąty z osadzonymi teksturami w GLB. Plik źródłowy pozostaje bez zmian.

## Uruchomienie na Windows

1. Rozpakuj całą paczkę do zwykłego folderu, np. D:\SplatConverter.
2. Uruchom START.bat. Potrzebny jest Python 3.12 x64 (ewentualnie 3.11). Jeżeli go nie masz, instalator jest na https://www.python.org/downloads/windows/ — zaznacz Add Python to PATH.
3. Pierwsze uruchomienie tworzy lokalne środowisko .venv i pobiera biblioteki z PyPI. Potrzebny jest internet. Kolejne konwersje nie pobierają modelu AI.
4. W oknie zaznacz od jednego do trzech plików .ply (Ctrl + klik) albo wybierz jeden ZIP z maksymalnie trzema PLY. PLY mogą być w podfolderach archiwum. Możesz też przeciągnąć pliki na START.bat.
5. Najpierw wybierz TEST. Dla oceny jednego obszaru podaj jego indeks; Enter przetwarza wszystkie.
6. Po sprawdzeniu wyniku uruchom HIGH. ULTRA zwiększa rozdzielczość głębi, siatki i tekstur, ale nie gwarantuje poprawy każdej powierzchni.

Wyniki znajdziesz w output\NAZWA_DATA. Przy kilku PLY powstaje wspólny scene.glb z osadzonymi teksturami, nawet jeśli rekonstrukcja wykryła jeden obszar. Osobne obszary są też dostępne jako region_XX.glb. Przy pojedynczym PLY scene.glb powstaje po przetworzeniu kilku obszarów. Żeby uwzględnić całość, zostaw pole wyboru obszarów puste (Enter).

Konwerter łączy dane splatów przed rekonstrukcją. Pliki powinny mieć wspólny układ współrzędnych, skalę i orientację. Współrzędne z PLY są używane bez automatycznego dopasowania lub przesuwania scen. Trzy duże pliki zwiększają zużycie RAM. ZIP jest rozpakowywany tymczasowo, po jednym pliku PLY. report.json zawiera listę wczytanych PLY, parametry, środki obszarów i liczbę trójkątów. conversion.log zapisuje przebieg pracy.

Program działa na CPU. Nie potrzebuje Blendera, CUDA ani karty NVIDIA. Pamięć 32 GB daje większy zapas do HIGH; ULTRA, duża scena i wiele tekstur mogą wymagać znacznie więcej czasu i pamięci. Pliki częściowe zostają po przerwaniu pracy. Wyników nie nadpisuje się automatycznie; dla kolejnej próby powstaje nowy folder.

## Jak odtwarza mesh

Domyślna metoda `views`:

- wczytuje pozycje, skale, rotacje, przezroczystość i kolor splatów;
- wykrywa obszary oddzielone w poziomie, aby pusta przestrzeń nie zużywała rozdzielczości;
- renderuje Gaussiany na CPU z wielu automatycznie dobranych kamer, z perspektywiczną projekcją ich elips i nakładaniem alfa;
- oblicza oczekiwaną głębię, pomija część pikseli przy krawędziach i łączy mapy głębi przez TSDF;
- tworzy UV i wypala tekstury z widoków splata, sprawdzając zgodność głębi; miejsca niewidoczne uzupełnia lokalnym kolorem z PLY;
- zapisuje GLB z materiałem unlit, żeby wygląd nie zależał od dodatkowego oświetlenia w przeglądarce. Importer docelowej aplikacji musi obsługiwać KHR_materials_unlit.

Alternatywna metoda `surface` odtwarza powierzchnię bez renderów, z najkrótszych osi Gaussianów i rekonstrukcji Poissona. Została zachowana do porównań. Na tym pliku prosta metoda dawała zauważalne ubytki i nierówności; nie jest zalecanym ustawieniem jakościowym.

## Ograniczenia jakości

To rekonstrukcja, a nie bezstratna zamiana formatów. Nawet duża liczba trójkątów nie gwarantuje zgodności ze splatem. Oczekiwana głębia Gaussianów nie jest pomiarem prawdziwej powierzchni: przezroczystości, nakładające się warstwy, cienkie elementy i odbicia mogą dawać błędne głębokości. Automatyczne kamery mogą nie zobaczyć wnętrza, spodniej strony lub zasłoniętej powierzchni. W takich miejscach możliwe są dziury, dodatkowe powierzchnie i gorsze tekstury.

Przyjęto pionową oś +Y. Ustawienie wysokości kamer można zmienić przez --eye-y. Dla scen w innej orientacji obróć dane przed konwersją. Obsługiwany jest standardowy Gaussian PLY z rotacją quaternion w,x,y,z i logarytmicznymi skalami. Kolor pochodzi z f_dc_0..2; wyższe współczynniki SH nie są używane. W dostarczonym pliku nie ma wyższych SH. Zwykła chmura punktów PLY bez parametrów Gaussianów nie jest obsługiwana.

Plik wejściowy ma 9 987 760 splatów. Znaleziono siedem oddzielonych obszarów. Nazwa „HIGH” określa budżet rekonstrukcji; nie oznacza zweryfikowanej zgodności 1:1 z oryginałem ani przewagi nad eksportem Marble.

## Polecenia zaawansowane

Uruchamiaj z folderu programu po pierwszej instalacji przez START.bat:

```bat
.venv\Scripts\python.exe splat_to_glb.py "D:\scena.ply" --preset high --output "D:\wynik_high"
```

Jeden obszar:

```bat
.venv\Scripts\python.exe splat_to_glb.py "D:\scena.ply" --preset high --regions 2 --output "D:\obszar_2"
```

Trzy PLY we wspólnym układzie współrzędnych:

```bat
.venv\Scripts\python.exe splat_to_glb.py "D:\A.ply" "D:\B.ply" "D:\C.ply" --preset test --output "D:\polaczona_scena"
```

Wyższa rozdzielczość lokalnego fragmentu; współrzędne są przykładem z dostarczonego PLY:

```bat
.venv\Scripts\python.exe splat_to_glb.py "D:\scena.ply" --preset high --bounds 55 8 55 75 40 80 --no-split --output "D:\fragment"
```

Format granic: XMIN YMIN ZMIN XMAX YMAX ZMAX. Wycinanie fragmentu jest dobrym sposobem na sprawdzenie detali bez przetwarzania całej sceny.

Wybrane parametry:

| Parametr | Znaczenie |
|---|---|
| --render-size 1536 | szerokość i wysokość widoków używanych do rekonstrukcji i koloru |
| --voxel-resolution 2048 | mniejszy woksel względem rozmiaru obszaru, potencjalnie dokładniejsza geometria |
| --voxel 0.02 | jawny rozmiar woksela w jednostkach pliku; zastępuje powyższy parametr |
| --faces 2000000 | maksymalna liczba trójkątów na obszar, bez sztucznego zagęszczania |
| --texture 4096 --parts 16 | 16 części siatki z osobnymi mapami 4K na obszar |
| --camera-grid 3 --yaws 6 | siatka 3×3 pozycji, po sześć kierunków i dodatkowe widoki zewnętrzne |
| --eye-y 14 | ręczne ustawienie wysokości kamer wewnętrznych |
| --geometry-only | GLB z kolorem wierzchołków, pomija UV i tekstury; do szybkiego sprawdzania kształtu |
| --method surface | alternatywna rekonstrukcja Poissona z osi Gaussianów |

## Weryfikacja i zależności

Sprawdzono odczyt dostarczonego PLY, renderowanie Gaussianów, rekonstrukcję geometrii oraz zapis GLB z osadzonymi teksturami w środowisku Linux/Python 3.12. Skrypt .bat przygotowano dla Windows; nie był wykonywany na Windows w tej sesji. Nie zweryfikowano importu wyniku do Unreal Engine.

Open3D jest przypięte do 0.19.0. W testowanym środowisku pakiet 0.20.0 nie integrował poprawnie nawet syntetycznej płaszczyzny TSDF; wersja 0.19.0 przeszła ten test. Nie aktualizuj tej zależności bez sprawdzenia rekonstrukcji.

Biblioteki: Open3D, NumPy, SciPy, Numba, plyfile, xatlas i Pillow. Dokumentacja metod: https://www.open3d.org/docs/release/tutorial/pipelines/rgbd_integration.html oraz https://github.com/mworchel/xatlas-python .

## Dołączony wynik próbny

W folderze Example znajduje się wycinek wejściowego świata: X 60–70, Y 8–25, Z 62–72. To fragment sceny, a nie konwersja całego pliku. Użyto 143 464 splatów, 36 widoków 768×768, woksela ok. 0,01271 jednostki, limitu 250 000 trójkątów i ośmiu tekstur 2048×2048. Wysokość kamer wewnętrznych ustawiono ręcznie na Y=14,5. Dokładne ustawienia znajdują się w Example/sample_report.json. Obrazy porównawcze przedstawiają to samo ustawienie kamery dla źródłowego splata i mesha.

Duży test fragmentu z drobniejszą siatką przekroczył dostępne tu ok. 10 GB RAM. Pełny przebieg HIGH/ULTRA dla wszystkich siedmiu obszarów nie został w tej sesji ukończony ani zweryfikowany. Nie ma podstaw, aby obiecywać jakość lepszą od eksportu Marble dla całej sceny.

Drugi wycinek obejmuje obiekt z ramkami: X 72–84, Y 8–24, Z 82–94. Użyto 9 126 splatów, 36 widoków 768×768, 150 000 trójkątów i czterech map 2K. Ustawienia są w Example/object_report.json. Nazwy wyników: Floor_Fragment.glb i Object_Fragment.glb; oba są wycinkami, bez zmiany ich pozycji w świecie.

--- NOWY TRYB MARBLE BATCH ---
Do paczek eksportowanych bezposrednio z Marble uzyj START_MARBLE_BATCH.bat.
Szczegoly: README_MARBLE_BATCH_PL.txt
