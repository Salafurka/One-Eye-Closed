# FaceTrack Studio v9.1.2 – by Salafurka | NEW PC / Only Spoken Text

To aktualizacja oryginalnej wersji v9.1.1, nie zamiennik z interfejsem webowym.

## Nowy PC (Windows 10/11 x64)
1. Rozpakuj cały ZIP do zapisywalnego folderu, np. C:\FaceTrack_Studio. Nie uruchamiaj plików z wnętrza ZIP.
2. Uruchom INSTALL.bat. Internet wymagany. Zaakceptuj UAC dla Microsoft Visual C++ x64.
3. Instalator wykorzysta działającego Pythona 3.11 x64 lub pobierze oficjalny 3.11.9 do prywatnego katalogu. Nie zmienia PATH. Tworzy `.venv` i `.venv_yolo` niezależnie.
4. Pobierze MediaPipe, model twarzy, FFmpeg, MediaMTX, PyTorch CPU, YOLO i dwie podstawowe wagi (detekcja i pose). Sprawdza importy, model i operatory PyTorch. Jeśli Windows żąda restartu, uruchom INSTALL ponownie po restarcie.
5. Po SUCCESS uruchom START.bat. W razie CORE READY; YOLO FAILED możesz uruchomić FaceTrack bez YOLO, a później INSTALUJ_YOLO.bat. Status w aplikacji informuje o błędzie YOLO; twarze nadal są analizowane.
6. Opcjonalnie INSTALUJ_YOLO_GPU.bat dla NVIDIA z kompatybilnym sterownikiem i CUDA 12.4 (np. RTX 30/40). Instaluje osobny wariant PyTorch; pobieranie może być duże. RTX 50 nie jest obsługiwany przez ten wariant CUDA. W razie problemów wróć do INSTALUJ_YOLO.bat (CPU).
7. Głosy SAPI5 pochodzą z Windows; doinstaluj polski głos w ustawieniach języka Windows, jeśli go brakuje. Dostępność konkretnych głosów zależy od systemu.

## Migracja z v9.1.1
Zamknij starą aplikację. Rozpakuj do nowego folderu. Możesz skopiować `settings.json`, `face_landmarker.task`, folder `models`, pliki `yolo11*.pt` (tylko z zaufanego źródła), `rtsp_runtime/mediamtx.exe` ze starej wersji. NIE kopiuj `.venv` ani `.venv_yolo` między komputerami. Uruchom INSTALL. Nie używaj wcześniejszych poprawek dla innego FaceTrack v9.0.

## TouchDesigner (bez zmiany adresów)
- OSC In CHOP: UDP 9000.
- OSC In DAT: UDP 9001. Tylko `/voice1_speech_text` ... `/voice15_speech_text` podczas wypowiedzi; bez idle, pustych tekstów i duplikatów. Callback: TouchDesigner_Live_15_Voices_Callback.py.
- Video Stream In TOP: rtsp://127.0.0.1:8555/facetrack, /portraits, /person1 ... /person50 (włącz odpowiednie opcje w VIDEO).
- Audio Stream In CHOP: rtsp://127.0.0.1:8554/voice1 ... /voice15. Domyślnie kodowanych jest 5 strumieni; zwiększ limit w AUDIO, aby odbierać wszystkie 15.
- HTTP WAV: 8765 (jak wcześniej). Jeżeli TD działa na drugim PC, zastąp 127.0.0.1 adresem IP PC z FaceTrack. Zezwól na dostęp sieciowy tylko w zaufanej sieci. W aplikacji ustaw OSC host na adres TD.
- TEST_TEXT_OSC.bat umożliwia test napisów. Tekst jest wysyłany przy rozpoczęciu odtwarzania, nie słowo po słowie.

## Diagnostyka
INSTALL_CORE_ONLY.bat – tylko podstawowa aplikacja i RTSP.
REPAIR_ALL.bat – tworzy świeże środowiska i zachowuje stare jako .backup; nie usuwa modeli ani settings.json.
DIAGNOZA.bat – sprawdza oba środowiska. W razie problemu podeślij install.log; dla YOLO także logs/yolo_worker.log.

Starsze README opisują wcześniejsze wersje, zwłaszcza stare instalatory. Instrukcja w tym pliku ma pierwszeństwo. Kod TTS, RTSP i mapowanie OSC zachowane. Testy automatyczne wykonano na Linuxie, nie na docelowym Windows; kamery, SAPI i rzeczywiste połączenie TD wymagają testu na PC.
