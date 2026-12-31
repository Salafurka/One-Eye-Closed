# Gaussian Splat PLY Optimizer v1

[English](README.md) · [Oryginalna instrukcja](README.txt)

Redukuje liczbę Gaussian Splatów bez konwersji do siatki.

**Status:** Experimental production tool / Eksperymentalne narzędzie produkcyjne. Kod i launchery z dostarczonego archiwum, bez nowych testów wykonawczych.

## Tech Note / Opis techniczny

Narzędzie do redukcji liczby elementów w scenach Gaussian Splatting bez konwersji do siatki trójkątów. Wczytuje plik PLY i wybiera podzbiór splatów według ich znaczenia wizualnego, przezroczystości, rozkładu przestrzennego lub losowania. Tryb Spatial Balanced dąży do utrzymania pokrycia całej sceny, a Importance uwzględnia między innymi wielkość i nieprzezroczystość splatów. Wynikiem jest lżejszy plik PLY, zachowujący oryginalne atrybuty wybranych splatów, przeznaczony do dalszej pracy w środowiskach obsługujących Gaussian Splatting.

## Wymagania

Python 3, NumPy; BAT tworzy .venv i instaluje NumPy przy pierwszym uruchomieniu.

## Uruchomienie

Umieść Gaussian .ply w INPUT; uruchom START_OPTIMIZER.bat; wybierz procent redukcji i Spatial Balanced, Importance, Opacity lub Random.

## Wyniki i ograniczenia

OUTPUT/; zachowane atrybuty wybranych splatów. Redukcja 75% pozostawia około 25%; losowanie może tworzyć ubytki.


## Źródło

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Archiwum: `Gaussian_Splat_PLY_Optimizer_v1(1).zip`. Szczegóły w [oryginalnej instrukcji](README.txt) oraz kodzie. Zrealizowano w ramach stypendium Ministra Kultury i Dziedzictwa Narodowego. Narzędzie udostępnione bezpłatnie wszystkim zainteresowanym, do własnej pracy, nauki i eksperymentowania.
