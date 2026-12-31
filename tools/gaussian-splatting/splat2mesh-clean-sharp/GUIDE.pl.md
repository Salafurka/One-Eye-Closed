# Splat2Mesh Clean Sharp v3

[English](README.md) · [Oryginalna instrukcja](README_PL.txt)

Usuwa kolorowe kropki i wyostrza istniejący GLB lub PNG; nie rekonstruuje siatki.

**Status:** Experimental production tool / Eksperymentalne narzędzie produkcyjne. Kod i launchery z dostarczonego archiwum, bez nowych testów wykonawczych.

## Tech Note / Opis techniczny

Narzędzie do postprodukcji tekstur powstałych podczas konwersji Gaussian Splatting do siatek. Analizuje obrazy BaseColor osadzone w pliku GLB lub dostarczone jako PNG, wykrywa lokalne odchylenia kolorystyczne i ogranicza drobne plamki za pomocą filtracji medianowej, wygładzania zachowującego krawędzie oraz wyostrzania. Przetwarza teksturę kafelkami, ograniczając ingerencję w granice wysp UV. Pozwala poprawić czytelność detali bez ponownej rekonstrukcji modelu; geometria i współrzędne UV pozostają bez zmian.

## Wymagania

Windows, uv, Python 3.13, NumPy, Pillow, opencv-python-headless. Blender nie jest wymagany do obróbki.

## Uruchomienie

Uruchom INSTALL_ONCE.bat; przeciągnij teksturowany GLB lub PNG na RUN_CLEAN_NATURAL.bat; w razie potrzeby porównaj RUN_CLEAN_STRONG.bat.

## Wyniki i ograniczenia

Obok wejścia *_CLEAN_SHARP lub oczyszczony PNG. Geometria i UV bez zmian; tryb strong może usuwać detale. GLB może urosnąć, bo stare bajty tekstur pozostają. Dla bardzo dużego GLB użyj PNG.


## Źródło

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Archiwum: `OEC_Splat2Mesh_CLEAN_SHARP_v3_Blender53.zip`. Szczegóły w [oryginalnej instrukcji](README_PL.txt) oraz kodzie. Zrealizowano w ramach stypendium Ministra Kultury i Dziedzictwa Narodowego. Narzędzie udostępnione bezpłatnie wszystkim zainteresowanym, do własnej pracy, nauki i eksperymentowania.
