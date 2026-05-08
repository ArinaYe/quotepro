from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
import pandas as pd
import io, os, json
from datetime import date

app = FastAPI(title="QuotePro API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Load catalogue ─────────────────────────────────────────────────────────────
XLSX_PATH = os.path.join(os.path.dirname(__file__), "rawmaterial.xlsx")

def load_catalogue():
    df = pd.read_excel(XLSX_PATH, header=1)
    df.columns = ["name", "qty_kg", "price_per_kg", "supplier", "option"]
    items = []
    for i, row in df.iterrows():
        if pd.isna(row["name"]) or not str(row["name"]).strip():
            continue
        raw_price = str(row["price_per_kg"]).strip() if pd.notna(row["price_per_kg"]) else ""
        try:
            price = float(raw_price.replace(",", "."))
            price_valid = True
        except (ValueError, AttributeError):
            price = 0.0
            price_valid = False

        option = str(row["option"]).strip() if pd.notna(row["option"]) else ""
        if not price_valid and raw_price:
            option = raw_price + (f"  |  {option}" if option else "")

        items.append({
            "id": i,
            "name": str(row["name"]).strip(),
            "supplier": str(row["supplier"]).strip() if pd.notna(row["supplier"]) else "",
            "qty_kg": str(row["qty_kg"]).strip() if pd.notna(row["qty_kg"]) else "",
            "price_per_kg": price,
            "price_valid": price_valid,
            "option": option,
        })
    return items

CATALOGUE = load_catalogue()

# ── Models ─────────────────────────────────────────────────────────────────────
class RecipeIngredient(BaseModel):
    name: str
    supplier: str = ""
    mg_per_capsule: float
    price_per_kg: float
    qty_kg: str = ""
    option: str = ""

class LineItem(BaseModel):
    desc: str
    qty: float
    unit: str
    unit_price: float
    sell_price: float
    line_total: float
    mult: float
    recipe: List[RecipeIngredient] = []

class QuoteData(BaseModel):
    quote_number: str
    client_name: str = ""
    company: str = ""
    email: str = ""
    phone: str = ""
    items: List[LineItem]
    subtotal: float
    discount_pct: float
    discount_amt: float
    tax_rate: float
    tax_amt: float
    total: float
    notes: str = ""

# ── Routes ─────────────────────────────────────────────────────────────────────
@app.get("/catalogue")
def get_catalogue(q: str = ""):
    if not q:
        return CATALOGUE[:50]
    q_lower = q.lower()
    return [item for item in CATALOGUE if q_lower in item["name"].lower()][:80]

@app.get("/catalogue/count")
def get_count():
    return {"count": len(CATALOGUE)}

@app.post("/pdf")
def export_pdf(data: QuoteData):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_RIGHT

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                             leftMargin=18*mm, rightMargin=18*mm,
                             topMargin=16*mm, bottomMargin=16*mm)
    styles = getSampleStyleSheet()
    NORM = styles["Normal"]
    NORM.textColor = colors.HexColor("#0f172a")
    RGHT = ParagraphStyle("R", parent=NORM, alignment=TA_RIGHT, textColor=colors.HexColor("#0f172a"))
    BG_C  = colors.HexColor("#1d4ed8")
    ACC_C = colors.HexColor("#1d4ed8")
    ING_BG  = colors.HexColor("#eef2ff")
    ING_TXT = colors.HexColor("#3730a3")
    MUTED_C = colors.HexColor("#64748b")

    story = []

    # header
    hdr_data = [[
        Paragraph('<font color="white"><b>QuotePro</b></font>',
                  ParagraphStyle("H1w", fontSize=18, fontName="Helvetica-Bold")),
        Paragraph(f'<font color="#e2e8f0">Quote #{data.quote_number}<br/>{date.today():%d %b %Y}</font>', RGHT)
    ]]
    hdr_tbl = Table(hdr_data, colWidths=["60%", "40%"])
    hdr_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), BG_C),
        ("TOPPADDING", (0,0), (-1,-1), 8), ("BOTTOMPADDING", (0,0), (-1,-1), 8),
        ("LEFTPADDING", (0,0), (-1,-1), 10), ("RIGHTPADDING", (0,0), (-1,-1), 10),
    ]))
    story += [hdr_tbl, Spacer(1, 8*mm)]

    story.append(Paragraph("Bill To", ParagraphStyle("lbl", fontSize=8, textColor=MUTED_C, fontName="Helvetica")))
    story.append(Paragraph(
        f'<font color="#0f172a"><b>{data.client_name}</b> / {data.company}<br/>'
        f'{data.email}  {data.phone}</font>', NORM))
    story += [Spacer(1, 6*mm), HRFlowable(width="100%", thickness=1, color=ACC_C), Spacer(1, 4*mm)]

    # items table
    col_heads = ["Description", "Qty", "Unit", "Unit Price", "Line Total"]
    tbl_data = [[Paragraph(f'<font color="white"><b>{h}</b></font>', NORM) for h in col_heads]]
    row_styles = []
    data_row = 1

    for it in data.items:
        tbl_data.append([
            Paragraph(f'<b>{it.desc}</b>', NORM),
            Paragraph(f'{it.qty:g}', RGHT),
            Paragraph(it.unit, NORM),
            Paragraph(f'€ {it.sell_price:,.4f}', RGHT),
            Paragraph(f'€ {it.line_total:,.2f}', RGHT),
        ])
        data_row += 1
        for ing in it.recipe:
            cost_cap = (ing.mg_per_capsule / 1_000_000) * ing.price_per_kg
            detail = f'({ing.supplier})  {ing.mg_per_capsule:g} mg  €{ing.price_per_kg:.2f}/kg'
            if ing.qty_kg: detail += f'  · {ing.qty_kg} kg'
            if ing.option: detail += f'  ⚠ {ing.option}'
            tbl_data.append([
                Paragraph(f'    ↳ {ing.name}  <font color="#64748b">{detail}</font>',
                          ParagraphStyle("ing", parent=NORM, fontSize=8, textColor=ING_TXT, leftIndent=10)),
                Paragraph("", NORM), Paragraph("", NORM), Paragraph("", NORM),
                Paragraph(f'€ {cost_cap:.6f}',
                          ParagraphStyle("ingr", parent=RGHT, fontSize=8, textColor=ING_TXT)),
            ])
            row_styles.append(("BACKGROUND", (0, data_row), (-1, data_row), ING_BG))
            data_row += 1

    items_tbl = Table(tbl_data, colWidths=["40%","10%","10%","20%","20%"])
    items_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), BG_C),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f1f5f9")]),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("TEXTCOLOR", (0,1), (-1,-1), colors.HexColor("#0f172a")),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("TOPPADDING", (0,0), (-1,-1), 5), ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING", (0,0), (-1,-1), 6), ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ("LINEBELOW", (0,0), (-1,0), 1, ACC_C),
        ("LINEBELOW", (0,1), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
    ] + row_styles))
    story += [items_tbl, Spacer(1, 6*mm)]

    # totals
    def trow(label, value, bold=False):
        fn = "Helvetica-Bold" if bold else "Helvetica"
        fc = colors.HexColor("#1d4ed8") if bold else colors.HexColor("#0f172a")
        return [
            Paragraph(f'<font name="{fn}" color="{fc.hexval()}">{label}</font>', RGHT),
            Paragraph(f'<font name="{fn}" color="{fc.hexval()}">{value}</font>', RGHT),
        ]

    totals_tbl = Table([
        trow("Subtotal", f'€ {data.subtotal:,.2f}'),
        trow(f'Discount ({data.discount_pct:.1f}%)', f'- € {data.discount_amt:,.2f}'),
        trow(f'Tax ({data.tax_rate:.1f}%)', f'€ {data.tax_amt:,.2f}'),
        trow("TOTAL", f'€ {data.total:,.2f}', bold=True),
    ], colWidths=["75%","25%"])
    totals_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ("BACKGROUND", (0,3), (-1,3), colors.HexColor("#e2e8f0")),
        ("TOPPADDING", (0,0), (-1,-1), 4), ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("LINEABOVE", (0,3), (-1,3), 1, ACC_C),
    ]))
    story.append(totals_tbl)

    if data.notes:
        story += [Spacer(1, 8*mm),
                  Paragraph("Notes", ParagraphStyle("lbl2", fontSize=9, textColor=MUTED_C, fontName="Helvetica-Bold")),
                  Paragraph(data.notes, NORM)]

    doc.build(story)
    buffer.seek(0)
    return StreamingResponse(buffer, media_type="application/pdf",
                              headers={"Content-Disposition": f'attachment; filename="{data.quote_number}.pdf"'})

@app.get("/")
def root():
    return {"status": "QuotePro API running"}
