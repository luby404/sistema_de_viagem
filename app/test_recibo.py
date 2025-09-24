from jinja2 import Environment, FileSystemLoader
from xhtml2pdf import pisa
import os
import datetime

# --- Dados do recibo ---
agency = {
    "name": "Agência Exemplo",
    "address": "Av. Principal, Luanda",
    "phone": "+244 912 345 678"
}
passenger = {"name": "João Silva", "doc": "TAP: 123456789"}
items = [
    {"description": "Bilhete Luanda -> Lubango", "amount": "AON 45.000"},
    {"description": "Taxa Embarque", "amount": "AON 1.500"},
]
totals = {"subtotal": "AON 46.500", "tax": None, "total": "AON 46.500"}
payment = {"method": "Cartão"}
receipt = {
    "number": "RC-001",
    "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
    "notes": "Recibo não reembolsável"
}

# --- Renderizar Jinja2 ---
env = Environment(loader=FileSystemLoader("templates"))
template = env.get_template("recibo.html")
html = template.render(
    agency=agency,
    passenger=passenger,
    items=items,
    totals=totals,
    payment=payment,
    receipt=receipt
)

# --- Gerar PDF com xhtml2pdf ---
output_file = "recibo.pdf"
with open(output_file, "wb") as f:
    pisa_status = pisa.CreatePDF(html, dest=f)

if pisa_status.err:
    print("Erro ao gerar PDF")
else:
    print(f"Recibo gerado: {os.path.abspath(output_file)}")
