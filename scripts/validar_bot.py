"""
Validador automático de bots de Kommo Salesbot.

Uso:
  python validar_bot.py bot.json                  # Validar estructura
  python validar_bot.py bot.json --db             # Validar con DB (campos/etapas)
  python validar_bot.py data/bots/                # Validar todos los bots de un dir
  python validar_bot.py bot.json --output DIR     # Guardar reporte en archivo

Requiere: pip install python-dotenv psycopg2-binary (para --db)
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

# Handlers observados en 803 salesbots reales de 2 cuentas Kommo (2026-07-30).
# El conteo es la cantidad de veces que aparece el handler en esos bots.
VALID_HANDLERS = {
    # --- medidos live ---
    "goto",            # 1426
    "send_message",    # 1013
    "action",          #  367
    "conditions",      #  195  <-- el nombre real es PLURAL (no "condition")
    "waits",           #  146
    "distribution",    #   18
    "trigger",         #   10
    "start",           #   10
    "wait_answer",     #    5
    "list_message",    #    5
    "reaction",        #    3
    "validations",     #    2
    "send_internal",   #    2
    "_start", "_stop",
    # --- documentados, no observados en la muestra ---
    "condition", "webhook", "widget_request",
    "filter", "find", "show", "buttons", "preset", "meta",
}

# Acciones (params.name dentro de handler "action") observadas en la misma muestra.
VALID_ACTIONS = {
    # --- medidas live ---
    "change_status",              # 128
    "set_custom_fields",          #  94
    "change_responsible_user",    #  79  <-- no "set_responsible"
    "add_note",                   #  49
    "set_tag",                    #  14  <-- una sola accion, no add_tag/remove_tag
    "change_conversation_status", #   3
    # --- documentadas, no observadas en la muestra ---
    "add_tag", "remove_tag", "set_responsible",
    "create_task", "set_budget", "create_lead", "link_contact", "link_company",
    "complete_task", "accept_unsorted", "decline_unsorted",
    "send_email", "subscribe_user", "unsubscribe_user",
}


class BotValidator:
    def __init__(self, json_path, use_db=False):
        self.json_path = Path(json_path)
        self.use_db = use_db
        self.errors = []
        self.warnings = []
        self.passes = []
        self.bot_name = ""
        self.steps = {}
        self.raw = None
        self.db_fields = set()
        self.db_statuses = set()
        self.db_pipelines = set()

        if use_db:
            self._load_db_data()

    def _load_db_data(self):
        try:
            from dotenv import load_dotenv
            load_dotenv(Path(__file__).parent.parent / "credentials" / ".env")
            import psycopg2
            conn = psycopg2.connect(
                host=os.getenv("PG_HOST", "localhost"),
                port=os.getenv("PG_PORT", "5432"),
                database=os.getenv("PG_DATABASE", "kommo_audit"),
                user=os.getenv("PG_USER", "auditor"),
                password=os.getenv("PG_PASSWORD", ""),
            )
            cur = conn.cursor()
            cur.execute("SELECT id FROM custom_fields")
            self.db_fields = {str(row[0]) for row in cur.fetchall()}
            cur.execute("SELECT id FROM pipeline_statuses")
            self.db_statuses = {str(row[0]) for row in cur.fetchall()}
            cur.execute("SELECT id FROM pipelines")
            self.db_pipelines = {str(row[0]) for row in cur.fetchall()}
            conn.close()
        except Exception as e:
            self.warnings.append(f"No se pudo conectar a DB: {e}")

    def _pass(self, rule, msg):
        self.passes.append(f"[PASS] {rule} {msg}")

    def _fail(self, rule, msg):
        self.errors.append(f"[FAIL] {rule} {msg}")

    def _warn(self, rule, msg):
        self.warnings.append(f"[WARN] {rule} {msg}")

    def validate(self):
        """Ejecutar todas las validaciones."""
        if not self._validate_structure():
            return self._generate_report()

        self._validate_handlers()
        self._validate_references()
        self._validate_best_practices()
        self._validate_whatsapp()
        self._validate_logic()

        return self._generate_report()

    def _validate_structure(self):
        """Nivel 1: Estructura del JSON."""
        # 1.1 JSON válido
        try:
            with open(self.json_path, "r", encoding="utf-8") as f:
                self.raw = json.load(f)
            self._pass("1.1", "JSON válido")
        except json.JSONDecodeError as e:
            self._fail("1.1", f"JSON inválido: {e}")
            return False
        except FileNotFoundError:
            self._fail("1.1", f"Archivo no encontrado: {self.json_path}")
            return False

        # 1.2 Estructura model.
        # Kommo devuelve dos formas: el export de la UI viene envuelto en {"model": {...}}
        # y el API interno lo devuelve plano ({"id", "name", "text", "positions"}).
        model = self.raw.get("model") if isinstance(self.raw.get("model"), dict) else self.raw
        if "text" in model and "name" in model:
            self.bot_name = model["name"]
            self._pass("1.2", f"Estructura model correcta (bot: {self.bot_name})")
        else:
            self._fail("1.2", "Falta model.text o model.name")
            return False

        # Parsear pasos
        try:
            text = json.loads(model["text"]) if isinstance(model["text"], str) else model["text"]
            self.steps = {k: v for k, v in text.items() if k.isdigit()}
            self._pass("1.3", f"Pasos numéricos: {len(self.steps)} encontrados")
        except json.JSONDecodeError:
            self._fail("1.3", "model.text no es JSON válido")
            return False

        # 1.4 Handlers válidos
        invalid = set()
        for step_num, step in self.steps.items():
            for q in step.get("question", []):
                h = q.get("handler", "")
                if h and h not in VALID_HANDLERS:
                    invalid.add(h)
        if invalid:
            self._fail("1.4", f"Handlers no reconocidos: {invalid}")
        else:
            self._pass("1.4", "Todos los handlers son válidos")

        # 1.5 Tiene inicio y fin
        all_handlers = set()
        for step in self.steps.values():
            for q in step.get("question", []):
                all_handlers.add(q.get("handler", ""))

        has_stop = "_stop" in all_handlers or any(
            q.get("handler") == "goto" and q.get("params", {}).get("type") == "finish"
            for step in self.steps.values()
            for q in step.get("question", [])
        )
        if has_stop:
            self._pass("1.5", "Bot tiene nodo de fin")
        else:
            self._warn("1.5", "No se detectó nodo de fin explícito")

        return True

    def _validate_handlers(self):
        """Validar acciones dentro de handlers."""
        for step_num, step in self.steps.items():
            for q in step.get("question", []):
                if q.get("handler") == "action":
                    action_name = q.get("params", {}).get("name", "")
                    if action_name and action_name not in VALID_ACTIONS:
                        self._warn("2.0", f"Acción no reconocida en paso {step_num}: {action_name}")

    def _validate_references(self):
        """Nivel 2: Integridad de referencias."""
        if not self.use_db:
            self._warn("2.x", "Validación de referencias omitida (usar --db para activar)")
            return

        for step_num, step in self.steps.items():
            for q in step.get("question", []):
                params = q.get("params", {}) or {}
                handler = q.get("handler", "")

                # Verificar campos personalizados
                if handler == "action" and params.get("name") == "set_custom_fields":
                    cf = params.get("params", {}).get("custom_field", "")
                    if "cf." in cf:
                        cf_id = cf.split("cf.")[-1].rstrip("}}")
                        if cf_id in self.db_fields:
                            self._pass("2.1", f"Campo cf.{cf_id} existe en DB")
                        else:
                            self._fail("2.1", f"Campo cf.{cf_id} NO encontrado en DB (paso {step_num})")

                # Verificar etapas
                if handler == "action" and params.get("name") == "change_status":
                    status_id = str(params.get("params", {}).get("value", ""))
                    pipeline_id = str(params.get("params", {}).get("pipeline_id", ""))
                    if status_id and status_id in self.db_statuses:
                        self._pass("2.2", f"Etapa {status_id} existe en DB")
                    elif status_id:
                        self._fail("2.2", f"Etapa {status_id} NO encontrada en DB (paso {step_num})")
                    if pipeline_id and pipeline_id in self.db_pipelines:
                        self._pass("2.3", f"Pipeline {pipeline_id} existe en DB")
                    elif pipeline_id:
                        self._fail("2.3", f"Pipeline {pipeline_id} NO encontrado en DB (paso {step_num})")

    def _validate_best_practices(self):
        """Nivel 3: Buenas prácticas."""
        has_start_bot = False
        has_stop_after_start = False
        has_tags = False

        for step_num, step in self.steps.items():
            for q in step.get("question", []):
                handler = q.get("handler", "")
                params = q.get("params", {}) or {}

                # 3.1 Stop después de start
                if handler == "start":
                    has_start_bot = True
                    # Verificar si el siguiente paso es finish
                    next_steps = [
                        q2 for q2 in step.get("question", [])
                        if q2.get("handler") == "goto"
                        and q2.get("params", {}).get("type") == "finish"
                    ]
                    if next_steps:
                        has_stop_after_start = True

                # 3.2 on_error en send_message
                if handler == "send_message":
                    on_error = params.get("on_error")
                    if on_error:
                        self._pass("3.2", f"send_message en paso {step_num} tiene on_error")
                    else:
                        self._warn("3.2", f"send_message en paso {step_num} sin on_error")

                # 3.3 Timer en waits
                if handler == "waits":
                    conditions = params.get("conditions", [])
                    has_msg = any(c.get("event", {}).get("source") == "message" for c in conditions)
                    has_timer = any(c.get("event", {}).get("source") == "timer" for c in conditions)
                    if has_msg and not has_timer:
                        self._warn("3.3", f"wait en paso {step_num}: espera mensaje sin timer de respaldo")
                    elif has_msg and has_timer:
                        self._pass("3.3", f"wait en paso {step_num}: tiene message + timer")

                # 3.4 Etiquetas
                if handler == "action" and params.get("name") in ("add_tag", "remove_tag"):
                    has_tags = True

        if has_start_bot:
            if has_stop_after_start:
                self._pass("3.1", "Bot se detiene después de iniciar otro bot")
            else:
                self._fail("3.1", "Bot inicia otro bot pero NO se detiene después")

        if has_tags:
            self._pass("3.4", "Bot usa etiquetas de control")
        else:
            self._warn("3.4", "Bot no usa etiquetas de control")

    def _validate_whatsapp(self):
        """Nivel 4: Reglas de WhatsApp."""
        has_send = False
        has_prior_wait_msg = False

        for step_num in sorted(self.steps.keys(), key=int):
            step = self.steps[step_num]
            for q in step.get("question", []):
                handler = q.get("handler", "")
                params = q.get("params", {}) or {}

                if handler == "waits":
                    conditions = params.get("conditions", [])
                    if any(c.get("event", {}).get("source") == "message" for c in conditions):
                        has_prior_wait_msg = True

                if handler == "send_message":
                    has_send = True
                    if params.get("chat_sources"):
                        if not has_prior_wait_msg and int(step_num) > 0:
                            self._warn("4.1", f"send_message en paso {step_num}: "
                                       "posible envío fuera de ventana 24h (sin espera previa de mensaje)")

    def _validate_logic(self):
        """Nivel 5: Lógica del flujo."""
        # 5.1 Detección simple de bucles.
        #
        # OJO con el `type` del salto: `{"step": N, "type": "finish"}` NO apunta al paso N.
        # Los bloques de fin llevan su propio contador, independiente del de los pasos.
        # Si no se filtra por type == "question", un bot sano dispara falsos "posible bucle"
        # (y, en validadores que ademas cruzan contra la lista de pasos, falsos
        # "salta a un paso inexistente").
        for step_num, step in self.steps.items():
            for q in step.get("question", []):
                if q.get("handler") != "goto":
                    continue
                params = q.get("params", {}) or {}
                if params.get("type") != "question":
                    continue
                target = params.get("step")
                if target is not None and int(str(target)) <= int(step_num):
                    self._warn("5.1", f"Posible bucle: paso {step_num} → paso {target}")

    def _generate_report(self):
        """Generar reporte de validación."""
        total_pass = len(self.passes)
        total_fail = len(self.errors)
        total_warn = len(self.warnings)
        result = "PASS ✅" if total_fail == 0 else "FAIL ❌"

        lines = [
            "═" * 60,
            f"  REPORTE DE VALIDACIÓN - {self.json_path.name}",
            f"  Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "═" * 60,
            "",
            "📋 INFORMACIÓN DEL BOT",
            f"  Nombre: {self.bot_name or 'N/A'}",
            f"  Pasos: {len(self.steps)}",
            f"  Archivo: {self.json_path}",
            "",
            "━" * 60,
        ]

        if self.passes:
            lines.append("")
            for p in self.passes:
                lines.append(f"  ✅ {p}")

        if self.warnings:
            lines.append("")
            for w in self.warnings:
                lines.append(f"  ⚠️  {w}")

        if self.errors:
            lines.append("")
            for e in self.errors:
                lines.append(f"  ❌ {e}")

        lines.extend([
            "",
            "━" * 60,
            "",
            f"📊 RESULTADO: {result} ({total_pass} pass, {total_fail} errores, {total_warn} advertencias)",
            "",
            "═" * 60,
        ])

        report = "\n".join(lines)
        return report, total_fail == 0


def main():
    parser = argparse.ArgumentParser(description="Validador de bots Kommo Salesbot")
    parser.add_argument("path", help="Archivo JSON o directorio con JSONs")
    parser.add_argument("--db", action="store_true", help="Validar referencias con PostgreSQL")
    parser.add_argument("--output", type=str, help="Directorio para guardar reportes")
    args = parser.parse_args()

    path = Path(args.path)
    files = list(path.glob("*.json")) if path.is_dir() else [path]

    if not files:
        print(f"No se encontraron archivos JSON en {path}")
        sys.exit(1)

    all_pass = True
    for json_file in files:
        validator = BotValidator(json_file, use_db=args.db)
        report, passed = validator.validate()
        print(report)
        print()

        if not passed:
            all_pass = False

        if args.output:
            output_dir = Path(args.output)
            output_dir.mkdir(parents=True, exist_ok=True)
            report_name = f"validacion_{json_file.stem}_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
            (output_dir / report_name).write_text(report, encoding="utf-8")
            print(f"  📁 Reporte guardado: {output_dir / report_name}\n")

    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
