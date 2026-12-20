"""Hero card: ASCII portrait (from scripts/source/portrait-source.png) -> animated chess game -> loop.

Inspired by the portrait-chess idea, but fully original: the portrait is Deven's own photo and the
game is Morphy's "Opera Game" (1858). Everything is plain SVG + SMIL, so it animates on GitHub.
"""
import os

import chess
import numpy as np
from PIL import Image, ImageFilter

from theme import THEMES, MONO, esc, svg

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "source", "portrait-source.png")

W, H = 720, 760
COLS, ROWS = 96, 48
FS = 11.0
CELLW = 6.6
LH = 12.6
X0, Y0 = 43.0, 112.0
SQ = 62
BX, BY = (W - 8 * SQ) // 2, 128
T = 40.0  # full loop (seconds)

RAMP = " .`'^,:;-~+=*itI?#%&@"
PGN = ("e4 e5 Nf3 d6 d4 Bg4 dxe5 Bxf3 Qxf3 dxe5 Bc4 Nf6 Qb3 Qe7 Nc3 c6 Bg5 b5 Nxb5 cxb5 Bxb5+ Nbd7 "
       "O-O-O Rd8 Rxd7 Rxd7 Rd1 Qe6 Bxd7+ Nxd7 Qb8+ Nxb8 Rd8#").split()


def ascii_rows():
    im = Image.open(SRC).convert("RGB")
    im = im.resize((im.width * 4, im.height * 4), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))
    arr = np.asarray(im).astype(float)
    bg = np.array([14.0, 18.0, 28.0])
    dist = np.linalg.norm(arr - bg, axis=2)
    h, w = dist.shape
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = (150 - 58) * 4, (150 - 100) * 4
    outside = np.hypot(xx - cx, yy - cy) > 128 * 4
    cyan = (arr[:, :, 2] > 170) & (arr[:, :, 0] < 110) & (arr[:, :, 1] > 140)
    mask = (dist > 16) & ~outside & ~cyan
    lum = arr @ np.array([0.299, 0.587, 0.114])
    # histogram-equalise inside the subject so cap folds, glasses and face all read
    vals = lum[mask]
    order = np.argsort(vals)
    ranks = np.empty_like(order)
    ranks[order] = np.arange(len(vals))
    eq = np.zeros_like(lum)
    eq[mask] = ranks / len(vals)
    n = eq ** 1.15
    blur = np.asarray(Image.fromarray((n * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(10))).astype(float) / 255
    n = np.clip(n + 1.0 * (n - blur), 0, 1)
    val = np.where(mask, 0.14 + 0.86 * n, 0.0)
    val *= np.clip((h - yy) / (h * 0.14), 0, 1)  # dissolve the cropped bottom edge
    small = Image.fromarray((val * 255).astype("uint8")).resize((COLS, ROWS), Image.BOX)
    g = np.asarray(small).astype(float) / 255
    rows = []
    for r in range(ROWS):
        line = "".join(RAMP[min(len(RAMP) - 1, int(v * len(RAMP)))] if v > 0.03 else " " for v in g[r])
        rows.append(line.rstrip())
    return rows


def sq_xy(sq):
    f, r = chess.square_file(sq), chess.square_rank(sq)
    return BX + f * SQ, BY + (7 - r) * SQ


def plan_game():
    """Return pieces[{id,sym,color,start,keys:[(ply,from,to)],captured_ply}], plies[{san,from,to,num,white}]."""
    board = chess.Board()
    ids, pieces = {}, []
    for sq, p in board.piece_map().items():
        ids[sq] = len(pieces)
        pieces.append(dict(sym=p.symbol(), white=p.color, start=sq, moves=[], cap=None))
    plies = []
    for n, san in enumerate(PGN):
        mv = board.parse_san(san)
        mover_white = board.turn
        num = board.fullmove_number
        pid = ids.pop(mv.from_square)
        if board.is_castling(mv):
            rook_from = chess.square(7 if board.is_kingside_castling(mv) else 0, chess.square_rank(mv.from_square))
            rook_to = chess.square(5 if board.is_kingside_castling(mv) else 3, chess.square_rank(mv.from_square))
            rid = ids.pop(rook_from)
            pieces[rid]["moves"].append((n, rook_from, rook_to))
            ids[rook_to] = rid
        if board.is_capture(mv):
            cid = ids.pop(mv.to_square)
            pieces[cid]["cap"] = n
        pieces[pid]["moves"].append((n, mv.from_square, mv.to_square))
        ids[mv.to_square] = pid
        plies.append(dict(san=san, a=mv.from_square, b=mv.to_square, num=num, white=mover_white))
        board.push(mv)
    return pieces, plies


def hero(t):
    c = THEMES[t]
    rows = ascii_rows()
    pieces, plies = plan_game()
    N = len(plies)

    # ---- timeline (seconds)
    t_reveal0, t_reveal1 = 0.8, 4.0
    t_port_out0, t_port_out1 = 15.0, 16.2
    t_board_in0, t_board_in1 = 16.0, 17.4
    t_play0 = 18.2
    per = 0.46
    t_play1 = t_play0 + N * per
    t_mate = t_play1 + 0.2
    t_board_out0, t_board_out1 = 38.0, 39.3

    def K(*times):
        return ";".join(f"{x / T:.5f}" for x in times)

    # ---- portrait layer
    prows = []
    for r, line in enumerate(rows):
        if not line.strip():
            continue
        y = Y0 + r * LH
        prows.append(
            f'<text class="m" x="{X0}" y="{y:.1f}" font-size="{FS}" textLength="{len(line) * CELLW:.1f}" '
            f'lengthAdjust="spacing" xml:space="preserve">{esc(line)}</text>'
        )
    ph = ROWS * LH + 14
    portrait = f"""
<g id="portrait">
  <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{K(0, 0.2, 0.8, t_port_out0, t_port_out1, T)}" dur="{T}s" repeatCount="indefinite"/>
  <g clip-path="url(#reveal)" fill="url(#pg)">{''.join(prows)}</g>
  <rect x="{X0 - 6}" y="{Y0 - 14}" width="{COLS * CELLW + 12}" height="3" fill="{c['a1']}" opacity="0">
    <animate attributeName="y" values="{Y0 - 14};{Y0 - 14};{Y0 - 14 + ph};{Y0 - 14 + ph}" keyTimes="{K(0, t_reveal0, t_reveal1, T)}" dur="{T}s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;0;.9;.9;0;0" keyTimes="{K(0, t_reveal0, t_reveal0 + .2, t_reveal1 - .1, t_reveal1 + .1, T)}" dur="{T}s" repeatCount="indefinite"/></rect>
</g>"""
    reveal = (
        f'<clipPath id="reveal"><rect x="0" y="{Y0 - 14}" width="{W}" height="0">'
        f'<animate attributeName="height" values="0;0;{ph};{ph}" keyTimes="{K(0, t_reveal0, t_reveal1, T)}" dur="{T}s" repeatCount="indefinite"/></rect></clipPath>'
    )

    # ---- board layer
    squares, coords = [], []
    for r in range(8):
        for f in range(8):
            light = (r + f) % 2 == 0
            squares.append(
                f'<rect x="{BX + f * SQ}" y="{BY + r * SQ}" width="{SQ}" height="{SQ}" fill="{c["sq_light"] if light else c["sq_dark"]}"/>'
            )
    for i in range(8):
        coords.append(f'<text class="m" x="{BX + i * SQ + SQ / 2}" y="{BY + 8 * SQ + 16}" text-anchor="middle" font-size="10.5" fill="{c["muted"]}">{"abcdefgh"[i]}</text>')
        coords.append(f'<text class="m" x="{BX - 12}" y="{BY + i * SQ + SQ / 2 + 4}" text-anchor="middle" font-size="10.5" fill="{c["muted"]}">{8 - i}</text>')

    # last-move highlights
    hl = []
    for n, p in enumerate(plies):
        t0 = t_play0 + n * per
        ax, ay = sq_xy(p["a"])
        bx, by = sq_xy(p["b"])
        ks = K(0, t0, t0 + 0.05, t0 + per - 0.02, t0 + per, T)
        vals = "0;0;.55;.55;0;0" if n < N - 1 else "0;0;.55;.55;.55;.55"
        col = c["a1"] if p["white"] else c["a2"]
        for (x, y) in ((ax, ay), (bx, by)):
            hl.append(
                f'<rect x="{x}" y="{y}" width="{SQ}" height="{SQ}" fill="{col}" opacity="0">'
                f'<animate attributeName="opacity" values="{vals}" keyTimes="{ks}" dur="{T}s" repeatCount="indefinite"/></rect>'
            )

    # pieces
    pcs = []
    r_disc = SQ * 0.36
    for pc in pieces:
        sx, sy = sq_xy(pc["start"])
        kt_list = [(0.0, sx, sy)]
        cx_, cy_ = sx, sy
        for (n, a, b) in pc["moves"]:
            t0 = t_play0 + n * per
            kt_list.append((t0, cx_, cy_))
            nx, ny = sq_xy(b)
            kt_list.append((t0 + per * 0.7, nx, ny))
            cx_, cy_ = nx, ny
        kt_list.append((T, cx_, cy_))
        # keyTimes must be non-decreasing
        vals = ";".join(f"{x:.0f} {y:.0f}" for _, x, y in kt_list)
        ks = K(*[tt for tt, _, _ in kt_list])
        white = pc["white"]
        disc = c["wdisc"] if white else c["bdisc"]
        txt = c["wdisc_text"] if white else c["bdisc_text"]
        ring = c["a1"] if white else c["a2"]
        letter = pc["sym"].upper()
        cap = ""
        if pc["cap"] is not None:
            tc = t_play0 + pc["cap"] * per + per * 0.6
            cap = (
                f'<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="{K(0, tc, tc + 0.25, T - 0.01, T)}" dur="{T}s" repeatCount="indefinite"/>'
            )
        pcs.append(
            f'<g transform="translate({sx} {sy})">'
            f'<animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{ks}" dur="{T}s" repeatCount="indefinite"/>'
            f'{cap}'
            f'<circle cx="{SQ / 2}" cy="{SQ / 2}" r="{r_disc:.1f}" fill="{disc}" stroke="{ring}" stroke-width="2"/>'
            f'<text class="m" x="{SQ / 2}" y="{SQ / 2 + 6.5}" text-anchor="middle" font-size="19" font-weight="800" fill="{txt}">{letter}</text></g>'
        )

    # move captions
    caps = []
    for n, p in enumerate(plies):
        t0 = t_play0 + n * per
        t1 = t0 + per if n < N - 1 else t_mate + 1.0
        ks = K(0, t0, t0 + 0.04, t1 - 0.02, t1, T)
        mark = f'{p["num"]}.' if p["white"] else f'{p["num"]}...'
        label = f'{mark} {p["san"]}'
        caps.append(
            f'<text class="m" x="{W / 2}" y="{BY + 8 * SQ + 52}" text-anchor="middle" font-size="19" font-weight="700" fill="{c["text"]}" opacity="0">'
            f'{esc(label)}<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{ks}" dur="{T}s" repeatCount="indefinite"/></text>'
        )
    mate_x, mate_y = sq_xy(chess.D8)
    mate = (
        f'<rect x="{mate_x}" y="{mate_y}" width="{SQ}" height="{SQ}" fill="{c["rose"]}" opacity="0">'
        f'<animate attributeName="opacity" values="0;0;.0;.7;.25;.7;.25;.7;.7" keyTimes="{K(0, t_mate - .1, t_mate, t_mate + .15, t_mate + .55, t_mate + 1.0, t_mate + 1.4, t_mate + 1.8, T)}" dur="{T}s" repeatCount="indefinite"/></rect>'
    )
    # checkmate is on the black king at e8 -> find the actual square
    b = chess.Board()
    for s in PGN:
        b.push_san(s)
    ksq = b.king(chess.BLACK)
    kx, ky = sq_xy(ksq)
    mate = mate.replace(f'x="{mate_x}" y="{mate_y}"', f'x="{kx}" y="{ky}"')
    mate_txt = (
        f'<text class="m" x="{W / 2}" y="{BY + 8 * SQ + 52}" text-anchor="middle" font-size="19" font-weight="800" fill="{c["rose"]}" opacity="0">'
        f'Checkmate · 1–0<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{K(0, t_mate + 1.0, t_mate + 1.2, t_board_out0, t_board_out1, T)}" dur="{T}s" repeatCount="indefinite"/></text>'
    )
    # the last SAN caption (Rd8#) should hand over to the checkmate text
    board_layer = f"""
<g id="chess">
  <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{K(0, t_board_in0, t_board_in1, t_board_out0, t_board_out1, T)}" dur="{T}s" repeatCount="indefinite"/>
  <rect x="{BX - 2}" y="{BY - 2}" width="{8 * SQ + 4}" height="{8 * SQ + 4}" rx="6" fill="none" stroke="{c['border']}" stroke-width="2"/>
  <g>{''.join(squares)}</g>
  {''.join(hl)}{mate}
  <g>{''.join(coords)}</g>
  {''.join(pcs)}
  {''.join(caps)}{mate_txt}
</g>"""

    # titles (swap between the two phases)
    def title(txt, sub, a, b, c_, d):
        return (
            f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{K(0, a, b, c_, d, T)}" dur="{T}s" repeatCount="indefinite"/>'
            f'<text class="m" x="{W / 2}" y="82" text-anchor="middle" font-size="13" letter-spacing="3" fill="{c["a1"]}">{esc(txt)}</text>'
            f'<text class="m" x="{W / 2}" y="100" text-anchor="middle" font-size="11" fill="{c["muted"]}">{esc(sub)}</text></g>'
        )

    t1_ = title("PORTRAIT.EXE  ·  RENDERING", "deven goyal — ascii render of a single frame", 0.2, 0.8, t_port_out0, t_port_out1)
    t2_ = title("GAMBIT.EXE  ·  THE OPERA GAME", "Morphy vs. Duke of Brunswick & Count Isouard · Paris, 1858", t_board_in0, t_board_in1, t_board_out0, t_board_out1)

    defs = f"""
<linearGradient id="pg" gradientUnits="userSpaceOnUse" x1="0" y1="{Y0}" x2="{W}" y2="{Y0 + ROWS * LH}">
  <stop offset="0" stop-color="{c['a1']}"/><stop offset=".55" stop-color="{c['a2']}"/><stop offset="1" stop-color="{c['a3']}"/></linearGradient>
{reveal}
<clipPath id="hc"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<radialGradient id="hg" cx=".5" cy=".42" r=".6"><stop offset="0" stop-color="{c['a2']}" stop-opacity=".10"/><stop offset="1" stop-color="{c['a2']}" stop-opacity="0"/></radialGradient>
"""
    body = f"""
<g clip-path="url(#hc)">
  <rect width="{W}" height="{H}" fill="{c['card']}"/>
  <rect width="{W}" height="{H}" fill="url(#hg)"/>
  <rect y="0" width="{W}" height="3" fill="{c['a1']}" opacity=".8"/>
</g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="22" stroke="{c['border']}" stroke-width="1.5"/>
<circle cx="30" cy="30" r="6" fill="#ff5f57"/><circle cx="52" cy="30" r="6" fill="#febc2e"/><circle cx="74" cy="30" r="6" fill="#28c840"/>
<text class="m" x="{W - 30}" y="34" text-anchor="end" font-size="11.5" fill="{c['muted']}">neural-nexus / hero.svg</text>
{t1_}{t2_}
{portrait}
{board_layer}
<text class="m" x="{W / 2}" y="{H - 22}" text-anchor="middle" font-size="11" letter-spacing="2" fill="{c['muted']}">{{ patents: 43 · hackathons: 38 · books: 2 }}</text>
"""
    return svg(W, H, body, defs)
