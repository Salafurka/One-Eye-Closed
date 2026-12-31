MARBLE ZIP + PLY -> GLB BATCH v3 - BEZ TKINTERA

1. Rozpakuj caly folder aplikacji.
2. Do folderu INPUT wrzuc:
   Land_1.zip + Land_1.ply
   Land_2.zip + Land_2.ply
   itd. maksymalnie do Land_7.
3. Uruchom START_MARBLE_BATCH.bat.
4. W konsoli wybierz jakosc: test / high / ultra.
5. Wyniki pojawia sie w OUTPUT/Marble_batch_DATA_GODZINA/

Output:
- Land_1.glb, Land_2.glb... osobno
- folder kazdego landu z regionami i scene.json
- ALL_LANDS_scene.glb jako scena zbiorcza
- conversion.log

Ta wersja NIE uzywa tkintera i nie wymaga Tcl/Tk.
ZIP Marble jest uzywany do odczytu scene.json i transformu.
PLY jest uzywany jako zrodlo Gaussianow/koloru do rekonstrukcji mesha.
