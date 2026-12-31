"""Fifteen independent SAPI5 narrators; local PCM + per-voice OSC/WAV/RTSP.

Speech describes *visible cues*, not inferred psychological states. Nothing captures
other desktop windows. HTTP is unauthenticated and intended only for trusted LANs.
"""
from __future__ import annotations

import io
import json
import os
from pathlib import Path
import queue
import shutil
import threading
import time
import wave
from copy import deepcopy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from xml.sax.saxutils import escape as xml_escape

from vision_utils import COCO_CLASSES, COCO_LABEL_PL, FEATURES_PL, EXPRESSION_RANK, EXPRESSIONS
from voice_assignment import VoiceAssigner
from audio_rtsp import RTSPAudioServer

VOICE_COUNT = 15
GENDER_FREE_DEFAULT = 'Kobiecy (automatycznie)'
SYSTEM_DEFAULT = 'Systemowy (domyslny)'
DEFAULT_DEVICE = 'Domyślne urządzenie Windows'


def available_audio_devices():
    try:
        import sounddevice as sd
        choices=[DEFAULT_DEVICE]
        for index, dev in enumerate(sd.query_devices()):
            if dev.get('max_output_channels', 0) >= 1:
                choices.append(f"{index}: {dev['name']}")
        return choices
    except Exception:
        return [DEFAULT_DEVICE]



def installed_voices():
    if os.name != 'nt':
        return []
    try:
        import pythoncom
        from win32com.client import Dispatch
        pythoncom.CoInitialize()
        try:
            engine = Dispatch('SAPI.SpVoice')
            tokens = engine.GetVoices()
            return [tokens.Item(i).GetDescription() for i in range(tokens.Count)]
        finally:
            pythoncom.CoUninitialize()
    except Exception:
        return []


def select_voice(engine, choice):
    tokens = engine.GetVoices()
    voices = [tokens.Item(i) for i in range(tokens.Count)]
    if choice == SYSTEM_DEFAULT:
        return None
    for voice in voices:
        if voice.GetDescription() == choice:
            return voice
    if choice == GENDER_FREE_DEFAULT:
        candidates = []
        for voice in voices:
            try:
                gender = str(voice.GetAttribute('Gender')).lower()
            except Exception:
                gender = ''
            try:
                language = str(voice.GetAttribute('Language')).lower()
            except Exception:
                language = ''
            if 'female' in gender or 'kobieta' in gender:
                polish = ('415' in language or 'polish' in voice.GetDescription().lower()
                          or 'polski' in voice.GetDescription().lower())
                candidates.append((0 if polish else 1, voice))
        if candidates:
            return sorted(candidates, key=lambda pair: pair[0])[0][1]
        # Windows may expose only modern OneCore voices, not legacy SAPI5.
        # Never silence the app just because a female SAPI voice is unavailable.
        return voices[0] if voices else None
    return None


def polish_count(value, one, many, five):
    n = int(value)
    if n == 1:
        return f'{n} {one}'
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return f'{n} {many}'
    return f'{n} {five}'


def narration(global_data, faces, counts, options):
    parts = []
    if options.get('count', True):
        parts.append('W kadrze: ' + polish_count(global_data.get('people_count', 0), 'osoba', 'osoby', 'osób') + '.')
        if global_data.get('face_count', 0) > 0:
            parts.append('Wykryte twarze: ' + str(global_data['face_count']) + '.')
    if options.get('expressions', True) and faces:
        for i, d in enumerate(faces[:int(options.get('speech_max_faces', 3))], 1):
            scores = d.get('features', {})
            candidates = [(key, value) for key, value in scores.items()
                          if key in EXPRESSION_RANK and value >= float(options.get('threshold', .35))]
            candidates.sort(key=lambda item: item[1], reverse=True)
            if candidates:
                labels = ', '.join(f'{FEATURES_PL.get(key, key)} {round(score * 100)} procent'
                                   for key, score in candidates[:2])
                parts.append(f'Twarz {i}: {labels}.')
            else:
                parts.append(f'Twarz {i}: mimika neutralna lub niejednoznaczna.')
    if options.get('objects', True):
        objects = [(cid, int(n)) for cid, n in counts.items() if int(n) > 0 and cid != 0]
        objects.sort(key=lambda item: item[1], reverse=True)
        if objects:
            labels = [f'{COCO_LABEL_PL.get(cid, COCO_CLASSES[cid])}: {num}'
                      for cid, num in objects[:int(options.get('speech_max_objects', 5))]]
            parts.append('Obiekty: ' + ', '.join(labels) + '.')
    if options.get('contact', True):
        if global_data.get('possible_contact'):
            parts.append('Możliwy kontakt między osobami.')
        elif global_data.get('people_close'):
            parts.append('Osoby są blisko siebie.')
    return ' '.join(parts).strip() or 'Brak danych do odczytu.'


def personal_narration(lease, global_data, counts, options):
    """Narrate only the assigned face, never all other faces as in manual mode."""
    label = f'Osoba numer {lease["slot"]}'
    parts = []
    if options.get('count', True):
        parts.append(label + ' jest w kadrze.')
    if options.get('expressions', True):
        face = lease.get('face')
        if face:
            scores = face.get('features', {})
            matches = [(k, float(scores.get(k, 0))) for k in EXPRESSION_RANK
                       if float(scores.get(k, 0)) >= options.get('threshold', .35)]
            matches.sort(key=lambda x: x[1], reverse=True)
            if matches:
                snippets = [f'{FEATURES_PL.get(k,k)} {int(100*v)} procent'
                            for k,v in matches[:2]]
                parts.append(label + ': ' + ', '.join(snippets) + '.')
            else:
                parts.append(label + ': mimika neutralna lub niejednoznaczna.')
        else:
            parts.append(label + ': twarz niewidoczna, brak oceny mimiki.')
    if options.get('objects', False):
        objects = sorted([(cid,int(n)) for cid,n in counts.items() if int(n)>0 and cid != 0],
                         key=lambda pair:pair[1], reverse=True)
        if objects:
            parts.append('W całym kadrze wykryto: ' + ', '.join(
                f'{COCO_LABEL_PL.get(cid, COCO_CLASSES[cid])}: {n}' for cid,n in objects[:3])+'.')
    if options.get('contact', False) and lease.get('person_id'):
        pid = lease['person_id']
        if global_data.get('possible_contact') and pid in (
                global_data.get('contact_person_a'), global_data.get('contact_person_b')):
            parts.append('Możliwy kontakt tej osoby z inną osobą.')
        elif global_data.get('people_close') and pid in (
                global_data.get('close_person_a'), global_data.get('close_person_b')):
            parts.append('Ta osoba znajduje się blisko innej osoby.')
    return ' '.join(parts).strip()


def default_voice(index):
    """One-based index; pitch and speed vary without requiring five installed SAPI voices."""
    return {
        'enabled': index == 1, 'send_to_td': True, 'send_audio': True,
        'send_text': True, 'local_audio': True, 'on_change': False,
        'voice': GENDER_FREE_DEFAULT if index == 1 else SYSTEM_DEFAULT,
        'rate': [0, -2, 2, -3, 3, -4, 4, -1, 1, 5, -5, 6, -6, 2, -2][index - 1],
        'pitch': [-2, -5, 3, 0, 5, 1, -1, 4, -4, 0, 2, -2, 3, -6, 6][index - 1],
        'volume': 85, 'interval': [5, 7, 6, 8, 9][(index - 1) % 5],
        'threshold': .35, 'count': index in (1, 4),
        'expressions': index in (1, 2, 5),
        'objects': index in (1, 3), 'contact': index in (1, 5),
    }


def validate_voice(options):
    """Normalize validated values and prevent invalid controls crashing workers."""
    d = dict(options)
    for name in ('rate', 'pitch', 'volume', 'interval', 'threshold'):
        d[name] = float(d[name])
    if not -10 <= d['rate'] <= 10:
        raise ValueError('Szybkość głosu musi być od -10 do +10.')
    if not -10 <= d['pitch'] <= 10:
        raise ValueError('Barwa / pitch musi być od -10 do +10.')
    if not 0 <= d['volume'] <= 100:
        raise ValueError('Głośność musi być od 0 do 100.')
    if not 1 <= d['interval'] <= 300:
        raise ValueError('Odstęp wypowiedzi musi być od 1 do 300 sekund.')
    if not .1 <= d['threshold'] <= .9:
        raise ValueError('Próg ekspresji musi być od 0.1 do 0.9.')
    for name in ('rate', 'pitch', 'volume'):
        d[name] = int(d[name])
    d['voice'] = str(d['voice'])
    return d


def sapi_markup(message, pitch):
    # SAPI5 XML; XML must be explicitly enabled by SVSFIsXML = 8.
    # XML escaping prevents detected text from becoming markup.
    return f'<pitch absmiddle="{int(pitch)}">{xml_escape(str(message))}</pitch>'


class LocalMixer:
    """ONE stereo PortAudio stream mixes independent voices, avoiding stream contention."""
    def __init__(self):
        self.lock = threading.RLock()
        self.tracks = {}
        self.stream = None
        self.error = ''
        self.samplerate = 44100
        self.device = None

    def _prepare_pcm(self, raw):
        import numpy as np
        with wave.open(io.BytesIO(raw), 'rb') as wav:
            width = wav.getsampwidth()
            channels = wav.getnchannels()
            rate = wav.getframerate()
            pcm = wav.readframes(wav.getnframes())
        if width == 2:
            a = np.frombuffer(pcm, dtype='<i2').astype('float32') / 32768.0
        elif width == 1:
            a = (np.frombuffer(pcm, dtype='uint8').astype('float32') - 128) / 128.0
        elif width == 4:
            a = np.frombuffer(pcm, dtype='<i4').astype('float32') / 2147483648.0
        else:
            raise RuntimeError('Niewspierana rozdzielczość PCM: ' + str(width))
        a = a.reshape(-1, channels)
        if channels == 1:
            a = np.repeat(a, 2, axis=1)
        elif channels > 2:
            a = a[:, :2]
        if rate != self.samplerate and len(a):
            target_len = max(1, round(len(a) * self.samplerate / rate))
            old = np.linspace(0, 1, len(a), dtype='float32')
            new = np.linspace(0, 1, target_len, dtype='float32')
            a = np.column_stack((np.interp(new, old, a[:, 0]),
                                 np.interp(new, old, a[:, 1]))).astype('float32')
        return a

    def _callback(self, outdata, frames, timing, status):
        import numpy as np
        outdata.fill(0)
        with self.lock:
            track_count = max(1, len(self.tracks))
            for voice_id, (samples, pos) in list(self.tracks.items()):
                n = min(frames, len(samples) - pos)
                if n > 0:
                    outdata[:n, :] += samples[pos:pos+n, :] / track_count
                pos += n
                if pos >= len(samples):
                    self.tracks.pop(voice_id, None)
                else:
                    self.tracks[voice_id] = (samples, pos)
        np.clip(outdata, -1, 1, out=outdata)

    def select_device(self, choice):
        newdevice=None
        if choice and choice != DEFAULT_DEVICE:
            try: newdevice=int(str(choice).split(':', 1)[0])
            except ValueError: raise ValueError('Niepoprawne urządzenie audio: '+str(choice))
        with self.lock:
            if newdevice == self.device:
                return
            # Never join/close an audio stream while holding the callback lock.
            old_stream=self.stream
            self.stream=None
            self.tracks.clear()
            self.device=newdevice
        if old_stream is not None:
            old_stream.stop()
            old_stream.close()

    def play(self, voice_id, raw):
        import sounddevice as sd
        samples = self._prepare_pcm(raw)
        with self.lock:
            if self.stream is None:
                self.stream = sd.OutputStream(samplerate=self.samplerate, channels=2,
                                              dtype='float32', callback=self._callback,
                                              blocksize=1024, device=self.device)
                try:
                    self.stream.start()
                except Exception:
                    self.stream.close()
                    self.stream = None
                    raise
            self.tracks[voice_id] = (samples, 0)

    def stop(self, voice_id=None):
        with self.lock:
            if voice_id is None:
                self.tracks.clear()
            else:
                self.tracks.pop(voice_id, None)

    def close(self):
        self.stop()
        with self.lock:
            old=self.stream
            self.stream=None
        if old is not None:
            old.stop()
            old.close()


class VoiceState:
    def __init__(self, index, folder):
        self.index = index
        self.folder = folder / f'voice{index}'
        self.folder.mkdir(parents=True, exist_ok=True)
        self.jobs = queue.Queue(maxsize=1)
        self.seq = 0
        self.text = ''
        self.playing = False
        self.duration = 0.0
        self.last_time = -1e9
        self.last_text = ''
        self.last_signature = None
        self.last_reaction_at = -1e9
        self.pending_signature = None
        self.play_generation = 0
        self.session = 0
        self.assigned = False
        self.present = False
        self.person_id = 0
        self.face_id = 0
        self.x = 0.0
        self.y = 0.0


class SpeechService:
    """Fifteen concurrent COM workers with newest-event scheduling."""
    def __init__(self, app, folder):
        self.app = app
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        self.dead = threading.Event()
        self.enabled = False
        self.status = 'TTS wyłączony'
        self.options = {'voices': [default_voice(i) for i in range(1, VOICE_COUNT + 1)],
                        'http_port': 8765, 'text_port': 9001, 'auto_assign': False,
                        'fast_reactions': True, 'reaction_cooldown': .65,
                        'rtsp_enabled': True, 'rtsp_port': 8554, 'rtsp_streams': 5,
                        'audio_device': DEFAULT_DEVICE}
        self.voices = [VoiceState(i, self.folder) for i in range(1, VOICE_COUNT + 1)]
        self.mixer = LocalMixer()
        self.rtsp = RTSPAudioServer(Path(__file__).resolve().parent)
        self.rtsp_error = ''
        self.assigner = VoiceAssigner(hold_seconds=2.0, slots=VOICE_COUNT)
        self.auto_assignments = {}
        self.last_auto_osc = -1e9
        self.last_auto_count = -1
        self.http = None
        self.port = 8765
        self.workers = [threading.Thread(target=self._loop, args=(st,), daemon=True,
                                         name=f'FaceTrack SAPI voice{st.index}') for st in self.voices]
        for worker in self.workers:
            worker.start()

    def configure(self, options):
        copied = deepcopy(options)
        copied['voices'] = [validate_voice(x) for x in copied['voices']]
        if not 1 <= len(copied['voices']) <= VOICE_COUNT:
            raise ValueError('Use between 1 and 15 voice configurations.')
        while len(copied['voices']) < VOICE_COUNT:
            copied['voices'].append(validate_voice(default_voice(len(copied['voices'])+1)))
        for k in ('http_port', 'text_port'):
            copied[k] = int(copied[k])
            if not 1 <= copied[k] <= 65535:
                raise ValueError('Niepoprawny port: ' + k)
        if copied['text_port'] == int(self.app.osc.port):
            raise ValueError('Port tekstowy OSC musi być inny niż port OSC In CHOP.')
        copied['fast_reactions'] = bool(copied.get('fast_reactions', True))
        copied['reaction_cooldown'] = float(copied.get('reaction_cooldown', .65))
        if not .2 <= copied['reaction_cooldown'] <= 5:
            raise ValueError('Reaction cooldown must be 0.2..5 seconds')
        copied['auto_assign'] = bool(copied.get('auto_assign', False))
        copied['audio_device'] = str(copied.get('audio_device', DEFAULT_DEVICE))
        self.mixer.select_device(copied['audio_device'])
        copied['rtsp_enabled'] = bool(copied.get('rtsp_enabled', True))
        copied['rtsp_port'] = int(copied.get('rtsp_port', 8554))
        copied['rtsp_streams'] = int(copied.get('rtsp_streams', 5))
        if not 1 <= copied['rtsp_streams'] <= VOICE_COUNT:
            raise ValueError('RTSP stream count must be between 1 and 15')
        if not 1 <= copied['rtsp_port'] <= 65535:
            raise ValueError('Niepoprawny port RTSP')
        muted = []
        with self.lock:
            old = self.options
            if copied['auto_assign'] != old.get('auto_assign', False):
                self.assigner.reset()
                self.auto_assignments = {}
                self.last_auto_count = -1
                self.last_auto_osc = -1e9
                for state in self.voices:
                    self._reset_assignment(state)
                    state.play_generation += 1
                    state.playing = False
                    self._clear_queue(state)
                    self.mixer.stop(state.index)
                    self.rtsp.mute(state.index)
            self.options = copied
            for i, state in enumerate(self.voices):
                current = copied['voices'][i]
                before = old['voices'][i]
                if not current['enabled']:
                    self._reset_assignment(state)
                    state.playing = False
                    state.play_generation += 1
                    self.mixer.stop(state.index)
                    self.rtsp.mute(state.index)
                    self._clear_queue(state)
                if (before['enabled'] and not current['enabled'] or
                        before['send_to_td'] and not current['send_to_td']):
                    muted.append((state.index, dict(before)))
            self.status = f'TTS: 15 głosów · HTTP {copied["http_port"]}'
        for index, previous_conf in muted:
            if previous_conf.get('send_to_td'):
                self._emit_caption(index, '', previous_conf, status='idle')
                self.app.send_speech_value(f'voice{index}_speech_playing',0)
                self.app.send_speech_value(f'voice{index}_speech_active',0)
                if index==1:
                    self.app.send_speech_value('speech_playing',0)
                    self.app.send_speech_value('speech_active',0)
        if self.enabled and self.port != copied['http_port']:
            self._start_http(copied['http_port'])
        if self.enabled:
            self._configure_rtsp()
        return True

    @staticmethod
    def _clear_queue(state):
        while True:
            try:
                state.jobs.get_nowait()
            except queue.Empty:
                return

    def _configure_rtsp(self):
        with self.lock:
            enabled = self.enabled and self.options.get('rtsp_enabled', True)
            port = self.options.get('rtsp_port', 8554)
            stream_count = self.options.get('rtsp_streams', 5)
        if not enabled:
            self.rtsp.stop()
            self.rtsp_error = ''
            return
        try:
            self.rtsp.start(port, stream_count=stream_count)
            self.rtsp_error = ''
        except (RuntimeError, ValueError, OSError) as exc:
            self.rtsp_error = str(exc)
            # TTS/local WAV must continue even when optional RTSP is not installed.
            self.app.events.put(('rtsp_error', self.rtsp_error))

    def turn_on(self):
        if os.name != 'nt':
            self.status = 'TTS wymaga Windows SAPI5.'
            self.app.events.put(('speech_error', self.status))
            return False
        try:
            import pythoncom  # noqa
            import win32com.client  # noqa
        except ImportError:
            self.status = 'Brak pywin32 — uruchom INSTALL.bat.'
            self.app.events.put(('speech_error', self.status))
            return False
        try:
            self._start_http(self.options['http_port'])
        except OSError as exc:
            self.status = 'Port HTTP zajęty: ' + str(exc)
            self.app.events.put(('speech_error', self.status))
            return False
        with self.lock:
            self.enabled = True
            self.assigner.reset()
            self.auto_assignments = {}
            self.last_auto_osc = -1e9
            self.last_auto_count = -1
            for state in self.voices:
                state.last_time = -1e9
                state.last_text = ''
                state.last_signature = None
                state.last_reaction_at = -1e9
            self.status = f'TTS ON · 15 głosów · HTTP {self.port}'
        self._configure_rtsp()
        self.status += (f' · RTSP {self.rtsp.port}' if self.rtsp.active
                        else (' · RTSP ERROR: '+self.rtsp_error if self.rtsp_error else ''))
        return True

    def turn_off(self):
        with self.lock:
            self.enabled = False
            self.status = 'TTS wyłączony'
            self.assigner.reset()
            self.auto_assignments = {}
            self.last_auto_count = -1
            self.last_auto_osc = -1e9
            for state in self.voices:
                self._reset_assignment(state)
                state.playing = False
                state.play_generation += 1
                self._clear_queue(state)
        self.mixer.stop()
        self.rtsp.stop()
        for state in self.voices:
            self._emit_caption(state.index, '', self.options['voices'][state.index-1], status='idle')
            self.app.send_speech_value(f'voice{state.index}_speech_playing', 0)
            self.app.send_speech_value(f'voice{state.index}_speech_active', 0)
        self.app.send_speech_value('speech_active', 0)
        self.app.send_speech_value('speech_playing', 0)
        self.app.send_speech_value('auto_voice_count', 0)
        for state in self.voices:
            self._send_person_values(state.index, None)
        self._stop_http()

    def _stop_http(self):
        server = self.http
        self.http = None
        if server is not None:
            server.shutdown()
            server.server_close()

    def _start_http(self, port):
        port = int(port)
        if self.http is not None and self.port == port:
            return
        self._stop_http()
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                path = self.path.split('?', 1)[0].strip('/')
                bits = path.split('/')
                if path in ('latest.wav', 'status.json'):
                    bits = ['voice1', path]
                if len(bits) != 2 or bits[0] not in [f'voice{x}' for x in range(1, VOICE_COUNT + 1)]:
                    self.send_error(404)
                    return
                idx = int(bits[0][5:])
                state = owner.voices[idx - 1]
                with owner.lock:
                    config = owner.options['voices'][idx - 1]
                    allowed = (owner.enabled and config['enabled'] and
                               config['send_to_td'] and config['send_audio'])
                    payload = {'seq': state.seq, 'text': state.text, 'playing': state.playing,
                               'duration': state.duration, 'voice': idx,
                               'assigned': state.assigned, 'present': state.present,
                               'person_id': state.person_id, 'face_id': state.face_id}
                if not allowed:
                    self.send_error(403, 'Voice HTTP disabled')
                    return
                if bits[1] == 'status.json':
                    self._write_json(payload)
                    return
                if bits[1] == 'latest.wav':
                    filename = state.folder / 'latest.wav'
                elif bits[1].endswith('.wav') and bits[1][:-4].isdigit():
                    filename = state.folder / bits[1]
                else:
                    self.send_error(404)
                    return
                try:
                    raw = filename.read_bytes()
                except OSError:
                    self.send_error(404, 'No synthesized voice yet')
                    return
                self.send_response(200)
                self.send_header('Content-Type', 'audio/wav')
                self.send_header('Cache-Control', 'no-store, max-age=0')
                self.send_header('Content-Length', str(len(raw)))
                self.end_headers()
                try:
                    self.wfile.write(raw)
                except (BrokenPipeError, ConnectionResetError):
                    pass

            def _write_json(self, data):
                raw = json.dumps(data, ensure_ascii=False).encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Content-Length', str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def log_message(self, *_args):
                pass

        server = ThreadingHTTPServer(('0.0.0.0', port), Handler)
        self.http = server
        self.port = port
        threading.Thread(target=server.serve_forever, daemon=True,
                         name='FaceTrack 15-voice HTTP').start()

    def _reset_assignment(self, state):
        state.session = 0
        state.assigned = False
        state.present = False
        state.person_id = 0
        state.face_id = 0
        state.x = state.y = 0.0

    def _send_person_values(self, slot, lease):
        """Publish a stable, voice-based OSC identity independent of face list order."""
        with self.lock:
            config = self.options['voices'][slot-1]
            if not config.get('send_to_td', True):
                return
        prefix = f'voice{slot}_'
        f = lease.get('face') if lease and lease.get('present') else None
        d = {
            'assigned': int(bool(lease)),
            'present': int(bool(lease and lease.get('present'))),
            'person_id': lease.get('person_id', 0) if lease else 0,
            'face_id': lease.get('face_id', 0) if lease else 0,
            'face_visible': int(bool(f)),
            'x': lease.get('x', 0) if lease else 0,
            'y': lease.get('y', 0) if lease else 0,
            'expression_code': f.get('expression_code', 0) if f else 0,
        }
        values = f.get('features', {}) if f else {}
        for key in EXPRESSIONS:
            d[key] = values.get(key, 0)
        for key, value in d.items():
            self.app.send_speech_value(prefix+key, value)

    def get_auto_assignments(self):
        """Small snapshot for status overlay; do not expose mutable face landmarks."""
        with self.lock:
            return {slot: {'slot':slot, 'person_id':d['person_id'],
                           'face_id':d['face_id'], 'x':d['x'], 'y':d['y'],
                           'present':d['present'], 'face_visible':d['face_visible']}
                    for slot,d in self.auto_assignments.items()}

    def _event_snapshot(self, data, faces, counts, config, lease=None):
        """Discrete scene digest: avoid interrupting every frame for score noise."""
        if lease is not None:
            visible = bool(lease.get('present'))
            facial = lease.get('face') if visible else None
            subject = (lease.get('session', 0), int(visible), int(bool(facial)))
            group = [facial] if facial else []
            pid = lease.get('person_id', 0)
            contact = bool(data.get('possible_contact') and pid and pid in
                           (data.get('contact_person_a'), data.get('contact_person_b')))
            close = bool(data.get('people_close') and pid and pid in
                         (data.get('close_person_a'), data.get('close_person_b')))
        else:
            subject = (int(data.get('people_count', 0)), int(data.get('face_count', 0)))
            group = faces[:int(config.get('speech_max_faces', 3))]
            contact = bool(data.get('possible_contact'))
            close = bool(data.get('people_close'))
        expressions = []
        if config.get('expressions', True):
            for f in group:
                if not f: continue
                vals = f.get('features', {})
                candidates = sorted(((float(vals.get(k, 0)),k) for k in EXPRESSION_RANK), reverse=True)
                score,key = candidates[0] if candidates else (0.0, 'neutral')
                # Coarse 2-band intensity and a higher onset threshold keep jitter down.
                expressions.append((key if score >= max(.40, float(config['threshold'])) else 'neutral',
                                    int(score >= .70)))
        object_signature = tuple(sorted((int(k), int(v)) for k,v in counts.items()
                                  if int(k) != 0 and int(v) > 0)) if config.get('objects') else ()
        return (subject if config.get('count', True) or lease is not None else (),
                tuple(expressions), object_signature,
                (contact, close) if config.get('contact') else ())

    @staticmethod
    def _urgent_message(previous, current, lease=None):
        """Short speech for meaningful transitions, not continuously changing confidence values."""
        if previous is None:
            return None
        old_subject, old_expr, old_objects, old_interaction = previous
        subject, expr, objects, interaction = current
        who = 'Osoba numer %s' % lease['slot'] if lease else 'W kadrze'
        if old_interaction != interaction and interaction:
            if interaction[0] and not old_interaction[0]:
                return who + ': możliwy kontakt z inną osobą.' if lease else 'Wykryto możliwy kontakt osób.'
            if interaction[1] and not old_interaction[1]:
                return who + ': blisko innej osoby.' if lease else 'Osoby zbliżyły się do siebie.'
            if old_interaction[0] and not interaction[0]:
                return 'Możliwy kontakt zakończony.'
        if old_subject != subject:
            if lease:
                if subject[1] and not old_subject[1]:
                    return who + ' pojawiła się w kadrze.'
                if not subject[1] and old_subject[1]:
                    return who + ' jest chwilowo niewidoczna.'
            elif subject:
                return 'Teraz w kadrze: ' + polish_count(subject[0], 'osoba', 'osoby', 'osób') + '.'
        if old_expr != expr and expr:
            label, strength = expr[0]
            if label != 'neutral' and (not old_expr or old_expr[0][0] != label):
                return who + ': ' + FEATURES_PL.get(label, label) + '.'
        if old_objects != objects and objects:
            old = dict(old_objects); new = dict(objects)
            for cid, n in new.items():
                if n > old.get(cid, 0):
                    return 'Wykryto: ' + COCO_LABEL_PL.get(cid, COCO_CLASSES[cid]) + '.'
        return None

    def _schedule(self, state, text, now, signature, urgent=False):
        if not text: return
        with self.lock:
            if (not self.enabled or not self.options['voices'][state.index-1]['enabled']):
                return
            options = self.options['voices'][state.index-1]
            if urgent and not self.options.get('fast_reactions', True):
                urgent = False
            if not urgent and now - state.last_time < float(options['interval']):
                return
            # Limit burst chatter, but do not wait for the long narration interval.
            if urgent and now - state.last_reaction_at < float(self.options.get('reaction_cooldown', .65)):
                return
            if state.last_text == text and (urgent or options.get('on_change', True)):
                return
            state.last_text = text
            state.last_time = now
            state.last_signature = signature
            if urgent: state.last_reaction_at = now
        self._push_latest(state, text, urgent=urgent)

    def _observe_auto(self, global_data, faces, counts, options, now):
        with self.lock:
            mapping = self.assigner.update(faces, global_data.get('_persons', []), now,
                                           [v['enabled'] for v in options])
            self.auto_assignments = mapping
            needs_emit = now - self.last_auto_osc >= .18
            if needs_emit: self.last_auto_osc = now
            count = sum(1 for lease in mapping.values() if lease['present'])
            count_changed = count != self.last_auto_count
            if count_changed: self.last_auto_count = count
        if needs_emit or count_changed:
            self.app.send_speech_value('auto_voice_count', count)
        for index, state in enumerate(self.voices):
            slot = index+1
            lease = mapping.get(slot)
            config = options[index]
            with self.lock:
                changed = state.session != (lease['session'] if lease else 0)
                was_assigned = state.assigned
                if changed:
                    state.play_generation += 1
                    state.last_time = -1e9
                    state.last_text = ''
                    state.last_signature = None
                    self._clear_queue(state)
                    self.mixer.stop(slot)
                    self.rtsp.mute(slot)
                    if state.playing:
                        state.playing = False
                        self._emit_caption(slot, '', config, status='idle')
                if lease:
                    state.assigned = True
                    state.present = lease['present']
                    state.session = lease['session']
                    state.person_id = lease['person_id']
                    state.face_id = lease['face_id']
                    state.x = lease['x']; state.y = lease['y']
                else:
                    self._reset_assignment(state)
            if needs_emit or changed or (was_assigned != bool(lease)):
                self._send_person_values(slot, lease)
            if changed and was_assigned:
                self._emit_num(slot, 'playing', 0, config)
                self._emit_num(slot, 'active', 0, config)
            if not lease or not lease['present'] or not config['enabled'] or not any(
                    config.get(k) for k in ('count','expressions','objects','contact')):
                continue
            sig = self._event_snapshot(global_data, faces, counts, config, lease)
            if changed:
                spoken = 'Osoba numer %s pojawiła się w kadrze.' % slot
                self._schedule(state, spoken, now, sig, urgent=True)
                continue
            urgent = self._urgent_message(state.last_signature, sig, lease)
            if urgent:
                self._schedule(state, urgent, now, sig, urgent=True)
                continue
            spoken = personal_narration(lease, global_data, counts, config)
            if spoken and (state.last_signature != sig or not config.get('on_change', True)):
                self._schedule(state, spoken, now, sig)

    def observe(self, global_data, faces, counts, persons=None):
        now = time.monotonic()
        with self.lock:
            if not self.enabled: return
            options = deepcopy(self.options['voices'])
            auto_assign = bool(self.options.get('auto_assign'))
        if auto_assign:
            self._observe_auto(dict(global_data, _persons=persons or []), faces, counts, options, now)
            return
        for index, state in enumerate(self.voices):
            config = options[index]
            if not config['enabled'] or not any(config.get(k) for k in ('count','expressions','objects','contact')):
                continue
            sig = self._event_snapshot(global_data, faces, counts, config)
            urgent = self._urgent_message(state.last_signature, sig)
            if urgent:
                self._schedule(state, urgent, now, sig, urgent=True)
                continue
            spoken = narration(global_data, faces, counts, config)
            if state.last_signature != sig or not config.get('on_change', True):
                self._schedule(state, spoken, now, sig)

    def test_voice(self, index):
        if not 1 <= index <= VOICE_COUNT:
            raise ValueError('Invalid voice slot')
        with self.lock:
            if not self.enabled: raise RuntimeError('Enable TTS first.')
            if not self.options['voices'][index-1]['enabled']:
                raise RuntimeError('Enable this voice first.')
        self._push_latest(self.voices[index-1],
                          f'Test głosu numer {index}. FaceTrack Studio by Salafurka.', urgent=True)

    def _push_latest(self, state, message, urgent=False):
        with self.lock:
            if urgent:
                state.play_generation += 1
                if state.playing:
                    state.playing = False
                    self.mixer.stop(state.index)
                    self.rtsp.mute(state.index)
                    conf = self.options['voices'][state.index-1]
                    self._emit_num(state.index, 'playing', 0, conf)
                    self._emit_caption(state.index, '', conf, status='idle')
            generation = state.play_generation
            self._clear_queue(state)
            try: state.jobs.put_nowait((str(message), generation))
            except queue.Full: pass

    def _emit_caption(self, index, text, conf, status=None):
        """Text-only UDP 9001: one event for each sentence actually played.

        Do not send idle/speaking, empty clears or a duplicated legacy voice1 alias.
        Playback state remains available numerically on UDP 9000 (OSC CHOP).
        """
        if not (conf.get('send_to_td', True) and conf.get('send_text', True)):
            return
        spoken = str(text).strip() if text is not None else ''
        if not spoken:
            return
        try:
            port = int(self.options['text_port'])
            self.app.osc.send_text(f'voice{index}_speech_text', spoken, port=port)
        except Exception as exc:
            self.app.events.put(('voice_error', (index, 'OSC caption: '+str(exc))))

    def _emit_num(self, index, kind, value, conf):
        with self.lock:
            currently_sent = self.options['voices'][index-1]['send_to_td']
        if conf.get('send_to_td', True) and currently_sent:
            self.app.send_speech_value(f'voice{index}_speech_{kind}', value)
            if index == 1:
                self.app.send_speech_value('speech_' + kind, value)

    def _loop(self, state):
        if os.name != 'nt':
            return
        try:
            import pythoncom
            from win32com.client import Dispatch
        except ImportError:
            return
        pythoncom.CoInitialize()
        try:
            try:
                engine = Dispatch('SAPI.SpVoice')
            except Exception as exc:
                self.app.events.put(('voice_error', (state.index, str(exc))))
                return
            while not self.dead.is_set():
                try:
                    message, expected_generation = state.jobs.get(timeout=.12)
                except queue.Empty:
                    continue
                with self.lock:
                    conf = dict(self.options['voices'][state.index - 1])
                    if (not self.enabled or not conf['enabled'] or
                            expected_generation != state.play_generation):
                        continue
                    generation = state.play_generation
                try:
                    chosen = select_voice(engine, conf['voice'])
                    if chosen is not None:
                        engine.Voice = chosen
                    engine.Rate = conf['rate']
                    engine.Volume = conf['volume']
                    target = state.folder / 'writing.wav'
                    stream = Dispatch('SAPI.SpFileStream')
                    stream.Open(str(target), 3, False)
                    previous = engine.AudioOutputStream
                    try:
                        engine.AudioOutputStream = stream
                        engine.Speak(sapi_markup(message, conf['pitch']), 8)  # SVSFIsXML
                    finally:
                        engine.AudioOutputStream = previous
                        stream.Close()
                    raw = target.read_bytes()
                    with wave.open(io.BytesIO(raw), 'rb') as wav:
                        duration = wav.getnframes() / max(wav.getframerate(), 1)
                        wav_frames = wav.getnframes()
                    if wav_frames == 0 or duration < .05:
                        raise RuntimeError('Synteza SAPI5 wygenerowała pusty WAV. Wybierz inny głos.')
                    with self.lock:
                        if (not self.enabled or not self.options['voices'][state.index-1]['enabled']
                                or generation != state.play_generation):
                            continue
                        state.seq += 1
                        seq = state.seq
                        state.text = message
                        state.duration = duration
                        state.playing = True
                        if conf['send_to_td'] and conf['send_audio']:
                            (state.folder / f'{seq}.wav').write_bytes(raw)
                            (state.folder / 'latest.wav').write_bytes(raw)
                            # Keep bounded history, enough for TD to fetch after a network delay.
                            for stale in sorted(state.folder.glob('[0-9]*.wav'),
                                                key=lambda p: int(p.stem))[:-20]:
                                stale.unlink(missing_ok=True)
                    self.app.events.put(('speech', (state.index, message)))
                    self._emit_num(state.index, 'seq', seq, conf)
                    self._emit_num(state.index, 'duration', round(duration, 3), conf)
                    self._emit_num(state.index, 'active', 1, conf)
                    self._emit_num(state.index, 'playing', 1, conf)
                    if conf['send_to_td'] and conf['send_audio']:
                        try:
                            self.rtsp.play(state.index, raw)
                        except Exception as exc:
                            self.app.events.put(('rtsp_error', 'Głos %d: %s' % (state.index, exc)))
                    if conf['local_audio']:
                        try:
                            self.mixer.play(state.index, raw)
                        except Exception as exc:
                            self.app.events.put(('voice_error', (state.index,
                                               'Lokalne audio: '+str(exc))))
                    self._emit_caption(state.index, message, conf, status='speaking')
                    deadline = time.monotonic() + duration
                    while time.monotonic() < deadline and not self.dead.is_set():
                        with self.lock:
                            if (not self.enabled or not self.options['voices'][state.index-1]['enabled']
                                    or generation != state.play_generation):
                                break
                        time.sleep(.05)
                    with self.lock:
                        still_current = generation == state.play_generation
                        if still_current:
                            self.mixer.stop(state.index)
                            self.rtsp.mute(state.index)
                            state.playing = False
                    if still_current:
                        self._emit_caption(state.index, '', conf, status='idle')
                        self._emit_num(state.index, 'playing', 0, conf)
                        self._emit_num(state.index, 'active', 0, conf)
                except Exception as exc:
                    self.mixer.stop(state.index)
                    self.rtsp.mute(state.index)
                    with self.lock:
                        state.playing = False
                    self.app.events.put(('voice_error', (state.index, str(exc))))
        finally:
            pythoncom.CoUninitialize()

    def rtsp_health(self):
        if not self.rtsp.active:
            return self.rtsp_error or 'RTSP nieaktywne'
        healthy=sum(1 for tr in self.rtsp.tracks if tr.proc and tr.proc.poll() is None)
        return f'RTSP LIVE :{self.rtsp.port} | active encoders {healthy}/{self.rtsp.stream_count}'

    def shutdown(self):
        self.turn_off()
        self.dead.set()
        self.rtsp.stop()
        self.mixer.close()
        for thread in self.workers:
            thread.join(timeout=.25)
