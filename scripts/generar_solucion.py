"""
Generador de documentos de solución/implementación basado en el contexto del CRM.

Uso:
  python generar_solucion.py --tipo error --descripcion "Bot envía mensajes duplicados"
  python generar_solucion.py --tipo solicitud --descripcion "Crear bot de reactivación"

Requiere: pip install python-dotenv psycopg2-binary
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / "credentials" / ".env")
except ImportError:
    pass

DOCS_DIR = Path(__file__).parent.parent / "docs"
SOLUTIONS_DIR = Path(__file__).parent.parent / "soluciones"

# Patrones de errores conocidos con diagnóstico y solución
ERROR_PATTERNS = {
    "duplicados": {
        "keywords": ["duplicado", "doble", "dos veces", "múltiples", "repetido"],
        "pattern": "duplicate_messages",
        "diagnosis": "Mensajes duplicados generalmente ocurren cuando un bot inicia otro sin detenerse, "
                     "o cuando dos bots con triggers similares se ejecutan simultáneamente.",
        "checks": [
            "Verificar si algún bot usa 'start' (iniciar otro bot) sin un '_stop' posterior",
            "Verificar si hay dos bots con activadores que se solapan",
            "Verificar si algún bot no tiene etiqueta de control para evitar re-ejecución",
        ],
        "solution_steps": [
            "Agregar nodo '_stop' (fin) después de cada nodo 'start' (iniciar otro bot)",
            "Agregar etiqueta de control al inicio de cada bot: 'bot_[nombre]_activo'",
            "Agregar condición al inicio: solo ejecutar si NO tiene la etiqueta",
            "Remover etiqueta al final del bot",
        ],
    },
    "no_envia": {
        "keywords": ["no envía", "no llega", "no entrega", "no manda", "no recibe", "falla envío"],
        "pattern": "message_not_sent",
        "diagnosis": "El mensaje no se entrega generalmente porque se intenta enviar fuera de la ventana "
                     "de 24 horas de WhatsApp sin usar una plantilla aprobada.",
        "checks": [
            "Verificar si hay un timer > 24h antes del send_message",
            "Verificar si el send_message usa plantilla cuando debería",
            "Verificar si el chat_source (canal) es correcto",
            "Verificar si el contacto tiene número de teléfono válido",
        ],
        "solution_steps": [
            "Si hay timer > 24h antes del mensaje, cambiar a plantilla aprobada",
            "Verificar que la plantilla esté en estado 'Approved' en el proveedor WABA",
            "Agregar manejo de error (on_error) al send_message",
            "Crear tarea automática al responsable si falla el envío",
        ],
    },
    "colgado": {
        "keywords": ["colgado", "no avanza", "atascado", "stuck", "detenido", "parado"],
        "pattern": "bot_stuck",
        "diagnosis": "El bot se queda esperando indefinidamente porque tiene un 'wait' que espera "
                     "un mensaje del contacto pero no tiene timer de respaldo.",
        "checks": [
            "Verificar si hay nodos 'waits' con source='message' sin condición de timer",
            "Verificar si algún 'goto' apunta a un paso que no existe",
            "Verificar si hay un bucle sin condición de salida",
        ],
        "solution_steps": [
            "Agregar condición de timer (ej: 24h) a cada 'wait' que espera mensaje",
            "En la ruta del timer, agregar acción alternativa (plantilla, tarea, cambio de etapa)",
            "Verificar que todos los 'goto' apunten a pasos existentes",
        ],
    },
    "campo_error": {
        "keywords": ["campo", "custom field", "no existe", "error campo", "field"],
        "pattern": "field_not_found",
        "diagnosis": "El bot referencia un campo personalizado que no existe o fue eliminado.",
        "checks": [
            "Verificar los IDs de campos en los nodos 'set_custom_fields'",
            "Comparar con los campos existentes en la base de datos",
        ],
        "solution_steps": [
            "Consultar la DB: SELECT * FROM custom_fields WHERE id = [ID]",
            "Si no existe, crear el campo vía API o desde la interfaz de Kommo",
            "Actualizar el bot con el nuevo ID del campo",
        ],
    },
    "etapa_error": {
        "keywords": ["etapa", "stage", "status", "pipeline", "no existe etapa"],
        "pattern": "stage_not_found",
        "diagnosis": "El bot intenta mover un lead a una etapa que no existe o fue eliminada.",
        "checks": [
            "Verificar los IDs de etapas en los nodos 'change_status'",
            "Comparar con las etapas existentes en la base de datos",
        ],
        "solution_steps": [
            "Consultar la DB: SELECT * FROM pipeline_statuses WHERE id = [ID]",
            "Si no existe, crear la etapa vía API",
            "Actualizar el bot con el nuevo ID de la etapa",
        ],
    },
}


def get_db():
    """Conectar a PostgreSQL."""
    try:
        import psycopg2
        from psycopg2.extras import RealDictCursor
        return psycopg2.connect(
            host=os.getenv("PG_HOST", "localhost"),
            port=os.getenv("PG_PORT", "5432"),
            database=os.getenv("PG_DATABASE", "kommo_audit"),
            user=os.getenv("PG_USER", "auditor"),
            password=os.getenv("PG_PASSWORD", ""),
            cursor_factory=RealDictCursor,
        )
    except Exception:
        return None


def find_related_bots(description, conn):
    """Buscar bots relacionados con la descripción."""
    if not conn:
        return []
    cur = conn.cursor()
    keywords = description.lower().split()
    results = []
    cur.execute("SELECT id, name, steps_count, has_whatsapp, calls_other_bots FROM bots")
    for bot in cur.fetchall():
        score = sum(1 for kw in keywords if kw in bot["name"].lower())
        if score > 0:
            results.append({**bot, "score": score})
    return sorted(results, key=lambda x: x["score"], reverse=True)


def detect_error_pattern(description):
    """Detectar patrón de error basado en la descripción."""
    desc_lower = description.lower()
    matches = []
    for pattern_key, pattern in ERROR_PATTERNS.items():
        score = sum(1 for kw in pattern["keywords"] if kw in desc_lower)
        if score > 0:
            matches.append((score, pattern_key, pattern))
    return sorted(matches, key=lambda x: x[0], reverse=True)


def get_available_resources(conn):
    """Obtener recursos disponibles del CRM."""
    if not conn:
        return {"pipelines": [], "fields": [], "statuses": []}
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM pipelines ORDER BY sort")
    pipelines = cur.fetchall()
    cur.execute("SELECT id, name, field_type, entity_type FROM custom_fields ORDER BY entity_type, name")
    fields = cur.fetchall()
    cur.execute("""SELECT s.id, s.name, p.name as pipeline_name
                   FROM pipeline_statuses s JOIN pipelines p ON p.id = s.pipeline_id
                   ORDER BY p.sort, s.sort""")
    statuses = cur.fetchall()
    return {"pipelines": pipelines, "fields": fields, "statuses": statuses}


def generate_error_doc(description):
    """Generar documento de solución para un error."""
    conn = get_db()
    patterns = detect_error_pattern(description)
    related_bots = find_related_bots(description, conn)

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    slug = description[:50].lower().replace(" ", "_").replace("/", "")

    lines = [
        f"# Solución de Error",
        f"**Fecha:** {now}",
        f"**Descripción:** {description}",
        "",
        "---",
        "",
    ]

    # Diagnóstico
    lines.append("## Diagnóstico\n")
    if patterns:
        best = patterns[0]
        pattern = best[2]
        lines.append(f"**Patrón detectado:** `{pattern['pattern']}`\n")
        lines.append(f"**Análisis:** {pattern['diagnosis']}\n")
        lines.append("**Verificaciones:**")
        for check in pattern["checks"]:
            lines.append(f"- [ ] {check}")
        lines.append("")
    else:
        lines.append("No se detectó un patrón conocido. Revisar manualmente los bots relacionados.\n")

    # Bots relacionados
    if related_bots:
        lines.append("## Bots Relacionados\n")
        lines.append("| Bot | Pasos | WhatsApp | Llama otros bots |")
        lines.append("|-----|-------|----------|------------------|")
        for bot in related_bots[:5]:
            wa = "Sí" if bot["has_whatsapp"] else "No"
            other = "Sí" if bot["calls_other_bots"] else "No"
            lines.append(f"| {bot['name']} | {bot['steps_count']} | {wa} | {other} |")
        lines.append("")

    # Solución
    lines.append("## Solución Paso a Paso\n")
    if patterns:
        pattern = patterns[0][2]
        for i, step in enumerate(pattern["solution_steps"], 1):
            lines.append(f"### Paso {i}")
            lines.append(f"{step}\n")
    else:
        lines.append("### Paso 1: Identificar el bot afectado")
        lines.append("Revisar los bots listados arriba y abrir su JSON.\n")
        lines.append("### Paso 2: Analizar el flujo")
        lines.append("Revisar cada nodo del bot buscando la causa del error.\n")
        lines.append("### Paso 3: Corregir y validar")
        lines.append("```bash\npython scripts/validar_bot.py data/bots/bot_corregido.json --db\n```\n")

    # Validación post-corrección
    lines.extend([
        "## Validación Post-Corrección\n",
        "- [ ] Bot exportado como JSON",
        "- [ ] Validación automática pasada (`validar_bot.py`)",
        "- [ ] Probado con lead de prueba",
        "- [ ] Monitoreado 24h sin recurrencia del error",
        "- [ ] Documentado en base de conocimiento",
    ])

    if conn:
        conn.close()

    doc = "\n".join(lines)
    save_solution("errores", slug, doc)
    return doc


def generate_request_doc(description):
    """Generar documento de implementación para una solicitud."""
    conn = get_db()
    resources = get_available_resources(conn)

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    slug = description[:50].lower().replace(" ", "_").replace("/", "")

    lines = [
        f"# Implementación de Solicitud",
        f"**Fecha:** {now}",
        f"**Descripción:** {description}",
        "",
        "---",
        "",
    ]

    # Recursos disponibles
    lines.append("## Recursos Disponibles en el CRM\n")

    if resources["pipelines"]:
        lines.append("### Pipelines")
        lines.append("| ID | Nombre |")
        lines.append("|----|--------|")
        for p in resources["pipelines"]:
            lines.append(f"| {p['id']} | {p['name']} |")
        lines.append("")

    if resources["statuses"]:
        lines.append("### Etapas")
        lines.append("| ID | Etapa | Pipeline |")
        lines.append("|----|-------|----------|")
        for s in resources["statuses"][:20]:
            lines.append(f"| {s['id']} | {s['name']} | {s['pipeline_name']} |")
        lines.append("")

    if resources["fields"]:
        lines.append("### Campos Personalizados Disponibles")
        lines.append("| ID | Nombre | Tipo | Entidad |")
        lines.append("|----|--------|------|---------|")
        for f in resources["fields"][:20]:
            lines.append(f"| {f['id']} | {f['name']} | {f['field_type']} | {f['entity_type']} |")
        lines.append("")

    # Template de implementación
    lines.extend([
        "## Diseño del Bot\n",
        "### Diagrama de Flujo",
        "```mermaid",
        "flowchart TD",
        '    START([🟢 Inicio]) --> TAG["Agregar tag control"]',
        '    TAG --> MSG["📨 Mensaje principal"]',
        '    MSG --> WAIT{"⏳ Esperar respuesta + Timer"}',
        '    WAIT -->|Respondió| ACTION["⚡ Acción"]',
        '    WAIT -->|Timer| ALT["📋 Ruta alternativa"]',
        '    ACTION --> UNTAG["Remover tag"]',
        '    ALT --> UNTAG',
        '    UNTAG --> FIN([🔴 Fin])',
        "```",
        "",
        "> Adaptar este diagrama según la solicitud específica.",
        "",
        "## Guía de Implementación\n",
        "### Paso 1: Verificar campos necesarios",
        "Revisar la tabla de campos disponibles. Si falta alguno:\n",
        "```bash",
        'curl -X POST https://SUBDOMINIO.kommo.com/api/v4/leads/custom_fields \\',
        '  -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" \\',
        '  -d \'[{"name": "NOMBRE", "type": "TIPO"}]\'',
        "```\n",
        "### Paso 2: Verificar etapas necesarias",
        "Revisar la tabla de etapas. Si falta alguna:\n",
        "```bash",
        'curl -X POST https://SUBDOMINIO.kommo.com/api/v4/leads/pipelines/PIPELINE_ID/statuses \\',
        '  -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" \\',
        '  -d \'[{"name": "NOMBRE", "sort": ORDEN}]\'',
        "```\n",
        "### Paso 3: Crear plantillas de WhatsApp (si aplica)",
        "Si el bot enviará mensajes fuera de la ventana de 24h:",
        "1. Crear plantilla en el panel del proveedor WABA",
        "2. Categoría: Utility (transaccional) o Marketing",
        "3. Esperar aprobación de Meta (1-48h)\n",
        "### Paso 4: Construir el bot en Kommo",
        "Seguir el diagrama de flujo nodo por nodo.\n",
        "### Paso 5: Configurar activador",
        "Definir qué evento dispara el bot y qué condiciones aplican.\n",
        "### Paso 6: Exportar y validar",
        "```bash",
        "python scripts/validar_bot.py data/bots/nuevo_bot.json --db",
        "```\n",
        "## Checklist\n",
        "- [ ] Campos personalizados verificados/creados",
        "- [ ] Etapas verificadas/creadas",
        "- [ ] Plantillas de WhatsApp creadas y aprobadas (si aplica)",
        "- [ ] Bot construido en Kommo",
        "- [ ] Activador configurado",
        "- [ ] Bot exportado como JSON",
        "- [ ] Validación automática pasada",
        "- [ ] Probado con lead de prueba",
        "- [ ] Bot activado en producción",
        "- [ ] Documentado en base de datos",
    ])

    if conn:
        conn.close()

    doc = "\n".join(lines)
    save_solution("solicitudes", slug, doc)
    return doc


def save_solution(category, slug, content):
    """Guardar solución en el directorio correspondiente."""
    output_dir = SOLUTIONS_DIR / category
    output_dir.mkdir(parents=True, exist_ok=True)
    date_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"{date_str}_{slug[:60]}.md"
    filepath = output_dir / filename
    filepath.write_text(content, encoding="utf-8")
    print(f"📁 Documento guardado: {filepath}")


def main():
    parser = argparse.ArgumentParser(description="Generador de documentos de solución")
    parser.add_argument("--tipo", required=True, choices=["error", "solicitud"])
    parser.add_argument("--descripcion", required=True, help="Descripción del error o solicitud")
    args = parser.parse_args()

    print(f"\n🔍 Analizando {args.tipo}: {args.descripcion}\n")

    if args.tipo == "error":
        doc = generate_error_doc(args.descripcion)
    else:
        doc = generate_request_doc(args.descripcion)

    print("\n" + "=" * 60)
    print(doc)
    print("=" * 60)


if __name__ == "__main__":
    main()
