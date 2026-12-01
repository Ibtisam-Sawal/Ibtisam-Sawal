#!/usr/bin/env python3
"""Builds assets/banner.svg, a clean black / grey / off-white / navy banner, from live GitHub data.

Auto-updating: name, bio, location, join year, repos, stars, followers and contributions
are read from your GitHub profile every run. The photo comes from assets/profile.jpg
(replace that file to change the picture). Nothing here needs manual editing.
"""
import base64, html, json, os, textwrap, urllib.request

USER = os.environ.get("GH_USER", "Ibtisam-Sawal")
TOKEN = os.environ.get("GITHUB_TOKEN")
OUT = os.environ.get("BANNER_OUT", "assets/banner.svg")
PHOTO = os.environ.get("PHOTO_PATH", "assets/profile.jpg")
GRAYSCALE = os.environ.get("BANNER_GRAYSCALE", "1") == "1"   # set to 0 in the workflow for a colour photo

# palette: black, grey, off-white, navy only
BLACK, PANEL, LINE = "#07080b", "#0c0e13", "#1e2430"
NAVY, NAVY_LIGHT = "#0f1d38", "#2c4a7c"
GREY, GREY_LIGHT, OFFWHITE = "#7c8492", "#a9b0bc", "#ecebe6"

esc = lambda s: html.escape("" if s is None else str(s), quote=True)


def req(url, data=None):
    r = urllib.request.Request(url, data=data, headers={"User-Agent": "banner-gen", "Accept": "application/vnd.github+json"})
    if TOKEN:
        r.add_header("Authorization", f"Bearer {TOKEN}")
    return urllib.request.urlopen(r, timeout=30)


def api(path):
    with req("https://api.github.com" + path) as r:
        return json.load(r)


def graphql(q):
    with req("https://api.github.com/graphql", json.dumps({"query": q}).encode()) as r:
        return json.load(r)["data"]["user"]


# ------------------------------------------------------------------ fetch
user = api(f"/users/{USER}")
repos, page = [], 1
while True:
    b = api(f"/users/{USER}/repos?per_page=100&type=owner&sort=pushed&page={page}")
    repos += b
    if len(b) < 100:
        break
    page += 1
stars = sum(r["stargazers_count"] for r in repos if not r["fork"])

photo = ""
try:
    if os.path.exists(PHOTO):
        with open(PHOTO, "rb") as f:
            photo = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()
    else:  # fall back to the GitHub avatar
        url = user["avatar_url"] + ("&" if "?" in user["avatar_url"] else "?") + "s=300"
        with req(url) as r:
            photo = f"data:{r.headers.get_content_type()};base64," + base64.b64encode(r.read()).decode()
except Exception as e:
    print("photo failed:", e)

total_contrib = None
try:
    u = graphql('{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions}}}}' % USER)
    total_contrib = u["contributionsCollection"]["contributionCalendar"]["totalContributions"]
except Exception as e:
    print("graphql failed:", e)

# ------------------------------------------------------------------ content
display = (user.get("name") or USER).strip()
bio = " ".join((user.get("bio") or "").split()) or "Welcome to my GitHub portfolio"
location = (user.get("location") or "").strip()
joined = (user.get("created_at") or "")[:4]
stats = [(user.get("public_repos", 0), "REPOSITORIES"), (stars, "STARS"),
         (user.get("followers", 0), "FOLLOWERS"), (total_contrib if total_contrib is not None else "-", "CONTRIBUTIONS")]

# ------------------------------------------------------------------ svg
W, H = 1600, 440
SANS = "'Segoe UI',Inter,Roboto,Helvetica,Arial,sans-serif"
MONO = "'Fira Code','SF Mono',Consolas,'Courier New',monospace"
o = []
a = o.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(display)} GitHub banner">')
a(f'''<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{NAVY}"/><stop offset="0.55" stop-color="{BLACK}"/><stop offset="1" stop-color="{BLACK}"/></linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{NAVY_LIGHT}"/><stop offset="1" stop-color="{LINE}"/></linearGradient>
<filter id="mono"><feColorMatrix type="saturate" values="0"/></filter>
<clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath>
<clipPath id="av"><circle cx="230" cy="210" r="116"/></clipPath>
</defs>''')
a(f'<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#bg)"/>')
a(f'<rect y="{H - 4}" width="{W}" height="4" fill="url(#edge)"/></g>')
a(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="28" fill="none" stroke="{LINE}"/>')

# photo
a(f'<circle cx="230" cy="210" r="132" fill="none" stroke="{NAVY_LIGHT}" stroke-width="2"/>')
a(f'<circle cx="230" cy="210" r="124" fill="none" stroke="{OFFWHITE}" stroke-opacity="0.85" stroke-width="2"/>')
a(f'<circle cx="230" cy="210" r="116" fill="{PANEL}"/>')
if photo:
    flt = ' filter="url(#mono)"' if GRAYSCALE else ""
    a(f'<image href="{photo}" x="114" y="94" width="232" height="232" preserveAspectRatio="xMidYMid slice" clip-path="url(#av)"{flt}/>')
else:
    a(f'<text x="230" y="236" text-anchor="middle" font-family="{SANS}" font-size="84" font-weight="700" fill="{GREY_LIGHT}">{esc(display[:1].upper())}</text>')

# text
tx = 420
a(f'<text x="{tx}" y="104" font-family="{MONO}" font-size="16" letter-spacing="5" fill="{GREY}">GITHUB PORTFOLIO</text>')
nsize = 62 if len(display) <= 24 else 50 if len(display) <= 32 else 40
a(f'<text x="{tx}" y="172" font-family="{SANS}" font-size="{nsize}" font-weight="700" fill="{OFFWHITE}">{esc(display)}</text>')
for i, line in enumerate(textwrap.wrap(bio, 76)[:2]):
    a(f'<text x="{tx}" y="{216 + i * 32}" font-family="{SANS}" font-size="22" fill="{GREY_LIGHT}">{esc(line)}</text>')
cx = tx
for t in [location, f"On GitHub since {joined}" if joined else ""]:
    if not t:
        continue
    w = int(len(t) * 9.6 + 36)
    a(f'<rect x="{cx}" y="288" width="{w}" height="34" rx="17" fill="none" stroke="#2a3140"/>')
    a(f'<text x="{cx + 18}" y="310" font-family="{SANS}" font-size="15" fill="{GREY_LIGHT}">{esc(t)}</text>')
    cx += w + 12

# divider and stats
a(f'<line x1="{tx}" y1="346" x2="{W - 60}" y2="346" stroke="{LINE}"/>')
step = (W - 60 - tx) / len(stats)
for i, (val, label) in enumerate(stats):
    x = tx + i * step
    a(f'<text x="{x:.0f}" y="394" font-family="{SANS}" font-size="36" font-weight="700" fill="{OFFWHITE}">{esc(val)}</text>')
    a(f'<text x="{x:.0f}" y="418" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{GREY}">{label}</text>')
a('</svg>')

os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(o))
print(f"banner written: {OUT} | {display} | repos={user.get('public_repos')} stars={stars} followers={user.get('followers')} contrib={total_contrib}")
