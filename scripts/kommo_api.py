"""
Script para extraer datos del CRM Kommo vía API.
Uso: python kommo_api.py
Requiere: pip install requests python-dotenv
"""

import os
import json
import requests
from pathlib import Path
from dotenv import load_dotenv

# Cargar credenciales
load_dotenv(Path(__file__).parent.parent / "credentials" / ".env")

SUBDOMAIN = os.getenv("KOMMO_SUBDOMAIN")
ACCESS_TOKEN = os.getenv("KOMMO_ACCESS_TOKEN")
BASE_URL = f"https://{SUBDOMAIN}.kommo.com/api/v4"

HEADERS = {
    "Authorization": f"Bearer {ACCESS_TOKEN}",
    "Content-Type": "application/json",
}

DATA_DIR = Path(__file__).parent.parent / "data"


def get_pipelines():
    """Obtener todos los pipelines y sus etapas."""
    response = requests.get(f"{BASE_URL}/leads/pipelines", headers=HEADERS)
    response.raise_for_status()
    data = response.json()

    output_dir = DATA_DIR / "pipelines"
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_dir / "pipelines.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Pipelines guardados: {len(data.get('_embedded', {}).get('pipelines', []))}")
    return data


def get_custom_fields(entity="leads"):
    """Obtener campos personalizados de una entidad."""
    response = requests.get(f"{BASE_URL}/{entity}/custom_fields", headers=HEADERS)
    response.raise_for_status()
    data = response.json()

    output_dir = DATA_DIR / "custom_fields"
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_dir / f"{entity}_custom_fields.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    fields = data.get("_embedded", {}).get("custom_fields", [])
    print(f"Campos personalizados de {entity}: {len(fields)}")
    return data


def get_leads(limit=250):
    """Obtener leads con sus datos."""
    response = requests.get(
        f"{BASE_URL}/leads",
        headers=HEADERS,
        params={"limit": limit, "with": "contacts"},
    )
    response.raise_for_status()
    return response.json()


def main():
    if not SUBDOMAIN or not ACCESS_TOKEN:
        print("ERROR: Configura KOMMO_SUBDOMAIN y KOMMO_ACCESS_TOKEN en credentials/.env")
        return

    print(f"Conectando a {SUBDOMAIN}.kommo.com ...\n")

    print("=== Extrayendo Pipelines ===")
    get_pipelines()

    print("\n=== Extrayendo Campos Personalizados ===")
    for entity in ["leads", "contacts", "companies"]:
        try:
            get_custom_fields(entity)
        except Exception as e:
            print(f"  Error en {entity}: {e}")

    print("\nExtracción completada. Revisa la carpeta data/")


if __name__ == "__main__":
    main()
