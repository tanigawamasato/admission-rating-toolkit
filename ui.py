"""Visual layer of the Admission Rating Toolkit: design tokens, stylesheet, masthead hero and chart theme.
No calculations here; the hero reads the demonstration library from engine.py."""
import base64
import pathlib

import numpy as np
import streamlit as st

import engine as E

ROOT = pathlib.Path(__file__).parent

# Design tokens (traditional Japanese colour names)
SUMI = "#1F2330"   # ink: body text
KON = "#1B2A52"    # navy: headings, primary actions
AI = "#165E83"     # indigo: data
SHU = "#C8402C"    # vermilion: boundary, flags, the seal
PAPER = "#F2F3EF"  # page
SHEET = "#FFFFFF"  # working surface
NEZUMI = "#CBD1D6" # rules
KIN = "#A7803A"    # muted gold: third series in charts
PAL = [AI, SHU, KIN, KON, "#5F8A6B", "#8A8F86"]


@st.cache_resource
def b64(name):
    p = ROOT / "assets" / name
    if not p.exists():
        p = ROOT / name
    return base64.b64encode(p.read_bytes()).decode()


@st.cache_resource
def font_css():
    p = ROOT / "static" / "fonts.css"
    return p.read_text() if p.exists() else ""


SERIF = "'Literata', 'Noto Serif', Georgia, serif"
SANS = "'Golos Text', 'Noto Sans', 'DejaVu Sans', Arial, sans-serif"


def stylesheet():
    st.html(f"""<style>
{font_css()}
:root {{ --sumi:{SUMI}; --kon:{KON}; --ai:{AI}; --shu:{SHU}; --paper:{PAPER}; --sheet:{SHEET}; --rule:{NEZUMI}; }}
html, body, [class*="css"], .stMarkdown, p, li, label, input, textarea, button {{ font-family: {SANS}; }}
html, body {{ font-size: 16px; line-height: 1.6; color: var(--sumi); }}
h1, h2, h3, .ar-title, .ar-head h1 {{ font-family: {SERIF} !important; color: var(--kon); font-weight: 600; letter-spacing: -.01em; }}
h2, h3 {{ font-size: 1.45rem !important; border-bottom: 1px solid var(--rule); padding-bottom: .3rem; margin-top: 1.8rem; }}

/* page: graph paper of a rating sheet */
[data-testid="stAppViewContainer"] {{ background-color: var(--paper);
  background-image: linear-gradient(rgba(22,94,131,.07) 1px, transparent 1px), linear-gradient(90deg, rgba(22,94,131,.07) 1px, transparent 1px);
  background-size: 24px 24px; }}
header[data-testid="stHeader"] {{ display: none; }}
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {{ display: none; }}
.block-container {{ max-width: 1180px; padding: 0 2.5rem 3rem 2.5rem !important; margin-top: 1.5rem; background: var(--sheet);
  border: 1px solid var(--rule); border-top: 6px solid var(--kon); }}

/* masthead */
.st-key-mast {{ padding: 1.1rem 0 .7rem 0; border-bottom: 1px solid var(--rule); }}
.ar-brand {{ display: flex; align-items: center; gap: .8rem; }}
.ar-brand img {{ width: 40px; height: 40px; }}
.ar-brand b {{ font-family: {SERIF}; font-size: 1.08rem; font-weight: 600; color: var(--kon); line-height: 1.2; }}
.ar-brand span {{ display: block; font-size: .8rem; color: #5B6170; font-style: italic; font-family: {SERIF}; }}
.st-key-mast [data-testid="stButtonGroup"] button {{ border-radius: 0; font-size: .82rem; min-height: 2rem; padding: 0 .7rem; }}

/* index: a measuring scale; each link is a mark on it */
.st-key-nav {{ gap: 0 1.4rem !important; flex-wrap: wrap; padding: .15rem 0 0 0; margin-bottom: .4rem; position: relative;
  background-image: repeating-linear-gradient(90deg, var(--rule) 0 1px, transparent 1px 12px),
                    repeating-linear-gradient(90deg, #9AA3AB 0 1px, transparent 1px 60px);
  background-size: 100% 6px, 100% 11px; background-position: left bottom, left bottom; background-repeat: no-repeat; padding-bottom: 14px; }}
.st-key-nav [class*='st-key-grp'] {{ gap: 0 !important; flex-wrap: nowrap; align-items: center; }}
.st-key-nav .ar-grp {{ font-family: {SERIF}; font-style: italic; color: #6B7180; font-size: .86rem; padding: 0 .35rem 0 0; white-space: nowrap; line-height: 1; }}
.st-key-nav [data-testid='stMarkdownContainer'] {{ margin: 0; }}
.st-key-nav [data-testid="stPageLink"] a {{ border-radius: 0; padding: .3rem .45rem; background: transparent; position: relative; }}
.st-key-nav [data-testid="stPageLink"] a p {{ font-size: .86rem; white-space: nowrap; color: var(--sumi); }}
.st-key-nav [data-testid="stPageLink"] a:hover {{ background: rgba(22,94,131,.07); }}
.st-key-nav [data-testid="stPageLink"] a:focus-visible {{ outline: 2px solid var(--ai); outline-offset: 1px; }}

/* hero */
.ar-hero {{ padding: 2.4rem 0 .6rem 0; }}
.ar-hero .ar-kicker {{ font-family: {SERIF}; font-style: italic; color: #5B6170; font-size: 1rem; margin: 0 0 .4rem 0; }}
.ar-hero .ar-title {{ font-size: clamp(2.4rem, 5.4vw, 4.4rem); line-height: 1.02; margin: 0 0 1.1rem 0; max-width: 14ch; letter-spacing: -.025em; }}
.ar-hero .ar-lead {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 2.5rem; align-items: end; }}
.ar-hero .ar-lead p {{ font-size: 1.04rem; line-height: 1.65; max-width: 60ch; margin: 0; }}
.ar-hero figure {{ margin: 1.6rem 0 0 0; }}
.ar-hero figcaption {{ font-size: .84rem; color: #5B6170; max-width: 70ch; margin-top: .35rem; }}
.ar-hero svg {{ width: 100%; height: auto; display: block; overflow: visible; }}
.ar-hero .dot {{ animation: ar-drop .45s cubic-bezier(.2,.8,.3,1) both; animation-delay: calc(var(--i) * 9ms); }}
.ar-hero .bolt {{ stroke-dasharray: 600; stroke-dashoffset: 600; animation: ar-bolt .5s ease-out 1.1s forwards; }}
.ar-hero .bolt-glow {{ opacity: 0; animation: ar-flash .9s ease-out 1.1s forwards; }}
@keyframes ar-drop {{ from {{ transform: translateY(-36px); opacity: 0; }} to {{ transform: none; opacity: 1; }} }}
@keyframes ar-bolt {{ to {{ stroke-dashoffset: 0; }} }}
@keyframes ar-flash {{ 0% {{ opacity: 0; }} 25% {{ opacity: .55; }} 100% {{ opacity: .12; }} }}
@media (prefers-reduced-motion: reduce) {{ .ar-hero .dot, .ar-hero .bolt, .ar-hero .bolt-glow {{ animation: none; stroke-dashoffset: 0; opacity: 1; }} .ar-hero .bolt-glow {{ opacity: .12; }} }}

/* overview blocks */
.ar-steps {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); border-top: 2px solid var(--kon); margin: .6rem 0 1.2rem 0; }}
.ar-steps div {{ padding: .9rem 1.2rem 1rem 0; }}
.ar-steps div + div {{ padding-left: 1.2rem; border-left: 1px solid var(--rule); }}
.ar-steps b {{ display: block; font-family: {SERIF}; font-size: 1.9rem; color: var(--ai); line-height: 1; margin-bottom: .45rem; font-weight: 500; }}
.ar-steps p {{ margin: 0; font-size: .95rem; }}
.ar-note {{ border-left: 3px solid var(--ai); padding: .6rem 1rem; background: rgba(22,94,131,.05); font-size: .93rem; margin: 1rem 0; }}
.pr {{ display: grid; grid-template-columns: 2.6rem 1fr; gap: .2rem .8rem; padding: .6rem 0; border-top: 1px solid var(--rule); }}
.pr .n {{ font-family: {SERIF}; font-size: 1.5rem; color: var(--shu); line-height: 1.1; }}
.quote {{ color: var(--kon); font-style: italic; font-family: {SERIF}; font-size: 1.12rem; line-height: 1.6; margin: 1.6rem 0 .2rem 0; max-width: 62ch; }}
.by {{ font-size: .88rem; color: #5B6170; margin-bottom: 1.2rem; }}

/* page head (replaces the image band) */
.ar-head {{ padding: 2rem 0 .4rem 0; margin-bottom: .8rem; border-bottom: 2px solid var(--kon); }}
.ar-head .ar-grp2 {{ font-family: {SERIF}; font-style: italic; color: #6B7180; font-size: .95rem; }}
.ar-head h1 {{ font-size: clamp(1.9rem, 3.6vw, 2.7rem) !important; margin: .1rem 0 0 0; padding: 0; border: 0; line-height: 1.12; }}

/* widgets: square, ruled, like a printed form */
.ev {{ background: #FBFBF8; border: 1px solid var(--rule); border-left: 3px solid {KIN}; padding: .5rem .8rem; font-size: .9rem; margin: .2rem 0; }}
div[data-testid="stMetric"] {{ background: var(--sheet); border: 1px solid var(--rule); border-top: 3px solid var(--ai); padding: .7rem 1rem; border-radius: 0; }}
div[data-testid="stMetricValue"] {{ color: var(--kon); font-family: {SERIF}; font-variant-numeric: tabular-nums; }}
.stButton button, .stDownloadButton button {{ border-radius: 0; border: 1px solid var(--kon); color: var(--kon); font-weight: 600; }}
.stButton button[kind="primary"], .stDownloadButton button[kind="primary"] {{ background: var(--kon); color: #FFFFFF; }}
.stButton button:hover, .stDownloadButton button:hover {{ border-color: var(--shu); color: var(--shu); }}
.stButton button[kind="primary"]:hover, .stDownloadButton button[kind="primary"]:hover {{ background: var(--shu); color: #FFFFFF; }}
[data-testid="stExpander"] details, [data-testid="stFileUploaderDropzone"], [data-baseweb="input"], [data-baseweb="select"] > div, [data-testid="stDataFrame"], [data-testid="stTable"] {{ border-radius: 0 !important; }}
[data-testid="stFileUploaderDropzone"] {{ background: #FBFBF8; border: 1px dashed #9AA3AB; }}
[data-testid="stAlert"] {{ border-radius: 0; }}
.stTabs [data-baseweb="tab"] {{ font-family: {SERIF}; }}

@media (max-width: 760px) {{
  .block-container {{ padding: 0 1rem 2rem 1rem !important; margin-top: 0; }}
  .ar-hero .ar-lead, .ar-steps {{ grid-template-columns: 1fr; }}
  .ar-steps div + div {{ border-left: 0; padding-left: 0; border-top: 1px solid var(--rule); }}
  .st-key-nav, .st-key-nav [class*='st-key-grp'] {{ flex-wrap: wrap !important; }}
  .st-key-nav a::after {{ display: none; }}
  .ar-hero figure {{ overflow-x: auto; }}
  .ar-hero svg {{ min-width: 640px; }}
}}
</style>""")


def page_head(title, group=""):
    g = f"<div class='ar-grp2'>{group}</div>" if group else ""
    st.html(f"<div class='ar-head'>{g}<h1>{title}</h1></div>")


@st.cache_data
def _demo_r1():
    lib = E.demo_library()
    return np.concatenate([v["data"]["R1"].dropna().to_numpy(float) for v in lib.values()])


def hero_svg(caption_round, v=None, lo=65, hi=100, W=1100, r=5.2, step=11.6):
    """Dot plot of the R1 ratings of the demonstration library: one dot per student and course,
    stacked by whole points; whole or half points in vermilion; the boundary of A- at 90 drawn as a stroke."""
    v = _demo_r1() if v is None or len(v) == 0 else np.asarray(v, float)
    v = v[(v >= 0) & (v <= hi)]
    lo = int(min(lo, max(0, 5 * np.floor(v.min() / 5) - 5))) if len(v) else lo
    rnd = E.is_round(v)
    bins = np.clip(np.floor(v), lo, hi - 1).astype(int)
    counts = {}
    x0, x1, base = 40, W - 20, 0
    sx = lambda x: x0 + (x - lo) / (hi - lo) * (x1 - x0)
    order = np.lexsort((~rnd, bins))
    dots = []
    for i, k in enumerate(order):
        b = bins[k]; c = counts.get(b, 0); counts[b] = c + 1
        dots.append((sx(b + .5), c, rnd[k], i))
    peak = max(counts.values())
    if peak > 20:  # large libraries: shrink the dots so the tallest column stays within the figure
        step = step * 20 / peak; r = max(1.6, step * .45)
    top = peak * step + 24
    H = top + 62
    base = top
    out = [f"<svg viewBox='0 0 {W} {H:.0f}' role='img' aria-label='{caption_round}'>"]
    for x in range(lo, hi + 1):
        major = x % 5 == 0
        out.append(f"<line x1='{sx(x):.1f}' x2='{sx(x):.1f}' y1='{base + 2}' y2='{base + (11 if major else 6)}' stroke='{'#7E8790' if major else NEZUMI}' stroke-width='1'/>")
        if major:
            out.append(f"<text x='{sx(x):.1f}' y='{base + 27}' text-anchor='middle' font-family=\"Golos Text, sans-serif\" font-size='13' fill='#4A5060'>{x}</text>")
    for b, lt in [(85, "B+"), (90, "A-"), (95, "A")]:
        out.append(f"<text x='{sx(b):.1f}' y='{base + 47}' text-anchor='middle' font-family=\"Literata, serif\" font-style='italic' font-size='14' fill='{SHU if b == 90 else '#6B7180'}'>{lt}</text>")
    out.append(f"<line x1='{x0}' x2='{x1}' y1='{base + 1}' y2='{base + 1}' stroke='{SUMI}' stroke-width='1.2'/>")
    for x, c, isr, i in dots:
        y = base - r - 3 - c * step
        fill = SHU if isr else AI
        out.append(f"<circle class='dot' style='--i:{min(i, 160)}' cx='{x:.1f}' cy='{y:.1f}' r='{r:.2f}' fill='{fill}' fill-opacity='{.95 if isr else .82}'/>")
    bx = sx(90)
    pts = [(bx + 5, -6), (bx - 4, top * .36), (bx + 4, top * .4), (bx - 4, top * .74), (bx + 2, top * .77), (bx, base + 14)]
    d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    out.append(f"<path class='bolt-glow' d='{d}' fill='none' stroke='{SHU}' stroke-width='8' stroke-linejoin='miter'/>")
    out.append(f"<path class='bolt' d='{d}' fill='none' stroke='{SHU}' stroke-width='2.6' stroke-linejoin='miter'/>")
    out.append("</svg>")
    return "".join(out)


def hero(seal_b64, kicker, title, intro, caption, values=None):
    st.markdown(f"""<section class='ar-hero'>
<div class='ar-lead'><div class='ar-title'>{title}</div><p>{intro}</p></div>
<figure>{hero_svg(caption, values)}<figcaption>{caption}</figcaption></figure>
</section>""", unsafe_allow_html=True)


def chart(c, h=None):
    c = c.configure_view(stroke=None).configure_axis(labelFont="Golos Text", titleFont="Golos Text", labelColor=SUMI, titleColor=SUMI,
                                                     gridColor="#E4E7EA", domainColor="#9AA3AB") \
        .configure_legend(labelFont="Golos Text", titleFont="Golos Text", orient="bottom").configure_title(font="Literata", color=KON, anchor="start", fontWeight=600)
    st.altair_chart(c, width="stretch", **({"height": h} if h else {}))


def mark_active(href):
    """Streamlit gives the current page link no stable attribute, so the mark is set by its address."""
    st.html(f"""<style>
.st-key-nav a[href="{href}"] {{ background: transparent !important; }}
.st-key-nav a[href="{href}"] p {{ color: {KON} !important; font-weight: 600; }}
@media (max-width: 760px) {{ .st-key-nav a[href="{href}"] p {{ text-decoration: underline; text-decoration-color: {SHU}; text-decoration-thickness: 2px; text-underline-offset: 5px; }} }}
@media (min-width: 761px) {{ .st-key-nav a[href="{href}"]::after {{ content: ""; position: absolute; left: 50%; bottom: -17px; width: 2px; height: 20px; background: {SHU}; }} }}
</style>""")
