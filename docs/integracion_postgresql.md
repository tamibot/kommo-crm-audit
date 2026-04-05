# Integración con PostgreSQL

## ¿Por qué PostgreSQL?
Para la auditoría necesitamos almacenar los datos extraídos de Kommo de forma estructurada y poder consultarlos para el análisis. PostgreSQL nos permite:

- Guardar pipelines, etapas, campos personalizados y datos de bots
- Ejecutar consultas SQL para análisis cruzados
- Mantener un histórico de cambios
- Generar reportes basados en datos reales

---

## Instalación Rápida

### macOS
```bash
brew install postgresql@16
brew services start postgresql@16
```

### Ubuntu/Debian
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
```

### Docker (recomendado para aislar)
```bash
docker run -d \
  --name kommo_audit_db \
  -e POSTGRES_DB=kommo_audit \
  -e POSTGRES_USER=auditor \
  -e POSTGRES_PASSWORD=audit_pass_2024 \
  -p 5432:5432 \
  postgres:16
```

---

## Estructura de la Base de Datos

### Crear la base de datos y tablas
```sql
-- Crear base de datos
CREATE DATABASE kommo_audit;

\c kommo_audit;

-- =============================================
-- TABLA: Pipelines
-- =============================================
CREATE TABLE pipelines (
    id BIGINT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    sort INTEGER,
    is_main BOOLEAN DEFAULT FALSE,
    is_archive BOOLEAN DEFAULT FALSE,
    account_id BIGINT,
    extracted_at TIMESTAMP DEFAULT NOW()
);

-- =============================================
-- TABLA: Etapas del Pipeline
-- =============================================
CREATE TABLE pipeline_statuses (
    id BIGINT PRIMARY KEY,
    pipeline_id BIGINT REFERENCES pipelines(id),
    name VARCHAR(255) NOT NULL,
    sort INTEGER,
    color VARCHAR(20),
    type INTEGER,
    is_editable BOOLEAN DEFAULT TRUE,
    extracted_at TIMESTAMP DEFAULT NOW()
);

-- =============================================
-- TABLA: Campos Personalizados
-- =============================================
CREATE TABLE custom_fields (
    id BIGINT PRIMARY KEY,
    entity_type VARCHAR(50) NOT NULL, -- 'leads', 'contacts', 'companies'
    name VARCHAR(255) NOT NULL,
    field_type VARCHAR(50),           -- 'text', 'numeric', 'select', etc.
    sort INTEGER,
    is_required BOOLEAN DEFAULT FALSE,
    is_editable BOOLEAN DEFAULT TRUE,
    group_id VARCHAR(100),
    enums JSONB,                      -- Opciones para select/multiselect
    extracted_at TIMESTAMP DEFAULT NOW()
);

-- =============================================
-- TABLA: Bots (Salesbots)
-- =============================================
CREATE TABLE bots (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    json_raw JSONB NOT NULL,
    steps_count INTEGER,
    has_whatsapp BOOLEAN DEFAULT FALSE,
    has_conditions BOOLEAN DEFAULT FALSE,
    has_distribution BOOLEAN DEFAULT FALSE,
    calls_other_bots BOOLEAN DEFAULT FALSE,
    related_pipeline_ids BIGINT[],
    related_status_ids BIGINT[],
    related_custom_field_ids BIGINT[],
    notes TEXT,
    extracted_at TIMESTAMP DEFAULT NOW()
);

-- =============================================
-- TABLA: Activadores de Bots
-- =============================================
CREATE TABLE bot_triggers (
    id SERIAL PRIMARY KEY,
    bot_id INTEGER REFERENCES bots(id),
    trigger_type VARCHAR(100),        -- 'new_lead', 'status_changed', 'message_received', etc.
    pipeline_id BIGINT,
    status_id BIGINT,
    conditions JSONB,
    screenshot_path VARCHAR(500),
    notes TEXT,
    extracted_at TIMESTAMP DEFAULT NOW()
);

-- =============================================
-- TABLA: Pasos de los Bots (para análisis detallado)
-- =============================================
CREATE TABLE bot_steps (
    id SERIAL PRIMARY KEY,
    bot_id INTEGER REFERENCES bots(id),
    step_number INTEGER NOT NULL,
    handler VARCHAR(100) NOT NULL,    -- 'send_message', 'waits', 'action', etc.
    action_name VARCHAR(100),         -- 'change_status', 'set_custom_fields', etc.
    params JSONB,
    next_step INTEGER,
    block_uuid VARCHAR(100),
    notes TEXT
);

-- =============================================
-- TABLA: Etiquetas
-- =============================================
CREATE TABLE tags (
    id BIGINT PRIMARY KEY,
    entity_type VARCHAR(50),          -- 'leads', 'contacts', 'companies'
    name VARCHAR(255) NOT NULL,
    extracted_at TIMESTAMP DEFAULT NOW()
);

-- =============================================
-- TABLA: Análisis y Observaciones
-- =============================================
CREATE TABLE analysis_notes (
    id SERIAL PRIMARY KEY,
    entity_type VARCHAR(50),          -- 'bot', 'pipeline', 'field', 'trigger'
    entity_id INTEGER,
    category VARCHAR(50),             -- 'error', 'mejora', 'observacion', 'critico'
    title VARCHAR(255),
    description TEXT,
    priority VARCHAR(20),             -- 'alta', 'media', 'baja'
    created_at TIMESTAMP DEFAULT NOW()
);

-- =============================================
-- ÍNDICES
-- =============================================
CREATE INDEX idx_statuses_pipeline ON pipeline_statuses(pipeline_id);
CREATE INDEX idx_custom_fields_entity ON custom_fields(entity_type);
CREATE INDEX idx_bot_steps_bot ON bot_steps(bot_id);
CREATE INDEX idx_bot_triggers_bot ON bot_triggers(bot_id);
CREATE INDEX idx_analysis_category ON analysis_notes(category);
```

---

## Configuración del .env
```env
PG_HOST=localhost
PG_PORT=5432
PG_DATABASE=kommo_audit
PG_USER=auditor
PG_PASSWORD=audit_pass_2024
```

---

## Consultas Útiles para el Análisis

### Ver todos los pipelines con sus etapas
```sql
SELECT p.name AS pipeline, s.name AS etapa, s.sort AS orden, s.color
FROM pipelines p
JOIN pipeline_statuses s ON s.pipeline_id = p.id
ORDER BY p.sort, s.sort;
```

### Campos personalizados usados en bots
```sql
SELECT cf.name, cf.field_type, cf.entity_type, COUNT(bs.id) AS veces_usado
FROM custom_fields cf
LEFT JOIN bot_steps bs ON bs.params::text LIKE '%' || cf.id::text || '%'
GROUP BY cf.id, cf.name, cf.field_type, cf.entity_type
ORDER BY veces_usado DESC;
```

### Bots que mueven leads entre etapas
```sql
SELECT b.name AS bot, s.name AS etapa_destino, p.name AS pipeline
FROM bot_steps bs
JOIN bots b ON b.id = bs.bot_id
JOIN pipeline_statuses s ON s.id = (bs.params->'params'->>'value')::bigint
JOIN pipelines p ON p.id = s.pipeline_id
WHERE bs.action_name = 'change_status';
```

### Errores críticos y mejoras identificadas
```sql
SELECT category, priority, title, description
FROM analysis_notes
ORDER BY
  CASE priority WHEN 'alta' THEN 1 WHEN 'media' THEN 2 WHEN 'baja' THEN 3 END,
  category;
```

### Bots que inician otros bots (cadenas)
```sql
SELECT b1.name AS bot_origen, bs.params->>'bot' AS bot_destino_id
FROM bot_steps bs
JOIN bots b1 ON b1.id = bs.bot_id
WHERE bs.handler = 'start';
```

---

## Notas
- Los datos se extraen una vez al inicio de la auditoría
- Si el cliente actualiza bots durante la auditoría, re-extraer
- El script `kommo_api.py` guarda automáticamente en PostgreSQL al usar la flag `--db`
