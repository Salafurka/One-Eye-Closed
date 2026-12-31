SPLAT2MESH CLEAN SHARP v3 — BLENDER 5.3 / UNREAL ENGINE 5
========================================================
CEL
  Wyczyszczenie kolorowych kropek i plam z tekstury 8K wygenerowanej
  przez Splat2Mesh v2, a potem lekkie wyostrzenie zachowanych detali.
  UŻYWA ISTNIEJĄCEGO GLB — NIE konwertuje ponownie Gaussian PLY.

SPOSÓB URUCHOMIENIA
  1. Rozpakuj ZIP do folderu na Windows.
  2. Uruchom INSTALL_ONCE.bat (wymagany uv).
  3. Przeciągnij istniejący teksturowany GLB z v2 na:
     RUN_CLEAN_NATURAL.bat — naturalne czyszczenie, zalecane
     RUN_CLEAN_STRONG.bat  — mocniejsze usuwanie kropek, możliwa utrata mikrodetali
  4. Zaczekaj na SUCCESS w konsoli. Nowy wynik pojawi się obok GLB
     w folderze <nazwa_pliku>_CLEAN_SHARP.
  5. Zaimportuj NOWY GLB w Blender 5.3.

ALTERNATYWNIE: przeciągnij PNG z teksturą 8K na plik BAT.
  Wynikiem będzie *_CLEAN_NATURAL.png lub *_CLEAN_STRONG.png,
  który można podmienić w materiale Blendera bez ruszania UV.

JAK TO DZIAŁA
  - wykrywa pojedyncze kropki odbiegające kolorystycznie od sąsiedztwa;
  - używa filtra bilateralnego (ogranicza szum, chroni większe krawędzie);
  - po czyszczeniu wykonuje subtelne wyostrzenie;
  - celowo chroni brzegi wysp UV przed filtrowaniem;
  - NIE zmienia geometrii, UV, skali, materiałów ani liczby poligonów;
  - kopiuje bajty oryginalnej geometrii w GLB bez jakichkolwiek obliczeń.

PAMIĘĆ / ROZMIAR PLIKU
  8192x8192 RGB podczas przetwarzania potrzebuje kilkuset MB RAM.
  Duże GLB są kopiowane strumieniowo, więc nie są ładowane w całości.
  Nowy GLB może BYĆ WIĘKSZY od starego, gdyż oryginalne bajty starych
  tekstur zostają w pliku, ale nie są już używane przez materiał.
  GLB ma ograniczenie kontenera ok. 4 GiB; jeżeli je przekraczasz,
  użyj trybu PNG-only i podmień teksturę w Blenderze.

GRANICE JAKOŚCI
  Jeśli oryginalny splat zawiera szum, a model powstał z mocno
  uproszczonej geometrii, 2D odszumianie NIE odtworzy utraconych detali.
  Nie usunie też trójkątności geometrii. Dla większej wierności należałoby
  powtórzyć wypalanie z oryginalnego PLY lub renderować splat z wielu kamer
  i reprojektować kolor na UV.

BEZPIECZEŃSTWO
  Żadna komenda nie nadpisuje oryginalnego GLB ani PNG. Oryginalna
  siatka, UV i transformacje pozostają binarnie niezmienione w GLB.
  Nie wymaga uruchamiania ani otwierania ciężkiego projektu w Blenderze.
