# 🌐 LinguaAccess Local

Privacy-conscious, local-first public-notice language inclusion and reading-level decision support.

## Features
- 0–100 explainable inclusion score
- Regional-language coverage
- Reading-level and clarity heuristics
- Emergency action/contact checks
- Priority review board
- CSV upload and scored export
- Plotly analytics
- Synthetic data
- 100% local processing; no external APIs

## Run
```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 validate_data.py
python3 -m streamlit run app.py
```
