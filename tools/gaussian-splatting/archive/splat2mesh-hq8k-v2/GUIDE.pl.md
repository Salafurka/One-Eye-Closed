# Splat2Mesh HQ8K v2 (legacy)

[English](README.md) · [Oryginalna instrukcja](INSTRUKCJA_PL.txt)

Starszy silnik rekonstrukcji i wypalania koloru; rebuild lub rebake istniejącej siatki.

**Status:** Historical version / Wersja historyczna. Kod i launchery z dostarczonego archiwum, bez nowych testów wykonawczych.

## Tech Note / Opis techniczny

Wcześniejsza wersja silnika Splat2Mesh rekonstruuje siatkę na podstawie Gaussian PLY, generuje UV i wypala teksturę BaseColor z danych koloru. Oferuje pełną rekonstrukcję lub ponowne wypalenie tekstury 8K na wcześniej utworzonej geometrii GLB. To archiwalny etap rozwoju narzędzia, przydatny do odtworzenia starszego workflow; nowsza wersja Flexible Detail v3 daje szerszą kontrolę nad geometrią i teksturami.

## Wymagania

Windows, uv, Python 3.13; instalator instaluje NumPy, SciPy, Open3D, trimesh, Pillow, xatlas.

## Uruchomienie

Uruchom INSTALL_ONCE.bat, przeciągnij oryginalny PLY na RUN_REBUILD_8K_NEW_MESH.bat lub RUN_REBAKE_8K_EXISTING_GLB.bat (wymaga poprzedniego *_LOWPOLY_TEXTURED.glb).

## Wyniki i ograniczenia

Obok PLY *_SPLAT2MESH_HQ/. Historyczny workflow; do nowych prób Flexible Detail v3. Komunikat instalatora wskazuje nieobecny RUN_PREVIEW.bat; użyj faktycznych nazw powyżej.


## Źródło

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Archiwum: `OEC_Splat2Mesh_Blender53_HQ8K_v2.zip`. Szczegóły w [oryginalnej instrukcji](INSTRUKCJA_PL.txt) oraz kodzie. Zrealizowano w ramach stypendium Ministra Kultury i Dziedzictwa Narodowego. Narzędzie udostępnione bezpłatnie wszystkim zainteresowanym, do własnej pracy, nauki i eksperymentowania.
