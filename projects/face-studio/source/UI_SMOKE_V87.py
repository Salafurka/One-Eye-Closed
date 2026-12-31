"""Run under xvfb or on Windows to smoke-test the English v8.7 window and controls."""
import sys,types
from pathlib import Path
import tkinter as tk
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
try:import mediapipe
except ImportError:
    mp=types.ModuleType('mediapipe');tasks=types.ModuleType('mediapipe.tasks')
    task_python=types.ModuleType('mediapipe.tasks.python')
    vision=types.ModuleType('mediapipe.tasks.python.vision')
    mp.tasks=tasks;tasks.python=task_python;task_python.vision=vision
    for name,mod in [('mediapipe',mp),('mediapipe.tasks',tasks),('mediapipe.tasks.python',task_python),('mediapipe.tasks.python.vision',vision)]:
        sys.modules[name]=mod
import main
root=tk.Tk(); app=main.Studio(root)
root.update();root.update_idletasks()
assert set(app.settings_tabs)=={'CAMERA','ANALYSIS','VIDEO','AUDIO','OSC'}
assert 'STREAM INDIVIDUAL' in app.portraits_toggle_widget.cget('text')
assert app.portrait_width.get() and app.portrait_height.get()
assert len(app.portrait_overlay_slots)==50
app.open_portrait_overlays();root.update_idletasks()
assert app.portrait_window.winfo_exists()
app.portrait_window.destroy();app.portrait_window=None
app.settings_notebook.select(0)
root.update()
try:
    from PIL import ImageGrab
    ImageGrab.grab(bbox=(0,0,1660,920)).save(P/'_ui_preview_v87.png')
except Exception as e:print('Screenshot skipped:',e)
print('UI OK v8.7, five tabs, 50 independent overlay settings, size',app.portrait_width.get(),app.portrait_height.get())
# Do not persist test settings or overwrite previous user preferences.
app.speech.shutdown();app.osc.close();root.destroy()
