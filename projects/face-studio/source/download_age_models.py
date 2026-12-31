"""Optional experimental age classifier; downloaded only on explicit invocation."""
from pathlib import Path
from urllib.request import urlopen,Request
import shutil

root=Path(__file__).resolve().parent/'models'
root.mkdir(exist_ok=True)
base='https://raw.githubusercontent.com/21072002/Gender-and-Age-Detection-with-OpenCV-and-Deep-Learning/main/'
files={'age_deploy.prototxt':1000,'age_net.caffemodel':10_000_000}
for filename,minsize in files.items():
    dest=root/filename
    if dest.exists() and dest.stat().st_size>=minsize:
        print('[OK] Juz pobrany:',filename,flush=True);continue
    tmp=dest.with_suffix(dest.suffix+'.partial')
    print('[POBIERAM]',filename,flush=True)
    try:
        request=Request(base+filename,headers={'User-Agent':'FaceTrack-Studio/3'})
        with urlopen(request,timeout=90) as response,tmp.open('wb') as stream:
            shutil.copyfileobj(response,stream)
        if tmp.stat().st_size<minsize:raise RuntimeError('Nieprawidlowy rozmiar modelu')
        tmp.replace(dest)
        print('[OK]',filename,round(dest.stat().st_size/1e6,2),'MB',flush=True)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise
print('Model wieku pobrany. To eksperymentalny szacunek kategorii wieku.')
