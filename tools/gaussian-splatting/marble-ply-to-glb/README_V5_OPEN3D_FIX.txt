V5 OPEN3D 0.20 FIX

- Python 3.13 + Open3D 0.20.0 supported.
- Removed the old blocking one-frame synthetic TSDF self-check.
- Real multiview + TSDF reconstruction is still used.
- No Tkinter required.
- Auto-scans INPUT recursively, then application folder as fallback.
- Inputs: matching Land_N.zip + Land_N.ply.
- Outputs: each Land_N.glb plus ALL_LANDS_scene.glb.

IMPORTANT: unpack V5 to a NEW folder. Do not overwrite the old V3 folder.
