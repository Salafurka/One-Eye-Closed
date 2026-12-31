# Splat2Mesh HQ8K Flexible Detail v3

[English](README.md) · [Oryginalna instrukcja](README_PL.md)

Konwertuje oryginalny Gaussian PLY na teksturowany GLB; profile geometrii i niezależne próbkowanie koloru.

**Status:** Experimental production tool / Eksperymentalne narzędzie produkcyjne. Kod i launchery z dostarczonego archiwum, bez nowych testów wykonawczych.

## Tech Note / Opis techniczny

System rekonstrukcji teksturowanych siatek 3D z oryginalnych plików Gaussian Splatting PLY. Próbkuje pozycje i kolory Gaussianów, estymuje normalne chmury punktów, rekonstruuje powierzchnię metodą Poissona i upraszcza geometrię według wybranego profilu. Następnie tworzy atlas UV i wypala kolory na teksturach BaseColor, korzystając z niezależnego próbkowania danych źródłowych. Rozdziela kontrolę szczegółowości geometrii od rozdzielczości tekstur (4K, 8K lub cztery atlasy 8K), co pozwala dopasować wynikowy GLB do potrzeb wizualnych i budżetu wydajności sceny.

## Wymagania

Windows, uv, Python 3.13, requirements.txt; Blender 5.3 służy do importu/podglądu, nie jest wymagany do konwersji.

## Uruchomienie

Uruchom INSTALL_ONCE.bat, przeciągnij PLY lub folder na RUN_CHOOSE_QUALITY_MULTI_PLY.bat. Wybierz STANDARD/DETAIL/ULTRA, redukcję 0/20/40/60/80% oraz 4K/8K/4×8K. Zacznij od małej sceny i 4K.

## Wyniki i ograniczenia

Obok PLY: *_SPLAT2MESH_HQ_FLEX/, GLB, BaseColor i JSON; logi BATCH_REPORTS/. Redukcja dotyczy zrekonstruowanej siatki, limity profili 500k/900k/1,4 mln trójkątów. 4×8K wymaga dużo pamięci. Brak gwarancji zgodności ze splatem zależnym od punktu widzenia. Starszy rebake wymaga GLB w *_LOWPOLY.


## Źródło

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Archiwum: `OEC_Splat2Mesh_Blender53_HQ8K_FlexibleDetail_v3.zip`. Szczegóły w [oryginalnej instrukcji](README_PL.md) oraz kodzie. Zrealizowano w ramach stypendium Ministra Kultury i Dziedzictwa Narodowego. Narzędzie udostępnione bezpłatnie wszystkim zainteresowanym, do własnej pracy, nauki i eksperymentowania.
