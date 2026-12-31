# Splat2Mesh HQ8K Flexible Detail v3

**One Eye Closed / Open Creative Toolkit · 2026**  
[Polski](GUIDE.pl.md) · [Original instructions](README_PL.md)

Converts original Gaussian PLY to textured GLB; geometry profiles and independent colour sampling.

**Status:** Experimental production tool / Eksperymentalne narzędzie produkcyjne. Source and launchers preserved from the supplied archive; runtime not re-tested for this release.

## Tech Note

A system for reconstructing textured 3D meshes from original Gaussian Splatting PLY files. It samples Gaussian positions and colours, estimates point-cloud normals, reconstructs the surface with Poisson reconstruction and simplifies geometry according to a selected profile. It then generates a UV atlas and bakes colours into BaseColor textures using independent source-data sampling. Geometry detail is controlled separately from texture resolution (4K, 8K or four 8K atlases), allowing the resulting GLB to be adapted to a scene's visual requirements and performance budget.

## Requirements

Windows, uv, Python 3.13, requirements.txt; Blender 5.3 is a target/import helper, not required for conversion.

## Quick start

Run INSTALL_ONCE.bat, then drag PLY files or a folder onto RUN_CHOOSE_QUALITY_MULTI_PLY.bat. Choose STANDARD/DETAIL/ULTRA, reduction 0/20/40/60/80% and 4K/8K/4×8K. Start with a small scene and 4K.

## Output and limitations

Adjacent *_SPLAT2MESH_HQ_FLEX/ folders, GLB, BaseColor and JSON; BATCH_REPORTS/ logs. Reduction is relative to reconstructed geometry and profile caps apply (500k/900k/1.4m triangles). 4×8K consumes substantial memory. No view-dependent splat fidelity guarantee. Legacy rebake expects previous GLB in *_LOWPOLY.


## Source and credits

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Source archive: `OEC_Splat2Mesh_Blender53_HQ8K_FlexibleDetail_v3.zip`. See [original instructions](README_PL.md) and the code for exact settings. The project was realised as part of a scholarship from the Polish Minister of Culture and National Heritage. The tool is available free of charge to anyone for their own work, learning and experimentation.
