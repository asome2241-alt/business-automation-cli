from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_OUTPUTS = [
    ROOT / "outputs/clean_orders.csv",
    ROOT / "outputs/orders_summary.json",
    ROOT / "outputs/orders.sqlite",
    ROOT / "outputs/orders_report.xlsx",
    ROOT / "outputs/client_report.docx",
    ROOT / "outputs/client_report.pdf",
    ROOT / "outputs/scraped_products.json",
    ROOT / "outputs/payment_followup.eml",
]
EXPECTED_SUMMARY_KEYS = {"generated_at", "orders_count", "paid_total", "pending_total", "by_country"}
FORBIDDEN_SOURCE_PATH = "/Users/asome2241gmail.com/hasoup/"


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def main() -> None:
    demo_csv = ROOT / "data/demo_orders.csv"
    if not demo_csv.exists():
        fail("data/demo_orders.csv is missing")

    app = ROOT / "app.py"
    result = subprocess.run(
        [sys.executable, str(app)],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        fail(f"app.py failed: {result.stderr.strip() or result.stdout.strip()}")

    try:
        generated = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        fail(f"app.py did not print valid JSON: {exc}")

    for output_path in EXPECTED_OUTPUTS:
        if not output_path.exists():
            fail(f"expected output missing: {output_path.relative_to(ROOT)}")

    summary_path = ROOT / "outputs/orders_summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    missing = EXPECTED_SUMMARY_KEYS - set(summary)
    if missing:
        fail(f"summary missing keys: {sorted(missing)}")

    root_resolved = str(ROOT.resolve())
    for key, value in generated.items():
        if key == "google_sheets" or not isinstance(value, str):
            continue
        if FORBIDDEN_SOURCE_PATH in value:
            fail(f"generated path uses external source project: {key}")
        if key != "extracted_emails" and value.startswith("/") and not value.startswith(root_resolved):
            fail(f"generated path outside staging repo: {key} -> {value}")

    print("PASS: smoke test completed")


if __name__ == "__main__":
    main()
