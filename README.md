# Admission Rating Toolkit

Electronic edition of the methodological handbook «Composing and Auditing the Admission Rating: Criterion-Referenced Course Assessment» (Ablai Khan Kazakh University of International Relations and World Languages, 2026). English, Russian, Kazakh.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25516575.svg)](https://doi.org/10.5281/zenodo.25516575)

Live application: https://kaminari-no-suiri.streamlit.app

Author: **谷川正人** (ORCID [0009-0002-4143-4799](https://orcid.org/0009-0002-4143-4799)), Ablai Khan Kazakh University of International Relations and World Languages.
Copyright © 2026 谷川正人. Licensed under the GNU General Public License v3.0 (see `LICENSE`).

## How to cite

Use the «Cite this repository» button on GitHub, or the metadata in `CITATION.cff`. The software is archived on Zenodo: DOI [10.5281/zenodo.25516575](https://doi.org/10.5281/zenodo.25516575) cites all versions; each version has its own DOI on the Zenodo page. Version 1.0.1 is preserved in Software Heritage as `swh:1:dir:46bfd01b6fb2743380ed802e9cfdf22539d04fc6`.

谷川正人 (2026). *Admission Rating Toolkit: electronic edition of the handbook «Composing and Auditing the Admission Rating»* [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25516575

## What it does

- **Course library**: upload rating sheets (CSV, XLSX, DOCX or PDF table) and, optionally, syllabi; map the columns once; names are replaced by codes.
- **Analysis and report**: indicators and flags by stream, the same students across courses, students with a GPA around 3.5; PDF report and Excel workbook.
- **Tools**: final grade calculator, share of points without criteria, rubric builder with export to Word, grades by chance at a boundary, checklists.
- **Hints**: every section, field, indicator and table column has a hover hint; hints can be switched off.

Data stay in the browser session and are not stored on the server.

## Structure

- `app.py`: interface (Streamlit): pages, navigation, widgets
- `i18n.py`: every text of the interface in three languages, including the hover hints
- `ui.py`: visual system: design tokens, stylesheet, chart theme
- `engine.py`: calculations, file reading and report building; does not depend on Streamlit
- `.streamlit/config.toml`: theme; fonts Noto Sans and Noto Sans Mono (SIL Open Font License) loaded from jsDelivr
- `CITATION.cff`, `codemeta.json`: citation and archiving metadata (GitHub, Zenodo, Software Heritage)

## Design

The visual system joins two traditions. From Japan: the Digital Agency Design System (accessibility first; JIS X 8341-3:2016, WCAG 2.2), the Noto type family, traditional colour names and a kumiko lattice (asanoha) as the only ornament. From MIT: the core colours MIT red and silver gray and flush-left Swiss typography. MIT red sits next to the Japanese 臙脂 (enji) and the vermilion of the seal. No gradients; flat colour, hairline rules and generous space.

## Run locally

`pip install -r requirements.txt`, then `streamlit run app.py`.
