# Script to create sample medical invoices as PDFs
# Creates 3 invoices with different medicines
# Some medicines will be in stock, some out of stock
# This triggers both warehouse orders and vendor search naturally

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fpdf import FPDF
from utils.logger import get_logger

logger = get_logger(__name__)

def create_invoice(filename: str, invoice_no: str, medicines: list):
    pdf = FPDF()
    pdf.add_page()

    # Header
    pdf.set_font("Arial", "B", 16)
    pdf.cell(200, 10, "MEDICAL INVOICE", ln=True, align="C")
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, f"Invoice No: {invoice_no}", ln=True, align="C")
    pdf.cell(200, 10, f"MedCare Pharmacy, Pune, Maharashtra", ln=True, align="C")
    pdf.ln(10)

    # Table header
    pdf.set_font("Arial", "B", 12)
    pdf.cell(80, 10, "Medicine Name", border=1)
    pdf.cell(40, 10, "Quantity", border=1)
    pdf.cell(40, 10, "Unit Price", border=1)
    pdf.cell(30, 10, "Total", border=1)
    pdf.ln()

    # Table rows
    pdf.set_font("Arial", size=11)
    for med in medicines:
        total = med["quantity"] * med["price"]
        pdf.cell(80, 10, med["name"], border=1)
        pdf.cell(40, 10, str(med["quantity"]), border=1)
        pdf.cell(40, 10, f"Rs {med['price']}", border=1)
        pdf.cell(30, 10, f"Rs {total}", border=1)
        pdf.ln()

    # Save to invoices folder
    output_path = f"data/invoices/{filename}"
    pdf.output(output_path)
    logger.info(f"Invoice created: {output_path}")

if __name__ == "__main__":
    os.makedirs("data/invoices", exist_ok=True)

    # Invoice 1 — all medicines in stock
    create_invoice(
        filename="invoice_001.pdf",
        invoice_no="INV-001",
        medicines=[
            {"name": "Paracetamol 500mg", "quantity": 10, "price": 2.50},
            {"name": "Ibuprofen 400mg", "quantity": 5, "price": 5.00},
            {"name": "Dolo 650mg", "quantity": 8, "price": 3.00},
        ]
    )

    # Invoice 2 — mix of in stock and out of stock
    create_invoice(
        filename="invoice_002.pdf",
        invoice_no="INV-002",
        medicines=[
            {"name": "Azithromycin 500mg", "quantity": 6, "price": 25.00},
            {"name": "Cetirizine 10mg", "quantity": 10, "price": 3.50},
            {"name": "Pantoprazole 40mg", "quantity": 4, "price": 9.00},
        ]
    )

    # Invoice 3 — mostly out of stock medicines
    create_invoice(
        filename="invoice_003.pdf",
        invoice_no="INV-003",
        medicines=[
            {"name": "Montelukast 10mg", "quantity": 5, "price": 18.00},
            {"name": "Metformin 500mg", "quantity": 20, "price": 8.00},
            {"name": "Losartan 50mg", "quantity": 15, "price": 11.00},
        ]
    )

    logger.info("All 3 sample invoices created successfully")