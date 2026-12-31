# Open Creative Toolkit

[Polski](README.pl.md)

Production tools developed for One Eye Closed, available free of charge to anyone for their own work, learning and experimentation. Experimental tools; runtime not re-tested for this documentation update. Third-party dependencies retain their respective licences.

## Gaussian Splatting

- [Gaussian Splat PLY Optimizer v1](gaussian-splatting/gaussian-splat-ply-optimizer/README.md) - Reduces the number of Gaussian splats without converting to mesh.
- [Marble ZIP + PLY to GLB v6 Full Surface](gaussian-splatting/marble-ply-to-glb/README.md) - Experimental mesh reconstruction from Marble PLY and ZIP scene metadata; inverse scene transform aligns lands.
- [Splat2Mesh HQ8K Flexible Detail v3](gaussian-splatting/splat2mesh-hq8k/README.md) - Converts original Gaussian PLY to textured GLB; geometry profiles and independent colour sampling.
- [Splat2Mesh Clean Sharp v3](gaussian-splatting/splat2mesh-clean-sharp/README.md) - Removes texture speckles and sharpens existing GLB or PNG; does not reconstruct mesh.

## GLB / VR Optimization

- [GLB Smart Real Reduction v6](glb-optimization/glb-smart-reduction/README.md) - Reduces GLB storage and, when feasible, triangle count with quantization and heuristic surface checks.
- [Land VR Optimizer v7 Fast Bake](glb-optimization/land-vr-optimizer/README.md) - Voxel remesh, smoothing and planar cleanup, new UV and selected-to-active BaseColor bake.

## Archive / Archiwum

- [Splat2Mesh HQ8K v2 (legacy)](gaussian-splatting/archive/splat2mesh-hq8k-v2/README.md) - Earlier reconstruction and colour-baking engine; rebuild or rebake existing geometry.
- [Splat2Mesh HQ8K Batch Multiple PLY (legacy)](gaussian-splatting/archive/splat2mesh-hq8k-batch/README.md) - Batch wrapper of the v2 engine; sequential conversion and reports.
