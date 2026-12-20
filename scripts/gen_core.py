"""Banner, counters, section headers, terminal card, link pills, footer, people avatars."""
import math
import random

from theme import THEMES, MONO, SANS, esc, svg, loop_fade, pill_width

# --------------------------------------------------------------------------- banner
PHRASES = [
    "Full Stack Developer",
    "AI Enthusiast · Innovator",
    "43 Patents Filed · 2 Books Published",
    "Hackathon Winner · B.Tech CSE",
]


def banner(t):
    c = THEMES[t]
    W, H = 1000, 280
    rnd = random.Random(11)
    nodes = [(rnd.uniform(500, 970), rnd.uniform(26, 254)) for _ in range(30)]
    edges = []
    for i, a in enumerate(nodes):
        for j in range(i + 1, len(nodes)):
            b = nodes[j]
            if math.dist(a, b) < 118:
                edges.append((a, b))
    net = []
    for k, (a, b) in enumerate(edges):
        net.append(
            f'<line x1="{a[0]:.0f}" y1="{a[1]:.0f}" x2="{b[0]:.0f}" y2="{b[1]:.0f}" stroke="{c["a1"]}" stroke-opacity=".28">'
            f'<animate attributeName="stroke-opacity" values=".08;.5;.08" dur="{3 + (k % 5)}s" begin="-{k % 7}s" repeatCount="indefinite"/></line>'
        )
    for k, (x, y) in enumerate(nodes):
        col = c["a1"] if k % 3 else c["a2"]
        net.append(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="2.6" fill="{col}">'
            f'<animate attributeName="r" values="2;4;2" dur="{2.5 + (k % 4)}s" begin="-{k % 5}s" repeatCount="indefinite"/></circle>'
        )

    # typed phrases (looping)
    T = 20.0
    seg = T / len(PHRASES)
    cw = 13.2  # char width at 22px mono
    typed, clips, cursors = [], [], []
    for i, ph in enumerate(PHRASES):
        w = round(len(ph) * cw, 1)
        s = i * seg
        times = [0, s, s + 1.7, s + seg - 0.9, s + seg - 0.2, T]
        ks = ";".join(f"{x / T:.5f}" for x in times)
        clips.append(
            f'<clipPath id="ph{i}"><rect x="56" y="170" width="0" height="40">'
            f'<animate attributeName="width" values="0;0;{w};{w};0;0" keyTimes="{ks}" dur="{T}s" repeatCount="indefinite"/></rect></clipPath>'
        )
        typed.append(
            f'<text class="m" x="56" y="198" font-size="22" fill="{c["text"]}" textLength="{w}" lengthAdjust="spacing" '
            f'clip-path="url(#ph{i})" xml:space="preserve">{esc(ph)}</text>'
        )
        cursors.append(
            f'<rect y="178" width="2.5" height="26" rx="1" fill="{c["a1"]}" opacity="0">'
            f'<animate attributeName="x" values="58;58;{58 + w};{58 + w};58;58" keyTimes="{ks}" dur="{T}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{ks}" dur="{T}s" repeatCount="indefinite"/></rect>'
        )

    emblem = f"""
<g transform="translate(835,140)">
  <circle r="104" stroke="{c['a1']}" stroke-opacity=".35" stroke-dasharray="3 11" stroke-width="2">
    <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="60s" repeatCount="indefinite"/></circle>
  <circle r="82" stroke="{c['a2']}" stroke-opacity=".55" stroke-dasharray="40 14 4 14" stroke-width="2">
    <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="34s" repeatCount="indefinite"/></circle>
  <circle r="58" fill="{c['card2']}" stroke="url(#ring)" stroke-width="2.5"/>
  <circle r="58" fill="none" stroke="{c['a1']}" stroke-opacity=".5" stroke-width="1">
    <animate attributeName="r" values="58;74;58" dur="4s" repeatCount="indefinite"/>
    <animate attributeName="stroke-opacity" values=".5;0;.5" dur="4s" repeatCount="indefinite"/></circle>
  <text class="s" y="14" text-anchor="middle" font-size="40" font-weight="800" fill="url(#nameg)" letter-spacing="1">DG</text>
  <circle r="4.5" fill="{c['a1']}"><animateMotion dur="9s" repeatCount="indefinite" path="M104,0 A104,104 0 1,1 -104,0 A104,104 0 1,1 104,0"/></circle>
  <circle r="3.5" fill="{c['a2']}"><animateMotion dur="14s" repeatCount="indefinite" path="M-82,0 A82,82 0 1,0 82,0 A82,82 0 1,0 -82,0"/></circle>
</g>"""

    defs = f"""
<linearGradient id="nameg" gradientUnits="userSpaceOnUse" x1="56" y1="0" x2="520" y2="0" spreadMethod="reflect">
  <stop offset="0" stop-color="{c['a1']}"/><stop offset=".55" stop-color="{c['a2']}"/><stop offset="1" stop-color="{c['a1']}"/>
  <animateTransform attributeName="gradientTransform" type="translate" values="0 0;300 0;0 0" dur="9s" repeatCount="indefinite"/>
</linearGradient>
<linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c['a1']}"/><stop offset="1" stop-color="{c['a2']}"/></linearGradient>
<linearGradient id="mg" x1="0" x2="1"><stop offset=".30" stop-color="#fff" stop-opacity="0"/><stop offset=".62" stop-color="#fff" stop-opacity="1"/></linearGradient>
<mask id="netmask"><rect width="{W}" height="{H}" fill="url(#mg)"/></mask>
<radialGradient id="glow" cx=".84" cy=".5" r=".5"><stop offset="0" stop-color="{c['a2']}" stop-opacity=".16"/><stop offset="1" stop-color="{c['a2']}" stop-opacity="0"/></radialGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
{''.join(clips)}
"""
    body = f"""
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="{c['card']}"/>
  <rect width="{W}" height="{H}" fill="url(#glow)"/>
  <g mask="url(#netmask)">{''.join(net)}</g>
  {emblem}
  <rect x="0" y="0" width="{W}" height="3" fill="url(#ring)" opacity=".9"/>
</g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="22" stroke="{c['border']}" stroke-width="1.5"/>
<text class="m" x="56" y="78" font-size="13" letter-spacing="4" fill="{c['a1']}">HELLO, I'M</text>
<text class="s" x="54" y="146" font-size="72" font-weight="800" fill="url(#nameg)" letter-spacing="-1">Deven Goyal</text>
{''.join(typed)}
{''.join(cursors)}
<g>
  <circle cx="62" cy="246" r="5" fill="{c['a3']}"><animate attributeName="opacity" values="1;.25;1" dur="1.8s" repeatCount="indefinite"/></circle>
  <circle cx="62" cy="246" r="5" stroke="{c['a3']}"><animate attributeName="r" values="5;13;5" dur="1.8s" repeatCount="indefinite"/><animate attributeName="opacity" values=".7;0;.7" dur="1.8s" repeatCount="indefinite"/></circle>
  <text class="m" x="80" y="251" font-size="13" fill="{c['muted']}">Open to collaborate  ·  Chandigarh University, Mohali  ·  Jind, Haryana</text>
</g>"""
    return svg(W, H, body, defs)


# --------------------------------------------------------------------------- counters
COUNTERS = [
    (43, "", "Patents filed", "a1"),
    (38, "", "Hackathons", "a2"),
    (70, "+", "Certificates", "a3"),
    (6, "", "Research papers", "warm"),
    (2, "", "Books published", "rose"),
]


def counters(t):
    c = THEMES[t]
    W, H = 1000, 132
    tw, gap = 184, 20
    defs = (
        f'<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="{c["text"]}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{c["text"]}" stop-opacity=".09"/><stop offset="1" stop-color="{c["text"]}" stop-opacity="0"/></linearGradient>'
    )
    parts = []
    for i, (val, suf, label, col) in enumerate(COUNTERS):
        x = i * (tw + gap)
        accent = c[col]
        defs += f'<clipPath id="t{i}"><rect width="{tw}" height="{H}" rx="16"/></clipPath>'
        steps = sorted({round(val * k / 7) for k in range(0, 7)})
        t0 = 0.3 + i * 0.12
        dt = 0.12
        texts = []
        for k, s in enumerate(steps):
            ts = t0 + k * dt
            hide = f'<set attributeName="opacity" to="0" begin="{ts + dt:.2f}s" fill="freeze"/>' if k < len(steps) - 1 else ""
            texts.append(
                f'<text class="s" x="{tw / 2}" y="68" text-anchor="middle" font-size="46" font-weight="800" fill="{accent}" opacity="0">'
                f'{s}<set attributeName="opacity" to="1" begin="{ts:.2f}s" fill="freeze"/>{hide}</text>'
            )
        final_t = t0 + (len(steps) - 1) * dt
        # final value visible by default (works without SMIL), hidden only while counting
        final = (
            f'<text class="s" x="{tw / 2}" y="68" text-anchor="middle" font-size="46" font-weight="800" fill="{accent}">'
            f'{val}{suf}<set attributeName="opacity" to="0" begin="0s" fill="freeze"/>'
            f'<set attributeName="opacity" to="1" begin="{final_t:.2f}s" fill="freeze"/></text>'
        )
        # drop duplicate last stepped text (final replaces it)
        texts = texts[:-1]
        parts.append(f"""
<g transform="translate({x},0)">
  <animate attributeName="opacity" values="0;0;1" keyTimes="0;{(i * 0.1) / (i * 0.1 + 0.5):.4f};1" dur="{i * 0.1 + 0.5:.2f}s" begin="0s" fill="freeze"/>
  <rect width="{tw}" height="{H}" rx="16" fill="{c['card']}" stroke="{c['border']}" stroke-width="1.5"/>
  <rect x="{tw / 2 - 18}" y="0" width="36" height="3.5" rx="1.75" fill="{accent}"/>
  {''.join(texts)}{final}
  <text class="m" x="{tw / 2}" y="104" text-anchor="middle" font-size="11.5" letter-spacing="2" fill="{c['muted']}">{esc(label.upper())}</text>
  <g clip-path="url(#t{i})"><rect y="0" width="90" height="{H}" fill="url(#sh)" transform="translate(-100 0)">
    <animateTransform attributeName="transform" type="translate" values="-100 0;-100 0;{tw + 20} 0;{tw + 20} 0" keyTimes="0;{0.1 + i * 0.12:.2f};{0.35 + i * 0.12:.2f};1" dur="7s" repeatCount="indefinite"/></rect></g>
</g>""")
    # animate wrapper opacity: <g opacity=0> + animate -> fine for SMIL; fallback handled below
    body = "".join(parts).replace('<g transform="translate(', '<g transform="translate(')
    return svg(W, H, body, defs)


# --------------------------------------------------------------------------- section header
def header(t, idx, title, right=""):
    c = THEMES[t]
    W, H = 1000, 76
    defs = (
        f'<linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{c["a1"]}"/>'
        f'<stop offset=".5" stop-color="{c["a2"]}"/><stop offset="1" stop-color="{c["a2"]}" stop-opacity="0"/></linearGradient>'
    )
    body = f"""
<text class="m" x="2" y="20" font-size="12.5" letter-spacing="3.5" fill="{c['a1']}">{esc(idx)}</text>
<text class="s" x="0" y="54" font-size="30" font-weight="750" fill="{c['text']}" letter-spacing="-.4">{esc(title)}
  <animate attributeName="opacity" values="0;1" dur=".6s" fill="freeze"/></text>
<text class="m" x="998" y="53" text-anchor="end" font-size="12" letter-spacing="1.5" fill="{c['muted']}">{esc(right)}</text>
<rect x="0" y="66" width="1000" height="2" rx="1" fill="{c['border']}" opacity=".6"/>
<rect x="0" y="66" width="0" height="2.4" rx="1.2" fill="url(#ln)">
  <animate attributeName="width" values="0;1000;1000" keyTimes="0;.12;1" dur="9s" repeatCount="indefinite"/></rect>
<circle cy="67" r="3.5" fill="{c['a1']}">
  <animate attributeName="cx" values="0;1000;1000" keyTimes="0;.12;1" dur="9s" repeatCount="indefinite"/>
  <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.12;.14;1" dur="9s" repeatCount="indefinite"/></circle>"""
    return svg(W, H, body, defs)


# --------------------------------------------------------------------------- terminal / whoami
def terminal(t):
    c = THEMES[t]
    W = 1000
    cw, fs, lh = 9.0, 15, 27
    # (kind, text, appear time)
    rows = [
        ("cmd", "whoami"),
        ("out", "Deven Goyal — Full Stack Developer · AI Enthusiast · Innovator"),
        ("gap", ""),
        ("cmd", "cat education.txt"),
        ("out", "B.Tech CSE · Chandigarh University, Mohali · 2024 – 2028"),
        ("out", "Based in Jind, Haryana, India"),
        ("gap", ""),
        ("cmd", "ls ./roles"),
        ("role", "R&D Coordinator|Cloud Stack Club|Jan 2026 – present"),
        ("role", "Open Source Contributor|Social Summer of Code|May 2026 – present"),
        ("role", "Patent Writer|Chandigarh University|Aug 2025 – present"),
        ("gap", ""),
        ("cmd", "./focus --now"),
        ("out2", "next-gen neural interfaces · autonomous frameworks · human-centric AI"),
    ]
    top = 70
    H = top + len(rows) * lh + 34
    T = 26.0
    t_cur = 0.6
    items, clips = [], []
    ci = 0
    ci_role = 0
    ROLE_COLS = [tuple(t_[1].split("|")) for t_ in rows if t_[0] == "role"]
    for r, (kind, txt) in enumerate(rows):
        if kind == "gap":
            continue
        y = top + r * lh
        if kind == "role":
            txt = txt.replace("|", "")  # width is the sum of the columns
            w = round((26 + 31 + 19) * cw, 1)
        else:
            w = round(len(txt) * cw, 1)
        dur = 0.9 if kind == "cmd" else 0.55
        t0, t1 = t_cur, t_cur + dur
        t_cur = t1 + (0.25 if kind != "cmd" else 0.35)
        ks = f"0;{t0 / T:.5f};{t1 / T:.5f};1"
        x0 = 78 if kind == "cmd" else 56
        if kind == "cmd":
            x0 = 80
        clips.append(
            f'<clipPath id="r{ci}"><rect x="{x0 - 2}" y="{y - 20}" width="0" height="{lh}">'
            f'<animate attributeName="width" values="0;0;{w + 6};{w + 6}" keyTimes="{ks}" dur="{T}s" repeatCount="indefinite"/></rect></clipPath>'
        )
        col = {"cmd": c["text"], "out": c["muted"], "role": c["muted"], "out2": c["a1"]}[kind]
        if kind == "cmd":
            items.append(f'<text class="m" x="56" y="{y}" font-size="{fs}" font-weight="700" fill="{c["a3"]}">$</text>')
        pre = ""
        if kind == "role":
            a_, b_, d_ = ROLE_COLS[ci_role]
            ci_role += 1
            xa, xb, xc = x0, x0 + 26 * cw, x0 + 57 * cw
            items.append(
                f'<g clip-path="url(#r{ci})"><text class="m" x="{xa}" y="{y}" font-size="{fs}" fill="{c["text"]}">{esc(a_)}</text>'
                f'<text class="m" x="{xb}" y="{y}" font-size="{fs}" fill="{c["a1"]}">{esc(b_)}</text>'
                f'<text class="m" x="{xc}" y="{y}" font-size="{fs}" fill="{c["muted"]}">{esc(d_)}</text></g>'
            )
        else:
            fw = "600" if kind == "cmd" else "400"
            items.append(
                f'<text class="m" x="{x0}" y="{y}" font-size="{fs}" font-weight="{fw}" fill="{col}" '
                f'textLength="{w}" lengthAdjust="spacing" clip-path="url(#r{ci})" xml:space="preserve">{esc(txt)}</text>'
            )
        ci += 1
    cursor = (
        f'<rect x="80" y="{top - 17}" width="8" height="19" fill="{c["a3"]}"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>'
    )
    # blinking cursor at the end of the last line
    last_y = top + (len(rows) - 1) * lh
    end_x = 56 + len(rows[-1][1]) * cw + 8
    end_cursor = (
        f'<rect x="{end_x}" y="{last_y - 16}" width="8" height="19" fill="{c["a1"]}" opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;0;1;0;1" keyTimes="0;{(t_cur) / T:.4f};{(t_cur + .3) / T:.4f};{(t_cur + .8) / T:.4f};{(t_cur + 1.3) / T:.4f};{(t_cur + 1.8) / T:.4f};1" '
        f'dur="{T}s" repeatCount="indefinite"/></rect>'
    )
    body = f"""
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="16" fill="{c['card']}" stroke="{c['border']}" stroke-width="1.5"/>
<path d="M.75 17a16 16 0 0 1 16-16h966.5a16 16 0 0 1 16 16v26H.75z" fill="{c['card2']}"/>
<rect x=".75" y="42" width="{W - 1.5}" height="1" fill="{c['border']}"/>
<circle cx="28" cy="22" r="6" fill="#ff5f57"/><circle cx="50" cy="22" r="6" fill="#febc2e"/><circle cx="72" cy="22" r="6" fill="#28c840"/>
<text class="m" x="{W / 2}" y="27" text-anchor="middle" font-size="12.5" fill="{c['muted']}">deven@nexus: ~/about</text>
<g>{loop_fade(T, .5, 1.0)}
  {''.join(items)}{end_cursor}
</g>"""
    return svg(W, H, body, "".join(clips))


# --------------------------------------------------------------------------- link pills
LINKS = [
    ("portfolio", "Portfolio", "https://devengoyal.netlify.app/", "a1"),
    ("linkedin", "LinkedIn", "https://www.linkedin.com/in/deven-goyal/", "a2"),
    ("github", "GitHub", "https://github.com/Devengoyal885", "a3"),
    ("leetcode", "LeetCode", "https://leetcode.com/u/Devengoyal/", "warm"),
    ("hashnode", "Hashnode", "https://hashnode.com/@devengoyal", "a1"),
    ("orcid", "ORCID", "https://orcid.org/0009-0004-0480-1048", "a3"),
    ("credly", "Credly", "https://www.credly.com/users/deven-goyal_deven-goyal_", "a2"),
    ("hackindia", "HackIndia", "https://hackindia.org/profile/deven_goyal", "rose"),
    ("x", "X", "https://x.com/DevenGoyal3091", "text"),
    ("instagram", "Instagram", "https://www.instagram.com/deven_goyal.28/", "rose"),
    ("email", "Email", "mailto:devenxcelerate@gmail.com", "warm"),
]
EXTRA_PILLS = [
    ("books-sleep", "The Sleep Code  ↗", "https://www.amazon.com/dp/B0HV9FY6L2", "a2"),
    ("books-open", "Open When  ↗", "https://www.amazon.com/dp/B0HV8TKG3G", "a1"),
    ("vault", "Achievement Vault  ↗", "https://devengoyal.netlify.app/hackathons", "warm"),
    ("pubs", "All Publications  ↗", "https://devengoyal.netlify.app/publications", "a3"),
    ("archive", "Innovation Archive  ↗", "https://devengoyal.netlify.app/#innovation-archive", "a1"),
    ("badges", "Credly Badges  ↗", "https://www.credly.com/users/deven-goyal_deven-goyal_", "a2"),
]


def pill(t, label, col):
    c = THEMES[t]
    w = pill_width(label, 13.5, 46, 0.58)
    h = 38
    colr = c[col]
    body = f"""
<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{(h - 1.5) / 2}" fill="{c['card']}" stroke="{c['border']}" stroke-width="1.5"/>
<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{(h - 1.5) / 2}" stroke="{colr}" stroke-width="1.5" stroke-dasharray="26 {int(w * 2)}" pathLength="{int(w * 2.4)}">
  <animate attributeName="stroke-dashoffset" values="0;-{int(w * 2.4)}" dur="5s" repeatCount="indefinite"/></rect>
<circle cx="20" cy="{h / 2}" r="4.2" fill="{colr}"><animate attributeName="opacity" values="1;.35;1" dur="2.4s" repeatCount="indefinite"/></circle>
<text class="s" x="34" y="{h / 2 + 4.7}" font-size="13.5" font-weight="600" fill="{c['text']}">{esc(label)}</text>"""
    return svg(w, h, body), w, h


# --------------------------------------------------------------------------- footer
def footer(t):
    c = THEMES[t]
    W, H = 1000, 170
    waves = []
    for k, (amp, dur, op, col) in enumerate([(12, 9, .16, "a1"), (9, 13, .12, "a2"), (6, 7, .10, "a3")]):
        d = f"M0 {128 + k * 6} "
        for x in range(0, 2001, 125):
            d += f"Q{x + 62} {128 + k * 6 - amp} {x + 125} {128 + k * 6} T{x + 250} {128 + k * 6} " if x % 250 == 0 else ""
        d += f"L2000 {H} L0 {H}Z"
        waves.append(
            f'<path d="{d}" fill="{c[col]}" fill-opacity="{op}"><animateTransform attributeName="transform" type="translate" '
            f'values="0 0;-1000 0" dur="{dur * 2}s" repeatCount="indefinite"/></path>'
        )
    body = f"""
<clipPath id="fc"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<g clip-path="url(#fc)">
  <rect width="{W}" height="{H}" fill="{c['card']}"/>
  {''.join(waves)}
</g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="22" stroke="{c['border']}" stroke-width="1.5"/>
<text class="s" x="500" y="62" text-anchor="middle" font-size="26" font-weight="750" fill="{c['text']}" letter-spacing="3">THANK YOU FOR VISITING</text>
<text class="m" x="500" y="90" text-anchor="middle" font-size="12.5" letter-spacing="2.5" fill="{c['muted']}">CONNECTION_ESTABLISHED // READY_FOR_COLLABORATION</text>
<circle cx="500" cy="112" r="4" fill="{c['a3']}"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>
<text class="m" x="500" y="154" text-anchor="middle" font-size="11.5" fill="{c['muted']}">© 2026 Deven Goyal  ·  Built with SVG, Python &amp; GitHub Actions</text>"""
    return svg(W, H, body)


# --------------------------------------------------------------------------- people avatars
PALETTES = [("#22d3ee", "#818cf8"), ("#a78bfa", "#f472b6"), ("#34d399", "#22d3ee"), ("#fbbf24", "#fb7185")]


def avatar(i, initials, linked):
    c1, c2 = PALETTES[i % len(PALETTES)]
    delay = -(i % 6) * 0.6
    badge = (
        '<g transform="translate(73,73)"><circle r="10" fill="#0a66c2"/>'
        '<text x="0" y="4.2" text-anchor="middle" font-family="Arial,sans-serif" font-size="11" font-weight="700" fill="#fff">in</text></g>'
        if linked
        else ""
    )
    body = f"""
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>
<circle cx="48" cy="48" r="42" stroke="{c1}" stroke-opacity=".55" stroke-width="1.6" stroke-dasharray="5 9">
  <animateTransform attributeName="transform" type="rotate" from="0 48 48" to="360 48 48" dur="{10 + i % 5}s" repeatCount="indefinite"/></circle>
<circle cx="48" cy="48" r="33" fill="url(#g)"><animate attributeName="r" values="33;35;33" dur="3.4s" begin="{delay}s" repeatCount="indefinite"/></circle>
<circle cx="48" cy="48" r="33" fill="none" stroke="{c1}" stroke-width="1.2"><animate attributeName="r" values="33;45;33" dur="3.4s" begin="{delay}s" repeatCount="indefinite"/>
  <animate attributeName="stroke-opacity" values=".6;0;.6" dur="3.4s" begin="{delay}s" repeatCount="indefinite"/></circle>
<text x="48" y="55" text-anchor="middle" font-family="-apple-system,'Segoe UI',Arial,sans-serif" font-size="21" font-weight="800" fill="#08111f" letter-spacing=".5">{esc(initials)}</text>
{badge}"""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" width="96" height="96" role="img" fill="none">{body}</svg>\n'
