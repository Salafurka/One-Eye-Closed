# Marble ZIP + PLY to GLB v6 Full Surface

**One Eye Closed / Open Creative Toolkit · 2026**  
[Polski](GUIDE.pl.md) · [Original instructions](README_V6_FULL_SURFACE.txt)

Experimental mesh reconstruction from Marble PLY and ZIP scene metadata; inverse scene transform aligns lands.

**Status:** Experimental production tool / Eksperymentalne narzędzie produkcyjne. Source and launchers preserved from the supplied archive; runtime not re-tested for this release.

## Tech Note

A converter for turning spaces generated in Marble into conventional textured 3D models. It combines Gaussian Splatting data in PLY format with scene metadata stored in a ZIP archive. Normals derived from Gaussian covariance and Poisson surface reconstruction produce a triangle mesh to which UVs and colour are subsequently assigned. The tool reconstructs the spatial arrangement of lands using metadata transforms and exports separate GLB files and a combined scene. This makes the generated environments available for further production in Blender, Unreal Engine and other 3D environments, with import adjustments where needed.

## Requirements

Windows; Python 3.11–3.13 x64, requirements.txt (Open3D, NumPy, SciPy, plyfile, xatlas, Pillow, numba). Launcher tries 3.13 first; internet for installation.

## Quick start

Run START_MARBLE_BATCH.bat; pair Land_1.zip (scene.json) with Land_1.ply, etc.; select TEST first, then HIGH/ULTRA if useful. Keep original input files outside the repo.

## Output and limitations

OUTPUT/ batch folders with aligned Land_X.glb, ALL_LANDS_scene.glb and reports. v6 defaults to Gaussian covariance normals + Poisson; older README_PL.md describes earlier views mode. Reconstruction may have holes, extra surfaces or colour errors. Example models and comparisons are not included in this package.


## Source and credits

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Source archive: `Marble_ZIP_PLY_to_GLB_Batch_v6_FULL_SURFACE(1).zip`. See [original instructions](README_V6_FULL_SURFACE.txt) and the code for exact settings. The project was realised as part of a scholarship from the Polish Minister of Culture and National Heritage. The tool is available free of charge to anyone for their own work, learning and experimentation.
