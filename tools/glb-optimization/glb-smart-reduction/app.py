# -*- coding: utf-8 -*-
"""GLB Smart Real Reduction v6.

Boundaries locked during simplification. Float32 -> compact quantized geometry
(standard glTF KHR_mesh_quantization), while preserving embedded images and UV
mapping. Surface-coverage guard is sampled and *cannot* prove watertightness.

Never silently copies the same-size source and calls it optimized.
"""
from __future__ import annotations
import argparse
from datetime import datetime
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import traceback

from glb_core import (GlbError, resolve_engine, download_engine, read_glb_index,
                      tri_count, fmt_bytes, verify_texture_equivalence,
                      manifest_summary, print_flush)
from texture_pack import repack_with_resized_images
from surface_guard import draw_samples, compare_surface

APP=Path(__file__).resolve().parent
OUTPUT_DIR='SMART_REAL_REDUCTION_V6'
EXCLUDE={'smart_real_reduction_v6','smart_lowpoly_textureguard_v5',
         'glb_lowpoly_bigglb_v4','glb_lowpoly_topology_guard',
         'glb_lowpoly_80_textures','glb_lowpoly_output'}


def gather(paths):
    found={}
    for item in paths:
        p=Path(item.strip('"')).expanduser()
        if not p.exists(): print_flush('[SKIP] Not found:',p); continue
        items=([p] if p.is_file() else p.rglob('*'))
        for f in items:
            if not f.is_file() or f.suffix.lower()!='.glb':continue
            if any(x.lower() in EXCLUDE for x in f.parts):continue
            found[str(f.resolve()).lower()]=f.resolve()
    return sorted(found.values(),key=lambda p:str(p).lower())


def output_paths(source,tex_size):
    folder=source.parent/OUTPUT_DIR
    folder.mkdir(exist_ok=True)
    tag='ORIGINAL' if tex_size==0 else f'{tex_size//1024}K'
    name=f'{source.stem}_SMART_TEX_{tag}'
    i=0
    while True:
        suffix='' if i==0 else f'_{i+1}'
        root=folder/(name+suffix)
        out=Path(str(root)+'.glb')
        report=Path(str(root)+'.report.json')
        log=Path(str(root)+'.log.txt')
        if not out.exists() and not report.exists() and not log.exists():
            return out,report,log
        i+=1


def command_gltfpack(engine,source,dst,ratio,error):
    # Crucial v6 change: DO NOT set -vpf/-vtf/-vnf (disables quantization).
    # Lock boundaries because the source has millions of open edge segments.
    return [str(engine),'-i',str(source),'-o',str(dst),
            '-si',f'{ratio:.5f}','-se',f'{error:.5f}',
            '-slb','-kn','-km','-ke','-vp','16','-vt','16','-vn','10']


def run_engine(engine,source,dst,ratio,error,log):
    dst.unlink(missing_ok=True)
    cmd=command_gltfpack(engine,source,dst,ratio,error)
    print_flush(f'  gltfpack: keep target {ratio:.0%}, error {error:.2%}, lock borders + quantization')
    with log.open('a',encoding='utf-8') as f:
        f.write('\nCOMMAND: '+subprocess.list2cmdline(cmd)+'\n')
        f.flush()
        cp=subprocess.run(cmd,cwd=APP,stdout=f,stderr=subprocess.STDOUT)
        f.write(f'EXIT {cp.returncode}\n')
    if cp.returncode!=0 or not dst.is_file():
        raise GlbError(f'gltfpack failed with exit {cp.returncode} (see {log.name})')


def check_image_materials(src,cand):
    # If gltfpack drops a unique image, do not accept candidate.
    check=verify_texture_equivalence(src,cand)
    a=src['data'];b=cand['data']
    if not b.get('materials',[]) and a.get('materials',[]):
        raise GlbError('All materials missing')
    if a.get('materials') and len(b['materials'])<len(a['materials']):
        raise GlbError(f'Material count decreased {len(a["materials"])} -> {len(b["materials"])}')
    if not check['uv_present_in_output']:
        raise GlbError('No UV in output')
    return check


def run_file(source,engine,texture_size,style,sample_count):
    output,reportfile,log=output_paths(source,texture_size)
    report={
        'application':'GLB Smart Real Reduction v6',
        'date':datetime.now().isoformat(timespec='seconds'),
        'source':str(source), 'output':None, 'style':style,
        'textures_max_px':texture_size,
        'status':'START', 'attempts':[],
        'safety_notice':('Sampled surface coverage and locked borders reduce risk, '
                         'but cannot guarantee no new holes, especially with severely open source meshes.')}
    start=time.monotonic()
    try:
        idx=read_glb_index(source)
        before=manifest_summary(idx,hash_images=False)
        report['before']=before
        n=before['triangles']
        print_flush(f'\n[FILE] {source.name} | {n:,} triangles | {fmt_bytes(source.stat().st_size)}')
        print_flush('  Sampling original surface (does not load whole geometry into RAM)...')
        src_points=draw_samples(idx,count=sample_count,seed=31)
        ref_points=draw_samples(idx,count=int(sample_count*1.5),seed=46)
        _,self_stats,_=compare_surface(src_points,ref_points)
        report['source_sampling_reference']=self_stats

        with tempfile.TemporaryDirectory(prefix='smart_real_v6_',dir=output.parent) as d:
            tmp=Path(d)
            # Baseline gltfpack repacking DOES NOT intentionally decimate.
            # Still evaluate it because gltfpack may clean degenerate pieces.
            candidates=[(1.0,0.001)]
            if style=='smart':
                candidates += [(0.88,0.008),(0.75,0.015),(0.60,0.025),(0.45,0.035),(0.30,0.05)]
            elif style=='extra':
                candidates += [(0.80,0.015),(0.65,0.025),(0.50,0.04),(0.35,0.06),(0.20,0.08)]
            else:
                raise GlbError('Unknown style')

            baseline_stats=None
            best_path=None
            best_tris=n
            best_ratio=0
            for ci,(ratio,error) in enumerate(candidates):
                candidate=tmp/'candidate.glb'
                item={'ratio':ratio,'error':error,'accepted':False}
                try:
                    run_engine(engine,source,candidate,ratio,error,log)
                    mid=read_glb_index(candidate)
                    check_image_materials(idx,mid)
                    newtris=tri_count(mid['data'])
                    if newtris>n:
                        raise GlbError(f'Triangle count grew {n} -> {newtris}')
                    cpoints=draw_samples(mid,count=int(sample_count*1.5),seed=46)
                    ok,stats,reason=compare_surface(src_points,cpoints,base_reference=self_stats)
                    item['triangles']=newtris
                    item['file_bytes']=candidate.stat().st_size
                    item['size_reduction_pct']=round(100*(1-candidate.stat().st_size/source.stat().st_size),2)
                    item['polygon_reduction_pct']=round(100*(1-newtris/max(n,1)),2)
                    item['coverage']=stats
                    item['reason']=reason
                    item['accepted']=bool(ok)
                    print_flush(f'    {"PASS" if ok else "REJECT"}: {newtris:,} triangles '
                                f'({item["polygon_reduction_pct"]:.1f}% fewer), '
                                f'file {item["size_reduction_pct"]:.1f}% smaller; {reason}')
                    if not ok:
                        # After baseline failure, continue: relaxed reduction could
                        # theoretically meet shape-coverage thresholds.
                        continue
                    if ci==0: baseline_stats=stats
                    if best_path is None or (newtris < best_tris and candidate.stat().st_size < source.stat().st_size*1.02):
                        best_path=tmp/'best_geometry.glb'
                        shutil.copyfile(candidate,best_path)
                        best_tris=newtris
                        best_ratio=ratio
                except Exception as e:
                    item['reason']=str(e)
                    print_flush('    [SKIP]',e)
                finally:
                    report['attempts'].append(item)
                    candidate.unlink(missing_ok=True)

            geom=best_path if best_path is not None else source
            report['geometry_choice']='SIMPLIFIED' if best_path else 'SOURCE_NOT_SIMPLIFIED'
            report['geometry_target_ratio']=best_ratio if best_path else None
            report['triangles_after_geometry']=best_tris if best_path else n
            stage=tmp/'final.partial.glb'
            if texture_size==0:
                shutil.copyfile(geom,stage)
                report['image_resizes']='None, images preserved'
            else:
                report['image_resizes']=repack_with_resized_images(geom,stage,texture_size,tmp)
            final=read_glb_index(stage)
            got_tris=tri_count(final['data'])
            if got_tris!=report['triangles_after_geometry']:
                raise GlbError('Texture processing unexpectedly changed triangle count')
            before_mat=idx['data'].get('materials',[])
            if before_mat and len(final['data'].get('materials',[]))<len(before_mat):
                raise GlbError('Materials disappeared')
            if idx['data'].get('images',[]) and not final['data'].get('images',[]):
                raise GlbError('Textures disappeared')
            reduced_bytes=source.stat().st_size-stage.stat().st_size
            gain=100*reduced_bytes/source.stat().st_size
            report['triangle_reduction_pct']=round(100*(1-got_tris/max(n,1)),3)
            report['file_reduction_pct']=round(gain,3)
            report['after']=manifest_summary(final,hash_images=False)
            if gain < 1.0:
                report['status']='NO_MEANINGFUL_FILE_SIZE_GAIN'
                report['failure_reason']='Less than 1% smaller. No same-sized GLB will be mislabeled as optimized.'
                print_flush(f'  [NO OUTPUT] only {gain:.2f}% file size improvement; see report')
                return False
            if best_path is None:
                output=output.with_name(output.stem+'_TEXTURE_ONLY.glb')
            stage.replace(output)
            report['status']='SUCCESS' if best_path else 'SUCCESS_TEXTURE_ONLY_GEOMETRY_UNCHANGED'
            report['output']=str(output)
            print_flush(f'  [OUTPUT] {output}')
            print_flush(f'  [REAL GAIN] Size: {gain:.2f}% smaller; triangles: {report["triangle_reduction_pct"]:.2f}% fewer')
            return True
    except Exception as e:
        report['status']='FAIL'
        report['error']=str(e)
        report['traceback']=traceback.format_exc()
        print_flush('  [FAIL]',e)
        return False
    finally:
        report['elapsed_seconds']=round(time.monotonic()-start,2)
        with reportfile.open('w',encoding='utf-8') as f:
            json.dump(report,f,indent=2,ensure_ascii=False)
        print_flush('  [REPORT]',reportfile)


def main(args=None):
    pa=argparse.ArgumentParser(description='Smart GLB size & polygon reduction without remesh')
    pa.add_argument('--install-engine',action='store_true')
    pa.add_argument('--texture-size',type=int,choices=(0,1024,2048),default=2048)
    pa.add_argument('--style',choices=('smart','extra'),default='smart')
    pa.add_argument('--samples',type=int,default=50000)
    pa.add_argument('paths',nargs='*')
    a=pa.parse_args(args)
    if a.install_engine:return download_engine()
    if not a.paths:
        pa.print_help();return 2
    if not (1000<=a.samples<=250000):
        pa.error('--samples must be 1000..250000')
    engine=resolve_engine()
    if not engine:
        print_flush('[ERROR] Missing gltfpack.exe; run INSTALL_ONCE.bat');return 2
    files=gather(a.paths)
    if not files:print_flush('[ERROR] No GLB files supplied');return 2
    ok=0
    for num,p in enumerate(files,1):
        print_flush(f'\n=========== [{num}/{len(files)}] ==========')
        ok+=int(run_file(p,engine,a.texture_size,a.style,a.samples))
    print_flush(f'\nFINISHED: {ok} OK, {len(files)-ok} FAILED / no gain')
    return 0 if ok==len(files) else 1

if __name__=='__main__':sys.exit(main())
