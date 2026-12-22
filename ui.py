"""Visual layer of the Admission Rating Toolkit: design tokens, stylesheet, masthead hero and chart theme.
No calculations here; the hero reads ratings prepared by app.py and the discharge from assets/strike.json.

Design idea: Campbell's law as a discharge. Pressure on an indicator accumulates and discharges at thresholds;
the audit is the lightning rod that conducts it into a documented review. The background is a Lichtenberg
figure (art/dla.c, art/background.py); the hero discharge follows the dielectric breakdown model (art/strike.py)
and grounds in a rod standing at the boundary of A- (90 points). One typeface, IBM Plex Mono, set large."""
import base64
import json
import pathlib

import numpy as np
import streamlit as st

import engine as E

ROOT = pathlib.Path(__file__).parent

# Design tokens
INK = "#1B2233"     # text
KON = "#1B2A52"     # navy: the discharge, headings, primary actions
AI = "#2C5D8A"      # indigo: data
SHU = "#C8402C"     # vermilion: boundary, return stroke, flags, seal
MIST = "#F1F3F5"    # working panel (also the canvas colour of data tables)
RULE = "#9AA6B4"    # rules
KIN = "#A7803A"     # muted gold: third series in charts
PAL = [AI, SHU, KIN, KON, "#5F8A6B", "#8A8F86"]
MONO = "'IBM Plex Mono', 'Courier New', monospace"


@st.cache_resource
def b64(name):
    p = ROOT / "assets" / name
    if not p.exists():
        p = ROOT / name
    return base64.b64encode(p.read_bytes()).decode()


def stylesheet():
    st.html(f"""<style>
:root {{ --ink:{INK}; --kon:{KON}; --ai:{AI}; --shu:{SHU}; --mist:{MIST}; --rule:{RULE}; }}
html, body, [class*="css"], .stMarkdown, p, li, label, input, textarea, button, select {{ font-family: {MONO} !important; }}
html, body {{ color: var(--ink); }}
p, li {{ line-height: 1.7; }}
h1, h2, h3 {{ font-family: {MONO} !important; color: var(--kon); font-weight: 600 !important; letter-spacing: -.02em; }}
h2, h3 {{ font-size: 1.45rem !important; border-bottom: 1.5px solid var(--kon); padding-bottom: .35rem; margin-top: 2.2rem; }}

/* the discharge lies under everything as a fixed layer (works on iOS, unlike background-attachment: fixed) */
[data-testid="stAppViewContainer"] {{ background: #E9EDF1; }}
[data-testid="stAppViewContainer"]::before {{ content: ""; position: fixed; inset: 0; z-index: 0; pointer-events: none;
  background: url(/app/static/img/discharge.jpg) 72% 0 / cover no-repeat; }}
[data-testid="stMain"], [data-testid="stAppViewContainer"] > * {{ position: relative; z-index: 1; }}
header[data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {{ display: none; }}

/* the working panel: frosted, ruled in ink, with a hard offset shadow like a printed card */
.block-container {{ max-width: 1240px; margin: 2.2rem auto 3rem auto; padding: 0 3rem 3rem 3rem !important;
  background: rgba(241,243,245,.90); -webkit-backdrop-filter: blur(3px); backdrop-filter: blur(3px);
  border: 1.5px solid var(--kon); box-shadow: 12px 12px 0 rgba(27,42,82,.20); }}

/* masthead */
.st-key-mast {{ padding: 1.3rem 0 1rem 0; border-bottom: 1.5px solid var(--kon); gap: 1rem; }}
.st-key-brand {{ gap: .9rem !important; }}
.st-key-brand img {{ width: 54px; height: 54px; display: block; }}
.st-key-brand [data-testid="stPageLink"] a {{ padding: 0; background: transparent !important; }}
.st-key-brand [data-testid="stPageLink"] a p {{ font-size: 1.3rem; font-weight: 600; color: var(--kon); line-height: 1.2; }}
.st-key-brand .ar-kick {{ font-size: .86rem; color: #4F5868; font-style: italic; margin-top: .15rem; }}
.st-key-mast [data-testid="stButtonGroup"] button {{ border-radius: 0; min-height: 2.3rem; }}

/* index: typed table of contents with leaders */
.st-key-nav {{ padding: .9rem 0 .8rem 0; border-bottom: 1.5px solid var(--kon); gap: .35rem !important; }}
.st-key-nav [class*="st-key-row"] {{ gap: .1rem .4rem !important; flex-wrap: nowrap; }}
.st-key-nav [class*="links"] {{ gap: .15rem .2rem !important; flex-wrap: wrap; }}
.ar-lead {{ white-space: pre; color: #4F5868; font-size: .95rem; padding-top: .25rem; }}
.st-key-nav [data-testid="stPageLink"] a {{ border-radius: 0; padding: .2rem .45rem; background: transparent; }}
.st-key-nav [data-testid="stPageLink"] a p {{ font-size: .95rem; color: var(--ink); white-space: nowrap; }}
.st-key-nav [data-testid="stPageLink"] a p::before {{ content: "["; color: var(--rule); margin-right: .35ch; }}
.st-key-nav [data-testid="stPageLink"] a p::after {{ content: "]"; color: var(--rule); margin-left: .35ch; }}
.st-key-nav [data-testid="stPageLink"] a:hover p {{ color: var(--shu); }}
.st-key-nav [data-testid="stPageLink"] a:focus-visible, button:focus-visible {{ outline: 2px solid var(--shu); outline-offset: 2px; }}

/* hero */
[data-testid="stHeaderActionElements"] {{ display: none; }}
.ar-hero {{ padding: 2.6rem 0 .4rem 0; }}
.ar-hero h1.ar-title {{ font-size: clamp(2.1rem, 4.8vw, 4rem) !important; line-height: 1.04; margin: 0 0 1.4rem 0; padding: 0; border: 0; max-width: 18ch; letter-spacing: -.045em; }}
.ar-hero .ar-intro {{ font-size: 1.08rem; line-height: 1.75; max-width: 74ch; margin: 0; }}
.ar-hero figure {{ margin: 2rem 0 0 0; }}
.ar-hero figcaption {{ font-size: .9rem; line-height: 1.6; color: #3F4859; max-width: 90ch; margin-top: .6rem; border-left: 3px solid var(--shu); padding-left: .9rem; }}
.ar-hero figure svg {{ width: 100%; height: auto; display: block; overflow: visible; }}
.ar-hero .dot {{ animation: ar-drop .45s cubic-bezier(.2,.8,.3,1) both; animation-delay: calc(var(--i) * 7ms); }}
.ar-hero .lead {{ opacity: 0; animation: ar-on .04s linear forwards; animation-delay: calc(1s + var(--d) * 6ms); }}
@keyframes ar-drop {{ from {{ transform: translateY(-40px); opacity: 0; }} to {{ transform: none; opacity: 1; }} }}
@keyframes ar-on {{ to {{ opacity: 1; }} }}
@keyframes ar-dim {{ to {{ opacity: .32; }} }}
@keyframes ar-ret {{ 0% {{ opacity: 0; stroke-width: 9; }} 12% {{ opacity: 1; stroke-width: 9; }} 100% {{ opacity: 1; stroke-width: 3.2; }} }}
@keyframes ar-glow {{ 0% {{ opacity: 0; }} 12% {{ opacity: .8; }} 100% {{ opacity: .22; }} }}
@media (prefers-reduced-motion: reduce) {{
  .ar-hero .dot, .ar-hero .lead, .ar-hero .leads, .ar-hero .ret, .ar-hero .ret-glow {{ animation: none !important; opacity: 1; }}
  .ar-hero .leads {{ opacity: .32; }} .ar-hero .ret-glow {{ opacity: .22; }} }}

/* section passport: purpose, procedure, how to read the result */
.ar-head {{ padding: 2.2rem 0 0 0; }}
.ar-head .ar-grp {{ color: #4F5868; font-size: .95rem; font-style: italic; }}
.ar-head h1 {{ font-size: clamp(1.8rem, 3.6vw, 2.8rem) !important; margin: .2rem 0 1.2rem 0; padding: 0; border: 0; line-height: 1.12; }}
.ar-pass {{ display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 6fr); border: 1.5px solid var(--kon); background: rgba(255,255,255,.55); margin-bottom: 1.6rem; }}
.ar-pass > div {{ padding: 1.1rem 1.3rem; }}
.ar-pass > div + div {{ border-left: 1.5px solid var(--kon); }}
.ar-pass h4 {{ font-family: {MONO} !important; font-size: .9rem !important; color: var(--shu) !important; font-weight: 600; margin: 0 0 .45rem 0; padding: 0; letter-spacing: 0; }}
.ar-pass p {{ margin: 0 0 1.1rem 0; font-size: 1rem; }}
.ar-pass p:last-child {{ margin-bottom: 0; }}
.ar-pass ol {{ margin: 0; padding: 0; list-style: none; counter-reset: st; }}
.ar-pass li {{ counter-increment: st; display: grid; grid-template-columns: 3ch 1fr; gap: .6ch; margin: 0 0 .7rem 0; font-size: 1rem; }}
.ar-pass li::before {{ content: counter(st) "."; color: var(--shu); font-weight: 600; }}

/* overview blocks */
.ar-steps {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); border: 1.5px solid var(--kon); background: rgba(255,255,255,.55); margin: .8rem 0 1.4rem 0; }}
.ar-steps > div {{ padding: 1.1rem 1.2rem; }}
.ar-steps > div + div {{ border-left: 1.5px solid var(--kon); }}
.ar-steps b {{ display: block; font-size: 2rem; color: var(--shu); line-height: 1; margin-bottom: .6rem; font-weight: 600; }}
.ar-steps p {{ margin: 0; font-size: 1rem; }}
.ar-note {{ border: 1.5px dashed var(--kon); padding: .9rem 1.2rem; font-size: 1rem; margin: 1.2rem 0; background: rgba(255,255,255,.45); }}
.pr {{ display: grid; grid-template-columns: 3ch 1fr; gap: .2rem 1ch; padding: .7rem 0; border-top: 1px solid var(--rule); font-size: 1.02rem; }}
.pr .n {{ font-size: 1.15rem; color: var(--shu); font-weight: 600; }}
.quote {{ color: var(--kon); font-style: italic; font-size: 1.08rem; line-height: 1.7; margin: 2rem 0 .3rem 0; max-width: 78ch; }}
.by {{ font-size: .9rem; color: #4F5868; margin-bottom: 1.2rem; }}

/* widgets: square, ruled, printed */
.ev {{ background: rgba(255,255,255,.7); border: 1px solid var(--rule); border-left: 3px solid {KIN}; padding: .5rem .8rem; font-size: .92rem; margin: .2rem 0; }}
div[data-testid="stMetric"] {{ background: rgba(255,255,255,.7); border: 1.5px solid var(--kon); padding: .8rem 1rem; border-radius: 0; box-shadow: 5px 5px 0 rgba(27,42,82,.15); }}
div[data-testid="stMetricValue"] {{ color: var(--kon); font-weight: 600; }}
.stButton button, .stDownloadButton button {{ border-radius: 0; border: 1.5px solid var(--kon); color: var(--kon); background: rgba(255,255,255,.75); font-weight: 600; box-shadow: 4px 4px 0 rgba(27,42,82,.22); transition: transform .08s, box-shadow .08s; }}
.stButton button:hover, .stDownloadButton button:hover {{ border-color: var(--shu); color: var(--shu); }}
.stButton button:active, .stDownloadButton button:active {{ transform: translate(3px, 3px); box-shadow: 1px 1px 0 rgba(27,42,82,.22); }}
.stButton button[kind="primary"], .stDownloadButton button[kind="primary"] {{ background: var(--kon); color: #FFFFFF; }}
.stButton button[kind="primary"]:hover, .stDownloadButton button[kind="primary"]:hover {{ background: var(--shu); border-color: var(--shu); color: #FFFFFF; }}
[data-testid="stFileUploaderDropzone"] {{ background: rgba(255,255,255,.6); border: 1.5px dashed var(--kon); border-radius: 0; }}
[data-testid="stAlert"] {{ border-radius: 0; }}
[data-testid="stExpander"] details {{ border-radius: 0; border-color: var(--kon); }}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {{ font-size: .92rem; line-height: 1.6; color: #3F4859 !important; }}

/* tablet */
@media (max-width: 1024px) {{
  .block-container {{ margin: 1rem; padding: 0 1.6rem 2rem 1.6rem !important; box-shadow: 8px 8px 0 rgba(27,42,82,.2); }}
  .ar-steps {{ grid-template-columns: 1fr; }}
  .ar-steps > div + div {{ border-left: 0; border-top: 1.5px solid var(--kon); }}
}}
/* phone */
@media (max-width: 680px) {{
  .block-container {{ margin: 0; border-left: 0; border-right: 0; box-shadow: none; padding: 0 1rem 2rem 1rem !important; }}
  .ar-pass {{ grid-template-columns: 1fr; }}
  .ar-pass > div + div {{ border-left: 0; border-top: 1.5px solid var(--kon); }}
  .st-key-nav [class*="st-key-row"] {{ flex-wrap: wrap !important; }}
  .st-key-nav [class*="st-key-row"] > div:first-child {{ width: 100% !important; }}
  .ar-lead {{ white-space: normal; font-style: italic; padding-top: .3rem; }}
  .ar-lead .dots {{ display: none; }}
  .st-key-nav [data-testid="stPageLink"] a p {{ white-space: normal; }}
  .ar-hero figure {{ overflow-x: auto; direction: rtl; -webkit-overflow-scrolling: touch; }}
  .ar-hero figure svg {{ min-width: 780px; direction: ltr; }}
  .ar-hero figcaption {{ direction: ltr; }}
  .st-key-brand img {{ width: 42px; height: 42px; }}
  .st-key-brand [data-testid="stPageLink"] a p {{ font-size: 1.08rem; }}
  [data-testid="stAppViewContainer"]::before {{ background-position: 80% 0; }}
}}
</style>""")


def mark_active(href):
    """Streamlit gives the current page link no stable attribute, so the mark is set by its address."""
    st.html(f"""<style>
.st-key-nav a[href="{href}"] {{ background: {SHU} !important; }}
.st-key-nav a[href="{href}"] p, .st-key-nav a[href="{href}"] p::before, .st-key-nav a[href="{href}"] p::after {{ color: #FFFFFF !important; }}
</style>""")


def leader(label, width):
    """A typed label followed by dot leaders up to a fixed number of characters."""
    return f"<div class='ar-lead'>{label}<span class='dots'> {'.' * max(2, width - len(label))}</span></div>"


def page_head(title, group, guide, heads):
    purpose, steps, reading = guide
    st.html(f"""<div class='ar-head'><div class='ar-grp'>{group}</div><h1>{title}</h1></div>
<div class='ar-pass'>
 <div><h4>{heads[0]}</h4><p>{purpose}</p><h4>{heads[2]}</h4><p>{reading}</p></div>
 <div><h4>{heads[1]}</h4><ol>{''.join(f'<li><span>{s}</span></li>' for s in steps)}</ol></div>
</div>""")


@st.cache_data
def _demo_r1():
    lib = E.demo_library()
    return np.concatenate([v["data"]["R1"].dropna().to_numpy(float) for v in lib.values()])


@st.cache_resource
def _strike():
    p = ROOT / "assets" / "strike.json"
    return json.loads(p.read_text()) if p.exists() else None


def hero_svg(label, v=None, lo=65, hi=100, W=1100, r=5.2, step=11.6):
    """Dot plot of R1 ratings, one dot per student and course, stacked by whole points; whole or half points in
    vermilion. Above it the discharge grows cell by cell in the order of the simulation and grounds in the rod
    at 90; the channel that reached the rod then flashes as the return stroke."""
    v = _demo_r1() if v is None or len(v) == 0 else np.asarray(v, float)
    v = v[(v >= 0) & (v <= hi)]
    lo = int(min(lo, max(0, 5 * np.floor(v.min() / 5) - 5))) if len(v) else lo
    rnd = E.is_round(v)
    bins = np.clip(np.floor(v), lo, hi - 1).astype(int)
    x0, x1 = 40, W - 20
    sx = lambda x: x0 + (x - lo) / (hi - lo) * (x1 - x0)
    counts = {}
    dots = []
    for i, k in enumerate(np.lexsort((~rnd, bins))):
        b = bins[k]; c = counts.get(b, 0); counts[b] = c + 1
        dots.append((sx(b + .5), c, rnd[k], i))
    peak = max(counts.values()) if counts else 1
    if peak > 20:
        step = step * 20 / peak; r = max(1.6, step * .45)
    base = 470
    H = base + 70
    o = [f"<svg viewBox='0 0 {W} {H}' role='img' aria-label='{label}' font-family=\"IBM Plex Mono, monospace\">"]
    s = _strike()
    bx = sx(90)
    if s:
        csx, csy = 13.0, (base - 8) / (s["h"] - 1)
        P = lambda gx, gy: (bx + (gx - s["rod_x"]) * csx, 8 + gy * csy)
        tail = 1 + len(s["seg"]) * .006 + .1
        o.append(f"<g class='leads' style='animation: ar-dim .7s ease-out forwards; animation-delay: {tail + .05:.2f}s'>")
        for d, (ax, ay, px_, py_, m) in enumerate(s["seg"]):
            (xa, ya), (xb, yb) = P(ax, ay), P(px_, py_)
            o.append(f"<line class='lead' style='--d:{d}' x1='{xa:.1f}' y1='{ya:.1f}' x2='{xb:.1f}' y2='{yb:.1f}' stroke='{KON}' stroke-width='{1.9 if m else 1.1}' stroke-linecap='round'/>")
        o.append("</g>")
        par = {(a, b): (c, d) for a, b, c, d, m in s["seg"] if m}
        node = tuple(s["hit"]) if s.get("hit") else None
        pts = []
        while node is not None:
            pts.append(P(*node)); node = par.get(node)
        rod_top = P(s["rod_x"], s["h"] - 1 - s["rod_h"])
        pts = pts[::-1] + [rod_top]
        dpath = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts)
        o.append(f"<path class='ret-glow' d='{dpath}' fill='none' stroke='{SHU}' stroke-width='14' stroke-linejoin='round' opacity='0' style='animation: ar-glow 1.2s ease-out forwards; animation-delay:{tail:.2f}s'/>")
        o.append(f"<path class='ret' d='{dpath}' fill='none' stroke='{SHU}' stroke-width='3.2' stroke-linejoin='round' opacity='0' style='animation: ar-ret .9s ease-out forwards; animation-delay:{tail:.2f}s'/>")
        o.append(f"<line x1='{bx:.1f}' x2='{bx:.1f}' y1='{rod_top[1]:.1f}' y2='{base + 2}' stroke='{INK}' stroke-width='3'/>")
        o.append(f"<circle cx='{bx:.1f}' cy='{rod_top[1]:.1f}' r='3.5' fill='{INK}'/>")
    for x in range(lo, hi + 1):
        if x == 90:
            continue
        major = x % 5 == 0
        o.append(f"<line x1='{sx(x):.1f}' x2='{sx(x):.1f}' y1='{base + 2}' y2='{base + (11 if major else 6)}' stroke='{'#5F6878' if major else RULE}' stroke-width='1'/>")
        if major:
            o.append(f"<text x='{sx(x):.1f}' y='{base + 34}' text-anchor='middle' font-size='15' fill='#3F4859'>{x}</text>")
    o.append(f"<line x1='{x0}' x2='{x1}' y1='{base + 1}' y2='{base + 1}' stroke='{INK}' stroke-width='1.5'/>")
    for j, w in enumerate((26, 16, 7)):
        o.append(f"<line x1='{bx - w / 2:.1f}' x2='{bx + w / 2:.1f}' y1='{base + 7 + j * 5}' y2='{base + 7 + j * 5}' stroke='{SHU}' stroke-width='2'/>")
    o.append(f"<text x='{bx:.1f}' y='{base + 42}' text-anchor='middle' font-size='15' font-weight='600' fill='{SHU}'>90</text>")
    for b, lt in [(85, "B+"), (90, "A-"), (95, "A")]:
        o.append(f"<text x='{sx(b):.1f}' y='{base + 62}' text-anchor='middle' font-size='14' font-style='italic' fill='{SHU if b == 90 else '#5F6878'}'>{lt}</text>")
    for x, c, isr, i in dots:
        y = base - r - 3 - c * step
        o.append(f"<circle class='dot' style='--i:{min(i, 160)}' cx='{x:.1f}' cy='{y:.1f}' r='{r:.2f}' fill='{SHU if isr else AI}' fill-opacity='{.95 if isr else .85}'/>")
    o.append("</svg>")
    return "".join(o)


def hero(title, intro, caption, values=None):
    st.markdown(f"""<section class='ar-hero'>
<h1 class='ar-title'>{title}</h1>
<p class='ar-intro'>{intro}</p>
<figure>{hero_svg(caption, values)}<figcaption>{caption}</figcaption></figure>
</section>""", unsafe_allow_html=True)


def chart(c, h=None):
    c = c.properties(background="transparent").configure_view(stroke=None).configure_axis(labelFont="IBM Plex Mono", titleFont="IBM Plex Mono", labelColor=INK, titleColor=INK, labelFontSize=13, titleFontSize=13,
                                                     gridColor="#D5DBE2", domainColor="#5F6878") \
        .configure_legend(labelFont="IBM Plex Mono", titleFont="IBM Plex Mono", labelFontSize=13, labelLimit=0, orient="bottom", columns=2) \
        .configure_title(font="IBM Plex Mono", color=KON, anchor="start", fontWeight=600, fontSize=16)
    st.altair_chart(c, width="stretch", **({"height": h} if h else {}))
