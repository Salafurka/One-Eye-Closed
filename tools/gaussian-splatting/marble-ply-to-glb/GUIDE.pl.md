# Marble ZIP + PLY to GLB v6 Full Surface

[English](README.md) · [Oryginalna instrukcja](README_V6_FULL_SURFACE.txt)

Eksperymentalna rekonstrukcja siatek z PLY i metadanych ZIP Marble; odwrotny transform sceny wyrównuje landy.

**Status:** Experimental production tool / Eksperymentalne narzędzie produkcyjne. Kod i launchery z dostarczonego archiwum, bez nowych testów wykonawczych.

## Tech Note / Opis techniczny

Konwerter przestrzeni wygenerowanych w Marble do konwencjonalnych teksturowanych modeli 3D. Łączy dane Gaussian Splatting w formacie PLY z metadanymi sceny zapisanymi w archiwum ZIP. Normalne wyznaczone z kowariancji Gaussianów oraz rekonstrukcja powierzchni metodą Poissona pozwalają uzyskać siatkę trójkątów, której następnie przypisywane są UV i kolor. Narzędzie odtwarza układ przestrzenny landów na podstawie transformacji z metadanych i eksportuje osobne pliki GLB oraz połączoną scenę. Umożliwia przenoszenie wygenerowanych środowisk do dalszej pracy w Blenderze, Unreal Engine i innych środowiskach 3D, po ewentualnym dostosowaniu importu.

## Wymagania

Windows; Python 3.11–3.13 x64, requirements.txt (Open3D, NumPy, SciPy, plyfile, xatlas, Pillow, numba). Launcher najpierw sprawdza 3.13; internet do instalacji.

## Uruchomienie

Uruchom START_MARBLE_BATCH.bat; dobierz Land_1.zip (scene.json) do Land_1.ply itd.; zacznij od TEST, później HIGH/ULTRA w razie potrzeby. Trzymaj wejścia poza repo.

## Wyniki i ograniczenia

OUTPUT/ z wyrównanymi Land_X.glb, ALL_LANDS_scene.glb i raportami. v6 domyślnie używa normalnych z kowariancji Gaussianów + Poisson; starszy README_PL.md opisuje wcześniejszy tryb views. Możliwe dziury, dodatkowe powierzchnie i błędy koloru. Przykładowe modele i porównania nie są częścią tej paczki.


## Źródło

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Archiwum: `Marble_ZIP_PLY_to_GLB_Batch_v6_FULL_SURFACE(1).zip`. Szczegóły w [oryginalnej instrukcji](README_V6_FULL_SURFACE.txt) oraz kodzie. Zrealizowano w ramach stypendium Ministra Kultury i Dziedzictwa Narodowego. Narzędzie udostępnione bezpłatnie wszystkim zainteresowanym, do własnej pracy, nauki i eksperymentowania.
