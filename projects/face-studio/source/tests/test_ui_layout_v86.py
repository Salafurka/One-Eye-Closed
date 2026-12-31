"""Checks for the v8.6 settings layout regression (clipped portrait toggle)."""
from pathlib import Path
import ast

MAIN=(Path(__file__).resolve().parents[1]/'main.py').read_text(encoding='utf8')
TREE=ast.parse(MAIN)

def test_all_five_navigation_tabs():
    for name in ('CAMERA','ANALYSIS','VIDEO','AUDIO','OSC'):
        assert f"page('{name}')" in MAIN

def test_portrait_toggle_is_explicit_and_near_top_of_video():
    assert "self.portraits_toggle_widget=self.chk(" in MAIN
    assert 'STREAM INDIVIDUAL PORTRAITS /person1 ... /person50' in MAIN
    i=MAIN.index('self.portraits_toggle_widget=self.chk(')
    assert i < MAIN.index("self.heading(video,'STREAM QUALITY / PORT')")

def test_labels_and_checkboxes_wrap_and_align_left():
    for method in ('def heading(', 'def txt(', 'def status_label(', 'def chk('):
        start=MAIN.index(method)
        snippet=MAIN[start:start+850]
        assert "justify='left'" in snippet
        assert "anchor='w'" in snippet
        assert 'wraplength=' in snippet

def test_common_start_stop_controls_outside_tab_pages():
    assert "buttons=tk.Frame(controls,bg=C_PANEL)" in MAIN
    assert "self.settings_notebook.select(3)" in MAIN

def test_mousewheel_scrolling_for_tabs_and_osc():
    assert 'def on_mousewheel(self,event):' in MAIN
    assert "self.root.bind_all('<MouseWheel>'" in MAIN
