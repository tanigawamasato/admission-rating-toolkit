"""Visual layer of the Admission Rating Toolkit: design tokens, stylesheet, chart theme.

The system joins two traditions.
- Japan: the Digital Agency Design System (accessibility first, JIS X 8341-3:2016, WCAG 2.2), the Noto type family it
  is built on, traditional colour names, and a kumiko lattice (asanoha) as the only ornament.
- MIT: the core colours MIT red (RGB 117/0/20) and silver gray, flush-left Swiss typography with a strong scale.
MIT red sits next to the Japanese 臙脂 (enji) and the vermilion of a hanko seal, which is where the two meet.
No gradients, no glow: flat colour, hairline rules, generous space (間, ma)."""
import base64
import math
import pathlib

import streamlit as st

ROOT = pathlib.Path(__file__).parent

# Design tokens
SUMI = "#1A1A1C"     # 墨 ink: text
MIT_RED = "#750014"  # MIT red, close to 臙脂 enji: primary accent
SHU = "#C1272D"      # 朱 vermilion: flags and warnings
AI = "#165E83"       # 藍 indigo: data, links
GIN = "#8B9199"      # silver gray: rules
SHIRO = "#FFFFFF"    # working surface
NERI = "#F4F4F2"     # 白練 page
KIN = "#A7803A"      # muted gold: third data series
PAL = [AI, SHU, KIN, MIT_RED, "#5F8A6B", GIN]
SANS = "'Noto Sans', 'Segoe UI', Arial, sans-serif"
MONO = "'Noto Sans Mono', 'Courier New', monospace"


@st.cache_resource
def b64(name):
    p = ROOT / "assets" / name
    if not p.exists():
        p = ROOT / name
    return base64.b64encode(p.read_bytes()).decode()


@st.cache_resource
def kumiko_tile(a=28.0, color="#CDD1D6"):
    """Asanoha (hemp leaf) kumiko lattice as a seamless SVG tile: every triangle of a triangular lattice is joined
    from its corners to its centre. Returned as a data URI, so the page needs no image file."""
    h = a * math.sqrt(3) / 2
    W, H = a, 2 * h
    segs = []
    for row in range(-1, 3):
        for col in range(-2, 3):
            ox = col * a + (a / 2 if row % 2 else 0)
            oy = row * h
            for tri in (((ox, oy), (ox + a, oy), (ox + a / 2, oy + h)), ((ox + a / 2, oy + h), (ox + a, oy), (ox + 1.5 * a, oy + h))):
                cx = sum(p[0] for p in tri) / 3; cy = sum(p[1] for p in tri) / 3
                for i in range(3):
                    p, q = tri[i], tri[(i + 1) % 3]
                    segs.append((p, q)); segs.append((p, (cx, cy)))
    d = "".join(f"M{p[0]:.2f} {p[1]:.2f}L{q[0]:.2f} {q[1]:.2f}" for p, q in segs)
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' width='{W:.2f}' height='{H:.2f}' viewBox='0 0 {W:.2f} {H:.2f}'><path d='{d}' fill='none' stroke='{color}' stroke-width='0.6'/></svg>"
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode(), W, H


def stylesheet():
    tile, tw, th = kumiko_tile()
    st.html(f"""<style>
:root {{ --sumi:{SUMI}; --red:{MIT_RED}; --shu:{SHU}; --ai:{AI}; --gin:{GIN}; --neri:{NERI}; }}
html, body, [class*="css"], .stMarkdown, p, li, label, input, textarea, button, select {{ font-family: {SANS}; }}
html, body {{ color: var(--sumi); }}
p, li {{ line-height: 1.75; }}
h1, h2, h3 {{ font-family: {SANS} !important; color: var(--sumi); font-weight: 700 !important; letter-spacing: -.015em; }}
h2, h3 {{ font-size: 1.5rem !important; margin-top: 2.4rem; padding-top: .9rem; border-top: 2px solid var(--sumi); }}

/* page: kumiko lattice, flat, no gradients */
[data-testid="stAppViewContainer"] {{ background-color: var(--neri); background-image: url("{tile}"); background-size: {tw:.2f}px {th:.2f}px; }}
header[data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {{ display: none; }}
[data-testid="stHeaderActionElements"] a {{ display: none !important; }}
.block-container {{ max-width: 1200px; margin: 2.4rem auto 3rem auto; padding: 0 3.2rem 2.4rem 3.2rem !important; background: #FFFFFF; border-top: 10px solid var(--red); }}

/* masthead */
.st-key-mast {{ padding: 1.6rem 0 1.2rem 0; border-bottom: 1px solid var(--gin); gap: 1rem; }}
.st-key-brand {{ gap: 1rem !important; }}
.st-key-brand img {{ width: 52px; height: 52px; display: block; }}
.st-key-brand [data-testid="stPageLink"] a {{ padding: 0; background: transparent !important; }}
.st-key-brand [data-testid="stPageLink"] a p {{ font-size: 1.35rem; font-weight: 700; color: var(--sumi); line-height: 1.2; letter-spacing: -.01em; }}
.st-key-brand .ar-kick {{ font-size: .9rem; color: #5A5F66; margin-top: .1rem; }}
.st-key-tools {{ gap: 1.2rem !important; }}
.st-key-mast [data-testid="stButtonGroup"] button {{ border-radius: 0; min-height: 2.4rem; }}

/* index */
.st-key-nav {{ padding: .9rem 0 .9rem 0; border-bottom: 1px solid var(--gin); gap: .3rem !important; }}
.st-key-nav [class*="st-key-row"] {{ gap: .1rem .6rem !important; flex-wrap: nowrap; }}
.st-key-nav [class*="links"] {{ gap: .1rem .15rem !important; flex-wrap: wrap; }}
.ar-lead {{ font-family: {MONO}; white-space: pre; color: #5A5F66; font-size: .9rem; padding-top: .35rem; }}
.st-key-nav [data-testid="stPageLink"] a {{ border-radius: 0; padding: .25rem .6rem; background: transparent; border-bottom: 3px solid transparent; }}
.st-key-nav [data-testid="stPageLink"] a p {{ font-size: 1rem; color: var(--sumi); white-space: nowrap; }}
.st-key-nav [data-testid="stPageLink"] a:hover {{ border-bottom-color: var(--gin); }}
a:focus-visible, button:focus-visible, input:focus-visible {{ outline: 3px solid #F5A623 !important; outline-offset: 2px; }}

/* overview */
.ar-hero {{ padding: 3rem 0 .6rem 0; }}
.ar-hero h1 {{ font-size: clamp(2.3rem, 5vw, 4.2rem) !important; line-height: 1.04; margin: 0 0 1.3rem 0; max-width: 16ch; letter-spacing: -.035em; }}
.ar-hero p {{ font-size: 1.15rem; line-height: 1.75; max-width: 64ch; margin: 0; }}
.ar-hero p.ar-doi {{ font-size: 1rem; margin-top: 1rem; padding-left: .8rem; border-left: 4px solid var(--red); }}
.ar-hero p.ar-doi a {{ color: var(--ai); font-family: {MONO}; }}
.st-key-tiles {{ gap: 0 !important; border-top: 2px solid var(--sumi); margin-top: .6rem; }}
.st-key-tiles [data-testid="stHorizontalBlock"] {{ align-items: stretch; }}
.st-key-tiles [data-testid="stColumn"] > [data-testid="stVerticalBlock"],
.st-key-tiles [data-testid="stColumn"] [data-testid="stLayoutWrapper"] {{ height: 100%; }}
.st-key-tiles [class*="st-key-tile"] {{ padding: 1.2rem 1.3rem 1.4rem 1.3rem; border-right: 1px solid var(--gin); border-bottom: 1px solid var(--gin); height: 100%; gap: .6rem; }}
.st-key-tiles [class*="st-key-tile"] > div:first-child {{ flex-grow: 1; }}
.st-key-tiles [data-testid="stColumn"]:last-child [class*="st-key-tile"] {{ border-right: 0; }}
.ar-tile-h {{ font-size: 1.2rem; font-weight: 700; line-height: 1.3; margin: 0; overflow-wrap: anywhere; hyphens: auto; }}
.ar-tile-p {{ font-size: 1rem; color: #3D4147; margin: 0; min-height: 5.2em; }}
.ar-note {{ border-left: 4px solid var(--ai); padding: .8rem 1.2rem; font-size: 1.02rem; margin: 1.6rem 0; background: #F2F6F9; max-width: 78ch; }}
.pr {{ display: grid; grid-template-columns: 2.5ch 1fr; gap: .2rem 1.2ch; padding: .75rem 0; border-bottom: 1px solid #DDE0E3; font-size: 1.05rem; max-width: 80ch; }}
.quote {{ font-size: 1.1rem; line-height: 1.75; margin: 2rem 0 .3rem 0; max-width: 72ch; padding-left: 1.2rem; border-left: 4px solid var(--red); }}
.by {{ font-size: .92rem; color: #5A5F66; margin-bottom: 1.4rem; padding-left: 1.2rem; }}

/* page head */
.ar-grp {{ font-family: {MONO}; color: #5A5F66; font-size: .9rem; padding-top: 2.4rem; margin-bottom: -1.6rem; }}
h1 {{ font-size: clamp(1.9rem, 3.8vw, 2.9rem) !important; line-height: 1.12; letter-spacing: -.025em; }}

/* footer */
.ar-foot {{ margin-top: 3rem; padding-top: 1rem; border-top: 1px solid var(--gin); font-size: .9rem; color: #5A5F66; line-height: 1.7; }}
.ar-foot a {{ color: var(--ai); }}

/* widgets: square, flat, printed */
.ev {{ background: #FAFAF8; border: 1px solid #DDE0E3; border-left: 3px solid {KIN}; padding: .5rem .8rem; font-size: .95rem; margin: .2rem 0; }}
div[data-testid="stMetric"] {{ background: #FFFFFF; border: 1px solid var(--gin); border-top: 4px solid var(--sumi); padding: .8rem 1rem; border-radius: 0; }}
div[data-testid="stMetricValue"] {{ font-family: {MONO}; color: var(--sumi); font-weight: 600; }}
.stButton button, .stDownloadButton button {{ border-radius: 0; border: 2px solid var(--sumi); color: var(--sumi); background: #FFFFFF; font-weight: 600; min-height: 2.75rem; }}
.stButton button:hover, .stDownloadButton button:hover {{ background: var(--sumi); color: #FFFFFF; border-color: var(--sumi); }}
.stButton button[kind="primary"], .stDownloadButton button[kind="primary"] {{ background: var(--red); border-color: var(--red); color: #FFFFFF; }}
.stButton button[kind="primary"]:hover, .stDownloadButton button[kind="primary"]:hover {{ background: var(--sumi); border-color: var(--sumi); }}
[data-testid="stFileUploaderDropzone"] {{ background: #FAFAF8; border: 1px dashed var(--gin); border-radius: 0; }}
[data-testid="stAlert"] {{ border-radius: 0; }}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {{ font-size: .95rem; line-height: 1.65; color: #3D4147 !important; }}

/* hints: a game-style tooltip, ink card with an MIT red edge */
[data-testid="stTooltipIcon"] svg, [data-testid="stTooltipHoverTarget"] svg {{ color: var(--red) !important; }}
[data-baseweb="tooltip"] > div, [data-testid="stTooltipContent"] {{ background: var(--sumi) !important; color: #FFFFFF !important; border-left: 4px solid var(--red); border-radius: 0 !important; max-width: 26rem; }}
[data-testid="stTooltipContent"] p, [data-baseweb="tooltip"] p {{ color: #FFFFFF !important; font-size: .95rem !important; line-height: 1.6; }}

/* tablet */
@media (max-width: 1024px) {{
  .block-container {{ margin: 1.2rem; padding: 0 1.8rem 2rem 1.8rem !important; }}
  .st-key-tiles [data-testid="stHorizontalBlock"] {{ flex-wrap: wrap !important; }}
  .st-key-tiles [data-testid="stColumn"] {{ flex: 1 1 calc(50% - 1px) !important; min-width: calc(50% - 1px) !important; }}
}}
/* phone */
@media (max-width: 680px) {{
  .block-container {{ margin: 0; padding: 0 1.1rem 2rem 1.1rem !important; }}
  .st-key-nav [class*="st-key-row"] {{ flex-wrap: wrap !important; }}
  .st-key-nav [class*="st-key-row"] > div:first-child {{ width: 100% !important; }}
  .ar-lead {{ white-space: normal; }}
  .ar-lead .dots {{ display: none; }}
  .st-key-nav [data-testid="stPageLink"] a p {{ white-space: normal; }}
  .st-key-brand img {{ width: 42px; height: 42px; }}
  .st-key-brand [data-testid="stPageLink"] a p {{ font-size: 1.1rem; }}
  .ar-tile-p {{ min-height: 0; }}
}}
</style>""")


def mark_active(href):
    """Streamlit gives the current page link no stable attribute, so the mark is set by its address."""
    st.html(f"""<style>
.st-key-nav a[href="{href}"] {{ border-bottom-color: {MIT_RED} !important; }}
.st-key-nav a[href="{href}"] p {{ font-weight: 700; }}
</style>""")


def leader(label, width):
    """A label followed by dot leaders up to a fixed number of characters (monospace)."""
    return f"<div class='ar-lead'>{label}<span class='dots'> {'.' * max(2, width - len(label))}</span></div>"


def chart(c, h=None):
    c = c.properties(background="transparent").configure_view(stroke=None) \
        .configure_axis(labelFont="Noto Sans", titleFont="Noto Sans", labelColor=SUMI, titleColor=SUMI, labelFontSize=13, titleFontSize=13,
                        gridColor="#E3E5E8", domainColor="#5A5F66") \
        .configure_legend(labelFont="Noto Sans", titleFont="Noto Sans", labelFontSize=13, labelLimit=0, orient="bottom", columns=2) \
        .configure_title(font="Noto Sans", color=SUMI, anchor="start", fontWeight=700, fontSize=16)
    st.altair_chart(c, width="stretch", **({"height": h} if h else {}))
