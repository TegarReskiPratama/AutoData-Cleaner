# AutoData Cleaner

Day 02 — reproducible CSV data cleaning for Data Science workflows, with Streamlit and a command-line interface.

## Features
- Inspect original and cleaned data side by side.
- Trim strings, normalize blank text, remove duplicates.
- Keep, drop or impute missing cells (numeric median, categorical mode).
- Optional min-max scaling, including constant column handling.
- Export a clean CSV and a JSON transformation audit.

## Usage
Python 3.11 is recommended.
```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
python cli.py examples/sample.csv outputs/cleaned.csv --missing impute --report outputs/report.json
python -m unittest discover -s tests -v
```
A synthetic CSV is provided. The source data is never mutated. Maximum input is 200,000 rows, 200 columns and, in the dashboard, 20 MB. All-null columns cannot be imputed; automatic numeric scaling may affect identifiers, so use deliberately. No data is sent to an external API by this code.

The dashboard calls the same core engine as the CLI. Browser operation was not verified in the headless build environment.

Portfolio project for Tegar Reski Pratama.
