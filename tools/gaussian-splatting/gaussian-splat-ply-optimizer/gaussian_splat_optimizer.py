import os, math, json
from pathlib import Path
import numpy as np

APP_VERSION='1.0'
PLY_TYPES={'char':'i1','uchar':'u1','int8':'i1','uint8':'u1','short':'i2','ushort':'u2','int16':'i2','uint16':'u2','int':'i4','uint':'u4','int32':'i4','uint32':'u4','float':'f4','float32':'f4','double':'f8','float64':'f8'}

def sigmoid(x):
    x=np.clip(x,-40,40); return 1/(1+np.exp(-x))

def parse_header(path):
    info={'format':None,'version':'1.0','vertex_count':0,'properties':[],'header_lines':[],'header_size':0}
    current=None
    with open(path,'rb') as f:
        if f.readline().strip()!=b'ply': raise ValueError('Not a PLY file')
        info['header_lines']=['ply']
        while True:
            b=f.readline()
            if not b: raise ValueError('Unexpected EOF in header')
            line=b.decode('ascii','replace').rstrip('\r\n'); info['header_lines'].append(line)
            p=line.split()
            if not p: continue
            if p[0]=='format': info['format']=p[1]; info['version']=p[2] if len(p)>2 else '1.0'
            elif p[0]=='element':
                current=p[1]
                if current=='vertex': info['vertex_count']=int(p[2])
            elif p[0]=='property' and current=='vertex':
                if p[1]=='list': raise ValueError('Vertex list properties unsupported')
                info['properties'].append((p[1],p[2]))
            elif p[0]=='end_header': info['header_size']=f.tell(); break
    return info

def dtype_for(info, endian='<'):
    fields=[]
    for typ,name in info['properties']:
        if typ not in PLY_TYPES: raise ValueError(f'Unsupported type {typ}')
        fields.append((name,endian+PLY_TYPES[typ]))
    return np.dtype(fields)

def load_ply(path):
    info=parse_header(path)
    fmt=info['format']
    if fmt=='binary_little_endian':
        dt=dtype_for(info,'<')
        with open(path,'rb') as f: f.seek(info['header_size']); arr=np.fromfile(f,dtype=dt,count=info['vertex_count'])
    elif fmt=='binary_big_endian':
        dt=dtype_for(info,'>')
        with open(path,'rb') as f: f.seek(info['header_size']); arr=np.fromfile(f,dtype=dt,count=info['vertex_count'])
    elif fmt=='ascii':
        raw=np.loadtxt(path,skiprows=len(info['header_lines']),max_rows=info['vertex_count'])
        if raw.ndim==1: raw=raw[None,:]
        dt=dtype_for(info,'='); arr=np.empty(len(raw),dtype=dt)
        for i,(_,name) in enumerate(info['properties']): arr[name]=raw[:,i]
    else: raise ValueError(f'Unsupported format {fmt}')
    if len(arr)!=info['vertex_count']: raise ValueError('Vertex count mismatch')
    return info,arr

def save_ply(path,info,arr):
    lines=[]
    for line in info['header_lines']:
        p=line.split()
        if len(p)>=3 and p[0]=='format': lines.append('format binary_little_endian 1.0')
        elif len(p)>=3 and p[0]=='element' and p[1]=='vertex': lines.append(f'element vertex {len(arr)}')
        elif line=='end_header':
            lines.append(f'comment Optimized by Gaussian Splat PLY Optimizer v{APP_VERSION}')
            lines.append('end_header')
        else: lines.append(line)
    out_dt=dtype_for(info,'<'); out=np.empty(len(arr),dtype=out_dt)
    for _,name in info['properties']: out[name]=arr[name]
    with open(path,'wb') as f:
        f.write(('\n'.join(lines)+'\n').encode('ascii','replace')); out.tofile(f)

def opacity_alpha(arr):
    if 'opacity' not in arr.dtype.names: return np.ones(len(arr))
    op=arr['opacity'].astype(np.float64); finite=op[np.isfinite(op)]
    if len(finite) and finite.min()>=0 and finite.max()<=1: return np.clip(op,0,1)
    return sigmoid(op)

def scale_radius(arr):
    n=arr.dtype.names
    if all(k in n for k in ('scale_0','scale_1','scale_2')):
        s=np.column_stack([arr['scale_0'],arr['scale_1'],arr['scale_2']]).astype(np.float64)
        finite=s[np.isfinite(s)]
        if len(finite) and finite.max()<5 and finite.min()>-30: s=np.exp(np.clip(s,-30,10))
        else: s=np.abs(s)
        return np.cbrt(np.maximum(s[:,0]*s[:,1]*s[:,2],1e-30))
    return np.ones(len(arr))

def importance(arr):
    a=opacity_alpha(arr); r=scale_radius(arr)
    rp=np.percentile(r[np.isfinite(r)],95) if np.isfinite(r).any() else 1.0
    rn=np.clip(r/max(rp,1e-12),0,2)
    score=(a**1.35)*(0.35+0.65*np.sqrt(rn+1e-12)); score[~np.isfinite(score)]=0
    return score

def top_idx(score,k):
    if k>=len(score): return np.arange(len(score))
    idx=np.argpartition(score,-k)[-k:]
    return idx

def spatial_idx(arr,k):
    if k>=len(arr): return np.arange(len(arr))
    xyz=np.column_stack([arr['x'],arr['y'],arr['z']]).astype(np.float64)
    score=importance(arr); mins=np.nanmin(xyz,0); span=np.maximum(np.nanmax(xyz,0)-mins,1e-9)
    grid=max(8,min(512,int(round((k/2.0)**(1/3)))))
    ijk=np.floor((xyz-mins)/span*grid).astype(np.int64); ijk=np.clip(ijk,0,grid-1)
    key=ijk[:,0]+grid*(ijk[:,1]+grid*ijk[:,2]); order=np.argsort(score)[::-1]
    chosen=[]; used=set()
    for i in order:
        kk=int(key[i])
        if kk not in used:
            used.add(kk); chosen.append(int(i))
            if len(chosen)>=k: return np.array(chosen,dtype=np.int64)
    chosen_set=set(chosen)
    for i in order:
        ii=int(i)
        if ii not in chosen_set:
            chosen.append(ii)
            if len(chosen)>=k: break
    return np.array(chosen,dtype=np.int64)

def optimize(src,dst,keep,method):
    info,arr=load_ply(src); n=len(arr); k=max(1,int(round(n*keep)))
    print(f'\n{Path(src).name}: {n:,} -> {k:,} points')
    if method=='spatial': idx=spatial_idx(arr,k)
    elif method=='importance': idx=top_idx(importance(arr),k)
    elif method=='opacity': idx=top_idx(opacity_alpha(arr),k)
    else:
        rng=np.random.default_rng(1337); idx=rng.choice(n,k,replace=False)
    idx=np.sort(idx); out=arr[idx]; save_ply(dst,info,out)
    return {'source':str(src),'output':str(dst),'original_points':n,'output_points':len(out),'reduction_percent':(1-keep)*100,'method':method,'source_mb':os.path.getsize(src)/1048576,'output_mb':os.path.getsize(dst)/1048576}

def main():
    base=Path(__file__).resolve().parent; inp=base/'INPUT'; out=base/'OUTPUT'; inp.mkdir(exist_ok=True); out.mkdir(exist_ok=True)
    files=sorted(inp.glob('*.ply'))
    print('='*64); print('GAUSSIAN SPLAT PLY OPTIMIZER v1'); print('='*64)
    if not files:
        print('Brak .ply w INPUT'); input('Enter...'); return
    for p in files: print(' -',p.name)
    print('\nIle % splatów USUNĄĆ? 1=25  2=50  3=75  4=90  5=własne')
    ch=input('Wybierz [2]: ').strip() or '2'; presets={'1':25,'2':50,'3':75,'4':90}
    if ch in presets: red=float(presets[ch])
    else:
        try: red=float((input('Redukcja % [50]: ').strip() or '50').replace(',','.'))
        except: red=50.0
    red=max(0,min(99.9,red)); keep=1-red/100
    print('\nMetoda: 1=SPATIAL BALANCED [zalecane]  2=IMPORTANCE  3=OPACITY  4=RANDOM')
    m=input('Wybierz [1]: ').strip() or '1'; method={'1':'spatial','2':'importance','3':'opacity','4':'random'}.get(m,'spatial')
    run=out/f'optimized_{red:g}pct_{method}'; run.mkdir(parents=True,exist_ok=True); rep=[]
    for src in files:
        try:
            dst=run/f'{src.stem}_OPT_{red:g}pct.ply'; r=optimize(src,dst,keep,method); rep.append(r); print(f"Saved {dst.name}: {r['source_mb']:.1f} -> {r['output_mb']:.1f} MiB")
        except Exception as e:
            print('ERROR',src.name,e); rep.append({'source':str(src),'error':str(e)})
    with open(run/'optimization_report.json','w',encoding='utf-8') as f: json.dump(rep,f,indent=2,ensure_ascii=False)
    print('\nGOTOWE:',run); input('Enter...')
if __name__=='__main__': main()
