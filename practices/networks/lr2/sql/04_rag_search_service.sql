-- =============================================================================
-- БАЗА ДАННЫХ: resilib_rag_db
-- МИКРОСЕРВИС: Semantic Search & RAG AI Service
-- НАЗНАЧЕНИЕ: Векторные представления (эмбеддинги), RAG-синтез, сессии диалогов
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "vector"; -- pgvector extension

-- Векторные фрагменты документов (Text Chunks & Embeddings)
CREATE TABLE IF NOT EXISTS document_chunks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    publication_id UUID NOT NULL, -- weak ref to Catalog
    file_id UUID NOT NULL,        -- weak ref to Ingestion
    chunk_index INT NOT NULL,
    page_number INT NOT NULL,
    section_name VARCHAR(255),
    content TEXT NOT NULL,
    token_count INT NOT NULL,
    embedding VECTOR(1536) NOT NULL, -- Вектор модели text-embedding-3 / e5-large
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_chunks_pub ON document_chunks(publication_id);
-- Индекс HNSW для молниеносного косинусного поиска по 1536-мерным векторам
CREATE INDEX idx_chunks_embedding_hnsw ON document_chunks 
USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64);

-- Сессии общения с интеллектуальным RAG-ассистентом
CREATE TABLE IF NOT EXISTS rag_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL, -- weak ref to IAM
    title VARCHAR(255) NOT NULL DEFAULT 'Новый научный диалог',
    model_name VARCHAR(100) NOT NULL DEFAULT 'gpt-4o-mini',
    context_window_size INT NOT NULL DEFAULT 8192,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_rag_sessions_user ON rag_sessions(user_id, updated_at DESC);

-- Сообщения внутри RAG-диалогов
CREATE TABLE IF NOT EXISTS rag_messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID NOT NULL REFERENCES rag_sessions(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('USER', 'ASSISTANT', 'SYSTEM')),
    content TEXT NOT NULL,
    citations_json JSONB, -- Список цитируемых publication_id и номеров страниц
    similarity_score NUMERIC(5, 4),
    response_time_ms INT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_rag_messages_session ON rag_messages(session_id, created_at ASC);

-- Кэш популярных семантических запросов (для оптимизации latency и API-квот)
CREATE TABLE IF NOT EXISTS semantic_query_cache (
    query_hash VARCHAR(64) PRIMARY KEY,
    query_text TEXT NOT NULL,
    query_embedding VECTOR(1536) NOT NULL,
    cached_results_json JSONB NOT NULL,
    hit_count BIGINT NOT NULL DEFAULT 1,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE INDEX idx_cache_expires ON semantic_query_cache(expires_at);
