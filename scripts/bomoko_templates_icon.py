#!/usr/bin/env python3
"""Remplace les icônes par défaut des modèles de projet (core.cgt) par une icône aux couleurs du drapeau de la RDC."""
import io, math, os, sys, zipfile
try:
    from PIL import Image, ImageDraw
except Exception:
    Image = None

BLUE, RED, YEL = (0, 127, 255), (206, 16, 33), (247, 214, 24)

def star_pts(cx, cy, R, r=None):
    r = r or R * 0.382
    return [(cx + (R if i % 2 == 0 else r) * math.sin(math.pi * i / 5),
             cy - (R if i % 2 == 0 else r) * math.cos(math.pi * i / 5)) for i in range(10)]

STAR = star_pts(34, 34, 14)
def band(c1, c2):  # bande entre les droites x+y=c1 et x+y=c2 (grille 108)
    return [(-20, c1 + 20), (c1 + 20, -20), (c2 + 20, -20), (-20, c2 + 20)]
BANDS = [(band(89, 127), YEL), (band(96, 120), RED)]

def vec(paths, bgcolor=None):
    body = ""
    if bgcolor:
        body += f'  <path android:fillColor="{bgcolor}" android:pathData="M0,0h108v108h-108z"/>\n'
    for pts, col in paths:
        d = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"
        body += f'  <path android:fillColor="#{col[0]:02X}{col[1]:02X}{col[2]:02X}" android:pathData="{d}"/>\n'
    return ('<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
            '    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
            + body + '</vector>\n').encode()

XML_BG = vec(BANDS, "#007FFF")
XML_FG = vec([(STAR, YEL)])

def render(size, layer, mask=None):
    k = 4; S = size * k; u = S / 108.0
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if layer in ("bg", "full"):
        d.rectangle([0, 0, S, S], fill=BLUE + (255,))
        for pts, col in BANDS:
            d.polygon([(x * u, y * u) for x, y in pts], fill=col + (255,))
    if layer in ("fg", "full"):
        d.polygon([(x * u, y * u) for x, y in STAR], fill=YEL + (255,))
    if mask:
        m = Image.new("L", (S, S), 0); md = ImageDraw.Draw(m)
        if mask == "round": md.ellipse([0, 0, S - 1, S - 1], fill=255)
        else: md.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill=255)
        im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", (S, S), 0), m))
    return im.resize((size, size), Image.LANCZOS)

SUFFIXES = (".ftl", ".peb", ".vm", ".tmpl", ".mustache")
done = []
def new_content(name, data):
    low = name.lower()
    for s in SUFFIXES:
        if low.endswith(s): low = low[: -len(s)]
    base = os.path.basename(low)
    if "ic_launcher" not in base or not ("mipmap" in low or "drawable" in low): return None
    stem, ext = os.path.splitext(base)
    if ext == ".xml":
        if "foreground" in stem: return XML_FG
        if "background" in stem: return XML_BG
        return None
    if ext in (".png", ".webp") and Image:
        try: size = Image.open(io.BytesIO(data)).size[0]
        except Exception: return None
        if "monochrome" in stem: return None
        layer = "fg" if "foreground" in stem else "bg" if "background" in stem else "full"
        mask = None if layer != "full" else ("round" if "round" in stem else "squircle")
        out = io.BytesIO(); render(size, layer, mask).save(out, "PNG" if ext == ".png" else "WEBP", lossless=True)
        return out.getvalue()
    return None

def process(data, label=""):
    if not zipfile.is_zipfile(io.BytesIO(data)): return data, 0
    src, dst, n = zipfile.ZipFile(io.BytesIO(data)), io.BytesIO(), 0
    with zipfile.ZipFile(dst, "w") as out:
        for info in src.infolist():
            b = src.read(info)
            nb = new_content(info.filename, b)
            if nb is not None:
                done.append(label + info.filename); b = nb; n += 1
            else:
                b2, k = process(b, label + info.filename + "!")
                if k: b, n = b2, n + k
            out.writestr(info, b, compress_type=info.compress_type)
    return dst.getvalue(), n

if __name__ == "__main__":
    if not Image: print("ATTENTION: Pillow absent, icônes PNG/WEBP ignorées (XML seulement)")
    for path in sys.argv[1:]:
        if not os.path.isfile(path): print("absent:", path); continue
        data = open(path, "rb").read()
        new, n = process(data)
        print(f"{path}: {n} icône(s) remplacée(s)")
        for x in done[:40]: print("  -", x)
        if n: open(path, "wb").write(new)
        elif not zipfile.is_zipfile(path): print("ATTENTION: fichier non zip, rien fait")
