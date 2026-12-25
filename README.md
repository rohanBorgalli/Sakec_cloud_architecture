# SAKEC — EP26205: Cloud Architecture & Electronic Systems (FY PG Platform)

**Institution:** Shah & Anchor Kutchhi Engineering College (Autonomous), Mumbai  
**Target Cohort:** First Year (FY) PG Students — M. Tech. in Electronics Engineering  
**Developed by:** Dr. Rohan Borgalli

---

## Key Features
1. **Visually Appealing Institutional Login Portal** with SAKEC Logo (FY PG Student, Faculty, Admin & Self-Registration — zero credentials exposed on the UI).
2. **All 4 Postgraduate Syllabus Modules (EP26205):**
   - **Module 1:** Foundations of Cloud Architecture for Electronic Systems (*Mission: Protocol & Elasticity Architect*)
   - **Module 2:** Edge-Cloud Communication & Processing Architectures (*Mission: Edge-Cloud Offload Commander*)
   - **Module 3:** Cloud Virtualization, Security & Scalable System Design (*Mission: Zero-Trust Chaos Defender*)
   - **Module 4:** Advanced Research Trends — Digital Twins & Federated Edge AI (*Mission: Digital Twin & Federated AI Lab*)
3. **Gamified Learning Engine:** XP progression, PG Ranks, Architecture Badges, Cohort Leaderboard, Real-World Industrial Case Studies, Interactive Decision Scenarios, 5-Question Unpreselected Shuffled Mastery Quizzes, and Research Reflections.
4. **Multi-LLM Research Mentor:** Supports **Groq**, **Google Gemini**, **OpenAI**, and **SAKEC PARAM Shavak** (local Ollama / vLLM endpoint).
5. **Supabase PostgreSQL Persistence** with automatic local SQLite fallback.

---

## Quick Setup

### 1. Supabase Database Setup
1. Open your Supabase project → **SQL Editor**.
2. Paste and run `supabase_schema.sql`.
3. Copy your **Project URL** (`SUPABASE_URL`) and **anon/service key** (`SUPABASE_KEY`).

### 2. Configure Secrets / Environment Variables
Set these in **Streamlit Community Cloud → App Settings → Secrets** (TOML format) or **Render → Environment Variables**:

```toml
SUPABASE_URL = "https://your-project.supabase.co"
SUPABASE_KEY = "your-supabase-key"

GROQ_API_KEY = "gsk_..."
GEMINI_API_KEY = "AIza..."
OPENAI_API_KEY = "sk-..."
PARAM_SHAVAK_URL = "http://<param-shavak-ip>:11434"

ADMIN_ACCESS_PASSWORD = "your-strong-admin-password"
FACULTY_ACCESS_PASSWORD = "your-strong-faculty-password"
```

Default bootstrap usernames (passwords come from the secrets above):
- **Admin username:** `admin`
- **Faculty username:** `dr.rohan`

### 3. Deploy on Streamlit Community Cloud (Recommended)
1. Push this folder to a GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New App** → select your repo and `app.py`.
3. Paste your secrets in **Advanced Settings → Secrets** and click **Deploy**.

### 4. Deploy on Render (Alternative)
1. Push this folder to GitHub (includes `render.yaml`).
2. In Render Dashboard → **New Blueprint** → select the repo → set environment variables → Deploy.
