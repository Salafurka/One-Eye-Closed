# FaceTrack Studio v9.1.1 — Text only / bez idle

OSC In DAT na porcie UDP 9001 otrzymuje teraz tylko teksty wypowiedzi:
- `/voice1_speech_text "..."`
- ...
- `/voice15_speech_text "..."`

Nie są już wysyłane `voiceN_speech_state`, `idle`, `speaking`, puste `voiceN_speech_text ""` ani duplikat `speech_text` dla głosu 1.

Tekst jest emitowany przy rozpoczęciu odtwarzania gotowego dźwięku. To całe zdanie, nie strumień słów. Przy zatrzymaniu wypowiedzi nie wysyła się osobnego eventu końca na 9001. W OSC In DAT historia zawiera tylko kolejne wypowiadane zdania. Dane liczbowe o stanie mowy nadal są dostępne w OSC In CHOP (9000).

## Instalacja

1. Zamknij FaceTrack v9.1.
2. Z aktualizacji skopiuj `speech_engine.py` do folderu aplikacji, nadpisując plik. Zachowaj `.venv` i `settings.json`.
3. Uruchom `START.bat`.
4. W TouchDesigner otwórz OSC In DAT na porcie 9001. Wyczyść wcześniejsze wiadomości `idle` lub usuń i dodaj ten DAT ponownie. Nowe wiadomości będą tylko tekstowe.
5. Dla czystej tabeli 15 głosów utwórz Text DAT, wklej `TouchDesigner_Live_15_Voices_Callback.py`, w OSC In DAT wskaż go jako `Callbacks DAT`.
6. `live_voice_table` pokazuje ostatnią wypowiedź każdego głosu, `spoken_history` zapisuje 100 ostatnich wypowiedzi chronologicznie. Obie tabele zawierają TYLKO teksty i nazwy głosów.
7. `TEST_TEXT_OSC.bat` pozwala sprawdzić dwa komunikaty testowe bez kamery.

## Własność działania

W tablicy ostatnia wypowiedź pozostaje widoczna po jej zakończeniu do czasu następnej wiadomości. Dzięki temu na porcie 9001 nie trzeba wysyłać pustych tekstów ani statusu idle. Jeśli chcesz wygaszania tekstu dokładnie po zakończeniu dźwięku, wymaga to osobnej logiki czasowej lub kanału pomocniczego, którego nie pokazuje się w DAT.
