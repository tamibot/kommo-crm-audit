"""
Script de análisis de bots y generación de diagramas Mermaid.

Uso:
  python analizar.py --estructura     # Reporte de estructura del CRM
  python analizar.py --diagramas      # Generar diagramas Mermaid por bot
  python analizar.py --errores        # Detectar errores y problemas
  python analizar.py --all            # Todo lo anterior

Requiere: pip install psycopg2-binary
"""

import os
import sys
import json
import argparse
from pathlib import Path

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
except ImportError:
    print("ERROR: Instala psycopg2 → pip install psycopg2-binary")
    sys.exit(1)

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / "credentials" / ".env")
except ImportError:
    pass

DOCS_DIR = Path(__file__).parent.parent / "docs"
DATA_DIR = Path(__file__).parent.parent / "data"

PG_CONFIG = {
    "host": os.getenv("PG_HOST", "localhost"),
    "port": os.getenv("PG_PORT", "5432"),
    "database": os.getenv("PG_DATABASE", "kommo_audit"),
    "user": os.getenv("PG_USER", "auditor"),
    "password": os.getenv("PG_PASSWORD", ""),
}


def get_db():
    return psycopg2.connect(**PG_CONFIG, cursor_factory=RealDictCursor)


# ============================================================
# ESTRUCTURA
# ============================================================
def generar_estructura():
    """Genera reporte de estructura del CRM."""
    conn = get_db()
    cur = conn.cursor()

    output = ["# Estructura del CRM - Reporte Automático\n"]
    output.append(f"> Generado automáticamente\n\n---\n")

    # Pipelines
    cur.execute("SELECT * FROM pipelines ORDER BY sort")
    pipelines = cur.fetchall()
    output.append("## Pipelines\n")
    for p in pipelines:
        output.append(f"### {p['name']} (ID: {p['id']})")
        output.append(f"- Principal: {'Sí' if p['is_main'] else 'No'}")
        output.append(f"- Archivo: {'Sí' if p['is_archive'] else 'No'}\n")

        cur.execute(
            "SELECT * FROM pipeline_statuses WHERE pipeline_id = %s ORDER BY sort",
            (p["id"],),
        )
        statuses = cur.fetchall()
        output.append("| # | Etapa | ID | Color | Tipo |")
        output.append("|---|-------|----|-------|------|")
        for i, s in enumerate(statuses, 1):
            output.append(f"| {i} | {s['name']} | {s['id']} | {s['color'] or '-'} | {s['type'] or '-'} |")
        output.append("")

    # Campos personalizados
    for entity in ["leads", "contacts", "companies"]:
        cur.execute(
            "SELECT * FROM custom_fields WHERE entity_type = %s ORDER BY sort",
            (entity,),
        )
        fields = cur.fetchall()
        entity_name = {"leads": "Leads", "contacts": "Contactos", "companies": "Empresas"}[entity]
        output.append(f"\n## Campos Personalizados - {entity_name}\n")
        output.append("| # | Nombre | Tipo | ID | Obligatorio |")
        output.append("|---|--------|------|----|-------------|")
        for i, f in enumerate(fields, 1):
            req = "Sí" if f["is_required"] else "No"
            output.append(f"| {i} | {f['name']} | {f['field_type']} | {f['id']} | {req} |")

    # Bots
    cur.execute("SELECT * FROM bots ORDER BY name")
    bots = cur.fetchall()
    output.append(f"\n## Bots ({len(bots)} encontrados)\n")
    output.append("| # | Nombre | Pasos | WhatsApp | Condiciones | Distribución | Llama otros bots |")
    output.append("|---|--------|-------|----------|-------------|--------------|------------------|")
    for i, b in enumerate(bots, 1):
        wa = "✅" if b["has_whatsapp"] else "❌"
        cond = "✅" if b["has_conditions"] else "❌"
        dist = "✅" if b["has_distribution"] else "❌"
        other = "✅" if b["calls_other_bots"] else "❌"
        output.append(f"| {i} | {b['name']} | {b['steps_count']} | {wa} | {cond} | {dist} | {other} |")

    conn.close()

    filepath = DOCS_DIR / "estructura_crm.md"
    filepath.write_text("\n".join(output), encoding="utf-8")
    print(f"✅ Reporte de estructura generado: {filepath}")


# ============================================================
# DIAGRAMAS MERMAID
# ============================================================
HANDLER_ICONS = {
    "send_message": "📨",
    "waits": "⏳",
    "action": "⚡",
    "distribution": "🔀",
    "start": "🤖",
    "condition": "❓",
    "goto": "➡️",
    "webhook": "🌐",
}


def generar_diagrama_bot(bot, steps):
    """Genera diagrama Mermaid para un bot."""
    lines = ["```mermaid", "flowchart TD"]
    lines.append('    START([🟢 Inicio])')

    # Agrupar pasos por step_number
    steps_by_num = {}
    for s in steps:
        num = s["step_number"]
        if num not in steps_by_num:
            steps_by_num[num] = []
        steps_by_num[num].append(s)

    prev_node = "START"
    for step_num in sorted(steps_by_num.keys()):
        step_actions = steps_by_num[step_num]
        main_action = step_actions[0]
        handler = main_action["handler"]
        icon = HANDLER_ICONS.get(handler, "📦")
        params = main_action.get("params", {}) or {}
        node_id = f"N{step_num}"

        if handler == "send_message":
            label = f'{icon} Enviar mensaje'
            lines.append(f'    {node_id}["{label}"]')

        elif handler == "waits":
            conditions = params.get("conditions", [{}])
            event = conditions[0].get("event", {}) if conditions else {}
            if event.get("source") == "message":
                label = f"{icon} Esperar respuesta"
            elif event.get("source") == "timer":
                delay = event.get("delay", 0)
                label = f"{icon} Timer {delay}s"
            else:
                label = f"{icon} Esperar"
            lines.append(f'    {node_id}{{"{label}"}}')

        elif handler == "action":
            action_name = params.get("name", main_action.get("action_name", ""))
            if action_name == "change_status":
                status_id = params.get("params", {}).get("value", "?")
                label = f"{icon} Cambiar etapa\\nID: {status_id}"
            elif action_name == "set_custom_fields":
                cf = params.get("params", {}).get("custom_field", "?")
                label = f"{icon} Establecer campo\\n{cf}"
            elif action_name == "add_tag":
                tag = params.get("params", {}).get("tag_name", "?")
                label = f"{icon} Etiqueta: {tag}"
            else:
                label = f"{icon} {action_name}"
            lines.append(f'    {node_id}["{label}"]')

        elif handler == "distribution":
            dist_type = params.get("type", "round_robin")
            label = f"{icon} {dist_type}"
            lines.append(f'    {node_id}{{"{label}"}}')

        elif handler == "start":
            bot_id = params.get("bot", "?")
            label = f"{icon} Iniciar Bot #{bot_id}"
            lines.append(f'    {node_id}["{label}"]')

        elif handler == "goto":
            continue  # goto no es un nodo visual

        elif handler in ("_start", "_stop"):
            continue

        else:
            label = f"{icon} {handler}"
            lines.append(f'    {node_id}["{label}"]')

        # Conexión
        if prev_node:
            lines.append(f'    {prev_node} --> {node_id}')
        prev_node = node_id

    # Nodo final
    lines.append(f'    {prev_node} --> FIN([🔴 Fin])')
    lines.append("```")

    return "\n".join(lines)


def generar_diagramas():
    """Genera diagramas Mermaid para todos los bots."""
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM bots ORDER BY name")
    bots = cur.fetchall()

    output = ["# Diagramas de Flujo de Bots\n"]
    output.append("> Generado automáticamente desde PostgreSQL\n\n---\n")

    for bot in bots:
        cur.execute(
            "SELECT * FROM bot_steps WHERE bot_id = %s ORDER BY step_number",
            (bot["id"],),
        )
        steps = cur.fetchall()

        output.append(f"## {bot['name']}\n")
        output.append(f"- **Pasos:** {bot['steps_count']}")
        output.append(f"- **WhatsApp:** {'Sí' if bot['has_whatsapp'] else 'No'}")
        output.append(f"- **Distribución:** {'Sí' if bot['has_distribution'] else 'No'}")
        output.append(f"- **Llama otros bots:** {'Sí' if bot['calls_other_bots'] else 'No'}\n")

        diagram = generar_diagrama_bot(bot, steps)
        output.append(diagram)
        output.append("\n---\n")

    conn.close()

    filepath = DOCS_DIR / "diagramas_bots.md"
    filepath.write_text("\n".join(output), encoding="utf-8")
    print(f"✅ Diagramas generados: {filepath}")


# ============================================================
# DETECCIÓN DE ERRORES
# ============================================================
def detectar_errores():
    """Detecta errores comunes en los bots."""
    conn = get_db()
    cur = conn.cursor()

    output = ["# Errores y Problemas Detectados\n"]
    output.append("> Análisis automático\n\n---\n")
    errores = []

    cur.execute("SELECT * FROM bots ORDER BY name")
    bots = cur.fetchall()

    for bot in bots:
        cur.execute(
            "SELECT * FROM bot_steps WHERE bot_id = %s ORDER BY step_number",
            (bot["id"],),
        )
        steps = cur.fetchall()

        # Error: Bot inicia otro sin detenerse
        has_start = any(s["handler"] == "start" for s in steps)
        if has_start and bot["calls_other_bots"]:
            # Verificar si hay _stop después del start
            start_steps = [s for s in steps if s["handler"] == "start"]
            for ss in start_steps:
                errores.append({
                    "bot": bot["name"],
                    "tipo": "CRÍTICO",
                    "descripcion": f"Inicia otro bot (step {ss['step_number']}) - verificar que se detiene después",
                })

        # Error: send_message sin on_error
        send_steps = [s for s in steps if s["handler"] == "send_message"]
        for ss in send_steps:
            params = ss.get("params", {}) or {}
            if not params.get("on_error"):
                errores.append({
                    "bot": bot["name"],
                    "tipo": "MEJORA",
                    "descripcion": f"send_message (step {ss['step_number']}) sin manejo de error (on_error)",
                })

        # Error: wait sin timeout
        wait_steps = [s for s in steps if s["handler"] == "waits"]
        for ws in wait_steps:
            params = ws.get("params", {}) or {}
            conditions = params.get("conditions", [])
            has_timer = any(
                c.get("event", {}).get("source") == "timer" for c in conditions
            )
            has_message = any(
                c.get("event", {}).get("source") == "message" for c in conditions
            )
            if has_message and not has_timer:
                errores.append({
                    "bot": bot["name"],
                    "tipo": "ADVERTENCIA",
                    "descripcion": f"wait (step {ws['step_number']}) espera mensaje sin timer de respaldo",
                })

    # Imprimir
    if errores:
        output.append("| # | Bot | Tipo | Descripción |")
        output.append("|---|-----|------|-------------|")
        for i, e in enumerate(errores, 1):
            output.append(f"| {i} | {e['bot']} | {e['tipo']} | {e['descripcion']} |")
    else:
        output.append("No se detectaron errores automáticamente.\n")

    conn.close()

    filepath = DOCS_DIR / "errores_detectados.md"
    filepath.write_text("\n".join(output), encoding="utf-8")
    print(f"✅ Análisis de errores generado: {filepath}")
    print(f"   → {len(errores)} problemas detectados")


# ============================================================
# MAIN
# ============================================================
def main():
    parser = argparse.ArgumentParser(description="Analizador de bots Kommo")
    parser.add_argument("--estructura", action="store_true")
    parser.add_argument("--diagramas", action="store_true")
    parser.add_argument("--errores", action="store_true")
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()

    if args.all or args.estructura:
        generar_estructura()
    if args.all or args.diagramas:
        generar_diagramas()
    if args.all or args.errores:
        detectar_errores()

    if not any([args.estructura, args.diagramas, args.errores, args.all]):
        parser.print_help()


if __name__ == "__main__":
    main()
