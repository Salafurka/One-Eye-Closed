# Splat2Mesh HQ8K Batch Multiple PLY (legacy)

[English](README.md) · [Oryginalna instrukcja](README_PL.md)

Wsadowa wersja silnika v2; konwersja sekwencyjna i raporty.

**Status:** Historical version / Wersja historyczna. Kod i launchery z dostarczonego archiwum, bez nowych testów wykonawczych.

## Tech Note / Opis techniczny

Wsadowa wersja wcześniejszego silnika Splat2Mesh, umożliwiająca sekwencyjną konwersję wielu plików Gaussian PLY lub całego folderu. Automatyzuje uruchamianie rekonstrukcji i wypalania tekstur, zapisuje modele GLB oraz raporty zbiorcze. Została zachowana jako etap rozwoju narzędzi produkcyjnych poprzedzający Flexible Detail v3.

## Wymagania

Windows, uv, Python 3.13, requirements.txt.

## Uruchomienie

Uruchom INSTALL_ONCE.bat, przeciągnij PLY/folder na RUN_BATCH_REBUILD_8K.bat. Launchery rebake wymagają GLB z v1.

## Wyniki i ograniczenia

Obok PLY *_SPLAT2MESH_HQ/; BATCH_REPORTS/. Historyczny stały budżet ok. 220 tys. trójkątów. Zakres funkcji rozwinięty w Flexible Detail v3.


## Źródło

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Archiwum: `OEC_Splat2Mesh_HQ8K_BATCH_multiple_PLY.zip`. Szczegóły w [oryginalnej instrukcji](README_PL.md) oraz kodzie. Zrealizowano w ramach stypendium Ministra Kultury i Dziedzictwa Narodowego. Narzędzie udostępnione bezpłatnie wszystkim zainteresowanym, do własnej pracy, nauki i eksperymentowania.
