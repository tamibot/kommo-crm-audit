"""
Genera PDF profesional del informe de auditoría combinando todos los docs.

Uso:
  python generar_pdf.py                              # Genera informe_auditoria.pdf
  python generar_pdf.py --output mi_informe.pdf      # Nombre personalizado
  python generar_pdf.py --cliente "Empresa XYZ"      # Con nombre del cliente

Requiere: pip install markdown weasyprint
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime

try:
    import markdown
except ImportError:
    print("ERROR: Instala markdown → pip install markdown")
    sys.exit(1)

try:
    from weasyprint import HTML
except ImportError:
    print("ERROR: Instala weasyprint → pip install weasyprint")
    print("       En macOS: brew install pango")
    sys.exit(1)

DOCS_DIR = Path(__file__).parent.parent / "docs"
OUTPUT_DIR = Path(__file__).parent.parent

# Orden de los documentos en el PDF
DOC_ORDER = [
    "estructura_crm.md",
    "etapas_pipeline.md",
    "campos_personalizados.md",
    "flujo_bots.md",
    "diagramas_bots.md",
    "activadores.md",
    "referencia_acciones_bot.md",
    "reglas_whatsapp.md",
    "errores_detectados.md",
    "mejoras.md",
    "plan_accion.md",
    "guia_implementacion.md",
]

CSS_STYLE = """
@page {
    size: A4;
    margin: 2cm;
    @bottom-center {
        content: "Página " counter(page) " de " counter(pages);
        font-size: 9pt;
        color: #666;
    }
}

body {
    font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
    font-size: 11pt;
    line-height: 1.6;
    color: #333;
}

h1 {
    color: #1a1a2e;
    border-bottom: 3px solid #16213e;
    padding-bottom: 10px;
    page-break-before: always;
    margin-top: 40px;
}

h1:first-of-type {
    page-break-before: avoid;
}

h2 {
    color: #16213e;
    border-bottom: 1px solid #ddd;
    padding-bottom: 5px;
    margin-top: 30px;
}

h3 { color: #0f3460; margin-top: 20px; }

table {
    width: 100%;
    border-collapse: collapse;
    margin: 15px 0;
    font-size: 10pt;
}

th {
    background-color: #16213e;
    color: white;
    padding: 8px 12px;
    text-align: left;
}

td {
    padding: 6px 12px;
    border-bottom: 1px solid #ddd;
}

tr:nth-child(even) { background-color: #f8f9fa; }

code {
    background-color: #f4f4f4;
    padding: 2px 6px;
    border-radius: 3px;
    font-size: 10pt;
}

pre {
    background-color: #1a1a2e;
    color: #e0e0e0;
    padding: 15px;
    border-radius: 5px;
    overflow-x: auto;
    font-size: 9pt;
    page-break-inside: avoid;
}

blockquote {
    border-left: 4px solid #16213e;
    margin-left: 0;
    padding: 10px 20px;
    background-color: #f8f9fa;
    color: #555;
}

.cover-page {
    text-align: center;
    padding-top: 200px;
    page-break-after: always;
}

.cover-page h1 {
    font-size: 32pt;
    border: none;
    color: #16213e;
    page-break-before: avoid;
}

.cover-page .subtitle {
    font-size: 18pt;
    color: #555;
    margin-top: 20px;
}

.cover-page .date {
    font-size: 14pt;
    color: #888;
    margin-top: 40px;
}

.cover-page .company {
    font-size: 16pt;
    color: #16213e;
    margin-top: 60px;
    font-weight: bold;
}

.toc { page-break-after: always; }
.toc h1 { page-break-before: avoid; }
.toc ul { list-style-type: none; padding-left: 0; }
.toc li { padding: 5px 0; border-bottom: 1px dotted #ddd; }
"""


def generar_portada(cliente="Cliente"):
    fecha = datetime.now().strftime("%d de %B de %Y")
    return f"""
    <div class="cover-page">
        <h1>Auditoría CRM Kommo</h1>
        <div class="subtitle">Informe de Bots, Flujos y Plan de Acción</div>
        <div class="company">{cliente}</div>
        <div class="date">{fecha}</div>
    </div>
    """


def generar_indice(docs_content):
    toc = ['<div class="toc">', "<h1>Índice</h1>", "<ul>"]
    for i, (name, _) in enumerate(docs_content, 1):
        clean_name = name.replace("_", " ").replace(".md", "").title()
        toc.append(f"<li>{i}. {clean_name}</li>")
    toc.extend(["</ul>", "</div>"])
    return "\n".join(toc)


def main():
    parser = argparse.ArgumentParser(description="Generador de PDF de auditoría")
    parser.add_argument("--output", type=str, default="informe_auditoria.pdf")
    parser.add_argument("--cliente", type=str, default="Cliente")
    args = parser.parse_args()

    print(f"📄 Generando PDF: {args.output}\n")

    md_extensions = ["tables", "fenced_code", "codehilite", "toc"]
    md_converter = markdown.Markdown(extensions=md_extensions)

    # Leer documentos
    docs_content = []
    for doc_name in DOC_ORDER:
        doc_path = DOCS_DIR / doc_name
        if doc_path.exists():
            content = doc_path.read_text(encoding="utf-8")
            docs_content.append((doc_name, content))
            print(f"  ✅ {doc_name}")
        else:
            print(f"  ⚠️  {doc_name} (no encontrado, omitido)")

    # Construir HTML
    html_parts = [
        f"<html><head><style>{CSS_STYLE}</style></head><body>",
        generar_portada(args.cliente),
        generar_indice(docs_content),
    ]

    for doc_name, content in docs_content:
        md_converter.reset()
        html_content = md_converter.convert(content)
        html_parts.append(f'<div class="section">{html_content}</div>')

    html_parts.append("</body></html>")
    full_html = "\n".join(html_parts)

    # Generar PDF
    output_path = OUTPUT_DIR / args.output
    HTML(string=full_html).write_pdf(str(output_path))

    print(f"\n✅ PDF generado: {output_path.resolve()}")
    print(f"   Tamaño: {output_path.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
