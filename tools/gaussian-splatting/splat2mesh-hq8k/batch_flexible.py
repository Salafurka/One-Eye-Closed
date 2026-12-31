#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Splat2Mesh HQ8K Flexible Detail v3.

Interactive drag-and-drop multi-PLY wrapper around the unchanged HQ8K v2
sampling / UV atlas / texture baker, with new optional decimation percent.
Python standard library only; heavy work is isolated in a child process per PLY.
"""
from __future__ import annotations
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import time

APP = Path(__file__).resolve().parent
ENGINE = APP / 'splat_to_mesh_hq.py'

# Detail levels affect the reconstruction source sample and Poisson resolution.
# cap is the maximum triangles after applying percentage reduction.
PROFILES = {
    'standard': {'geometry_points': 320000, 'depth': 9, 'cap': 500000, 'label': 'STANDARD (faster, close to v2)'},
    'detail': {'geometry_points': 520000, 'depth': 10, 'cap': 900000, 'label': 'DETAIL (more geometry)'},
    'ultra': {'geometry_points': 700000, 'depth': 10, 'cap': 1400000, 'label': 'ULTRA (large memory / disk requirements)'},
}
REDUCTIONS = (0, 20, 40, 60, 80)


def choose_from_menu(title, entries, default):
    print('\n' + title, flush=True)
    for key, caption in entries:
        print(f'  {key}. {caption}', flush=True)
    valid = {str(key) for key, _ in entries}
    while True:
        try:
            choice = input(f'Wybierz [{default}]: ').strip() or str(default)
        except EOFError:
            print(f'[INFO] Noninteractive input; using default {default}')
            choice = str(default)
        if choice in valid:
            return choice
        print('[ERROR] Wybierz pozycje z menu.')


def discover_plies(raw_files):
    found = []
    seen = set()
    for text in raw_files:
        p = Path(text).expanduser().resolve()
        if p.is_dir():
            paths = (child for child in sorted(p.rglob('*')) if child.is_file() and child.suffix.lower() == '.ply')
        else:
            paths = iter([p])
        for item in paths:
            ident = os.path.normcase(str(item))
            if ident not in seen:
                seen.add(ident)
                found.append(item)
    return found


def build_engine_command(source, profile, reduce, tex, tiles, outdir):
    preset = PROFILES[profile]
    return [
        sys.executable, str(ENGINE), str(source),
        '--out', str(outdir),
        '--geometry-points', str(preset['geometry_points']),
        '--depth', str(preset['depth']),
        '--target-faces', str(preset['cap']),
        '--reduce-percent', str(reduce),
        '--profile-name', profile,
        '--texture', str(tex),
        '--tiles', str(tiles),
        '--color-points', str(2400000 if tiles == 2 else 1600000),
        '--color-neighbors', '3', '--sharpness', '4.0',
    ]


def expected_glb(source, outdir, tex, tiles):
    suffix = '_4x8K' if tiles == 2 and tex == 8192 else f'_{tex}Texture'
    return outdir / (source.stem + '_LOWPOLY_HQ' + suffix + '.glb')


def main(argv=None):
    parser = argparse.ArgumentParser(description='Multi-PLY Splat2Mesh HQ8K with quality/reduction menu')
    parser.add_argument('--profile', choices=PROFILES, help='Standard, detail or ultra reconstruction profile')
    parser.add_argument('--reduce-percent', type=int, choices=REDUCTIONS, help='0/20/40/60/80%% reduction relative to raw Poisson triangles, subject to safety cap')
    parser.add_argument('--texture', type=int, choices=[4096, 8192], help='Texture size')
    parser.add_argument('--tiles', type=int, choices=[1, 2], help='1 = one atlas; 2 = 4 atlases')
    parser.add_argument('--dry-run', action='store_true', help='Only show planned commands')
    parser.add_argument('--overwrite', action='store_true', help='Allow rewriting matching existing output files')
    parser.add_argument('files', nargs='*', help='PLY files or folders (drag & drop)')
    args = parser.parse_args(argv)
    if not args.files:
        parser.print_help()
        print('\n[ERROR] Przeciagnij PLY lub folder z PLY na RUN_CHOOSE_QUALITY_MULTI_PLY.bat')
        return 2
    if not ENGINE.exists():
        print('[ERROR] Missing Splat2Mesh engine:', ENGINE)
        return 2

    paths = discover_plies(args.files)
    if not paths:
        print('[ERROR] Nie znaleziono plikow .ply')
        return 2

    print('============================================================')
    print('       SPLAT2MESH HQ8K FLEX DETAIL v3  |  MULTIPLE PLY')
    print('============================================================')
    print(f'Znaleziono {len(paths)} plik(ow) PLY. Kazdy plik bedzie osobno przeliczany.')
    print('Uwaga: wiecej detali = wiecej trójkatow, wieksze GLB i dluzsze UV baking.')
    profile = args.profile or { '1':'standard','2':'detail','3':'ultra'}[
        choose_from_menu('1. Jak szczegolowa ma byc rekonstruowana geometria?', [
            ('1', 'STANDARD: 320k source points, Poisson depth 9 (najblizej dawnej v2)'),
            ('2', 'DETAIL: 520k source points, Poisson depth 10 (wiecej detali)'),
            ('3', 'ULTRA: 700k source points, Poisson depth 10 (bardzo wymagajace)'),
        ], '1')]
    reduce = args.reduce_percent
    if reduce is None:
        reduce = int(choose_from_menu('2. O ile %% ograniczyc liczbe TROJKATOW wzgledem zrekonstruowanego mesha?', [
            ('0', '0%: bez redukcji poza limitem bezpieczenstwa (najwiecej geometrii)'),
            ('20', '20%: lekko low-poly (pozostaje ok. 80% trójkatow)'),
            ('40', '40%: srednio (pozostaje ok. 60%)'),
            ('60', '60%: mocniej (pozostaje ok. 40%)'),
            ('80', '80%: mocne low-poly (pozostaje ok. 20%)'),
        ], '20'))
    tex = args.texture or int(choose_from_menu('3. Rozdzielczosc tekstury?', [
        ('8192', '8K (zalecane HQ)'),
        ('4096', '4K (szybciej i lzej)'),
    ], '8192'))
    tiles = args.tiles or int(choose_from_menu('4. Ile atlasow?', [
        ('1', '1 atlas 8K / 4K na model (zalecane)'),
        ('2', '4 atlasy (2x2): wyzsza gestosc detalu, duzo RAM / VRAM'),
    ], '1'))

    print('\nUSTAWIENIA:')
    print(f'  Profil: {profile.upper()}, próbka: {PROFILES[profile]["geometry_points"]:,} punktow, Poisson depth {PROFILES[profile]["depth"]}')
    print(f'  Redukcja: {reduce}% wzgledem raw Poisson; limit {PROFILES[profile]["cap"]:,} trójkatow')
    print(f'  Tekstury: {tiles*tiles} x {tex} x {tex}')
    print('  Orig. PLY pozostaje nietkniety; niczego nie nadpisujemy bez --overwrite.')
    if not args.dry_run and (profile == 'ultra' or tiles == 2):
        print('\n[WARNING] Ten profil moze wymagac wielu GB RAM i sporo wolnego miejsca.')

    date = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_dir = APP / 'BATCH_REPORTS'
    report_dir.mkdir(exist_ok=True)
    summaryfile = report_dir / f'FLEX_{date}.json'
    logpath = report_dir / f'FLEX_{date}.log'
    results = []
    started = time.monotonic()
    with logpath.open('w', encoding='utf-8') as logfile:
        def say(s):
            print(s, flush=True)
            logfile.write(s+'\n')
            logfile.flush()
        say(f'Splat2Mesh HQ8K Flexible v3 | {date} | profile={profile}, reduction={reduce}, texture={tex}, tiles={tiles}')
        say(f'Sources: {len(paths)}')
        try:
            for i, p in enumerate(paths, 1):
                outdir = p.parent / (p.stem + '_SPLAT2MESH_HQ_FLEX') / f'{profile.upper()}_REDUCE{reduce}_{tiles*tiles}x{tex}'
                glb = expected_glb(p, outdir, tex, tiles)
                rec = {'input': str(p), 'output': str(glb), 'status': None}
                results.append(rec)
                say(f'\n===== [{i}/{len(paths)}] {p} =====')
                if not p.is_file() or p.suffix.lower() != '.ply':
                    rec['status'] = 'INVALID_INPUT'
                    say('[ERROR] Not an existing .ply file')
                    continue
                if glb.is_file() and glb.stat().st_size > 1000 and not args.overwrite:
                    rec['status'] = 'SKIPPED_ALREADY_EXISTS'
                    rec['size_bytes'] = glb.stat().st_size
                    say('[SKIP] Output already exists: '+str(glb))
                    continue
                command = build_engine_command(p, profile, reduce, tex, tiles, outdir)
                say('Command: '+subprocess.list2cmdline(command))
                if args.dry_run:
                    rec['status']='DRY_RUN'
                    continue
                outdir.mkdir(parents=True, exist_ok=True)
                t0 = time.monotonic()
                try:
                    with subprocess.Popen(command, cwd=APP, stdout=subprocess.PIPE,
                                          stderr=subprocess.STDOUT, text=True,
                                          encoding='utf-8', errors='replace', bufsize=1) as proc:
                        for line in proc.stdout:
                            say(line.rstrip('\r\n'))
                        exit_code = proc.wait()
                    rec['exit_code'] = exit_code
                    rec['seconds'] = round(time.monotonic()-t0, 1)
                    if exit_code == 0 and glb.is_file() and glb.stat().st_size > 1000:
                        rec['status'] = 'OK'
                        rec['size_bytes'] = glb.stat().st_size
                        rep_file = outdir / 'REPORT_HQ_REBUILD.json'
                        if rep_file.is_file():
                            try:
                                rep = json.loads(rep_file.read_text(encoding='utf-8'))
                                rec['triangles'] = rep.get('triangles_total')
                                rec['original_reconstruction_triangles'] = rep.get('triangles_raw_before_decimation')
                                rec['actual_reduction_percent'] = rep.get('actual_reduce_percent_from_raw')
                            except (ValueError, OSError) as exc:
                                say(f'[WARN] Cannot parse report: {exc}')
                        say(f'[OK] {glb} | {rec.get("triangles", "?")} triangles | {rec["size_bytes"] / (1024*1024):.1f} MiB')
                    else:
                        rec['status']='FAILED'
                        say(f'[FAIL] exit={exit_code}; output missing/empty: {glb}')
                except OSError as exc:
                    rec['status']='PROCESS_ERROR'
                    rec['error']=str(exc)
                    say('[FAIL] '+str(exc))
        except KeyboardInterrupt:
            say('[STOP] User interrupted process')
        finally:
            for rec in results:
                if rec['status'] is None:
                    rec['status']='INTERRUPTED'
            summary = {'version':'3.0', 'settings':{'profile':profile,'reduction_percent':reduce,'texture_size':tex,'tiles':tiles},
                       'results':results, 'elapsed_seconds':round(time.monotonic()-started,1), 'log':str(logpath)}
            summaryfile.write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
            say(f'\nSUMMARY: OK={sum(r["status"]=="OK" for r in results)}, FAILED={sum(r["status"] in ("FAILED","PROCESS_ERROR","INVALID_INPUT") for r in results)}, SKIPPED={sum(r["status"]=="SKIPPED_ALREADY_EXISTS" for r in results)}')
            say('Reports: '+str(summaryfile))
    return 0 if all(r['status'] in ('OK','SKIPPED_ALREADY_EXISTS','DRY_RUN') for r in results) else 1


if __name__ == '__main__':
    raise SystemExit(main())
