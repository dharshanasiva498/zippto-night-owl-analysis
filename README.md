# Zippto Night Owl – India AI Open

Python analysis and Streamlit dashboard for Zippto late-night delivery profitability.

## Contents
- `app.py` – interactive Streamlit dashboard.
- `analysis.py` – reproducible calculations for all 12 business questions.
- `zippto_dataset.zip` – original dataset archive (kept compressed to stay below GitHub's browser upload limit).
- `requirements.txt` – dependencies.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy
1. Push this repository to GitHub.
2. Sign in at https://share.streamlit.io/
3. Select this repository, branch `main`, and main file `app.py`.
4. Deploy, then use the public app URL in the AccioJob dashboard field.

## Definitions
Night = 00:00–04:00 IST; launch = 28 September 2026. The analysis normalizes city aliases, converts `legacy_pos` timestamps from UTC to IST, removes duplicate order IDs and test orders, and treats refunds separately.
