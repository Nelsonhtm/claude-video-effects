"""Slight 3D for /effects sprites: a 2.5D material (bevel, per-pixel light, extrusion, contact shadow).

Look B, brushed metal, in your brand colour (brand.json "accent"; deep teal #0D9488 when it is not set).
It is shading on a flat sprite, not geometry.

Self-check: python solid3d.py
"""
import json, os, re, sys
import numpy as np
import cv2
from PIL import Image

HOUSE_HEX = '#0D9488'  # deep teal, the default accent


def load_brand():
    """brand.json next to SKILL.md: {"accent": "#RRGGBB", "handle": "yourhandle", "name": "Your Name"}. Missing or bad -> defaults."""
    try: b = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'brand.json')))
    except (OSError, ValueError): return {}
    if not isinstance(b, dict): return {}
    if b.get('accent') and not re.fullmatch(r'#?[0-9A-Fa-f]{6}', str(b['accent'])):
        print(f"brand.json: accent {b['accent']!r} is not a #RRGGBB colour, using {HOUSE_HEX}"); b.pop('accent')
    return b


BRAND = load_brand()
TEAL_HEX = '#' + str(BRAND.get('accent') or HOUSE_HEX).lstrip('#')
RIM = np.array([0.13, 0.83, 0.93])      # cool cyan rim light
WARM = np.array([0.96, 0.73, 0.44])     # warm bounce from below
INK = np.array([0.03, 0.12, 0.12])      # deep teal ink: back of the extrusion and the contact shadow

LOOKS = {
    # A glossy enamel: rounded bevel, tight specular, thin extrusion
    'A': dict(bevel=0.30, profile='round', kd=0.80, amb=0.38, ks=0.85, shin=70, rim=0.30, warm=0.18, ao=0.25, grain=0.012, depth=0.075, metal=0.0),
    # B brushed metal (the approved look): chamfer, streaked highlight, environment band, warm rim
    'B': dict(bevel=0.22, profile='chamfer', kd=0.55, amb=0.30, ks=0.55, shin=14, rim=0.35, warm=0.30, ao=0.25, grain=0.02, depth=0.09, metal=0.6, brushed=True),
    # C satin resin: wide soft bevel, soft sheen, strong occlusion, deeper body
    'C': dict(bevel=0.60, profile='soft', kd=0.85, amb=0.42, ks=0.22, shin=8, rim=0.20, warm=0.15, ao=0.45, grain=0.008, depth=0.11, metal=0.0),
}


def hex6(h, fallback=None):
    """'#0D9488', '0d9488' or '#0D9' -> (r, g, b) 0-255. Anything else (a colour name, None): fallback, with a warning."""
    s = str(h).strip().lstrip('#') if h is not None else ''
    if re.fullmatch(r'[0-9A-Fa-f]{3}', s): s = ''.join(ch * 2 for ch in s)
    if re.fullmatch(r'[0-9A-Fa-f]{6}', s): return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
    fb = fallback if fallback is not None else hex6(HOUSE_HEX)
    if h is not None: print(f'colour {h!r} is not a hex colour like #E11D48, using #{bytes(fb).hex().upper()}', file=sys.stderr)
    return fb


def hexrgb(h):
    if isinstance(h, (list, tuple)): return np.array(h[:3], np.float32) / 255.0
    return np.array(hex6(h, hex6(TEAL_HEX)), np.float32) / 255.0


TEAL = hexrgb(TEAL_HEX)


def ink_for(base):
    """The house teal keeps its ink; any other colour gets a dark ink of its own hue."""
    return INK if np.allclose(base, hexrgb(HOUSE_HEX), atol=0.5 / 255) else np.asarray(base, np.float64) * 0.21


def light_in_sprite(light, angle):
    """Light direction to shade with, so that after place() turns the sprite by `angle` degrees
    (counter-clockwise on screen) it is lit from the scene's `light`."""
    t = np.radians(angle); x, y = light
    return (x * np.cos(t) - y * np.sin(t), x * np.sin(t) + y * np.cos(t))


def _norm(v): return v / np.linalg.norm(v)


def _shift(a, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(a, M, (a.shape[1], a.shape[0]), flags=cv2.INTER_LINEAR, borderValue=0)


def _rgba(out, oa):
    rgba = np.dstack([np.clip(out, 0, 1), np.clip(oa, 0, 1)])
    return Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), 'RGBA')


def solid3d(alpha, base=TEAL, look='B', light=(-0.55, -0.8), amb_tint=None, depth_px=None, sweep=False, side=0.0):
    """alpha: HxW float 0..1, a clean shape (no shadow, no wear). base: rgb 0..1. light: (x, y) in image
    coordinates, y down. Returns an RGBA PIL image padded for the extrusion and shadow.
    sweep=True returns a function at(pos) instead: the same sprite with its reflection band moved to
    pos (0 = top-left corner, 1 = bottom-right; the still look has it at 0.30).
    side: 0 (default, look B unchanged) to 1. Lifts the extrusion's sides towards a light tint of the base near
    the face, brightest on the lit side and fading to ink at the back, so a dark card's edge reads on dark ground."""
    L = LOOKS[look]
    ink = ink_for(base)
    H, W = alpha.shape
    ext = int(round(depth_px if depth_px is not None else L['depth'] * min(H, W)))
    pad = int(ext * 2.6) + 8
    A = np.pad(alpha.astype(np.float32), pad)
    m = (A > 0.5).astype(np.uint8)
    dist = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    hw = max(float(dist.max()), 1.0)
    bw = max(1.5, L['bevel'] * hw)
    x = np.clip(dist / bw, 0, 1)
    h = {'round': np.sqrt(1 - (1 - x) ** 2), 'chamfer': x, 'soft': x * x * (3 - 2 * x)}[L['profile']]
    h = cv2.GaussianBlur(h.astype(np.float32), (0, 0), 0.9) * bw
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8.0
    gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8.0
    n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    ld = _norm(np.array([light[0], light[1], 0.9]))
    diff = np.clip(n @ ld, 0, 1)
    hv = _norm(ld + np.array([0, 0, 1.0]))
    spec = np.clip(n @ hv, 0, 1) ** L['shin'] * L['ks']
    if L.get('brushed'):
        rng = np.random.default_rng(11)
        st = cv2.GaussianBlur(rng.normal(0, 1, A.shape).astype(np.float32), (0, 0), sigmaX=40, sigmaY=0.8)
        st = (st - st.mean()) / (st.std() + 1e-6)
        spec = spec * np.clip(1 + 0.45 * st, 0.2, 2)
    rim = np.clip(n @ _norm(np.array([-light[0], 0.15, 0.35])), 0, 1) ** 3 * L['rim']
    warm = np.clip(n @ _norm(np.array([0.0, 1.0, 0.25])), 0, 1) ** 4 * L['warm']
    if amb_tint is None: amb = np.ones(3) * L['amb']
    else:
        t = np.asarray(amb_tint, np.float32); amb = L['amb'] * (0.7 + 0.3 * t / max(float(t.mean()), 1e-3))
    col = base * (amb + L['kd'] * diff[..., None])
    if L['metal']:  # environment band: sky above, floor below, reflected by the normal's y
        env = np.clip(0.5 - n[..., 1] * 1.4, 0, 1)[..., None]
        col = col * (1 - L['metal'] * 0.5) + L['metal'] * 0.5 * (env * (base * 0.6 + 0.45) + (1 - env) * base * 0.25)
    spec_col = np.ones(3) * (1 - L['metal']) + (base * 0.5 + 0.5) * L['metal']
    yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]].astype(np.float32)
    u = (xx / A.shape[1] * 0.35 + yy / A.shape[0] * 0.65)
    amp = (0.55 if L['metal'] else 0.32) * (L['ks'] + 0.15)
    band_w = amp * (base * 0.35 + 0.65) * n[..., 2:3] ** 4          # the studio reflection band, before placing it
    fall = (1.08 - 0.22 * yy / A.shape[0])[..., None]
    col = col * fall
    if not sweep: col = col + np.exp(-((u - 0.30) / 0.10) ** 2)[..., None] * band_w
    col = col + spec[..., None] * spec_col + rim[..., None] * RIM + warm[..., None] * WARM
    blurA = cv2.GaussianBlur(A, (0, 0), hw * 1.2 + 2)
    ao = 0.6 + 0.4 * np.clip(blurA * 1.5, 0, 1)
    shade = 1 - L['ao'] + L['ao'] * ao[..., None]
    g = cv2.GaussianBlur(np.random.default_rng(7).normal(0, 1, A.shape).astype(np.float32), (0, 0), 0.7)
    shade = shade * (1 + L['grain'] * g[..., None])
    col = col * shade
    # extrusion away from the light, back to front, then the face
    d = _norm(-np.array(light[:2], dtype=np.float64))
    out = np.zeros(A.shape + (3,), np.float32); oa = np.zeros(A.shape, np.float32)

    def over(rgb, a):
        nonlocal out, oa
        out = out * (1 - a[..., None]) + rgb * a[..., None]
        oa = oa * (1 - a) + a
    sh = cv2.GaussianBlur(_shift(A, d[0] * ext * 1.7, d[1] * ext * 1.7), (0, 0), ext * 0.9 + 1) * 0.45
    over(np.broadcast_to(ink * 0.4, out.shape), sh)
    Ab = cv2.GaussianBlur(A, (0, 0), ext * 0.5 + 2)
    ox, oy = -cv2.Sobel(Ab, cv2.CV_32F, 1, 0, ksize=3), -cv2.Sobel(Ab, cv2.CV_32F, 0, 1, ksize=3)
    on = np.sqrt(ox * ox + oy * oy) + 1e-6; ox, oy = ox / on, oy / on
    lit = np.clip(ox * ld[0] + oy * ld[1] + 0.35, 0, 1)            # side facing the light is brighter
    sheen = np.clip(ox * hv[0] + oy * hv[1], 0, 1) ** 6 * 0.35      # a thin highlight running along lit sides
    for i in range(ext, 0, -1):
        t = i / ext
        s = _shift(A, d[0] * i, d[1] * i)
        li = _shift(lit, d[0] * i, d[1] * i)[..., None]; sn = _shift(sheen, d[0] * i, d[1] * i)[..., None]
        c = (ink * (1 - li) + base * 0.78 * li) * (1 - 0.55 * t) + ink * 0.55 * t + sn * (1 - t)
        if side: c = c + side * (1 - t) ** 1.5 * (0.35 + 0.65 * li) * (base * 0.55 + 0.25 - c)
        over(c, s)
    if not sweep:
        over(np.clip(col, 0, 1), A)
        return _rgba(out, oa)
    back = out * (1 - A[..., None]); oa = oa * (1 - A) + A
    col, w = col.astype(np.float32), (band_w * shade).astype(np.float32)  # float32 halves the per-frame cost

    def at(pos):
        face = np.clip(col + np.exp(-((u - pos) / 0.10) ** 2)[..., None] * w, 0, 1)
        return _rgba(back + face * A[..., None], oa)
    return at


if __name__ == '__main__':
    from PIL import ImageDraw
    im = Image.new('L', (420, 260), 0); ImageDraw.Draw(im).rectangle([40, 40, 380, 220], fill=255)
    a = np.asarray(im, np.float32) / 255
    img = solid3d(a)
    r = np.asarray(img, np.float32) / 255
    ext = int(round(LOOKS['B']['depth'] * 260)); pad = int(ext * 2.6) + 8
    assert img.size == (420 + 2 * pad, 260 + 2 * pad), img.size
    face = r[pad + 130, pad + 210, :3]
    side = r[pad + 220 + ext // 2, pad + 210, :3]                    # below the face: the light is above, so the body shows there
    above = r[pad + 40 - ext // 2, pad + 210, 3]
    assert face.mean() > side.mean() + 0.05, (face, side)          # the face is brighter than the extrusion
    assert above < 0.05 and r[pad + 220 + ext // 2, pad + 210, 3] > 0.9, above   # depth goes away from the light only
    assert face[1] - face[0] > 0.15, face                           # it is still teal, not grey
    at = solid3d(a, sweep=True)
    s30 = np.asarray(at(0.30), np.float32) / 255
    assert np.abs(s30 - r).max() < 1.5 / 255, np.abs(s30 - r).max()   # the sweep at 0.30 is the still look
    assert np.abs(np.asarray(at(0.9), np.float32) / 255 - s30)[..., :3].max() > 0.05   # and the band moves
    assert np.allclose(ink_for(hexrgb(HOUSE_HEX)), INK) and ink_for(hexrgb('#D62828'))[0] > 0.1     # other colours get their own ink
    dark = hexrgb('#1E1E22'); y_side = pad + 220 + 2
    flat_side = np.asarray(solid3d(a, dark), np.float32)[y_side, pad + 210, :3]
    lift_side = np.asarray(solid3d(a, dark, side=0.5), np.float32)[y_side, pad + 210, :3]
    assert lift_side.mean() > flat_side.mean() + 10, (flat_side, lift_side)   # side= lifts a dark card's edge near its face
    lx, ly = light_in_sprite((-0.55, -0.8), 90)
    assert abs(lx - 0.8) < 1e-9 and abs(ly + 0.55) < 1e-9, (lx, ly)  # turned 90° CCW, a top-left light comes from the sprite's top-right
    print('solid3d self-check: ok')
