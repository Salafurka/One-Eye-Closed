from pathlib import Path
import sys, subprocess, datetime

root=Path(__file__).resolve().parent

def main():
    print('Gaussian PLY -> prawdziwy mesh GLB (wersja eksperymentalna)')
    print('Rekonstrukcja CPU; bez Blendera i bez CUDA. Oryginal pozostaje bez zmian.\n')
    if len(sys.argv)>1:
        sources=[Path(arg).resolve() for arg in sys.argv[1:]]
    else:
        import tkinter as tk
        from tkinter import filedialog
        window=tk.Tk();window.withdraw()
        selected=filedialog.askopenfilenames(title='Wybierz 1-3 pliki Gaussian PLY albo jeden ZIP',filetypes=[('Gaussian PLY / ZIP','*.ply *.zip'),('Wszystkie pliki','*.*')])
        window.destroy()
        if not selected:return 0
        sources=[Path(name) for name in selected]
    suffixes=[source.suffix.lower() for source in sources]
    if suffixes != ['.zip'] and not (1 <= len(sources) <= 3 and all(s == '.ply' for s in suffixes)):
        raise ValueError('Wybierz 1-3 pliki PLY albo jeden ZIP zawierajacy 1-3 pliki PLY.')
    for source in sources:
        if not source.is_file():
            raise FileNotFoundError(source)
    print('1 - TEST: mniej geometrii, szybka ocena calego procesu')
    print('2 - HIGH: do 2 mln trojkatow na obszar, 32 mapy 2K na obszar')
    print('3 - ULTRA: do 5 mln trojkatow na obszar, 64 mapy 4K na obszar')
    print('HIGH/ULTRA moga trwac dlugo; do pierwszej oceny wybierz TEST.')
    quality=input('Jakosc [1/2/3, domyslnie 1]: ').strip() or '1'
    if quality not in ('1','2','3'):raise ValueError('Wybierz 1, 2 albo 3.')
    preset={'1':'test','2':'high','3':'ultra'}[quality]
    region=input('Obszary: Enter = wszystkie; lub indeks np. 2: ').strip() or 'all'
    name=sources[0].stem if len(sources)==1 else 'merged_ply'
    output=root/'output'/f'{name}_{preset}_{datetime.datetime.now():%Y%m%d_%H%M%S_%f}'
    output.mkdir(parents=True,exist_ok=False)
    cmd=[sys.executable,'-u',str(root/'splat_to_glb.py'),*map(str,sources),'--output',str(output),'--preset',preset,'--regions',region]
    print('\nWyniki:',output,'\n')
    with (output/'conversion.log').open('w',encoding='utf-8') as log:
        process=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
        for line in process.stdout:
            print(line,end='');log.write(line);log.flush()
        status=process.wait()
    if status:
        print('\nBlad. Log:',output/'conversion.log')
        return status
    if (output/'scene.glb').is_file():
        print('\nGotowe. Otworz scene.glb (polaczony wynik).')
    else:
        print('\nGotowe. Otworz region_XX.glb w folderze wynikow.')
    return 0

if __name__=='__main__':
    try:sys.exit(main())
    except Exception as exc:
        print('\nBLAD:',exc);sys.exit(1)
