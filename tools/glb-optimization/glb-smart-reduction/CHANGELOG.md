# v6.0.0 — Real size reduction

- Zmieniono ustawienia gltfpack na kwantyzację (bez float flags), której brak zwiększał pliki v5.
- Odstąpiono od automatycznego kopiowania oryginalnego GLB pod nazwą lowpoly.
- Zmieniono globalny test długości krawędzi na weryfikację z próbkowaniem widocznej powierzchni (heurystyczną).
- Zabezpieczenie granic: `-slb`.
- Dodano raport faktycznej redukcji rozmiaru i wielokątów oraz wariant 2K, 1K, oryginał.
- Wyłączono `EXT_meshopt_compression` dla zgodności.
