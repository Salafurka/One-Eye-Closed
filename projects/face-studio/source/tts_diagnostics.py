"""Standalone Windows SAPI5 synthesis diagnosis, independent of camera, UI and RTSP."""
import io
import os
from pathlib import Path
import time
import wave

HERE = Path(__file__).resolve().parent
LOGS = HERE / 'rtsp_runtime' / 'logs'
LOGS.mkdir(parents=True, exist_ok=True)


def diagnose():
    lines=[]
    def report(msg):
        print(msg, flush=True)
        lines.append(str(msg))
        (LOGS/'tts_diagnosis.txt').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    report('FaceTrack Studio v8 | Voice diagnostic')
    report('Windows SAPI5 + PortAudio test | generated at '+time.strftime('%Y-%m-%d %H:%M:%S'))
    if os.name != 'nt':
        report('Brak Windows SAPI5, można uruchomić tylko na Windows.')
        return
    try:
        import pythoncom
        from win32com.client import Dispatch
    except ImportError as exc:
        report('Brak pywin32: '+str(exc))
        return
    try:
        import sounddevice as sd
        report('Default speakers: '+repr(sd.default.device))
        for i, dev in enumerate(sd.query_devices()):
            if dev['max_output_channels']:
                report('SPEAKER %d: %s' % (i, dev['name']))
    except Exception as exc:
        report('PortAudio/sounddevice error: '+str(exc))
    pythoncom.CoInitialize()
    try:
        voice = Dispatch('SAPI.SpVoice')
        available = voice.GetVoices()
        report('Liczba SAPI5 voices: '+str(available.Count))
        for i in range(available.Count):
            report('VOICE %d: %s' % (i, available.Item(i).GetDescription()))
        if available.Count == 0:
            report('Brak glosow SAPI5. Zainstaluj glos Windows SAPI5, a nie tylko OneCore.')
            return
        output=LOGS/'tts_test.wav'
        stream=Dispatch('SAPI.SpFileStream')
        stream.Open(str(output),3,False)
        old=voice.AudioOutputStream
        try:
            voice.AudioOutputStream=stream
            voice.Rate=0
            voice.Volume=90
            voice.Speak('To jest test FaceTrack Studio by Salafurka. Czy słychać ten głos?',0)
        finally:
            voice.AudioOutputStream=old
            stream.Close()
        with wave.open(str(output),'rb') as w:
            count=w.getnframes()
            rate=w.getframerate()
            frames=w.readframes(count)
        report('WAV: %s; samples=%s; sample rate=%s; nonzero=%s' % (output,count,rate,any(frames)))
        if not any(frames):
            report('BŁĄD: SAPI5 wygenerowało zerowy WAV.')
        else:
            report('Odtwórz ręcznie tts_test.wav. Jeżeli słychać, błąd dotyczy wyjścia PortAudio lub RTSP.')
    except Exception as exc:
        report('SAPI5 ERROR: '+repr(exc))
    finally:
        pythoncom.CoUninitialize()
    return lines


if __name__=='__main__':
    try: diagnose()
    finally:
        print('Raport zapisany w:', LOGS/'tts_diagnosis.txt')
