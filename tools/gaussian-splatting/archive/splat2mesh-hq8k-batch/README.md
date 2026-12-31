# Splat2Mesh HQ8K Batch Multiple PLY (legacy)

**One Eye Closed / Open Creative Toolkit · 2026**  
[Polski](GUIDE.pl.md) · [Original instructions](README_PL.md)

Batch wrapper of the v2 engine; sequential conversion and reports.

**Status:** Historical version / Wersja historyczna. Source and launchers preserved from the supplied archive; runtime not re-tested for this release.

## Tech Note

A batch version of the earlier Splat2Mesh engine for sequential conversion of multiple Gaussian PLY files or an entire folder. It automates reconstruction and texture baking, saving GLB models and batch reports. It is preserved as a stage in the development of the production toolkit prior to Flexible Detail v3.

## Requirements

Windows, uv, Python 3.13, requirements.txt.

## Quick start

Run INSTALL_ONCE.bat, then drag PLY files/folder onto RUN_BATCH_REBUILD_8K.bat. Rebake launchers require existing v1 GLB.

## Output and limitations

Adjacent *_SPLAT2MESH_HQ/; BATCH_REPORTS/. Original fixed geometry budget about 220k triangles. Historical workflow, superseded in scope by Flexible Detail v3.


## Source and credits

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Source archive: `OEC_Splat2Mesh_HQ8K_BATCH_multiple_PLY.zip`. See [original instructions](README_PL.md) and the code for exact settings. The project was realised as part of a scholarship from the Polish Minister of Culture and National Heritage. The tool is available free of charge to anyone for their own work, learning and experimentation.
