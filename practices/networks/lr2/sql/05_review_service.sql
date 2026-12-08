-- =============================================================================
-- БАЗА ДАННЫХ: resilib_review_db
-- МИКРОСЕРВИС: Peer Review & Quality Moderation Service
-- НАЗНАЧЕНИЕ: Управление процессом рецензирования, оценки, TQM контроль качества
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Заявки на рецензирование препринтов/статей
CREATE TABLE IF NOT EXISTS review_requests (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    publication_id UUID NOT NULL, -- weak ref to Catalog
    author_id UUID NOT NULL,      -- weak ref to IAM
    editor_id UUID,              -- weak ref to IAM
    stage VARCHAR(50) NOT NULL DEFAULT 'SUBMITTED' 
        CHECK (stage IN ('SUBMITTED', 'ASSIGNED', 'IN_REVIEW', 'REVISION_REQUESTED', 'APPROVED', 'REJECTED')),
    blind_type VARCHAR(50) NOT NULL DEFAULT 'DOUBLE_BLIND' 
        CHECK (blind_type IN ('SINGLE_BLIND', 'DOUBLE_BLIND', 'OPEN')),
    submission_notes TEXT,
    deadline_date DATE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_review_requests_pub ON review_requests(publication_id);
CREATE INDEX idx_review_requests_stage ON review_requests(stage);

-- Назначения рецензентов (Assignments)
CREATE TABLE IF NOT EXISTS review_assignments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    request_id UUID NOT NULL REFERENCES review_requests(id) ON DELETE CASCADE,
    reviewer_user_id UUID NOT NULL, -- weak ref to IAM (ROLE_REVIEWER)
    status VARCHAR(50) NOT NULL DEFAULT 'INVITED' 
        CHECK (status IN ('INVITED', 'ACCEPTED', 'DECLINED', 'COMPLETED', 'EXPIRED')),
    invitation_sent_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    accepted_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_assignments_req ON review_assignments(request_id);
CREATE INDEX idx_assignments_reviewer ON review_assignments(reviewer_user_id);

-- Экспертные отчёты рецензентов (Review Reports)
CREATE TABLE IF NOT EXISTS review_reports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    assignment_id UUID NOT NULL UNIQUE REFERENCES review_assignments(id) ON DELETE CASCADE,
    novelty_score INT NOT NULL CHECK (novelty_score BETWEEN 1 AND 5),
    methodology_score INT NOT NULL CHECK (methodology_score BETWEEN 1 AND 5),
    clarity_score INT NOT NULL CHECK (clarity_score BETWEEN 1 AND 5),
    relevance_score INT NOT NULL CHECK (relevance_score BETWEEN 1 AND 5),
    verdict VARCHAR(50) NOT NULL CHECK (verdict IN ('ACCEPT', 'MINOR_REVISIONS', 'MAJOR_REVISIONS', 'REJECT')),
    comments_for_author TEXT NOT NULL,
    confidential_comments_for_editor TEXT,
    submitted_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Проверки технического качества (TQM - Total Quality Management)
CREATE TABLE IF NOT EXISTS tqm_quality_checks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    publication_id UUID NOT NULL, -- weak ref to Catalog
    file_id UUID NOT NULL,        -- weak ref to Ingestion
    ocr_confidence_avg NUMERIC(5, 4) NOT NULL,
    structure_completeness_score NUMERIC(5, 4) NOT NULL,
    plagiarism_similarity_percent NUMERIC(5, 2) NOT NULL DEFAULT 0.00,
    metadata_compliance_status VARCHAR(50) NOT NULL CHECK (metadata_compliance_status IN ('PASSED', 'WARNING', 'FAILED')),
    quality_summary TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_tqm_pub ON tqm_quality_checks(publication_id);
