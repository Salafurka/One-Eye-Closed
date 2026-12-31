"""TouchDesigner: wklej funkcję do CHOP Execute DAT.

1. W FaceTrack Studio: OSC host = IP komputera TD, port = 9000.
2. OSC In CHOP w TD (port 9000), Select CHOP tylko 'speech_seq'.
3. Podłącz Select CHOP jako CHOP monitorowany przez CHOP Execute DAT.
4. Utwórz Audio File In CHOP o nazwie 'audiofilein_speech', połącz z Audio Device Out CHOP.
5. Zmień CAMERA_PC_IP na lokalne IP komputera z FaceTrack Studio.
6. W CHOP Execute DAT włącz Value Change.

Uwaga: to ODTWARZANIE kolejnych całych WAV, nie strumień na żywo.
"""
CAMERA_PC_IP = '192.168.1.105'  # ZMIEN NA IP FACETRACK STUDIO!
HTTP_PORT = 8765


def onValueChange(channel, sampleIndex, val, prev):
    if channel.name.split('/')[-1] != 'speech_seq':
        return
    if int(val) <= 0 or int(val) == int(prev):
        return
    player = op('audiofilein_speech')
    if player is None:
        debug('Brak Audio File In CHOP o nazwie audiofilein_speech')
        return
    player.par.playmode = 'sequential'
    player.par.file = f'http://{CAMERA_PC_IP}:{HTTP_PORT}/latest.wav?seq={int(val)}'
    player.par.reloadpulse.pulse()
    player.par.cuepulse.pulse()
    player.par.play = True
    return
