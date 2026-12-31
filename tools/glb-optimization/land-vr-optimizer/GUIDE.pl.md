# Land VR Optimizer v7 Fast Bake

[English](README.md) · [Oryginalna instrukcja](README_PL.txt)

Voxel remesh, wygładzanie i planar cleanup, nowe UV oraz wypalanie BaseColor selected-to-active.

**Status:** Experimental production tool / Eksperymentalne narzędzie produkcyjne. Kod i launchery z dostarczonego archiwum, bez nowych testów wykonawczych.

## Tech Note / Opis techniczny

Narzędzie wsadowe wykorzystujące Blender w trybie automatycznym do przygotowania rozbudowanych modeli GLB pod zastosowania czasu rzeczywistego i VR. Łączy geometrię landu, przeprowadza voxel remesh, wygładzanie i planar cleanup, a następnie generuje nowe UV. Kolor z modelu źródłowego jest przenoszony na uproszczoną siatkę poprzez wypalanie tekstury BaseColor metodą selected-to-active. Profile gęstości geometrii oraz rozdzielczości atlasu pozwalają kontrolować kompromis pomiędzy wyglądem a złożonością modelu. Wynik może służyć jako asset do dalszej optymalizacji i importu w silniku 3D.

## Wymagania

Windows i Blender 4.5. START_OPTIMIZE.bat oczekuje C:\Program Files\Blender Foundation\Blender 4.5\blender.exe; dostosuj ścieżkę, jeśli inna.

## Uruchomienie

Umieść Land_1.glb itd. w INPUT; uruchom START_OPTIMIZE.bat; wybierz HIGH/BALANCED/AGGRESSIVE/ULTRA VR i 2048/4096/8192. Oryginalna instrukcja sugeruje test AGGRESSIVE + 4096.

## Wyniki i ograniczenia

OUTPUT/ z Land_X_VR_SMOOTH.glb i optimizer.log. Założenie źródła z prostym atlasem/materiałem; sprawdź topologię, UV, tekstury i wydajność VR. Launcher nie używa Decimate.


## Źródło

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Archiwum: `Land_VR_Optimizer_v7_FAST_BAKE(1).zip`. Szczegóły w [oryginalnej instrukcji](README_PL.txt) oraz kodzie. Zrealizowano w ramach stypendium Ministra Kultury i Dziedzictwa Narodowego. Narzędzie udostępnione bezpłatnie wszystkim zainteresowanym, do własnej pracy, nauki i eksperymentowania.
