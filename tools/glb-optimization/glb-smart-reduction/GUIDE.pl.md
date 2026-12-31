# GLB Smart Real Reduction v6

[English](README.md) · [Oryginalna instrukcja](README_PL.md)

Redukuje wagę GLB i, gdy to możliwe, liczbę trójkątów przez kwantyzację i heurystyczną kontrolę powierzchni.

**Status:** Experimental production tool / Eksperymentalne narzędzie produkcyjne. Kod i launchery z dostarczonego archiwum, bez nowych testów wykonawczych.

## Tech Note / Opis techniczny

Narzędzie optymalizacji gotowych modeli GLB, łączące redukcję geometrii, kwantyzację atrybutów siatki i opcjonalne zmniejszanie rozdzielczości tekstur. Korzysta z gltfpack, a przed zaakceptowaniem wyniku analizuje statystyki modelu oraz próbkuje powierzchnie wejściowe i wynikowe, aby heurystycznie ocenić różnice. Raportuje między innymi rozmiar pliku i liczbę trójkątów. Pozwala ograniczyć wagę assetów 3D, zachowując możliwość świadomego wyboru pomiędzy szczegółowością i wydajnością; kontrola powierzchni nie zastępuje oceny wizualnej.

## Wymagania

Windows, Python 3 (uv używa 3.13), Pillow, NumPy, SciPy, gltfpack (pobierany przez instalator).

## Uruchomienie

Uruchom INSTALL_ONCE.bat; przeciągnij GLB lub folder na 01_SMART_2K.bat. Alternatywy: 02_SMART_1K.bat, 03_SMART_ORIGINAL_TEXTURES.bat, 04_EXTRA_2K.bat.

## Wyniki i ograniczenia

Obok GLB SMART_REAL_REDUCTION_V6/ z logami i JSON. Mniejszy plik nie musi oznaczać mniej trójkątów. Sprawdź cienkie elementy i obsługę KHR_mesh_quantization w importerze. Kontrola powierzchni jest heurystyczna.


## Źródło

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Archiwum: `GLB_Smart_Real_Reduction_v6(1).zip`. Szczegóły w [oryginalnej instrukcji](README_PL.md) oraz kodzie. Zrealizowano w ramach stypendium Ministra Kultury i Dziedzictwa Narodowego. Narzędzie udostępnione bezpłatnie wszystkim zainteresowanym, do własnej pracy, nauki i eksperymentowania.
