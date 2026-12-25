-- ============================================================================
-- SAKEC EP26205: Cloud Architecture & Electronic Systems (FY PG Platform)
-- Supabase PostgreSQL Schema (RLS Disabled for Smooth App Integration)
-- ============================================================================

CREATE TABLE IF NOT EXISTS ep26205_users (
    id BIGSERIAL PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    email TEXT,
    role TEXT NOT NULL DEFAULT 'student', -- 'student', 'faculty', 'admin'
    prn_or_id TEXT,
    password_hash TEXT NOT NULL,
    xp INTEGER NOT NULL DEFAULT 0,
    badges TEXT DEFAULT '[]',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS ep26205_progress (
    id BIGSERIAL PRIMARY KEY,
    username TEXT NOT NULL REFERENCES ep26205_users(username) ON DELETE CASCADE,
    module_id TEXT NOT NULL,            -- 'M1', 'M2', 'M3', 'M4'
    theory_completed BOOLEAN DEFAULT FALSE,
    scenario_completed BOOLEAN DEFAULT FALSE,
    lab_completed BOOLEAN DEFAULT FALSE,
    quiz_best_correct INTEGER DEFAULT 0,
    quiz_total INTEGER DEFAULT 5,
    xp_earned INTEGER DEFAULT 0,
    reflection_note TEXT DEFAULT '',
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(username, module_id)
);

CREATE TABLE IF NOT EXISTS ep26205_lab_logs (
    id BIGSERIAL PRIMARY KEY,
    username TEXT NOT NULL REFERENCES ep26205_users(username) ON DELETE CASCADE,
    module_id TEXT NOT NULL,
    mission_name TEXT NOT NULL,
    config_json TEXT NOT NULL,
    kpi_summary TEXT NOT NULL,
    mission_passed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Disable RLS so anon/service keys work cleanly without 42501 permission errors
ALTER TABLE ep26205_users DISABLE ROW LEVEL SECURITY;
ALTER TABLE ep26205_progress DISABLE ROW LEVEL SECURITY;
ALTER TABLE ep26205_lab_logs DISABLE ROW LEVEL SECURITY;
