# Land VR Optimizer v7 Fast Bake

**One Eye Closed / Open Creative Toolkit · 2026**  
[Polski](GUIDE.pl.md) · [Original instructions](README_PL.txt)

Voxel remesh, smoothing and planar cleanup, new UV and selected-to-active BaseColor bake.

**Status:** Experimental production tool / Eksperymentalne narzędzie produkcyjne. Source and launchers preserved from the supplied archive; runtime not re-tested for this release.

## Tech Note

A batch tool using Blender in automated mode to prepare complex GLB models for real-time and VR applications. It joins a land's geometry, performs voxel remeshing, smoothing and planar cleanup, then generates new UVs. Colour from the source model is transferred to the simplified mesh by baking a BaseColor texture using the selected-to-active method. Geometry density and atlas resolution profiles allow users to control the trade-off between appearance and model complexity. The result can serve as an asset for further optimisation and import into a 3D engine.

## Requirements

Windows and Blender 4.5. START_OPTIMIZE.bat expects C:\Program Files\Blender Foundation\Blender 4.5\blender.exe; adjust if installed elsewhere.

## Quick start

Put Land_1.glb etc. in INPUT; run START_OPTIMIZE.bat; choose HIGH/BALANCED/AGGRESSIVE/ULTRA VR and 2048/4096/8192. Original notes suggest AGGRESSIVE + 4096 for a test.

## Output and limitations

OUTPUT/ with Land_X_VR_SMOOTH.glb and optimizer.log. Designed around source with one simple atlas/material; inspect topology, UV, baked textures and VR performance. No decimate in launcher workflow.


## Source and credits

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Source archive: `Land_VR_Optimizer_v7_FAST_BAKE(1).zip`. See [original instructions](README_PL.txt) and the code for exact settings. The project was realised as part of a scholarship from the Polish Minister of Culture and National Heritage. The tool is available free of charge to anyone for their own work, learning and experimentation.
