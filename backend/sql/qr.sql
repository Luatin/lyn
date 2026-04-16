-- 1. 域名规则表
CREATE TABLE IF NOT EXISTS public.qr_domain_rules (
    id BIGSERIAL PRIMARY KEY,
    category TEXT NOT NULL CHECK (category IN ('official', 'platform', 'shortener')),
    match_type TEXT NOT NULL CHECK (match_type IN ('exact', 'suffix', 'contains')),
    pattern TEXT NOT NULL,
    display_name TEXT NOT NULL,
    risk_weight DOUBLE PRECISION NOT NULL DEFAULT 0,
    enabled BOOLEAN NOT NULL DEFAULT TRUE,
    priority INTEGER NOT NULL DEFAULT 100,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_qr_domain_rules UNIQUE (category, match_type, pattern)
);

CREATE INDEX IF NOT EXISTS idx_qr_domain_rules_enabled_category
    ON public.qr_domain_rules (enabled, category, priority);

CREATE INDEX IF NOT EXISTS idx_qr_domain_rules_pattern
    ON public.qr_domain_rules (pattern);


-- 2. 关键词规则表
CREATE TABLE IF NOT EXISTS public.qr_keyword_rules (
    id BIGSERIAL PRIMARY KEY,
    category TEXT NOT NULL CHECK (category IN ('sensitive_action', 'brand', 'scam_phrase')),
    keyword TEXT NOT NULL,
    risk_weight DOUBLE PRECISION NOT NULL DEFAULT 0.2,
    enabled BOOLEAN NOT NULL DEFAULT TRUE,
    priority INTEGER NOT NULL DEFAULT 100,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_qr_keyword_rules UNIQUE (category, keyword)
);

CREATE INDEX IF NOT EXISTS idx_qr_keyword_rules_enabled_category
    ON public.qr_keyword_rules (enabled, category, priority);

CREATE INDEX IF NOT EXISTS idx_qr_keyword_rules_keyword
    ON public.qr_keyword_rules (keyword);
