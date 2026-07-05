# Business Automation CLI

A local Python CLI prototype that turns fake/demo order data into cleaned CSV, JSON summaries, SQLite storage, spreadsheet/report artifacts, and a draft follow-up email file. Built as portfolio proof for Python automation, CSV/report workflows, and small business operations support.

## What Problem It Solves

Small businesses often keep order, payment, or follow-up data in messy spreadsheets. This prototype shows a simple local workflow that reads demo order data once and creates several useful business outputs: clean files, summary metrics, spreadsheet/report files, and a local follow-up email draft.

## Demo Data Disclaimer

All included data is fake/demo data. The sample company names and `.test` email addresses are not real client, employer, patient, or customer records. Do not use private business data in this repo.

## Features

- Reads demo order data from CSV.
- Cleans and rewrites order data to CSV.
- Generates a JSON summary with order count, paid total, pending total, and country totals.
- Saves demo orders into a local SQLite database.
- Generates an XLSX spreadsheet report using the Python standard library.
- Generates DOCX and PDF demo report artifacts.
- Parses a local demo HTML product file into JSON.
- Creates a local `.eml` draft file for follow-up review. It does not send email.

## Architecture And Data Flow

1. `app.py` calls `business_automation_cli.automation_toolkit.run_all()`.
2. The toolkit reads `data/demo_orders.csv` into typed order records.
3. It summarizes paid and pending totals.
4. It writes generated runtime files into `outputs/`.
5. It returns generated file paths as JSON in the terminal.
6. `samples/` contains selected public-safe sample artifacts generated from fake/demo data.

## Project Structure

```text
business-automation-cli/
  README.md
  app.py
  business_automation_cli/
    __init__.py
    automation_toolkit.py
  data/
    demo_orders.csv
    demo_products.html
  outputs/
    .gitkeep
  samples/
    clean_orders.csv
    orders_summary.json
    client_report.pdf
    orders_report.xlsx
  scripts/
    smoke_test.py
  .gitignore
```

## Setup

Python 3 is required. The project uses only the Python standard library.

No package installation is required.

## Run From Repo Root

```bash
python app.py
```

If your environment uses `python3`:

```bash
python3 app.py
```

## Expected Outputs

Running the app creates runtime files in `outputs/`:

- `clean_orders.csv`
- `orders_summary.json`
- `orders.sqlite`
- `orders_report.xlsx`
- `client_report.docx`
- `client_report.pdf`
- `scraped_products.json`
- `payment_followup.eml`

The SQLite file is generated locally and ignored by git. The `.eml` file is only a local draft file; this project does not send emails or run email campaigns.

## Samples

The `samples/` folder contains selected demo artifacts generated from fake/demo data:

- `clean_orders.csv`
- `orders_summary.json`
- `client_report.pdf`
- `orders_report.xlsx`

These samples are included as portfolio proof of file cleanup and report generation. They should not be treated as real client work.

## Smoke Test

From the repo root:

```bash
python scripts/smoke_test.py
```

Or:

```bash
python3 scripts/smoke_test.py
```

The smoke test checks that the app runs from the repo root, output files are generated locally, expected JSON keys exist, demo CSV exists, and no external source project path is required.

## Public-Safety Notes

- Uses fake/demo data only.
- Does not store secrets, credentials, cookies, browser sessions, or payment data.
- Does not send emails.
- Does not connect to external services.
- Does not require accounts or API keys.
- Generated SQLite files are ignored by git.
- Do not add real client, employer, patient, or private business files.

## What This Project Does Not Claim

This project does not claim:

- paid client work
- production deployment
- accounting or tax compliance
- guaranteed business results
- email campaign delivery
- real private client data handling
- senior developer status

## Future Improvements

- Add a small CLI argument for choosing input/output paths.
- Add a simple validation report for malformed CSV rows.
- Add charts or a clearer HTML report using fake data.
- Add focused unit tests or standard-library smoke tests.
- Build a small Django/Flask dashboard later as a separate project.
