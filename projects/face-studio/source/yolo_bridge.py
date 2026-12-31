"""Local, isolated YOLO process. No network service or pickled IPC."""
from pathlib import Path
import json, os, queue, struct, subprocess, threading
from types import SimpleNamespace
import numpy as np

APP = Path(__file__).resolve().parent
MAX_PACKET = 64 * 1024 * 1024

def read_exact(stream, n):
    data = bytearray()
    while len(data) < n:
        chunk = stream.read(n-len(data))
        if not chunk:
            raise EOFError('YOLO process closed its pipe')
        data.extend(chunk)
    return bytes(data)

def read_packet(stream):
    n = struct.unpack('!I', read_exact(stream, 4))[0]
    if n > MAX_PACKET: raise ValueError('Invalid YOLO packet length')
    return json.loads(read_exact(stream, n).decode('utf-8'))

def write_packet(stream, obj):
    data = json.dumps(obj, allow_nan=False, separators=(',', ':')).encode('utf-8')
    stream.write(struct.pack('!I', len(data))); stream.write(data); stream.flush()

class Array:
    def __init__(self, a): self.a = np.asarray(a)
    def __getitem__(self, i): return Array(self.a[i])
    def cpu(self): return self
    def numpy(self): return self.a
    def tolist(self): return self.a.tolist()
    def item(self): return self.a.item()

class Boxes:
    def __init__(self, rows):
        self.rows = rows
        self.xyxy = Array(np.asarray([r[:4] for r in rows], dtype=float).reshape(-1,4))
    def __iter__(self):
        for r in self.rows:
            yield SimpleNamespace(xyxy=Array([r[:4]]), cls=Array([r[4]]), conf=Array([r[5]]))

class RemoteModel:
    def __init__(self, bridge, model, names):
        self.bridge, self.model = bridge, model
        self.names = {int(k):v for k,v in names.items()}
    def predict(self, img, **kwargs):
        img = np.ascontiguousarray(img, dtype=np.uint8)
        kwargs.pop('device', None)
        r = self.bridge.request({'op':'predict','model':self.model,'shape':list(img.shape),'opts':kwargs}, img.tobytes(), timeout=90)
        return [SimpleNamespace(boxes=Boxes(r['boxes']), keypoints=None if r['keypoints'] is None else SimpleNamespace(data=Array(r['keypoints'])))]

class YoloBridge:
    def __init__(self, command=None):
        py = APP / '.venv_yolo' / 'Scripts' / 'python.exe'
        if command is None:
            if not py.is_file(): raise RuntimeError('YOLO missing: run INSTALUJ_YOLO.bat.')
            command = [str(py), '-u', str(APP/'yolo_worker.py')]
        logs = APP/'logs'; logs.mkdir(exist_ok=True)
        self.log = open(logs/'yolo_worker.log','ab', buffering=0)
        self.lock = threading.Lock(); self.responses = queue.Queue(); self.closed=False
        try:
            self.proc = subprocess.Popen(command, cwd=APP, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.log, creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        except Exception:
            self.log.close(); raise
        self.reader = threading.Thread(target=self._read,daemon=True); self.reader.start()
    def _read(self):
        try:
            while True: self.responses.put(read_packet(self.proc.stdout))
        except Exception as exc: self.responses.put(exc)
    def request(self, obj, data=None, timeout=180):
        with self.lock:
            if self.closed: raise RuntimeError('YOLO stopped')
            try:
                write_packet(self.proc.stdin,obj)
                if data is not None: self.proc.stdin.write(data); self.proc.stdin.flush()
                r=self.responses.get(timeout=timeout)
                if isinstance(r,Exception): raise r
                if not r.get('ok'): raise RuntimeError(r.get('error','YOLO error'))
                return r
            except Exception as exc:
                self.close()
                raise RuntimeError(f'YOLO: {exc}; see logs/yolo_worker.log') from exc
    def model(self,name):
        r=self.request({'op':'load','model':name},timeout=240)
        return RemoteModel(self,name,r['names'])
    def close(self):
        if self.closed: return
        self.closed=True
        try:
            if self.proc.poll() is None:
                self.proc.terminate()
                try: self.proc.wait(timeout=2)
                except subprocess.TimeoutExpired: self.proc.kill(); self.proc.wait(timeout=2)
        except OSError: pass
        finally:
            for stream in (self.proc.stdin,self.proc.stdout,self.log):
                try: stream.close()
                except OSError: pass
