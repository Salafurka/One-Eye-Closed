FaceTrack Studio v9.1.2 - Python/Tkinter installer fix 01

1. Extract these three files directly to the existing v9.1.2 folder (next to START.bat, main.py).
2. Confirm replacing install_windows.ps1.
3. Run FIX_PYTHON_INSTALL.bat.
4. If Python setup opens: Modify > enable tcl/tk and IDLE and pip > Next > Install. If both already enabled, use Repair. For a fresh install use Install Now. Do not uninstall Python.
5. Wait for the app installer to finish. If it requests a restart, restart and run FIX_PYTHON_INSTALL.bat again.
6. Run START.bat after SUCCESS (or CORE READY; YOLO FAILED).

This patch detects the previous v9.0 Python location, the v9.1.2 location, standard Python and registered Python locations. It probes actual Tcl runtime. It preserves app files/settings, existing models and dependency separation. No change to OSC/RTSP. If it fails send install.log plus python_modify.log or python_setup.log (if created).

This installer code has been reviewed but not executed on Windows in this environment.
