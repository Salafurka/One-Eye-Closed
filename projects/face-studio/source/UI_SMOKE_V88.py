"""Headless UI smoke test (use xvfb-run on Linux or run natively on Windows)."""
import sys, types, tkinter as tk
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
try:import mediapipe
except ImportError:
    mp=types.ModuleType('mediapipe');tasks=types.ModuleType('mediapipe.tasks')
    task_python=types.ModuleType('mediapipe.tasks.python');vision=types.ModuleType('mediapipe.tasks.python.vision')
    mp.tasks=tasks;tasks.python=task_python;task_python.vision=vision
    for name,mod in [('mediapipe',mp),('mediapipe.tasks',tasks),('mediapipe.tasks.python',task_python),('mediapipe.tasks.python.vision',vision)]:sys.modules[name]=mod
import main
root=tk.Tk();studio=main.Studio(root)
try:
    root.update();root.update_idletasks()
    assert studio.root.title().startswith('FaceTrack Studio v8.8')
    assert len(studio.portrait_overlay_slots)==50
    assert 'blob_fill' in studio.portrait_overlay_slots['50']
    assert studio.style_vars['blob_opacity'].get()=='27'
    studio.open_portrait_overlays()
    root.update();root.update_idletasks()
    assert studio.portrait_window.winfo_exists()
    assert studio.portrait_blob_opacity['25']=='Global'
    print('UI OK: global 0-100% opacity slider, 50 independent blob toggles and per-slot opacity')
finally:
    studio.speech.shutdown();studio.osc.close();root.destroy()
