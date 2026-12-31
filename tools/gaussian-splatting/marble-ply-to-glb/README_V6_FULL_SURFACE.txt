V6 FULL SURFACE + MULTI-SPLAT FIX

- Domyslna rekonstrukcja: Gaussian covariance normals + Poisson surface.
- Nie eksportuje mikrofragmentu, jesli wynik ma absurdalnie malo triangles.
- scene.json moze zawierac >1 splat; batch nie zatrzymuje sie.
- Blad jednego landu nie zatrzymuje kolejnych.
- Nadal: ZIP daje scene.json/transform, PLY daje geometrie + kolor.
- Output: Land_X.glb + ALL_LANDS_scene.glb.
