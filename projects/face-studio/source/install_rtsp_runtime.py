"""Download official MediaMTX Windows binary into the app folder. No global install."""
from __future__ import annotations
import os
import hashlib
from pathlib import Path
import shutil
import sys
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
VERSION = 'v1.21.4'
SHA256 = '835645b2700ffce4d2b6cb04bfa0aadce95335da6dfc0d7c2114e6da585734f8'
# v1.21.4 is a known release from official bluenviron/mediamtx repository.
URL = ('https://github.com/bluenviron/mediamtx/releases/download/'
       f'{VERSION}/mediamtx_{VERSION}_windows_amd64.zip')

def main():
    if os.name != 'nt':
        print('MediaMTX Windows install works on Windows only')
        return 1
    folder = HERE/'rtsp_runtime'
    folder.mkdir(exist_ok=True)
    dest = folder/'mediamtx.exe'
    if dest.exists() and dest.stat().st_size > 500_000:
        print('[OK] MediaMTX jest zainstalowany:', dest)
        return 0
    archive = folder/'mediamtx_download.zip'
    print('Pobieram oficjalny MediaMTX:', URL, flush=True)
    try:
        req=urllib.request.Request(URL, headers={'User-Agent':'FaceTrack-Studio/8'})
        with urllib.request.urlopen(req, timeout=45) as response, open(archive, 'wb') as f:
            shutil.copyfileobj(response, f)
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        if digest.lower() != SHA256:
            raise RuntimeError('Niezgodna suma SHA256 pakietu MediaMTX — instalacja przerwana')
        with zipfile.ZipFile(archive) as z:
            choices=[n for n in z.namelist() if n.replace('\\','/').endswith('/mediamtx.exe') or n=='mediamtx.exe']
            if len(choices)!=1:
                raise RuntimeError('Nie znaleziono mediamtx.exe w oficjalnym ZIP')
            with z.open(choices[0]) as reader, open(dest, 'wb') as writer:
                shutil.copyfileobj(reader, writer)
        print('[OK] RTSP MediaMTX zapisany w:', dest)
        return 0
    except Exception as exc:
        print('[BŁĄD] Nie udało się pobrać MediaMTX:', exc)
        print('Ręcznie pobierz release:', 'https://github.com/bluenviron/mediamtx/releases/tag/'+VERSION)
        print('i umieść mediamtx.exe w folderze rtsp_runtime')
        return 1
    finally:
        archive.unlink(missing_ok=True)

if __name__ == '__main__': sys.exit(main())
