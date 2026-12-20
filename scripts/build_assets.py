#!/usr/bin/env python3
"""Rebuild every design asset (assets/dark, assets/light, assets/people) and README.md.

    pip install -r scripts/requirements.txt
    python scripts/build_assets.py

Live graphs (stats / streak / languages / activity / snake) are produced separately by
scripts/update_stats.py + the GitHub Action, and live in assets/live/.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from theme import THEMES, esc, svg  # noqa: E402
import gen_core as core  # noqa: E402
import gen_hero as hero  # noqa: E402
import gen_sections as sec  # noqa: E402

PORTFOLIO = "https://devengoyal.netlify.app/"

PEOPLE = [
    ("Rishabh Verma", "RV", "24rishabh"),
    ("Divya Verma", "DV", "divyaverma16"),
    ("Sushant Kumar", "SK", "sushantkumar6"),
    ("Utkrisht Utpal", "UU", "utkrisht-utpal"),
    ("Aditya Singh", "AS", None),
    ("Gurleen Kaur Bedi", "GB", "gurleen-kaur-bedi-296305314"),
    ("Ridhi Bansal", "RB", "ridhi-bansal-7b35b1315"),
    ("Aryan Yadav", "AY", "aryanyadav05"),
    ("Bani Kaur", "BK", "bani-kaur-3b7283217"),
    ("V. Naveen", "VN", "v-naveen-5b5700320"),
    ("Akash Singh", "AS", "akash-singh-aab019381"),
    ("Dr. Vijay Mohan Shrimal", "VS", "dr-vijay-mohan-shrimal-512a0554"),
    ("Ujjwal Upadhyay", "UU", "ujjwal-upadhyay-7b2286320"),
    ("Rashika Poonia", "RP", "rashika-poonia-197485359"),
    ("Naina Kumari", "NK", "naina-kumari-888ba8215"),
    ("Sricharan Samala", "SS", "sricharan-samala"),
    ("Deepti Sharma", "DS", "deepti-sharma-68435771"),
    ("Dr. Deepika", "DD", "dr-deepika-a5653922a"),
]


def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


# --------------------------------------------------------------------------- extra cards
def people_card(t):
    """Orbiting network of collaborators."""
    import math

    c = THEMES[t]
    W, H = 1000, 190
    cx, cy = 790, 95
    pal = [c["a1"], c["a2"], c["a3"], c["warm"], c["rose"]]
    orbit = []
    for ring, (r, n, dur, rev) in enumerate([(52, 6, 22, False), (80, 12, 38, True)]):
        dots = []
        for k in range(n):
            ang = 2 * math.pi * k / n
            x, y = r * math.cos(ang), r * math.sin(ang)
            col = pal[(k + ring) % len(pal)]
            dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{5 if ring == 0 else 4.2}" fill="{col}"><animate attributeName="opacity" values="1;.35;1" dur="{2 + (k % 3)}s" begin="-{k * .3}s" repeatCount="indefinite"/></circle>')
        a, b = (360, 0) if rev else (0, 360)
        orbit.append(
            f'<g transform="translate({cx},{cy})"><circle r="{r}" stroke="{c["border"]}" stroke-dasharray="2 6"/>'
            f'<g><animateTransform attributeName="transform" type="rotate" from="{a}" to="{b}" dur="{dur}s" repeatCount="indefinite"/>{"".join(dots)}</g></g>'
        )
    body = f"""
<defs><linearGradient id="pg" x1="0" x2="1"><stop offset="0" stop-color="{c['a1']}"/><stop offset="1" stop-color="{c['a2']}"/></linearGradient></defs>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="22" fill="{c['card']}" stroke="{c['border']}" stroke-width="1.5"/>
<text class="m" x="44" y="58" font-size="11" letter-spacing="3" fill="{c['a1']}">THE NETWORK BEHIND THE WORK</text>
<text class="s" x="42" y="104" font-size="38" font-weight="800" fill="url(#pg)" letter-spacing="-.6">18 collaborators</text>
<text class="s" x="44" y="136" font-size="15" fill="{c['muted']}">Teammates, co-builders and mentors I have had the privilege to work with.</text>
<text class="m" x="44" y="160" font-size="12" fill="{c['muted']}">Click an avatar below to open their LinkedIn.</text>
{''.join(orbit)}
<g transform="translate({cx},{cy})"><circle r="26" fill="{c['card2']}" stroke="url(#pg)" stroke-width="2"/>
<text class="s" y="6" text-anchor="middle" font-size="17" font-weight="800" fill="{c['text']}">DG</text>
<circle r="26" stroke="{c['a1']}" stroke-opacity=".5"><animate attributeName="r" values="26;40;26" dur="3.6s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".6;0;.6" dur="3.6s" repeatCount="indefinite"/></circle></g>"""
    return svg(W, H, body)


def snake_placeholder(t):
    c = THEMES[t]
    W, H = 1000, 164
    cells = []
    import random

    rnd = random.Random(3)
    for r in range(7):
        for k in range(52):
            lvl = rnd.choice([0, 0, 1, 1, 2, 3])
            col = [c["grid"], c["a3"], c["a1"], c["a2"]][lvl]
            op = .25 if lvl == 0 else .35 + lvl * .18
            cells.append(f'<rect x="{34 + k * 17.6:.1f}" y="{22 + r * 17:.0f}" width="13" height="13" rx="3" fill="{col}" fill-opacity="{op}"/>')
    body = f"""
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="20" fill="{c['card']}" stroke="{c['border']}" stroke-width="1.5"/>
{''.join(cells)}
<rect x="34" y="22" width="13" height="13" rx="3" fill="{c['text']}"><animate attributeName="x" values="34;930;34" dur="14s" repeatCount="indefinite"/></rect>
<text class="m" x="500" y="154" text-anchor="middle" font-size="10.5" fill="{c['muted']}">placeholder · the contribution snake replaces this after the first “Update profile” run</text>"""
    return svg(W, H, body)


# --------------------------------------------------------------------------- README
def pic(name, alt, width="100%", live=False, href=None, height=None, base=None):
    base = base or ("assets/live" if live else "assets")
    size = f'height="{height}"' if height else f'width="{width}"'
    html = (
        f'<picture>\n'
        f'  <source media="(prefers-color-scheme: dark)" srcset="{base}/dark/{name}.svg">\n'
        f'  <source media="(prefers-color-scheme: light)" srcset="{base}/light/{name}.svg">\n'
        f'  <img alt="{esc(alt)}" src="{base}/dark/{name}.svg" {size}>\n'
        f'</picture>'
    )
    return f'<a href="{href}">{html}</a>' if href else html


def pill_html(key, label, url):
    return pic(f"pill-{key}", label, href=url, height=38, base="assets/pills")


def people_table():
    rows = []
    per_row = 6
    for r in range(0, len(PEOPLE), per_row):
        tds = []
        for k, (name, ini, li) in enumerate(PEOPLE[r:r + per_row], start=r):
            img = f'<img src="assets/people/{k + 1:02d}.svg" width="84" alt="{esc(name)}">'
            if li:
                img = f'<a href="https://www.linkedin.com/in/{li}/">{img}</a>'
            tds.append(f'<td align="center" width="138">{img}<br><sub><b>{esc(name)}</b></sub></td>')
        rows.append("<tr>" + "".join(tds) + "</tr>")
    return '<table align="center">\n' + "\n".join(rows) + "\n</table>"


def readme():
    H = lambda n, alt: pic(f"h-{n}", alt)  # noqa: E731
    pills1 = " ".join(pill_html(k, l, u) for k, l, u, _ in core.LINKS)
    pills_books = " ".join(pill_html(k, l, u) for k, l, u, _ in core.EXTRA_PILLS[:2])
    pills_explore = " ".join(pill_html(k, l, u) for k, l, u, _ in core.EXTRA_PILLS[2:])
    return f"""<div align="center">

{pic('banner', 'Deven Goyal — Full Stack Developer · AI Enthusiast · Innovator', href=PORTFOLIO)}

<br>

{pills1}

<br><br>

{pic('counters', '43 patents · 38 hackathons · 70+ certificates · 6 papers · 2 books')}

<br><br>

{pic('hero', 'Animated ASCII portrait of Deven Goyal that dissolves into a game of chess', width='560')}

</div>

<br>

{H('about', 'About')}

{pic('whoami', 'whoami — Deven Goyal, B.Tech CSE at Chandigarh University')}

<br>

{H('projects', 'Innovation Archive')}

{pic('projects', 'Bharat Intelligence · ArcLight AI · MailIQ · Neuro-Scan Alpha', href=PORTFOLIO + '#innovation-archive')}

<br>

{H('workflow', 'How I work')}

{pic('workflow', 'Idea, Research, Build, Protect, Compete')}

<br>

{H('people', 'People I work with')}

{pic('people', '18 collaborators')}

<div align="center">

{people_table()}

</div>

<br>

{H('vault', 'Achievement Vault')}

{pic('vault', 'Hackathon wins and rankings', href=PORTFOLIO + 'hackathons')}

<div align="center">

{pills_explore}

</div>

<br>

{H('research', 'Research and books')}

{pic('research', '43 patent applications and 6 research papers', href='https://orcid.org/0009-0004-0480-1048')}

<br>

{pic('books', 'The Sleep Code and Open When')}

<div align="center">

{pills_books}

</div>

<br>

{H('stack', 'Tech stack and certifications')}

{pic('stack', 'Technology stack')}

<br>

{pic('certs', 'AZ-900, NVIDIA LLM RAD, AWS Academy Cloud Foundations, AWS Academy Cloud Developing', href='https://www.credly.com/users/deven-goyal_deven-goyal_')}

<br>

{H('activity', 'GitHub activity')}

{pic('streak', 'Contribution streak', live=True)}

<br>

{pic('stats', 'GitHub stats', live=True)}

<br>

{pic('activity', 'Contribution activity graph', live=True)}

<br>

{pic('langs', 'Most used languages', live=True)}

<br>

{pic('snake', 'Contribution snake', live=True)}

<br>

{H('connect', 'Initiate transmission')}

<div align="center">

{pills1}

<br><br>

{pic('footer', 'Thank you for visiting')}

</div>
"""


SETUP = """# Setup

Everything in this repo is plain SVG + Markdown + one GitHub Action. No external image services.

## 1 · Publish it
1. Create a **public** repository named exactly `Devengoyal885` (your username).
2. Upload **all** files from this folder, including the hidden `.github` folder.
   Easiest: `git init && git add -A && git commit -m "profile" && git branch -M main && git remote add origin https://github.com/Devengoyal885/Devengoyal885.git && git push -u origin main`

## 2 · Switch on the workflow (once)
1. **Settings → Actions → General → Workflow permissions → Read and write permissions** → Save.
2. **Actions** tab → **Update profile** → **Run workflow**.
3. After ~1 minute it commits fresh graphs to `assets/live/` (streak, stats, activity, languages and the contribution snake).
   It then re-runs automatically every 6 hours.

## 3 · Customise
* Text, links, people → `scripts/build_assets.py`, `scripts/gen_*.py`
* Colours → `scripts/theme.py`
* Portrait → replace `scripts/source/portrait-source.png` (any head-and-shoulders photo on a plain dark or light background works)
* Rebuild: `pip install -r scripts/requirements.txt && python scripts/build_assets.py`

Light / dark: every image has a `dark` and `light` variant and the README uses `<picture>`, so GitHub shows the one matching the viewer's theme.
"""

WORKFLOW = """name: Update profile

on:
  schedule:
    - cron: "17 */6 * * *"      # every 6 hours
  workflow_dispatch:             # run it manually from the Actions tab
  push:
    branches: [main]
    paths:
      - "scripts/update_stats.py"
      - "scripts/theme.py"
      - ".github/workflows/update-profile.yml"

permissions:
  contents: write

concurrency:
  group: update-profile
  cancel-in-progress: true

jobs:
  update:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Generate stats, streak, languages and activity graph
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          PROFILE_USER: ${{ github.repository_owner }}
        run: python scripts/update_stats.py

      - name: Generate contribution snake
        uses: Platane/snk/svg-only@v3
        continue-on-error: true
        with:
          github_user_name: ${{ github.repository_owner }}
          outputs: |
            dist/snake-light.svg
            dist/snake-dark.svg?palette=github-dark

      - name: Place snake files
        run: |
          mkdir -p assets/live/light assets/live/dark
          [ -f dist/snake-light.svg ] && cp dist/snake-light.svg assets/live/light/snake.svg || echo "no light snake"
          [ -f dist/snake-dark.svg ]  && cp dist/snake-dark.svg  assets/live/dark/snake.svg  || echo "no dark snake"

      - name: Commit changes
        run: |
          git config user.name  "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add assets/live
          if git diff --cached --quiet; then
            echo "Nothing changed."
          else
            git commit -m "chore: refresh profile graphs"
            git pull --rebase origin "${GITHUB_REF_NAME}"
            git push
          fi
"""


def main():
    # themed design assets
    headers = [
        ("about", "01 — ABOUT", "About me", "whoami.sh"),
        ("projects", "02 — PROJECTS", "Innovation Archive", "REPOSITORY V4.0.2"),
        ("workflow", "03 — WORKFLOW", "How I work", "IDEA → IMPACT"),
        ("people", "04 — COLLABORATORS", "People I work with", "18 PEOPLE"),
        ("vault", "05 — ACHIEVEMENTS", "Achievement Vault", "38 HACKATHONS · 70+ CERTIFICATES"),
        ("research", "06 — RESEARCH", "Research & books", "ORCID 0009-0004-0480-1048"),
        ("stack", "07 — SYSTEM", "Tech stack & certifications", "SKILL_TRACKS"),
        ("activity", "08 — ACTIVITY", "GitHub activity", "AUTO-UPDATED BY ACTIONS"),
        ("connect", "09 — CONTACT", "Initiate transmission", "CONNECTION_ESTABLISHED"),
    ]
    for t in ("dark", "light"):
        out = f"assets/{t}"
        write(f"{out}/banner.svg", core.banner(t))
        write(f"{out}/counters.svg", core.counters(t))
        write(f"{out}/whoami.svg", core.terminal(t))
        write(f"{out}/footer.svg", core.footer(t))
        write(f"{out}/hero.svg", hero.hero(t))
        write(f"{out}/projects.svg", sec.projects(t))
        write(f"{out}/workflow.svg", sec.workflow(t))
        write(f"{out}/vault.svg", sec.vault(t))
        write(f"{out}/research.svg", sec.research(t))
        write(f"{out}/books.svg", sec.books(t))
        write(f"{out}/stack.svg", sec.stack(t))
        write(f"{out}/certs.svg", sec.certs(t))
        write(f"{out}/people.svg", people_card(t))
        for key, idx, title, right in headers:
            write(f"{out}/h-{key}.svg", core.header(t, idx, title, right))
        # placeholder snake (overwritten by the workflow)
        p = f"assets/live/{t}/snake.svg"
        if not os.path.exists(os.path.join(ROOT, p)):
            write(p, snake_placeholder(t))
    # pills (theme x link)
    for t in ("dark", "light"):
        for key, label, _, col in core.LINKS + core.EXTRA_PILLS:
            s, w, h = core.pill(t, label, col if col != "text" else "a1")
            write(f"assets/pills/{t}/pill-{key}.svg", s)
    # people avatars
    for i, (name, ini, li) in enumerate(PEOPLE):
        write(f"assets/people/{i + 1:02d}.svg", core.avatar(i, ini, bool(li)))

    write("README.md", readme())
    write("SETUP.md", SETUP)
    write(".github/workflows/update-profile.yml", WORKFLOW)
    write("scripts/requirements.txt", "pillow\nnumpy\npython-chess\n")
    print("built")


if __name__ == "__main__":
    main()
