# CRM AI Data Cleaner — Prototype

This repository contains a small prototype that demonstrates an AI-enhanced data cleaning pipeline for CRM exports (Salesforce, HubSpot, CSVs).

Features
- Load a CRM CSV
- Detect fuzzy duplicates
- Score data health per record
- Suggest fixes using OpenAI (if `OPENAI_API_KEY` is set) or heuristics
- Merge duplicates and export cleaned CSV

Files
- `crm_cleaner.py` — core library and pipeline
- `streamlit_app.py` — simple Streamlit UI to interact with the tool
- `messy_salesforce_data.csv` — sample data included
- `.env.example` — copy to `.env` and add `OPENAI_API_KEY`
- `requirements.txt` — Python dependencies

Quick start (Windows PowerShell)

1. Create and activate a virtual environment (recommended):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and add your OpenAI API key (optional):

```powershell
cp .env.example .env
# then edit .env and paste your key
```

4. Run the Streamlit app:

```powershell
streamlit run streamlit_app.py
```

Or run the pipeline from the command line:

```powershell
python crm_cleaner.py messy_salesforce_data.csv -o cleaned.csv
```

Notes & Next Steps
- This is a prototype. Before using on production data, add logging, backups, dry-run mode, and stronger merging rules.
- Phase plan in the repository README maps to your requested schedule: duplicate detection, missing data filling, scoring, and export.
