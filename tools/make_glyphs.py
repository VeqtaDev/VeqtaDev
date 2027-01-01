"""Contours des lettres de la carte d'activité : python make_glyphs.py allo-latin-full-normal.woff2"""
import json, os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.varLib.instancer import instantiateVariableFont

CHARS = "".join(chr(c) for c in range(32, 127)) + "·"


class Rec(BasePen):
    def __init__(self, gs):
        super().__init__(gs)
        self.out = []

    def _moveTo(self, p):
        self.out += ["M", *map(round, p)]

    def _lineTo(self, p):
        self.out += ["L", *map(round, p)]

    def _qCurveToOne(self, a, b):
        self.out += ["Q", *map(round, a), *map(round, b)]

    def _curveToOne(self, a, b, c):
        self.out += ["C", *map(round, a), *map(round, b), *map(round, c)]

    def _closePath(self):
        self.out.append("Z")


atlas = {"license": "Allo outlines, SIL Open Font License 1.1", "fonts": {}}
for key, weight in {"med": 500, "semi": 600, "bold": 700}.items():
    f = TTFont(sys.argv[1])
    axes = {a.axisTag: a.defaultValue for a in f["fvar"].axes}
    f = instantiateVariableFont(f, {**axes, "wght": weight, **({"ROND": 70} if "ROND" in axes else {})})
    cmap, gs, hmtx = f.getBestCmap(), f.getGlyphSet(), f["hmtx"]
    glyphs = {}
    for ch in CHARS:
        g = cmap.get(ord(ch))
        if g is None:
            continue
        pen = Rec(gs)
        gs[g].draw(pen)
        glyphs[ch] = [hmtx[g][0], pen.out]
    atlas["fonts"][key] = {"upem": f["head"].unitsPerEm, "glyphs": glyphs}
out = os.path.join(os.path.dirname(__file__), "glyphs.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(atlas, fh, separators=(",", ":"), ensure_ascii=False)
print(os.path.getsize(out) // 1024, "KB")
