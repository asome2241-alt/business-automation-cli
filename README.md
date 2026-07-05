# Business Automation CLI

A local Python CLI prototype that turns fake/demo order data into cleaned CSV files, JSON summaries, SQLite runtime storage, spreadsheet/report artifacts, and a reviewable follow-up email draft.

Built as portfolio proof for Python automation, CSV/report workflows, and small business operations support.

## What Problem It Solves

Small businesses often keep order, payment, or follow-up data in messy spreadsheets. This prototype shows a simple local workflow that reads structured demo order data once and creates several useful business outputs:

- cleaned CSV files
- summary metrics
- spreadsheet reports
- PDF/DOCX report artifacts
- local follow-up draft files

The goal is to demonstrate how repetitive spreadsheet and reporting work can be turned into a repeatable local automation workflow.

## Demo Data Disclaimer

All included data is fake/demo data.

The sample company names and `.test` email addresses are not real client, employer, patient, or customer records. Do not use private business data in this repo.

## Features

- Reads demo order data from CSV.
- Cleans and rewrites order data to CSV.
- Generates a JSON summary with order count, paid total, pending total, and country totals.
- Saves demo orders into a local SQLite database.
- Generates an XLSX spreadsheet report using the Python standard library.
- Generates DOCX and PDF demo report artifacts.
- Parses a local demo HTML product file into JSON.
- Creates a local `.eml` draft file for follow-up review.
- Runs locally without external accounts, APIs, or package installation.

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

Python 3 is required.

The project uses only the Python standard library. No package installation is required.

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

The SQLite file is generated locally and ignored by git.

The `.eml` file is only a local draft file for review. This project does not send emails or run email campaigns.

## Samples

The `samples/` folder contains selected demo artifacts generated from fake/demo data:

- `clean_orders.csv`
- `orders_summary.json`
- `client_report.pdf`
- `orders_report.xlsx`

These samples are included as portfolio proof of file cleanup, report generation, and repeatable output creation from structured demo data.

## Smoke Test

From the repo root:

```bash
python scripts/smoke_test.py
```

Or:

```bash
python3 scripts/smoke_test.py
```

The smoke test checks that:

- the app runs from the repo root
- output files are generated locally
- expected JSON keys exist
- demo CSV exists
- no external source project path is required

## Public-Safety Notes

- Uses fake/demo data only.
- Does not store secrets, credentials, cookies, browser sessions, or payment data.
- Does not send emails.
- Does not connect to external services.
- Does not require accounts or API keys.
- Generated SQLite files are ignored by git.
- Do not add real client, employer, patient, or private business files.

## Portfolio Value

This project demonstrates a complete local reporting workflow from raw demo order data to cleaned files, summary metrics, spreadsheet reports, PDF/DOCX artifacts, and a reviewable follow-up draft.

It is useful as proof of:

- Python automation with standard-library tooling.
- CSV cleanup and structured data processing.
- Small business reporting workflows.
- Reproducible file generation from demo data.
- Clear separation between input data, runtime outputs, and public sample artifacts.

## Potential Business Value

For a small business workflow, this type of automation can help reduce repetitive spreadsheet cleanup, make basic reporting easier to review, and create repeatable outputs from a single structured input file.

Examples of practical use cases this type of workflow can support after proper adaptation:

- order summary reports
- payment status summaries
- basic sales/order exports
- follow-up review lists
- internal reporting drafts
- repeatable file cleanup workflows

## Project Scope And Responsible Use

This repository is a portfolio prototype built with fake/demo data. It is designed to show the structure of a practical local automation workflow, not to replace a production business system.

For real business use, the workflow should be reviewed, tested with non-sensitive sample data, and adapted to the client's exact data structure, reporting needs, and privacy requirements.

This project is not positioned as:

- accounting or tax software
- a production email campaign system
- a live business intelligence platform
- a guarantee of business results
- a system for handling sensitive client, employer, patient, or private business data without proper review

## Future Improvements

- Add a small CLI argument for choosing input/output paths.
- Add a simple validation report for malformed CSV rows.
- Add charts or a clearer HTML report using fake data.
- Add focused unit tests or standard-library smoke tests.
- Build a small Django/Flask dashboard later as a separate project.
