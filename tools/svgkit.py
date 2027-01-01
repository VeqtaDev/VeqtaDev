import base64, json, os
from xml.sax.saxutils import escape

_FONTS = json.load(open(os.path.join(os.path.dirname(__file__), "glyphs.json"), encoding="utf-8"))["fonts"]

INK, NAVY = "#17181A", "#0B1F3F"
# Du vide au jour le plus chargé, sur du verre clair.
LEVELS = ["#0B1F3F1F", "#4B8CD9", "#2F6DC2", "#174A92", "#0B2552"]


def num(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def measure(font, s, size, tracking=0.0):
    f = _FONTS[font]
    k = size / f["upem"]
    return sum(f["glyphs"][c][0] * k for c in s) + tracking * max(len(s) - 1, 0)


def text(font, s, size, x, y, tracking=0.0, anchor="start"):
    f = _FONTS[font]
    k = size / f["upem"]
    w = measure(font, s, size, tracking)
    x -= w / 2 if anchor == "middle" else w if anchor == "end" else 0
    out = []
    for c in s:
        adv, ops = f["glyphs"][c]
        i = 0
        while i < len(ops):
            op = ops[i]
            i += 1
            n = {"M": 2, "L": 2, "Q": 4, "C": 6, "Z": 0}[op]
            pts = ops[i:i + n]
            i += n
            out.append(op + " ".join(num(x + v * k) if j % 2 == 0 else num(y - v * k) for j, v in enumerate(pts)))
        x += adv * k + tracking
    return "".join(out), w


def T(font, s, size, x, y, fill=INK, tracking=0.0, anchor="start", **a):
    d, w = text(font, s, size, x, y, tracking, anchor)
    extra = "".join(f' {k}="{v}"' for k, v in a.items())
    return f'<path d="{d}" fill="{fill}"{extra}/>', w


def _cloud():
    path = os.path.join(os.path.dirname(__file__), "renders", "cloud.webp")
    return base64.b64encode(open(path, "rb").read()).decode()


def sky(w, h, r, clouds, glass, body, label, style=""):
    """Le ciel du profil et une plaque de verre dessus : le même ciel, flou, éclairci, avec son liseré.
    clouds : [(x, y, largeur)] ; glass : (x, y, w, h, rayon)."""
    label = escape(label, {'"': "&quot;"})
    gx, gy, gw, gh, gr = glass
    uses = "".join(f'<use href="#c" transform="translate({num(x)} {num(y)}) scale({num(cw / 720)})"/>' for x, y, cw in clouds)
    box = f'x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="{gr}"'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}"><title>{label}</title><defs>
<linearGradient id="s" x1="0" y1="0" x2=".35" y2="1"><stop stop-color="#2f74c4"/><stop offset=".48" stop-color="#5b9fdf"/><stop offset="1" stop-color="#8cc0ea"/></linearGradient>
<radialGradient id="l" cx=".85" cy="0" r=".8"><stop stop-color="#b9dcf7"/><stop offset=".8" stop-color="#b9dcf7" stop-opacity="0"/></radialGradient>
<radialGradient id="k" cx="0" cy="1" r=".8"><stop stop-color="#16417f"/><stop offset=".8" stop-color="#16417f" stop-opacity="0"/></radialGradient>
<linearGradient id="e" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#fff" stop-opacity=".95"/><stop offset=".3" stop-color="#fff" stop-opacity=".35"/><stop offset=".7" stop-color="#fff" stop-opacity=".3"/><stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient>
<filter id="f" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="11"/></filter><filter id="i" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="3"/></filter><filter id="d" x="-10%" y="-10%" width="120%" height="130%"><feGaussianBlur stdDeviation="9"/></filter>
<image id="c" width="720" height="319" href="data:image/webp;base64,{_cloud()}"/><clipPath id="r"><rect width="{w}" height="{h}" rx="{r}"/></clipPath><clipPath id="g"><rect {box}/></clipPath>
<g id="b"><rect width="{w}" height="{h}" fill="url(#s)"/><rect width="{w}" height="{h}" fill="url(#l)"/><rect width="{w}" height="{h}" fill="url(#k)"/></g></defs>
<style>{style}</style><g clip-path="url(#r)"><use href="#b"/>{uses}<rect {box} fill="#0a2c5a" opacity=".28" transform="translate(0 6)" filter="url(#d)"/>
<g clip-path="url(#g)"><use href="#b"/><g filter="url(#f)">{uses}</g><rect {box} fill="#bfe3ff" opacity=".5"/><rect {box} fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="5" filter="url(#i)"/></g>
<rect x="{gx + .5}" y="{gy + .5}" width="{gw - 1}" height="{gh - 1}" rx="{gr - .5}" fill="none" stroke="url(#e)"/>{body}</g></svg>'''
