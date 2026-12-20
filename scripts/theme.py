"""Shared palettes + tiny SVG helpers used by every generator in this repo."""
from html import escape

# Two palettes. README uses <picture> so GitHub swaps them with the viewer's theme.
THEMES = {
    "dark": dict(
        bg="#0d1117", card="#111827", card2="#172033", border="#2a3649",
        text="#e6edf3", muted="#8b98a9", a1="#22d3ee", a2="#a78bfa", a3="#34d399",
        warm="#fbbf24", rose="#fb7185", grid="#1f2a3b", on_accent="#06101c",
        wdisc="#e6edf3", wdisc_text="#0b1220", bdisc="#0b1220", bdisc_text="#cbd5e1",
        sq_light="#1a2436", sq_dark="#0f1623",
    ),
    "light": dict(
        bg="#ffffff", card="#f6f8fa", card2="#eaeef2", border="#d0d7de",
        text="#1f2328", muted="#59636e", a1="#0e7490", a2="#6d28d9", a3="#047857",
        warm="#b45309", rose="#be123c", grid="#e3e8ee", on_accent="#ffffff",
        wdisc="#ffffff", wdisc_text="#1f2328", bdisc="#1f2328", bdisc_text="#f6f8fa",
        sq_light="#edf1f5", sq_dark="#cdd6e0",
    ),
}

SANS = "-apple-system,'Segoe UI','Helvetica Neue',Arial,'Noto Sans',sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,'DejaVu Sans Mono',monospace"


def esc(s):
    return escape(str(s), quote=True)


def svg(w, h, body, defs="", css=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" fill="none">\n<defs>\n{defs}\n<style>\n'
        f'.s{{font-family:{SANS}}}.m{{font-family:{MONO}}}{css}\n</style>\n</defs>\n{body}\n</svg>\n'
    )


def kt(values):
    """keyTimes string, 6 decimals."""
    return ";".join(f"{v:.5f}".rstrip("0").rstrip(".") if v not in (0, 1) else str(int(v)) for v in values)


def loop_fade(T, fade_in=0.4, fade_out=0.8):
    """<animate> that fades a group in at loop start and out at the end (hides loop resets)."""
    return (
        f'<animate attributeName="opacity" values="0;1;1;0;0" '
        f'keyTimes="0;{fade_in / T:.5f};{(T - fade_out) / T:.5f};{(T - 0.05) / T:.5f};1" '
        f'dur="{T}s" repeatCount="indefinite"/>'
    )


def reveal_rect(idx, x, y, w, h, t0, t1, T):
    """clipPath whose rect grows from 0 -> w between t0 and t1 (looping, reset hidden by loop_fade)."""
    a = (
        f'<animate attributeName="width" values="0;0;{w};{w}" '
        f'keyTimes="0;{t0 / T:.5f};{t1 / T:.5f};1" dur="{T}s" repeatCount="indefinite"/>'
    )
    return f'<clipPath id="rv{idx}"><rect x="{x}" y="{y}" width="0" height="{h}">{a}</rect></clipPath>'


def pill_width(label, size=13, pad=44, k=0.6):
    return int(len(label) * size * k + pad)
