-- =============================================
-- Kommo CRM Audit - Schema de PostgreSQL
-- Ejecutar: psql kommo_audit < schema.sql
-- =============================================

CREATE TABLE IF NOT EXISTS pipelines (
    id BIGINT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    sort INTEGER,
    is_main BOOLEAN DEFAULT FALSE,
    is_archive BOOLEAN DEFAULT FALSE,
    account_id BIGINT,
    extracted_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS pipeline_statuses (
    id BIGINT PRIMARY KEY,
    pipeline_id BIGINT REFERENCES pipelines(id),
    name VARCHAR(255) NOT NULL,
    sort INTEGER,
    color VARCHAR(20),
    type INTEGER,
    is_editable BOOLEAN DEFAULT TRUE,
    extracted_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS custom_fields (
    id BIGINT PRIMARY KEY,
    entity_type VARCHAR(50) NOT NULL,
    name VARCHAR(255) NOT NULL,
    field_type VARCHAR(50),
    sort INTEGER,
    is_required BOOLEAN DEFAULT FALSE,
    is_editable BOOLEAN DEFAULT TRUE,
    group_id VARCHAR(100),
    enums JSONB,
    extracted_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS bots (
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

CREATE TABLE IF NOT EXISTS bot_triggers (
    id SERIAL PRIMARY KEY,
    bot_id INTEGER REFERENCES bots(id),
    trigger_type VARCHAR(100),
    pipeline_id BIGINT,
    status_id BIGINT,
    conditions JSONB,
    screenshot_path VARCHAR(500),
    notes TEXT,
    extracted_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS bot_steps (
    id SERIAL PRIMARY KEY,
    bot_id INTEGER REFERENCES bots(id),
    step_number INTEGER NOT NULL,
    handler VARCHAR(100) NOT NULL,
    action_name VARCHAR(100),
    params JSONB,
    next_step INTEGER,
    block_uuid VARCHAR(100),
    notes TEXT
);

CREATE TABLE IF NOT EXISTS tags (
    id BIGINT PRIMARY KEY,
    entity_type VARCHAR(50),
    name VARCHAR(255) NOT NULL,
    extracted_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS analysis_notes (
    id SERIAL PRIMARY KEY,
    entity_type VARCHAR(50),
    entity_id INTEGER,
    category VARCHAR(50),
    title VARCHAR(255),
    description TEXT,
    priority VARCHAR(20),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Índices
CREATE INDEX IF NOT EXISTS idx_statuses_pipeline ON pipeline_statuses(pipeline_id);
CREATE INDEX IF NOT EXISTS idx_custom_fields_entity ON custom_fields(entity_type);
CREATE INDEX IF NOT EXISTS idx_bot_steps_bot ON bot_steps(bot_id);
CREATE INDEX IF NOT EXISTS idx_bot_triggers_bot ON bot_triggers(bot_id);
CREATE INDEX IF NOT EXISTS idx_analysis_category ON analysis_notes(category);
