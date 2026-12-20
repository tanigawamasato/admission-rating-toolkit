# Admission Rating Toolkit

Electronic edition of the methodological handbook «Composing and Auditing the Admission Rating: Criterion-Referenced Course Assessment» (Ablai Khan Kazakh University of International Relations and World Languages, 2026). English, Russian, Kazakh.

- `app.py` is the interface (Streamlit)
- `engine.py` holds the calculations, file reading and report building
- `assets/` holds the artwork; `art_app.py` regenerates it
- `.streamlit/config.toml` holds the colour theme

Run locally with `pip install -r requirements.txt` and then `streamlit run app.py`.
Data stay in the browser session and are not stored on the server.
