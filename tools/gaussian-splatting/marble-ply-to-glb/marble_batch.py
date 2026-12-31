from __future__ import annotations
import datetime, json, re, shutil, subprocess, sys, zipfile
from pathlib import Path
from glb_scene_tools import inverse_marble_matrix, wrap_with_matrix, combine_glbs

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / 'INPUT'
OUTPUT = ROOT / 'OUTPUT'


def land_id(path: Path):
    m = re.search(r'(?:land[_ -]?)?(\d+)', path.stem, re.I)
    return int(m.group(1)) if m else None


def read_marble_scene(zip_path: Path, log=None):
    """Read Marble scene manifest without assuming exactly one splat.

    Marble packages may contain multiple splat entries.  The separately
    exported PLY is normally the world/splat export selected by the user, so
    we use the first scene splat transform as the package-space anchor and
    keep all transforms in metadata.  Multiple splats no longer abort batch.
    """
    with zipfile.ZipFile(zip_path) as z:
        candidates = []
        for n in z.namelist():
            if n.lower().endswith('scene.json') and '__MACOSX' not in n:
                try:
                    d = json.loads(z.read(n).decode('utf-8'))
                    if d.get('splats'):
                        candidates.append((n, d))
                except Exception:
                    pass
        if not candidates:
            raise ValueError(f'{zip_path.name}: no scene.json with splats found')
        name, d = candidates[0]
        splats = d.get('splats', [])
        if not splats:
            raise ValueError(f'{zip_path.name}: scene.json contains no splats')
        if len(splats) > 1 and log:
            log(f'LAND package {zip_path.name}: scene.json contains {len(splats)} splats; continuing instead of aborting.')
        transform = splats[0].get('transform', {})
        return name, d, transform, [x.get('transform', {}) for x in splats]


def _should_ignore(path: Path):
    parts = {x.lower() for x in path.parts}
    return any(x in parts for x in {'output', '.venv', '__pycache__', 'example'})


def _collect_files(base: Path):
    zips = []
    plys = []
    if not base.exists():
        return zips, plys
    for p in base.rglob('*'):
        if not p.is_file() or _should_ignore(p):
            continue
        ext = p.suffix.lower()
        if ext == '.zip':
            zips.append(p)
        elif ext == '.ply':
            plys.append(p)
    return sorted(zips), sorted(plys)


def scan_input():
    INPUT.mkdir(exist_ok=True)

    # First choice: everything inside INPUT, including subfolders.
    zips, plys = _collect_files(INPUT)
    scan_root = INPUT

    # Fallback: if INPUT is empty, scan the whole application folder.
    if not zips and not plys:
        zips, plys = _collect_files(ROOT)
        scan_root = ROOT

    zmap = {}
    pmap = {}
    for p in zips:
        i = land_id(p)
        if i is not None and i not in zmap:
            zmap[i] = p
    for p in plys:
        i = land_id(p)
        if i is not None and i not in pmap:
            pmap[i] = p

    ids = sorted(set(zmap) & set(pmap))
    missing_zip = sorted(set(pmap) - set(zmap))
    missing_ply = sorted(set(zmap) - set(pmap))
    return [(i, zmap[i], pmap[i]) for i in ids], missing_zip, missing_ply, zips, plys, scan_root


def convert_pair(idx, zp, pp, preset, root_out, log):
    scene_name, scene_doc, transform, all_transforms = read_marble_scene(zp, log)
    land_out = root_out / f'Land_{idx}'
    raw = land_out / 'raw_marble_ply_space'
    aligned = land_out / 'aligned_source_layout_space'
    raw.mkdir(parents=True, exist_ok=True)
    aligned.mkdir(parents=True, exist_ok=True)

    (land_out / 'scene.json').write_text(json.dumps(scene_doc, indent=2), encoding='utf-8')
    shutil.copy2(zp, land_out / zp.name)
    shutil.copy2(pp, land_out / pp.name)

    cmd = [
        sys.executable, '-u', str(ROOT / 'splat_to_glb.py'), str(pp),
        '--output', str(raw), '--preset', preset, '--regions', 'all',
        '--method', 'surface', '--opacity', '0.05', '--flatness', '0.55'
    ]
    log(f'LAND {idx}: converting {pp.name} ...')
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, encoding='utf-8', errors='replace')
    assert p.stdout is not None
    for line in p.stdout:
        log(line.rstrip())
    if p.wait():
        raise RuntimeError(f'Land {idx}: converter failed; see log above')

    regions = sorted(raw.glob('region_*.glb'))
    if not regions:
        raise RuntimeError(f'Land {idx}: no region GLBs were produced')

    raw_scene = raw / 'scene.glb'
    if not raw_scene.exists():
        if len(regions) == 1:
            shutil.copy2(regions[0], raw_scene)
        else:
            combine_glbs(regions, raw_scene)

    inv = inverse_marble_matrix(transform)
    meta = {
        'source_zip': zp.name,
        'source_ply': pp.name,
        'scene_json_path': scene_name,
        'transform_from_marble': transform,
        'all_scene_splat_transforms': all_transforms,
        'applied': 'inverse scene transform (remove Marble translation/rotation/scale)'
    }

    for r in regions:
        wrap_with_matrix(r, aligned / r.name, inv, meta)

    land_scene = aligned / f'Land_{idx}.glb'
    wrap_with_matrix(raw_scene, land_scene, inv, meta)
    # convenient top-level copy
    shutil.copy2(land_scene, root_out / f'Land_{idx}.glb')
    (land_out / 'alignment.json').write_text(json.dumps(meta, indent=2), encoding='utf-8')
    log(f'LAND {idx}: saved {land_scene}')
    return root_out / f'Land_{idx}.glb'


def choose_preset():
    print('\nJakosc konwersji:')
    print('  1 = test   (najszybciej)')
    print('  2 = high   (zalecane)')
    print('  3 = ultra  (najwolniej / najciezej)')
    try:
        v = input('Wybierz [2]: ').strip()
    except EOFError:
        v = ''
    return {'1': 'test', '2': 'high', '3': 'ultra', '': 'high'}.get(v, 'high')


def main():
    print('=' * 72)
    print('MARBLE ZIP + PLY -> GLB BATCH  v6  (FULL SURFACE + MULTI-SPLAT FIX)')
    print('=' * 72)
    print(f'Folder INPUT: {INPUT}')
    print('Wrzuć pary np. Land_1.zip + Land_1.ply, ... Land_7.zip + Land_7.ply')

    pairs, missing_zip, missing_ply, zips, plys, scan_root = scan_input()
    print(f'\nSkanowany folder: {scan_root}')
    print(f'Znaleziono ZIP: {len(zips)} | PLY: {len(plys)} | poprawnych par: {len(pairs)}')
    if zips:
        print('\nZIP znalezione:')
        for f in zips:
            print('  ', f)
    if plys:
        print('\nPLY znalezione:')
        for f in plys:
            print('  ', f)

    if missing_zip:
        print('Brak ZIP dla landow:', ', '.join(map(str, missing_zip)))
    if missing_ply:
        print('Brak PLY dla landow:', ', '.join(map(str, missing_ply)))

    if not pairs:
        print('\nBRAK PAR DO KONWERSJI.')
        print('Nazwy musza zawierac numer landu, np. Land_1.zip i Land_1.ply')
        print('Mozesz wrzucic pliki bezposrednio do INPUT, do podfolderow INPUT albo obok pliku START_MARBLE_BATCH.bat.')
        return 2
    if len(pairs) > 7:
        print('Za duzo par. Maksymalnie 7 landow.')
        return 2

    print('\nPary:')
    for idx, z, p in pairs:
        print(f'  Land {idx}: {z.name}  +  {p.name}')

    preset = choose_preset()
    out = OUTPUT / f'Marble_batch_{datetime.datetime.now():%Y%m%d_%H%M%S}'
    out.mkdir(parents=True, exist_ok=True)
    log_path = out / 'conversion.log'

    def log(s):
        print(s, flush=True)
        with log_path.open('a', encoding='utf-8') as f:
            f.write(s + '\n')

    log(f'Preset: {preset}')
    scenes = []
    failures = []
    for idx, z, p in pairs:
        try:
            scenes.append(convert_pair(idx, z, p, preset, out, log))
        except Exception as e:
            failures.append((idx, repr(e)))
            log(f'LAND {idx} BLAD: {repr(e)}')
            log(f'LAND {idx}: pomijam i przechodze do kolejnego landu.')

    if scenes:
        all_scene = out / 'ALL_LANDS_scene.glb'
        if len(scenes) == 1:
            shutil.copy2(scenes[0], all_scene)
        else:
            combine_glbs(scenes, all_scene)

    log('')
    log('GOTOWE')
    log(f'Output: {out}')
    log(f'Poprawnie skonwertowane landy: {len(scenes)}/{len(pairs)}')
    if scenes:
        log('Kazdy Land osobno: Land_X.glb')
        log('Scena zbiorcza: ALL_LANDS_scene.glb')
    if failures:
        log('Bledy: ' + '; '.join(f'Land {i}: {e}' for i,e in failures))
    return 0 if scenes else 1


if __name__ == '__main__':
    raise SystemExit(main())
