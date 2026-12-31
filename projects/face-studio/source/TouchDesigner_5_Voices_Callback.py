"""FaceTrack Studio v7 — by Salafurka: 5 niezależnych ścieżek WAV w TouchDesigner.

UŻYCIE:
1. OSC In CHOP UDP 9000 -> Select CHOP (kanały voice1_speech_seq ... voice5_speech_seq).
2. Select CHOP -> CHOP Execute DAT, włącz Value Change i wklej TEN KOD.
3. Dodaj pięć Audio File In CHOP: audio_voice1 ... audio_voice5.
4. Wyjścia pięciu CHOP zsumuj Math CHOP (Combine CHOPs = Add), dalej Audio Device Out CHOP.
5. Zmień FACE_TRACK_IP na IP komputera FaceTrack. Router/firewall: TCP 8765 oraz UDP 9000.
6. Każdy głos ma własną opcję 'Wyślij WAV' i 'Wysyłaj ten głos do TD'.

OSC In DAT UDP 9001 odbiera dodatkowo teksty /voice1_speech_text ... /voice5_speech_text.
"""
import re

FACE_TRACK_IP = '192.168.1.105'  # ZMIEN NA IP KOMPUTERA Z FACETRACK
HTTP_PORT = 8765


def onValueChange(channel, sampleIndex, val, prev):
    # Depending on OSC In CHOP's naming, remove any leading '/' or namespace.
    name = channel.name.rsplit('/', 1)[-1]
    match = re.fullmatch(r'voice([1-5])_speech_seq', name)
    if match is None:
        return
    sequence = int(val)
    if sequence <= 0 or sequence == int(prev):
        return
    number = int(match.group(1))
    player = op('audio_voice' + str(number))
    if player is None:
        debug('Brak Audio File In CHOP: audio_voice' + str(number))
        return
    url = f'http://{FACE_TRACK_IP}:{HTTP_PORT}/voice{number}/{sequence}.wav'
    player.par.file = url
    player.par.reloadpulse.pulse()
    player.par.cuepulse.pulse()
    player.par.play = True
    return
