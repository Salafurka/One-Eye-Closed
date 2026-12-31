MARBLE ZIP + PLY -> GLB / BATCH 1-7 LANDOW

INPUT DLA KAZDEGO LANDU:
- Land_1.zip  = paczka Export z Marble (scene.json + .spz + viewer)
- Land_1.ply  = Gaussian PLY wyeksportowany z Marble
... analogicznie Land_2 ... Land_7.

URUCHOM:
START_MARBLE_BATCH.bat

APKA:
1. Wybierz wszystkie ZIP-y Marble.
2. Wybierz odpowiadajace PLY.
3. Wybierz TEST / HIGH / ULTRA.
4. START BATCH.

DZIALANIE:
- PLY jest zrodlem geometrii Gaussian i koloru/tekstury do dotychczasowej rekonstrukcji mesh GLB.
- ZIP jest zrodlem scene.json i oficjalnego transformu Marble.
- PLY z Marble ma pozycje w przestrzeni Marble; aplikacja usuwa z wyniku translation/rotation/scale z scene.json (inverse transform), aby wynik wrocic do przestrzeni layoutu wejściowego.
- Nie stosujemy ICP ani zgadywania po powierzchni.

OUTPUT:
output/Marble_batch_.../
  Land_1/
    raw_marble_ply_space/       surowe wyniki konwertera
    aligned_source_layout_space/
      region_00.glb ...         regiony po korekcji scene.json
      Land_1.glb                CALY land po korekcji
    scene.json
    alignment.json
  ...
  ALL_LANDS_scene.glb           wszystkie przetworzone landy w jednej scenie

UWAGA:
Dokladnosc powierzchni mesha nadal zalezy od rekonstrukcji Gaussian PLY -> mesh. Ten tryb naprawia transform/uklad przestrzenny; nie moze odtworzyc geometrii, ktorej Marble nie zachowal w samym splatcie.
