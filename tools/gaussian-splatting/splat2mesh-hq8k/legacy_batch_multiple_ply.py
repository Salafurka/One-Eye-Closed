#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Splat2Mesh HQ8K v2 multi-file launcher (standard library only).

Runs one source PLY at a time in its own process to release memory between
conversions.  Does not modify the source PLY.  Engine: splat_to_mesh_hq.py.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import shlex
import subprocess
import sys
import time

APP_DIR = Path(__file__).resolve().parent
ENGINE = APP_DIR / "splat_to_mesh_hq.py"

MODES = {
    "rebuild-8k": {
        "args": ["--geometry-points", "320000", "--target-faces", "220000",
                 "--depth", "9", "--color-points", "1600000", "--texture", "8192",
                 "--tiles", "1", "--opacity-min", "0.10"],
        "suffix": "_LOWPOLY_HQ_8192Texture.glb",
        "requires_previous_glb": False,
    },
    "rebake-8k": {
        "args": ["--reuse-existing", "--color-points", "1600000", "--texture", "8192",
                 "--tiles", "1", "--color-neighbors", "3", "--sharpness", "4.0"],
        "suffix": "_LOWPOLY_HQ_REBAKED_8192Texture.glb",
        "requires_previous_glb": True,
    },
    "rebake-4x8k": {
        "args": ["--reuse-existing", "--color-points", "2400000", "--texture", "8192",
                 "--tiles", "2", "--color-neighbors", "3", "--sharpness", "4.0"],
        "suffix": "_LOWPOLY_HQ_REBAKED_4x8K.glb",
        "requires_previous_glb": True,
    },
    "rebake-4k-test": {
        "args": ["--reuse-existing", "--color-points", "500000", "--texture", "4096", "--tiles", "1"],
        "suffix": "_LOWPOLY_HQ_REBAKED_4096Texture.glb",
        "requires_previous_glb": True,
    },
}


def canonical_path(p: str) -> Path:
    return Path(p).expanduser().resolve()


def expected_glb(path: Path, mode: str) -> Path:
    return path.parent / (path.stem + "_SPLAT2MESH_HQ") / (path.stem + MODES[mode]["suffix"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Splat2Mesh HQ8K v2: process multiple original Gaussian PLY files sequentially")
    ap.add_argument("--mode", choices=MODES, default="rebuild-8k")
    ap.add_argument("--dry-run", action="store_true", help="Validate input list and display commands; do not convert")
    ap.add_argument("--skip-existing", action="store_true", help="Do not reconvert if expected GLB already exists")
    ap.add_argument("files", nargs="*", help="One or more original 3DGS .ply files")
    args = ap.parse_args(argv)

    if not args.files:
        ap.print_help()
        print("\n[ERROR] Przeciagnij jeden lub kilka plikow .ply na odpowiedni BAT.")
        return 2
    if not ENGINE.is_file():
        print(f"[ERROR] Missing converter engine: {ENGINE}")
        return 2

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_dir = APP_DIR / "BATCH_REPORTS"
    report_dir.mkdir(parents=True, exist_ok=True)
    logfile = report_dir / f"batch_{args.mode}_{stamp}.log"
    summaryfile = report_dir / f"batch_{args.mode}_{stamp}.json"
    records = []

    def say(message, logfp):
        print(message, flush=True)
        logfp.write(message + "\n")
        logfp.flush()

    # Drag/drop accepts individual PLY files and whole folders (recursive).
    # This helps when Land_1..Land_7 live in separate subfolders.
    seen = set()
    candidates = []
    def add_candidate(path):
        key = str(path).casefold()
        if key not in seen:
            candidates.append(path)
            seen.add(key)
    for entry in args.files:
        path = canonical_path(entry)
        if path.is_dir():
            for child in sorted(path.rglob("*"), key=lambda x: str(x).casefold()):
                if child.is_file() and child.suffix.lower() == ".ply":
                    add_candidate(child.resolve())
        else:
            add_candidate(path)

    started = time.monotonic()
    with logfile.open("w", encoding="utf-8") as logfp:
        say("SPLAT2MESH HQ8K - MULTIPLE PLY / sequential batch", logfp)
        say(f"Mode: {args.mode} | Files: {len(candidates)} | Dry-run: {args.dry_run}", logfp)
        say(f"Log: {logfile}", logfp)

        try:
            for index, path in enumerate(candidates, 1):
                say(f"\n==== [{index}/{len(candidates)}] {path.name} ====", logfp)
                out = expected_glb(path, args.mode)
                rec = {"source": str(path), "expected_glb": str(out), "status": None}
                records.append(rec)

                if path.suffix.lower() != ".ply" or not path.is_file():
                    rec["status"] = "INVALID_INPUT"
                    say("[ERROR] Source must exist and have .ply extension", logfp)
                    continue

                if MODES[args.mode]["requires_previous_glb"]:
                    old_glb = path.parent / (path.stem + "_LOWPOLY") / (path.stem + "_LOWPOLY_TEXTURED.glb")
                    if not old_glb.is_file():
                        rec["status"] = "MISSING_OLD_GLB"
                        say("[ERROR] REBAKE requires existing: " + str(old_glb), logfp)
                        continue

                if args.skip_existing and out.is_file() and out.stat().st_size > 0:
                    rec["status"] = "SKIPPED_EXISTING"
                    say(f"[SKIP] Already generated: {out}", logfp)
                    continue

                command = [sys.executable, str(ENGINE), str(path), *MODES[args.mode]["args"]]
                say("Output: " + str(out), logfp)
                if args.dry_run:
                    rec["status"] = "DRY_RUN"
                    say("[DRY RUN] " + subprocess.list2cmdline(command), logfp)
                    continue

                this_started = time.monotonic()
                try:
                    with subprocess.Popen(
                        command, cwd=APP_DIR, stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
                        bufsize=1,
                    ) as proc:
                        assert proc.stdout is not None
                        for line in proc.stdout:
                            say(line.rstrip("\r\n"), logfp)
                        code = proc.wait()
                    rec["exit_code"] = code
                    rec["elapsed_seconds"] = round(time.monotonic() - this_started, 2)
                    if code == 0 and out.is_file() and out.stat().st_size > 0:
                        rec["status"] = "OK"
                        rec["output_bytes"] = out.stat().st_size
                        say("[OK] " + str(out), logfp)
                    else:
                        rec["status"] = "FAILED"
                        say(f"[ERROR] Converter exit={code}; expected GLB missing or empty: {out}", logfp)
                except OSError as exc:
                    rec["status"] = "LAUNCH_ERROR"
                    rec["error"] = str(exc)
                    say("[ERROR] Process failed: " + str(exc), logfp)
        except KeyboardInterrupt:
            say("[STOP] Interrupted by user", logfp)
            for rec in records:
                if rec["status"] is None:
                    rec["status"] = "INTERRUPTED"
        finally:
            counts = {status: sum(r["status"] == status for r in records)
                      for status in sorted({r["status"] for r in records})}
            summary = {
                "app": "splat2mesh_hq8k_batch_multiple_ply",
                "source_engine": "Splat2Mesh HQ8K v2",
                "mode": args.mode,
                "created_at": datetime.now().isoformat(timespec="seconds"),
                "total_inputs": len(candidates),
                "counts": counts,
                "elapsed_seconds": round(time.monotonic() - started, 2),
                "records": records,
                "log_file": str(logfile),
            }
            summaryfile.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
            say("\n==== FINISHED ====", logfp)
            for status, count in counts.items():
                say(f"{status}: {count}", logfp)
            say("Summary: " + str(summaryfile), logfp)
    return 0 if all(r["status"] in ("OK", "SKIPPED_EXISTING", "DRY_RUN") for r in records) else 1


if __name__ == "__main__":
    sys.exit(main())
