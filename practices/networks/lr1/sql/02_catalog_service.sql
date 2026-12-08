-- =============================================================================
-- БАЗА ДАННЫХ: resilib_catalog_db
-- МИКРОСЕРВИС: Catalog & Metadata Service
-- НАЗНАЧЕНИЕ: Хранение библиографических описаний, категорий, авторов и коллекций
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Категории и рубрикаторы (ГРНТИ / OECD)
CREATE TABLE IF NOT EXISTS categories (
    id SERIAL PRIMARY KEY,
    code VARCHAR(50) NOT NULL UNIQUE,
    name_ru VARCHAR(255) NOT NULL,
    name_en VARCHAR(255),
    parent_id INT REFERENCES categories(id) ON DELETE SET NULL,
    level INT NOT NULL DEFAULT 1
);

CREATE INDEX idx_categories_code ON categories(code);
CREATE INDEX idx_categories_parent ON categories(parent_id);

-- Авторы научных работ
CREATE TABLE IF NOT EXISTS authors (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID, -- опциональная привязка к IAM user_id (без внешнего ключа в БД, weak reference)
    full_name VARCHAR(255) NOT NULL,
    orcid VARCHAR(19) UNIQUE,
    scopus_id VARCHAR(50),
    affiliation VARCHAR(255),
    h_index INT DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_authors_name ON authors(full_name);
CREATE INDEX idx_authors_orcid ON authors(orcid);

-- Научные публикации
CREATE TABLE IF NOT EXISTS publications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(500) NOT NULL,
    abstract TEXT NOT NULL,
    doi VARCHAR(100) UNIQUE,
    isbn VARCHAR(50),
    publication_year INT NOT NULL CHECK (publication_year >= 1800 AND publication_year <= 2100),
    venue_type VARCHAR(50) NOT NULL CHECK (venue_type IN ('JOURNAL', 'CONFERENCE', 'BOOK', 'PREPRINT')),
    venue_name VARCHAR(300) NOT NULL,
    pages VARCHAR(50),
    language VARCHAR(10) NOT NULL DEFAULT 'ru',
    status VARCHAR(50) NOT NULL DEFAULT 'PUBLISHED' CHECK (status IN ('DRAFT', 'UNDER_REVIEW', 'PUBLISHED', 'ARCHIVED')),
    views_count BIGINT NOT NULL DEFAULT 0,
    downloads_count BIGINT NOT NULL DEFAULT 0,
    citations_count INT NOT NULL DEFAULT 0,
    category_id INT REFERENCES categories(id) ON DELETE SET NULL,
    created_by_user_id UUID NOT NULL, -- weak ref to IAM
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_pub_title ON publications USING gin(to_tsvector('russian', title));
CREATE INDEX idx_pub_year ON publications(publication_year);
CREATE INDEX idx_pub_status ON publications(status);
CREATE INDEX idx_pub_category ON publications(category_id);
CREATE INDEX idx_pub_created_at ON publications(created_at DESC);

-- Связь публикаций и авторов
CREATE TABLE IF NOT EXISTS publication_authors (
    publication_id UUID NOT NULL REFERENCES publications(id) ON DELETE CASCADE,
    author_id UUID NOT NULL REFERENCES authors(id) ON DELETE RESTRICT,
    author_order INT NOT NULL DEFAULT 1,
    is_corresponding BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (publication_id, author_id)
);

-- Пользовательские коллекции и закладки
CREATE TABLE IF NOT EXISTS user_collections (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL, -- weak ref to IAM
    name VARCHAR(255) NOT NULL,
    description TEXT,
    is_public BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_collections_user ON user_collections(user_id);

CREATE TABLE IF NOT EXISTS collection_items (
    collection_id UUID NOT NULL REFERENCES user_collections(id) ON DELETE CASCADE,
    publication_id UUID NOT NULL REFERENCES publications(id) ON DELETE CASCADE,
    added_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (collection_id, publication_id)
);
