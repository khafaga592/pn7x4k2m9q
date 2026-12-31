"""Shared drawing library for the animated exercise illustrations.

Style is matched to the original hand-built plates:
  background #f6f5f3 gradient, skin #e4b597, hair #47423c, tank #959d9f,
  shorts #3a4549, sage-teal muscles #2d7a6e / #4e9485, outline #2f383a @1.6.
All ids are namespaced with a per-exercise prefix so the SVGs can be inlined
into one document without collisions.
"""
import math

W, H = 960, 720
INK = "#2f383a"
SKIN, SKIN_HI, SKIN_SH = "url(#%s skinG)", None, None
TEAL, TEAL_D = "#4e9485", "#266e63"

PAL = {
    "bg": "#f6f5f3",
    "ink": INK,
    "skin": "#e4b597",
    "skin_l": "#f2ccb1",
    "skin_d": "#c79272",
    "hair": "#47423c",
    "tank": "#959d9f",
    "shorts": "#3a4549",
    "teal": TEAL,
    "teal_d": TEAL_D,
    "mat": "#566166",
}


def f(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


def defs(p):
    g = []
    a = g.append
    a(f'<linearGradient id="{p}bg" x1="0" y1="0" x2="0" y2="1">'
      '<stop offset="0%" stop-color="#f8f7f5"/><stop offset="100%" stop-color="#f3f2ef"/></linearGradient>')
    a(f'<linearGradient id="{p}skinG" x1="0" y1="0" x2="0" y2="1">'
      '<stop offset="0%" stop-color="#f2ccb1"/><stop offset="52%" stop-color="#e4b597"/>'
      '<stop offset="100%" stop-color="#c79272"/></linearGradient>')
    a(f'<linearGradient id="{p}skinH" x1="0" y1="0" x2="1" y2="0">'
      '<stop offset="0%" stop-color="#f2ccb1"/><stop offset="58%" stop-color="#e4b597"/>'
      '<stop offset="100%" stop-color="#c79272"/></linearGradient>')
    a(f'<linearGradient id="{p}skinBack" x1="0" y1="0" x2="0" y2="1">'
      '<stop offset="0%" stop-color="#d5a587"/><stop offset="100%" stop-color="#b58062"/></linearGradient>')
    a(f'<linearGradient id="{p}tankG" x1="0" y1="0" x2="0" y2="1">'
      '<stop offset="0%" stop-color="#b1b9bb"/><stop offset="55%" stop-color="#959d9f"/>'
      '<stop offset="100%" stop-color="#6e777a"/></linearGradient>')
    a(f'<linearGradient id="{p}tankH" x1="0" y1="0" x2="1" y2="0">'
      '<stop offset="0%" stop-color="#b1b9bb"/><stop offset="50%" stop-color="#959d9f"/>'
      '<stop offset="100%" stop-color="#6e777a"/></linearGradient>')
    a(f'<linearGradient id="{p}shortsG" x1="0" y1="0" x2="0" y2="1">'
      '<stop offset="0%" stop-color="#505d62"/><stop offset="60%" stop-color="#3a4549"/>'
      '<stop offset="100%" stop-color="#283134"/></linearGradient>')
    a(f'<linearGradient id="{p}shoeG" x1="0" y1="0" x2="0" y2="1">'
      '<stop offset="0%" stop-color="#b3a598"/><stop offset="70%" stop-color="#9a8a7d"/>'
      '<stop offset="100%" stop-color="#72645a"/></linearGradient>')
    a(f'<linearGradient id="{p}matG" x1="0" y1="0" x2="0" y2="1">'
      '<stop offset="0%" stop-color="#7e8a8f"/><stop offset="100%" stop-color="#566166"/></linearGradient>')
    a(f'<linearGradient id="{p}rollerG" x1="0" y1="0" x2="0" y2="1">'
      '<stop offset="0%" stop-color="#5c686e"/><stop offset="45%" stop-color="#3e494d"/>'
      '<stop offset="100%" stop-color="#2a3336"/></linearGradient>')
    a(f'<linearGradient id="{p}tealG" x1="0" y1="0" x2="1" y2="1">'
      '<stop offset="0%" stop-color="#9dc4ba" stop-opacity="0.92"/>'
      '<stop offset="50%" stop-color="#4e9485" stop-opacity="0.88"/>'
      '<stop offset="100%" stop-color="#266e63" stop-opacity="0.90"/></linearGradient>')
    a(f'<linearGradient id="{p}breathG" x1="0" y1="0" x2="0" y2="1">'
      '<stop offset="0%" stop-color="#a2cdd6" stop-opacity="0.86"/>'
      '<stop offset="55%" stop-color="#4e91a0" stop-opacity="0.72"/>'
      '<stop offset="100%" stop-color="#2f6f7e" stop-opacity="0.80"/></linearGradient>')
    a(f'<linearGradient id="{p}wallG" x1="0" y1="0" x2="1" y2="0">'
      '<stop offset="0%" stop-color="#e3e6e3"/><stop offset="18%" stop-color="#ebedea"/>'
      '<stop offset="100%" stop-color="#eff1ee"/></linearGradient>')
    a(f'<radialGradient id="{p}shadowG" cx="50%" cy="50%" r="50%">'
      '<stop offset="0%" stop-color="#3c4648" stop-opacity="0.16"/>'
      '<stop offset="100%" stop-color="#3c4648" stop-opacity="0"/></radialGradient>')
    a(f'<filter id="{p}soft" x="-30%" y="-30%" width="160%" height="160%">'
      '<feGaussianBlur stdDeviation="2.5"/></filter>')
    a(f'<marker id="{p}arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" '
      'orient="auto-start-reverse"><path d="M 1.5 1.8 L 8.5 5 L 1.5 8.2 z" fill="#4c5c61"/></marker>')
    a(f'<marker id="{p}arrT" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" '
      'orient="auto-start-reverse"><path d="M 1.5 1.8 L 8.5 5 L 1.5 8.2 z" fill="#266e63"/></marker>')
    return "<defs>" + "".join(g) + "</defs>"


# ---------------------------------------------------------------- primitives
def capsule(a, b, ra, rb, fill, stroke=INK, sw=1.6, op=None):
    ux, uy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(ux, uy) or 1.0
    ux, uy = ux / L, uy / L
    nx, ny = -uy, ux
    p1 = (a[0] + nx * ra, a[1] + ny * ra)
    p2 = (b[0] + nx * rb, b[1] + ny * rb)
    p3 = (b[0] - nx * rb, b[1] - ny * rb)
    p4 = (a[0] - nx * ra, a[1] - ny * ra)
    d = (f"M {f(p1[0])} {f(p1[1])} L {f(p2[0])} {f(p2[1])} "
         f"A {f(rb)} {f(rb)} 0 0 0 {f(p3[0])} {f(p3[1])} "
         f"L {f(p4[0])} {f(p4[1])} "
         f"A {f(ra)} {f(ra)} 0 0 0 {f(p1[0])} {f(p1[1])} Z")
    o = f' opacity="{op}"' if op is not None else ""
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{o}/>'


def poly(pts, fill, stroke=INK, sw=1.6, close=True, op=None):
    d = "M " + " L ".join(f"{f(x)} {f(y)}" for x, y in pts) + (" Z" if close else "")
    o = f' opacity="{op}"' if op is not None else ""
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{o}/>'


def path(d, fill="none", stroke=INK, sw=1.6, op=None, dash=None, cap="round"):
    o = f' opacity="{op}"' if op is not None else ""
    dd = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-linecap="{cap}" stroke-linejoin="round"{dd}{o}/>')


def ell(cx, cy, rx, ry, fill, stroke=INK, sw=1.6, rot=None):
    t = f' transform="rotate({rot} {f(cx)} {f(cy)})"' if rot else ""
    return (f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{t}/>')


def line(x1, y1, x2, y2, stroke="#4c5c61", sw=2.1, marker=None, dash=None):
    m = f' marker-end="url(#{marker})"' if marker else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{stroke}" '
            f'stroke-width="{sw}"{d}{m}/>')


# ---------------------------------------------------------------- kinematics
def ik(a, b, l1, l2, bend=1.0):
    """Knee/elbow position for a 2-link chain from a to b. bend=+1 / -1 picks side."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    d = math.hypot(dx, dy)
    d = max(min(d, l1 + l2 - 0.01), abs(l1 - l2) + 0.01)
    base = math.atan2(dy, dx)
    cosA = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    cosA = max(-1.0, min(1.0, cosA))
    ang = base + bend * math.acos(cosA)
    return (ax + l1 * math.cos(ang), ay + l1 * math.sin(ang))


def ang(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


# ---------------------------------------------------------------- animation
class Anim:
    """Collects per-group rotation keyframes and emits namespaced CSS."""

    def __init__(self, num, dur=3.2, ease="ease-in-out"):
        self.n = num
        self.dur = dur
        self.ease = ease
        self.groups = []  # (name, [(pct, deg)])

    def key(self, name, frames):
        self.groups.append((name, frames))

    def scale(self, name, frames):
        self.groups.append((name, frames, "scale"))

    def move(self, name, frames, axis="y"):
        self.groups.append((name, frames, "move" + axis))

    def fade(self, name, frames):
        self.groups.append((name, frames, "opacity"))

    def cls(self, name):
        return f"a{self.n}-{name}"

    def css(self, extra=""):
        out = []
        for item in self.groups:
            name, frames = item[0], item[1]
            prop = item[2] if len(item) > 2 else "transform"
            if prop == "scale":
                kf = " ".join(f"{f(p)}%{{transform:scale({f(d)})}}" for p, d in frames)
            elif prop == "movey":
                kf = " ".join(f"{f(p)}%{{transform:translate(0,{f(d)}px)}}" for p, d in frames)
            elif prop == "movex":
                kf = " ".join(f"{f(p)}%{{transform:translate({f(d)}px,0)}}" for p, d in frames)
            elif prop == "opacity":
                kf = " ".join(f"{f(p)}%{{opacity:{f(d)}}}" for p, d in frames)
            else:
                kf = " ".join(f"{f(p)}%{{transform:rotate({f(d)}deg)}}" for p, d in frames)
            out.append(f".{self.cls(name)}{{animation:k{self.n}-{name} {f(self.dur)}s {self.ease} infinite}}")
            out.append(f"@keyframes k{self.n}-{name}{{{kf}}}")
        return "<style>" + extra + "".join(out) + "</style>"


_bake = None


def _bake_val(cls):
    if not _bake:
        return None
    A, idx = _bake
    for item in A.groups:
        if A.cls(item[0]) == cls and len(item) == 2:
            frames = item[1]
            if idx < len(frames):
                return frames[idx][1]
    return None


def pivot(x, y, cls, inner):
    """Rotate `inner` (drawn in absolute coords) about (x,y) using class cls."""
    bv = _bake_val(cls) if cls else None
    if bv is not None:
        return (f'<g transform="translate({f(x)} {f(y)}) rotate({f(bv)}) '
                f'translate({f(-x)} {f(-y)})">{inner}</g>')
    c = f' class="{cls}"' if cls else ""
    return (f'<g transform="translate({f(x)} {f(y)})"><g{c} transform="rotate(0)">'
            f'<g transform="translate({f(-x)} {f(-y)})">{inner}</g></g></g>')


def g(transform, inner, cls=None):
    c = f' class="{cls}"' if cls else ""
    return f'<g transform="{transform}"{c}>{inner}</g>'


# ---------------------------------------------------------------- scene parts
def scene(p, inner, label, xf=None):
    if xf:
        inner = f'<g transform="{xf}">{inner}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'role="img" aria-label="{label}">{defs(p)}'
            f'<rect width="{W}" height="{H}" fill="url(#{p}bg)"/>'
            f'<line x1="90" y1="612" x2="870" y2="612" stroke="#c9cdcb" stroke-width="1.6"/>'
            f'{inner}</svg>')


def mat(p, y=560, x0=110, x1=850):
    return (f'<ellipse cx="{(x0 + x1) / 2:.0f}" cy="{y + 18}" rx="{(x1 - x0) / 2 * 0.94:.0f}" ry="9" '
            f'fill="url(#{p}shadowG)"/>'
            f'<path d="M {x0 + 14} {y} L {x1 - 14} {y} Q {x1} {y} {x1} {y + 6.3} L {x1} {y + 10} '
            f'Q {x1} {y + 14} {x1 - 8} {y + 14} L {x0 + 8} {y + 14} Q {x0} {y + 14} {x0} {y + 10} '
            f'L {x0} {y + 6.3} Q {x0} {y} {x0 + 14} {y} Z" fill="url(#{p}matG)" '
            f'stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<line x1="{x0 + 18}" y1="{y + 4}" x2="{x1 - 18}" y2="{y + 4}" stroke="#a3adb1" '
            f'stroke-width="1" stroke-opacity="0.55"/>')


def muscle(p, d, op=1.0, cls=None):
    c = f' class="{cls}"' if cls else ""
    return (f'<path{c} d="{d}" fill="url(#{p}tealG)" stroke="{TEAL_D}" stroke-width="1.15" '
            f'opacity="{f(op * 0.82)}"/>')


def shade(d, color="#c79272", sw=1.2, op=0.5):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-opacity="{op}"/>')


# ---------------------------------------------------------------- heads
def head_side(p, cx, cy, s=1.0, flip=1, hair=True, expr="calm"):
    """Profile head facing +x (flip=-1 for facing left), local coords centred on origin."""
    b = []
    a = b.append
    a(f'<path d="M -26 -4 C -26 -28 -10 -38 8 -36 C 26 -34 33 -18 31 0 C 29 16 20 27 6 31 '
      f'C -8 35 -23 24 -25 8 Z" fill="url(#{p}skinG)" stroke="{INK}" stroke-width="1.65"/>')
    a(f'<path d="M 30 2 L 38 6 C 39 9 36 10 33 10 Z" fill="url(#{p}skinG)" stroke="{INK}" stroke-width="1.4"/>')
    a(f'<ellipse cx="-2" cy="4" rx="6" ry="8" fill="#e4b597" stroke="{INK}" stroke-width="1.35"/>')
    a(f'<path d="M -2 0 C 1 2 1 6 -2 8" fill="none" stroke="#c79272" stroke-width="1.1"/>')
    a(f'<circle cx="17" cy="-8" r="2.2" fill="{INK}"/>')
    a(f'<path d="M 12 -14 C 16 -16 21 -16 25 -14" fill="none" stroke="#47423c" stroke-width="1.9" stroke-linecap="round"/>')
    a(f'<path d="M 20 13 C 24 14 28 13 30 11" fill="none" stroke="#9e6d57" stroke-width="1.5" stroke-linecap="round"/>')
    if hair:
        a(f'<path d="M -28 8 C -34 -18 -18 -40 6 -38 C 24 -37 32 -27 31 -16 C 23 -25 12 -26 2 -21 '
          f'C -10 -15 -17 -6 -19 9 C -22 12 -26 12 -28 8 Z" fill="#47423c" stroke="{INK}" stroke-width="1.6"/>')
        a(f'<path d="M -16 -26 C -6 -34 8 -34 18 -28" fill="none" stroke="#665e55" stroke-width="2" stroke-linecap="round" stroke-opacity="0.7"/>')
    inner = "".join(b)
    return f'<g transform="translate({f(cx)} {f(cy)}) scale({f(s * flip)} {f(s)})">{inner}</g>'


def head_front(p, cx, cy, s=1.0, hair=True, tilt=0):
    b = []
    a = b.append
    a(f'<path d="M -24 -6 C -24 -30 -12 -38 0 -38 C 12 -38 24 -30 24 -6 C 24 14 14 30 0 32 '
      f'C -14 30 -24 14 -24 -6 Z" fill="url(#{p}skinG)" stroke="{INK}" stroke-width="1.65"/>')
    a(f'<ellipse cx="-25" cy="0" rx="5" ry="9" fill="#e4b597" stroke="{INK}" stroke-width="1.35"/>')
    a(f'<ellipse cx="25" cy="0" rx="5" ry="9" fill="#e4b597" stroke="{INK}" stroke-width="1.35"/>')
    a(f'<circle cx="-9" cy="-3" r="2.2" fill="{INK}"/><circle cx="9" cy="-3" r="2.2" fill="{INK}"/>')
    a(f'<path d="M -14 -10 C -10 -12 -5 -12 -2 -10" fill="none" stroke="#47423c" stroke-width="1.9" stroke-linecap="round"/>')
    a(f'<path d="M 2 -10 C 5 -12 10 -12 14 -10" fill="none" stroke="#47423c" stroke-width="1.9" stroke-linecap="round"/>')
    a(f'<path d="M 0 0 L -2 9 C -2 11 2 11 2 9" fill="none" stroke="#c79272" stroke-width="1.3" stroke-linecap="round"/>')
    a(f'<path d="M -7 18 C -3 21 3 21 7 18" fill="none" stroke="#9e6d57" stroke-width="1.5" stroke-linecap="round"/>')
    if hair:
        a(f'<path d="M -25 -4 C -27 -30 -14 -40 0 -40 C 14 -40 27 -30 25 -4 C 21 -18 14 -23 6 -23 '
          f'C -2 -23 -12 -20 -18 -10 C -21 -6 -23 -4 -25 -4 Z" fill="#47423c" stroke="{INK}" stroke-width="1.6"/>')
    inner = "".join(b)
    t = f"translate({f(cx)} {f(cy)}) scale({f(s)})"
    if tilt:
        t += f" rotate({f(tilt)})"
    return f'<g transform="{t}">{inner}</g>'


def head_back(p, cx, cy, s=1.0):
    b = []
    b.append(f'<path d="M -24 -6 C -24 -30 -12 -38 0 -38 C 12 -38 24 -30 24 -6 C 24 14 14 30 0 32 '
             f'C -14 30 -24 14 -24 -6 Z" fill="url(#{p}skinBack)" stroke="{INK}" stroke-width="1.65"/>')
    b.append(f'<path d="M -24 -2 C -24 -28 -12 -40 0 -40 C 12 -40 24 -28 24 -2 C 22 16 16 30 8 34 '
             f'C 2 36 -2 36 -8 34 C -16 30 -22 16 -24 -2 Z" fill="#47423c" stroke="{INK}" stroke-width="1.6"/>')
    b.append(f'<path d="M -14 -24 C -6 -32 6 -32 14 -24" fill="none" stroke="#665e55" stroke-width="2" stroke-linecap="round" stroke-opacity="0.65"/>')
    return f'<g transform="translate({f(cx)} {f(cy)}) scale({f(s)})">{"".join(b)}</g>'


def shoe(x, y, rot=0, flip=1, p="x"):
    inner = (
        f'<path d="M -18 -4 C -20 -16 -14 -28 -6 -32 L 10 -26 C 18 -21 30 -13 44 -9 C 52 -7 56 -3 55 2 L -18 2 Z" '
        f'fill="url(#{p}shoeG)" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
        f'<path d="M -20 1 L 56 1 C 57 5 55 9 48 9 L -16 9 C -21 9 -21 4 -20 1 Z" fill="#e8e4df" '
        f'stroke="{INK}" stroke-width="1.45" stroke-linejoin="round"/>'
        f'<path d="M 10 -21 L 19 -17 M 15 -18 L 24 -14 M 20 -15 L 28 -12" stroke="#e2dcd4" stroke-width="1.4" stroke-linecap="round"/>'
    )
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({flip} 1)">{inner}</g>'


def norm(d):
    while d > 180:
        d -= 360
    while d < -180:
        d += 360
    return d


def chain_keys(A, name, base, frames, extra=0.0):
    """Emit rotate keyframes (deg, relative to base pose) for a limb group."""
    (a0, b0) = base
    a0 = ang(*a0)
    out = []
    for pct, (a, b) in frames:
        out.append((pct, norm(ang(a, b) - a0) + extra))
    A.key(name, out)
    return out


def rot_about(pt, c, deg):
    r = math.radians(deg)
    x, y = pt[0] - c[0], pt[1] - c[1]
    return (c[0] + x * math.cos(r) - y * math.sin(r), c[1] + x * math.sin(r) + y * math.cos(r))


# ---------------------------------------------------------------- chains
def leg_chain(p, A, name, hip, knee, ankle, foot=0.0, flip=1, far=False, thigh_r=(34, 24), shin_r=(24, 11),
              shade_on=True, extra_thigh="", extra_shin=""):
    fill = f"url(#{p}skinBack)" if far else f"url(#{p}skinG)"
    th = capsule(hip, knee, thigh_r[0], thigh_r[1], fill)
    sh = capsule(knee, ankle, shin_r[0], shin_r[1], fill)
    if shade_on and not far:
        mx, my = (hip[0] + knee[0]) / 2, (hip[1] + knee[1]) / 2
        th += shade(f"M {hip[0]+10} {hip[1]+2} C {mx-20} {my+8} {knee[0]-14} {knee[1]+6} {knee[0]-4} {knee[1]+2}", op=0.4)
        sx, sy = (knee[0] + ankle[0]) / 2, (knee[1] + ankle[1]) / 2
        sh += shade(f"M {knee[0]+6} {knee[1]+6} C {sx-10} {sy+10} {ankle[0]-16} {ankle[1]+4} {ankle[0]-8} {ankle[1]-2}", op=0.4)
    inner = (th + extra_thigh + f'<circle cx="{f(knee[0])}" cy="{f(knee[1])}" r="{f(shin_r[0]-1)}" fill="{fill}"/>'
             + pivot(knee[0], knee[1], A.cls(name + "-shin"),
                                      sh + extra_shin + pivot(ankle[0], ankle[1], A.cls(name + "-foot"),
                                                              shoe(ankle[0], ankle[1], foot, flip, p))))
    return pivot(hip[0], hip[1], A.cls(name), inner)


def arm_chain(p, A, name, sh, el, wr, flip=1, far=False, hand="open", up_r=(21, 15), fo_r=(15, 10)):
    fill = f"url(#{p}skinBack)" if far else f"url(#{p}skinG)"
    up = capsule(sh, el, up_r[0], up_r[1], fill)
    fo = capsule(el, wr, fo_r[0], fo_r[1], fill)
    hd = ""
    if hand == "open":
        hd = f'<path d="M {wr[0]-9} {wr[1]-9} C {wr[0]+2} {wr[1]-12} {wr[0]+12} {wr[1]-8} {wr[0]+14} {wr[1]-2} ' \
             f'C {wr[0]+16} {wr[1]+4} {wr[0]+10} {wr[1]+9} {wr[0]+2} {wr[1]+9} C {wr[0]-6} {wr[1]+9} {wr[0]-11} {wr[1]+3} {wr[0]-9} {wr[1]-9} Z" ' \
             f'fill="{fill}" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>'
    elif hand == "fist":
        hd = ell(wr[0], wr[1], 11, 10, fill, INK, 1.5)
    if hand:
        hd += (f'<path d="M {f(wr[0]-4)} {f(wr[1]-7)} C {f(wr[0]+2)} {f(wr[1]-9)} {f(wr[0]+7)} {f(wr[1]-7)} {f(wr[0]+9)} {f(wr[1]-3)}" '
               f'fill="none" stroke="#c79272" stroke-width="1.1" stroke-linecap="round" stroke-opacity="0.85"/>'
               f'<path d="M {f(wr[0]-2)} {f(wr[1]+1)} C {f(wr[0]+4)} {f(wr[1])} {f(wr[0]+9)} {f(wr[1]+2)} {f(wr[0]+10)} {f(wr[1]+5)}" '
               f'fill="none" stroke="#c79272" stroke-width="1.1" stroke-linecap="round" stroke-opacity="0.7"/>')
    inner = (up + f'<circle cx="{f(el[0])}" cy="{f(el[1])}" r="{f(fo_r[0]-1)}" fill="{fill}"/>'
             + pivot(el[0], el[1], A.cls(name + "-fore"), fo + hd))
    return pivot(sh[0], sh[1], A.cls(name), inner)


def trunk(p, a, b, ra, rb, waist=0.86, fill=None):
    """Shaped trunk: chest wider than waist, tapered to the hip."""
    fill = fill or f"url(#{p}tankG)"
    ux, uy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(ux, uy) or 1
    ux, uy = ux / L, uy / L
    nx, ny = -uy, ux
    m1 = (a[0] + ux * L * 0.42, a[1] + uy * L * 0.42)
    m2 = (a[0] + ux * L * 0.74, a[1] + uy * L * 0.74)
    def pt(P, n, k):
        return (P[0] + n[0] * k, P[1] + n[1] * k)
    s1 = pt(a, (nx, ny), ra); s2 = pt(m1, (nx, ny), ra * waist); s3 = pt(m2, (nx, ny), rb * 1.06)
    s4 = pt(b, (nx, ny), rb)
    s5 = pt(b, (-nx, -ny), rb); s6 = pt(m2, (-nx, -ny), rb * 1.02); s7 = pt(m1, (-nx, -ny), ra * waist)
    s8 = pt(a, (-nx, -ny), ra)
    d = (f"M {f(s1[0])} {f(s1[1])} Q {f((s1[0]+s2[0])/2 + nx*4)} {f((s1[1]+s2[1])/2 + ny*4)} {f(s2[0])} {f(s2[1])} "
         f"Q {f(s3[0])} {f(s3[1])} {f(s4[0])} {f(s4[1])} "
         f"A {f(rb)} {f(rb)} 0 0 0 {f(s5[0])} {f(s5[1])} "
         f"Q {f(s6[0])} {f(s6[1])} {f(s7[0])} {f(s7[1])} "
         f"Q {f((s8[0]+s7[0])/2 - nx*4)} {f((s8[1]+s7[1])/2 - ny*4)} {f(s8[0])} {f(s8[1])} "
         f"A {f(ra)} {f(ra)} 0 0 0 {f(s1[0])} {f(s1[1])} Z")
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>'


def torso_side(p, a, b, ra, rb, fill=None, straps=True):
    """Trunk band from shoulder point a to hip point b."""
    fill = fill or f"url(#{p}tankG)"
    s = trunk(p, a, b, ra, rb, fill=fill)
    if straps:
        s += f'<path d="M {a[0]} {a[1]-ra*0.75} C {a[0]+(b[0]-a[0])*0.4} {a[1]-ra*0.5} {b[0]-30} {b[1]-rb*0.8} {b[0]-6} {b[1]-rb*0.6}" ' \
             f'fill="none" stroke="#6e777a" stroke-width="1.3" stroke-opacity="0.5"/>'
    return s


def arrow(x1, y1, x2, y2, p, teal=False, sw=2.1, dash=None):
    return line(x1, y1, x2, y2, TEAL_D if teal else "#4c5c61", sw, f"{p}arrT" if teal else f"{p}arr", dash)


def joint(x, y, r=8, fill="#e4b597"):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="1.4"/>'


def limb_dots(pts, color="#e04b4b"):
    return "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="4" fill="{color}"/>' for x, y in pts)


def add_leg(A, name, frames, foot_extra=0.0):
    """frames: [(pct, hip, knee, ankle)] - emits thigh/shin/foot rotation keys."""
    h0, k0, a0 = frames[0][1], frames[0][2], frames[0][3]
    t0, s0 = ang(h0, k0), ang(k0, a0)
    kt, ks, kf = [], [], []
    for p, h, k, a in frames:
        t, s = ang(h, k), ang(k, a)
        kt.append((p, norm(t - t0)))
        ks.append((p, norm(s - s0) - norm(t - t0)))
        kf.append((p, -norm(s - s0) + foot_extra))
    A.key(name, kt)
    A.key(name + "-shin", ks)
    A.key(name + "-foot", kf)


def neck4(p, pts, fill=None, r=8.0, shade_edge=0, stroke=None):
    """Neck quad with rounded corners and a soft jaw shadow (reads as a neck, not a slab)."""
    fill = fill or f"url(#{p}skinG)"
    n = len(pts)
    d = ""
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        la = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        lc = math.hypot(c[0] - b[0], c[1] - b[1]) or 1
        rr = min(r, la / 2.4, lc / 2.4)
        p1 = (b[0] - (b[0] - a[0]) / la * rr, b[1] - (b[1] - a[1]) / la * rr)
        p2 = (b[0] + (c[0] - b[0]) / lc * rr, b[1] + (c[1] - b[1]) / lc * rr)
        d += (f"{'M' if i == 0 else 'L'} {f(p1[0])} {f(p1[1])} "
              f"Q {f(b[0])} {f(b[1])} {f(p2[0])} {f(p2[1])} ")
    d += "Z"
    st = f' stroke="{INK}" stroke-width="1.55" stroke-linejoin="round"' if stroke != "none" else ""
    out = f'<path d="{d}" fill="{fill}"{st}/>'
    if 0 <= shade_edge < n:
        a, b = pts[shade_edge], pts[(shade_edge + 1) % n]
        out += (f'<path d="M {f(a[0])} {f(a[1])} L {f(b[0])} {f(b[1])}" fill="none" stroke="#c79272" '
                f'stroke-width="2.6" stroke-linecap="round" stroke-opacity="0.35"/>')
    return out
