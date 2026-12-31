GAUSSIAN SPLAT PLY OPTIMIZER v1

1. Wrzuć Gaussian Splat .PLY do folderu INPUT.
2. Uruchom START_OPTIMIZER.bat.
3. Wybierz procent REDUKCJI (np. 75% = zostaje 25% punktów).
4. Wybierz metodę:
   SPATIAL BALANCED - zalecana, zachowuje pokrycie sceny.
   IMPORTANCE - opacity + rozmiar splata.
   OPACITY - zachowuje najbardziej widoczne splaty.
   RANDOM - najszybsza, ale może tworzyć puste obszary.
5. Wynik trafia do OUTPUT.

Aplikacja zachowuje wszystkie atrybuty wybranych Gaussianów: xyz, f_dc/f_rest,
opacity, scale, rotation itd. Nie konwertuje splata do mesha.
