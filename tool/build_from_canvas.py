#!/usr/bin/env python3
"""Builds the static Pompie website from the canvas page (Website.dc.html).

The canvas page mounts the animated Pompie component (PompieOriginal.dc.html)
and the app icon component; a plain website can't, so this script draws each
Pompie as an inline SVG with the component's own CSS animations, and uses the
app icon PNG for the logo.
"""

import html
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "site"
PAGE = Path(sys.argv[1])
MASTER = Path(sys.argv[2])
ICON_PNG = Path(sys.argv[3])

# Screenshots on the canvas page (asset id -> local file).
IMAGES = {
    "12f0ac1cc52992bfd9c49746c3641d72": "/home/claude/site/tablet_map_landscape.jpg",
    "6253ed1d55137587a08c5be6f5bd5b75": "/home/claude/site/game_home_find.jpg",
    "e78ff3916d19c5bff59806ac6f23c9f8": "/home/claude/site/game_home_memory.jpg",
    "3a5422cb92893b3cdb49fa2ee0a2d190": "/home/claude/site/map.jpg",
    "c90bced507be34c6387ae70737321d70": "/home/claude/site/game_nature_count.jpg",
    "245c613dbd9fec4cc9383f945611e9e7": "/home/claude/site/tablet_game_find_landscape.jpg",
}
NAMES = {
    "12f0ac1cc52992bfd9c49746c3641d72": "ipad-map.jpg",
    "6253ed1d55137587a08c5be6f5bd5b75": "iphone-find.jpg",
    "e78ff3916d19c5bff59806ac6f23c9f8": "iphone-memory.jpg",
    "3a5422cb92893b3cdb49fa2ee0a2d190": "iphone-map.jpg",
    "c90bced507be34c6387ae70737321d70": "iphone-count.jpg",
    "245c613dbd9fec4cc9383f945611e9e7": "ipad-find.jpg",
}

master = MASTER.read_text()
pmp_css = re.search(r"<style>(.*?)</style>", master, re.S)[1]
pmp_css = pmp_css.replace("body{margin:0}", "").replace(
    "a{color:#1C3E57}a:hover{color:#0F2536}", ""
)
svg_tpl = re.search(r"(<svg .*?</svg>)", master, re.S)[1]

BLUE = dict(body="#7AAEEA", accent="#4A86D8", belly="#E8F1FC", shade="#6497DA",
            eye="#152F44", mouth="#832D29", tongue="#EC5A53")

# Poses, as in the component's script (aL/aR in degrees).
X = {
    "idle": dict(eyes="dot", mouth="smile", aL=-22, aR=22, loop="breathe", arms=["armSwayL", "armSwayR"], blink=1, ant="sway", label="idle"),
    "hello": dict(eyes="dot", mouth="smile", aL=-10, aR=-74, loop="breathe", arms=["armSwayL", "waveR"], blink=1, ant="sway", label="waving hello"),
    "talking": dict(eyes="dot", mouth="smile", talk=1, aL=14, aR=-14, loop="bob", arms=["gestL", "gestR"], blink=1, ant="sway", label="talking"),
    "surprised": dict(eyes="dot", eyeS=1.18, mouth="o", aL=58, aR=-58, loop="pop", arms=["flingL", "flingR"], ant="spring", label="surprised"),
    "thinking": dict(eyes="dot", ex=-7, ey=-9, mouth="hmm", aL=-8, aR=-22, pose="rotate(-7deg) translateX(-4px)", loop="rock", blink=1, think=1, label="thinking"),
    "hint": dict(eyes="dot", ex=9, ey=2, mouth="smile", aL=-8, aR=-50, pose="rotate(7deg) translateX(6px)", loop="nudge", arms=["", "pointR"], blink=1, label="leaning to give a hint"),
    "happy": dict(eyes="arc", mouth="smile", aL=40, aR=-40, loop="hop", arms=["flapL", "flapR"], ant="sway", sparks=1, label="happy"),
    "cheer": dict(eyes="arc", mouth="big", aL=90, aR=-90, loop="jump", arms=["pumpL", "pumpR"], ant="wiggle", sparks=3, label="cheering"),
    "sleepy": dict(eyes="dot", drowse=1, mouth="soft", aL=-26, aR=26, pose="rotate(-3deg) translateX(0px)", loop="doze", antPose="rotate(-5deg) scale(1, 0.94)", label="sleepy"),
    "sleeping": dict(eyes="closed", mouth="tiny", aL=-26, aR=26, loop="sleep", antPose="rotate(-8deg) scale(1, 0.9)", zz=1, label="sleeping"),
}

SP = [(22, 84, 20, "tw"), (346, 118, 15, "tw2"), (330, 4, 13, "tw3")]


def star(p):
    sx, sy, s = p[0], p[1], p[2]
    return (f"M{sx} {sy - s}Q{sx} {sy} {sx + s} {sy}Q{sx} {sy} {sx} {sy + s}"
            f"Q{sx} {sy} {sx - s} {sy}Q{sx} {sy} {sx} {sy - s}Z")


_n = 0


def pompie(expression: str, size: float) -> str:
    """One Pompie as inline SVG, animated with the component's CSS."""
    global _n
    _n += 1
    uid = f"pw{_n}"
    x = X.get(expression, X["idle"])
    a = lambda n: ("pmp-a-" + n) if n else ""
    arms = x.get("arms", ["", ""])
    mo = {"o": (1, 1), "yawn": (1.15, 1.35), "tiny": (0.46, 0.34)}.get(x["mouth"], (1, 1))
    ns = x.get("sparks", 0)
    v = {
        "w": size, "h": round(size * 457 / 429), "label": "Pompie, " + x["label"],
        "pose": x.get("pose", "rotate(0deg) translateX(0px)"), "settle": "", "loop": a(x["loop"]),
        "antPose": x.get("antPose", "rotate(0deg) scale(1, 1)"), "antOnce": "", "antLoop": a(x.get("ant", "")),
        "aL": x["aL"], "aR": x["aR"], "armLoopL": a(arms[0]), "armLoopR": a(arms[1]),
        "armC": BLUE["shade"], "rimO": 1, "gR": uid + "g", "gRUrl": f"url(#{uid}g)",
        "clipB": uid + "b", "clipBUrl": f"url(#{uid}b)", "clipM": uid + "m", "clipMUrl": f"url(#{uid}m)",
        "ex": x.get("ex", 0), "ey": x.get("ey", 0),
        "eyeSx": x.get("eyeS", 1), "eyeSy": 0.08 if expression == "sleeping" else x.get("eyeS", 1),
        "blink": a("drowse") if x.get("drowse") else (a("blink") if x.get("blink") else ""),
        "dotDelay": "0s", "closedDelay": "0s",
        "oDot": int(x["eyes"] == "dot"), "oArc": int(x["eyes"] == "arc"),
        "oClosed": int(x["eyes"] == "closed"), "oHalf": int(x["eyes"] == "half"),
        "oSmile": int(x["mouth"] in ("smile", "big")), "mS": 1.35 if x["mouth"] == "big" else 1,
        "talk": a("talk") if x.get("talk") else "",
        "oO": int(x["mouth"] in ("o", "yawn", "tiny")), "oSx": mo[0], "oSy": mo[1],
        "oHmm": int(x["mouth"] == "hmm"), "oSoft": int(x["mouth"] == "soft"),
        "oSpark": int(bool(ns)), "oThink": int(bool(x.get("think"))),
        "d1": a("d1"), "d2": a("d2"), "d3": a("d3"),
        "oZz": int(bool(x.get("zz"))), "z1": a("z"), "z2": a("z2"), "z3": a("z3"),
    }
    for k, col in BLUE.items():
        v["c." + k] = col
    svg = svg_tpl
    # The sparkles loop: write out its three items.
    m = re.search(r'<sc-for list="\{\{sparks\}\}"[^>]*>(.*?)</sc-for>', svg, re.S)
    item = m[1]
    items = ""
    for i, p in enumerate(SP):
        it = item.replace("{{s.d}}", star(p)).replace("{{s.cls}}", a(p[3])).replace(
            "{{s.o}}", "1" if i < ns else "0")
        items += it
    svg = svg[: m.start()] + items + svg[m.end():]

    def sub(mm):
        key = mm[1].strip()
        if key not in v:
            raise KeyError(key)
        return str(v[key])

    svg = re.sub(r"\{\{\s*([^}]+?)\s*\}\}", sub, svg)
    # Width and height on the svg itself (the component sized a wrapper).
    svg = svg.replace('width="100%" height="100%"', f'width="{v["w"]}" height="{v["h"]}"', 1)
    return f'<span class="pw-pompie" style="display: inline-block; line-height: 0">{svg}</span>'


page = PAGE.read_text()
body = re.search(r"<x-dc>(.*)</x-dc>", page, re.S)[1]
head_bits = re.search(r"<helmet>(.*?)</helmet>", body, re.S)[1]
body = re.sub(r"<helmet>.*?</helmet>", "", body, flags=re.S)
css = re.search(r"<style>(.*?)</style>", head_bits, re.S)[1]

# The app icon as the logo (and in the footer).
def icon(mm):
    size = int(float(re.search(r'size="([0-9.]+)"', mm[0])[1]))
    r = round(size * 0.2237)
    return (f'<img src="assets/pompie-icon.png" alt="" width="{size}" height="{size}" '
            f'style="display: block; border-radius: {r}px">')


body = re.sub(r'<dc-import name="IconArt"[^>]*></dc-import>', icon, body)


def mount(mm):
    tag = mm[0]
    expr = re.search(r'expression="([^"]+)"', tag)[1]
    size = float(re.search(r'size="([0-9.]+)"', tag)[1])
    return pompie(expr, size)


body = re.sub(r'<dc-import name="PompieOriginal"[^>]*></dc-import>', mount, body)
assert "dc-import" not in body and "{{" not in body, "unconverted markup left"

for blob, name in NAMES.items():
    body = body.replace(f"/_blob/{blob}", f"assets/{name}")
assert "/_blob/" not in body

# The footer line the person shortened on the canvas.
body = body.replace("Made with care .", "Made with care.")

title = "Pompie: a calm learning game for ages 3 to 6"
desc = ("Sail from island to island with Pompie to find, count and name everyday things. "
        "No ads, no accounts, nothing leaves the device. Coming soon to the App Store.")
FONT_DIR = Path(__file__).parent / "fonts"
FONTS = """<link rel="preload" href="assets/fonts/fredoka-latin-wght.woff2" as="font" type="font/woff2" crossorigin>
<style>
@font-face{font-family:'Fredoka';font-style:normal;font-display:swap;font-weight:300 700;src:url(assets/fonts/fredoka-latin-wght.woff2) format('woff2-variations'),url(assets/fonts/fredoka-latin-wght.woff2) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:'Fredoka';font-style:normal;font-display:swap;font-weight:300 700;src:url(assets/fonts/fredoka-latin-ext-wght.woff2) format('woff2-variations'),url(assets/fonts/fredoka-latin-ext-wght.woff2) format('woff2');unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
</style>"""
out = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="website">
<meta property="og:image" content="https://pompieworld.com/assets/ipad-map.jpg">
<meta property="og:url" content="https://pompieworld.com/">
<link rel="canonical" href="https://pompieworld.com/">
<meta name="theme-color" content="#E8F5FD">
<link rel="icon" type="image/png" href="assets/pompie-icon.png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
{FONTS}
<style>
html{{scroll-behavior:smooth}}

{css.strip()}
{pmp_css.strip()}
</style>
</head>
<body>
{body.strip()}
</body>
</html>
"""

if OUT.exists():
    shutil.rmtree(OUT)
(OUT / "assets").mkdir(parents=True)
(OUT / "index.html").write_text(out)
for blob, name in NAMES.items():
    shutil.copy(IMAGES[blob], OUT / "assets" / name)
from PIL import Image  # noqa: E402

icon = Image.open(ICON_PNG).convert("RGB")
icon.resize((96, 96), Image.LANCZOS).save(OUT / "assets/pompie-icon.png")
icon.resize((180, 180), Image.LANCZOS).save(OUT / "assets/apple-touch-icon.png")
(OUT / ".nojekyll").write_text("")
(OUT / "assets/fonts").mkdir()
shutil.copy(FONT_DIR / "fredoka-latin-wght-normal.woff2", OUT / "assets/fonts/fredoka-latin-wght.woff2")
shutil.copy(FONT_DIR / "fredoka-latin-ext-wght-normal.woff2", OUT / "assets/fonts/fredoka-latin-ext-wght.woff2")
shutil.copy(FONT_DIR / "LICENSE", OUT / "assets/fonts/OFL-LICENSE.txt")
(OUT / "privacy.html").write_text((Path(__file__).parent / "privacy.html").read_text().replace("<!--FONTS-->", FONTS))
print("built", OUT, len(out), "bytes")
