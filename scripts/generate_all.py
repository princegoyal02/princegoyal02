"""
Run every generator in the right order.

  python scripts/generate_all.py            # static artwork + data assets from cached data
  python scripts/generate_all.py --fetch    # refresh GitHub data first (GITHUB_TOKEN optional)
  python scripts/generate_all.py --dynamic  # only the data/time-dependent assets (what the workflow runs)
  python scripts/generate_all.py --header   # also rebuild the GIF header (slow, needs Pillow + numpy)

Each generator is isolated: if one fails, the others still run and the previous
output file of the failed one is left untouched, so the profile never breaks.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent

STATIC = ["generate_identity.py", "generate_nova.py", "generate_projects.py", "generate_techstack.py", "generate_footer.py"]
DYNAMIC = ["generate_observatory.py", "generate_orbits.py", "generate_constellation.py", "generate_statistics.py", "generate_waveform.py"]


def run(script: str, *args: str) -> bool:
    started = time.time()
    proc = subprocess.run([sys.executable, str(HERE / script), *args], capture_output=True, text=True)
    status = "ok" if proc.returncode == 0 else "FAILED"
    print(f"[{status:6s}] {script} ({time.time() - started:.1f}s)")
    if proc.stdout.strip():
        print("         " + proc.stdout.strip().replace("\n", "\n         "))
    if proc.returncode != 0:
        print("         " + proc.stderr.strip()[-1500:].replace("\n", "\n         "))
    return proc.returncode == 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--dynamic", action="store_true", help="data/time-dependent assets only")
    parser.add_argument("--header", action="store_true", help="also rebuild the animated GIF header")
    args = parser.parse_args()

    ok = True
    if args.fetch:
        ok &= run("github_data.py")
    scripts = DYNAMIC if args.dynamic else STATIC + DYNAMIC
    for script in scripts:
        ok &= run(script)
    if args.header:
        ok &= run("generate_header.py")
    if not args.dynamic:
        ok &= run("build_preview.py")
    print("done" if ok else "done with failures (previous assets kept for the failed steps)")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
