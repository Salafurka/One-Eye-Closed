from pathlib import Path
import urllib.request

ROOT=Path(__file__).resolve().parent
TARGET=ROOT/"face_landmarker.task"
URL="https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
if TARGET.exists() and TARGET.stat().st_size > 100_000:
    print("Model AI jest juz pobrany.")
else:
    tmp=ROOT/"face_landmarker.download"
    try:
        print("Pobieram oficjalny model MediaPipe Face Landmarker...")
        urllib.request.urlretrieve(URL, tmp)
        if tmp.stat().st_size < 100_000:
            raise ValueError("Niepoprawny / pusty plik")
        tmp.replace(TARGET)
        print("OK: face_landmarker.task")
    except Exception as e:
        tmp.unlink(missing_ok=True)
        print("Blad pobierania:", e)
        raise SystemExit(1)
