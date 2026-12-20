"""Admission Rating Toolkit: electronic edition of the handbook «Composing and Auditing the Admission Rating».
Interface layer (Streamlit). All calculations live in engine.py."""
import json
import secrets
import numpy as np
import pandas as pd
import streamlit as st
import engine as E

st.set_page_config(page_title="Admission Rating Toolkit", page_icon="▦", layout="wide")
INK, AI, TETSU, BEN, ODO, RIK, KIN, AIJ = "#2B2B2B", "#165E83", "#17184B", "#8F2E14", "#8A6420", "#888E7E", "#FBFAF5", "#EBF6F7"
import base64, pathlib
import altair as alt
ASSETS = pathlib.Path(__file__).parent / "assets"


@st.cache_resource
def b64(name):
    p = ASSETS / name
    if not p.exists():
        p = ASSETS.parent / name
    return base64.b64encode(p.read_bytes()).decode()


HERO, WAVE, FRET, SEAL = b64("hero.jpg"), b64("wave.png"), b64("fret.png"), b64("seal.png")
st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif:wght@500;700&family=Noto+Sans:wght@400;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, p, li, label, input, textarea {{ font-family: 'Noto Sans', 'DejaVu Sans', Arial, sans-serif; }}
html, body {{ font-size: 16px; line-height: 1.7; }}
[data-testid="stAppViewContainer"] {{ background-color: {KIN}; background-image: url(data:image/png;base64,{WAVE}); background-size: 104px 52px; }}
[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ background: rgba(251,250,245,.94); border: 1px solid #E3DCC8; border-top: 0; padding: 0 2.2rem 2.4rem 2.2rem !important; max-width: 1180px; box-shadow: none; }}
[data-testid="stSidebar"] {{ background-color: {TETSU}; background-image: url(data:image/png;base64,{FRET}); background-size: 80px 80px; border-right: 3px solid #C39143; }}
[data-testid="stSidebar"] * {{ color: #EEE8D8 !important; }}
[data-testid="stSidebar"] [role="radiogroup"] label {{ padding: .28rem .4rem; border-bottom: 1px solid rgba(195,145,67,.18); }}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background: rgba(195,145,67,.12); }}
.side-brand {{ display: flex; align-items: center; gap: .7rem; margin: .2rem 0 1rem 0; }}
.side-brand img {{ width: 46px; height: 46px; }}
.side-brand div {{ font-family: 'Noto Serif', Georgia, serif; font-weight: 700; line-height: 1.25; font-size: .98rem; }}
h1, h2, h3, .hero-title, .band-title {{ font-family: 'Noto Serif', Georgia, serif !important; color: {TETSU}; line-height: 1.35; }}
h2, h3 {{ border-bottom: 1px solid #D9D3C3; padding-bottom: .25rem; margin-top: 1.4rem; }}
.hero {{ position: relative; margin: 0 -2.2rem 1.6rem -2.2rem; min-height: 300px; background: {TETSU} url(data:image/jpeg;base64,{HERO}) right center / cover no-repeat; color: #F5F1E6; padding: 2.4rem 2.4rem 2rem 2.4rem; }}
.hero .seal {{ width: 74px; height: 74px; margin-bottom: 1rem; }}
.hero .kick {{ color: #D9AE62; letter-spacing: .24em; font-size: .78rem; font-weight: 700; text-transform: uppercase; }}
.hero .hero-title {{ color: #FFFFFF !important; font-size: 2.35rem; font-weight: 700; margin: .25rem 0 .6rem 0; max-width: 34rem; }}
.hero p {{ color: #E4E0D4; max-width: 36rem; font-size: 1rem; line-height: 1.65; }}
.band {{ margin: 0 -2.2rem 1.4rem -2.2rem; height: 132px; background: {TETSU} url(data:image/jpeg;base64,{HERO}) right 30% / cover no-repeat; display: flex; align-items: flex-end; padding: 0 2.2rem 1.1rem 2.2rem; }}
.band .band-title {{ color: #FFFFFF !important; font-size: 1.75rem; font-weight: 700; margin: 0; }}
.band .kick {{ color: #D9AE62; letter-spacing: .2em; font-size: .72rem; font-weight: 700; text-transform: uppercase; margin-bottom: .2rem; }}
.card {{ background: #FFFFFF; border: 1px solid #D6E2E7; border-left: 4px solid {AI}; padding: .9rem 1.1rem; margin: .35rem 0 .8rem 0; }}
.pr {{ display: grid; grid-template-columns: 2.4rem 1fr; gap: .2rem .8rem; padding: .55rem 0; border-top: 1px solid #DDD6C4; }}
.pr .n {{ font-family: 'Noto Serif', Georgia, serif; font-size: 1.6rem; font-weight: 700; color: {AI}; line-height: 1.1; }}
.quote {{ color: {AI}; font-style: italic; font-family: 'Noto Serif', Georgia, serif; margin: 1rem 0 .2rem 1.2rem; border-left: 3px solid #C39143; padding-left: 1rem; }}
.by {{ text-align: right; font-size: .9rem; margin-bottom: 1rem; }}
.ev {{ background: #FFFFFF; border: 1px solid #E2D6BC; border-left: 3px solid #C39143; padding: .5rem .8rem; font-size: .9rem; margin: .2rem 0; }}
div[data-testid="stMetric"] {{ background: #FFFFFF; border: 1px solid #D6E2E7; border-top: 3px solid {AI}; padding: .7rem 1rem; }}
div[data-testid="stMetricValue"] {{ color: {TETSU}; font-family: 'Noto Serif', Georgia, serif; }}
.stButton button, .stDownloadButton button {{ border-radius: 2px; border: 1px solid {AI}; }}
[data-testid="stExpander"] {{ background: #FFFFFF; border-radius: 2px; }}
</style>""", unsafe_allow_html=True)


def band(title):
    st.markdown(f"<div class='band'><div><div class='kick'>{L['kicker']}</div><div class='band-title'>{title}</div></div></div>", unsafe_allow_html=True)


PAL = [AI, BEN, "#C39143", TETSU, "#6A8F6B", RIK]
def chart(c, h=None):
    c = c.configure_view(stroke=None).configure_axis(labelFont="Noto Sans", titleFont="Noto Sans", labelColor=INK, titleColor=INK, gridColor="#E6E1D3", domainColor="#9AA0A6") \
        .configure_legend(labelFont="Noto Sans", titleFont="Noto Sans", orient="bottom").configure_title(font="Noto Serif", color=TETSU, anchor="start")
    st.altair_chart(c, width="stretch", **({"height": h} if h else {}))

T = {
"en": dict(
 pages=["Overview", "Course library", "Analysis and report", "Final grade", "Share without criteria", "Rubric builder", "Boundary risk", "Checklists"],
 kicker="Electronic edition of the methodological handbook", title="Admission Rating Toolkit",
 intro="The toolkit turns the procedures of the handbook «Composing and Auditing the Admission Rating» into calculations. A teacher or a department adds courses to a temporary library by uploading rating sheets and syllabi, runs the audit for all courses at once and downloads a report in PDF and a workbook in XLSX.",
 how_h="How to use", how=["Course library: upload a rating sheet (CSV, XLSX, DOCX or PDF table) and, optionally, the syllabus of each course. Map the columns once, confirm the coding of the syllabus and add the course.", "Analysis and report: indicators by stream, flags, comparison of the same students across courses, review of students near the GPA threshold, PDF and XLSX downloads.", "Tools: final grade, share of points without criteria, rubric builder with export to Word, risk of misplaced decisions at a boundary, checklists."],
 privacy="Data stay in your browser session and are not stored on the server. Names can be replaced by codes on upload; the same name receives the same code in every course of the session, so students remain comparable across courses. Save the library to a file to continue later.",
 principles_h="Seven principles of a measuring rating",
 principles=["Every point of the admission rating is awarded against a written criterion.", "Compliance is a condition of admission, not a source of points.", "Midterm control is described as fully as the examination.", "Rubric levels convert into points by a fixed rule.", "Formative feedback stays separate from summative points.", "The use of artificial intelligence is either assessed or excluded.", "A decision at a threshold rests on more than one measure."],
 quote="The more any quantitative social indicator is used for social decision-making, the more subject it will be to corruption pressures and the more apt it will be to distort and corrupt the social processes it is intended to monitor.", quote_by="D.T. Campbell (1979, p. 85)",
 lib_h="Course library", add_h="Add a course", f_sheet="Rating sheet", f_syl="Syllabus (optional)", hdr_row="Header row in the file", preview="Preview",
 map_h="Columns", c_student="Student (name or ID)", c_stream="Stream or group", c_r1="First module rating R1", c_r2="Second module rating R2", c_exam="Examination", none="— not in the file —",
 stream_const="Stream name when the file has no stream column", anon="Replace names with codes", cname="Course name", credits="Credits",
 syl_h="Syllabus coding", syl_note="Suggested from the text of the syllabus. Confirm or correct each line: a component counts as documented when the syllabus describes criteria and levels for it.",
 comp={"cw": "Classroom work (15%)", "iw": "Independent work (35%)", "mc": "Midterm control (50%)"}, crit_yes="criteria documented", evidence="Evidence in the syllabus",
 ai_opt="Use of AI", ai_vals=["absent", "excluded", "permitted", "required", "required with verification", "mentioned"],
 add_btn="Add to library", added="Course added.", need_r1="Choose at least the column with R1.", in_lib="Courses in the library", remove="Remove", empty="The library is empty.",
 demo_btn="Load a demonstration library", save_btn="Save library (JSON)", load_lbl="Restore a saved library", loaded="Library restored.",
 an_h="Analysis and report", an_empty="Add at least one course to the library.", st_h="Indicators by stream", st_note="Thresholds: share at 90+ above the median of all streams by 15 points; more than a third round ratings; SD ≤ 3 with mean > 85; a fifth of the same students differ by ≥ 5 points in another course; R1–R2 correlation < 0.35. A flag is a reason for review, not a finding of error.",
 median="Median share of ratings at 90 and above", small="Streams with fewer than 15 students: read the individual ratings before any conclusion.",
 cross_h="Same students in two courses", cross_note="Pairs of courses that share at least five students. «≥5, %» is the share of shared students whose R1 differs by five points or more.",
 code_h="Composition of the admission rating by syllabus", share="Share without criteria", req="Achievement needed for A-",
 gpa_h="Students near the GPA threshold of 3.5", gpa_note="GPA over the courses of the library that have examination scores, weighted by credits, compared with the GPA of examination grades alone. Students within 0.25 of 3.5 are listed; a tick marks disagreement between the two measures.",
 gpa_none="No course in the library has examination scores yet, or no student is near the threshold.",
 dl_pdf="Download report (PDF)", dl_xlsx="Download workbook (XLSX)", building="Building the report…",
 cols=dict(course="Course", stream="Stream", mean="Mean R1", sd="SD R1", s90="90+ %", rnd="Round %", r12="R1–R2", rel="Reliability", flags="Flags", rule15="15% rule", student="Student", courses="Courses", gpa="GPA", exam_gpa="Exam GPA", disagree="Disagree"),
 g_h="Final grade", g_note="Current control = 0.3 × classroom work + 0.7 × independent work; module rating = (current + midterm) ÷ 2; admission rating = mean of the two module ratings; final grade = 0.6 × admission rating + 0.4 × examination.",
 m1="Module 1", m2="Module 2", cw="Classroom work", iw="Independent work", mc="Midterm control", ex="Examination", cur="Current control", mod="Module rating", adm="Admission rating", fin="Final grade", letter="Letter", gp="Grade point",
 gate_iw="Independent work below 50 bars the student from midterm control in this module.", gate_mc="Midterm control below 50: the module is not passed.", gate_ex="Examination below 50: the result is FX, re-sitting under the academic policy.",
 s_h="Share of points without criteria", s_q="Which components of the admission rating are awarded against written criteria?", s_val="Share without criteria", s_ok="Within the recommended limit of 0.2.", s_bad="Above the recommended limit of 0.2: revise the design.", s_tab="Achievement required for the upper letters", s_custom="Explore any share",
 r_h="Rubric builder", r_title="Title of the task", r_levels="Shares of the levels, %", r_crit="Criteria, weights and descriptors", r_student="Score one student", r_score="Score of the task", r_warn="Weights should add up to 100.", r_dl="Download rubric (Word)",
 lv=["Excellent", "Good", "Adequate", "Weak", "Absent"], crit_names=["Analysis of sources", "Verification of claims", "Argument and structure", "Language and referencing"], c_crit="Criterion", c_w="Weight", c_lvl="Level reached",
 b_h="Risk of misplaced decisions at a boundary", b_mean="Mean of ratings", b_sd="Spread of ratings (SD)", b_rel="Reliability", b_bound="Boundary", b_wrong="On the wrong side of the boundary", b_unearned="Of those above the boundary, not above it on the stable level",
 b_note="Simulation of 200,000 students with normally distributed stable levels and random parts; the estimates indicate an order of magnitude.", b_shep="Share on the wrong side of a boundary through the middle of the distribution (Sheppard, 1899)",
 ch_h="Checklists", ch_t="Teacher, before submitting a syllabus", ch_c="Academic committee, before approval", done="checked",
 ch_teacher=["Every component of the admission rating refers to stated learning outcomes.", "Every graded task has an analytic rubric with criteria and levels.", "Rubric levels convert into points by a fixed rule published in the syllabus.", "Midterm control is described by format, tasks, outcomes and rubric.", "Attendance and submission act as conditions and earn no points.", "The share of points without criteria does not exceed 0.2.", "The letter scale describes the outcomes of this course.", "The option for AI is stated for every task of independent work.", "The date by which feedback on each task is returned is stated."],
 ch_comm=["The letter scale and the rubrics describe the outcomes of the given course.", "Every component of the admission rating has documented criteria.", "The share of points without criteria stays within 0.2.", "Midterm control has a format, tasks and a rubric.", "The option for AI is stated and matches the outcomes of the course.", "The rule converting levels into points is the one adopted by the department.", "Feedback dates are stated and do not exceed two weeks.", "The syllabus carries the date and number of the minutes of approval."],
 rep=dict(rep_title="Audit of admission ratings", rep_kicker="Admission Rating Toolkit", rep_courses="Courses in the report", rep_streams="streams", rep_records="records", rep_credits="credits",
  rep_privacy="Student identifiers in this report are codes generated in the session; the toolkit does not store data.", rep_flagnote="A flag is a reason for review and not a finding of error. The review changes the design of a course for the future; announced grades stand.",
  rep_sum="Indicators and flags by stream", rep_sum_note="Median share of ratings at 90 and above across all streams: {m:.1f}%. Rows in red carry two or more flags.", c_course="Course", c_stream="Stream", c_mean="Mean R1", c_round="Round %", c_rel="Reliab.", c_flags="Flags",
  rep_share="Share of the admission rating without criteria", rep_req="achievement needed for A-", rep_axis="Admission rating, points", rep_fig_note="Circles R1, squares R2; open red marks are whole or half points; dotted lines at 85, 90 and 95.", c_final="Final",
  rep_cross="Same students in two courses", rep_cross_note="Pairs of courses that share at least five students; «≥5, %» is the share of shared students whose R1 differs by five points or more, r the correlation of their R1.",
  rep_gpa="Students near the GPA threshold of 3.5", rep_gpa_note="GPA over the courses of the library with examination scores, weighted by credits, compared with the GPA of examination grades; ticks mark disagreement.", c_student="Student", c_courses="Courses", c_examgpa="Exam GPA", c_disagree="Disagree", rep_none="No student within 0.25 of 3.5.",
  rep_method="Method and thresholds", rep_method_text=["Indicators are calculated on the first module rating R1, the agreement of R1 and R2 after the second module.", "A stream is flagged when its share of ratings at 90 and above exceeds the median of all streams by 15 points, when more than a third of its ratings are whole or half points, when its spread is 3 points or less with a mean above 85, when a fifth of the same students differ by five points or more in another course, and when the correlation of R1 and R2 is below 0.35.", "Reliability is estimated from the R1–R2 correlation by the Spearman–Brown relation. In streams of fewer than 15 students indicators are read together with individual ratings.", "Source: Kairolla, A., Sultan, I., Sulimenko, A., Kablashimov, A., & Erkembekov, B. (2026). Composing and auditing the admission rating: Criterion-referenced course assessment [Methodological handbook]. Ablai Khan Kazakh University of International Relations and World Languages."]),
),
"ru": dict(
 pages=["Обзор", "Библиотека дисциплин", "Анализ и отчёт", "Итоговая оценка", "Доля баллов без критериев", "Конструктор рубрики", "Риск у границы", "Контрольные листы"],
 kicker="Электронное издание методического пособия", title="Инструменты рейтинга допуска",
 intro="Инструменты превращают процедуры пособия «Составление и аудит рейтинга допуска» в расчёты. Преподаватель или кафедра добавляет дисциплины во временную библиотеку, загружая ведомости рейтингов и силлабусы, проводит аудит сразу по всем дисциплинам и скачивает отчёт в PDF и рабочую книгу в XLSX.",
 how_h="Как пользоваться", how=["Библиотека дисциплин: загрузите ведомость (CSV, XLSX, таблица DOCX или PDF) и при желании силлабус каждой дисциплины. Один раз сопоставьте столбцы, подтвердите кодирование силлабуса и добавьте дисциплину.", "Анализ и отчёт: показатели по потокам, флаги, сравнение одних и тех же студентов в разных дисциплинах, студенты у порога GPA, выгрузка PDF и XLSX.", "Инструменты: итоговая оценка, доля баллов без критериев, конструктор рубрики с выгрузкой в Word, риск ошибочных решений у границы, контрольные листы."],
 privacy="Данные остаются в сессии браузера и не сохраняются на сервере. Имена можно заменить кодами при загрузке; одно и то же имя получает один и тот же код во всех дисциплинах сессии, поэтому студенты остаются сопоставимыми. Чтобы продолжить позже, сохраните библиотеку в файл.",
 principles_h="Семь принципов измеряющего рейтинга",
 principles=["Каждый балл рейтинга допуска начисляется по письменному критерию.", "Исполнительность есть условие допуска, а не источник баллов.", "Рубежный контроль описывается так же полно, как экзамен.", "Уровни рубрики переводятся в баллы по фиксированному правилу.", "Формирующая обратная связь отделена от итоговых баллов.", "Использование искусственного интеллекта либо оценивается, либо исключается.", "Решение у порога опирается более чем на одно измерение."],
 quote="Чем шире количественный социальный показатель используется для принятия социальных решений, тем сильнее он подвержен давлению искажения и тем вероятнее он искажает и разрушает социальные процессы, которые призван отслеживать.", quote_by="Д.Т. Кэмпбелл (Campbell, 1979, p. 85), перевод авторов",
 lib_h="Библиотека дисциплин", add_h="Добавить дисциплину", f_sheet="Ведомость рейтингов", f_syl="Силлабус (необязательно)", hdr_row="Строка заголовков в файле", preview="Просмотр",
 map_h="Столбцы", c_student="Студент (ФИО или код)", c_stream="Поток или группа", c_r1="Рейтинг первого модуля R1", c_r2="Рейтинг второго модуля R2", c_exam="Экзамен", none="— нет в файле —",
 stream_const="Название потока, если в файле нет столбца потока", anon="Заменить имена кодами", cname="Название дисциплины", credits="Кредиты",
 syl_h="Кодирование силлабуса", syl_note="Предложено по тексту силлабуса. Подтвердите или исправьте каждую строку: составляющая считается документированной, если силлабус описывает для неё критерии и уровни.",
 comp={"cw": "Работа на занятиях (15%)", "iw": "Самостоятельная работа (35%)", "mc": "Рубежный контроль (50%)"}, crit_yes="критерии документированы", evidence="Фрагменты силлабуса",
 ai_opt="Использование ИИ", ai_vals=["absent", "excluded", "permitted", "required", "required with verification", "mentioned"],
 add_btn="Добавить в библиотеку", added="Дисциплина добавлена.", need_r1="Выберите хотя бы столбец с R1.", in_lib="Дисциплины в библиотеке", remove="Удалить", empty="Библиотека пуста.",
 demo_btn="Загрузить демонстрационную библиотеку", save_btn="Сохранить библиотеку (JSON)", load_lbl="Восстановить сохранённую библиотеку", loaded="Библиотека восстановлена.",
 an_h="Анализ и отчёт", an_empty="Добавьте в библиотеку хотя бы одну дисциплину.", st_h="Показатели по потокам", st_note="Пороги: доля 90+ выше медианы всех потоков на 15 пунктов; более трети круглых рейтингов; SD ≤ 3 при среднем > 85; пятая часть тех же студентов расходится на ≥ 5 баллов в другой дисциплине; корреляция R1–R2 < 0,35. Флаг есть повод для проверки, а не установленная ошибка.",
 median="Медиана доли рейтингов 90 и выше", small="Потоки менее 15 студентов: до любого вывода прочитайте отдельные рейтинги.",
 cross_h="Одни и те же студенты в двух дисциплинах", cross_note="Пары дисциплин, у которых не меньше пяти общих студентов. «≥5, %» есть доля общих студентов, чей R1 различается на пять баллов и более.",
 code_h="Состав рейтинга допуска по силлабусам", share="Доля без критериев", req="Достижение, нужное для A-",
 gpa_h="Студенты у порога GPA 3,5", gpa_note="GPA по дисциплинам библиотеки с экзаменационными баллами, взвешенный по кредитам, в сравнении с GPA только экзаменационных оценок. Показаны студенты в пределах 0,25 от 3,5; галочка отмечает расхождение двух измерений.",
 gpa_none="В библиотеке пока нет дисциплин с экзаменационными баллами либо нет студентов у порога.",
 dl_pdf="Скачать отчёт (PDF)", dl_xlsx="Скачать рабочую книгу (XLSX)", building="Отчёт формируется…",
 cols=dict(course="Дисциплина", stream="Поток", mean="Среднее R1", sd="SD R1", s90="90+ %", rnd="Круглые %", r12="R1–R2", rel="Надёжность", flags="Флаги", rule15="Правило 15%", student="Студент", courses="Дисциплин", gpa="GPA", exam_gpa="GPA экзаменов", disagree="Расхождение"),
 g_h="Итоговая оценка", g_note="Текущий контроль = 0,3 × работа на занятиях + 0,7 × самостоятельная работа; рейтинг модуля = (текущий + рубежный) ÷ 2; рейтинг допуска = среднее двух модулей; итоговая оценка = 0,6 × рейтинг допуска + 0,4 × экзамен.",
 m1="Модуль 1", m2="Модуль 2", cw="Работа на занятиях", iw="Самостоятельная работа", mc="Рубежный контроль", ex="Экзамен", cur="Текущий контроль", mod="Рейтинг модуля", adm="Рейтинг допуска", fin="Итоговая оценка", letter="Буква", gp="Балл GPA",
 gate_iw="Самостоятельная работа ниже 50 закрывает допуск к рубежному контролю в этом модуле.", gate_mc="Рубежный контроль ниже 50: модуль не сдан.", gate_ex="Экзамен ниже 50: результат FX, пересдача по академической политике.",
 s_h="Доля баллов без критериев", s_q="Какие составляющие рейтинга допуска оцениваются по письменным критериям?", s_val="Доля без критериев", s_ok="В пределах рекомендуемого порога 0,2.", s_bad="Выше рекомендуемого порога 0,2: устройство рейтинга следует пересмотреть.", s_tab="Достижение, необходимое для верхних букв", s_custom="Любая доля",
 r_h="Конструктор рубрики", r_title="Название задания", r_levels="Доли уровней, %", r_crit="Критерии, веса и дескрипторы", r_student="Оценить одного студента", r_score="Балл за задание", r_warn="Сумма весов должна быть равна 100.", r_dl="Скачать рубрику (Word)",
 lv=["Отлично", "Хорошо", "Достаточно", "Слабо", "Нет"], crit_names=["Анализ источников", "Проверка утверждений", "Аргументация и структура", "Язык и оформление ссылок"], c_crit="Критерий", c_w="Вес", c_lvl="Достигнутый уровень",
 b_h="Риск ошибочных решений у границы", b_mean="Среднее рейтингов", b_sd="Разброс рейтингов (SD)", b_rel="Надёжность", b_bound="Граница", b_wrong="По другую сторону границы", b_unearned="Из оказавшихся выше границы не выше неё по устойчивому уровню",
 b_note="Моделирование 200 000 студентов с нормально распределёнными устойчивым уровнем и случайной частью; оценки указывают на порядок величины.", b_shep="Доля по другую сторону границы, проходящей через середину распределения (Sheppard, 1899)",
 ch_h="Контрольные листы", ch_t="Преподаватель перед сдачей силлабуса", ch_c="Академический комитет перед утверждением", done="отмечено",
 ch_teacher=["Каждая составляющая рейтинга допуска относится к заявленным результатам обучения.", "У каждого оцениваемого задания есть аналитическая рубрика с критериями и уровнями.", "Уровни рубрики переводятся в баллы по фиксированному правилу, опубликованному в силлабусе.", "Рубежный контроль описан форматом, заданиями, результатами и рубрикой.", "Посещаемость и сдача работ являются условиями и не дают баллов.", "Доля баллов без критериев не превышает 0,2.", "Буквенная шкала описывает результаты этой дисциплины.", "Для каждого задания самостоятельной работы указан вариант для ИИ.", "Указан срок возврата обратной связи по каждому заданию."],
 ch_comm=["Буквенная шкала и рубрики описывают результаты данной дисциплины.", "У каждой составляющей рейтинга допуска есть документированные критерии.", "Доля баллов без критериев остаётся в пределах 0,2.", "У рубежного контроля есть формат, задания и рубрика.", "Вариант для ИИ указан и соответствует результатам дисциплины.", "Правило перевода уровней в баллы совпадает с принятым на кафедре.", "Сроки обратной связи указаны и не превышают двух недель.", "В силлабусе указаны дата и номер протокола утверждения."],
 rep=dict(rep_title="Аудит рейтингов допуска", rep_kicker="Инструменты рейтинга допуска", rep_courses="Дисциплины в отчёте", rep_streams="потоков", rep_records="записей", rep_credits="кредитов",
  rep_privacy="Идентификаторы студентов в отчёте являются кодами, созданными в сессии; инструменты не хранят данные.", rep_flagnote="Флаг есть повод для проверки, а не установленная ошибка. Проверка меняет устройство дисциплины на будущее; объявленные оценки остаются в силе.",
  rep_sum="Показатели и флаги по потокам", rep_sum_note="Медиана доли рейтингов 90 и выше по всем потокам: {m:.1f}%. Строки красным содержат два флага и более.", c_course="Дисциплина", c_stream="Поток", c_mean="Среднее R1", c_round="Круглые %", c_rel="Надёжн.", c_flags="Флаги",
  rep_share="Доля рейтинга допуска без критериев", rep_req="достижение, нужное для A-", rep_axis="Рейтинг допуска, баллы", rep_fig_note="Круги R1, квадраты R2; полые красные метки означают целые или половинные баллы; пунктир на 85, 90 и 95.", c_final="Итог",
  rep_cross="Одни и те же студенты в двух дисциплинах", rep_cross_note="Пары дисциплин с не менее чем пятью общими студентами; «≥5, %» есть доля общих студентов, чей R1 различается на пять баллов и более, r есть корреляция их R1.",
  rep_gpa="Студенты у порога GPA 3,5", rep_gpa_note="GPA по дисциплинам библиотеки с экзаменационными баллами, взвешенный по кредитам, в сравнении с GPA экзаменационных оценок; галочки отмечают расхождение.", c_student="Студент", c_courses="Дисциплин", c_examgpa="GPA экзаменов", c_disagree="Расхождение", rep_none="Нет студентов в пределах 0,25 от 3,5.",
  rep_method="Метод и пороги", rep_method_text=["Показатели рассчитываются по рейтингу первого модуля R1, согласованность R1 и R2 после второго модуля.", "Поток отмечается флагом, если доля рейтингов 90 и выше превышает медиану всех потоков на 15 пунктов, если более трети рейтингов выставлены целыми или половинными баллами, если разброс составляет 3 балла и менее при среднем выше 85, если пятая часть тех же студентов расходится на пять баллов и более в другой дисциплине и если корреляция R1 и R2 ниже 0,35.", "Надёжность оценивается по корреляции R1 и R2 с поправкой Спирмена–Брауна. В потоках менее 15 студентов показатели читаются вместе с отдельными рейтингами.", "Источник: Kairolla, A., Sultan, I., Sulimenko, A., Kablashimov, A., & Erkembekov, B. (2026). Composing and auditing the admission rating: Criterion-referenced course assessment [Methodological handbook]. Ablai Khan Kazakh University of International Relations and World Languages."]),
),
"kz": dict(
 pages=["Шолу", "Пәндер кітапханасы", "Талдау және есеп", "Қорытынды баға", "Критерийсіз баллдар үлесі", "Рубрика құрастырғыш", "Шекарадағы тәуекел", "Бақылау парақтары"],
 kicker="Әдістемелік құралдың электрондық басылымы", title="Жіберу рейтингінің құралдары",
 intro="Құралдар «Жіберу рейтингін құрастыру және аудиттеу» құралының рәсімдерін есептеулерге айналдырады. Оқытушы немесе кафедра рейтинг ведомостары мен силлабустарды жүктеп, пәндерді уақытша кітапханаға қосады, барлық пән бойынша аудитті бірден жүргізеді және PDF есеп пен XLSX жұмыс кітабын жүктеп алады.",
 how_h="Қалай пайдалану керек", how=["Пәндер кітапханасы: рейтинг ведомосын (CSV, XLSX, DOCX немесе PDF кестесі) және қаласаңыз әр пәннің силлабусын жүктеңіз. Бағандарды бір рет сәйкестендіріп, силлабус кодтауын растаңыз және пәнді қосыңыз.", "Талдау және есеп: ағындар бойынша көрсеткіштер, белгілер, бір студенттерді әр пәнде салыстыру, GPA шегіндегі студенттер, PDF және XLSX жүктеу.", "Құралдар: қорытынды баға, критерийсіз баллдар үлесі, Word-қа шығаратын рубрика құрастырғыш, шекарадағы қате шешімдер тәуекелі, бақылау парақтары."],
 privacy="Деректер браузер сессиясында қалады және серверде сақталмайды. Жүктеу кезінде аты-жөндерді кодтармен ауыстыруға болады; бір аты-жөн сессияның барлық пәнінде бір кодқа ие болады, сондықтан студенттер салыстырмалы күйде қалады. Кейін жалғастыру үшін кітапхананы файлға сақтаңыз.",
 principles_h="Өлшейтін рейтингтің жеті қағидаты",
 principles=["Жіберу рейтингінің әр балы жазбаша критерий бойынша беріледі.", "Тәртіптілік балл көзі емес, жіберудің шарты болып табылады.", "Аралық бақылау емтихан сияқты толық сипатталады.", "Рубрика деңгейлері баллға тұрақты ереже бойынша айналады.", "Қалыптастырушы кері байланыс қорытынды баллдардан бөлек.", "Жасанды интеллектіні пайдалану не бағаланады, не алынып тасталады.", "Шектегі шешім бірнеше өлшемге сүйенеді."],
 quote="Сандық әлеуметтік көрсеткіш әлеуметтік шешімдер қабылдау үшін неғұрлым көп қолданылса, соғұрлым ол бұрмалау қысымына көбірек ұшырайды және өзі бақылауға тиіс әлеуметтік үдерістерді соғұрлым көбірек бұрмалайды.", quote_by="Д.Т. Кэмпбелл (Campbell, 1979, p. 85), авторлар аудармасы",
 lib_h="Пәндер кітапханасы", add_h="Пән қосу", f_sheet="Рейтинг ведомосы", f_syl="Силлабус (міндетті емес)", hdr_row="Файлдағы тақырып жолы", preview="Алдын ала қарау",
 map_h="Бағандар", c_student="Студент (аты-жөні немесе коды)", c_stream="Ағын немесе топ", c_r1="Бірінші модуль рейтингі R1", c_r2="Екінші модуль рейтингі R2", c_exam="Емтихан", none="— файлда жоқ —",
 stream_const="Файлда ағын бағаны болмаса, ағын атауы", anon="Аты-жөндерді кодтармен ауыстыру", cname="Пән атауы", credits="Кредиттер",
 syl_h="Силлабусты кодтау", syl_note="Силлабус мәтіні бойынша ұсынылды. Әр жолды растаңыз немесе түзетіңіз: силлабус құрамдас бөлік үшін критерийлер мен деңгейлерді сипаттаса, ол құжатталған болып саналады.",
 comp={"cw": "Сабақтағы жұмыс (15%)", "iw": "Өзіндік жұмыс (35%)", "mc": "Аралық бақылау (50%)"}, crit_yes="критерийлер құжатталған", evidence="Силлабустағы үзінділер",
 ai_opt="ЖИ пайдалану", ai_vals=["absent", "excluded", "permitted", "required", "required with verification", "mentioned"],
 add_btn="Кітапханаға қосу", added="Пән қосылды.", need_r1="Кем дегенде R1 бағанын таңдаңыз.", in_lib="Кітапханадағы пәндер", remove="Жою", empty="Кітапхана бос.",
 demo_btn="Демо кітапхананы жүктеу", save_btn="Кітапхананы сақтау (JSON)", load_lbl="Сақталған кітапхананы қалпына келтіру", loaded="Кітапхана қалпына келтірілді.",
 an_h="Талдау және есеп", an_empty="Кітапханаға кем дегенде бір пән қосыңыз.", st_h="Ағындар бойынша көрсеткіштер", st_note="Шектер: 90+ үлесі барлық ағындар медианасынан 15 пунктке жоғары; дөңгелек рейтингтер үштен бірінен көп; SD ≤ 3 және орташа > 85; сол студенттердің бестен бірі басқа пәнде ≥ 5 баллға алшақтайды; R1–R2 корреляциясы < 0,35. Белгі тексеруге себеп, анықталған қате емес.",
 median="90 және одан жоғары рейтингтер үлесінің медианасы", small="15 студенттен аз ағындар: кез келген қорытынды алдында жеке рейтингтерді қараңыз.",
 cross_h="Екі пәндегі бір студенттер", cross_note="Кем дегенде бес ортақ студенті бар пәндер жұптары. «≥5, %» дегеніміз R1-і бес балл немесе одан көп айырмашылығы бар ортақ студенттер үлесі.",
 code_h="Силлабустар бойынша жіберу рейтингінің құрамы", share="Критерийсіз үлес", req="A- үшін қажетті жетістік",
 gpa_h="GPA 3,5 шегіндегі студенттер", gpa_note="Емтихан баллдары бар кітапхана пәндері бойынша кредитпен өлшенген GPA тек емтихан бағаларының GPA-мен салыстырылады. 3,5-тен 0,25 шегіндегі студенттер көрсетілген; белгі екі өлшемнің алшақтығын білдіреді.",
 gpa_none="Кітапханада әзірге емтихан баллдары бар пән жоқ немесе шекке жақын студент жоқ.",
 dl_pdf="Есепті жүктеу (PDF)", dl_xlsx="Жұмыс кітабын жүктеу (XLSX)", building="Есеп дайындалуда…",
 cols=dict(course="Пән", stream="Ағын", mean="R1 орташа", sd="R1 SD", s90="90+ %", rnd="Дөңгелек %", r12="R1–R2", rel="Сенімділік", flags="Белгілер", rule15="15% ережесі", student="Студент", courses="Пәндер", gpa="GPA", exam_gpa="Емтихан GPA", disagree="Алшақтық"),
 g_h="Қорытынды баға", g_note="Ағымдағы бақылау = 0,3 × сабақтағы жұмыс + 0,7 × өзіндік жұмыс; модуль рейтингі = (ағымдағы + аралық) ÷ 2; жіберу рейтингі = екі модульдің орташасы; қорытынды баға = 0,6 × жіберу рейтингі + 0,4 × емтихан.",
 m1="1-модуль", m2="2-модуль", cw="Сабақтағы жұмыс", iw="Өзіндік жұмыс", mc="Аралық бақылау", ex="Емтихан", cur="Ағымдағы бақылау", mod="Модуль рейтингі", adm="Жіберу рейтингі", fin="Қорытынды баға", letter="Әріп", gp="GPA балы",
 gate_iw="Өзіндік жұмыс 50-ден төмен болса, осы модульде аралық бақылауға жіберілмейді.", gate_mc="Аралық бақылау 50-ден төмен: модуль тапсырылмаған.", gate_ex="Емтихан 50-ден төмен: нәтиже FX, академиялық саясат бойынша қайта тапсыру.",
 s_h="Критерийсіз баллдар үлесі", s_q="Жіберу рейтингінің қай құрамдас бөліктері жазбаша критерийлер бойынша бағаланады?", s_val="Критерийсіз үлес", s_ok="Ұсынылған 0,2 шегінде.", s_bad="Ұсынылған 0,2 шегінен жоғары: рейтинг құрылымын қайта қарау керек.", s_tab="Жоғарғы әріптерге қажетті жетістік", s_custom="Кез келген үлес",
 r_h="Рубрика құрастырғыш", r_title="Тапсырма атауы", r_levels="Деңгейлердің үлестері, %", r_crit="Критерийлер, салмақтар және дескрипторлар", r_student="Бір студентті бағалау", r_score="Тапсырма балы", r_warn="Салмақтардың қосындысы 100 болуы тиіс.", r_dl="Рубриканы жүктеу (Word)",
 lv=["Өте жақсы", "Жақсы", "Жеткілікті", "Әлсіз", "Жоқ"], crit_names=["Дереккөздерді талдау", "Тұжырымдарды тексеру", "Дәлелдеу және құрылым", "Тіл және сілтемелер"], c_crit="Критерий", c_w="Салмақ", c_lvl="Қол жеткізілген деңгей",
 b_h="Шекарадағы қате шешімдер тәуекелі", b_mean="Рейтингтердің орташасы", b_sd="Рейтингтердің шашырауы (SD)", b_rel="Сенімділік", b_bound="Шекара", b_wrong="Шекараның қате жағында", b_unearned="Шекарадан жоғары тұрғандардың тұрақты деңгейі бойынша жоғары емес үлесі",
 b_note="Тұрақты деңгейі мен кездейсоқ бөлігі қалыпты бөлінген 200 000 студентті модельдеу; бағалаулар шаманың ретін көрсетеді.", b_shep="Бөлінудің ортасы арқылы өтетін шекараның қате жағындағы үлес (Sheppard, 1899)",
 ch_h="Бақылау парақтары", ch_t="Оқытушы, силлабусты тапсырар алдында", ch_c="Академиялық комитет, бекітер алдында", done="белгіленді",
 ch_teacher=["Жіберу рейтингінің әр құрамдас бөлігі мәлімделген оқыту нәтижелеріне қатысты.", "Әр бағаланатын тапсырманың критерийлері мен деңгейлері бар аналитикалық рубрикасы бар.", "Рубрика деңгейлері силлабуста жарияланған тұрақты ереже бойынша баллға айналады.", "Аралық бақылау форматымен, тапсырмаларымен, нәтижелерімен және рубрикасымен сипатталған.", "Сабаққа қатысу мен жұмыстарды тапсыру шарт болып табылады және балл бермейді.", "Критерийсіз баллдардың үлесі 0,2-ден аспайды.", "Әріптік шкала осы пәннің нәтижелерін сипаттайды.", "Өзіндік жұмыстың әр тапсырмасы үшін ЖИ нұсқасы көрсетілген.", "Әр тапсырма бойынша кері байланысты қайтару мерзімі көрсетілген."],
 ch_comm=["Әріптік шкала мен рубрикалар осы пәннің нәтижелерін сипаттайды.", "Жіберу рейтингінің әр құрамдас бөлігінің құжатталған критерийлері бар.", "Критерийсіз баллдардың үлесі 0,2 шегінде.", "Аралық бақылаудың форматы, тапсырмалары және рубрикасы бар.", "ЖИ нұсқасы көрсетілген және пәннің нәтижелеріне сәйкес келеді.", "Деңгейлерді баллға айналдыру ережесі кафедрада қабылданған ережемен сәйкес.", "Кері байланыс мерзімдері көрсетілген және екі аптадан аспайды.", "Силлабуста бекіту хаттамасының күні мен нөмірі көрсетілген."],
 rep=dict(rep_title="Жіберу рейтингтерінің аудиті", rep_kicker="Жіберу рейтингінің құралдары", rep_courses="Есептегі пәндер", rep_streams="ағын", rep_records="жазба", rep_credits="кредит",
  rep_privacy="Есептегі студент идентификаторлары сессияда жасалған кодтар; құралдар деректерді сақтамайды.", rep_flagnote="Белгі тексеруге себеп болып табылады, анықталған қате емес. Тексеру пәннің құрылымын болашаққа қарай өзгертеді; жарияланған бағалар өзгермейді.",
  rep_sum="Ағындар бойынша көрсеткіштер мен белгілер", rep_sum_note="Барлық ағындар бойынша 90 және одан жоғары рейтингтер үлесінің медианасы: {m:.1f}%. Қызыл жолдарда екі немесе одан көп белгі бар.", c_course="Пән", c_stream="Ағын", c_mean="R1 орташа", c_round="Дөңгелек %", c_rel="Сенімд.", c_flags="Белгілер",
  rep_share="Жіберу рейтингінің критерийсіз үлесі", rep_req="A- үшін қажетті жетістік", rep_axis="Жіберу рейтингі, балл", rep_fig_note="Шеңберлер R1, шаршылар R2; қызыл бос белгілер бүтін немесе жарты балл; нүктелі сызықтар 85, 90 және 95.", c_final="Қорытынды",
  rep_cross="Екі пәндегі бір студенттер", rep_cross_note="Кем дегенде бес ортақ студенті бар пәндер жұптары; «≥5, %» дегеніміз R1-і бес балл немесе одан көп айырмашылығы бар ортақ студенттер үлесі, r олардың R1 корреляциясы.",
  rep_gpa="GPA 3,5 шегіндегі студенттер", rep_gpa_note="Емтихан баллдары бар кітапхана пәндері бойынша кредитпен өлшенген GPA емтихан бағаларының GPA-мен салыстырылады; белгілер алшақтықты көрсетеді.", c_student="Студент", c_courses="Пәндер", c_examgpa="Емтихан GPA", c_disagree="Алшақтық", rep_none="3,5-тен 0,25 шегінде студент жоқ.",
  rep_method="Әдіс және шектер", rep_method_text=["Көрсеткіштер бірінші модуль рейтингі R1 бойынша, R1 мен R2 келісімі екінші модульден кейін есептеледі.", "Ағын белгіленеді, егер 90 және одан жоғары рейтингтер үлесі барлық ағындар медианасынан 15 пунктке асса, рейтингтердің үштен бірінен көбі бүтін немесе жарты баллмен қойылса, шашырау 3 балл немесе одан аз әрі орташа 85-тен жоғары болса, сол студенттердің бестен бірі басқа пәнде бес балл немесе одан көп алшақтаса және R1 мен R2 корреляциясы 0,35-тен төмен болса.", "Сенімділік R1–R2 корреляциясы бойынша Спирмен–Браун түзетуімен бағаланады. 15 студенттен аз ағындарда көрсеткіштер жеке рейтингтермен бірге оқылады.", "Дереккөз: Kairolla, A., Sultan, I., Sulimenko, A., Kablashimov, A., & Erkembekov, B. (2026). Composing and auditing the admission rating: Criterion-referenced course assessment [Methodological handbook]. Ablai Khan Kazakh University of International Relations and World Languages."]),
),
}
EXTRA = {
 "en": dict(map_h="Flags by course and stream", dist_h="Ratings by stream", contrib="Contribution of each component to the final grade, points", req_curve="Achievement required for a letter as the share without criteria grows",
            risk_curve="Share of students on the wrong side of the boundary by reliability", rnd=["computed", "whole or half point"], module="Module", points="Points", share_lbl="Share without criteria", rel_lbl="Reliability", pct="%", course="Course", stream="Stream", flags="Flags",
            comp4=["Classroom work", "Independent work", "Midterm control", "Examination"], letter_lbl="Letter", sim="simulation", shep="through the middle"),
 "ru": dict(map_h="Флаги по дисциплинам и потокам", dist_h="Рейтинги по потокам", contrib="Вклад каждой составляющей в итоговую оценку, баллы", req_curve="Достижение, необходимое для буквы, по мере роста доли без критериев",
            risk_curve="Доля студентов по другую сторону границы в зависимости от надёжности", rnd=["вычисленный", "целый или половинный балл"], module="Модуль", points="Баллы", share_lbl="Доля без критериев", rel_lbl="Надёжность", pct="%", course="Дисциплина", stream="Поток", flags="Флаги",
            comp4=["Работа на занятиях", "Самостоятельная работа", "Рубежный контроль", "Экзамен"], letter_lbl="Буква", sim="моделирование", shep="через середину"),
 "kz": dict(map_h="Пәндер мен ағындар бойынша белгілер", dist_h="Ағындар бойынша рейтингтер", contrib="Әр құрамдас бөліктің қорытынды бағаға үлесі, балл", req_curve="Критерийсіз үлес өскен сайын әріпке қажетті жетістік",
            risk_curve="Сенімділікке байланысты шекараның қате жағындағы студенттер үлесі", rnd=["есептелген", "бүтін немесе жарты балл"], module="Модуль", points="Балл", share_lbl="Критерийсіз үлес", rel_lbl="Сенімділік", pct="%", course="Пән", stream="Ағын", flags="Белгілер",
            comp4=["Сабақтағы жұмыс", "Өзіндік жұмыс", "Аралық бақылау", "Емтихан"], letter_lbl="Әріп", sim="модельдеу", shep="ортасы арқылы"),
}
LANGS = {"English": "en", "Русский": "ru", "Қазақша": "kz"}
brand_slot = st.sidebar.empty()
code = LANGS[st.sidebar.radio("Language / Язык / Тіл", list(LANGS))]
L = {**T[code], **EXTRA[code]}
brand_slot.markdown(f"<div class='side-brand'><img src='data:image/png;base64,{SEAL}'/><div>{L['title']}</div></div>", unsafe_allow_html=True)
page = st.sidebar.radio("▦", L["pages"], label_visibility="collapsed")
P = L["pages"]
dec = (lambda s: s.replace(".", ",")) if code in ("ru", "kz") else (lambda s: s)
fmt = lambda x, nd=2: "–" if x is None or (isinstance(x, float) and np.isnan(x)) else dec(f"{x:.{nd}f}")

if "lib" not in st.session_state:
    st.session_state.lib = {}
if "salt" not in st.session_state:
    st.session_state.salt = secrets.token_hex(8)
lib = st.session_state.lib


# ================================================================== overview
if page == P[0]:
    st.markdown(f"<div class='hero'><img class='seal' src='data:image/png;base64,{SEAL}'/><div class='kick'>{L['kicker']}</div><div class='hero-title'>{L['title']}</div><p>{L['intro']}</p></div>", unsafe_allow_html=True)
    st.subheader(L["how_h"])
    for i, h in enumerate(L["how"], 1):
        st.markdown(f"<div class='card'><b style='color:{AI}'>{i}</b>&nbsp;&nbsp;{h}</div>", unsafe_allow_html=True)
    st.info(L["privacy"])
    st.subheader(L["principles_h"])
    st.markdown("".join(f"<div class='pr'><div class='n'>{i}</div><div>{p}</div></div>" for i, p in enumerate(L["principles"], 1)), unsafe_allow_html=True)
    st.markdown(f"<div class='quote'>“{L['quote']}”</div><div class='by'>{L['quote_by']}</div>", unsafe_allow_html=True)

# ================================================================== library
elif page == P[1]:
    band(L["lib_h"])
    c1, c2, c3 = st.columns([1, 1, 1])
    if c1.button(L["demo_btn"]):
        st.session_state.lib = E.demo_library(); lib = st.session_state.lib
    def to_json(lb):
        return json.dumps({k: {**{kk: vv for kk, vv in v.items() if kk != "data"}, "data": v["data"].to_dict("list")} for k, v in lb.items()}, ensure_ascii=False, default=str)
    if lib:
        c2.download_button(L["save_btn"], to_json(lib).encode("utf-8"), "admission_rating_library.json", "application/json")
    up_lib = c3.file_uploader(L["load_lbl"], type=["json"], key="libfile")
    if up_lib is not None and st.session_state.get("libfile_done") != up_lib.name:
        raw = json.loads(up_lib.getvalue().decode("utf-8"))
        st.session_state.lib = {k: {**v, "data": pd.DataFrame(v["data"])} for k, v in raw.items()}
        st.session_state.libfile_done = up_lib.name; lib = st.session_state.lib; st.success(L["loaded"])

    st.subheader(L["add_h"])
    f = st.file_uploader(L["f_sheet"], type=["csv", "xlsx", "xls", "docx", "pdf", "txt"], key="sheet")
    fs = st.file_uploader(L["f_syl"], type=["docx", "pdf", "txt"], key="syl")
    if f is not None:
        hdr = st.number_input(L["hdr_row"], 1, 30, 1) - 1
        try:
            df = E.read_table(f.getvalue(), f.name, int(hdr))
        except Exception as e:
            df = pd.DataFrame(); st.error(str(e))
        if len(df):
            with st.expander(L["preview"], expanded=False):
                st.dataframe(df.head(15), width="stretch")
            g = E.guess_columns(df)
            opts = [L["none"]] + list(df.columns)
            pick = lambda lab, key: st.selectbox(lab, opts, index=opts.index(g[key]) if g.get(key) in opts else 0, key="m_" + key)
            st.markdown(f"**{L['map_h']}**")
            a, b, c = st.columns(3)
            with a: m_student = pick(L["c_student"], "student"); m_stream = pick(L["c_stream"], "stream")
            with b: m_r1 = pick(L["c_r1"], "r1"); m_r2 = pick(L["c_r2"], "r2")
            with c: m_exam = pick(L["c_exam"], "exam"); sconst = st.text_input(L["stream_const"], "")
            a, b, c = st.columns(3)
            name = a.text_input(L["cname"], f.name.rsplit(".", 1)[0]); credits = b.number_input(L["credits"], 1, 30, 5); anon = c.checkbox(L["anon"], value=True)
            coding = dict(cw=False, iw=False, mc=False); ai = "absent"
            st.markdown(f"**{L['syl_h']}**"); st.caption(L["syl_note"])
            sug = E.code_syllabus(E.syllabus_text(fs.getvalue(), fs.name)) if fs is not None else None
            for comp in ("cw", "iw", "mc"):
                default = bool(sug and sug[comp]["criteria"])
                coding[comp] = st.checkbox(f"{L['comp'][comp]}: {L['crit_yes']}", value=default, key="cod_" + comp)
                if sug and sug[comp]["evidence"]:
                    for ev in sug[comp]["evidence"]:
                        st.markdown(f"<div class='ev'>{ev}</div>", unsafe_allow_html=True)
            ai_default = sug["ai"] if sug else "absent"
            ai = st.selectbox(L["ai_opt"], L["ai_vals"], index=L["ai_vals"].index(ai_default) if ai_default in L["ai_vals"] else 0)
            s_val = E.share_without_criteria(coding)
            st.caption(f"{L['share']}: {fmt(s_val)}; {L['req']}: {fmt(E.required_for(90, s_val), 1)}")
            if st.button(L["add_btn"], type="primary"):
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
        a.markdown(f"**{cname}**  ·  {d['stream'].nunique()} × {len(d)}  ·  {L['credits']} {c.get('credits', 5)}  ·  {L['share']} {fmt(E.share_without_criteria(c.get('coding', {})))}")
        if b.button(L["remove"], key="rm_" + cname):
            del lib[cname]; st.rerun()

# ================================================================== analysis
elif page == P[2]:
    band(L["an_h"])
    if not lib:
        st.info(L["an_empty"])
    else:
        fl = E.flags(lib); C = L["cols"]
        st.subheader(L["st_h"])
        F = lambda ser, nd: ser.map(lambda v: fmt(float(v), nd))
        show = pd.DataFrame({C["course"]: fl.course, C["stream"]: fl.stream, "n": fl.n, C["mean"]: F(fl["mean"], 1), C["sd"]: F(fl.sd, 1), C["s90"]: F(fl.s90, 0),
                             C["rnd"]: F(fl.rnd, 0), C["r12"]: F(fl.r12, 2), C["rel"]: F(fl.rel, 2), C["flags"]: fl["n_flags"], C["rule15"]: fl.rule15.map({True: "✓", False: ""})})
        st.dataframe(show.style.apply(lambda col: [f"color:{BEN};font-weight:700" if v >= 2 else "" for v in col], subset=[C["flags"]]), width="stretch", hide_index=True)
        st.caption(f"{L['median']}: {fmt(fl.attrs['median90'], 1)}%. {L['st_note']}")
        if fl.small.any(): st.caption(L["small"])
        hm = pd.DataFrame({"c": fl.course, "s": fl.stream.astype(str), "f": fl["n_flags"]})
        base = alt.Chart(hm, title=L["map_h"]).encode(x=alt.X("s:N", title=L["stream"]), y=alt.Y("c:N", title=None))
        chart((base.mark_rect(stroke="#FFFFFF", strokeWidth=2).encode(color=alt.Color("f:Q", title=L["flags"], scale=alt.Scale(domain=[0, 5], range=["#EBF6F7", "#165E83", "#8F2E14"]))) +
               base.mark_text(fontSize=15, fontWeight="bold").encode(text="f:Q", color=alt.condition("datum.f >= 2", alt.value("#FFFFFF"), alt.value(INK)))).properties(height=48 * fl.course.nunique()), h=48 * fl.course.nunique() + 110)
        st.subheader(L["dist_h"])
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
                    rules = alt.Chart(pd.DataFrame({"b": [85, 90, 95]})).mark_rule(strokeDash=[4, 3], color="#C39143").encode(x=alt.X("b:Q", scale=alt.Scale(domain=[50, 100])))
                    panels.append((rules + pts).properties(height=70 * d["stream"].nunique() + 30, width=300))
                chart(alt.hconcat(*panels))
        cc = E.cross_courses(lib)
        if not cc.empty:
            st.subheader(L["cross_h"])
            st.dataframe(pd.DataFrame({"A": cc.a, "B": cc.b, "n": cc.n, "R1 A": F(cc.mean_a, 1), "R1 B": F(cc.mean_b, 1), "SD A": F(cc.sd_a, 1), "SD B": F(cc.sd_b, 1),
                                       "≥5, %": F(cc.gap5, 0), "r": F(cc.r, 2)}), width="stretch", hide_index=True); st.caption(L["cross_note"])
        st.subheader(L["code_h"])
        rows = [{C["course"]: k, **{L["comp"][c]: ("✓" if v.get("coding", {}).get(c) else "–") for c in ("cw", "iw", "mc")}, L["share"]: fmt(E.share_without_criteria(v.get("coding", {}))),
                 L["req"]: fmt(E.required_for(90, E.share_without_criteria(v.get("coding", {}))), 1), L["ai_opt"]: v.get("ai", "–")} for k, v in lib.items()]
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
        st.subheader(L["gpa_h"])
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
            a.download_button(L["dl_pdf"], E.pdf_report(lib, L["rep"]), "admission_rating_audit.pdf", "application/pdf", type="primary")
            b.download_button(L["dl_xlsx"], E.xlsx_export(lib), "admission_rating_audit.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

# ================================================================== tools
elif page == P[3]:
    band(L["g_h"]); st.caption(L["g_note"])
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"**{L['m1']}**"); a1 = st.number_input(L["cw"], 0.0, 100.0, 80.0, 0.5, key="a1"); i1 = st.number_input(L["iw"], 0.0, 100.0, 76.0, 0.5, key="i1"); m1 = st.number_input(L["mc"], 0.0, 100.0, 82.0, 0.5, key="m1")
    with c2:
        st.markdown(f"**{L['m2']}**"); a2 = st.number_input(L["cw"], 0.0, 100.0, 90.0, 0.5, key="a2"); i2 = st.number_input(L["iw"], 0.0, 100.0, 84.0, 0.5, key="i2"); m2 = st.number_input(L["mc"], 0.0, 100.0, 88.0, 0.5, key="m2")
    with c3:
        st.markdown(f"**{L['ex']}**"); e = st.number_input(L["ex"], 0.0, 100.0, 92.0, 0.5, key="e")
    t1, t2 = 0.3 * a1 + 0.7 * i1, 0.3 * a2 + 0.7 * i2; r1, r2 = (t1 + m1) / 2, (t2 + m2) / 2; adm = (r1 + r2) / 2; fin = 0.6 * adm + 0.4 * e
    lt, gp = ("FX", 0.0) if e < 50 else E.letter(fin)
    st.table(pd.DataFrame([(f"{L['cur']}, {L['m1']}", fmt(t1)), (f"{L['mod']}, {L['m1']}", fmt(r1)), (f"{L['cur']}, {L['m2']}", fmt(t2)), (f"{L['mod']}, {L['m2']}", fmt(r2)), (L["adm"], fmt(adm)), (L["fin"], fmt(fin))], columns=["", " "]).set_index(""))
    cdf = pd.DataFrame({"c": L["comp4"], "v": [0.09 * (a1 + a2) / 2, 0.21 * (i1 + i2) / 2, 0.3 * (m1 + m2) / 2, 0.4 * e], "o": [1, 2, 3, 4]})
    cdf["lab"] = cdf["v"].map(lambda x: fmt(x, 1))
    bar = alt.Chart(cdf, title=L["contrib"]).encode(x=alt.X("sum(v):Q", stack="zero", title=None, scale=alt.Scale(domain=[0, 100])), order="o:Q")
    chart((bar.mark_bar(height=38, stroke="#FFFFFF", strokeWidth=2).encode(color=alt.Color("c:N", title=None, sort=L["comp4"], scale=alt.Scale(domain=L["comp4"], range=["#9DC3D4", AI, TETSU, BEN])), tooltip=["c", "lab"])
           + bar.mark_text(color="#FFFFFF", fontWeight="bold", dx=-22).encode(text="lab:N", x=alt.X("sum(v):Q", stack="zero"), detail="c:N")).properties(height=110))
    k1, k2, k3 = st.columns(3); k1.metric(L["fin"], fmt(fin)); k2.metric(L["letter"], lt); k3.metric(L["gp"], fmt(gp))
    for cond, msg in [(i1 < 50 or i2 < 50, L["gate_iw"]), (m1 < 50 or m2 < 50, L["gate_mc"]), (e < 50, L["gate_ex"])]:
        if cond: st.error(msg)

elif page == P[4]:
    band(L["s_h"]); st.write(L["s_q"])
    c1, c2, c3 = st.columns(3)
    cod = dict(cw=c1.checkbox(L["comp"]["cw"], False), iw=c2.checkbox(L["comp"]["iw"], True), mc=c3.checkbox(L["comp"]["mc"], False))
    s = E.share_without_criteria(cod); st.metric(L["s_val"], fmt(s))
    (st.success if s <= 0.2 + 1e-9 else st.warning)(L["s_ok"] if s <= 0.2 + 1e-9 else L["s_bad"])
    s2 = st.slider(L["s_custom"], 0.0, 0.5, float(min(s, 0.5)), 0.05)
    shares = sorted(set([0.0, 0.1, 0.2, 0.3, 0.4, 0.5, round(s2, 2)]))
    tab = pd.DataFrame({f"{l} ({b})": [fmt(E.required_for(b, x), 1) for x in shares] for b, l in [(95, "A"), (90, "A-"), (85, "B+")]}, index=[fmt(x) for x in shares]).T
    st.subheader(L["s_tab"]); st.dataframe(tab, width="stretch")
    xs = np.round(np.arange(0, 0.501, 0.025), 3)
    cv = pd.DataFrame([(x, f"{l} ({b})", E.required_for(b, x)) for b, l in [(95, "A"), (90, "A-"), (85, "B+")] for x in xs], columns=["s", "l", "r"])
    ln_ = alt.Chart(cv, title=L["req_curve"]).mark_line(strokeWidth=3).encode(x=alt.X("s:Q", title=L["share_lbl"]), y=alt.Y("r:Q", title=L["points"], scale=alt.Scale(domain=[76, 96])),
        color=alt.Color("l:N", title=L["letter_lbl"], scale=alt.Scale(range=[TETSU, AI, "#C39143"])))
    chart(ln_ + alt.Chart(pd.DataFrame({"x": [s2]})).mark_rule(color=BEN, strokeWidth=2).encode(x="x:Q") +
          alt.Chart(pd.DataFrame({"x": [0.2]})).mark_rule(color=RIK, strokeDash=[5, 4]).encode(x="x:Q"))


elif page == P[5]:
    band(L["r_h"])
    title = st.text_input(L["r_title"], "Essay")
    st.markdown(f"**{L['r_levels']}**")
    cols = st.columns(5); defaults = [100, 80, 60, 40, 0]
    shares = [cols[i].number_input(L["lv"][i], 0, 100, defaults[i], 5, key=f"lv{i}") for i in range(5)]
    st.markdown(f"**{L['r_crit']}**")
    base = pd.DataFrame({L["c_crit"]: L["crit_names"], L["c_w"]: [30, 30, 20, 20], **{lv: [""] * 4 for lv in L["lv"]}})
    ed = st.data_editor(base, num_rows="dynamic", width="stretch", key="rub")
    w = pd.to_numeric(ed[L["c_w"]], errors="coerce").fillna(0)
    if abs(w.sum() - 100) > 1e-6: st.warning(L["r_warn"])
    st.markdown(f"**{L['r_student']}**")
    pts = []
    for i, (cn, wi) in enumerate(zip(ed[L["c_crit"]], w)):
        lvl = st.selectbox(str(cn), L["lv"], index=min(i, 4), key=f"sc{i}")
        pts.append(wi * shares[L["lv"].index(lvl)] / 100)
    st.metric(L["r_score"], fmt(sum(pts), 1)); st.caption(" + ".join(fmt(p, 1) for p in pts) + f" = {fmt(sum(pts), 1)}")
    st.download_button(L["r_dl"], E.rubric_docx(title, ed, L["lv"], shares), "rubric.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")

elif page == P[6]:
    band(L["b_h"])
    c1, c2, c3, c4 = st.columns(4)
    mu = c1.number_input(L["b_mean"], 50.0, 100.0, 86.0, 0.5); sd = c2.number_input(L["b_sd"], 1.0, 20.0, 6.0, 0.5)
    rel = c3.slider(L["b_rel"], 0.3, 0.95, 0.6, 0.05); bound = c4.number_input(L["b_bound"], 50.0, 100.0, 90.0, 1.0)
    wrong, unearned = E.boundary_risk(mu, sd, rel, bound)
    k1, k2 = st.columns(2); k1.metric(L["b_wrong"], f"{fmt(100 * wrong, 1)}%"); k2.metric(L["b_unearned"], f"{fmt(100 * unearned, 1)}%")
    st.caption(L["b_note"])
    grid = [0.5, 0.6, 0.7, 0.8, 0.9]
    st.dataframe(pd.DataFrame({L["b_rel"]: [fmt(r, 1) for r in grid], "%": [fmt(100 * np.arccos(np.sqrt(r)) / np.pi, 0) for r in grid]}).set_index(L["b_rel"]).T, width="stretch")
    st.caption(L["b_shep"])
    grid2 = np.round(np.arange(0.3, 0.951, 0.05), 2)
    rk = pd.DataFrame([(r, 100 * E.boundary_risk(mu, sd, r, bound, n=40_000)[0], L["sim"]) for r in grid2] + [(r, 100 * np.arccos(np.sqrt(r)) / np.pi, L["shep"]) for r in grid2], columns=["r", "w", "k"])
    chart((alt.Chart(rk, title=L["risk_curve"]).mark_line(point=True, strokeWidth=3).encode(x=alt.X("r:Q", title=L["rel_lbl"]), y=alt.Y("w:Q", title=L["pct"]),
           color=alt.Color("k:N", title=None, scale=alt.Scale(range=[AI, "#C39143"])), strokeDash=alt.StrokeDash("k:N", legend=None))
           + alt.Chart(pd.DataFrame({"x": [rel]})).mark_rule(color=BEN, strokeWidth=2).encode(x="x:Q")).properties(height=300))


elif page == P[7]:
    band(L["ch_h"])
    for head, items, key in [(L["ch_t"], L["ch_teacher"], "t"), (L["ch_c"], L["ch_comm"], "c")]:
        st.subheader(head)
        done = sum(st.checkbox(it, key=f"{key}{i}") for i, it in enumerate(items))
        st.progress(done / len(items), text=f"{done} / {len(items)} {L['done']}")
