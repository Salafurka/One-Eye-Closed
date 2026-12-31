import io
from pathlib import Path
import struct
import sys
import tempfile
import wave
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import audio_rtsp


def test_wav_to_mono_pcm_resample_length_and_nonzero():
    # two channels and 22050 Hz, converted to mono 48000 Hz.
    with io.BytesIO() as f:
        with wave.open(f, 'wb') as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(22050)
            w.writeframes(struct.pack('<hh', 5000, 5000)*2205)
        raw=f.getvalue()
    converted=audio_rtsp.wav_to_mono_pcm(raw)
    assert 9500 <= len(converted) <= 9700
    assert any(converted)


def test_rtsp_voice_chunks_always_have_fixed_length():
    with tempfile.TemporaryDirectory() as tmp:
        tr=audio_rtsp.VoiceAudioTrack(3, 'ffmpeg',8554,tmp)
        assert tr._get_block()==audio_rtsp.SILENCE
        tr.data=bytearray(b'\x01\x00'*500)
        c=tr._get_block()
        assert len(c)==audio_rtsp.CHUNK_FRAMES*2
        assert c[:1000]==b'\x01\x00'*500
        assert tr._get_block()==audio_rtsp.SILENCE
        tr.data=bytearray(b'\x01\x00'*900)
        tr.mute()
        assert tr._get_block()==audio_rtsp.SILENCE


def test_rtsp_settings_have_five_paths_and_tcp_only():
    with tempfile.TemporaryDirectory() as tmp:
        rt=audio_rtsp.RTSPAudioServer(tmp)
        text=rt._config(8554).read_text()
        assert 'rtspTransports: [tcp]' in text
        assert 'rtmp: false' in text
        assert 'moq: false' in text
        assert all(('  voice%d:' % i) in text for i in range(1,6))
        assert rt.url(5,'192.168.137.1')=='rtsp://192.168.137.1:8554/voice5'
