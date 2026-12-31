LAND VR OPTIMIZER v7 - FAST BAKE

Najwazniejsza zmiana wzgledem v6:
- Retopo pozostaje iteracyjne i celuje w realna liczbe tris.
- Po FINAL RETOPO SHAPE NIE wykonuje juz bardzo wolnego Data Transfer UV z ~5 mln tris.
- Zamiast tego tworzy nowe UV low-poly i robi jeden prosty selected-to-active bake:
  Direct Atlas high-poly -> BaseColor low-poly.
- Source ma juz 1 prosty atlas/material, wiec bake nie interpretuje 64 materialow glTF.

Zalecany test:
AGGRESSIVE + 4096

W logu po FINAL RETOPO SHAPE powinno pojawic sie:
Low-poly UV atlas created.
FAST BAKE high->low...
BaseColor baked...
Saved Land_X_VR_SMOOTH.glb
