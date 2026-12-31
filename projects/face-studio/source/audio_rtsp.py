"""Continuous, independent RTSP audio streams for FaceTrack Studio.

Five always-on mono AAC tracks, including silence between TTS utterances.
No file reload/reconnect is necessary in TouchDesigner Audio Stream In CHOP.
MediaMTX and FFmpeg remain child processes of FaceTrack Studio.
"""
from __future__ import annotations
from collections import deque
import io
import os
from pathlib import Path
import socket
import subprocess
import threading
import time
import wave

SAMPLE_RATE = 48000
CHUNK_FRAMES = 960                 # 20 ms
CHUNK_SECONDS = CHUNK_FRAMES / SAMPLE_RATE
SILENCE = b'\x00\x00' * CHUNK_FRAMES
VOICE_COUNT = 15


def wav_to_mono_pcm(wav_bytes):
    """Convert SAPI PCM WAV to contiguous 48 kHz signed 16-bit mono samples."""
    import numpy as np
    with wave.open(io.BytesIO(wav_bytes), 'rb') as f:
        rate, channels, width = f.getframerate(), f.getnchannels(), f.getsampwidth()
        data = f.readframes(f.getnframes())
    if width == 1:
        samples = (np.frombuffer(data, dtype=np.uint8).astype(np.float32) - 128) / 128
    elif width == 2:
        samples = np.frombuffer(data, dtype='<i2').astype(np.float32) / 32768
    elif width == 4:
        samples = np.frombuffer(data, dtype='<i4').astype(np.float32) / 2147483648
    else:
        raise ValueError('Niewspierany PCM WAV: '+str(width)+' bytes/sample')
    if channels < 1:
        raise ValueError('WAV bez kanałów')
    samples = samples.reshape(-1, channels).mean(axis=1)
    if rate != SAMPLE_RATE and len(samples):
        length = max(1, round(len(samples) * SAMPLE_RATE / rate))
        # Actual time coordinates avoid inaccuracies on short clips.
        samples = np.interp(np.arange(length)/SAMPLE_RATE,
                            np.arange(len(samples))/rate, samples,
                            left=0.0, right=0.0).astype(np.float32)
    return np.clip(samples * 32767, -32768, 32767).astype('<i2').tobytes()


class VoiceAudioTrack:
    def __init__(self, number, ffmpeg_exe, port, logs):
        self.number = number
        self.ffmpeg_exe = str(ffmpeg_exe)
        self.port = port
        self.log_path = Path(logs) / f'ffmpeg_voice{number}.log'
        self.log_file = None
        self.proc = None
        self.thread = None
        self.dead = threading.Event()
        self.lock = threading.RLock()
        self.data = bytearray()
        self.cursor = 0
        self.published = False
        self.last_error = ''

    def play(self, wav_bytes):
        pcm = wav_to_mono_pcm(wav_bytes)
        with self.lock:
            # A new phrase replaces a stale one, rather than building latency.
            self.data = bytearray(pcm)
            self.cursor = 0

    def mute(self):
        with self.lock:
            self.data.clear()
            self.cursor = 0

    def _get_block(self):
        with self.lock:
            block_bytes = CHUNK_FRAMES * 2
            if self.cursor >= len(self.data):
                return SILENCE
            part = bytes(self.data[self.cursor:self.cursor + block_bytes])
            self.cursor += len(part)
            if self.cursor >= len(self.data):
                self.data.clear()
                self.cursor = 0
            return part.ljust(block_bytes, b'\0')

    def _spawn(self):
        cmd = [self.ffmpeg_exe, '-hide_banner', '-nostdin', '-loglevel', 'warning',
               '-f', 's16le', '-ar', str(SAMPLE_RATE), '-ac', '1', '-i', 'pipe:0',
               '-vn', '-c:a', 'aac', '-b:a', '96k', '-ar', str(SAMPLE_RATE),
               '-ac', '1', '-f', 'rtsp', '-rtsp_transport', 'tcp',
               f'rtsp://127.0.0.1:{self.port}/voice{self.number}']
        if self.log_file is not None:
            self.log_file.close()
        self.log_file = open(self.log_path, 'ab', buffering=0)
        flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                                     stdout=subprocess.DEVNULL, stderr=self.log_file,
                                     bufsize=0, creationflags=flags)
        self.published = True

    def _run(self):
        while not self.dead.is_set():
            try:
                self._spawn()
                tick = time.monotonic()
                while not self.dead.is_set() and self.proc.poll() is None:
                    self.proc.stdin.write(self._get_block())
                    tick += CHUNK_SECONDS
                    wait = tick - time.monotonic()
                    if wait > 0:
                        self.dead.wait(wait)
                    elif wait < -0.2:
                        tick = time.monotonic()
            except (OSError, BrokenPipeError, ValueError) as exc:
                self.last_error = str(exc)
            finally:
                self.published = False
                self._kill_process()
            if not self.dead.is_set():
                self.dead.wait(0.8)

    def start(self):
        self.dead.clear()
        self.thread = threading.Thread(target=self._run, name=f'RTSP Voice {self.number}', daemon=True)
        self.thread.start()

    def _kill_process(self):
        proc, self.proc = self.proc, None
        if proc is None:
            return
        try:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=1)
        except Exception:
            try: proc.kill()
            except Exception: pass
        try:
            if proc.stdin: proc.stdin.close()
        except Exception: pass

    def stop(self):
        self.dead.set()
        self.mute()
        self._kill_process()
        if self.thread:
            self.thread.join(timeout=1.5)
            self.thread = None
        if self.log_file:
            self.log_file.close()
            self.log_file = None


class RTSPAudioServer:
    """Start one MediaMTX server and publish up to fifteen permanent silent/AAC tracks."""
    def __init__(self, root):
        self.root = Path(root)
        self.rtsp_dir = self.root / 'rtsp_runtime'
        self.rtsp_dir.mkdir(exist_ok=True, parents=True)
        self.logs = self.rtsp_dir / 'logs'
        self.logs.mkdir(exist_ok=True, parents=True)
        self.server = None
        self.server_log = None
        self.tracks = []
        self.active = False
        self.port = 8554
        self.stream_count = 0
        self.error = ''
        self.lock = threading.RLock()

    def _ffmpeg(self):
        try:
            import imageio_ffmpeg
            return imageio_ffmpeg.get_ffmpeg_exe()
        except (ImportError, OSError) as exc:
            raise RuntimeError('Brak FFmpeg (imageio-ffmpeg): uruchom INSTALL.bat') from exc

    def _binary(self):
        candidate = self.rtsp_dir / 'mediamtx.exe'
        if not candidate.is_file():
            raise RuntimeError('Brak MediaMTX — uruchom INSTALL_RTSP.bat')
        return candidate

    def _config(self, port):
        path = self.rtsp_dir / 'facetrack_mediamtx.yml'
        lines = ['logLevel: info', 'rtsp: true', 'rtspTransports: [tcp]',
                 f'rtspAddress: :{port}', 'rtmp: false', 'hls: false',
                 'webrtc: false', 'srt: false', 'moq: false', 'paths:']
        for i in range(1, VOICE_COUNT + 1):
            lines += [f'  voice{i}:', '    source: publisher']
        path.write_text('\n'.join(lines)+'\n', encoding='utf-8')
        return path

    def start(self, port=8554, stream_count=5):
        port=int(port)
        stream_count=int(stream_count)
        if not 1 <= stream_count <= VOICE_COUNT: raise ValueError("Stream count must be 1..15")
        if not 1 <= port <= 65535:
            raise ValueError('Port RTSP poza zakresem')
        with self.lock:
            if self.active and port == self.port and stream_count == self.stream_count:
                return True
            self.stop()
            exe = self._binary()
            ffmpeg = self._ffmpeg()
            cfg = self._config(port)
            # Don't steal a port from a running external RTSP server.
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(.3)
                if s.connect_ex(('127.0.0.1', port)) == 0:
                    raise RuntimeError(f'Port RTSP {port} jest zajęty.')
            self.server_log = open(self.logs / 'mediamtx.log', 'ab', buffering=0)
            flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
            self.server = subprocess.Popen([str(exe), str(cfg)],
                           cwd=str(self.rtsp_dir), stdout=self.server_log,
                           stderr=subprocess.STDOUT, creationflags=flags)
            ready = False
            for _ in range(55):
                if self.server.poll() is not None:
                    break
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(.15)
                    if s.connect_ex(('127.0.0.1', port)) == 0:
                        ready = True
                        break
                time.sleep(.1)
            if not ready:
                self.stop()
                raise RuntimeError('MediaMTX nie uruchomił RTSP. Zobacz rtsp_runtime/logs/mediamtx.log')
            self.port = port
            self.stream_count = stream_count
            self.tracks = [VoiceAudioTrack(i, ffmpeg, port, self.logs)
                           for i in range(1, stream_count + 1)]
            for track in self.tracks:
                track.start()
            self.active = True
            self.error = ''
            return True

    def play(self, index, raw):
        with self.lock:
            if self.active and 1 <= index <= len(self.tracks):
                self.tracks[index-1].play(raw)

    def mute(self, index=None):
        with self.lock:
            if index is None:
                targets=self.tracks
            elif 1 <= index <= len(self.tracks):
                targets=[self.tracks[index-1]]
            else:
                targets=[]
            for track in targets: track.mute()

    def stop(self):
        with self.lock:
            self.active = False
            self.stream_count = 0
            for track in self.tracks:
                track.stop()
            self.tracks = []
            proc, self.server = self.server, None
            if proc:
                try:
                    if proc.poll() is None: proc.terminate()
                    proc.wait(timeout=2)
                except Exception:
                    try: proc.kill()
                    except Exception: pass
            if self.server_log:
                self.server_log.close()
                self.server_log = None

    def url(self, index, hostname='127.0.0.1'):
        return f'rtsp://{hostname}:{self.port}/voice{index}'
