#!/usr/bin/env python3
"""Remplace l'ancien package par le nouveau (même longueur) dans les assets .br / .zip."""
import os, subprocess, sys, tempfile, zipfile

OLD, NEW = sys.argv[1].encode(), sys.argv[2].encode()
assert len(OLD) == len(NEW), "longueurs différentes"

def patch_zip(src, dst):
    changed = 0
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w") as zout:
        for info in zin.infolist():
            data = zin.read(info)
            if OLD in data:
                data = data.replace(OLD, NEW); changed += 1
            zout.writestr(info, data, compress_type=info.compress_type)
    return changed

def patch_file(src, dst):
    if zipfile.is_zipfile(src):
        return patch_zip(src, dst)
    data = open(src, "rb").read()
    if OLD not in data:
        return 0
    open(dst, "wb").write(data.replace(OLD, NEW))
    return 1

for path in sys.argv[3:]:
    if not os.path.isfile(path):
        continue
    with tempfile.TemporaryDirectory() as td:
        raw, out = os.path.join(td, "raw"), os.path.join(td, "out")
        br = path.endswith(".br")
        if br:
            with open(raw, "wb") as f:
                subprocess.run(["brotli", "-d", "-c", path], stdout=f, check=True)
        else:
            raw = path
        n = patch_file(raw, out)
        print(f"{path}: {n} élément(s) modifié(s)", flush=True)
        if n:
            if br:
                with open(path, "wb") as f:
                    subprocess.run(["brotli", "-q", "6", "-c", out], stdout=f, check=True)
            else:
                os.replace(out, path)
