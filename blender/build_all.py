"""Rebuild every runtime asset from the Python/bpy generators (the offline "asset factory").

Usage:
  blender -b --factory-startup --python blender/build_all.py            # everything
  blender -b --factory-startup --python blender/build_all.py -- arch car guests
  blender -b --factory-startup --python blender/build_all.py -- props  # prop packs only
  blender -b --factory-startup --python blender/build_all.py -- manifest  # re-scan GLB outputs only

Groups: textures, arch, car, guests, props, collectibles, manifest.
Each generator runs in its own fresh Blender process (factory startup) so scenes never leak between them.
"""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BLENDER = os.environ.get("BLENDER", sys.argv[0] if os.path.basename(sys.argv[0]).lower().startswith("blender") else "blender")

GROUPS = {
    "textures": ["gen_textures.py"],
    "arch": ["gen_arch.py"],
    "car": ["gen_car.py"],
    "guests": ["gen_guests.py"],
    "props": ["gen_props_lounge.py", "gen_props_pool.py", "gen_props_party.py", "gen_props_suite.py"],
    "collectibles": ["gen_collectibles.py"],
}
ORDER = ["textures", "arch", "car", "guests", "props", "collectibles", "manifest"]


def run_script(script):
    t0 = time.time()
    print(f"\n===== {script} =====", flush=True)
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", os.path.join(HERE, script)],
                       cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    tail = [ln for ln in r.stdout.splitlines() if any(k in ln for k in ("Error", "Traceback", "ASSET_META", "EXPORTED", "OK", "DONE", "RENDERED", "MANIFEST"))]
    for ln in tail[-30:]:
        print("   ", ln)
    if r.returncode != 0:
        print(r.stdout[-3000:])
        raise SystemExit(f"{script} failed with exit code {r.returncode}")
    print(f"--- {script} ok ({time.time() - t0:.1f}s)", flush=True)


def run_manifest():
    t0 = time.time()
    print("\n===== gen_manifest.py =====", flush=True)
    for py in ("python", "py"):
        try:
            r = subprocess.run([py, os.path.join(ROOT, "scripts", "gen_manifest.py")], cwd=ROOT, text=True, encoding="utf-8", errors="replace")
            if r.returncode == 0:
                print(f"--- manifest ok ({time.time() - t0:.1f}s)", flush=True)
                return
            break
        except FileNotFoundError:
            continue
    raise SystemExit("manifest failed: python not found")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    want = set(ORDER) if not args else set(args)
    if not args or (want & {"textures", "arch", "car", "guests", "props", "collectibles"}):
        if "manifest" not in (want if args else ORDER):
            want.add("manifest")
    for g in ORDER:
        if g not in want:
            continue
        if g == "manifest":
            run_manifest()
        else:
            for s in GROUPS[g]:
                run_script(s)
    print("\nBUILD_ALL_DONE", sorted(want))


main()
