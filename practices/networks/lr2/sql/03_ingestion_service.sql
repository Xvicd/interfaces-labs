-- =============================================================================
-- БАЗА ДАННЫХ: resilib_ingestion_db
-- МИКРОСЕРВИС: Document Ingestion & Extraction Service
-- НАЗНАЧЕНИЕ: Загрузка файлов, антивирусная проверка, OCR-конвейер, парсинг
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Метаданные загруженных бинарных файлов (хранятся в MinIO / S3)
CREATE TABLE IF NOT EXISTS document_files (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    publication_id UUID NOT NULL, -- weak ref to Catalog
    uploader_user_id UUID NOT NULL, -- weak ref to IAM
    s3_bucket VARCHAR(100) NOT NULL DEFAULT 'resilib-raw-pdfs',
    s3_key VARCHAR(500) NOT NULL UNIQUE,
    original_filename VARCHAR(255) NOT NULL,
    file_size_bytes BIGINT NOT NULL,
    mime_type VARCHAR(100) NOT NULL DEFAULT 'application/pdf',
    sha256_checksum VARCHAR(64) NOT NULL,
    antivirus_status VARCHAR(50) NOT NULL DEFAULT 'PENDING' CHECK (antivirus_status IN ('PENDING', 'CLEAN', 'INFECTED', 'ERROR')),
    uploaded_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_doc_files_pub ON document_files(publication_id);
CREATE INDEX idx_doc_files_sha ON document_files(sha256_checksum);

-- Задачи обработки конвейера (Ingestion Pipeline Jobs)
CREATE TABLE IF NOT EXISTS ingestion_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID NOT NULL REFERENCES document_files(id) ON DELETE CASCADE,
    stage VARCHAR(50) NOT NULL CHECK (stage IN ('UPLOADED', 'VIRUS_SCAN', 'PAGE_SPLIT', 'OCR_PARSING', 'STRUCTURE_EXTRACTION', 'EMBEDDING_DISPATCH', 'COMPLETED', 'FAILED')),
    status VARCHAR(50) NOT NULL DEFAULT 'IN_PROGRESS' CHECK (status IN ('PENDING', 'IN_PROGRESS', 'SUCCESS', 'FAILED', 'RETRYING')),
    retry_count INT NOT NULL DEFAULT 0,
    total_pages INT,
    processed_pages INT DEFAULT 0,
    execution_time_ms BIGINT,
    worker_node_id VARCHAR(100),
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    finished_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_ingestion_status ON ingestion_jobs(status, stage);
CREATE INDEX idx_ingestion_file ON ingestion_jobs(file_id);

-- Извлечённые блоки текста (структурированное дерево документа)
CREATE TABLE IF NOT EXISTS extracted_text_blocks (
    id BIGSERIAL PRIMARY KEY,
    job_id UUID NOT NULL REFERENCES ingestion_jobs(id) ON DELETE CASCADE,
    file_id UUID NOT NULL REFERENCES document_files(id) ON DELETE CASCADE,
    page_number INT NOT NULL,
    block_type VARCHAR(50) NOT NULL CHECK (block_type IN ('TITLE', 'ABSTRACT', 'HEADING', 'PARAGRAPH', 'TABLE', 'FORMULA', 'REFERENCE')),
    block_order INT NOT NULL,
    content TEXT NOT NULL,
    confidence_score NUMERIC(5, 4) CHECK (confidence_score >= 0.0 AND confidence_score <= 1.0),
    bounding_box_json JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_blocks_file_page ON extracted_text_blocks(file_id, page_number);
CREATE INDEX idx_blocks_type ON extracted_text_blocks(block_type);

-- Очередь недоставленных/ошибочных сообщений конвейера (Dead Letter Queue)
CREATE TABLE IF NOT EXISTS processing_dlq (
    id BIGSERIAL PRIMARY KEY,
    job_id UUID REFERENCES ingestion_jobs(id) ON DELETE SET NULL,
    failure_reason TEXT NOT NULL,
    stack_trace TEXT,
    payload JSONB NOT NULL,
    is_resolved BOOLEAN NOT NULL DEFAULT FALSE,
    resolved_by_user_id UUID,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
