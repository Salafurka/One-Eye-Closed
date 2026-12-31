# Gaussian Splat PLY Optimizer v1

**One Eye Closed / Open Creative Toolkit · 2026**  
[Polski](GUIDE.pl.md) · [Original instructions](README.txt)

Reduces the number of Gaussian splats without converting to mesh.

**Status:** Experimental production tool / Eksperymentalne narzędzie produkcyjne. Source and launchers preserved from the supplied archive; runtime not re-tested for this release.

## Tech Note

A tool for reducing the number of elements in Gaussian Splatting scenes without converting them to triangle meshes. It reads a PLY file and selects a subset of splats according to visual importance, opacity, spatial distribution or random sampling. Spatial Balanced aims to retain coverage across the scene, while Importance considers factors including splat size and opacity. The result is a lighter PLY file retaining the original attributes of the selected splats, ready for further use in Gaussian Splatting workflows.

## Requirements

Python 3, NumPy; Windows BAT creates .venv and installs NumPy on first launch.

## Quick start

Put Gaussian .ply files in INPUT; run START_OPTIMIZER.bat; select reduction percentage and Spatial Balanced, Importance, Opacity or Random.

## Output and limitations

OUTPUT/; selected splats retain original attributes. A 75% reduction retains roughly 25%; random selection can leave gaps.


## Source and credits

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Source archive: `Gaussian_Splat_PLY_Optimizer_v1(1).zip`. See [original instructions](README.txt) and the code for exact settings. The project was realised as part of a scholarship from the Polish Minister of Culture and National Heritage. The tool is available free of charge to anyone for their own work, learning and experimentation.
