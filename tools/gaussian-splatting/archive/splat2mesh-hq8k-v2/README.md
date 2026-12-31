# Splat2Mesh HQ8K v2 (legacy)

**One Eye Closed / Open Creative Toolkit · 2026**  
[Polski](GUIDE.pl.md) · [Original instructions](INSTRUKCJA_PL.txt)

Earlier reconstruction and colour-baking engine; rebuild or rebake existing geometry.

**Status:** Historical version / Wersja historyczna. Source and launchers preserved from the supplied archive; runtime not re-tested for this release.

## Tech Note

An earlier Splat2Mesh engine that reconstructs a mesh from Gaussian PLY, generates UVs and bakes a BaseColor texture from colour data. It offers full reconstruction or 8K texture rebaking onto previously generated GLB geometry. This archived development stage is useful for reproducing older workflows; Flexible Detail v3 provides broader control over geometry and textures.

## Requirements

Windows, uv, Python 3.13; installer installs NumPy, SciPy, Open3D, trimesh, Pillow, xatlas.

## Quick start

Run INSTALL_ONCE.bat then drag original PLY onto RUN_REBUILD_8K_NEW_MESH.bat or RUN_REBAKE_8K_EXISTING_GLB.bat (requires previous *_LOWPOLY_TEXTURED.glb).

## Output and limitations

Adjacent *_SPLAT2MESH_HQ/. Historical workflow; use Flexible Detail v3 for new experiments. Original installer success text mentions an absent RUN_PREVIEW.bat; use the actual filenames above.


## Source and credits

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Source archive: `OEC_Splat2Mesh_Blender53_HQ8K_v2.zip`. See [original instructions](INSTRUKCJA_PL.txt) and the code for exact settings. The project was realised as part of a scholarship from the Polish Minister of Culture and National Heritage. The tool is available free of charge to anyone for their own work, learning and experimentation.
