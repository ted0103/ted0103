"""Render the README badges with Python 3.10+. No network or extra packages.

Run python scripts/render_tags.py /path/to/devicon/icons with the icons directory
from https://github.com/devicons/devicon/tree/v2.17.0 (MIT, see assets/tags).
The profile embeds the results so GitHub can render each badge independently.
"""

import sys
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "assets" / "tags"
INK = "#211c39"
COLORS = {
    "mango": ("#ffe794", "#ffca61", "#d88846"),
    "berry": ("#ffc6d9", "#ff9ebe", "#ca638a"),
    "sky": ("#bceaff", "#96d1ff", "#638fdd"),
    "lilac": ("#dfceff", "#c2adff", "#9473df"),
    "leaf": ("#aff7ce", "#85e6bb", "#42ac95"),
    "peach": ("#ffdab3", "#ffad87", "#da7060"),
    "aqua": ("#aff5f7", "#7be0e9", "#43a4be"),
    "paper": ("#fffcf5", "#ece9fa", "#a8a1c6"),
}

# Each row is a family. The item offset controls the order of the wave.
SKILLS = [
    [
        ("java", "Java", "peach", 35),
        ("python", "Python", "sky", 49),
        ("typescript", "TypeScript", "lilac", 74),
        ("javascript", "JavaScript", "mango", 74),
        ("sql", "SQL", "leaf", 30),
        ("mysql", "MySQL", "aqua", 47),
    ],
    [
        ("react", "React", "aqua", 40),
        ("astro", "Astro", "berry", 37),
        ("nodejs", "Node.js", "leaf", 52),
        ("html5", "HTML", "peach", 41),
        ("css3", "CSS", "sky", 31),
    ],
    [
        ("github", "GitHub", "paper", 47),
        ("githubactions", "GitHub Actions", "sky", 104),
        ("vscode", "VS Code", "aqua", 62),
        ("git", "Git", "peach", 20),
    ],
    [
        ("figma", "Figma", "berry", 43),
        ("photoshop", "Photoshop", "sky", 77),
        ("premierepro", "Premiere Pro", "lilac", 91),
        ("finalcut", "Final Cut Pro", "mango", 90),
    ],
]

# Paths occupy a 20 by 20 grid. These marks are drawn for the profile.
MARKS = {
    "portfolio": "M2 5h16v12H2zM7 5V2h6v3M2 9h16M9 9v2h2V9",
    "mail": "M2 4h16v12H2zM2 5l8 6 8-6",
    "social": "M7 2h6q5 0 5 5v6q0 5-5 5H7q-5 0-5-5V7q0-5 5-5M13.6 10a3.6 3.6 0 1 1-7.2 0 3.6 3.6 0 1 1 7.2 0M14.8 5.2h.1",
    "demo": "M5 2.5l12 7.5-12 7.5z",
    "code": "M6 5l-5 5 5 5m8-10 5 5-5 5M12 3L8 17",
    "case": "M2 4q4-2 8 1 4-3 8-1v12q-4-2-8 1-4-3-8-1zM10 5v12",
    "cards": "M10 1l2 6 6 3-6 2-2 7-2-7-6-2 6-3z",
    "search": "M14 8A6 6 0 1 1 2 8a6 6 0 1 1 12 0M13 13l5 5",
    "save": "M3 2h11l4 4v12H3zM7 2v5h6V2M7 18v-7h7v7",
    "money": "M10 2l7 3v5q0 5-7 8-7-3-7-8V5zM7 10l2 2 4-5",
    "call": "M3 2l4 1 1 4-2 1q2 4 6 6l2-2 4 1v4q-2 2-6 0Q3 13 2 5zM12 2q5 1 6 6M12 6q1.5.5 2 2",
    "sql": "M2 5a8 3 0 0 0 16 0A8 3 0 0 0 2 5v10a8 3 0 0 0 16 0V5M2 10a8 3 0 0 0 16 0",
}

LINKS = [
    [
        ("portfolio", "Portfolio", "mango", 58),
        ("mail", "Email", "aqua", 38),
        ("social", "Instagram", "berry", 71),
    ],
    [
        ("demo", "Demo", "leaf", 40),
        ("code", "Code", "paper", 36),
        ("case", "Case study", "sky", 77),
        ("cards", "Draw", "lilac", 36),
    ],
    [
        ("search", "Find My Files", "sky", 93),
        ("save", "AI Project Checkpoint", "leaf", 149),
        ("money", "Review Money Movement", "mango", 180),
        ("call", "CallNeuron", "berry", 79),
    ],
]


def icon(key, source):
    if key in MARKS:
        return f'<path transform="translate(9 9)" d="{MARKS[key]}" fill="none" stroke="{INK}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
    if key == "finalcut":
        return (
            '<g transform="translate(9 9)"><rect y="5" width="20" height="14" rx="2" fill="#242338"/>'
            '<path stroke-width="4" stroke="#f8eef0" d="M0 4L20 2M0 8h20"/>'
            '<path stroke-width="4" stroke="#242338" stroke-dasharray="3 3" d="M0 4L20 2M0 8h20"/>'
            + "".join(
                f'<path fill="{color}" d="M{1 + i * 3} 10h3v8h-3z"/>'
                for i, color in enumerate(
                    ["#fa6582", "#ff9d32", "#efd94d", "#53d59a", "#4f8df5", "#c559db"]
                )
            )
            + "</g>"
        )
    file = source / key / f"{key}-original.svg"
    body = file.read_text().split(">", 1)[1].rsplit("</svg>", 1)[0]
    # A dark tile preserves contrast for the cyan atom mark.
    tile = (
        '<rect x="8" y="8" width="22" height="22" rx="6" fill="#20233e"/>'
        if key == "react"
        else ""
    )
    return tile + f'<g transform="translate(9 9) scale(.15625)">{body}</g>'


def render(item, row, col, linked, source):
    key, name, palette, label_width = item
    top, face, edge = COLORS[palette]
    w = label_width + (47 if linked else 49)
    delay = round(row * 1.24 + col * 0.19, 2)
    radius = 7 if linked else 11
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="42" viewBox="0 0 {w} 42" role="img">
<title>{escape(name)}</title>
<style>
@media (prefers-reduced-motion:no-preference) {{
 .key {{animation:lift 8s {delay}s ease-in-out infinite}}
 .light {{animation:shine 8s {delay}s ease-out infinite}}
 @keyframes lift {{0%,10%,100%{{transform:translateY(0)}} 4%{{transform:translateY(-2.5px)}}}}
 @keyframes shine {{0%{{transform:translateX(0)}} 12%,100%{{transform:translateX({w + 70}px)}}}}
}}
</style>
<defs>
 <linearGradient id="face" x2="0" y2="1"><stop stop-color="{top}"/><stop offset="1" stop-color="{face}"/></linearGradient>
 <clipPath id="rim"><rect x="2" y="4" width="{w - 4}" height="30" rx="{radius - 1}"/></clipPath>
</defs>
<g class="key">
 <rect x="1" y="7" width="{w - 2}" height="32" rx="{radius}" fill="{edge}" stroke="{INK}" stroke-width="2"/>
 <rect x="1" y="3" width="{w - 2}" height="32" rx="{radius}" fill="url(#face)" stroke="{INK}" stroke-width="2"/>
 <g clip-path="url(#rim)">
  <path d="M3 8Q4 5 9 5H{w - 9}Q{w - 4} 5 {w - 3} 8" fill="none" stroke="#fff" stroke-width="2" opacity=".65"/>
  <path class="light" fill="#fff" opacity=".48" d="M-34 1h12l-17 36h-12zm17 0h4l-17 36h-4z"/>
 </g>
 {icon(key, source)}
 <text x="35" y="24" fill="{INK}" font-family="Arial, Helvetica, sans-serif" font-weight="700" font-size="14">{escape(name)}</text>
</g>
</svg>
'''
    (OUT / f"{key}.svg").write_text(svg)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for groups, linked in [(SKILLS, False), (LINKS, True)]:
        for row, group in enumerate(groups):
            for col, item in enumerate(group):
                render(item, row, col, linked, Path(sys.argv[1]))
