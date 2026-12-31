# Otwarte narzędzia twórcze

[English](README.md)

Narzędzia produkcyjne z projektu One Eye Closed, dostępne bezpłatnie dla wszystkich do własnej pracy, nauki i eksperymentowania. Narzędzia eksperymentalne; bez ponownych testów uruchomienia w ramach aktualizacji dokumentacji. Zewnętrzne biblioteki zachowują własne licencje.

## Gaussian Splatting

- [Gaussian Splat PLY Optimizer v1](gaussian-splatting/gaussian-splat-ply-optimizer/GUIDE.pl.md) - Redukuje liczbę Gaussian Splatów bez konwersji do siatki.
- [Marble ZIP + PLY to GLB v6 Full Surface](gaussian-splatting/marble-ply-to-glb/GUIDE.pl.md) - Eksperymentalna rekonstrukcja siatek z PLY i metadanych ZIP Marble; odwrotny transform sceny wyrównuje landy.
- [Splat2Mesh HQ8K Flexible Detail v3](gaussian-splatting/splat2mesh-hq8k/GUIDE.pl.md) - Konwertuje oryginalny Gaussian PLY na teksturowany GLB; profile geometrii i niezależne próbkowanie koloru.
- [Splat2Mesh Clean Sharp v3](gaussian-splatting/splat2mesh-clean-sharp/GUIDE.pl.md) - Usuwa kolorowe kropki i wyostrza istniejący GLB lub PNG; nie rekonstruuje siatki.

## GLB / VR Optimization

- [GLB Smart Real Reduction v6](glb-optimization/glb-smart-reduction/GUIDE.pl.md) - Redukuje wagę GLB i, gdy to możliwe, liczbę trójkątów przez kwantyzację i heurystyczną kontrolę powierzchni.
- [Land VR Optimizer v7 Fast Bake](glb-optimization/land-vr-optimizer/GUIDE.pl.md) - Voxel remesh, wygładzanie i planar cleanup, nowe UV oraz wypalanie BaseColor selected-to-active.

## Archive / Archiwum

- [Splat2Mesh HQ8K v2 (legacy)](gaussian-splatting/archive/splat2mesh-hq8k-v2/GUIDE.pl.md) - Starszy silnik rekonstrukcji i wypalania koloru; rebuild lub rebake istniejącej siatki.
- [Splat2Mesh HQ8K Batch Multiple PLY (legacy)](gaussian-splatting/archive/splat2mesh-hq8k-batch/GUIDE.pl.md) - Wsadowa wersja silnika v2; konwersja sekwencyjna i raporty.
