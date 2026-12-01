#!/usr/bin/env python3
"""Builds assets/banner.svg (animated hero banner) from live GitHub data.

Everything on the banner comes from your GitHub profile, so it refreshes by itself:
photo, name, bio, location, join year, repos, stars, followers, contributions, streak,
top languages and your latest project. Nothing here needs manual editing.
"""
import base64, html, json, os, textwrap, urllib.request
from datetime import datetime, timezone

USER = os.environ.get("GH_USER", "Ibtisam-Sawal")
TOKEN = os.environ.get("GITHUB_TOKEN")
# Repos that should never count as "latest project" (this portfolio repo is pushed to by the bot).
SKIP_REPOS = {USER.lower(), os.environ.get("GITHUB_REPOSITORY", "").split("/")[-1].lower(), "my-github-portfolio"}
OUT = os.environ.get("BANNER_OUT", "assets/banner.svg")

COLORS = {"TypeScript": "#3178c6", "JavaScript": "#f0db4f", "HTML": "#e34c26", "PHP": "#4f5b93", "CSS": "#a97bc4",
          "Python": "#3776ab", "Java": "#e76f00", "C++": "#00599c", "C": "#6e7681", "Jupyter Notebook": "#da5b0b",
          "Shell": "#89e051", "Assembly": "#6e4c13", "Dart": "#00b4ab", "Kotlin": "#a97bff", "C#": "#68217a"}
col = lambda n: COLORS.get(n, "#8a8aa6")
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
own = [r for r in repos if not r["fork"]]
stars = sum(r["stargazers_count"] for r in own)

langs = {}
for r in own:
    try:
        for k, v in api(f"/repos/{USER}/{r['name']}/languages").items():
            langs[k] = langs.get(k, 0) + v
    except Exception:
        pass
tot = sum(langs.values()) or 1
pcts = [(n, max(1, round(v * 100 / tot))) for n, v in sorted(langs.items(), key=lambda kv: -kv[1])[:6]]

avatar = ""
try:
    url = user["avatar_url"] + ("&" if "?" in user["avatar_url"] else "?") + "s=300"
    with req(url) as r:
        avatar = f"data:{r.headers.get_content_type()};base64," + base64.b64encode(r.read()).decode()
except Exception as e:
    print("avatar failed:", e)

counts, total_contrib = [], None
try:
    u = graphql('{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions '
                'weeks{contributionDays{contributionCount}}}}}}' % USER)
    cal = u["contributionsCollection"]["contributionCalendar"]
    total_contrib = cal["totalContributions"]
    counts = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
except Exception as e:
    print("graphql failed:", e)


def streaks(c):
    best = run = 0
    for x in c:
        run = run + 1 if x else 0
        best = max(best, run)
    cur, i = 0, len(c) - 1
    if i >= 0 and c[i] == 0:  # today may not have activity yet
        i -= 1
    while i >= 0 and c[i]:
        cur += 1
        i -= 1
    return cur, best


cur_streak, best_streak = streaks(counts)
latest = next((r for r in own if r["name"].lower() not in SKIP_REPOS), None)

# ------------------------------------------------------------------ content
display = (user.get("name") or USER).strip()
bio = " ".join((user.get("bio") or "").split()) or "Welcome to my GitHub portfolio"
location = (user.get("location") or "").strip()
joined = (user.get("created_at") or "")[:4]
today = datetime.now(timezone.utc).strftime("%d %b %Y")

rotating = []
if pcts:
    rotating.append(f"{pcts[0][0]} is my most used language ({pcts[0][1]}%)")
if latest:
    rotating.append("Latest project: " + latest["name"].strip("-_ ").replace("-", " ").replace("_", " ").title())
if total_contrib is not None:
    rotating.append(f"{total_contrib} contributions in the last year")
rotating.append(f"{user.get('public_repos', len(own))} public repositories and counting")

stats = [("REPOSITORIES", user.get("public_repos", len(own)), "#3de0e0"),
         ("STARS EARNED", stars, "#facc15"),
         ("FOLLOWERS", user.get("followers", 0), "#ec4899"),
         ("CONTRIBUTIONS", total_contrib if total_contrib is not None else "-", "#4ade80"),
         ("DAY STREAK", cur_streak, "#a78bfa")]

# ------------------------------------------------------------------ svg
W, H = 1600, 590
SANS = "'Segoe UI',Inter,Roboto,Helvetica,Arial,sans-serif"
MONO = "'Fira Code','SF Mono',Consolas,'Courier New',monospace"
o = []
a = o.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(display)} GitHub banner">')
a('''<defs>
<linearGradient id="gb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7c3aed"/><stop offset="0.5" stop-color="#3de0e0"/><stop offset="1" stop-color="#ec4899"/></linearGradient>
<linearGradient id="gt" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#9eeeee"/></linearGradient>
<radialGradient id="o1"><stop offset="0" stop-color="#7c3aed" stop-opacity="0.55"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>
<radialGradient id="o2"><stop offset="0" stop-color="#3de0e0" stop-opacity="0.38"/><stop offset="1" stop-color="#3de0e0" stop-opacity="0"/></radialGradient>
<radialGradient id="o3"><stop offset="0" stop-color="#ec4899" stop-opacity="0.38"/><stop offset="1" stop-color="#ec4899" stop-opacity="0"/></radialGradient>
<pattern id="dots" width="32" height="32" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.3" fill="#ffffff" fill-opacity="0.07"/></pattern>
<clipPath id="card"><rect width="1600" height="590" rx="30"/></clipPath>
<clipPath id="av"><circle cx="240" cy="196" r="104"/></clipPath>
</defs>''')
a(f'<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="#05050a"/>')
a(f'<rect width="{W}" height="{H}" fill="url(#dots)"/>')
# drifting glow orbs
a('<circle cx="260" cy="120" r="340" fill="url(#o1)"><animate attributeName="cx" values="260;420;260" dur="14s" repeatCount="indefinite"/><animate attributeName="cy" values="120;200;120" dur="14s" repeatCount="indefinite"/></circle>')
a('<circle cx="1300" cy="140" r="320" fill="url(#o2)"><animate attributeName="cx" values="1300;1160;1300" dur="17s" repeatCount="indefinite"/><animate attributeName="cy" values="140;80;140" dur="17s" repeatCount="indefinite"/></circle>')
a('<circle cx="1000" cy="560" r="300" fill="url(#o3)"><animate attributeName="cx" values="1000;1250;1000" dur="19s" repeatCount="indefinite"/></circle>')

# avatar with spinning ring
a('<circle cx="240" cy="196" r="128" fill="none" stroke="url(#gb)" stroke-width="3" opacity="0.9"/>')
a('<circle cx="240" cy="196" r="118" fill="none" stroke="#3de0e0" stroke-width="2" stroke-dasharray="4 14" stroke-linecap="round" opacity="0.8">'
  '<animateTransform attributeName="transform" type="rotate" from="0 240 196" to="360 240 196" dur="30s" repeatCount="indefinite"/></circle>')
a('<circle cx="240" cy="196" r="104" fill="#10101e"/>')
if avatar:
    a(f'<image href="{avatar}" x="136" y="92" width="208" height="208" preserveAspectRatio="xMidYMid slice" clip-path="url(#av)"/>')
else:
    a(f'<text x="240" y="222" text-anchor="middle" font-family="{SANS}" font-size="84" font-weight="700" fill="#3de0e0">{esc(display[:1].upper())}</text>')

# text block
tx = 410
a(f'<text x="{tx}" y="96" font-family="{MONO}" font-size="18" letter-spacing="4" fill="#3de0e0">GITHUB PORTFOLIO  /  @{esc(USER.upper())}</text>')
nsize = 64 if len(display) <= 24 else 52 if len(display) <= 32 else 42
a(f'<text x="{tx}" y="168" font-family="{SANS}" font-size="{nsize}" font-weight="800" fill="url(#gt)">{esc(display)}</text>')
a(f'<rect x="{tx}" y="184" width="150" height="5" rx="2.5" fill="url(#gb)"><animate attributeName="width" values="150;260;150" dur="5s" repeatCount="indefinite"/></rect>')
for i, line in enumerate(textwrap.wrap(bio, 78)[:2]):
    a(f'<text x="{tx}" y="{228 + i * 32}" font-family="{SANS}" font-size="22" fill="#b4b4cf">{esc(line)}</text>')

# chips
chips = []
if location:
    chips.append(location)
if joined:
    chips.append(f"On GitHub since {joined}")
chips.append(f"Following {user.get('following', 0)}")
cx = tx
for t in chips:
    w = int(len(t) * 10.2 + 40)
    a(f'<rect x="{cx}" y="290" width="{w}" height="36" rx="18" fill="#12121f" stroke="#2c2c47"/>')
    a(f'<circle cx="{cx + 20}" cy="308" r="4" fill="#3de0e0"/>')
    a(f'<text x="{cx + 34}" y="314" font-family="{SANS}" font-size="16" fill="#d8d8ec">{esc(t)}</text>')
    cx += w + 14

# rotating highlight line
N = len(rotating)
slot = 1 / N
for i, t in enumerate(rotating):
    t0, t1, t2, t3 = i * slot, i * slot + 0.03, (i + 1) * slot - 0.03, (i + 1) * slot
    pts = [(0.0, 0), (t0, 0), (t1, 1), (t2, 1), (t3, 0), (1.0, 0)]
    clean = []
    for p in pts:
        if clean and abs(clean[-1][0] - p[0]) < 1e-9:
            clean[-1] = p
        else:
            clean.append(p)
    kt = ";".join(f"{p[0]:.4f}" for p in clean)
    vals = ";".join(str(p[1]) for p in clean)
    a(f'<text x="{tx}" y="364" font-family="{MONO}" font-size="21" fill="#3de0e0" opacity="{1 if i == 0 else 0}">&gt; {esc(t)}'
      f'<animate attributeName="opacity" values="{vals}" keyTimes="{kt}" dur="{4 * N}s" repeatCount="indefinite"/></text>')

# stats cards
sx, gap = 60, 20
sw = (W - 2 * sx - gap * (len(stats) - 1)) / len(stats)
for i, (label, val, c) in enumerate(stats):
    x = sx + i * (sw + gap)
    a(f'<rect x="{x:.1f}" y="396" width="{sw:.1f}" height="92" rx="16" fill="#0c0c18" stroke="#26263f"/>')
    a(f'<rect x="{x + 18:.1f}" y="396" width="44" height="3" rx="1.5" fill="{c}"/>')
    a(f'<text x="{x + 22:.1f}" y="450" font-family="{SANS}" font-size="44" font-weight="800" fill="{c}">{esc(val)}</text>')
    a(f'<text x="{x + 22:.1f}" y="476" font-family="{MONO}" font-size="13" letter-spacing="2" fill="#8888a8">{label}</text>')

# language bar
a(f'<text x="60" y="520" font-family="{MONO}" font-size="13" letter-spacing="3" fill="#8888a8">TOP LANGUAGES</text>')
a('<clipPath id="bar"><rect x="60" y="530" width="1480" height="12" rx="6"/></clipPath><g clip-path="url(#bar)">')
bx = 60.0
total_pct = sum(p for _, p in pcts) or 1
for n, p in pcts:
    w = 1480 * p / total_pct
    a(f'<rect x="{bx:.1f}" y="530" width="{w + 1:.1f}" height="12" fill="{col(n)}"/>')
    bx += w
a('</g>')
lx = 60
for n, p in pcts:
    a(f'<circle cx="{lx + 6}" cy="565" r="6" fill="{col(n)}"/>')
    a(f'<text x="{lx + 20}" y="570" font-family="{SANS}" font-size="16" fill="#d8d8ec">{esc(n)} <tspan fill="#8888a8">{p}%</tspan></text>')
    lx += int((len(n) + 4) * 9.2 + 52)
a(f'<text x="1540" y="570" text-anchor="end" font-family="{MONO}" font-size="12" fill="#5d5d7c">auto-updated {today}</text>')
a('</g>')
a(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="30" fill="none" stroke="url(#gb)" stroke-width="2"/>')
a('</svg>')

os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(o))
print(f"banner written: {OUT} | {display} | repos={user.get('public_repos')} stars={stars} followers={user.get('followers')} "
      f"contrib={total_contrib} streak={cur_streak}/{best_streak} latest={latest and latest['name']} langs={pcts}")
