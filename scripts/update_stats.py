#!/usr/bin/env python3
"""Generate live profile graphs (animated SVG, dark + light) from GitHub data.

Used by .github/workflows/update-profile.yml. Standard library only (no pip installs).

  GH_TOKEN      GitHub token (the workflow passes secrets.GITHUB_TOKEN) -> GraphQL path (accurate)
  PROFILE_USER  GitHub login (defaults to Devengoyal885)

Without a token it falls back to scraping the public profile pages, so it also works locally.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from html import unescape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme import THEMES, esc, svg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "live")
UA = {"User-Agent": "profile-readme-stats/1.0"}

LANG_FALLBACK_COLORS = ["#22d3ee", "#a78bfa", "#34d399", "#fbbf24", "#fb7185", "#60a5fa", "#f472b6", "#94a3b8"]


# ----------------------------------------------------------------------------- data
def http(url, token=None, data=None):
    headers = dict(UA)
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if data is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(data).encode()
    req = urllib.request.Request(url, headers=headers, data=data)
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


GQL = """
query($login:String!){
  user(login:$login){
    name followers{totalCount}
    pullRequests{totalCount}
    issues{totalCount}
    repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100,orderBy:{field:PUSHED_AT,direction:DESC}){
      totalCount
      nodes{ stargazerCount languages(first:8,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}} }
    }
    contributionsCollection{
      totalCommitContributions
      contributionCalendar{ totalContributions weeks{contributionDays{date contributionCount}} }
    }
  }
}"""


def fetch_graphql(user, token):
    res = json.loads(http("https://api.github.com/graphql", token, {"query": GQL, "variables": {"login": user}}))
    if "errors" in res or not res.get("data", {}).get("user"):
        raise RuntimeError(res.get("errors") or "no user")
    u = res["data"]["user"]
    cc = u["contributionsCollection"]
    days = [(d["date"], d["contributionCount"]) for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    langs, stars = {}, 0
    for r in u["repositories"]["nodes"]:
        stars += r["stargazerCount"]
        for e in r["languages"]["edges"]:
            n = e["node"]
            langs.setdefault(n["name"], [0, n["color"]])[0] += e["size"]
    return dict(
        name=u.get("name") or user, followers=u["followers"]["totalCount"], repos=u["repositories"]["totalCount"],
        stars=stars, commits=cc["totalCommitContributions"], prs=u["pullRequests"]["totalCount"],
        issues=u["issues"]["totalCount"], total=cc["contributionCalendar"]["totalContributions"], days=days,
        langs=sorted(((k, v[0], v[1]) for k, v in langs.items()), key=lambda x: -x[1]),
    )


def fetch_scrape(user):
    """Best-effort, token-free fallback using public pages."""
    html = http(f"https://github.com/users/{user}/contributions")
    cells = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*?id="([^"]+)"', html)
    tips = {i: v for i, v in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html)}
    days = []
    for date, cid in cells:
        m = re.match(r"\s*(\d+)\s+contribution", tips.get(cid, ""))
        days.append((date, int(m.group(1)) if m else 0))
    days.sort()
    m = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", unescape(html))
    total = int(m.group(1).replace(",", "")) if m else sum(c for _, c in days)
    followers = repos = stars = 0
    langs = {}
    try:
        prof = http(f"https://github.com/{user}")
        m = re.search(r'text-bold color-fg-default">([\d.,k]+)</span>\s*followers', prof)
        followers = _num(m.group(1)) if m else 0
        m = re.search(r'Repositories\s*<span[^>]*>\s*([\d,]+)', prof)
        repos = _num(m.group(1)) if m else 0
        page = http(f"https://github.com/{user}?tab=repositories&type=source")
        for chunk in page.split('itemprop="owns"')[1:]:
            lm = re.search(r'itemprop="programmingLanguage">([^<]+)<', chunk)
            if lm:
                langs[lm.group(1)] = langs.get(lm.group(1), 0) + 1
            sm = re.search(r'/stargazers"[^>]*>(?:\s*<svg.*?</svg>)?\s*([\d,]+)', chunk, re.S)
            if sm:
                stars += _num(sm.group(1))
    except Exception as e:  # noqa: BLE001
        print("profile scrape partial:", e)
    ls = sorted(((k, v, LANG_FALLBACK_COLORS[i % len(LANG_FALLBACK_COLORS)]) for i, (k, v) in enumerate(langs.items())), key=lambda x: -x[1])
    return dict(name=user, followers=followers, repos=repos, stars=stars, commits=total, prs=0, issues=0, total=total, days=days, langs=ls)


def _num(s):
    s = s.replace(",", "").strip().lower()
    return int(float(s[:-1]) * 1000) if s.endswith("k") else int(s or 0)


def streaks(days):
    cur = best = run = 0
    for _, n in days:
        run = run + 1 if n > 0 else 0
        best = max(best, run)
    # current streak: walk back from the last day (today may still be empty)
    i = len(days) - 1
    if i >= 0 and days[i][1] == 0:
        i -= 1
    while i >= 0 and days[i][1] > 0:
        cur += 1
        i -= 1
    return cur, best


# ----------------------------------------------------------------------------- rendering helpers
def tile_defs(c, n, tw, h):
    s = ""
    for i in range(n):
        s += f'<clipPath id="t{i}"><rect width="{tw}" height="{h}" rx="16"/></clipPath>'
    s += (
        f'<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="{c["text"]}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{c["text"]}" stop-opacity=".08"/><stop offset="1" stop-color="{c["text"]}" stop-opacity="0"/></linearGradient>'
    )
    return s


def fmt(n):
    return f"{n:,}"


def count_up(x, y, val, col, size=44, anchor="middle", delay=0.3, steps=8):
    vals = sorted({round(val * k / steps) for k in range(steps + 1)})
    out = []
    dt_ = 0.11
    for k, s in enumerate(vals[:-1]):
        ts = delay + k * dt_
        out.append(
            f'<text class="s" x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="800" fill="{col}" opacity="0">{fmt(s)}'
            f'<set attributeName="opacity" to="1" begin="{ts:.2f}s" fill="freeze"/><set attributeName="opacity" to="0" begin="{ts + dt_:.2f}s" fill="freeze"/></text>'
        )
    tf = delay + (len(vals) - 1) * dt_
    out.append(
        f'<text class="s" x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="800" fill="{col}">{fmt(vals[-1])}'
        f'<set attributeName="opacity" to="0" begin="0s" fill="freeze"/><set attributeName="opacity" to="1" begin="{tf:.2f}s" fill="freeze"/></text>'
    )
    return "".join(out)


def fade(i, step=0.1):
    d = i * step
    D = d + 0.5
    return f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{d / D:.4f};1" dur="{D:.2f}s" begin="0s" fill="freeze"/>'


# ----------------------------------------------------------------------------- SVGs
def stats_svg(t, d):
    c = THEMES[t]
    items = [("Public repos", d["repos"], "a1"), ("Stars earned", d["stars"], "warm"), ("Contributions", d["total"], "a3"),
             ("Active days", sum(1 for _, n in d["days"] if n > 0), "a2"), ("Followers", d["followers"], "rose")]
    tw, gap, H = 184, 20, 132
    parts = []
    for i, (lab, val, ck) in enumerate(items):
        x = i * (tw + gap)
        col = c[ck]
        parts.append(f"""
<g transform="translate({x},0)">{fade(i)}
  <rect width="{tw}" height="{H}" rx="16" fill="{c['card']}" stroke="{c['border']}" stroke-width="1.5" x="0" y="0"/>
  <rect x="{tw / 2 - 18}" width="36" height="3.5" rx="1.75" fill="{col}"/>
  {count_up(tw / 2, 70, val, col, delay=0.3 + i * .1)}
  <text class="m" x="{tw / 2}" y="104" text-anchor="middle" font-size="11.5" letter-spacing="2" fill="{c['muted']}">{esc(lab.upper())}</text>
  <g clip-path="url(#t{i})"><rect width="90" height="{H}" fill="url(#sh)" transform="translate(-100 0)">
    <animateTransform attributeName="transform" type="translate" values="-100 0;-100 0;{tw + 20} 0;{tw + 20} 0" keyTimes="0;{.1 + i * .12:.2f};{.35 + i * .12:.2f};1" dur="7s" repeatCount="indefinite"/></rect></g>
</g>""")
    return svg(1000, H, "".join(parts), tile_defs(c, len(items), tw, H))


def streak_svg(t, d):
    c = THEMES[t]
    cur, best = streaks(d["days"])
    W, H = 1000, 160
    tw = 320
    gap = 20
    items = [("TOTAL CONTRIBUTIONS", d["total"], "last 12 months", "a1"), ("CURRENT STREAK", cur, "days in a row", "warm"), ("LONGEST STREAK", best, "days in a row", "a3")]
    parts = []
    for i, (lab, val, sub, ck) in enumerate(items):
        x = i * (tw + gap)
        col = c[ck]
        flame = ""
        if i == 1:
            flame = (
                f'<g transform="translate({tw / 2},22)"><path d="M0 -14c4 6 9 9 9 17a9 9 0 0 1-18 0c0-4 2-6 4-9c0 3 2 4 3 4c-1-4-1-8 2-12z" fill="{col}">'
                f'<animateTransform attributeName="transform" type="scale" values="1 1;1.08 .94;1 1" dur="1.4s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="1;.7;1" dur="1.4s" repeatCount="indefinite"/></path></g>'
            )
        parts.append(f"""
<g transform="translate({x},0)">{fade(i, .15)}
  <rect width="{tw}" height="{H}" rx="18" fill="{c['card']}" stroke="{c['border']}" stroke-width="1.5"/>
  {flame}
  <text class="m" x="{tw / 2}" y="{58 if i == 1 else 40}" text-anchor="middle" font-size="11" letter-spacing="2.5" fill="{c['muted']}">{lab}</text>
  {count_up(tw / 2, 106 if i == 1 else 96, val, col, 52, delay=.3 + i * .15)}
  <text class="s" x="{tw / 2}" y="{138 if i == 1 else 128}" text-anchor="middle" font-size="13" fill="{c['muted']}">{sub}</text>
  <circle cx="{tw / 2}" cy="{H + 2}" r="0" fill="none"/>
</g>""")
    return svg(W, H, "".join(parts))


def langs_svg(t, d):
    c = THEMES[t]
    langs = d["langs"][:8]
    W = 1000
    total = sum(v for _, v, _ in langs) or 1
    barx, barw, bary = 32, 936, 74
    # colours: keep GitHub's language colour but nudge via palette if missing
    segs, x = [], barx
    legend = []
    for i, (name, val, col) in enumerate(langs):
        col = col or ["#22d3ee", "#a78bfa", "#34d399", "#fbbf24", "#fb7185", "#60a5fa", "#f472b6", "#94a3b8"][i % 8]
        pct = val / total * 100
        w = barw * val / total
        segs.append(
            f'<rect x="{x:.1f}" y="{bary}" width="0" height="16" fill="{col}">'
            f'<animate attributeName="width" values="0;0;{max(w - 2, 1):.1f};{max(w - 2, 1):.1f}" keyTimes="0;{.04 + i * .03:.3f};{.22 + i * .03:.3f};1" dur="9s" repeatCount="indefinite"/></rect>'
        )
        x += w
        lx = 32 + (i % 4) * 236
        ly = 134 + (i // 4) * 34
        legend.append(
            f'<circle cx="{lx + 6}" cy="{ly - 4}" r="6" fill="{col}"/>'
            f'<text class="s" x="{lx + 22}" y="{ly}" font-size="14" font-weight="600" fill="{c["text"]}">{esc(name)}</text>'
            f'<text class="m" x="{lx + 22 + 0}" y="{ly + 15}" font-size="11.5" fill="{c["muted"]}">{pct:.1f}%</text>'
        )
    rows = 1 + (len(langs) - 1) // 4 if langs else 1
    H = 134 + rows * 34 + 22
    body = f"""
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="20" fill="{c['card']}" stroke="{c['border']}" stroke-width="1.5"/>
<text class="m" x="32" y="44" font-size="11" letter-spacing="3" fill="{c['muted']}">MOST USED LANGUAGES</text>
<text class="m" x="968" y="44" text-anchor="end" font-size="11" letter-spacing="2" fill="{c['a1']}">PUBLIC REPOSITORIES</text>
<rect x="{barx}" y="{bary}" width="{barw}" height="16" rx="8" fill="{c['grid']}"/>
<clipPath id="bc"><rect x="{barx}" y="{bary}" width="{barw}" height="16" rx="8"/></clipPath>
<g clip-path="url(#bc)">{''.join(segs)}</g>
{''.join(legend) if langs else f'<text class="s" x="32" y="140" font-size="14" fill="{c["muted"]}">Language data will appear after the first workflow run.</text>'}"""
    return svg(W, H, body)


def activity_svg(t, d):
    c = THEMES[t]
    W, H = 1000, 300
    days = d["days"]
    weeks = [days[i:i + 7] for i in range(0, len(days), 7)] or [[("", 0)]]
    pts_v = [sum(n for _, n in w) for w in weeks]
    mx = max(max(pts_v), 1)
    L, R, Tp, B = 56, 968, 78, 250
    n = len(pts_v)
    xs = [L + (R - L) * i / max(n - 1, 1) for i in range(n)]
    ys = [B - (B - Tp) * v / mx for v in pts_v]
    # smooth path (quadratic through midpoints)
    dpath = f"M{xs[0]:.1f},{ys[0]:.1f}"
    for i in range(1, n - 1):
        mxp, myp = (xs[i] + xs[i + 1]) / 2, (ys[i] + ys[i + 1]) / 2
        dpath += f" Q{xs[i]:.1f},{ys[i]:.1f} {mxp:.1f},{myp:.1f}"
    dpath += f" L{xs[-1]:.1f},{ys[-1]:.1f}"
    area = dpath + f" L{xs[-1]:.1f},{B} L{xs[0]:.1f},{B}Z"
    grid = ""
    for k in range(5):
        gy = B - (B - Tp) * k / 4
        grid += f'<line x1="{L}" y1="{gy:.1f}" x2="{R}" y2="{gy:.1f}" stroke="{c["grid"]}"/>'
        grid += f'<text class="m" x="{L - 10}" y="{gy + 4:.1f}" text-anchor="end" font-size="10.5" fill="{c["muted"]}">{round(mx * k / 4)}</text>'
    months, last = "", None
    for w, x in zip(weeks, xs):
        if w and w[0][0]:
            m = w[0][0][5:7]
            if m != last:
                last = m
                label = dt.date(2000, int(m), 1).strftime("%b")
                months += f'<text class="m" x="{x:.1f}" y="{B + 22}" font-size="10.5" fill="{c["muted"]}">{label}</text>'
    pk = pts_v.index(max(pts_v))
    peak = (
        f'<circle cx="{xs[pk]:.1f}" cy="{ys[pk]:.1f}" r="4.5" fill="{c["warm"]}"/>'
        f'<circle cx="{xs[pk]:.1f}" cy="{ys[pk]:.1f}" r="4.5" stroke="{c["warm"]}"><animate attributeName="r" values="4.5;16;4.5" dur="2.4s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values=".8;0;.8" dur="2.4s" repeatCount="indefinite"/></circle>'
        f'<text class="m" x="{xs[pk]:.1f}" y="{ys[pk] - 14:.1f}" text-anchor="middle" font-size="11" font-weight="700" fill="{c["warm"]}">peak · {pts_v[pk]}</text>'
    )
    T = 12.0
    defs = f"""
<linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c['a1']}" stop-opacity=".38"/><stop offset="1" stop-color="{c['a2']}" stop-opacity="0"/></linearGradient>
<linearGradient id="st" x1="0" x2="1"><stop offset="0" stop-color="{c['a1']}"/><stop offset="1" stop-color="{c['a2']}"/></linearGradient>"""
    body = f"""
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="20" fill="{c['card']}" stroke="{c['border']}" stroke-width="1.5"/>
<text class="m" x="32" y="40" font-size="11" letter-spacing="3" fill="{c['muted']}">CONTRIBUTION ACTIVITY · WEEKLY</text>
<text class="s" x="968" y="42" text-anchor="end" font-size="16" font-weight="700" fill="{c['text']}">{fmt(d['total'])} <tspan font-size="12.5" font-weight="500" fill="{c['muted']}">contributions in the last year</tspan></text>
{grid}{months}
<path d="{area}" fill="url(#ar)" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.22;.45;.92;1" dur="{T}s" repeatCount="indefinite"/></path>
<path d="{dpath}" pathLength="1000" stroke="url(#st)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1000" stroke-dashoffset="1000">
  <animate attributeName="stroke-dashoffset" values="1000;1000;0;0;0" keyTimes="0;.02;.42;.92;1" dur="{T}s" repeatCount="indefinite"/>
  <animate attributeName="opacity" values="1;1;1;1;0" keyTimes="0;.02;.42;.92;1" dur="{T}s" repeatCount="indefinite"/></path>
<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.40;.5;.92;1" dur="{T}s" repeatCount="indefinite"/>{peak}</g>"""
    return svg(W, H, body, defs)


# ----------------------------------------------------------------------------- main
def main():
    user = os.environ.get("PROFILE_USER", "Devengoyal885")
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    data = None
    if token:
        try:
            data = fetch_graphql(user, token)
            print("GraphQL ok")
        except Exception as e:  # noqa: BLE001
            print("GraphQL failed:", e)
    if data is None:
        try:
            data = fetch_scrape(user)
            print("scrape ok")
        except Exception as e:  # noqa: BLE001
            print("scrape failed:", e)
    if data is None or not data["days"]:
        print("No data available - leaving existing graphs untouched.")
        return 0
    for t in ("dark", "light"):
        os.makedirs(os.path.join(OUT, t), exist_ok=True)
        for name, fn in (("stats", stats_svg), ("streak", streak_svg), ("langs", langs_svg), ("activity", activity_svg)):
            with open(os.path.join(OUT, t, f"{name}.svg"), "w", encoding="utf-8") as f:
                f.write(fn(t, data))
    cur, best = streaks(data["days"])
    print(f"user={user} total={data['total']} streak={cur}/{best} repos={data['repos']} stars={data['stars']} langs={[l[0] for l in data['langs'][:5]]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
