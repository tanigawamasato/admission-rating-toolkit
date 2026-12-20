"""Computation engine of the Admission Rating Toolkit. Pure functions, no Streamlit.

Architecture
  input layer    read_table, syllabus_text, code_syllabus, anonymise
  course layer   course_streams (indicators by stream), final grades
  programme      flags, cross_courses (same students in two courses), gpa_review
  output layer   pdf_report (matplotlib, DejaVu Sans covers Latin and Cyrillic incl. Kazakh), xlsx_export, rubric_docx
"""
from __future__ import annotations
import hashlib, io, math, re, textwrap
import numpy as np
import pandas as pd

SCALE = [(95, "A", 4.0), (90, "A-", 3.67), (85, "B+", 3.33), (80, "B", 3.0), (75, "B-", 2.67), (70, "C+", 2.33), (65, "C", 2.0),
         (60, "C-", 1.67), (55, "D+", 1.33), (50, "D", 1.0), (25, "FX", 0.0), (0, "F", 0.0)]
THRESH = dict(high_above_median=15.0, round_share=100 / 3, sd_max=3.0, sd_mean_min=85.0, two_course_share=20.0, two_course_gap=5.0, r12_min=0.35, small_n=15)
COMPONENTS = {"cw": 0.15, "iw": 0.35, "mc": 0.50}  # shares within the admission rating


def letter(x: float):
    for b, l, g in SCALE:
        if x >= b - 1e-9:
            return l, g
    return "F", 0.0


def to_num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.astype(str).str.replace("\u00a0", "").str.replace(" ", "").str.replace(",", "."), errors="coerce")


# ------------------------------------------------------------------ input layer
def read_table(data: bytes, name: str, header_row: int = 0) -> pd.DataFrame:
    """Read a rating sheet from CSV, XLSX/XLS, DOCX (first large table) or PDF (tables via pdfplumber)."""
    n = name.lower()
    if n.endswith(".csv") or n.endswith(".txt"):
        txt = data.decode("utf-8-sig", errors="replace")
        sep = ";" if txt.count(";") > txt.count(",") else ","
        raw = pd.read_csv(io.StringIO(txt), sep=sep, header=None, dtype=str)
    elif n.endswith(".xlsx") or n.endswith(".xlsm") or n.endswith(".xls"):
        raw = pd.read_excel(io.BytesIO(data), header=None, dtype=str)
    elif n.endswith(".docx"):
        import docx
        d = docx.Document(io.BytesIO(data))
        tabs = [[[c.text.strip() for c in r.cells] for r in t.rows] for t in d.tables]
        if not tabs:
            return pd.DataFrame()
        rows = max(tabs, key=len)
        w = max(len(r) for r in rows)
        raw = pd.DataFrame([r + [""] * (w - len(r)) for r in rows])
    elif n.endswith(".pdf"):
        import pdfplumber
        rows = []
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            for page in pdf.pages:
                for t in page.extract_tables() or []:
                    rows += [[(c or "").replace("\n", " ").strip() for c in r] for r in t]
        if not rows:
            return pd.DataFrame()
        w = max(len(r) for r in rows)
        raw = pd.DataFrame([r + [""] * (w - len(r)) for r in rows])
    else:
        raise ValueError("unsupported file type")
    raw = raw.dropna(how="all").reset_index(drop=True)
    header_row = max(0, min(header_row, len(raw) - 1))
    cols = [str(c).strip() if str(c).strip() not in ("", "nan", "None") else f"col{i + 1}" for i, c in enumerate(raw.iloc[header_row])]
    seen = {}
    for i, c in enumerate(cols):
        seen[c] = seen.get(c, 0) + 1
        if seen[c] > 1:
            cols[i] = f"{c} ({seen[c]})"
    df = raw.iloc[header_row + 1:].copy()
    df.columns = cols
    return df.reset_index(drop=True)


def guess_columns(df: pd.DataFrame) -> dict:
    """Suggest the mapping of columns by header words and by numeric content."""
    g = {}
    low = {c: str(c).lower() for c in df.columns}
    def find(words):
        for c, l in low.items():
            if any(w in l for w in words):
                return c
        return None
    g["student"] = find(["student", "name", "фио", "студент", "аты", "обучающ", "id", "code"])
    g["stream"] = find(["stream", "group", "поток", "групп", "ағын", "топ"])
    g["r1"] = find(["r1", "рк1", "рк 1", "рейтинг 1", "rating 1", "р1", "1-рейтинг", "module 1"])
    g["r2"] = find(["r2", "рк2", "рк 2", "рейтинг 2", "rating 2", "р2", "2-рейтинг", "module 2"])
    g["exam"] = find(["exam", "экзам", "емтихан", "итог", "final control", "ик"])
    if not g["r1"] or not g["r2"]:
        numeric = [c for c in df.columns if to_num(df[c]).between(0, 100).mean() > 0.7]
        numeric = [c for c in numeric if c not in (g.get("exam"),)]
        if not g["r1"] and numeric:
            g["r1"] = numeric[0]
        if not g["r2"] and len(numeric) > 1:
            g["r2"] = numeric[1]
    return g


def syllabus_text(data: bytes, name: str) -> str:
    n = name.lower()
    if n.endswith(".docx"):
        import docx
        d = docx.Document(io.BytesIO(data))
        parts = [p.text for p in d.paragraphs]
        for t in d.tables:
            for r in t.rows:
                parts.append(" | ".join(c.text for c in r.cells))
        return "\n".join(parts)
    if n.endswith(".pdf"):
        import pdfplumber
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            return "\n".join((p.extract_text() or "") for p in pdf.pages)
    return data.decode("utf-8", errors="replace")


KW = {
    "cw": ["classroom", "participation", "attendance", "seminar", "работа на занят", "посещ", "активност", "семинар", "сабақтағы", "қатысу", "белсенділ"],
    "iw": ["independent work", "siw", "iws", "self-study", "срс", "сро", "самостоятельн", "өзіндік жұмыс", "сөж", "бөж"],
    "mc": ["midterm", "mid-term", "рубежн", "рк-1", "рк1", "рк 1", "рк-2", "рк2", "аралық бақылау", "аб1", "аб 1"],
}
CRIT = ["rubric", "criteria", "criterion", "descriptor", "excellent", "satisfactory", "рубрик", "критери", "дескриптор", "отлично", "удовлетвор",
        "критерий", "өте жақсы", "қанағаттанарлық", "деңгей", "уровн", "level"]
AIW = ["artificial intelligence", "chatgpt", "genai", "generative ai", " ai ", "(ai)", "искусствен", "нейросет", " ии ", "(ии)", "жасанды интеллект", " жи "]


NOCRIT = ["task completion", "for completion", "за выполнение", "за сдачу", "за присутствие", "for attendance", "орындағаны үшін"]


def code_syllabus(text: str) -> dict:
    """Suggest whether each component of the admission rating has written criteria, with evidence.
    A component counts as documented when its paragraph or the two following ones carry criteria or level words
    and do not award points for completion. The suggestion is a starting point; the user confirms or corrects it."""
    paras = [re.sub(r"\s+", " ", p).strip() for p in text.split("\n")]
    paras = [p for p in paras if p]
    low = [p.lower() for p in paras]
    out = {}
    for comp, words in KW.items():
        ev, crit, nocrit = [], False, False
        for i, p in enumerate(low):
            if any(w in p for w in words):
                win = " ".join(low[i:i + 3])
                if any(c in win for c in CRIT): crit = True
                if any(c in p for c in NOCRIT): nocrit = True
                if len(ev) < 2 and paras[i] not in ev: ev.append(paras[i][:220])
        out[comp] = {"mentioned": bool(ev), "criteria": crit and not nocrit, "evidence": ev}
    t = " " + " ".join(low) + " "
    ai = "absent"
    if any(w in t for w in AIW):
        ai = "mentioned"
        if re.search(r"(mandatory|required|обязательн|міндетті)", t): ai = "required"
        if re.search(r"(prohibit|not allowed|forbidden|запрещ|не допуска|тыйым)", t): ai = "excluded"
        if re.search(r"(verif|провер|тексер)", t) and ai != "excluded": ai = "required with verification" if ai == "required" else "permitted"
    out["ai"] = ai
    return out


def text_excerpt(text: str, word: str, width: int = 160) -> str:
    i = text.lower().find(word.strip())
    if i < 0:
        return ""
    return re.sub(r"\s+", " ", text[max(0, i - 40): i + width]).strip()


def share_without_criteria(coding: dict) -> float:
    return round(sum(w for c, w in COMPONENTS.items() if not coding.get(c, False)), 2)


def required_for(boundary: float, s: float) -> float:
    return (boundary - 60 * s) / (1 - 0.6 * s)


def anonymise(values, salt: str) -> list:
    return ["S-" + hashlib.sha256((salt + "|" + str(v).strip().lower()).encode()).hexdigest()[:6].upper() for v in values]


# ------------------------------------------------------------------ course layer
def prepare(df: pd.DataFrame, mapping: dict, stream_const: str, anon: bool, salt: str) -> pd.DataFrame:
    out = pd.DataFrame()
    stu = df[mapping["student"]].astype(str).str.strip() if mapping.get("student") else pd.Series([f"row{i + 1}" for i in range(len(df))])
    out["student"] = anonymise(stu, salt) if anon else stu.values
    out["stream"] = (df[mapping["stream"]].astype(str).str.strip().values if mapping.get("stream") else [stream_const or "all"] * len(df))
    out["R1"] = to_num(df[mapping["r1"]]).values
    out["R2"] = to_num(df[mapping["r2"]]).values if mapping.get("r2") else np.nan
    out["exam"] = to_num(df[mapping["exam"]]).values if mapping.get("exam") else np.nan
    out = out.dropna(subset=["R1"])
    out = out[(out["R1"] >= 0) & (out["R1"] <= 100)]
    return out.reset_index(drop=True)


def is_round(x: np.ndarray) -> np.ndarray:
    return np.isclose(np.asarray(x, float) * 2, np.round(np.asarray(x, float) * 2))


def course_streams(d: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for s, g in d.groupby("stream", sort=False):
        x = g["R1"].to_numpy(float)
        both = g[["R1", "R2"]].dropna()
        r12 = both.corr().iloc[0, 1] if len(both) >= 5 and both["R2"].std() > 0 and both["R1"].std() > 0 else np.nan
        rel = 2 * r12 / (1 + r12) if not np.isnan(r12) and r12 > 0 else np.nan
        adm = g[["R1", "R2"]].mean(axis=1, skipna=True)
        fin = np.where(g["exam"].notna(), 0.6 * adm + 0.4 * g["exam"], np.nan)
        rows.append(dict(stream=s, n=len(g), mean=x.mean(), sd=x.std(ddof=1) if len(x) > 1 else np.nan,
                         s90=100 * np.mean(x >= 90), rnd=100 * np.mean(is_round(x)), mean2=g["R2"].mean(), sd2=g["R2"].std(ddof=1),
                         r12=r12, rel=rel, adm=adm.mean(), fin=np.nanmean(fin) if np.isfinite(fin).any() else np.nan))
    return pd.DataFrame(rows)


def final_grades(d: pd.DataFrame) -> pd.DataFrame:
    adm = d[["R1", "R2"]].mean(axis=1, skipna=True)
    out = d[["student", "stream"]].copy()
    out["admission"] = adm.round(2)
    out["exam"] = d["exam"]
    fin = 0.6 * adm + 0.4 * d["exam"]
    out["final"] = fin.round(2)
    gate = d["exam"] < 50
    out["letter"] = [("FX" if g else letter(f)[0]) if not np.isnan(f) else "" for f, g in zip(fin, gate)]
    out["points"] = [(0.0 if g else letter(f)[1]) if not np.isnan(f) else np.nan for f, g in zip(fin, gate)]
    return out


# ------------------------------------------------------------------ programme layer
def cross_courses(lib: dict, min_common: int = 5) -> pd.DataFrame:
    names = list(lib)
    rows = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a = lib[names[i]]["data"].groupby("student")["R1"].mean()
            b = lib[names[j]]["data"].groupby("student")["R1"].mean()
            com = a.index.intersection(b.index)
            if len(com) < min_common:
                continue
            da, db = a[com].to_numpy(), b[com].to_numpy()
            r = np.corrcoef(da, db)[0, 1] if da.std() > 0 and db.std() > 0 else np.nan
            rows.append(dict(a=names[i], b=names[j], n=len(com), mean_a=da.mean(), mean_b=db.mean(), sd_a=da.std(ddof=1), sd_b=db.std(ddof=1),
                             gap5=100 * np.mean(np.abs(da - db) >= THRESH["two_course_gap"]), r=r))
    return pd.DataFrame(rows)


def flags(lib: dict) -> pd.DataFrame:
    rows = []
    for cname, c in lib.items():
        st = course_streams(c["data"])
        st.insert(0, "course", cname)
        rows.append(st)
    if not rows:
        return pd.DataFrame()
    allst = pd.concat(rows, ignore_index=True)
    med = allst["s90"].median()
    cc = cross_courses(lib)
    two = {}
    for _, r in cc.iterrows():
        if r.gap5 >= THRESH["two_course_share"]:
            two.setdefault(r.a, []).append(r.b); two.setdefault(r.b, []).append(r.a)
    f_high = allst["s90"] > med + THRESH["high_above_median"]
    f_round = allst["rnd"] > THRESH["round_share"]
    f_comp = (allst["sd"] <= THRESH["sd_max"]) & (allst["mean"] > THRESH["sd_mean_min"])
    f_two = allst["course"].map(lambda c: c in two)
    f_r12 = allst["r12"] < THRESH["r12_min"]
    allst["f_high"], allst["f_round"], allst["f_comp"], allst["f_two"], allst["f_r12"] = f_high, f_round, f_comp, f_two, f_r12.fillna(False)
    allst["n_flags"] = allst[["f_high", "f_round", "f_comp", "f_two", "f_r12"]].sum(axis=1).astype(int)
    allst["rule15"] = allst["s90"] > 15
    allst["small"] = allst["n"] < THRESH["small_n"]
    allst.attrs["median90"] = med
    return allst


def gpa_review(lib: dict, band: float = 0.25, threshold: float = 3.5) -> pd.DataFrame:
    parts = []
    for cname, c in lib.items():
        fg = final_grades(c["data"]).dropna(subset=["final"])
        if fg.empty:
            continue
        fg["credits"] = c.get("credits", 5)
        fg["exam_points"] = [letter(e)[1] if e >= 50 else 0.0 for e in fg["exam"]]
        fg["course"] = cname
        parts.append(fg)
    if not parts:
        return pd.DataFrame()
    a = pd.concat(parts)
    g = a.groupby("student").apply(lambda d: pd.Series(dict(courses=len(d), gpa=(d.points * d.credits).sum() / d.credits.sum(),
                                                            exam_gpa=(d.exam_points * d.credits).sum() / d.credits.sum())), include_groups=False).reset_index()
    g = g[g.courses >= 2]
    g["near"] = (g.gpa - threshold).abs() <= band
    g["disagree"] = (g.gpa >= threshold) != (g.exam_gpa >= threshold)
    return g.sort_values("gpa", ascending=False).reset_index(drop=True)


def boundary_risk(mean: float, sd: float, rel: float, bound: float, n: int = 200_000, seed: int = 11):
    rng = np.random.default_rng(seed)
    t = mean + sd * math.sqrt(rel) * rng.standard_normal(n)
    o = t + sd * math.sqrt(1 - rel) * rng.standard_normal(n)
    above = o >= bound
    return float(np.mean((o >= bound) != (t >= bound))), float(np.mean(~(t[above] >= bound))) if above.any() else 0.0


def demo_library(seed: int = 7) -> dict:
    """Hypothetical group of 26 students in four courses taught to the same streams, for demonstration."""
    rng = np.random.default_rng(seed)
    n = 26
    ability = rng.standard_normal(n)
    ids = [f"S-{k:03d}" for k in range(1, n + 1)]
    streams = ["G1"] * 13 + ["G2"] * 13
    spec = {"Course X": (85, 6.5, 0.0, 0.7, (True, True, True), 5), "Course Y": (89.5, 2.8, 0.45, 0.25, (False, False, False), 5),
            "Course Z": (86, 5.5, 0.1, 0.6, (False, True, False), 4), "Course W": (87.5, 4.0, 0.35, 0.45, (False, True, True), 6)}
    lib = {}
    for cname, (mu, sd, rnd, rho, crit, cr) in spec.items():
        z1 = math.sqrt(rho) * ability + math.sqrt(1 - rho) * rng.standard_normal(n)
        z2 = math.sqrt(rho) * ability + math.sqrt(1 - rho) * rng.standard_normal(n)
        r1 = np.clip(mu + sd * z1, 55, 100); r2 = np.clip(mu + sd * 1.15 * z2, 55, 100)
        m = rng.random(n) < rnd
        r1 = np.where(m, np.round(r1 * 2) / 2, np.round(r1, 2) + 0.01 * is_round(np.round(r1, 2)))
        exam = np.clip(82 + 8 * ability + 6 * rng.standard_normal(n), 40, 100).round(0)
        d = pd.DataFrame(dict(student=ids, stream=streams, R1=r1.round(2), R2=r2.round(2), exam=exam))
        lib[cname] = dict(data=d, credits=cr, coding=dict(cw=crit[0], iw=crit[1], mc=crit[2]), ai="permitted" if cname != "Course Y" else "required",
                          source="demo", syllabus=None)
    return lib


# ------------------------------------------------------------------ output layer
INKC, AIC, TETC, BENC, ODOC, RIKC = "#2B2B2B", "#165E83", "#17184B", "#8F2E14", "#8A6420", "#888E7E"


def pdf_report(lib: dict, S: dict) -> bytes:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": INKC, "axes.labelcolor": INKC, "xtick.color": INKC, "ytick.color": INKC})
    fl = flags(lib)
    cc = cross_courses(lib)
    gr = gpa_review(lib)
    buf = io.BytesIO()
    W, H = 8.27, 11.69

    def page(title):
        fig = plt.figure(figsize=(W, H))
        fig.text(0.08, 0.955, S["rep_title"], fontsize=8, color=INKC)
        fig.add_artist(plt.Line2D([0.08, 0.92], [0.948, 0.948], color=RIKC, lw=0.6))
        fig.text(0.08, 0.915, title, fontsize=15, color=TETC, fontweight="bold", family="DejaVu Serif")
        return fig

    def para(fig, y, text, size=9, width=105, color=INKC):
        for line in textwrap.wrap(text, width):
            fig.text(0.08, y, line, fontsize=size, color=color)
            y -= 0.017 * size / 9
        return y - 0.01

    def table(fig, top, df, colw=None, height=None, fs=7.2):
        ax = fig.add_axes([0.08, 0.06, 0.84, top - 0.06]); ax.axis("off")
        t = ax.table(cellText=df.values.tolist(), colLabels=list(df.columns), loc="upper left", cellLoc="center", colLoc="center", colWidths=colw)
        t.auto_set_font_size(False); t.set_fontsize(fs); t.scale(1, 1.35)
        for (r, c), cell in t.get_celld().items():
            cell.set_edgecolor("#C9CCC3"); cell.set_linewidth(0.4)
            if r == 0:
                cell.set_facecolor("#EBF6F7"); cell.set_text_props(color=TETC, fontweight="bold")
        return t

    with PdfPages(buf) as pdf:
        # cover
        fig = plt.figure(figsize=(W, H))
        fig.patches.append(plt.Rectangle((0, 0), 1, 0.36, transform=fig.transFigure, color=TETC))
        fig.patches.append(plt.Rectangle((0, 0.36), 1, 0.004, transform=fig.transFigure, color="#C39143"))
        fig.text(0.08, 0.30, S["rep_kicker"].upper(), color="#C39143", fontsize=9, fontweight="bold")
        fig.text(0.08, 0.25, S["rep_title"], color="white", fontsize=20, fontweight="bold", family="DejaVu Serif")
        fig.text(0.08, 0.21, pd.Timestamp.now().strftime("%d.%m.%Y"), color="white", fontsize=10)
        y = 0.86
        fig.text(0.08, 0.9, S["rep_courses"], fontsize=11, color=TETC, fontweight="bold")
        for cname, c in lib.items():
            d = c["data"]
            fig.text(0.08, y, f"{cname}: {d['stream'].nunique()} {S['rep_streams']}, {len(d)} {S['rep_records']}, {S['rep_credits']} {c.get('credits', 5)}", fontsize=9.5, color=INKC)
            y -= 0.025
        y -= 0.02
        y = para(fig, y, S["rep_privacy"], 9)
        y = para(fig, y, S["rep_flagnote"], 9, color=BENC)
        pdf.savefig(fig); plt.close(fig)

        # summary of flags
        if not fl.empty:
            fig = page(S["rep_sum"])
            y = para(fig, 0.88, S["rep_sum_note"].format(m=fl.attrs["median90"]), 8.5)
            show = pd.DataFrame({S["c_course"]: fl.course, S["c_stream"]: fl.stream, "n": fl.n, S["c_mean"]: fl["mean"].round(1), "SD": fl.sd.round(1),
                                 "90+ %": fl.s90.round(0).astype(int), S["c_round"]: fl.rnd.round(0).astype(int), "R1–R2": fl.r12.round(2), S["c_rel"]: fl.rel.round(2),
                                 S["c_flags"]: fl["n_flags"], "15%": fl.rule15.map({True: "✓", False: ""})}).fillna("–")
            t = table(fig, y - 0.01, show)
            for i, f in enumerate(fl["n_flags"], start=1):
                if f >= 2:
                    for j in range(show.shape[1]):
                        t[(i, j)].set_text_props(color=BENC, fontweight="bold")
            pdf.savefig(fig); plt.close(fig)

        # per course
        for cname, c in lib.items():
            d = c["data"]
            fig = page(cname)
            coding = c.get("coding", {})
            s = share_without_criteria(coding)
            y = para(fig, 0.885, f"{S['rep_share']}: {s:.2f}. {S['rep_req']}: {required_for(90, s):.1f}. AI: {c.get('ai', '–')}.", 9)
            ax = fig.add_axes([0.1, 0.52, 0.82, 0.3])
            streams = list(dict.fromkeys(d["stream"]))
            rng = np.random.default_rng(1)
            for k, st in enumerate(streams):
                g = d[d.stream == st]
                for col, off, mk in (("R1", -0.15, "o"), ("R2", 0.15, "s")):
                    v = g[col].dropna().to_numpy()
                    if len(v) == 0: continue
                    yy = k + off + rng.uniform(-0.06, 0.06, len(v))
                    rd = is_round(v)
                    ax.scatter(v[~rd], yy[~rd], s=12, color=AIC if col == "R1" else RIKC, marker=mk, linewidths=0)
                    ax.scatter(v[rd], yy[rd], s=16, facecolors="none", edgecolors=BENC, marker=mk, linewidths=0.8)
            for b in (85, 90, 95):
                ax.axvline(b, color=RIKC, lw=0.6, ls=":")
            ax.set_yticks(range(len(streams))); ax.set_yticklabels(streams); ax.set_xlim(50, 100); ax.invert_yaxis()
            ax.set_xlabel(S["rep_axis"]); ax.spines[["top", "right"]].set_visible(False)
            fig.text(0.1, 0.835, S["rep_fig_note"], fontsize=7.5, color=INKC)
            st = course_streams(d)
            show = pd.DataFrame({S["c_stream"]: st.stream, "n": st.n, "R1": st["mean"].round(1), "SD1": st.sd.round(1), "R2": st.mean2.round(1), "SD2": st.sd2.round(1),
                                 "90+ %": st.s90.round(0), S["c_round"]: st.rnd.round(0), S["c_rel"]: st.rel.round(2), S["c_final"]: st.fin.round(1)}).fillna("–")
            table(fig, 0.46, show)
            pdf.savefig(fig); plt.close(fig)

        # cross courses
        if not cc.empty:
            fig = page(S["rep_cross"])
            y = para(fig, 0.88, S["rep_cross_note"], 8.5)
            show = pd.DataFrame({"A": cc.a, "B": cc.b, "n": cc.n, "Mean A": cc.mean_a.round(1), "Mean B": cc.mean_b.round(1), "SD A": cc.sd_a.round(1), "SD B": cc.sd_b.round(1),
                                 "≥5, %": cc.gap5.round(0), "r": cc.r.round(2)}).fillna("–")
            table(fig, y - 0.01, show)
            pdf.savefig(fig); plt.close(fig)

        # GPA review
        if not gr.empty:
            fig = page(S["rep_gpa"])
            y = para(fig, 0.88, S["rep_gpa_note"], 8.5)
            near = gr[gr.near]
            show = pd.DataFrame({S["c_student"]: near.student, S["c_courses"]: near.courses.astype(int), "GPA": near.gpa.round(2), S["c_examgpa"]: near.exam_gpa.round(2),
                                 S["c_disagree"]: near.disagree.map({True: "✓", False: ""})})
            if show.empty:
                para(fig, y, S["rep_none"], 9)
            else:
                table(fig, y - 0.01, show.head(40))
            pdf.savefig(fig); plt.close(fig)

        # method
        fig = page(S["rep_method"])
        y = 0.88
        for t_ in S["rep_method_text"]:
            y = para(fig, y, t_, 9)
        pdf.savefig(fig); plt.close(fig)
    return buf.getvalue()


def xlsx_export(lib: dict) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as xw:
        fl = flags(lib)
        if not fl.empty:
            fl.drop(columns=[c for c in fl.columns if c.startswith("f_")]).round(3).to_excel(xw, sheet_name="streams", index=False)
        cross_courses(lib).round(3).to_excel(xw, sheet_name="cross_courses", index=False)
        gpa_review(lib).round(3).to_excel(xw, sheet_name="gpa_review", index=False)
        for cname, c in lib.items():
            final_grades(c["data"]).to_excel(xw, sheet_name=re.sub(r"[\\/*?:\[\]]", "_", cname)[:31], index=False)
    return buf.getvalue()


def rubric_docx(title: str, criteria: pd.DataFrame, levels: list, shares: list) -> bytes:
    """criteria: columns name, weight, and one descriptor column per level."""
    import docx
    from docx.shared import Pt, RGBColor
    d = docx.Document()
    st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10)
    h = d.add_paragraph(); r = h.add_run(title); r.bold = True; r.font.size = Pt(14); r.font.color.rgb = RGBColor(0x17, 0x18, 0x4B)
    t = d.add_table(rows=1, cols=2 + len(levels)); t.style = "Table Grid"
    hdr = ["Criterion", "Weight"] + [f"{l} ({s}%)" for l, s in zip(levels, shares)]
    for i, x in enumerate(hdr):
        t.rows[0].cells[i].text = x
    for _, row in criteria.iterrows():
        cells = t.add_row().cells
        cells[0].text = str(row.iloc[0]); cells[1].text = str(row.iloc[1])
        for k in range(len(levels)):
            w = pd.to_numeric(row.iloc[1], errors="coerce")
            pts = "" if pd.isna(w) else f"{w * shares[k] / 100:g} pts. "
            desc = str(row.iloc[2 + k]) if 2 + k < len(row) and str(row.iloc[2 + k]) not in ("nan", "None") else ""
            cells[2 + k].text = pts + desc
    d.add_paragraph("Points of a level = weight of the criterion × share of the level. The task score is the sum over criteria.")
    b = io.BytesIO(); d.save(b)
    return b.getvalue()
