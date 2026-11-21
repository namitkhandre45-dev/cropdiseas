"""Generates an illustration (SVG) for every kind of crop problem.

These are drawn illustrations, not photographs. To use a real photo instead,
drop a file named after the disease or symptom id into static/img/
(for example static/img/early_blight.jpg) and the site will use it automatically.
"""
import math
import random

LEAF = "M50 130 C110 20 290 20 350 130 C290 240 110 240 50 130Z"
GREEN, GREEN_DARK, VEIN = "#4C9A5B", "#2F7D4F", "#A8D5A0"
BROWN, BROWN_DARK = "#7A4A22", "#3E2410"


def _points(n, seed, margin=0.85, avoid_rib=True):
    rnd = random.Random(seed)
    pts, tries = [], 0
    while len(pts) < n and tries < 4000:
        tries += 1
        x = rnd.uniform(90, 310)
        half = 82 * math.sqrt(max(0.0, 1 - ((x - 200) / 150) ** 2)) * margin
        y = 130 + rnd.uniform(-half, half)
        if avoid_rib and abs(y - 130) < 6:
            continue
        pts.append((round(x, 1), round(y, 1)))
    return pts


def _veins(color=VEIN, width=2.2, opacity=0.85):
    parts = [f'<path d="M50 130 L350 130" stroke="{color}" stroke-width="{width + 1.5}" opacity="{opacity}"/>']
    for x in range(95, 320, 38):
        parts.append(f'<path d="M{x} 130 L{x + 34} 88" stroke="{color}" stroke-width="{width}" opacity="{opacity}" fill="none"/>')
        parts.append(f'<path d="M{x} 130 L{x + 34} 172" stroke="{color}" stroke-width="{width}" opacity="{opacity}" fill="none"/>')
    return "".join(parts)


def _base_leaf(fill=GREEN, stroke=GREEN_DARK):
    return (f'<path d="{LEAF}" fill="{fill}" stroke="{stroke}" stroke-width="3"/>'
            f'<path d="M50 130 C30 138 18 150 10 168" stroke="{stroke}" stroke-width="6" fill="none" stroke-linecap="round"/>'
            + _veins())


def _clip(body):
    return f'<g clip-path="url(#lf)">{body}</g>'


# ---------- leaf-based overlays ----------

def rings(bg):
    out = ""
    for x, y in [(135, 108), (215, 160), (270, 100), (160, 168), (255, 150)]:
        out += f'<circle cx="{x}" cy="{y}" r="27" fill="#E7D35B" opacity=".55"/>'
        out += f'<circle cx="{x}" cy="{y}" r="16" fill="{BROWN}"/>'
        out += f'<circle cx="{x}" cy="{y}" r="11" fill="none" stroke="{BROWN_DARK}" stroke-width="2"/>'
        out += f'<circle cx="{x}" cy="{y}" r="6" fill="none" stroke="{BROWN_DARK}" stroke-width="2"/>'
        out += f'<circle cx="{x}" cy="{y}" r="2" fill="{BROWN_DARK}"/>'
    return _base_leaf() + _clip(out)


def spots(bg):
    rnd = random.Random(5)
    out = ""
    for x, y in _points(26, 5, 0.9):
        rx, ry = rnd.uniform(4, 8), rnd.uniform(3, 5)
        out += f'<ellipse cx="{x}" cy="{y}" rx="{rx + 3}" ry="{ry + 3}" fill="#D6C456" opacity=".5"/>'
        out += f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{BROWN}" stroke="{BROWN_DARK}" stroke-width="1"/>'
    return _base_leaf() + _clip(out)


def angular(bg):
    rnd = random.Random(8)
    out = ""
    for x, y in _points(9, 8, 0.85):
        pts = [(x - 16 + rnd.uniform(-4, 4), y - 8), (x - 2, y - 14 + rnd.uniform(-3, 3)),
               (x + 16 + rnd.uniform(-4, 4), y - 5), (x + 12, y + 10 + rnd.uniform(-3, 3)),
               (x - 10, y + 12)]
        d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts) + "Z"
        out += f'<path d="{d}" fill="#34401F" opacity=".78" stroke="#202A12" stroke-width="2"/>'
    return _base_leaf() + _clip(out)


def diamond(bg):
    out = ""
    for x, y in _points(6, 3, 0.65):
        out += f'<path d="M{x - 24} {y} L{x} {y - 11} L{x + 24} {y} L{x} {y + 11}Z" fill="#CFC9B8" stroke="{BROWN}" stroke-width="4" stroke-linejoin="round"/>'
        out += f'<path d="M{x - 10} {y} L{x} {y - 4} L{x + 10} {y} L{x} {y + 4}Z" fill="#EFEBDD"/>'
    return _base_leaf() + _clip(out)


def powder(bg):
    rnd = random.Random(21)
    out = ""
    for x, y in _points(10, 21, 0.9, False):
        out += f'<circle cx="{x}" cy="{y}" r="{rnd.uniform(14, 24):.1f}" fill="#FFFFFF" opacity=".28"/>'
    for x, y in _points(90, 22, 0.95, False):
        out += f'<circle cx="{x}" cy="{y}" r="{rnd.uniform(2, 6):.1f}" fill="#FFFFFF" opacity="{rnd.uniform(.5, .9):.2f}"/>'
    return _base_leaf() + _clip(out)


def stripes(bg):
    out = ""
    for off in (-62, -44, -26, -9, 9, 26, 44, 62):
        out += f'<path d="M70 {130 + off} L330 {130 + off}" stroke="#F3D21C" stroke-width="3.5" stroke-dasharray="9 3" opacity=".95"/>'
        out += f'<path d="M70 {130 + off + 3} L330 {130 + off + 3}" stroke="#D9A511" stroke-width="1.2" stroke-dasharray="3 9" opacity=".8"/>'
    return _base_leaf() + _clip(out)


def pustules(bg):
    rnd = random.Random(31)
    out = ""
    for x, y in _points(55, 31, 0.9):
        r = rnd.uniform(2.5, 4.6)
        out += f'<circle cx="{x}" cy="{y}" r="{r + 1.5:.1f}" fill="#F0B24A" opacity=".55"/>'
        out += f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="#D9631E"/>'
        out += f'<circle cx="{x}" cy="{y}" r="{r / 2:.1f}" fill="#9C3E0C"/>'
    return _base_leaf() + _clip(out)


def tipblight(bg):
    out = ('<path d="M232 60 Q252 92 234 130 Q252 168 232 205 L360 215 L360 45Z" fill="#E8B923" opacity=".9"/>'
           '<path d="M285 70 Q300 100 288 130 Q300 160 285 192 L360 205 L360 55Z" fill="#B97A13" opacity=".9"/>'
           '<path d="M232 60 Q252 92 234 130 Q252 168 232 205" stroke="#F4DE74" stroke-width="5" fill="none" opacity=".8"/>')
    return _base_leaf() + _clip(out)


def yellow(bg):
    out = '<rect x="40" y="20" width="320" height="220" fill="#DDD44A" opacity=".8"/>'
    veins = _veins("#7CB65A", 2.4, 0.9)
    return _base_leaf() + _clip(out) + veins


def holes(bg):
    rnd = random.Random(41)
    out = ""
    for x, y in _points(9, 41, 0.85):
        r = rnd.uniform(6, 14)
        out += f'<ellipse cx="{x}" cy="{y}" rx="{r + 3:.1f}" ry="{r * .8 + 3:.1f}" fill="{BROWN}" opacity=".85"/>'
        out += f'<ellipse cx="{x}" cy="{y}" rx="{r:.1f}" ry="{r * .8:.1f}" fill="{bg}"/>'
    return _base_leaf() + _clip(out)


def caterpillar(bg):
    notches = ""
    for x, y, r in [(140, 54, 15), (186, 42, 17), (236, 46, 14), (284, 66, 15), (150, 205, 13), (230, 212, 15)]:
        notches += f'<circle cx="{x}" cy="{y}" r="{r + 3}" fill="{BROWN}" opacity=".8"/><circle cx="{x}" cy="{y}" r="{r}" fill="{bg}"/>'
    body = ""
    for i in range(8):
        cx, cy = 118 + i * 17, 160 + 7 * math.sin(i * 0.9)
        body += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="10" fill="#8DC63F" stroke="#4F7A1A" stroke-width="2"/>'
        body += f'<path d="M{cx - 3:.1f} {cy - 8:.1f} L{cx - 3:.1f} {cy + 8:.1f}" stroke="#4F7A1A" stroke-width="1.2"/>'
    body += '<circle cx="254" cy="165" r="12" fill="#5B7F1F" stroke="#3D5A12" stroke-width="2"/><circle cx="259" cy="161" r="2.2" fill="#fff"/><circle cx="259" cy="161" r=".9" fill="#000"/>'
    return _base_leaf() + _clip(notches) + body


def whitefly(bg):
    rnd = random.Random(51)
    out = ""
    for x, y in _points(34, 51, 0.9, False):
        a = rnd.uniform(-40, 40)
        out += (f'<g transform="translate({x} {y}) rotate({a:.0f})">'
                '<ellipse cx="-4" cy="-3" rx="8" ry="3.4" fill="#fff" stroke="#C9D3C2" stroke-width=".7" transform="rotate(-18)"/>'
                '<ellipse cx="-4" cy="3" rx="8" ry="3.4" fill="#fff" stroke="#C9D3C2" stroke-width=".7" transform="rotate(18)"/>'
                '<ellipse cx="0" cy="0" rx="3.6" ry="2.3" fill="#F7E9A0" stroke="#B8A94A" stroke-width=".7"/></g>')
    return _base_leaf("#78B26C") + _clip(out)


def aphids(bg):
    rnd = random.Random(61)
    out = ""
    for _ in range(46):
        x = rnd.uniform(110, 300)
        y = 130 + rnd.uniform(-30, 30) * (1 - abs(x - 200) / 150 + .3)
        a = rnd.uniform(0, 180)
        out += (f'<g transform="translate({x:.1f} {y:.1f}) rotate({a:.0f})">'
                '<ellipse rx="6.2" ry="3.7" fill="#A6D854" stroke="#587F1C" stroke-width="1"/>'
                '<path d="M4 -1 L9 -4 M4 1 L9 4" stroke="#587F1C" stroke-width=".9"/>'
                '<circle cx="-1" cy="-1" r=".8" fill="#2B3B0C"/></g>')
    return _base_leaf() + out


def sooty(bg):
    out = ""
    for x, y in _points(6, 71, 0.8, False):
        out += (f'<path d="M{x - 26} {y} Q{x - 18} {y - 22} {x} {y - 14} Q{x + 22} {y - 20} {x + 28} {y + 2} '
                f'Q{x + 18} {y + 22} {x} {y + 16} Q{x - 20} {y + 20} {x - 26} {y}Z" fill="#1E1E1E" opacity=".8"/>')
    rnd = random.Random(72)
    for x, y in _points(22, 73, 0.95, False):
        r = rnd.uniform(3, 6)
        out += f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="#F4FBFF" opacity=".55"/><circle cx="{x - 1}" cy="{y - 1}" r="{r / 3:.1f}" fill="#fff"/>'
    return _base_leaf() + _clip(out)


def curl(bg):
    return (
        '<path d="M50 135 C110 78 290 78 350 135 C290 172 110 172 50 135Z" fill="#6AA85A" stroke="#2F7D4F" stroke-width="3"/>'
        '<path d="M60 128 C120 82 280 82 340 128" stroke="#2F7D4F" stroke-width="15" fill="none" stroke-linecap="round" opacity=".85"/>'
        '<path d="M70 124 C125 90 275 90 330 124" stroke="#9CCB7E" stroke-width="3" fill="none" stroke-linecap="round" opacity=".8"/>'
        '<path d="M60 142 C120 170 280 170 340 142" stroke="#2F7D4F" stroke-width="13" fill="none" stroke-linecap="round" opacity=".85"/>'
        '<path d="M50 135 L350 135" stroke="#A8D5A0" stroke-width="3" opacity=".7"/>'
        '<path d="M120 100 q6 8 0 16 M170 94 q6 8 0 16 M230 94 q6 8 0 16 M280 100 q6 8 0 16" stroke="#E5D86A" stroke-width="3" fill="none" opacity=".8"/>'
        '<path d="M50 135 C30 142 18 154 10 172" stroke="#2F7D4F" stroke-width="6" fill="none" stroke-linecap="round"/>'
    )


# ---------- whole-plant / other scenes ----------

def _drooping_leaf(x, y, angle, fill, stroke):
    return (f'<g transform="translate({x} {y}) rotate({angle})"><path d="M0 0 C14 -16 44 -16 60 0 C44 16 14 16 0 0Z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="2"/><path d="M0 0 L58 0" stroke="{stroke}" stroke-width="1.5"/></g>')


def _wilt(yellow_side):
    soil = ('<ellipse cx="200" cy="232" rx="110" ry="20" fill="#7B5A3C"/>'
            '<ellipse cx="200" cy="228" rx="92" ry="12" fill="#8E6B49"/>'
            '<path d="M120 222 q4 -8 8 0 M278 222 q4 -8 8 0" stroke="#6AA9D9" stroke-width="3" fill="none"/>')
    stem = '<path d="M200 226 C198 170 204 120 232 84" stroke="#6E8F45" stroke-width="9" fill="none" stroke-linecap="round"/>'
    leaves = ""
    spec = [(200, 190, 150), (201, 165, 28), (202, 140, 145), (206, 125, 35), (216, 104, 120), (230, 86, 60)]
    for i, (x, y, a) in enumerate(spec):
        left = a > 90
        if yellow_side:
            fill, stroke = ("#DDD04A", "#A99B23") if left else ("#8FAE62", "#5C7A38")
        else:
            fill, stroke = "#93AD66", "#5E7A3A"
        leaves += _drooping_leaf(x, y, a + (15 if left else 40), fill, stroke)
    return soil + stem + leaves


def wilt(bg):
    return _wilt(False)


def yellowwilt(bg):
    return _wilt(True)


def deadheart(bg):
    water = '<rect x="0" y="212" width="400" height="48" fill="#8FC1DF" opacity=".55"/><path d="M20 224 q20 -6 40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0" stroke="#fff" stroke-width="2" fill="none" opacity=".7"/>'
    blades = ""
    for x, dx in [(130, -26), (160, -10), (240, 12), (270, 28), (205, 0)]:
        color = "#4C9A5B"
        blades += (f'<path d="M{x} 214 Q{x + dx / 2} 140 {x + dx} 50" stroke="{color}" stroke-width="13" fill="none" stroke-linecap="round"/>'
                   f'<path d="M{x} 214 Q{x + dx / 2} 140 {x + dx} 50" stroke="#7FC38C" stroke-width="3" fill="none" stroke-linecap="round" opacity=".8"/>')
    dead = ('<path d="M190 214 Q182 150 178 110 Q176 90 192 82" stroke="#A98550" stroke-width="10" fill="none" stroke-linecap="round"/>'
            '<path d="M190 214 Q182 150 178 110" stroke="#D6B982" stroke-width="2.5" fill="none" opacity=".8"/>')
    larva = '<ellipse cx="190" cy="196" rx="12" ry="4.5" fill="#F3E6BD" stroke="#B9A460" stroke-width="1.5"/>'
    return water + blades + dead + larva


def folded(bg):
    return (
        '<path d="M30 168 C120 100 260 100 370 140" stroke="#3E8A50" stroke-width="40" fill="none" stroke-linecap="round"/>'
        '<path d="M30 168 C120 100 260 100 370 140" stroke="#5BAA6A" stroke-width="22" fill="none" stroke-linecap="round"/>'
        '<path d="M30 168 C120 100 260 100 370 140" stroke="#2C6B3C" stroke-width="3" fill="none" stroke-dasharray="2 0"/>'
        '<path d="M100 128 L130 122 M170 114 L205 112 M240 116 L275 120 M310 128 L340 136" stroke="#F4F7EA" stroke-width="7" stroke-linecap="round" opacity=".92"/>'
        '<ellipse cx="318" cy="132" rx="22" ry="8" fill="#E4EBA6" stroke="#8C9A3A" stroke-width="2" transform="rotate(14 318 132)"/>'
        '<circle cx="338" cy="136" r="6" fill="#6F7C25"/>'
    )


def stunted(bg):
    def plant(x, h, color, dark):
        out = f'<path d="M{x} 224 L{x} {224 - h}" stroke="{dark}" stroke-width="6" stroke-linecap="round"/>'
        for i in range(4):
            y = 224 - h * (0.3 + 0.2 * i)
            s = 16 + h / 5
            out += (f'<path d="M{x} {y} q{-s} {-s / 2} {-s * 1.4} {-s / 4}" stroke="{dark}" stroke-width="1" fill="{color}"/>'
                    f'<path d="M{x} {y} q{s} {-s / 2} {s * 1.4} {-s / 4}" stroke="{dark}" stroke-width="1" fill="{color}"/>')
        return out
    soil = '<ellipse cx="200" cy="232" rx="170" ry="16" fill="#7B5A3C"/>'
    return soil + plant(120, 56, "#C8CE58", "#8A8E2A") + plant(280, 150, "#5FAE6C", "#2F7D4F")


def fruithole(bg):
    return (
        '<defs><radialGradient id="fr" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#F26B57"/><stop offset="1" stop-color="#B8271B"/></radialGradient></defs>'
        '<circle cx="200" cy="140" r="82" fill="url(#fr)" stroke="#8C1D14" stroke-width="3"/>'
        '<path d="M200 66 l-9 14 -17 -3 11 12 -9 15 17 -6 7 14 7 -14 17 6 -9 -15 11 -12 -17 3z" fill="#4C9A5B" stroke="#2F7D4F" stroke-width="2" transform="scale(.9) translate(22 8)"/>'
        '<circle cx="236" cy="156" r="32" fill="#6B3B1E" opacity=".55"/>'
        '<ellipse cx="236" cy="156" rx="14" ry="11" fill="#2A1308"/>'
        '<path d="M236 168 q4 14 -2 24" stroke="#C9A64F" stroke-width="4" fill="none" stroke-linecap="round"/>'
        '<circle cx="262" cy="178" r="2.5" fill="#4A2A12"/><circle cx="250" cy="190" r="2" fill="#4A2A12"/><circle cx="222" cy="186" r="2.2" fill="#4A2A12"/>'
        '<ellipse cx="168" cy="110" rx="18" ry="9" fill="#fff" opacity=".35" transform="rotate(-30 168 110)"/>'
    )


KINDS = {
    "rings": ("#EAF1DD", rings), "spots": ("#EAF1DD", spots), "angular": ("#E6EFE3", angular),
    "diamond": ("#E8F0E4", diamond), "powder": ("#E6EEE8", powder), "stripes": ("#EFF3DA", stripes),
    "pustules": ("#F3EEDC", pustules), "tipblight": ("#F1EEDC", tipblight), "yellow": ("#F0F0D4", yellow),
    "holes": ("#E8F1E2", holes), "caterpillar": ("#E8F1E2", caterpillar), "whitefly": ("#E6F0EA", whitefly),
    "aphids": ("#E9F1DF", aphids), "sooty": ("#E3ECE3", sooty), "curl": ("#E8F0DF", curl),
    "wilt": ("#EEF0E2", wilt), "yellowwilt": ("#F3F1DA", yellowwilt), "deadheart": ("#E6F0F2", deadheart),
    "folded": ("#E8F1E2", folded), "stunted": ("#EEF1E0", stunted), "fruithole": ("#F4ECDD", fruithole),
}


def render(kind):
    bg, fn = KINDS.get(kind, KINDS["yellow"])
    body = fn(bg)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 260" role="img">'
        f'<defs><clipPath id="lf"><path d="{LEAF}"/></clipPath></defs>'
        f'<rect width="400" height="260" fill="{bg}"/>{body}</svg>'
    )
