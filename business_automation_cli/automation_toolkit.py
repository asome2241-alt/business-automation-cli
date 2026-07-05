from __future__ import annotations

import argparse
import csv
import json
import re
import sqlite3
import zipfile
from dataclasses import dataclass, asdict
from datetime import date
from email.message import EmailMessage
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable
from urllib.parse import quote
from xml.sax.saxutils import escape


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"


@dataclass(frozen=True)
class Order:
    order_id: str
    customer: str
    email: str
    total: float
    status: str
    country: str


def read_orders(path: Path = DATA_DIR / "demo_orders.csv") -> list[Order]:
    with path.open(newline="", encoding="utf-8") as file:
        rows = csv.DictReader(file)
        return [
            Order(
                order_id=row["order_id"],
                customer=row["customer"],
                email=row["email"],
                total=float(row["total"]),
                status=row["status"],
                country=row["country"],
            )
            for row in rows
        ]


def summarize_orders(orders: Iterable[Order]) -> dict[str, object]:
    orders = list(orders)
    paid_total = sum(order.total for order in orders if order.status == "paid")
    pending_total = sum(order.total for order in orders if order.status != "paid")
    by_country: dict[str, float] = {}
    for order in orders:
        by_country[order.country] = round(by_country.get(order.country, 0) + order.total, 2)

    return {
        "generated_at": date.today().isoformat(),
        "orders_count": len(orders),
        "paid_total": round(paid_total, 2),
        "pending_total": round(pending_total, 2),
        "by_country": by_country,
    }


def export_csv_json(orders: list[Order], output_dir: Path = OUTPUT_DIR) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    clean_csv = output_dir / "clean_orders.csv"
    summary_json = output_dir / "orders_summary.json"

    with clean_csv.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(asdict(orders[0]).keys()))
        writer.writeheader()
        writer.writerows(asdict(order) for order in orders)

    summary_json.write_text(
        json.dumps(summarize_orders(orders), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return [clean_csv, summary_json]


def export_sqlite(orders: list[Order], output_dir: Path = OUTPUT_DIR) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    database_path = output_dir / "orders.sqlite"
    with sqlite3.connect(database_path) as connection:
        connection.execute("DROP TABLE IF EXISTS orders")
        connection.execute(
            """
            CREATE TABLE orders (
                order_id TEXT PRIMARY KEY,
                customer TEXT NOT NULL,
                email TEXT NOT NULL,
                total REAL NOT NULL,
                status TEXT NOT NULL,
                country TEXT NOT NULL
            )
            """
        )
        connection.executemany(
            "INSERT INTO orders VALUES (:order_id, :customer, :email, :total, :status, :country)",
            [asdict(order) for order in orders],
        )
        connection.commit()
    return database_path


def _xml_cell(value: object, cell_type: str = "inlineStr") -> str:
    if isinstance(value, (int, float)):
        return f"<c><v>{value}</v></c>"
    return f"<c t=\"{cell_type}\"><is><t>{escape(str(value))}</t></is></c>"


def export_excel(orders: list[Order], output_dir: Path = OUTPUT_DIR) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    xlsx_path = output_dir / "orders_report.xlsx"
    headers = ["order_id", "customer", "email", "total", "status", "country"]
    rows = [headers] + [[getattr(order, header) for header in headers] for order in orders]
    sheet_rows = []
    for index, row in enumerate(rows, start=1):
        cells = "".join(_xml_cell(value) for value in row)
        sheet_rows.append(f"<row r=\"{index}\">{cells}</row>")

    files = {
        "[Content_Types].xml": """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>""",
        "_rels/.rels": """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>""",
        "xl/workbook.xml": """<?xml version="1.0" encoding="UTF-8"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<sheets><sheet name="Orders" sheetId="1" r:id="rId1"/></sheets>
</workbook>""",
        "xl/_rels/workbook.xml.rels": """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
</Relationships>""",
        "xl/worksheets/sheet1.xml": f"""<?xml version="1.0" encoding="UTF-8"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<sheetData>{''.join(sheet_rows)}</sheetData>
</worksheet>""",
    }
    with zipfile.ZipFile(xlsx_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return xlsx_path


def build_google_sheets_import_link(csv_path: Path) -> str:
    title = quote(csv_path.stem.replace("_", " "))
    return f"https://docs.google.com/spreadsheets/create?title={title}"


def export_docx(summary: dict[str, object], output_dir: Path = OUTPUT_DIR) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    docx_path = output_dir / "client_report.docx"
    paragraphs = [
        "تقرير مبيعات آلي",
        f"عدد الطلبات: {summary['orders_count']}",
        f"الإجمالي المدفوع: {summary['paid_total']}",
        f"المبالغ المعلقة: {summary['pending_total']}",
        "هذا الملف تقرير تجريبي مولد من بيانات CSV وهمية.",
    ]
    body = "".join(
        f"<w:p><w:r><w:t>{escape(paragraph)}</w:t></w:r></w:p>" for paragraph in paragraphs
    )
    files = {
        "[Content_Types].xml": """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>""",
        "_rels/.rels": """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>""",
        "word/document.xml": f"""<?xml version="1.0" encoding="UTF-8"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:body>{body}<w:sectPr/></w:body>
</w:document>""",
    }
    with zipfile.ZipFile(docx_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return docx_path


def export_pdf(summary: dict[str, object], output_dir: Path = OUTPUT_DIR) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = output_dir / "client_report.pdf"
    lines = [
        "Automated Sales Report",
        f"Orders count: {summary['orders_count']}",
        f"Paid total: {summary['paid_total']}",
        f"Pending total: {summary['pending_total']}",
    ]
    stream = "BT /F1 14 Tf 72 740 Td " + " T* ".join(
        f"({line}) Tj" for line in lines
    ) + " ET"
    objects = [
        "1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj",
        "2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj",
        "3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj",
        "4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj",
        f"5 0 obj << /Length {len(stream.encode('latin-1'))} >> stream\n{stream}\nendstream endobj",
    ]
    content = "%PDF-1.4\n"
    offsets = []
    for obj in objects:
        offsets.append(len(content.encode("latin-1")))
        content += obj + "\n"
    xref_start = len(content.encode("latin-1"))
    content += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
    for offset in offsets:
        content += f"{offset:010d} 00000 n \n"
    content += (
        f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref_start}\n%%EOF\n"
    )
    pdf_path.write_bytes(content.encode("latin-1"))
    return pdf_path


class ProductParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.products: list[dict[str, str]] = []
        self._current: dict[str, str] | None = None
        self._field: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        classes = dict(attrs).get("class", "")
        if tag == "article" and "product" in classes:
            self._current = {}
        elif self._current is not None and tag == "h2":
            self._field = "name"
        elif self._current is not None and "price" in classes:
            self._field = "price"
        elif self._current is not None and "currency" in classes:
            self._field = "currency"

    def handle_data(self, data: str) -> None:
        if self._current is not None and self._field:
            self._current[self._field] = data.strip()

    def handle_endtag(self, tag: str) -> None:
        if tag == "article" and self._current is not None:
            self.products.append(self._current)
            self._current = None
        self._field = None


def scrape_products(html_path: Path = DATA_DIR / "demo_products.html", output_dir: Path = OUTPUT_DIR) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    parser = ProductParser()
    parser.feed(html_path.read_text(encoding="utf-8"))
    output_path = output_dir / "scraped_products.json"
    output_path.write_text(json.dumps(parser.products, ensure_ascii=False, indent=2), encoding="utf-8")
    return output_path


def extract_emails(text: str) -> list[str]:
    pattern = r"[\w.+-]+@[\w-]+\.[\w.-]+"
    return sorted(set(re.findall(pattern, text)))


def export_email(orders: list[Order], summary: dict[str, object], output_dir: Path = OUTPUT_DIR) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    message = EmailMessage()
    message["From"] = "reports@example.com"
    message["To"] = ", ".join(order.email for order in orders if order.status != "paid")
    message["Subject"] = "Automated payment follow-up"
    message.set_content(
        "\n".join(
            [
                "Hello,",
                "",
                f"We found {summary['pending_total']} in pending or overdue orders.",
                "Please review the attached report in the client portal.",
                "",
                "Regards,",
                "Automation Bot",
            ]
        )
    )
    output_path = output_dir / "payment_followup.eml"
    output_path.write_text(message.as_string(), encoding="utf-8")
    return output_path


def run_all() -> dict[str, str]:
    orders = read_orders()
    summary = summarize_orders(orders)
    generated = {}
    clean_csv, summary_json = export_csv_json(orders)
    generated["csv"] = str(clean_csv)
    generated["json"] = str(summary_json)
    generated["sqlite"] = str(export_sqlite(orders))
    generated["xlsx"] = str(export_excel(orders))
    generated["google_sheets"] = build_google_sheets_import_link(clean_csv)
    generated["docx"] = str(export_docx(summary))
    generated["pdf"] = str(export_pdf(summary))
    generated["scraping"] = str(scrape_products())
    generated["email"] = str(export_email(orders, summary))
    generated["extracted_emails"] = ", ".join(extract_emails(Path(generated["email"]).read_text(encoding="utf-8")))
    return generated


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Python automation examples for business files.")
    parser.add_argument("--json", action="store_true", help="Print generated paths as JSON.")
    args = parser.parse_args()
    generated = run_all()
    if args.json:
        print(json.dumps(generated, ensure_ascii=False, indent=2))
    else:
        for name, value in generated.items():
            print(f"{name}: {value}")


if __name__ == "__main__":
    main()
