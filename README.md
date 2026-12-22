# Admission Rating Toolkit

Electronic edition of the methodological handbook «Composing and Auditing the Admission Rating: Criterion-Referenced Course Assessment» (Ablai Khan Kazakh University of International Relations and World Languages, 2026). English, Russian, Kazakh.

## Structure

- `app.py` is the interface (Streamlit): pages, navigation, widgets
- `i18n.py` holds every text of the interface in three languages, including the passport of each section (purpose, procedure, how to read the result)
- `ui.py` is the visual system: design tokens, stylesheet, the hero chart on the overview page, chart theme
- `engine.py` holds the calculations, file reading and report building; it does not depend on Streamlit
- `.streamlit/config.toml` holds the theme and registers IBM Plex Mono (SIL Open Font License) from `static/fonts`
- `static/img/discharge.jpg` is the background; `assets/strike.json` is the discharge drawn on the overview page

## Design

Campbell's law is drawn as an electric discharge: pressure placed on a quantitative indicator accumulates and discharges at threshold values. The background is a Lichtenberg figure grown by diffusion-limited aggregation (`art/dla.c`, rendered by `art/background.py`). The discharge on the overview page follows the dielectric breakdown model of Niemeyer, Pietronero and Wiesmann (1984) (`art/strike.py`) and ends on a lightning rod at the boundary of A- (90 points); the rod stands above the columns of students, so the discharge never reaches them. The audit is the rod: it does not remove the pressure on grading but conducts it into a documented review.

Regenerate the artwork with:

```
gcc -O3 -o dla art/dla.c -lm && ./dla 1400 90000 7 > tree.txt
python3 art/background.py tree.txt static/img/discharge.jpg
python3 art/strike.py assets/strike.json
```

`art_app.py` regenerates the seal.

## Run

`pip install -r requirements.txt`, then `streamlit run app.py`. Data stay in the browser session and are not stored on the server; reports are cached per library within the session.
