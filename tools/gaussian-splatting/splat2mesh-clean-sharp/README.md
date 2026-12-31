# Splat2Mesh Clean Sharp v3

**One Eye Closed / Open Creative Toolkit · 2026**  
[Polski](GUIDE.pl.md) · [Original instructions](README_PL.txt)

Removes texture speckles and sharpens existing GLB or PNG; does not reconstruct mesh.

**Status:** Experimental production tool / Eksperymentalne narzędzie produkcyjne. Source and launchers preserved from the supplied archive; runtime not re-tested for this release.

## Tech Note

A post-production tool for textures created when converting Gaussian Splatting into meshes. It analyses BaseColor images embedded in a GLB file or supplied as PNG, detects local colour outliers and reduces small speckles through median filtering, edge-preserving smoothing and sharpening. Textures are processed in tiles while limiting interference near UV island boundaries. The tool improves detail readability without reconstructing the model again; geometry and UV coordinates remain unchanged.

## Requirements

Windows, uv, Python 3.13, NumPy, Pillow, opencv-python-headless. No Blender needed to process.

## Quick start

Run INSTALL_ONCE.bat; drag an existing textured GLB or PNG onto RUN_CLEAN_NATURAL.bat; compare RUN_CLEAN_STRONG.bat only if necessary.

## Output and limitations

Adjacent *_CLEAN_SHARP folder or cleaned PNG. Geometry and UV are retained; strong mode may lose detail. GLB can grow because old image bytes remain. Use PNG-only for very large GLB.


## Source and credits

Paweł Sołoducha / Pablo Salafurka, One Eye Closed (2026). Source archive: `OEC_Splat2Mesh_CLEAN_SHARP_v3_Blender53.zip`. See [original instructions](README_PL.txt) and the code for exact settings. The project was realised as part of a scholarship from the Polish Minister of Culture and National Heritage. The tool is available free of charge to anyone for their own work, learning and experimentation.
