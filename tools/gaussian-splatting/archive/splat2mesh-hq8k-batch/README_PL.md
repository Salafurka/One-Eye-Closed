# Splat2Mesh HQ8K — Batch Multiple PLY

**Kompletna, samodzielna paczka aplikacji** na Windows (Python CLI + instalator BAT).  
**Silnik konwersji:** ten sam `splat_to_mesh_hq.py` z działającej wcześniej wersji **Splat2Mesh Blender 5.3 HQ8K v2**; dodany jest nowy launcher do wielu plików, raporty i instalator.

## Szybki start — 7 PLY lub więcej

1. Rozpakuj ten ZIP w nowym folderze (nie do wnętrza innej aplikacji Splat2Mesh).
2. Uruchom **`INSTALL_ONCE.bat`**. Wymaga połączenia z internetem podczas instalacji bibliotek i `uv` w systemie Windows. 
3. Zaznacz w Eksploratorze Windows wszystkie pliki `Land_1.ply`, `Land_2.ply` itd. (może być 1, 7 lub więcej). **Możesz też przeciągnąć cały folder**, w którym PLY znajdują się w podfolderach — aplikacja wyszuka je rekurencyjnie.
4. **Przeciągnij pliki lub folder na `RUN_BATCH_REBUILD_8K.bat`.**
5. Program przetwarza pliki **kolejno, nigdy równocześnie**. Jeśli jeden PLY się nie powiedzie, przechodzi do następnego.
6. Dla każdego pliku szukaj wyników **obok oryginalnego PLY**, a nie obok BAT.

Przykład dla `D:\OneEyeClosed\Land_1.ply`:

```text
D:\OneEyeClosed\Land_1_SPLAT2MESH_HQ\
    Land_1_LOWPOLY_HQ_8192Texture.glb
    Land_1_8K_BaseColor.png
    REPORT_HQ_REBUILD.json
```

W folderze aplikacji powstaje także `BATCH_REPORTS` z logiem przebiegu i zbiorczym JSON-em.

## Pliki w paczce

| Plik | Do czego służy |
|---|---|
| `INSTALL_ONCE.bat` | Tworzy osobne środowisko `.venv` i instaluje wymagane biblioteki |
| **`RUN_BATCH_REBUILD_8K.bat`** | **Główna funkcja: wiele PLY → nowe, uproszczone meshe GLB + atlas 8K** |
| `RUN_BATCH_REBAKE_8K.bat` | Wiele PLY → ponowne wypalenie 8K na siatkach z poprzedniego v1, bez ponownej rekonstrukcji |
| `RUN_BATCH_REBAKE_4x8K_ULTRA.bat` | Jak wyżej, ale do 4 tekstur 8K na jeden model; wymaga dużo pamięci |
| `RUN_BATCH_REBAKE_4K_TEST.bat` | Szybki, tańszy pamięciowo test na istniejących GLB |
| `batch_multiple_ply.py` | Uruchamia konwersje jedna po drugiej i zapisuje raporty |
| `splat_to_mesh_hq.py` | Kompletny silnik rekonstrukcji, UV, wypalania koloru i eksportu GLB |
| `Blender53_Import_GLB_and_Emission.py` | Pomocniczy importer i podgląd Emission w Blenderze 5.3 |
| `requirements.txt` | Lista wymaganych bibliotek Pythona |

## Ustawienia bazowe dla REBUILD 8K

- Rekonstrukcja z 320 000 losowanych punktów, Poisson depth 9.
- Docelowo 220 000 trójkątów na pojedynczy Land.
- Kolory próbkowane niezależnie z maksymalnie 1 600 000 splatów.
- Jeden atlas PNG **8192 × 8192** na Land.
- Geometria i UV generowane od nowa; źródłowy PLY pozostaje bez zmian.
- Każdy PLY jest konwertowany w oddzielnym procesie, aby po zakończeniu zwolnić zajętą pamięć.

## Różnica: REBUILD a REBAKE

- **REBUILD** — użyj, gdy masz wyłącznie oryginalne pliki `.ply` lub chcesz nową geometrię.
- **REBAKE** — użyj, jeśli istnieje już poprzedni GLB w folderze:

```text
[nazwa_pliku]_LOWPOLY\[nazwa_pliku]_LOWPOLY_TEXTURED.glb
```

W trybie REBAKE program bierze powierzchnię z tego GLB, generuje UV i wypala nowe kolory; nie rekonstruuje pozycji powierzchni od nowa.

## Jak otworzyć wynik

Blender 5.3 → **File → Import → glTF 2.0** → wybierz `*_LOWPOLY_HQ_8192Texture.glb`.  
Możesz także użyć `Blender53_Import_GLB_and_Emission.py`, żeby zobaczyć Base Color bez wpływu oświetlenia.

## Dodatkowa obsługa terminalowa

Po instalacji bibliotek, w folderze aplikacji:

```powershell
.\.venv\Scripts\python.exe batch_multiple_ply.py --mode rebuild-8k "D:\Land_1.ply" "D:\Land_2.ply"
```

Możesz wywołać `--dry-run`, aby sprawdzić listę plików bez konwersji, albo `--skip-existing`, aby pominąć istniejące wyniki.

## Ograniczenia techniczne

- Obsługiwane są **oryginalne standardowe PLY 3D Gaussian Splat** w formacie `binary_little_endian`. Nie używaj skompresowanego SPZ ani dowolnego zwykłego PLY z innymi atrybutami.
- Kolory wynikają z bazowych komponentów SH (`f_dc_0/1/2`) lub RGB. **To nie jest wierny rendering Gaussian Splat z przezroczystością i zmianami koloru zależnymi od kamery**. Nawet 8K nie gwarantuje wyglądu 1:1.
- Bardzo duży PLY lub kilka tekstur 8K wymaga dużo RAM i miejsca na dysku. Konwertuj na dysku z zapasem miejsca.
- Gdy plik już istnieje, ponowne uruchomienie bez `--skip-existing` może go nadpisać. PLY wejściowe nie są modyfikowane.
- Brak gwarancji poprawnej topologii na złożonych, nieciągłych splatach; najpierw sprawdź pierwszy Land.
- Kod został sprawdzony składniowo i przetestowano przebieg launchera (`--dry-run`); pełna konwersja Twoich siedmiu plików nie była tu uruchamiana.

## Wymagania

Windows 10/11, `uv` (https://docs.astral.sh/uv/), internet przy pierwszej instalacji, Python 3.13 zarządzany przez uv, odpowiedni zapas RAM i wolne miejsce na dysku. Blender nie jest potrzebny do samej konwersji, tylko do otwarcia rezultatu.

## Gdy pojawi się błąd

Otwórz najnowszy `BATCH_REPORTS\batch_*.log` i odpowiadający mu `.json`. Raport konkretnego Landu znajdziesz w jego folderze `_SPLAT2MESH_HQ`.
