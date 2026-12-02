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
XML_MONO = vec([(band(89, 127), (0, 0, 0)), (STAR, (0, 0, 0))])

import re
DAY = {"brand_header": "#0066CC", "brand_on_header": "#FFFFFF", "brand_primary": "#0066CC", "brand_on_primary": "#FFFFFF",
       "brand_primary_container": "#D6E8FF", "brand_on_primary_container": "#00294D", "brand_accent": "#F7D618",
       "brand_on_accent": "#1C1B1F", "brand_secondary_container": "#FFF3B0", "brand_on_secondary_container": "#3D3300",
       "brand_tertiary": "#CE1021", "surface_background": "#FFFFFF", "on_surface": "#1C1B1F"}
NIGHT = {"brand_header": "#00305E", "brand_on_header": "#FFFFFF", "brand_primary": "#7DB7FF", "brand_on_primary": "#00294D",
         "brand_primary_container": "#004785", "brand_on_primary_container": "#D6E8FF", "brand_accent": "#F7D618",
         "brand_on_accent": "#1C1B1F", "brand_secondary_container": "#4D4200", "brand_on_secondary_container": "#FFF3B0",
         "brand_tertiary": "#FF8A93", "surface_background": "#121316", "on_surface": "#E3E2E6"}
def recolor(data, night):
    pal = NIGHT if night else DAY
    t = data.decode("utf-8")
    for k, v in pal.items():
        t = re.sub(r'(<color name="%s">)#[0-9A-Fa-f]{6,8}(</color>)' % k, r"\g<1>%s\g<2>" % v, t)
    return t.encode("utf-8")

EMPTY_LAYOUT = '''<?xml version="1.0" encoding="utf-8"?>
<androidx.constraintlayout.widget.ConstraintLayout
    xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    xmlns:tools="http://schemas.android.com/tools"
    android:layout_width="match_parent"
    android:layout_height="match_parent">

    <com.google.android.material.appbar.AppBarLayout
        android:id="@+id/appbar"
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:background="@color/brand_header"
        app:layout_constraintTop_toTopOf="parent"
        app:layout_constraintStart_toStartOf="parent"
        app:layout_constraintEnd_toEndOf="parent">

        <com.google.android.material.appbar.MaterialToolbar
            android:id="@+id/toolbar"
            android:layout_width="match_parent"
            android:layout_height="?attr/actionBarSize"
            android:background="@color/brand_header"
            app:title="@string/app_name"
            app:titleTextColor="@color/brand_on_header" />
    </com.google.android.material.appbar.AppBarLayout>

    <com.google.android.material.card.MaterialCardView
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_marginStart="28dp"
        android:layout_marginEnd="28dp"
        app:cardBackgroundColor="@color/brand_primary_container"
        app:cardCornerRadius="24dp"
        app:cardElevation="0dp"
        app:strokeWidth="0dp"
        app:layout_constraintTop_toBottomOf="@id/appbar"
        app:layout_constraintBottom_toBottomOf="parent"
        app:layout_constraintStart_toStartOf="parent"
        app:layout_constraintEnd_toEndOf="parent"
        app:layout_constraintVertical_bias="0.4">

        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:gravity="center"
            android:orientation="vertical"
            android:padding="32dp">

            <TextView
                android:id="@+id/text_view"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:text="Hello user!"
                android:textColor="@color/brand_on_primary_container"
                android:textSize="30sp"
                android:textStyle="bold" />

            <LinearLayout
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginTop="16dp"
                android:layout_marginBottom="16dp"
                android:orientation="horizontal">

                <View android:layout_width="22dp" android:layout_height="6dp" android:background="@color/brand_accent" />
                <View android:layout_width="44dp" android:layout_height="6dp" android:background="@color/brand_tertiary" />
                <View android:layout_width="22dp" android:layout_height="6dp" android:background="@color/brand_accent" />
            </LinearLayout>

            <TextView
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:alpha="0.75"
                android:text="Créé avec Bomoko CODE"
                android:textColor="@color/brand_on_primary_container"
                android:textSize="14sp" />
        </LinearLayout>
    </com.google.android.material.card.MaterialCardView>

</androidx.constraintlayout.widget.ConstraintLayout>
'''.encode("utf-8")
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
    if low.endswith("/res/values/colors.xml") or low.endswith("/res/values-night/colors.xml"):
        return recolor(data, "values-night" in low)
    if low.endswith("emptyactivity/app/src/main/res/layout/activity_main.xml"):
        return EMPTY_LAYOUT
    if "ic_launcher" not in base or not ("mipmap" in low or "drawable" in low): return None
    stem, ext = os.path.splitext(base)
    if ext == ".xml":
        if "monochrome" in stem: return XML_MONO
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
