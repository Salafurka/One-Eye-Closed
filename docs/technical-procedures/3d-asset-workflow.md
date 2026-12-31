# 3D asset preparation / Przygotowanie zasobów 3D

## English

1. Keep the original Gaussian PLY outside the repository. For a smaller splat representation use [PLY Optimizer](../../tools/gaussian-splatting/gaussian-splat-ply-optimizer/README.md); this is not mesh conversion.
2. For a textured mesh choose [Splat2Mesh Flexible Detail](../../tools/gaussian-splatting/splat2mesh-hq8k/README.md), initially STANDARD and 4K. Use [Marble batch](../../tools/gaussian-splatting/marble-ply-to-glb/README.md) instead when pairing Marble scene metadata with PLY to recover the source layout. These are alternative routes, not mandatory sequential stages.
3. Inspect the exported mesh in Blender or your target importer, including scale, silhouette, UV and missing surfaces. Keep the original report.
4. If colour speckles are the main issue, test [Clean Sharp](../../tools/gaussian-splatting/splat2mesh-clean-sharp/README.md) on a copy. For a smaller GLB test [Smart Reduction](../../tools/glb-optimization/glb-smart-reduction/README.md). For retopology and texture bake test [Land VR Optimizer](../../tools/glb-optimization/land-vr-optimizer/README.md) in Blender 4.5. These are independent options, not required steps.
5. Compare file size, triangles, texture resolution, visual fidelity and performance in the target application. A lower file size alone is not evidence of faster rendering.

## Polski

1. Zachowaj oryginalny PLY poza repozytorium. Do zmniejszenia liczby splatów użyj [PLY Optimizer](../../tools/gaussian-splatting/gaussian-splat-ply-optimizer/GUIDE.pl.md); nie jest to konwersja na mesh.
2. Do teksturowanej siatki użyj [Splat2Mesh Flexible Detail](../../tools/gaussian-splatting/splat2mesh-hq8k/GUIDE.pl.md), na początek STANDARD i 4K. Alternatywnie [Marble batch](../../tools/gaussian-splatting/marble-ply-to-glb/GUIDE.pl.md), gdy potrzebujesz powiązać metadane Marble z PLY i odtworzyć układ sceny. Są to alternatywne ścieżki.
3. Sprawdź w Blenderze lub docelowym importerze skalę, sylwetkę, UV i ubytki powierzchni. Zachowaj raport.
4. Przy kolorowych kropkach przetestuj [Clean Sharp](../../tools/gaussian-splatting/splat2mesh-clean-sharp/GUIDE.pl.md) na kopii. Dla mniejszego pliku GLB sprawdź [Smart Reduction](../../tools/glb-optimization/glb-smart-reduction/GUIDE.pl.md). Do retopologii i bake wypróbuj [Land VR Optimizer](../../tools/glb-optimization/land-vr-optimizer/GUIDE.pl.md) w Blenderze 4.5. To opcjonalne, niezależne operacje.
5. Porównaj rozmiar pliku, trójkąty, rozdzielczość tekstur, wygląd i wydajność w docelowej aplikacji. Mniejszy plik sam w sobie nie dowodzi szybszego renderingu.

This is a suggested workflow based on the supplied tools, not a measured benchmark or confirmed final exhibition pipeline. / To proponowany workflow na podstawie dostarczonych narzędzi, a nie zweryfikowany benchmark ani potwierdzony finalny pipeline wystawy.
