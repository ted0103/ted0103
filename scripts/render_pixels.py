"""Rebuild the profile artwork with Python 3.10+, fonttools and the two
Google Fonts from the portfolio (PixelifySans-Bold.ttf, Silkscreen-Bold.ttf).
Run python scripts/render_pixels.py /path/to/fonts
"""

import math
import random
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parents[1] / "assets" / "pixels"
W = 480
INK = "#14132f"
WHITE = "#fff7dc"
rng = random.Random()
rand = rng.randint
pick = rng.choice


def lettering(name, text, x, baseline, width, color, shadow=None, *, key=None):
    font = TTFont(Path(sys.argv[1]) / f"{name}-Bold.ttf")
    glyphs = font.getGlyphSet()
    pen = SVGPathPen(glyphs)
    length = 0
    parts = []
    for c in text:
        glyph = glyphs[font.getBestCmap()[ord(c)]]
        glyph.draw(pen)
        if pen.getCommands():
            parts.append(
                f'<path transform="translate({length})" d="{pen.getCommands()}"/>'
            )
        length += glyph.width
        pen = SVGPathPen(glyphs)
    k = width / length
    key = key or "word" + str(baseline)
    add(
        f'<defs><g id="{key}" transform="scale({k:.6f} {-k:.6f})">{"".join(parts)}</g></defs>'
    )
    if shadow:
        add(f'<use href="#{key}" x="{x + 1}" y="{baseline + 2}" fill="{shadow}"/>')
    add(f'<use href="#{key}" x="{x}" y="{baseline}" fill="{color}"/>')


def start(title, height, seed=21, width=W):
    global svg, add
    rng.seed(seed)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img">',
        f"<title>{title}</title>",
    ]
    add = svg.append


def save(name):
    (OUT / (name + ".svg")).write_text("\n".join(svg) + "\n</svg>\n")


def box(x, y, w, h, c):
    if w > 0 and h > 0:
        add(f'<path fill="{c}" d="M{x} {y}h{w}v{h}h-{w}Z"/>')


def gradient(key, colors, horizontal=False):
    direction = 'x2="1" y2="0"' if horizontal else 'x2="0" y2="1"'
    add(f'<linearGradient id="{key}" {direction}>')
    for p, color in colors:
        add(f'<stop offset="{p}" stop-color="{color}"/>')
    add("</linearGradient>")
    return f"url(#{key})"


def pixels(points, color):
    # Combine runs of neighbouring pixels in a single path.
    rows = {}
    for x, y in points:
        rows.setdefault(y, set()).add(x)
    d = []
    for y, row in sorted(rows.items()):
        a = b = min(row)
        for x in sorted(row)[1:]:
            if x > b + 1:
                d.append(f"M{a} {y}h{b - a + 1}v1H{a}Z")
                a = x
            b = x
        d.append(f"M{a} {y}h{b - a + 1}v1H{a}Z")
    add(f'<path fill="{color}" d="{"".join(d)}"/>')


def disk(cx, cy, r, color):
    pixels(
        (
            (x, y)
            for x in range(cx - r, cx + r + 1)
            for y in range(cy - r, cy + r + 1)
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r
        ),
        color,
    )


def sparkle(x, y, c, size=2):
    box(x - size, y, size * 2 + 1, 1, c)
    box(x, y - size, 1, size * 2 + 1, c)


def sprite(x, y, rows, palette, scale=1):
    add(f'<g transform="translate({x} {y}) scale({scale})">')
    for key, color in palette.items():
        if key not in rows:
            continue
        pixels(
            (
                (u, v)
                for v, row in enumerate(rows.split())
                for u, pix in enumerate(row)
                if pix == key
            ),
            color,
        )
    add("</g>")


MOTION = """<style>
@media (prefers-reduced-motion: no-preference) {
 .shine { animation: glint 3.8s ease-in-out infinite alternate }
 .late { animation-delay:-2.5s }
 .rail { animation: pass 26s linear infinite }
 .mist { animation: breeze 16s ease-in-out infinite alternate }
 .firefly { animation: drift 5s ease-in-out infinite alternate }
 .tail { animation: flick 5s steps(3) infinite; transform-origin: 69px 151px }
 @keyframes glint { from{opacity:.3} to{opacity:1} }
 @keyframes breeze { to{transform:translateX(13px)} }
 @keyframes drift { from{opacity:.35} to{transform:translate(4px,-6px);opacity:1} }
 @keyframes pass { from{transform:translateX(280px)} to{transform:translateX(-525px)} }
 @keyframes flick { 0%,52%,100%{transform:rotate(0)} 65%,75%{transform:rotate(-20deg)} }
}
</style>"""


def cloud(x, y, w, h, body, edge):
    # Thin banks of backlit, stepped clouds.
    top = [0] * w
    for _ in range(w // 4):
        a = rand(0, w - 1)
        r = rand(3, max(4, w // 5))
        peak = rand(h // 3, h) * math.sin(math.pi * a / w)
        for u in range(max(0, a - r), min(w, a + r)):
            top[u] = max(top[u], round(peak * math.sqrt(1 - ((u - a) / r) ** 2)))
    pixels(((x + i, y - j) for i, v in enumerate(top) for j in range(v)), body)
    pixels(((x + i, y - v + 1) for i, v in enumerate(top) if v), edge)
    for _ in range(6):
        box(x + rand(-5, w - 6), y + rand(1, 5), rand(3, 14), 1, pick([edge, body]))


def skyline(y, low, high, dark, side, lights):
    x = -2
    windows = {c: [] for c in lights}
    while x < W:
        w, h = rand(5, 19), rand(low, high)
        top = y - h
        box(x, top, w, h, dark)
        box(x + 2, top - rand(1, 4), rand(2, w - 2), 5, dark)
        edge = x if x > 305 else x + w - 2
        box(edge, top, 2, h, side)
        for i in range(x + 2, x + w - 2, 3):
            for j in range(top + 2, y, 4):
                if rng.random() < 0.45:
                    windows[pick(lights)].append((i, j))
        x += w + rand(0, 2)
    for c, cells in windows.items():
        pixels(cells, c)


def twin(x):
    box(x, 16, 1, 41, "#39355d")
    box(x - 1, 26, 3, 11, "#664976")
    box(x - 2, 32, 5, 7, "#493f68")
    for y, radius, h in [
        (37, 4, 8),
        (45, 6, 11),
        (56, 8, 18),
        (74, 10, 20),
        (94, 12, 29),
    ]:
        box(x - radius, y, 2 * radius + 1, h, "#302853")
        box(x - radius, y, 3, h, "#ae7994")
        box(x - radius + 3, y, 2, h, "#70547e")
        for j in range(y, y + h, 3):
            box(x - radius - 1, j, 2 * radius + 3, 1, "#89658e")
            box(x - radius - 1, j, radius, 1, "#ffd2a4")
            box(x + 1, j, 2, 1, "#edb3a8")
    add('<g class="shine">')
    box(x, 15, 1, 2, "#ffe59b")
    add("</g>")


def typewriter():
    # Keep a complete line when the viewer prefers less motion or disables CSS.
    lines = ("Code / Design / Film", "Computer Science", "Universiti Malaya")
    styles = []
    for i, line in enumerate(lines):
        width = round(179 * len(line) / len(lines[0]))
        delay = 5 * i - 1.6
        styles.append(f"""
        .type{i} .mask {{animation: line{i} 15s {delay}s steps({len(line)}) infinite}}
        .type{i} .caret {{animation: move{i} 15s {delay}s steps({len(line)}) infinite, blink 1s steps(1) infinite}}
        @keyframes line{i} {{
            0%,32%,100% {{transform:scaleX(0)}}
            10%,28% {{transform:scaleX(1)}}
        }}
        @keyframes move{i} {{
            0%,32%,100% {{transform:translateX(0)}}
            10%,28% {{transform:translateX({width}px)}}
        }}""")
    add(
        """<style>
        .type1,.type2,.caret {opacity:0}
        @media (prefers-reduced-motion:no-preference) {
            .type0,.type1,.type2 {opacity:1}
            .mask {transform-box:fill-box;transform-origin:left;transform:scaleX(0)}
            .caret {opacity:1}
            @keyframes blink {50%{opacity:0}}
"""
        + "".join(styles)
        + "}</style>"
    )
    for i, line in enumerate(lines):
        width = round(179 * len(line) / len(lines[0]))
        add(
            f'<g class="type{i}"><clipPath id="typing{i}"><rect class="mask" x="24" y="71" width="{width + 5}" height="22"/></clipPath><g clip-path="url(#typing{i})">'
        )
        lettering(
            "Silkscreen", line, 24, 87, width, "#ffdfc4", "#472651", key=f"line{i}"
        )
        add('<path class="caret" fill="#ffedbd" d="M25 77h3v12h-3Z"/></g></g>')


def hero():
    start("Tan Ted Hang · Kuala Lumpur at dusk", 168)
    add(MOTION)
    box(
        0,
        0,
        W,
        168,
        gradient(
            "dusk",
            [
                (0, "#262356"),
                (0.24, "#694c98"),
                (0.48, "#e787a2"),
                (0.64, "#ffc187"),
                (0.8, "#fb9274"),
                (1, "#472953"),
            ],
        ),
    )
    add(
        '<radialGradient id="sunlight"><stop stop-color="#ffec88"/><stop offset="1" stop-color="#ff9b61" stop-opacity="0"/></radialGradient>'
    )
    box(210, -14, 216, 201, "url(#sunlight)")
    disk(316, 86, 28, "#fff2aa")
    for i in range(2):
        add(f'<g class="shine {"late" if i else ""}">')
        for _ in range(34):
            box(
                rand(5, 476), rand(3, 52), 1, 1, pick(["#ffc2c0", "#ead7ff", "#f6c8e5"])
            )
        for x, y in [
            [(28, 18), (240, 34), (332, 16), (453, 27)],
            [(142, 15), (266, 20), (357, 43)],
        ][i]:
            sparkle(x, y, WHITE)
        add("</g>")
    add('<g class="mist">')
    for x, y, w, h in [
        (-32, 34, 105, 11),
        (205, 58, 74, 11),
        (240, 52, 82, 9),
        (391, 35, 142, 22),
        (357, 64, 93, 10),
    ]:
        cloud(x, y, w, h, "#96518b", "#dd82a6")
    for x, y, w, h in [
        (237, 85, 64, 10),
        (322, 82, 53, 9),
        (382, 85, 115, 25),
        (87, 97, 94, 9),
    ]:
        cloud(x, y, w, h, "#eb8898", "#ffc294")
    add("</g>")
    add(
        '<linearGradient id="shade"><stop stop-color="#241d52" stop-opacity=".87"/><stop offset=".60" stop-color="#392457" stop-opacity="0"/></linearGradient>'
    )
    box(0, 0, W, 135, "url(#shade)")
    skyline(136, 12, 38, "#985880", "#dc8096", ["#fac189", "#ec8f8a"])
    # KL Tower and the Petronas skybridge.
    box(261, 41, 1, 84, "#4c3666")
    box(259, 60, 5, 65, "#53355d")
    box(259, 67, 1, 55, "#ffc797")
    for j, w in enumerate([3, 4, 4, 5, 7, 7, 7, 6, 6, 5, 4, 3]):
        box(261 - w, 52 + j, w * 2 + 1, 1, "#f9a686" if j in (3, 6, 9) else "#593a69")
    box(261, 41, 1, 2, WHITE)
    box(376, 79, 40, 4, "#32234a")
    box(376, 80, 40, 1, "#fbaf95")
    for j in range(12):
        box(392 - j, 83 + j, 2, 1, "#43365e")
        box(398 + j, 83 + j, 2, 1, "#43365e")
    twin(376)
    twin(416)
    skyline(138, 12, 39, "#503864", "#9e5780", ["#e59199", "#ffd493"])
    skyline(143, 8, 28, "#282249", "#3f2a5b", ["#fbaf85", "#bd719b", "#65639a"])
    # A passing elevated train.
    add('<g class="rail" transform="translate(-68)">')
    for x in range(222, 427, 41):
        box(x, 128, 40, 10, "#352444")
        box(x + 1, 127, 38, 1, "#ffb390")
        box(x + 2, 126, 35, 1, "#854870")
        box(x, 135, 40, 1, "#e86672")
        for n in range(6):
            box(x + 2 + 6 * n, 130, 5, 3, pick(["#f1a886", "#ffe79f", "#ffcc95"]))
        box(x + 37, 129, 2, 5, "#bb7786")
    box(221, 134, 2, 1, WHITE)
    add("</g>")
    box(0, 142, W, 26, "#482e52")
    box(0, 138, W, 5, "#181733")
    box(0, 139, W, 1, "#70517b")
    for x in range(0, W, 45):
        box(x, 143, 7, 16, INK)
        box(x - 3, 143, 13, 3, INK)
    skyline(168, 11, 23, INK, "#241f41", ["#bd696a", "#674473"])
    box(0, 148, 154, 20, "#292043")
    box(0, 155, 154, 1, "#39254b")
    box(0, 162, 154, 1, "#39254b")
    box(0, 148, 154, 2, "#774565")
    box(0, 147, 154, 1, "#f18b83")
    # Cat on the parapet.
    sprite(
        43,
        116,
        """
    ...k........k...
    ...kk......kk...
    ...kkk....kkk...
    ...kkkkkkkkkk...
    ..kkkkkkkkkkkk..
    ..kkkkkkkkkkkr..
    ...kkkkkkkkkr...
    ....kkkkkkkr....
    ....kkkkkkkkr...
    ...kkkkkkkkkr...
    ...kkkkkkkkkkr..
    ..kkkkkkkkkkkr..
    ..kkkkkkkkkkkkr.
    ..kkkkkkkkkkkkr.
    .kkkkkkkkkkkkkr.
    .kkkkkkkkkkkkkk.
    ..kkkkkkkkkkkkk.
    """,
        {"k": "#100f27", "r": "#ffb083"},
        2,
    )
    add(
        '<g class="tail"><path fill="#100f27" d="M66 145h9v3h4v4h2v9h-4v-7h-3v-3h-8Z"/></g>'
    )
    for x in [0, 5, 10, 14, 19, 27, 130, 138, 145, 150, 460, 465, 473, 478]:
        for j in range(8):
            a, b = rand(-6, 6), rand(3, 10)
            pixels(
                (
                    (x + round(a * (k / b) ** 2), (147 if x < 155 else 168) - k)
                    for k in range(b)
                ),
                INK,
            )
    for x, y in [(277, 64), (285, 59), (291, 67)]:
        sprite(x, y, "kk...kk ..k.k.. ...k...", {"k": "#512d55"})
    lettering("PixelifySans", "Tan Ted Hang", 22, 65, 217, WHITE, "#32214c")
    typewriter()
    save("kuala-lumpur")


def ridge(y, amp, color, trees=False):
    h = rand(-3, 3)
    edge = []
    for x in range(W):
        if x % 3 == 0:
            h = max(-4, min(4, h + rand(-1, 1)))
        v = round(y + amp * math.sin(x / 33) + h)
        edge.append(f"H{x}V{v}")
        if trees and rand(0, 3) == 0:
            ht = rand(4, 15)
            pixels(
                (
                    (x + i, v - j)
                    for j in range(ht)
                    for i in range(-((ht - j) // 5), (ht - j) // 5 + 1)
                ),
                color,
            )
    add(f'<path d="M0 {y}{"".join(edge)}H480V94H0Z" fill="{color}"/>')


def flower(x, y, size, shade, light):
    sprite(
        x,
        y,
        """
    ...pp..pp...
    ..pllppllp..
    ..pllllllp..
    pppllllllppp
    pllllyyllllp
    .pllyyyyllp.
    .ppllyyllpp.
    .plllpllllp.
    pppllppllppp
    ..pllppllp..
    ...pp..pp...
    """,
        {"p": shade, "l": light, "y": "#ffaf38"},
        size,
    )


def everlife():
    start("Everlife · A private photo journal", 94, 61)
    add(MOTION)
    box(
        0,
        0,
        W,
        94,
        gradient(
            "lake",
            [(0, "#175363"), (0.45, "#5cb8a2"), (0.64, "#ffe49d"), (1, "#ffc877")],
        ),
    )
    disk(350, 44, 23, "#fff4c6")
    add('<g class="mist">')
    for x, y, w, h in [(230, 27, 86, 14), (357, 27, 63, 9), (403, 17, 80, 12)]:
        cloud(x, y, w, h, "#8ecfbc", "#dbedc0")
    add("</g>")
    ridge(51, 10, "#508e80")
    ridge(60, 7, "#256568", True)
    box(0, 65, W, 29, gradient("pond", [(0, "#78cab1"), (1, "#163b48")]))
    for _ in range(65):
        x, y = rand(204, 478), rand(65, 86)
        box(x, y, rand(2, 12), 1, "#fff3a1" if abs(x - 350) < 20 else "#9bdebf")
    ridge(88, 6, "#103f40")
    woods = []
    for x in [*range(0, 239, 4), *range(420, 500, 5)]:
        base = 68 - round(58 * max(0, (125 - x) / 125)) if x < 239 else 64 - (x - 420)
        ht = rand(10, 45)
        if x >= 135:
            woods.extend(
                (x + i, base - j)
                for j in range(ht)
                for i in range(-((ht - j) // 4), (ht - j) // 4 + 1)
            )
        box(x - 4, base, 9, 94 - base, "#153e42")
    pixels(woods, "#153e42")
    add(
        '<linearGradient id="haze"><stop stop-color="#06272d"/><stop offset=".4" stop-color="#092e31" stop-opacity=".95"/><stop offset=".68" stop-color="#124444" stop-opacity="0"/></linearGradient>'
    )
    box(0, 0, W, 94, "url(#haze)")
    # A carpet of wildflowers frames the lake.
    grass = {}
    flowers = []
    for x in range(168, 490, 3):
        height = int(30 - 30 * math.exp(-(((x - 344) / 61) ** 2))) + rand(-8, 9)
        if x < 237:
            height = max(0, height - (237 - x) // 2)
        if x > 405:
            height += (x - 405) // 3
        for i in range(3):
            rise = rand(1, max(2, height))
            bend = rand(-10, 10)
            color = pick(["#103832", "#347655", "#1f594a", "#629650"])
            grass.setdefault(color, []).extend(
                (x + round(bend * (v / rise) ** 2), 94 - v) for v in range(rise)
            )
        if height > 5 and rand(0, 2) == 0:
            flowers.append(
                (x, 95 - height, pick(["#fdb35c", WHITE, "#ffe19b"]), rand(1, 2))
            )
    for color, blades in grass.items():
        pixels(blades, color)
    for item in flowers:
        sparkle(*item)
    for x, y, size in [
        (233, 64, 1),
        (273, 72, 1),
        (373, 79, 1),
        (404, 52, 2),
        (449, 30, 2),
        (432, 75, 1),
    ]:
        box(x + size * 6, y + size * 9, 2, 89 - y, "#89aa57")
        flower(
            x,
            y,
            size,
            "#e69a5b" if size == 1 else "#ffc483",
            "#ffd861" if size == 1 else "#fff7d0",
        )
    for i in range(2):
        add(f'<g class="firefly" style="animation-delay:-{3 * i}s">')
        for _ in range(10):
            x, y = rand(160, 315), rand(14, 86)
            if not (x < 186 and y < 70):
                sparkle(x, y, "#ffe187", rand(0, 1))
        add("</g>")
    lettering("PixelifySans", "Everlife", 22, 58, 138, WHITE, "#173d43")
    save("everlife")


def celestial():
    start("Celestial Archive · A bilingual tarot deck", 94, 11)
    add(MOTION)
    box(
        0,
        0,
        W,
        94,
        gradient("night", [(0, "#141335"), (0.62, "#382563"), (1, "#9969ac")]),
    )
    for i in range(2):
        add(f'<g class="shine {"late" if i else ""}">')
        for _ in range(95):
            x, y = rand(0, 480), rand(1, 93)
            if x > 250 or y < 23 or y > 69:
                box(x, y, 1, 1, pick(["#fff0bd", "#b284bf", "#9694e5"]))
        for x, y in [
            [(52, 17), (321, 26), (456, 54), (244, 78)],
            [(183, 78), (303, 65), (414, 12), (283, 22)],
        ][i]:
            sparkle(x, y, "#ffd595")
        add("</g>")
    add('<g class="mist">')
    for x, y, w, h in [
        (-45, 88, 175, 13),
        (190, 93, 118, 15),
        (351, 91, 163, 26),
        (420, 41, 94, 15),
    ]:
        cloud(x, y, w, h, "#745695", "#c794bd")
    add("</g>")
    ridge(94, 4, "#38275c")
    for angle, cx, cy, motif in [
        (-21, 347, 55, "moon"),
        (21, 415, 55, "stars"),
        (0, 381, 47, "sun"),
    ]:
        add(f'<g transform="translate({cx} {cy}) rotate({angle})">')
        for a, c in [
            (0, "#110f33"),
            (2, "#ffcf94"),
            (3, "#332357"),
            (5, "#d18c7c"),
            (6, "#251e4a"),
        ]:
            box(a - 23, a - 38, 46 - 2 * a, 76 - 2 * a, c)
        for dx in [-12, 12]:
            for dy in [-27, 27]:
                sparkle(dx, dy, "#ffcc95", 1)
        if motif == "moon":
            disk(-1, 0, 11, WHITE)
            disk(3, -3, 10, "#251e4a")
            sparkle(6, -5, "#ffd192", 2)
        elif motif == "sun":
            for i in range(16):
                add(
                    f'<path transform="rotate({i * 22.5})" fill="#ffbc7f" d="M0-10l-1-2 1-{7 if i % 4 == 0 else 3} 1 {7 if i % 4 == 0 else 3}Z"/>'
                )
            disk(0, 0, 9, "#ed8758")
            disk(0, 0, 7, "#ffdd8a")
            for y in [-26, 26]:
                sparkle(0, y, WHITE)
        else:
            add('<path fill="#ffc680" d="M0-17L3-4 12 0 3 4 0 17-3 4-12 0-3-4Z"/>')
            sparkle(0, 0, "#fffae5", 4)
        add("</g>")
    lettering("PixelifySans", "Celestial Archive", 22, 58, 246, WHITE, "#251840")
    save("celestial")


hero()
everlife()
celestial()


def icon(name, rows):
    start(name, 16, width=16)
    # Short, infrequent accents keep moving parts away from the body copy.
    motion = {
        "computer": ("wink", "0%,30%,34%,100%{opacity:0} 31%,33%{opacity:1}"),
        "camera": ("glint", "0%,55%,68%,100%{opacity:0} 60%{opacity:1}"),
        "folder": (
            "peek",
            "0%,70%,86%,100%{transform:translateY(0)} 76%,80%{transform:translateY(-2px)}",
        ),
        "chart": ("grow", "0%,12%,100%{transform:scaleY(1)} 6%{transform:scaleY(.67)}"),
    }
    effect, steps = motion[name]
    add(f"""<style>
    .wink,.glint {{opacity:0}}
    @media (prefers-reduced-motion:no-preference) {{
        .{effect} {{animation:{effect} 7s ease-in-out infinite;transform-origin:bottom}}
        @keyframes {effect} {{{steps}}}
    }}
    </style>""")
    add('<g class="grow">' if name == "chart" else "<g>")
    sprite(
        0,
        0,
        rows,
        {
            "k": "#29203f",
            "g": "#7b629f",
            "p": "#eb7d91",
            "w": "#fff2cc",
            "y": "#ffcb6d",
            "b": "#729fe0",
            "m": "#65d7b7",
            "s": "#469990",
        },
    )
    add("</g>")
    if name == "computer":
        add('<path class="wink" fill="#469990" d="M8 4h2v1H8Z"/>')
    elif name == "camera":
        add('<path class="glint" fill="#fffde0" d="M12 0h1v2h2v1h-2v2h-1V3h-2V2h2Z"/>')
    elif name == "folder":
        add('<path class="peek" fill="#fff2cc" stroke="#29203f" d="M3 7V5h10v2Z"/>')
    save(name)


icon(
    "camera",
    """
................
.....kkkkkk.....
..kkkyyyyyykkk..
.kwwwwwyywwwppk.
kwwwwkkkkwwwwwkk
kgggkbbbbkgggggk
kggkbwwbbbkggggk
kggkbwggbbkggggk
kggkbbggbbkggggk
kggkbbbbbmkggggk
kgggkmmmmkgggggk
kwwwwkkkkwwwwwwk
.kkkkkkkkkkkkkk.
................
""",
)
icon(
    "folder",
    """
................
................
.kkkkkk.........
kywwwwwk........
kyyyyyyykkkkkkk.
kyyyyyyyyyyyyyyk
kypkkkkkkkkkkkpk
kykwwwwwwwwwwwkk
kkyyyyyyyyyyyyyk
kyyyyyyyyyyyyyyk
kyyyyyyyyyyyyyyk
kyyyyyyyyyyyyyyk
kyyyyyyyyyyyyyyk
.kkkkkkkkkkkkkk.
................
""",
)
icon(
    "computer",
    """
..kkkkkkkkkkkk..
.kwwwwwwwwwwwyk.
.kwkkkkkkkkkkyk.
.kwkmssssssskyk.
.kwksmssmssskyk.
.kwksssssssskyk.
.kwksmssssmskyk.
.kwkssmmmmsskyk.
.kwksssssssskyk.
.kwkkkkkkkkkkyk.
.kwwwwwwwgggwyk.
.kyyyyyyyyyyyyk.
..kkkkkkkkkkkk..
.kggggggggggggk.
kkkkkkkkkkkkkkkk
................
""",
)
icon(
    "chart",
    """
................
.............kkk
............kmwk
............kmmk
............kmmk
.....kkk....kmmk
....kbwk....kmmk
....kbbk.kkkkmmk
....kbbkkywkkmmk
.kkkkbbkkyykkmmk
kpwkkbbkkyykkmmk
kppkkbbkkyykkmmk
kppkkbbkkyykkmmk
kkkkkkkkkkkkkkkk
................
""",
)
