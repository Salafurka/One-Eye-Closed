# GLB Smart Real Reduction v6

**One Eye Closed / Open Creative Toolkit · 2026**  
[Polski](GUIDE.pl.md) · [Original instructions](README_PL.md)

Reduces GLB storage and, when feasible, triangle count with quantization and heuristic surface checks.

**Status:** Experimental production tool / Eksperymentalne narzędzie produkcyjne. Source and launchers preserved from the supplied archive; runtime not re-tested for this release.

## Tech Note

An optimisation tool for existing GLB models, combining mesh reduction, attribute quantisation and optional texture downscaling. It uses gltfpack and analyses model statistics and samples the original and resulting surfaces to heuristically assess differences before accepting a result. It reports metrics including file size and triangle count. The tool helps reduce 3D asset size while allowing a deliberate trade-off between detail and performance; surface checks do not replace visual inspection.

## Requirements

Windows, Python 3 (uv path uses 3.13), Pillow, NumPy, SciPy, gltfpack (installer downloads engine).

## Quick start

Run INSTALL_ONCE.bat; drag GLB or folder onto 01_SMART_2K.bat. Alternatives: 02_SMART_1K.bat, 03_SMART_ORIGINAL_TEXTURES.bat, 04_EXTRA_2K.bat.

## Output and limitations

Adjacent SMART_REAL_REDUCTION_V6/ with logs and JSON. Smaller file does not necessarily mean fewer triangles. Inspect thin features and importer support for KHR_mesh_quantization. Surface check is heuristic, not a guarantee.


## Source and credits

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Source archive: `GLB_Smart_Real_Reduction_v6(1).zip`. See [original instructions](README_PL.md) and the code for exact settings. The project was realised as part of a scholarship from the Polish Minister of Culture and National Heritage. The tool is available free of charge to anyone for their own work, learning and experimentation.
