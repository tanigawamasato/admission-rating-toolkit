"""Admission Rating Toolkit: electronic edition of the handbook «Composing and Auditing the Admission Rating».
Interface layer (Streamlit). Calculations live in engine.py, texts in i18n.py, the visual system in ui.py.
© 2026 谷川正人. Licensed under the GNU General Public License v3.0."""
import json
import secrets

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

import importlib

import engine as E
import i18n
import ui as U

# Streamlit Cloud reruns app.py after a push but keeps imported modules in memory; reload them so texts,
# styles and calculations always match the code that is deployed.
for _m in (E, i18n, U):
    importlib.reload(_m)
from i18n import T, EXTRA, UI, HINT

st.set_page_config(page_title="Admission Rating Toolkit", page_icon="seal.png", layout="wide", initial_sidebar_state="collapsed")
U.stylesheet()
INK, AI, TETSU, BEN, SHU, KIN, RIK = U.SUMI, U.AI, U.SUMI, U.SHU, U.SHU, U.KIN, U.GIN
PAL = U.PAL
chart = U.chart
SEAL = U.b64("seal.png")
LANGS = {"English": "en", "Русский": "ru", "Қазақша": "kz"}

# ------------------------------------------------------------------ masthead: brand, hints, language
with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center", key="mast"):
    brand_slot = st.container(horizontal=True, vertical_alignment="center", width="content", key="brand")
    with st.container(horizontal=True, vertical_alignment="center", width="content", key="tools"):
        hint_slot = st.empty()
        pick = st.segmented_control("Language / Язык / Тіл", list(LANGS), default="Русский", key="lang", label_visibility="collapsed")
if pick:
    st.session_state.code = LANGS[pick]
code = st.session_state.get("code", "ru")
L = {**T[code], **EXTRA[code], **UI[code]}
hint_slot.toggle(L["hints"], value=True, key="hints")
P = L["pages"]
dec = (lambda s: s.replace(".", ",")) if code in ("ru", "kz") else (lambda s: s)
fmt = lambda x, nd=2: "–" if x is None or (isinstance(x, float) and np.isnan(x)) else dec(f"{x:.{nd}f}")


def H(key):
    """Tooltip text when hints are on, otherwise None (Streamlit then shows no hint icon)."""
    return HINT[code].get(key) if st.session_state.get("hints", True) else None


if "lib" not in st.session_state:
    st.session_state.lib = {}
if "salt" not in st.session_state:
    st.session_state.salt = secrets.token_hex(8)


def head(title, group, key):
    st.html(f"<div class='ar-grp'>{group}</div>")
    st.title(title, help=H(key), anchor=False)


def head_audit(title, key):
    head(title, L["grp_audit"], key)


def head_tools(title, key):
    head(title, L["grp_tools"], key)


@st.cache_data(show_spinner=False)
def report_pdf(lib, rep):
    return E.pdf_report(lib, rep)


@st.cache_data(show_spinner=False)
def report_xlsx(lib):
    return E.xlsx_export(lib)


def open_demo():
    st.session_state.lib = E.demo_library()
    st.switch_page(PAGES[2])


# ------------------------------------------------------------------ pages

def p_overview():
    st.html(f"<section class='ar-hero'><h1>{L['title']}</h1><p>{L['intro']}</p>"
            f"<p class='ar-doi'>{L['doi_line']}: <a href='https://doi.org/10.5281/zenodo.25516575' target='_blank'>DOI 10.5281/zenodo.25516575</a></p></section>")
    st.subheader(L["tiles_h"])
    targets = [1, None, 3, 5]
    with st.container(key="tiles"):
        cols = st.columns(4, gap=None)
        for i, (col, (h, p, btn)) in enumerate(zip(cols, L["tiles"])):
            with col.container(key=f"tile{i}"):
                st.html(f"<p class='ar-tile-h'>{h}</p><p class='ar-tile-p'>{p}</p>")
                if targets[i] is None:
                    if st.button(btn, key=f"tb{i}", type="primary", help=H("demo")):
                        open_demo()
                elif st.button(btn, key=f"tb{i}"):
                    st.switch_page(PAGES[targets[i]])
    st.subheader(L["privacy_h"])
    st.html(f"<div class='ar-note'>{L['privacy']}</div>")
    st.subheader(L["principles_h"])
    st.html("".join(f"<div class='pr'><div>{i}.</div><div>{p}</div></div>" for i, p in enumerate(L["principles"], 1)))
    st.html(f"<div class='quote'>«{L['quote']}»</div><div class='by'>{L['quote_by']}</div>")


def p_library():
    lib = st.session_state.lib
    head_audit(L["lib_h"], "library")
    c1, c2, c3 = st.columns([1, 1, 1])
    if c1.button(L["demo_btn"], help=H("demo")):
        st.session_state.lib = E.demo_library(); lib = st.session_state.lib
    def to_json(lb):
        return json.dumps({k: {**{kk: vv for kk, vv in v.items() if kk != "data"}, "data": v["data"].to_dict("list")} for k, v in lb.items()}, ensure_ascii=False, default=str)
    if lib:
        c2.download_button(L["save_btn"], to_json(lib).encode("utf-8"), "admission_rating_library.json", "application/json", help=H("save"))
    up_lib = c3.file_uploader(L["load_lbl"], type=["json"], key="libfile", help=H("load"))
    if up_lib is not None and st.session_state.get("libfile_done") != up_lib.name:
        raw = json.loads(up_lib.getvalue().decode("utf-8"))
        st.session_state.lib = {k: {**v, "data": pd.DataFrame(v["data"])} for k, v in raw.items()}
        st.session_state.libfile_done = up_lib.name; lib = st.session_state.lib; st.success(L["loaded"])

    st.subheader(L["add_h"])
    f = st.file_uploader(L["f_sheet"], type=["csv", "xlsx", "xls", "docx", "pdf", "txt"], key="sheet", help=H("f_sheet"))
    fs = st.file_uploader(L["f_syl"], type=["docx", "pdf", "txt"], key="syl", help=H("f_syl"))
    if f is not None:
        hdr = st.number_input(L["hdr_row"], 1, 30, 1, help=H("hdr_row")) - 1
        try:
            df = E.read_table(f.getvalue(), f.name, int(hdr))
        except Exception as e:
            df = pd.DataFrame(); st.error(str(e))
        if len(df):
            with st.expander(L["preview"], expanded=False):
                st.dataframe(df.head(15), width="stretch")
            g = E.guess_columns(df)
            opts = [L["none"]] + list(df.columns)
            pick = lambda lab, key: st.selectbox(lab, opts, index=opts.index(g[key]) if g.get(key) in opts else 0, key="m_" + key, help=H("c_" + key))
            st.markdown(f"**{L['map_h']}**")
            a, b, c = st.columns(3)
            with a: m_student = pick(L["c_student"], "student"); m_stream = pick(L["c_stream"], "stream")
            with b: m_r1 = pick(L["c_r1"], "r1"); m_r2 = pick(L["c_r2"], "r2")
            with c: m_exam = pick(L["c_exam"], "exam"); sconst = st.text_input(L["stream_const"], "")
            a, b, c = st.columns(3)
            name = a.text_input(L["cname"], f.name.rsplit(".", 1)[0], help=H("cname")); credits = b.number_input(L["credits"], 1, 30, 5, help=H("credits")); anon = c.checkbox(L["anon"], value=True, help=H("anon"))
            coding = dict(cw=False, iw=False, mc=False); ai = "absent"
            st.markdown(f"**{L['syl_h']}**"); st.caption(L["syl_note"])
            sug = E.code_syllabus(E.syllabus_text(fs.getvalue(), fs.name)) if fs is not None else None
            for comp in ("cw", "iw", "mc"):
                default = bool(sug and sug[comp]["criteria"])
                coding[comp] = st.checkbox(f"{L['comp'][comp]}: {L['crit_yes']}", value=default, key="cod_" + comp, help=H("crit"))
                if sug and sug[comp]["evidence"]:
                    for ev in sug[comp]["evidence"]:
                        st.markdown(f"<div class='ev'>{ev}</div>", unsafe_allow_html=True)
            ai_default = sug["ai"] if sug else "absent"
            ai = st.selectbox(L["ai_opt"], L["ai_vals"], index=L["ai_vals"].index(ai_default) if ai_default in L["ai_vals"] else 0, help=H("ai"))
            s_val = E.share_without_criteria(coding)
            st.caption(f"{L['share']}: {fmt(s_val)}; {L['req']}: {fmt(E.required_for(90, s_val), 1)}")
            if st.button(L["add_btn"], type="primary", help=H("add")):
                nn = lambda v: None if v == L["none"] else v
                if not nn(m_r1):
                    st.error(L["need_r1"])
                else:
                    data = E.prepare(df, dict(student=nn(m_student), stream=nn(m_stream), r1=nn(m_r1), r2=nn(m_r2), exam=nn(m_exam)), sconst, anon, st.session_state.salt)
                    lib[name] = dict(data=data, credits=int(credits), coding=coding, ai=ai, source=f.name, syllabus=fs.name if fs else None)
                    st.success(L["added"])
    st.subheader(L["in_lib"])
    if not lib:
        st.caption(L["empty"])
    for cname in list(lib):
        c = lib[cname]; d = c["data"]
        a, b = st.columns([5, 1])
        a.markdown(f"**{cname}**: {d['stream'].nunique()} × {len(d)}; {L['credits']} {c.get('credits', 5)}; {L['share']} {fmt(E.share_without_criteria(c.get('coding', {})))}")
        if b.button(L["remove"], key="rm_" + cname):
            del lib[cname]; st.rerun()



def p_analysis():
    lib = st.session_state.lib
    head_audit(L["an_h"], "analysis")
    if not lib:
        st.info(L["an_empty"])
    else:
        fl = E.flags(lib); C = L["cols"]
        st.subheader(L["st_h"], help=H("st_table"))
        F = lambda ser, nd: ser.map(lambda v: fmt(float(v), nd))
        show = pd.DataFrame({C["course"]: fl.course, C["stream"]: fl.stream, "n": fl.n, C["mean"]: F(fl["mean"], 1), C["sd"]: F(fl.sd, 1), C["s90"]: F(fl.s90, 0),
                             C["rnd"]: F(fl.rnd, 0), C["r12"]: F(fl.r12, 2), C["rel"]: F(fl.rel, 2), C["flags"]: fl["n_flags"], C["rule15"]: fl.rule15.map({True: "✓", False: ""})})
        CC = st.column_config
        st.dataframe(show.style.apply(lambda col: [f"color:{BEN};font-weight:700" if v >= 2 else "" for v in col], subset=[C["flags"]]), width="stretch", hide_index=True,
                     column_config={C[k]: CC.Column(help=H("col_" + k)) for k in ("mean", "sd", "s90", "rnd", "r12", "rel", "flags", "rule15")})
        st.caption(f"{L['median']}: {fmt(fl.attrs['median90'], 1)}%. {L['st_note']}")
        if fl.small.any(): st.caption(L["small"])
        hm = pd.DataFrame({"c": fl.course, "s": fl.stream.astype(str), "f": fl["n_flags"]})
        base = alt.Chart(hm, title=L["map_h"]).encode(x=alt.X("s:N", title=L["stream"], axis=alt.Axis(labelAngle=0, orient="top")), y=alt.Y("c:N", title=None))
        chart((base.mark_rect(stroke="#FFFFFF", strokeWidth=2).encode(color=alt.Color("f:Q", legend=None, scale=alt.Scale(domain=[0, 5], range=["#EAF1F5", "#165E83", SHU]))) +
               base.mark_text(fontSize=15, fontWeight="bold").encode(text="f:Q", color=alt.condition("datum.f >= 2", alt.value("#FFFFFF"), alt.value(INK)))).properties(height=56 * fl.course.nunique()), h=56 * fl.course.nunique() + 90)
        st.subheader(L["dist_h"], help=H("dist"))
        tabs = st.tabs(list(lib))
        for tab, (cname, c) in zip(tabs, lib.items()):
            with tab:
                d = c["data"].melt(id_vars=["student", "stream"], value_vars=["R1", "R2"], var_name="m", value_name="v").dropna(subset=["v"])
                d["k"] = np.where(E.is_round(d["v"].to_numpy()), L["rnd"][1], L["rnd"][0])
                panels = []
                for m in ("R1", "R2"):
                    dm = d[d["m"] == m]
                    if dm.empty:
                        continue
                    pts = alt.Chart(dm, title=f"{L['module']} {m[-1]}").mark_point(filled=True, size=46, opacity=.8).encode(
                        x=alt.X("v:Q", title=L["points"], scale=alt.Scale(domain=[50, 100], zero=False)), y=alt.Y("stream:N", title=None), yOffset=alt.YOffset("jit:Q"),
                        color=alt.Color("k:N", title=None, scale=alt.Scale(domain=L["rnd"], range=[AI, BEN])), tooltip=["student", "v"]).transform_calculate(jit="random()")
                    rules = alt.Chart(pd.DataFrame({"b": [85, 90, 95]})).mark_rule(strokeDash=[4, 3], color=KIN).encode(x=alt.X("b:Q", scale=alt.Scale(domain=[50, 100])))
                    panels.append((rules + pts).properties(height=70 * d["stream"].nunique() + 30, width=300))
                chart(alt.hconcat(*panels))
        cc = E.cross_courses(lib)
        if not cc.empty:
            st.subheader(L["cross_h"], help=H("cross"))
            st.dataframe(pd.DataFrame({"A": cc.a, "B": cc.b, "n": cc.n, "R1 A": F(cc.mean_a, 1), "R1 B": F(cc.mean_b, 1), "SD A": F(cc.sd_a, 1), "SD B": F(cc.sd_b, 1),
                                       "≥5, %": F(cc.gap5, 0), "r": F(cc.r, 2)}), width="stretch", hide_index=True); st.caption(L["cross_note"])
        st.subheader(L["code_h"], help=H("code"))
        rows = [{C["course"]: k, **{L["comp"][c]: ("✓" if v.get("coding", {}).get(c) else "–") for c in ("cw", "iw", "mc")}, L["share"]: fmt(E.share_without_criteria(v.get("coding", {}))),
                 L["req"]: fmt(E.required_for(90, E.share_without_criteria(v.get("coding", {}))), 1), L["ai_opt"]: v.get("ai", "–")} for k, v in lib.items()]
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
        st.subheader(L["gpa_h"], help=H("gpa"))
        gr = E.gpa_review(lib)
        if gr.empty or not gr.near.any():
            st.caption(L["gpa_none"])
        else:
            near = gr[gr.near]
            st.dataframe(pd.DataFrame({C["student"]: near.student, C["courses"]: near.courses.astype(int), C["gpa"]: near.gpa.map(lambda v: fmt(v)), C["exam_gpa"]: near.exam_gpa.map(lambda v: fmt(v)),
                                       C["disagree"]: near.disagree.map({True: "✓", False: ""})}), width="stretch", hide_index=True)
            st.caption(L["gpa_note"])
        a, b = st.columns(2)
        with st.spinner(L["building"]):
            a.download_button(L["dl_pdf"], report_pdf(lib, L["rep"]), "admission_rating_audit.pdf", "application/pdf", type="primary", help=H("dl_pdf"))
            b.download_button(L["dl_xlsx"], report_xlsx(lib), "admission_rating_audit.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", help=H("dl_xlsx"))



def p_grade():
    lib = st.session_state.lib
    head_tools(L["g_h"], "grade"); st.caption(L["g_note"])
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"**{L['m1']}**"); a1 = st.number_input(L["cw"], 0.0, 100.0, 80.0, 0.5, key="a1", help=H("cw")); i1 = st.number_input(L["iw"], 0.0, 100.0, 76.0, 0.5, key="i1", help=H("iw")); m1 = st.number_input(L["mc"], 0.0, 100.0, 82.0, 0.5, key="m1", help=H("mc"))
    with c2:
        st.markdown(f"**{L['m2']}**"); a2 = st.number_input(L["cw"], 0.0, 100.0, 90.0, 0.5, key="a2", help=H("cw")); i2 = st.number_input(L["iw"], 0.0, 100.0, 84.0, 0.5, key="i2", help=H("iw")); m2 = st.number_input(L["mc"], 0.0, 100.0, 88.0, 0.5, key="m2", help=H("mc"))
    with c3:
        st.markdown(f"**{L['ex']}**"); e = st.number_input(L["ex"], 0.0, 100.0, 92.0, 0.5, key="e", help=H("ex"))
    t1, t2 = 0.3 * a1 + 0.7 * i1, 0.3 * a2 + 0.7 * i2; r1, r2 = (t1 + m1) / 2, (t2 + m2) / 2; adm = (r1 + r2) / 2; fin = 0.6 * adm + 0.4 * e
    lt, gp = ("FX", 0.0) if e < 50 else E.letter(fin)
    st.table(pd.DataFrame([(f"{L['cur']}, {L['m1']}", fmt(t1)), (f"{L['mod']}, {L['m1']}", fmt(r1)), (f"{L['cur']}, {L['m2']}", fmt(t2)), (f"{L['mod']}, {L['m2']}", fmt(r2)), (L["adm"], fmt(adm)), (L["fin"], fmt(fin))], columns=["", " "]).set_index(""))
    cdf = pd.DataFrame({"c": L["comp4"], "v": [0.09 * (a1 + a2) / 2, 0.21 * (i1 + i2) / 2, 0.3 * (m1 + m2) / 2, 0.4 * e], "o": [1, 2, 3, 4]})
    cdf["lab"] = cdf["v"].map(lambda x: fmt(x, 1))
    bar = alt.Chart(cdf, title=L["contrib"]).encode(x=alt.X("sum(v):Q", stack="zero", title=None, scale=alt.Scale(domain=[0, 100])), order="o:Q")
    chart((bar.mark_bar(height=38, stroke="#FFFFFF", strokeWidth=2).encode(color=alt.Color("c:N", title=None, sort=L["comp4"], scale=alt.Scale(domain=L["comp4"], range=["#9DC3D4", AI, TETSU, BEN])), tooltip=["c", "lab"])
           + bar.mark_text(color="#FFFFFF", fontWeight="bold", dx=-22).encode(text="lab:N", x=alt.X("sum(v):Q", stack="zero"), detail="c:N")).properties(height=110))
    k1, k2, k3 = st.columns(3); k1.metric(L["fin"], fmt(fin), help=H("fin")); k2.metric(L["letter"], lt, help=H("letter")); k3.metric(L["gp"], fmt(gp), help=H("gp"))
    for cond, msg in [(i1 < 50 or i2 < 50, L["gate_iw"]), (m1 < 50 or m2 < 50, L["gate_mc"]), (e < 50, L["gate_ex"])]:
        if cond: st.error(msg)


def p_share():
    lib = st.session_state.lib
    head_tools(L["s_h"], "share"); st.markdown(L["s_q"], help=H("s_q"))
    c1, c2, c3 = st.columns(3)
    cod = dict(cw=c1.checkbox(L["comp"]["cw"], False), iw=c2.checkbox(L["comp"]["iw"], True), mc=c3.checkbox(L["comp"]["mc"], False))
    s = E.share_without_criteria(cod); st.metric(L["s_val"], fmt(s), help=H("s_val"))
    (st.success if s <= 0.2 + 1e-9 else st.warning)(L["s_ok"] if s <= 0.2 + 1e-9 else L["s_bad"])
    s2 = st.slider(L["s_custom"], 0.0, 0.5, float(min(s, 0.5)), 0.05, help=H("slider"))
    shares = sorted(set([0.0, 0.1, 0.2, 0.3, 0.4, 0.5, round(s2, 2)]))
    tab = pd.DataFrame({f"{l} ({b})": [fmt(E.required_for(b, x), 1) for x in shares] for b, l in [(95, "A"), (90, "A-"), (85, "B+")]}, index=[fmt(x) for x in shares]).T
    st.subheader(L["s_tab"]); st.dataframe(tab, width="stretch")
    xs = np.round(np.arange(0, 0.501, 0.025), 3)
    cv = pd.DataFrame([(x, f"{l} ({b})", E.required_for(b, x)) for b, l in [(95, "A"), (90, "A-"), (85, "B+")] for x in xs], columns=["s", "l", "r"])
    ln_ = alt.Chart(cv, title=L["req_curve"]).mark_line(strokeWidth=3).encode(x=alt.X("s:Q", title=L["share_lbl"]), y=alt.Y("r:Q", title=L["points"], scale=alt.Scale(domain=[76, 96])),
        color=alt.Color("l:N", title=L["letter_lbl"], scale=alt.Scale(range=[TETSU, AI, KIN])))
    chart(ln_ + alt.Chart(pd.DataFrame({"x": [s2]})).mark_rule(color=BEN, strokeWidth=2).encode(x="x:Q") +
          alt.Chart(pd.DataFrame({"x": [0.2]})).mark_rule(color=RIK, strokeDash=[5, 4]).encode(x="x:Q"))


def p_rubric():
    lib = st.session_state.lib
    head_tools(L["r_h"], "rubric")
    title = st.text_input(L["r_title"], "Essay", help=H("r_title"))
    st.markdown(f"**{L['r_levels']}**", help=H("r_levels"))
    cols = st.columns(5); defaults = [100, 80, 60, 40, 0]
    shares = [cols[i].number_input(L["lv"][i], 0, 100, defaults[i], 5, key=f"lv{i}") for i in range(5)]
    st.markdown(f"**{L['r_crit']}**", help=H("r_crit"))
    base = pd.DataFrame({L["c_crit"]: L["crit_names"], L["c_w"]: [30, 30, 20, 20], **{lv: [""] * 4 for lv in L["lv"]}})
    ed = st.data_editor(base, num_rows="dynamic", width="stretch", key="rub")
    w = pd.to_numeric(ed[L["c_w"]], errors="coerce").fillna(0)
    if abs(w.sum() - 100) > 1e-6: st.warning(L["r_warn"])
    st.markdown(f"**{L['r_student']}**")
    pts = []
    for i, (cn, wi) in enumerate(zip(ed[L["c_crit"]], w)):
        lvl = st.selectbox(str(cn), L["lv"], index=min(i, 4), key=f"sc{i}")
        pts.append(wi * shares[L["lv"].index(lvl)] / 100)
    st.metric(L["r_score"], fmt(sum(pts), 1), help=H("r_score")); st.caption(" + ".join(fmt(p, 1) for p in pts) + f" = {fmt(sum(pts), 1)}")
    st.download_button(L["r_dl"], E.rubric_docx(title, ed, L["lv"], shares), "rubric.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", help=H("r_dl"))


def p_boundary():
    lib = st.session_state.lib
    head_tools(L["b_h"], "boundary")
    c1, c2, c3, c4 = st.columns(4)
    mu = c1.number_input(L["b_mean"], 50.0, 100.0, 86.0, 0.5, help=H("b_mean")); sd = c2.number_input(L["b_sd"], 1.0, 20.0, 6.0, 0.5, help=H("b_sd"))
    rel = c3.slider(L["b_rel"], 0.3, 0.95, 0.6, 0.05, help=H("b_rel")); bound = c4.number_input(L["b_bound"], 50.0, 100.0, 90.0, 1.0, help=H("b_bound"))
    wrong, unearned = E.boundary_risk(mu, sd, rel, bound)
    k1, k2 = st.columns(2); k1.metric(L["b_wrong"], f"{fmt(100 * wrong, 1)}%", help=H("b_wrong")); k2.metric(L["b_unearned"], f"{fmt(100 * unearned, 1)}%", help=H("b_unearned"))
    st.caption(L["b_note"])
    grid = [0.5, 0.6, 0.7, 0.8, 0.9]
    st.dataframe(pd.DataFrame({L["b_rel"]: [fmt(r, 1) for r in grid], "%": [fmt(100 * np.arccos(np.sqrt(r)) / np.pi, 0) for r in grid]}).set_index(L["b_rel"]).T, width="stretch")
    st.caption(L["b_shep"])
    grid2 = np.round(np.arange(0.3, 0.951, 0.05), 2)
    rk = pd.DataFrame([(r, 100 * E.boundary_risk(mu, sd, r, bound, n=40_000)[0], L["sim"]) for r in grid2] + [(r, 100 * np.arccos(np.sqrt(r)) / np.pi, L["shep"]) for r in grid2], columns=["r", "w", "k"])
    chart((alt.Chart(rk, title=L["risk_curve"]).mark_line(point=True, strokeWidth=3).encode(x=alt.X("r:Q", title=L["rel_lbl"]), y=alt.Y("w:Q", title=L["pct"]),
           color=alt.Color("k:N", title=None, scale=alt.Scale(range=[AI, KIN])), strokeDash=alt.StrokeDash("k:N", legend=None))
           + alt.Chart(pd.DataFrame({"x": [rel]})).mark_rule(color=BEN, strokeWidth=2).encode(x="x:Q")).properties(height=300))


def p_checklists():
    lib = st.session_state.lib
    head_tools(L["ch_h"], "checklists")
    for hd, items, key in [(L["ch_t"], L["ch_teacher"], "t"), (L["ch_c"], L["ch_comm"], "c")]:
        st.subheader(hd, help=H("ch"))
        done = sum(st.checkbox(it, key=f"{key}{i}") for i, it in enumerate(items))
        st.progress(done / len(items), text=f"{done} / {len(items)} {L['done']}")


# ------------------------------------------------------------------ index
FUNCS = [p_overview, p_library, p_analysis, p_grade, p_share, p_rubric, p_boundary, p_checklists]
PATHS = ["overview", "library", "analysis", "final-grade", "share-without-criteria", "rubric", "grades-by-chance", "checklists"]
PAGES = [st.Page(f, title=t, url_path=u, default=(i == 0)) for i, (f, t, u) in enumerate(zip(FUNCS, P, PATHS))]
pg = st.navigation(PAGES, position="hidden")
with brand_slot:
    st.html(f"<img src='data:image/png;base64,{SEAL}' alt=''/>", width="content")
    with st.container(width="content", gap=None):
        st.page_link(PAGES[0], label=L["title"])
        st.html(f"<div class='ar-kick'>{L['kicker']}</div>", width="content")
LW = max(len(L["grp_start"]), len(L["grp_audit"]), len(L["grp_tools"])) + 4
with st.container(key="nav"):
    for rkey, glabel, idx in [("row0", L["grp_start"], (0,)), ("row1", L["grp_audit"], (1, 2)), ("row2", L["grp_tools"], range(3, 8))]:
        with st.container(horizontal=True, vertical_alignment="top", key=rkey):
            st.html(U.leader(glabel, LW), width="content")
            with st.container(horizontal=True, vertical_alignment="center", key=rkey + "links"):
                for i in idx:
                    st.page_link(PAGES[i], label=L["nav"][i])
U.mark_active("" if pg.url_path in ("", PATHS[0]) else pg.url_path)
pg.run()
st.html(f"<div class='ar-foot'>{L['foot']}</div>")
