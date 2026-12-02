#!/usr/bin/env python3
"""Builds the themed section cards (About, Featured, Tech Stack, Projects, Connect). Edit CONTENT below, then re-run."""
import html, os, textwrap

# ======================= EDIT YOUR CONTENT HERE =======================
ABOUT = [
    "Computer Science student at FAST University (NUCES), Faisalabad",
    "ASPIRING DEVOPS ENGINNER",
    "Skilled in C++, PYTHON , GIT/GITHUB, with a strong grip on Object-Oriented Programming and Data Structures",
    "Passionate about problem-solving and debugging",
    "Built console and GUI games in C++, and a Super Mario game in NASM 16-bit Assembly",
    "Built a website for my first client, the Al Abbas Pharmacy, to help grow his business",
]
FEATURED = {
    "title": "GUI-Based Monopoly Game",
    "desc": "A Monopoly game built in C++ with the SFML graphics library, designed with an attractive interface and an enhanced UI/UX.",
    "bullets": ["Turns a classic board game into a polished desktop GUI application",
                "Built to practise C++ programming together with graphics and interface design"],
    "stack": ["C++", "SFML"],
}
STACK = [
    ("PROGRAMMING LANGUAGES", [("C++","#00599c"),("Python","#3776ab"),("JavaScript","#f0db4f"),("HTML","#e34c26"),("CSS","#a97bc4"),("Assembly (NASM)","#6e4c13")]),
    ("WEB DEVELOPMENT", [("HTML5","#e34c26"),("CSS3","#a97bc4"),("JavaScript","#f0db4f")]),
    ("GAMES & GUI", [("SFML","#8cc445"),("Console Games","#3de0e0"),("GUI Games","#ec4899")]),
    ("TOOLS & PLATFORMS", [("Git","#f05033"),("GitHub","#f2f2fa"),("Vercel","#f2f2fa")]),
]
ACHIEVEMENTS = [
    ("Super Mario Game", "Built with group mates in NASM 16-bit Assembly Language"),
    ("Console-Based Chess Game", "C++ final project of OOP, 2nd semester"),
    ("GUI-Based Monopoly Game", "C++ with the SFML GUI library"),
    ("Al Abbas Pharmacy Website", "First client project: HTML, CSS and JavaScript"),
    ("Stone Age Gym Website", "Aesthetic gym website: HTML5, CSS and JavaScript"),
    ("Console-Based Quiz Game", "C++ project from 1st semester"),
]
CONNECT = [("linkedin", "LINKEDIN", "muhammad-ibtisam-sawal", "#0a66c2"), ("github", "GITHUB", "@ibtisam-sawal", "#f2f2fa")]
# =====================================================================

esc = lambda s: html.escape(str(s), quote=False)
ACC = ["#2c4a7c", "#7c8492", "#2c4a7c", "#7c8492"]
W = 800
DEFS = ('<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2c4a7c"/><stop offset=".5" stop-color="#1e2430"/><stop offset="1" stop-color="#2c4a7c"/></linearGradient>'
        '<linearGradient id="s" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        "<style>text{font-family:'Segoe UI',system-ui,sans-serif;fill:#ecebe6}.m{font-family:ui-monospace,Menlo,Consolas,monospace}.lbl{font-size:9px;letter-spacing:2px;fill:#7c8492}.mut{fill:#7c8492}.txt{fill:#c8cbd2}</style></defs>")

def svg(w, h, body, label):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">{DEFS}{body}</svg>'
def panel(x, y, w, h, shine=False):
    shine = False  # keep the look calm and professional
    s = f'<rect x="{x+1}" y="{y+1}" width="{w-2}" height="{h-2}" rx="14" fill="#0c0e13" stroke="url(#g)" stroke-width="2"/>'
    if shine:
        cid = f"c{x}_{y}"
        s += (f'<clipPath id="{cid}"><rect x="{x+1}" y="{y+1}" width="{w-2}" height="{h-2}" rx="14"/></clipPath><g clip-path="url(#{cid})"><rect x="-200" y="{y}" width="120" height="{h}" fill="url(#s)" transform="skewX(-20)">'
              f'<animate attributeName="x" values="-200;1000;1000" keyTimes="0;.45;1" dur="9s" repeatCount="indefinite"/></rect></g>')
    return s
def write(name, content):
    os.makedirs("assets", exist_ok=True)
    open(f"assets/{name}", "w", encoding="utf-8").write(content)

def chips(items, x0, y, maxw, color_of=None):
    s, x = "", x0
    for it in items:
        label, color = (it if isinstance(it, tuple) else (it, "#7c8492"))
        w = int(34 + 6.7 * len(label))
        if x + w > x0 + maxw: x, y = x0, y + 34
        s += (f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="13" fill="#11141b" stroke="#1e2430"/><circle cx="{x+14}" cy="{y+13}" r="4" fill="#7c8492"/>'
              f'<text x="{x+25}" y="{y+17}" font-size="11" class="m txt">{esc(label)}</text>')
        x += w + 8
    return s, y + 26

# ---------- About ----------
y, body = 64, ""
for i, item in enumerate(ABOUT):
    for j, line in enumerate(textwrap.wrap(item, 96)):
        if j == 0: body += f'<circle cx="34" cy="{y-4}" r="3.5" fill="{ACC[i % 4]}"/>'
        body += f'<text x="48" y="{y}" font-size="13" class="txt">{esc(line)}</text>'; y += 19
    y += 9
h = y + 6
write("about.svg", svg(W, h, panel(0, 0, W, h, True) + '<text x="28" y="34" class="m lbl">ABOUT ME</text>' + body, "About me"))

# ---------- Featured ----------
b = '<text x="28" y="34" class="m lbl">FEATURED PROJECT</text>'
b += f'<text x="28" y="66" font-size="19" font-weight="800" style="fill:#ecebe6">{esc(FEATURED["title"])}</text>'
y = 92
for line in textwrap.wrap(FEATURED["desc"], 100):
    b += f'<text x="28" y="{y}" font-size="13" class="txt">{esc(line)}</text>'; y += 19
y += 8
for i, t in enumerate(FEATURED["bullets"]):
    b += f'<circle cx="34" cy="{y-4}" r="3.5" fill="{ACC[(i+1) % 4]}"/><text x="48" y="{y}" font-size="13" class="txt">{esc(t)}</text>'; y += 24
y += 4
b += f'<text x="28" y="{y+4}" class="m lbl">STACK</text>'
cs, ye = chips(FEATURED["stack"], 28, y + 14, 744)
b += cs; h = ye + 22
write("featured.svg", svg(W, h, panel(0, 0, W, h, True) + b, "Featured project"))

# ---------- Tech stack ----------
b, y = "", 0
for ci, (cat, items) in enumerate(STACK):
    cs, ye = chips(items, 28, y + 44, 744)
    ph = ye - y + 20
    b += panel(0, y, W, ph, ci == 0) + f'<text x="28" y="{y+28}" class="m lbl">{esc(cat)}</text>' + cs
    y += ph + 12
write("tech-stack.svg", svg(W, y - 12, b, "Tech stack"))

# ---------- Achievements ----------
b = '<text x="4" y="14" class="m lbl">PROJECTS &amp; EXPERIENCE</text><rect x="4" y="24" width="120" height="2" rx="1" fill="url(#g)"/>'
y0 = 42; rowh = 0
for i, (t, d) in enumerate(ACHIEVEMENTS):
    x, yy = (i % 2) * 406, y0 + (i // 2) * 114
    b += panel(x, yy, 394, 102) + f'<text x="{x+18}" y="{yy+26}" class="m lbl">{i+1:02d}</text><text x="{x+18}" y="{yy+50}" font-size="14" font-weight="700">{esc(t)}</text>'
    for j, line in enumerate(textwrap.wrap(d, 52)[:2]):
        b += f'<text x="{x+18}" y="{yy+72+j*15}" font-size="11.5" class="mut">{esc(line)}</text>'
    b += f'<circle cx="{x+368}" cy="{yy+26}" r="3" fill="#2c4a7c"/>'
H = y0 + 114 * ((len(ACHIEVEMENTS) + 1) // 2) - 12
write("achievements.svg", svg(W, H, b, "Projects and experience"))

# ---------- Connect buttons ----------
for key, name, handle, color in CONNECT:
    b = (panel(0, 0, 260, 56, True) + f'<circle cx="28" cy="28" r="6" fill="#7c8492"/><text x="46" y="24" class="m lbl">{name}</text>'
         f'<text x="46" y="42" font-size="13" font-weight="600">{esc(handle)}</text><text x="236" y="34" font-size="15" text-anchor="end" style="fill:#7c8492">↗</text>')
    write(f"connect-{key}.svg", svg(260, 56, b, name))
print("sections generated")
