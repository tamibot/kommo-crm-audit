"""
Script principal para extraer datos del CRM Kommo vía API y almacenarlos en PostgreSQL.

Uso:
  python kommo_api.py --validate          # Validar token y permisos
  python kommo_api.py --all               # Extraer todo (solo archivos JSON)
  python kommo_api.py --all --db          # Extraer todo y guardar en PostgreSQL
  python kommo_api.py --load-bots DIR     # Cargar JSON de bots a PostgreSQL

Requiere: pip install requests python-dotenv psycopg2-binary
"""

import os
import sys
import json
import time
import argparse
import requests
from pathlib import Path
from datetime import datetime

try:
    from dotenv import load_dotenv
except ImportError:
    print("ERROR: Instala python-dotenv → pip install python-dotenv")
    sys.exit(1)

# ============================================================
# CONFIGURACIÓN
# ============================================================
load_dotenv(Path(__file__).parent.parent / "credentials" / ".env")

SUBDOMAIN = os.getenv("KOMMO_SUBDOMAIN", "")
ACCESS_TOKEN = os.getenv("KOMMO_ACCESS_TOKEN", "")
BASE_URL = f"https://{SUBDOMAIN}.kommo.com/api/v4" if SUBDOMAIN else ""

HEADERS = {
    "Authorization": f"Bearer {ACCESS_TOKEN}",
    "Content-Type": "application/json",
}

DATA_DIR = Path(__file__).parent.parent / "data"
RATE_LIMIT_DELAY = 0.15  # ~7 req/seg máximo de Kommo

# PostgreSQL config
PG_CONFIG = {
    "host": os.getenv("PG_HOST", "localhost"),
    "port": os.getenv("PG_PORT", "5432"),
    "database": os.getenv("PG_DATABASE", "kommo_audit"),
    "user": os.getenv("PG_USER", "auditor"),
    "password": os.getenv("PG_PASSWORD", ""),
}


def get_db_connection():
    """Obtener conexión a PostgreSQL."""
    try:
        import psycopg2
        return psycopg2.connect(**PG_CONFIG)
    except ImportError:
        print("WARN: psycopg2 no instalado. Instalar con: pip install psycopg2-binary")
        return None
    except Exception as e:
        print(f"WARN: No se pudo conectar a PostgreSQL: {e}")
        return None


def api_request(endpoint, method="GET", params=None):
    """Hacer request a la API de Kommo con rate limiting."""
    time.sleep(RATE_LIMIT_DELAY)
    url = f"{BASE_URL}{endpoint}"
    response = requests.request(method, url, headers=HEADERS, params=params)
    response.raise_for_status()
    return response.json()


def save_json(data, filepath):
    """Guardar datos como JSON."""
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  📁 Guardado: {filepath}")


# ============================================================
# VALIDACIÓN
# ============================================================
def validate_token():
    """Validar que el token funciona y tiene los permisos necesarios."""
    print(f"\n🔍 Validando conexión a {SUBDOMAIN}.kommo.com ...\n")

    if not SUBDOMAIN:
        print("❌ KOMMO_SUBDOMAIN no configurado en .env")
        return False
    if not ACCESS_TOKEN:
        print("❌ KOMMO_ACCESS_TOKEN no configurado en .env")
        return False

    # Test 1: Cuenta
    try:
        account = api_request("/account", params={"with": "amojo_id"})
        print(f"✅ Conexión exitosa")
        print(f"   Cuenta: {account.get('name', 'N/A')}")
        print(f"   ID: {account.get('id', 'N/A')}")
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            print("❌ Token inválido o expirado. Renovar con refresh_token.")
        elif e.response.status_code == 403:
            print("❌ Sin permisos suficientes. Verificar integración en Kommo.")
        else:
            print(f"❌ Error HTTP {e.response.status_code}: {e}")
        return False
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        return False

    # Test 2: Pipelines
    try:
        pipelines = api_request("/leads/pipelines")
        count = len(pipelines.get("_embedded", {}).get("pipelines", []))
        print(f"✅ Acceso a pipelines ({count} encontrados)")
    except Exception:
        print("❌ Sin acceso a pipelines")

    # Test 3: Custom fields - leads
    try:
        fields = api_request("/leads/custom_fields")
        count = len(fields.get("_embedded", {}).get("custom_fields", []))
        print(f"✅ Acceso a campos personalizados de leads ({count} campos)")
    except Exception:
        print("❌ Sin acceso a campos personalizados de leads")

    # Test 4: Custom fields - contacts
    try:
        fields = api_request("/contacts/custom_fields")
        count = len(fields.get("_embedded", {}).get("custom_fields", []))
        print(f"✅ Acceso a campos personalizados de contactos ({count} campos)")
    except Exception:
        print("❌ Sin acceso a campos personalizados de contactos")

    # Test 5: Custom fields - companies
    try:
        fields = api_request("/companies/custom_fields")
        count = len(fields.get("_embedded", {}).get("custom_fields", []))
        print(f"✅ Acceso a campos personalizados de empresas ({count} campos)")
    except Exception:
        print("❌ Sin acceso a campos personalizados de empresas")

    # Test DB
    conn = get_db_connection()
    if conn:
        print(f"✅ Conexión a PostgreSQL ({PG_CONFIG['database']})")
        conn.close()
    else:
        print("⚠️  PostgreSQL no disponible (opcional)")

    print("\n✅ Validación completada\n")
    return True


# ============================================================
# EXTRACCIÓN DE DATOS
# ============================================================
def extract_pipelines(save_to_db=False):
    """Extraer pipelines y etapas."""
    print("\n📊 Extrayendo pipelines y etapas...")
    data = api_request("/leads/pipelines")
    save_json(data, DATA_DIR / "pipelines" / "pipelines.json")

    pipelines = data.get("_embedded", {}).get("pipelines", [])
    print(f"  → {len(pipelines)} pipelines encontrados")

    if save_to_db:
        conn = get_db_connection()
        if conn:
            cur = conn.cursor()
            for p in pipelines:
                cur.execute(
                    """INSERT INTO pipelines (id, name, sort, is_main, is_archive, account_id)
                       VALUES (%s, %s, %s, %s, %s, %s)
                       ON CONFLICT (id) DO UPDATE SET name=EXCLUDED.name, sort=EXCLUDED.sort""",
                    (p["id"], p["name"], p.get("sort", 0), p.get("is_main", False),
                     p.get("is_archive", False), p.get("account_id")),
                )
                statuses = p.get("_embedded", {}).get("statuses", [])
                for s in statuses:
                    cur.execute(
                        """INSERT INTO pipeline_statuses (id, pipeline_id, name, sort, color, type)
                           VALUES (%s, %s, %s, %s, %s, %s)
                           ON CONFLICT (id) DO UPDATE SET name=EXCLUDED.name, sort=EXCLUDED.sort""",
                        (s["id"], p["id"], s["name"], s.get("sort", 0),
                         s.get("color"), s.get("type")),
                    )
                print(f"  → Pipeline '{p['name']}': {len(statuses)} etapas guardadas en DB")
            conn.commit()
            conn.close()

    return data


def extract_custom_fields(entity="leads", save_to_db=False):
    """Extraer campos personalizados de una entidad."""
    print(f"\n📋 Extrayendo campos personalizados de {entity}...")
    data = api_request(f"/{entity}/custom_fields")
    save_json(data, DATA_DIR / "custom_fields" / f"{entity}_custom_fields.json")

    fields = data.get("_embedded", {}).get("custom_fields", [])
    print(f"  → {len(fields)} campos encontrados")

    if save_to_db:
        conn = get_db_connection()
        if conn:
            cur = conn.cursor()
            for f in fields:
                enums = json.dumps(f.get("enums", []))
                cur.execute(
                    """INSERT INTO custom_fields (id, entity_type, name, field_type, sort, is_required, enums)
                       VALUES (%s, %s, %s, %s, %s, %s, %s)
                       ON CONFLICT (id) DO UPDATE SET name=EXCLUDED.name, field_type=EXCLUDED.field_type""",
                    (f["id"], entity, f["name"], f.get("type"), f.get("sort", 0),
                     f.get("is_required", False), enums),
                )
            conn.commit()
            conn.close()
            print(f"  → {len(fields)} campos guardados en DB")

    return data


# ============================================================
# CARGA DE BOTS
# ============================================================
def load_bots_from_directory(bots_dir):
    """Cargar JSON de bots desde un directorio a PostgreSQL."""
    bots_dir = Path(bots_dir)
    if not bots_dir.exists():
        print(f"ERROR: Directorio {bots_dir} no existe")
        return

    json_files = list(bots_dir.glob("*.json"))
    if not json_files:
        print(f"No se encontraron archivos .json en {bots_dir}")
        return

    conn = get_db_connection()
    if not conn:
        print("ERROR: PostgreSQL no disponible")
        return

    cur = conn.cursor()
    print(f"\n🤖 Cargando {len(json_files)} bots desde {bots_dir}...\n")

    for json_file in json_files:
        with open(json_file, "r", encoding="utf-8") as f:
            raw = json.load(f)

        model = raw.get("model", {})
        name = model.get("name", json_file.stem)
        text = json.loads(model.get("text", "{}"))

        # Contar pasos
        steps_count = len([k for k in text.keys() if k.isdigit()])

        # Analizar características
        has_whatsapp = False
        has_conditions = False
        has_distribution = False
        calls_other_bots = False
        pipeline_ids = set()
        status_ids = set()
        cf_ids = set()

        for step_key, step_data in text.items():
            if not step_key.isdigit():
                continue
            for q in step_data.get("question", []):
                handler = q.get("handler", "")
                params = q.get("params", {})

                if handler == "send_message":
                    if params.get("chat_sources"):
                        has_whatsapp = True

                if handler == "condition":
                    has_conditions = True

                if handler == "distribution":
                    has_distribution = True

                if handler == "start":
                    calls_other_bots = True

                if handler == "action":
                    action_name = params.get("name", "")
                    action_params = params.get("params", {})
                    if action_name == "change_status":
                        pipeline_ids.add(action_params.get("pipeline_id"))
                        status_ids.add(action_params.get("value"))
                    if action_name == "set_custom_fields":
                        cf_ref = action_params.get("custom_field", "")
                        if "cf." in cf_ref:
                            cf_id = cf_ref.split("cf.")[-1].rstrip("}}")
                            cf_ids.add(cf_id)

        # Insertar bot
        cur.execute(
            """INSERT INTO bots (name, json_raw, steps_count, has_whatsapp, has_conditions,
                                 has_distribution, calls_other_bots, related_pipeline_ids,
                                 related_status_ids, related_custom_field_ids)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
               RETURNING id""",
            (name, json.dumps(raw), steps_count, has_whatsapp, has_conditions,
             has_distribution, calls_other_bots,
             list(filter(None, pipeline_ids)),
             list(filter(None, status_ids)),
             list(filter(None, cf_ids))),
        )
        bot_id = cur.fetchone()[0]

        # Insertar pasos
        for step_key, step_data in text.items():
            if not step_key.isdigit():
                continue
            for q in step_data.get("question", []):
                handler = q.get("handler", "")
                params = q.get("params", {})
                action_name = params.get("name", "") if handler == "action" else ""
                next_step = None
                if handler == "goto":
                    next_step = params.get("step")

                cur.execute(
                    """INSERT INTO bot_steps (bot_id, step_number, handler, action_name, params, next_step, block_uuid)
                       VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                    (bot_id, int(step_key), handler, action_name,
                     json.dumps(params), next_step, step_data.get("block_uuid")),
                )

        print(f"  ✅ Bot '{name}': {steps_count} pasos, WA={has_whatsapp}, "
              f"Conds={has_conditions}, Dist={has_distribution}, OtherBots={calls_other_bots}")

    conn.commit()
    conn.close()
    print(f"\n✅ {len(json_files)} bots cargados en PostgreSQL")


# ============================================================
# MAIN
# ============================================================
def main():
    parser = argparse.ArgumentParser(description="Extractor de datos Kommo CRM")
    parser.add_argument("--validate", action="store_true", help="Validar token y permisos")
    parser.add_argument("--all", action="store_true", help="Extraer todo (pipelines + campos)")
    parser.add_argument("--pipelines", action="store_true", help="Solo extraer pipelines")
    parser.add_argument("--fields", action="store_true", help="Solo extraer campos personalizados")
    parser.add_argument("--db", action="store_true", help="Guardar también en PostgreSQL")
    parser.add_argument("--load-bots", type=str, help="Directorio con JSON de bots para cargar en DB")
    args = parser.parse_args()

    if args.validate:
        validate_token()
        return

    if args.load_bots:
        load_bots_from_directory(args.load_bots)
        return

    if not SUBDOMAIN or not ACCESS_TOKEN:
        print("ERROR: Configura KOMMO_SUBDOMAIN y KOMMO_ACCESS_TOKEN en credentials/.env")
        print("       Ver credentials/README.md para instrucciones")
        return

    print(f"🔗 Conectando a {SUBDOMAIN}.kommo.com ...")
    print(f"📅 Fecha de extracción: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    if args.all or args.pipelines:
        extract_pipelines(save_to_db=args.db)

    if args.all or args.fields:
        for entity in ["leads", "contacts", "companies"]:
            try:
                extract_custom_fields(entity, save_to_db=args.db)
            except requests.exceptions.HTTPError as e:
                print(f"  ⚠️  Error en {entity}: {e}")

    print("\n✅ Extracción completada.")
    print(f"📁 Datos guardados en: {DATA_DIR.resolve()}")
    if args.db:
        print(f"🗄️  Datos guardados en PostgreSQL: {PG_CONFIG['database']}")


if __name__ == "__main__":
    main()
