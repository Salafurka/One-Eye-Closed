# Splat2Mesh HQ8K — Flexible Detail v3.0

Samodzielna aplikacja Windows do konwersji **oryginalnych Gaussian Splat PLY** na teksturowane **GLB**, z regulowaną redukcją geometrii co 20%, obsługą wielu plików PLY i teksturą 8K.

**Silnik:** kod konwersji / UV / wypalania kolorów z Splat2Mesh HQ8K v2. Zmieniony sposób sterowania rekonstrukcją i decymacją — **to nie jest nowy algorytm wyglądu**.

## Szybki start

1. Rozpakuj ZIP do folderu, w którym jest trochę wolnego miejsca (np. `D:\Splat2Mesh_HQ8K_FlexibleDetail_v3`).
2. Uruchom **`INSTALL_ONCE.bat`**. Wymaga połączenia internetowego i `uv` (jeśli nie masz uv: https://docs.astral.sh/uv/getting-started/installation/). Tworzy osobne środowisko `.venv` z Pythonem i bibliotekami; nie zmienia systemowego Pythona.
3. Zaznacz jeden lub kilka oryginalnych **plików `.ply`**, albo folder zawierający PLY w podfolderach.
4. Przeciągnij wybór na **`RUN_CHOOSE_QUALITY_MULTI_PLY.bat`**.
5. W oknie CMD wybierz profil geometrii, procent redukcji i wariant tekstur.
6. Poczekaj, aż skrypt wypisze `[OK]`. Każdy PLY przetwarzany jest w osobnym procesie, po kolei.

## Dwa niezależne ustawienia — kluczowe!

### A. Bazowy poziom szczegółowości (jakość rekonstrukcji)

| Profil | Maksymalnie próbkowane punkty do geometrii | Poisson depth | Maks. trójkąty po redukcji* | Użycie |
|---|---:|---:|---:|---|
| **STANDARD** | 320 000 | 9 | 500 000 | Szybciej, zbliżone do poprzedniej aplikacji, ale bez starego 220k limitu |
| **DETAIL** | 520 000 | 10 | 900 000 | Więcej drobnych form, polecane do mniejszych PLY |
| **ULTRA** | 700 000 | 10 | 1 400 000 | Najwięcej geometrii, znacznie większe wymagania RAM |

\* Są to limity **maksymalne**, a nie gwarantowane liczby trójkątów. Gęstość źródła, rekonstrukcja i cięcie obszarów o małej gęstości mogą dać mniej trójkątów.

**W v2 limit po rekonstrukcji wynosił 220 000 trójkątów.** Teraz możesz wygenerować więcej, jeśli PLY niesie wystarczającą informację i komputer ma dość pamięci.

### B. O ile redukować geometrię zrekonstruowaną przez Poisson?

| Redukcja | Przybliżona część zrekonstruowanych trójkątów pozostająca przed zastosowaniem limitu z profilu |
|---|---:|
| **0%** | 100% (maksymalna szczegółowość profilu) |
| **20%** | 80% |
| **40%** | 60% |
| **60%** | 40% |
| **80%** | 20% |

**Uwaga:** to procent redukcji **względem świeżo zrekonstruowanej siatki**, nie względem liczby gaussów w PLY ani wcześniejszego GLB. Ponadto obowiązuje maksymalny budżet trójkątów profilu; jeśli oryginalna siatka go przekroczy, zostanie dodatkowo uproszczona. Raport podaje faktyczny wynik.

### C. Tekstury

- **1× 8K (8192×8192)** — zalecane, jeden atlas PNG na GLB.
- **4× 8K** — cztery atlasy dla fragmentów XY sceny, dużo wyższe wymagania RAM/VRAM.
- **1× 4K** — szybszy test.

Ten sam mechanizm HQ8K v2: odczyt kolorów SH stopnia 0, próbki z gęstej chmury splatów, UV przez xatlas i wypalanie Base Color. Nie są to oryginalne bitmapy UV, ponieważ Gaussian Splat ich nie posiada.

## Przykładowe ustawienia

- **Mały Land, chcę maksymalnie dużo detali:** `DETAIL` + `0%` + `1×8K`.
- **Mały Land i jeszcze więcej geometrii:** `ULTRA` + `0%` + `1×8K` (większe ryzyko braku RAM, zacznij od DETAIL).
- **Typowy Land:** `STANDARD` + `40%` + `1×8K`.
- **Lżejszy Land:** `STANDARD` + `60%` lub `80%` + `1×4K/8K`.

## Inne BAT w paczce

- `RUN_PRESET_DETAIL_NO_REDUCTION.bat` — DETAIL + 0% + 8K; jeden klik bez menu.
- `RUN_PRESET_STANDARD_60_REDUCTION.bat` — STANDARD + 60% + 8K; lżejszy wynik.
- `RUN_BATCH_REBUILD_LEGACY_V2.bat` — oryginalny batch HQ8K v2, stały limit 220 000 trójkątów, aby zachować zgodność ze starym workflow.
- `RUN_BATCH_REBAKE_8K.bat` / `RUN_BATCH_REBAKE_4x8K_ULTRA.bat` / `RUN_BATCH_REBAKE_4K_TEST.bat` — stare tryby rebake wykorzystujące już gotowy GLB v1 w folderze `_LOWPOLY`. **Nie są zależne od nowych profili geometrii.**

## Gdzie są pliki?

Dla `G:\Lands\Land_1.ply`, `DETAIL`, redukcja `20%`, 1×8K:

```
G:\Lands\Land_1_SPLAT2MESH_HQ_FLEX\
    DETAIL_REDUCE20_1x8192\
        Land_1_LOWPOLY_HQ_8192Texture.glb
        Land_1_8K_BaseColor.png
        REPORT_HQ_REBUILD.json
```

Oryginalny PLY nie jest modyfikowany. Zmiana profilu/redukcji zapisuje wyniki w innym katalogu. Jeśli uruchomisz identyczne parametry drugi raz, aplikacja pominie istniejący wynik. Aby go świadomie zastąpić, usuń jego folder lub użyj CLI `--overwrite`.

Logi całej kolejki: `BATCH_REPORTS\FLEX_*.log` i `FLEX_*.json`.

## Praca automatyczna (bez menu)

Po pierwszej instalacji, z folderu aplikacji:

```bat
.venv\Scripts\python.exe batch_flexible.py --profile detail --reduce-percent 20 --texture 8192 --tiles 1 "G:\Lands\Land_1.ply" "G:\Lands\Land_2.ply"
```

Test bez uruchamiania rekonstrukcji:

```bat
.venv\Scripts\python.exe batch_flexible.py --profile standard --reduce-percent 40 --texture 8192 --tiles 1 --dry-run "G:\Lands"
```

## Wymagania i ograniczenia

- **Input:** klasyczny binarny Gaussian Splat PLY little endian z `x/y/z` i `f_dc_0..2` lub RGB. SPZ i PLY ASCII nie są bezpośrednio obsługiwane.
- **Output:** teksturowany GLB do Blendera / UE5. Wysokość jakości zależy od pliku wejściowego, modelu rekonstrukcji Poisson i gęstości próbek.
- **8K nie oznacza identyczności ze splatem** — pomijane są kierunkowo zależne SH, przezroczystość i zależne od widoku nakładanie gaussów; to statyczna projekcja RGB.
- **Geometria Ultra / 4×8K** może zużywać dużo RAM i trwać znacznie dłużej; skrypt działa poza Blenderem, żeby nie zamykać otwartej sceny.
- Otwory i artefakty mogą powstać już na etapie Poisson; procent redukcji nie naprawia wadliwej rekonstrukcji.
- Używaj jednego pliku do pierwszego testu. Dla 7 PLY batch uruchomi je **kolejno**, ale wynik może się różnić jakościowo pomiędzy Landami.

## Dokumentacja / pochodzenie

v3 opiera się bezpośrednio na kodzie HQ8K v2 użytym wcześniej. Zmiany: `--reduce-percent` 0/20/40/60/80, nowe profile i limity, osobne katalogi wyników, raport faktycznej redukcji, interaktywne menu, batch dla wielu PLY.

Kod poddano sprawdzeniu składni i testom uruchamiania batch w trybie `--dry-run`. **Pełny proces wielogigabajtowego PLY na Twoim Windows/Blender 5.3 nie był wykonywany w środowisku przygotowania aplikacji.**
