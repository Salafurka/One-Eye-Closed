"""Minimal headless Tk smoke test when MediaPipe is not installed on build machine."""
import sys, types
from pathlib import Path
import tkinter as tk

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
try:
    import mediapipe
except ImportError:
    mp=types.ModuleType('mediapipe'); tasks=types.ModuleType('mediapipe.tasks')
    task_python=types.ModuleType('mediapipe.tasks.python'); vision=types.ModuleType('mediapipe.tasks.python.vision')
    mp.tasks=tasks; tasks.python=task_python; task_python.vision=vision
    for name,module in [('mediapipe',mp),('mediapipe.tasks',tasks),
                        ('mediapipe.tasks.python',task_python),('mediapipe.tasks.python.vision',vision)]:
        sys.modules[name]=module
import main

root=tk.Tk()
app=main.Studio(root)
root.update_idletasks()
assert set(app.settings_tabs)=={'KAMERA','ANALIZA','VIDEO','AUDIO','OSC'}
assert app.settings_notebook.tab(app.settings_notebook.select(),'text')=='VIDEO'
assert app.portraits_toggle_widget.cget('wraplength')>=300
assert 'PORTRETY' in app.portraits_toggle_widget.cget('text')
assert app.portraits_toggle_widget.winfo_viewable()
print('UI ready, video tab selected. Sidebar:',app.settings_notebook.winfo_width(), 'px')
print('Portrait checkbox:', app.portraits_toggle_widget.cget('text'))
root.update()
try:
    from PIL import ImageGrab
    img=ImageGrab.grab(bbox=(0,0,1660,920))
    img.save(HERE/'_ui_preview_v86.png')
except Exception as exc:
    print('Screenshot unavailable:',exc)
app.speech.shutdown();app.osc.close();root.destroy()
