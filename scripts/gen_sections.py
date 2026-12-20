"""Content sections: projects, workflow, vault, research, books, stack marquee, certifications."""
import textwrap

from theme import THEMES, esc, svg, pill_width


def fade_in(delay, total_extra=0.6):
    """Opacity 0 -> 1 after `delay` seconds; visible by default if SMIL is unavailable."""
    D = delay + total_extra
    return (
        f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{delay / D:.4f};1" '
        f'dur="{D:.2f}s" begin="0s" fill="freeze"/>'
    )


def chip(c, x, y, label, col, fs=11.5):
    w = int(len(label) * fs * 0.62 + 20)
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="12" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".55"/>'
        f'<text class="m" x="{x + w / 2}" y="{y + 16}" text-anchor="middle" font-size="{fs}" fill="{col}">{esc(label)}</text>',
        w,
    )


# --------------------------------------------------------------------------- projects
PROJECTS = [
    dict(n="01", tag="MISSION MODULE · OPERATIONAL", title="Bharat Intelligence", col="a1",
         desc=["Localized LLM framework / National Ontology Engine for", "cultural-linguistic nuance and sovereign data integrity."],
         chips=["LLM", "Ontology Engine", "Sovereign Data"]),
    dict(n="02", tag="URBAN INTELLIGENCE", title="ArcLight AI", col="a3",
         desc=["Urban Sustainability Intelligence OS."],
         chips=["Sustainability", "Urban Systems", "AI"]),
    dict(n="03", tag="MODULE · SYNC_04", title="MailIQ", col="a2",
         desc=["Predictive communication tool that filters noise and", "prioritises the emails that matter."],
         bar=("SYNCHRONIZATION", 85)),
    dict(n="04", tag="NEURAL · BIO-METRICS", title="Neuro-Scan Alpha", col="rose",
         desc=["Deep-learning detection of neurological disorders via", "gaze tracking and micro-expression analysis."],
         chips=["Python", "TensorFlow", "Bio-metrics"], metrics=[("ACCURACY", "99.4%"), ("LATENCY", "12ms")]),
]


def projects(t):
    c = THEMES[t]
    cw, ch, gx, gy = 484, 206, 32, 24
    W, H = 1000, 2 * ch + gy
    parts = []
    for i, p in enumerate(PROJECTS):
        x = (i % 2) * (cw + gx)
        y = (i // 2) * (ch + gy)
        col = c[p["col"]]
        g = [f'<rect x=".75" y=".75" width="{cw - 1.5}" height="{ch - 1.5}" rx="18" fill="{c["card"]}" stroke="{c["border"]}" stroke-width="1.5"/>']
        g.append(f'<rect x="1" y="26" width="3.5" height="46" rx="1.75" fill="{col}"/>')
        g.append(f'<text class="m" x="24" y="38" font-size="11" letter-spacing="2" fill="{col}">{esc(p["tag"])}</text>')
        g.append(f'<text class="m" x="{cw - 22}" y="38" text-anchor="end" font-size="12" fill="{c["muted"]}" opacity=".7">{p["n"]}</text>')
        g.append(f'<text class="s" x="24" y="76" font-size="25" font-weight="750" fill="{c["text"]}" letter-spacing="-.3">{esc(p["title"])}</text>')
        for k, line in enumerate(p["desc"]):
            g.append(f'<text class="s" x="24" y="{104 + k * 20}" font-size="13.5" fill="{c["muted"]}">{esc(line)}</text>')
        if "chips" in p:
            cx = 24
            for lab in p["chips"]:
                s, w = chip(c, cx, 150, lab, col)
                g.append(s)
                cx += w + 8
        if "bar" in p:
            lab, pct = p["bar"]
            bw = cw - 48
            g.append(f'<text class="m" x="24" y="156" font-size="11" letter-spacing="1.5" fill="{c["muted"]}">{lab}</text>')
            g.append(f'<text class="m" x="{cw - 24}" y="156" text-anchor="end" font-size="12" font-weight="700" fill="{col}">{pct}%</text>')
            g.append(f'<rect x="24" y="168" width="{bw}" height="8" rx="4" fill="{c["grid"]}"/>')
            g.append(
                f'<rect x="24" y="168" width="0" height="8" rx="4" fill="{col}">'
                f'<animate attributeName="width" values="0;0;{bw * pct / 100:.0f};{bw * pct / 100:.0f}" keyTimes="0;.05;.3;1" dur="8s" repeatCount="indefinite"/></rect>'
            )
        if "metrics" in p:
            mx = cw - 24
            for lab, val in reversed(p["metrics"]):
                g.append(f'<text class="s" x="{mx}" y="166" text-anchor="end" font-size="20" font-weight="800" fill="{col}">{val}</text>')
                g.append(f'<text class="m" x="{mx}" y="182" text-anchor="end" font-size="10" letter-spacing="1.5" fill="{c["muted"]}">{lab}</text>')
                mx -= 98
        # corner node
        g.append(f'<circle cx="{cw - 24}" cy="{ch - 22}" r="0" fill="none"/>')
        # travelling glow along the top edge
        g.append(
            f'<rect x="20" y="1" width="60" height="2.5" rx="1.25" fill="{col}" opacity=".9">'
            f'<animate attributeName="x" values="20;{cw - 80};20" dur="{7 + i}s" repeatCount="indefinite"/></rect>'
        )
        parts.append(f'<g transform="translate({x},{y})">{fade_in(0.1 + i * 0.12, 0.5)}{"".join(g)}</g>')
    return svg(W, H, "".join(parts))


# --------------------------------------------------------------------------- workflow
STEPS = [
    ("01", "Idea", "AI · Health · Sustainability", "a1"),
    ("02", "Research", "6 papers on Zenodo", "a2"),
    ("03", "Build", "Full-stack + ML", "a3"),
    ("04", "Protect", "43 patent applications", "warm"),
    ("05", "Compete", "38 hackathons · 5 podiums", "rose"),
]


def workflow(t):
    c = THEMES[t]
    W, H = 1000, 232
    xs = [100, 300, 500, 700, 900]
    y = 78
    T = 12.0
    defs = (
        f'<linearGradient id="fl" gradientUnits="userSpaceOnUse" x1="100" y1="0" x2="900" y2="0"><stop offset="0" stop-color="{c["a1"]}"/><stop offset=".5" stop-color="{c["a2"]}"/>'
        f'<stop offset="1" stop-color="{c["rose"]}"/></linearGradient>'
    )
    body = [
        f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="20" fill="{c["card"]}" stroke="{c["border"]}" stroke-width="1.5"/>',
        f'<line x1="{xs[0]}" y1="{y}" x2="{xs[-1]}" y2="{y}" stroke="{c["border"]}" stroke-width="3" stroke-linecap="round" stroke-dasharray="2 9"/>',
        f'<line x1="{xs[0]}" y1="{y}" x2="{xs[0]}" y2="{y}" stroke="url(#fl)" stroke-width="3.5" stroke-linecap="round">'
        f'<animate attributeName="x2" values="{xs[0]};{xs[0]};{xs[-1]};{xs[-1]};{xs[0]}" keyTimes="0;.02;.82;.96;1" dur="{T}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="1;1;1;0;0" keyTimes="0;.8;.9;.97;1" dur="{T}s" repeatCount="indefinite"/></line>',
    ]
    for i, (n, ttl, sub, ck) in enumerate(STEPS):
        col = c[ck]
        f = 0.02 + 0.80 * i / 4
        ks = f"0;{max(f - 0.03, 0):.4f};{f:.4f};{f + 0.10:.4f};1"
        body.append(f"""
<g transform="translate({xs[i]},{y})">
  <circle r="34" fill="{col}" fill-opacity="0">
    <animate attributeName="fill-opacity" values="0;0;.28;0;0" keyTimes="{ks}" dur="{T}s" repeatCount="indefinite"/>
    <animate attributeName="r" values="30;30;42;30;30" keyTimes="{ks}" dur="{T}s" repeatCount="indefinite"/></circle>
  <circle r="30" fill="{c['card2']}" stroke="{col}" stroke-width="2.2"/>
  <text class="m" y="6" text-anchor="middle" font-size="17" font-weight="800" fill="{col}">{n}</text>
</g>
<text class="s" x="{xs[i]}" y="152" text-anchor="middle" font-size="19" font-weight="750" fill="{c['text']}">{ttl}</text>
<text class="s" x="{xs[i]}" y="176" text-anchor="middle" font-size="13" fill="{c['muted']}">{esc(sub)}</text>""")
    body.append(
        f'<circle r="6" cy="0" fill="{c["text"]}"><animateMotion dur="{T}s" repeatCount="indefinite" keyPoints="0;0;1;1" keyTimes="0;.02;.82;1" calcMode="linear" path="M{xs[0]},{y} L{xs[-1]},{y}"/>'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.82;.9;1" dur="{T}s" repeatCount="indefinite"/></circle>'
    )
    body.append(f'<text class="m" x="500" y="212" text-anchor="middle" font-size="11" letter-spacing="3" fill="{c["muted"]}">IDEA → RESEARCH → BUILD → PROTECT → COMPETE</text>')
    return svg(W, H, "".join(body), defs)


# --------------------------------------------------------------------------- vault
VAULT = [
    ("1ST", "WINNER", "AI for Social Good", "IIT Ropar", "warm"),
    ("1ST", "WINNER", "Stack Sprint 1.0", "Hackathon", "warm"),
    ("1ST", "WINNER", "Tekathon 5.0", "Hackathon", "warm"),
    ("RUP", "RUNNER-UP", "PeaceOfCode", "IIT Ropar", "muted"),
    ("2ND", "2ND PLACE", "Vibe Coding Hackathon 2026", "Out of 676 teams", "muted"),
    ("T10", "TOP 10", "SAP HackFest 2026", "Grand Finale", "a2"),
    ("FIN", "FINAL ROUND", "India Innovates 2026", "Out of 25,862 teams", "a1"),
    ("SEL", "SELECTED", "SmartEarth 2026", "2026 edition", "a3"),
    ("418", "ALL INDIA RANK", "SilverZone IMO", "AIR 418", "rose"),
]


def vault(t):
    c = THEMES[t]
    cw, ch, gx, gy = 312, 96, 32, 18
    W, H = 1000, 3 * ch + 2 * gy
    parts = []
    for i, (medal, tag, name, sub, ck) in enumerate(VAULT):
        x = (i % 3) * (cw + gx)
        y = (i // 3) * (ch + gy)
        col = c[ck] if ck != "muted" else ("#9fb0c3" if t == "dark" else "#6b7a8c")
        halo = ""
        if ck == "warm":
            halo = (
                f'<circle cx="52" cy="{ch / 2}" r="27" fill="{col}" fill-opacity=".0"><animate attributeName="r" values="27;38;27" dur="3s" begin="-{i * .5}s" repeatCount="indefinite"/>'
                f'<animate attributeName="fill-opacity" values=".3;0;.3" dur="3s" begin="-{i * .5}s" repeatCount="indefinite"/></circle>'
            )
        g = f"""
<rect x=".75" y=".75" width="{cw - 1.5}" height="{ch - 1.5}" rx="16" fill="{c['card']}" stroke="{c['border']}" stroke-width="1.5"/>
{halo}
<circle cx="52" cy="{ch / 2}" r="27" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-width="2"/>
<circle cx="52" cy="{ch / 2}" r="21" stroke="{col}" stroke-opacity=".45" stroke-dasharray="3 5"><animateTransform attributeName="transform" type="rotate" from="0 52 {ch / 2}" to="360 52 {ch / 2}" dur="14s" repeatCount="indefinite"/></circle>
<text class="m" x="52" y="{ch / 2 + 5}" text-anchor="middle" font-size="14" font-weight="800" fill="{col}">{medal}</text>
<text class="m" x="96" y="32" font-size="10.5" letter-spacing="2" fill="{col}">{tag}</text>
<text class="s" x="96" y="56" font-size="{16 if len(name) < 22 else 14.5}" font-weight="700" fill="{c['text']}">{esc(name)}</text>
<text class="s" x="96" y="76" font-size="12.5" fill="{c['muted']}">{esc(sub)}</text>"""
        parts.append(f'<g transform="translate({x},{y})">{fade_in(0.1 + i * 0.1, .5)}{g}</g>')
    return svg(W, H, "".join(parts))


# --------------------------------------------------------------------------- research
PAPERS = [
    "Music & frequencies — a review",
    "Image feature extraction & classification",
    "EEG responses to music",
    "Smart tire architecture",
    "Sleep and its efficiency",
    "AI-enabled smart dustbin",
]


def research(t):
    c = THEMES[t]
    W, H = 1000, 292
    T = 14.0
    rows = []
    for i, p in enumerate(PAPERS):
        y = 100 + i * 31
        d = 0.8 + i * 0.35
        ks = f"0;{d / T:.4f};{(d + .45) / T:.4f};{(T - 1.2) / T:.4f};{(T - .3) / T:.4f};1"
        rows.append(
            f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{ks}" dur="{T}s" repeatCount="indefinite"/>'
            f'<text class="m" x="352" y="{y}" font-size="12" fill="{c["a2"]}">{i + 1:02d}</text>'
            f'<text class="s" x="388" y="{y}" font-size="15" fill="{c["text"]}">{esc(p)}</text>'
            f'<line x1="352" y1="{y + 11}" x2="968" y2="{y + 11}" stroke="{c["border"]}" stroke-opacity=".6"/></g>'
        )
    body = f"""
<rect x=".75" y=".75" width="320" height="{H - 1.5}" rx="20" fill="{c['card']}" stroke="{c['border']}" stroke-width="1.5"/>
<rect x="330.75" y=".75" width="668.5" height="{H - 1.5}" rx="20" fill="{c['card']}" stroke="{c['border']}" stroke-width="1.5"/>
<text class="m" x="32" y="46" font-size="11" letter-spacing="3" fill="{c['muted']}">INTELLECTUAL PROPERTY</text>
<text class="s" x="32" y="150" font-size="104" font-weight="850" fill="url(#pg)" letter-spacing="-3">43</text>
<text class="s" x="34" y="184" font-size="17" font-weight="700" fill="{c['text']}">Patent applications</text>
<text class="s" x="34" y="208" font-size="13" fill="{c['muted']}">Patent Writer · Chandigarh University</text>
<rect x="34" y="232" width="252" height="6" rx="3" fill="{c['grid']}"/>
<rect x="34" y="232" width="0" height="6" rx="3" fill="url(#pg)"><animate attributeName="width" values="0;0;252;252" keyTimes="0;.05;.35;1" dur="{T}s" repeatCount="indefinite"/></rect>
<text class="m" x="352" y="46" font-size="11" letter-spacing="3" fill="{c['muted']}">PUBLISHED RESEARCH</text>
<text class="m" x="968" y="46" text-anchor="end" font-size="11" letter-spacing="2" fill="{c['a1']}">6 PAPERS · ZENODO</text>
{''.join(rows)}"""
    defs = (
        f'<linearGradient id="pg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["a1"]}"/>'
        f'<stop offset="1" stop-color="{c["a2"]}"/></linearGradient>'
    )
    return svg(W, H, body, defs)


# --------------------------------------------------------------------------- books
def books(t):
    c = THEMES[t]
    cw, ch, gx = 484, 214, 32
    W, H = 1000, ch
    defs = ""
    parts = []
    specs = [
        dict(title="The Sleep Code", a="a2", b="a1", motif="moon", blurb=["Written by Deven Goyal.", "Published on Amazon."]),
        dict(title="Open When", a="a1", b="warm", motif="letter", blurb=["Written by Deven Goyal.", "Published on Amazon."]),
    ]
    for i, s in enumerate(specs):
        x = i * (cw + gx)
        ca, cb = c[s["a"]], c[s["b"]]
        defs += (
            f'<linearGradient id="bk{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{ca}"/><stop offset="1" stop-color="{cb}"/></linearGradient>'
        )
        if s["motif"] == "moon":
            motif = (
                f'<path d="M62 46a26 26 0 1 0 28 36a22 22 0 1 1-28-36z" fill="#fff" fill-opacity=".92"/>'
                + "".join(
                    f'<circle cx="{sx}" cy="{sy}" r="1.8" fill="#fff"><animate attributeName="opacity" values="1;.1;1" dur="{2 + k * .6}s" begin="-{k * .4}s" repeatCount="indefinite"/></circle>'
                    for k, (sx, sy) in enumerate([(30, 40), (96, 34), (110, 70), (36, 110), (100, 120), (70, 134)])
                )
            )
        else:
            motif = (
                '<rect x="32" y="52" width="80" height="56" rx="6" fill="#fff" fill-opacity=".92"/>'
                '<path d="M32 58l40 30l40-30" stroke="#0b1220" stroke-opacity=".55" stroke-width="3" stroke-linejoin="round"/>'
                '<circle cx="72" cy="88" r="7" fill="#fb7185"><animate attributeName="r" values="7;9;7" dur="2.4s" repeatCount="indefinite"/></circle>'
            )
        g = f"""
<rect x=".75" y=".75" width="{cw - 1.5}" height="{ch - 1.5}" rx="20" fill="{c['card']}" stroke="{c['border']}" stroke-width="1.5"/>
<g transform="translate(28,22)">
  <animateTransform attributeName="transform" type="translate" values="28 22;28 15;28 22" dur="5s" begin="-{i * 1.7}s" repeatCount="indefinite"/>
  <rect width="144" height="170" rx="10" fill="url(#bk{i})"/>
  <rect width="10" height="170" rx="5" fill="#000" fill-opacity=".16"/>
  <g transform="translate(6,0)">{motif}</g>
  <text class="s" x="77" y="156" text-anchor="middle" font-size="13.5" font-weight="800" fill="#fff" letter-spacing=".5">{esc(s['title']).upper()}</text>
</g>
<text class="m" x="204" y="62" font-size="11" letter-spacing="3" fill="{ca}">BOOK · {i + 1:02d}</text>
<text class="s" x="204" y="102" font-size="28" font-weight="800" fill="{c['text']}" letter-spacing="-.4">{esc(s['title'])}</text>
<text class="s" x="204" y="132" font-size="13.5" fill="{c['muted']}">{esc(s['blurb'][0])}</text>
<text class="s" x="204" y="152" font-size="13.5" fill="{c['muted']}">{esc(s['blurb'][1])}</text>
<text class="m" x="204" y="186" font-size="12" fill="{cb}">Available on Amazon ↗</text>"""
        parts.append(f'<g transform="translate({x},0)">{g}</g>')
    return svg(W, H, "".join(parts), defs)


# --------------------------------------------------------------------------- stack marquee
ROW1 = ["Python", "C++", "Java", "JavaScript", "React", "Node.js", "REST APIs", "MongoDB", "MySQL", "Git"]
ROW2 = ["Machine Learning", "Deep Learning", "Computer Vision", "NLP", "Generative AI", "TensorFlow", "Predictive Analytics", "Jupyter", "Azure", "AWS"]


def _row(c, items, y, reverse, speed=42):
    cols = [c["a1"], c["a2"], c["a3"], c["warm"], c["rose"]]
    x, pills = 0, []
    for i, lab in enumerate(items):
        w = int(len(lab) * 8.2 + 44)
        col = cols[i % len(cols)]
        pills.append(
            f'<g transform="translate({x},0)"><rect x=".75" y=".75" width="{w - 1.5}" height="38.5" rx="19.25" fill="{c["card"]}" stroke="{c["border"]}" stroke-width="1.5"/>'
            f'<circle cx="20" cy="20" r="4" fill="{col}"/>'
            f'<text class="s" x="34" y="25" font-size="14.5" font-weight="600" fill="{c["text"]}">{esc(lab)}</text></g>'
        )
        x += w + 14
    total = x
    group = "".join(pills)
    a, b = (-total, 0) if reverse else (0, -total)
    return (
        f'<g transform="translate(150,{y})"><g><animateTransform attributeName="transform" type="translate" from="{a} 0" to="{b} 0" dur="{total / speed:.1f}s" repeatCount="indefinite"/>'
        f'{group}<g transform="translate({total},0)">{group}</g><g transform="translate({-total},0)">{group}</g></g></g>'
    )


def stack(t):
    c = THEMES[t]
    W, H = 1000, 150
    defs = (
        f'<linearGradient id="em" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".06" stop-color="#fff"/>'
        f'<stop offset=".94" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="mq"><rect x="150" width="850" height="{H}" fill="url(#em)"/></mask>'
    )
    body = (
        f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="20" fill="{c["card2"]}" fill-opacity=".5" stroke="{c["border"]}" stroke-width="1.5"/>'
        f'<g mask="url(#mq)">{_row(c, ROW1, 22, False)}{_row(c, ROW2, 86, True, 38)}</g>'
        f'<text class="m" x="28" y="47" font-size="11" letter-spacing="2.5" fill="{c["a1"]}">BUILD</text>'
        f'<text class="m" x="28" y="111" font-size="11" letter-spacing="2.5" fill="{c["a2"]}">AI · CLOUD</text>'
    )
    return svg(W, H, body, defs)


# --------------------------------------------------------------------------- certifications
CERTS = [
    ("MICROSOFT", ["Azure Fundamentals"], "AZ-900", "a1"),
    ("NVIDIA", ["Rapid Application", "Development with LLMs"], "", "a3"),
    ("AWS ACADEMY", ["Cloud Foundations"], "Academy certificate", "warm"),
    ("AWS ACADEMY", ["Cloud Developing"], "Academy certificate", "a2"),
]


def certs(t):
    c = THEMES[t]
    cw, ch, gap = 235, 150, 20
    W, H = 1000, ch
    parts = []
    for i, (iss, lines, sub, ck) in enumerate(CERTS):
        x = i * (cw + gap)
        col = c[ck]
        base = 84 if len(lines) == 1 else 76
        title_svg = "".join(
            f'<text class="s" x="22" y="{base + k * 22}" font-size="17" font-weight="750" fill="{c["text"]}">{esc(l)}</text>' for k, l in enumerate(lines)
        )
        if sub:
            title_svg += f'<text class="s" x="22" y="{base + len(lines) * 22 + 2}" font-size="13.5" fill="{c["muted"]}">{esc(sub)}</text>'
        g = f"""
<rect x=".75" y=".75" width="{cw - 1.5}" height="{ch - 1.5}" rx="18" fill="{c['card']}" stroke="{c['border']}" stroke-width="1.5"/>
<text class="m" x="22" y="34" font-size="10.5" letter-spacing="2.5" fill="{col}">{iss}</text>
<g transform="translate({cw - 42},30)">
  <circle r="17" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-width="1.8"/>
  <circle r="22" stroke="{col}" stroke-opacity=".5" stroke-dasharray="3 6"><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="12s" repeatCount="indefinite"/></circle>
  <path d="M-7 0l5 5l9-10" stroke="{col}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g>
{title_svg}
<rect x="22" y="126" width="0" height="3" rx="1.5" fill="{col}"><animate attributeName="width" values="0;0;{cw - 44};{cw - 44}" keyTimes="0;.1;.4;1" dur="7s" begin="-{i}s" repeatCount="indefinite"/></rect>"""
        parts.append(f'<g transform="translate({x},0)">{fade_in(0.1 + i * 0.12, .5)}{g}</g>')
    return svg(W, H, "".join(parts))
