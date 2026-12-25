import base64
import os
import random
from typing import Dict, List

import pandas as pd
import plotly.express as px
import streamlit as st

from modules.curriculum_data import MODULES
from modules.gamified_labs import render_module_lab
from utils.db import DatabaseManager, compute_rank
from utils.llm_engine import LLM_PROVIDERS, query_llm

# ==============================================================================
# PAGE CONFIG & ASSET HELPERS
# ==============================================================================
st.set_page_config(
    page_title="SAKEC | EP26205 Cloud Architecture & Electronic Systems (FY PG)",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

LOGO_PATH = os.path.join(os.path.dirname(__file__), "assets", "sakec_logo.png")


def get_logo_base64() -> str:
    if os.path.exists(LOGO_PATH):
        with open(LOGO_PATH, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    return ""


# ==============================================================================
# CUSTOM PROFESSIONAL ACADEMIC CSS
# ==============================================================================
st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    /* Theme-adaptive surface (works cleanly in both Light & Dark themes) */
    .stApp {
        background-color: var(--background-color);
        color: var(--text-color);
    }
    /* Institutional Top Header */
    .sakec-header {
        background: linear-gradient(135deg, #0F2747 0%, #1B365D 60%, #1E4E79 100%);
        padding: 1.15rem 1.6rem;
        border-radius: 14px;
        color: #FFFFFF;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 8px 24px rgba(15, 39, 71, 0.16);
        margin-bottom: 1.25rem;
    }
    .sakec-header-left {
        display: flex;
        align-items: center;
        gap: 1.1rem;
    }
    .sakec-logo-box {
        background: #FFFFFF;
        padding: 6px 8px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 3px 10px rgba(0,0,0,0.18);
    }
    .sakec-logo-box img {
        height: 58px;
        width: auto;
        object-fit: contain;
    }
    .sakec-title {
        font-size: 1.28rem;
        font-weight: 800;
        letter-spacing: 0.2px;
        margin: 0;
        color: #FFFFFF;
    }
    .sakec-subtitle {
        font-size: 0.90rem;
        color: #CBD5E1;
        margin: 2px 0 0 0;
        font-weight: 500;
    }
    .sakec-dev-pill {
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.26);
        padding: 0.45rem 0.95rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
        color: #F8FAFC;
        text-align: right;
        white-space: nowrap;
    }
    /* Login Hero Card */
    .login-hero {
        background: linear-gradient(150deg, #0D2240 0%, #1B365D 55%, #0F766E 100%);
        border-radius: 18px;
        padding: 2.2rem 2.0rem;
        color: #FFFFFF;
        box-shadow: 0 14px 36px rgba(15, 39, 71, 0.22);
        height: 100%;
    }
    .login-badge {
        display: inline-block;
        background: rgba(255,255,255,0.16);
        border: 1px solid rgba(255,255,255,0.28);
        padding: 0.3rem 0.85rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.4px;
        margin-bottom: 1rem;
    }
    .feature-chip {
        background: rgba(255,255,255,0.11);
        border: 1px solid rgba(255,255,255,0.18);
        border-radius: 10px;
        padding: 0.65rem 0.85rem;
        margin-top: 0.65rem;
        font-size: 0.86rem;
        color: #E2E8F0;
    }
    .auth-card {
        background: var(--secondary-background-color);
        color: var(--text-color);
        border-radius: 18px;
        padding: 1.8rem 1.8rem 1.4rem 1.8rem;
        border: 1px solid rgba(148, 163, 184, 0.30);
        box-shadow: 0 10px 30px rgba(15, 23, 42, 0.10);
    }
    /* Module & Info Cards */
    .pg-card {
        background: var(--secondary-background-color);
        color: var(--text-color);
        border: 1px solid rgba(148, 163, 184, 0.30);
        border-radius: 14px;
        padding: 1.25rem 1.4rem;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
        margin-bottom: 1rem;
    }
    .pg-card h4 {
        color: var(--text-color) !important;
    }
    .pg-card p, .pg-card div {
        color: var(--text-color);
    }
    .pg-card-muted {
        opacity: 0.85;
    }
    .badge-pill {
        display: inline-block;
        background: #E0F2FE;
        color: #0369A1;
        border: 1px solid #BAE6FD;
        padding: 0.28rem 0.75rem;
        border-radius: 999px;
        font-size: 0.80rem;
        font-weight: 700;
        margin-right: 0.4rem;
        margin-bottom: 0.4rem;
    }
    .rank-pill {
        display: inline-block;
        padding: 0.32rem 0.85rem;
        border-radius: 999px;
        color: #FFFFFF;
        font-size: 0.82rem;
        font-weight: 700;
    }
    .footer-bar {
        text-align: center;
        color: var(--text-color); opacity: 0.72;
        font-size: 0.82rem;
        margin-top: 2rem;
        padding-top: 0.9rem;
        border-top: 1px solid rgba(148, 163, 184, 0.30);
    }
</style>
""",
    unsafe_allow_html=True,
)


# ==============================================================================
# INITIALIZE DATABASE & SESSION STATE
# ==============================================================================
@st.cache_resource
def init_db() -> DatabaseManager:
    return DatabaseManager()


db = init_db()

if "user" not in st.session_state:
    st.session_state.user = None
if "active_page" not in st.session_state:
    st.session_state.active_page = "Dashboard"
if "last_lab_context" not in st.session_state:
    st.session_state.last_lab_context = ""
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


def render_institutional_header():
    logo_b64 = get_logo_base64()
    logo_html = f'<div class="sakec-logo-box"><img src="data:image/png;base64,{logo_b64}" alt="SAKEC Logo"/></div>' if logo_b64 else ""
    st.markdown(
        f"""
        <div class="sakec-header">
            <div class="sakec-header-left">
                {logo_html}
                <div>
                    <p class="sakec-title">Shah &amp; Anchor Kutchhi Engineering College (Autonomous)</p>
                    <p class="sakec-subtitle">EP26205: Cloud Architecture &amp; Electronic Systems &nbsp;|&nbsp; Interactive PG Learning &amp; Simulation Platform — First Year (FY) PG Students</p>
                </div>
            </div>
            <div class="sakec-dev-pill">
                Developed by<br/><strong>Dr. Rohan Borgalli</strong>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==============================================================================
# VISUALLY APPEALING LOGIN & REGISTRATION PAGE (NO CREDENTIALS DISPLAYED)
# ==============================================================================
def render_login_page():
    logo_b64 = get_logo_base64()
    logo_img_tag = f'<img src="data:image/png;base64,{logo_b64}" style="height:78px;background:#fff;padding:8px 10px;border-radius:12px;margin-bottom:1rem;box-shadow:0 4px 14px rgba(0,0,0,0.22);"/>' if logo_b64 else ""

    col_left, col_right = st.columns([1.15, 1.0], gap="large")

    with col_left:
        st.markdown(
            f"""
            <div class="login-hero">
                {logo_img_tag}
                <div class="login-badge">M. TECH. ELECTRONICS ENGINEERING &nbsp;•&nbsp; FIRST YEAR (FY) PG STUDENTS</div>
                <h2 style="margin:0 0 0.45rem 0; font-size:1.72rem; font-weight:800; line-height:1.25; color:#FFFFFF;">
                    Shah &amp; Anchor Kutchhi Engineering College
                </h2>
                <p style="font-size:1.06rem; color:#BAE6FD; font-weight:600; margin-bottom:1.1rem;">
                    EP26205: Cloud Architecture &amp; Electronic Systems — Gamified PG Virtual Lab
                </p>
                <p style="font-size:0.92rem; color:#E2E8F0; line-height:1.6;">
                    Master postgraduate cloud-electronic system design through structured PG theory, real-world engineering scenarios,
                    interactive telemetry &amp; security missions, and multi-LLM AI research mentorship.
                </p>
                <div class="feature-chip"><strong>Gamified PG Missions:</strong> Cloud Elasticity, Edge-Cloud Offloading, Zero-Trust Chaos Defense &amp; Digital Twin / Federated AI</div>
                <div class="feature-chip"><strong>Multi-LLM Research Mentor:</strong> Groq, Google Gemini, OpenAI &amp; SAKEC PARAM Shavak Local LLM</div>
                <div class="feature-chip"><strong>Cloud Persistence:</strong> Real-time XP, Ranks, Badges &amp; Research Reflections via Supabase</div>
                <p style="margin-top:1.5rem; font-size:0.84rem; color:#CBD5E1; border-top:1px solid rgba(255,255,255,0.18); padding-top:0.85rem;">
                    Developed by <strong>Dr. Rohan Borgalli</strong> &nbsp;|&nbsp; Department of Electronics &amp; Telecommunication Engineering
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_right:
        st.markdown('<div class="auth-card">', unsafe_allow_html=True)
        st.markdown("### Portal Sign In")
        st.caption("Select your institutional portal or register as a First Year (FY) PG Student.")

        tab_student, tab_faculty, tab_admin, tab_reg = st.tabs(["FY PG Student", "Faculty", "Admin", "Register"])

        with tab_student:
            with st.form("student_login_form", clear_on_submit=False):
                s_user = st.text_input("Username", placeholder="Enter your username")
                s_pass = st.text_input("Password", type="password", placeholder="Enter your password")
                s_btn = st.form_submit_button("Sign In as FY PG Student", type="primary", use_container_width=True)
                if s_btn:
                    ok, user, msg = db.authenticate(s_user, s_pass, expected_role="student")
                    if ok:
                        st.session_state.user = user
                        st.rerun()
                    else:
                        st.error(msg)

        with tab_faculty:
            with st.form("faculty_login_form", clear_on_submit=False):
                f_user = st.text_input("Faculty Username", placeholder="Enter faculty username")
                f_pass = st.text_input("Faculty Password", type="password", placeholder="Enter password")
                f_btn = st.form_submit_button("Sign In as Faculty", type="primary", use_container_width=True)
                if f_btn:
                    ok, user, msg = db.authenticate(f_user, f_pass, expected_role="faculty")
                    if ok:
                        st.session_state.user = user
                        st.rerun()
                    else:
                        st.error(msg)

        with tab_admin:
            with st.form("admin_login_form", clear_on_submit=False):
                a_user = st.text_input("Administrator Username", placeholder="Enter admin username")
                a_pass = st.text_input("Administrator Password", type="password", placeholder="Enter password")
                a_btn = st.form_submit_button("Sign In as Admin", type="primary", use_container_width=True)
                if a_btn:
                    ok, user, msg = db.authenticate(a_user, a_pass, expected_role="admin")
                    if ok:
                        st.session_state.user = user
                        st.rerun()
                    else:
                        st.error(msg)

        with tab_reg:
            with st.form("register_student_form", clear_on_submit=True):
                r_name = st.text_input("Full Name", placeholder="e.g., Aarav Sharma")
                r_prn = st.text_input("PRN / Roll Number", placeholder="e.g., PG2026EXTC01")
                r_email = st.text_input("Institutional Email", placeholder="name@sakec.ac.in")
                r_user = st.text_input("Choose Username", placeholder="lowercase username")
                r_pass = st.text_input("Create Password", type="password", placeholder="Minimum 4 characters")
                r_btn = st.form_submit_button("Create FY PG Student Account", type="primary", use_container_width=True)
                if r_btn:
                    ok, msg = db.create_user(r_user, r_name, r_email, "student", r_prn, r_pass)
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)

        st.markdown("</div>", unsafe_allow_html=True)
        st.caption(f"Database Status: **{db.mode}**")


# ==============================================================================
# SIDEBAR NAVIGATION & MULTI-LLM CONFIGURATION
# ==============================================================================
def render_sidebar(user: Dict):
    with st.sidebar:
        if os.path.exists(LOGO_PATH):
            st.image(LOGO_PATH, width=90)
        st.markdown(f"### {user['full_name']}")
        role_label = "FY PG Student" if user["role"] == "student" else user["role"].title()
        st.caption(f"{role_label} • @{user['username']}")

        fresh_user = db.get_user(user["username"]) or user
        xp = int(fresh_user.get("xp", 0))
        rank_title, rank_color, next_xp = compute_rank(xp)
        st.markdown(f'<span class="rank-pill" style="background:{rank_color};">{rank_title}</span>', unsafe_allow_html=True)
        st.progress(min(1.0, xp / max(1, next_xp)), text=f"{xp} XP  (Next Rank: {next_xp} XP)")

        st.divider()
        nav_options = [
            "Dashboard",
            "Module 1: Cloud-Native Foundations",
            "Module 2: Edge-Cloud Architectures",
            "Module 3: Virtualization, Security & Scale",
            "Module 4: Digital Twins & Federated AI",
            "AI Research Mentor",
            "Leaderboard & Achievements",
        ]
        if user["role"] in ["faculty", "admin"]:
            nav_options.append("Faculty & Admin Analytics")
        if user["role"] == "admin":
            nav_options.append("Manage User Accounts")

        selected = st.radio("Navigation", nav_options, index=nav_options.index(st.session_state.active_page) if st.session_state.active_page in nav_options else 0)
        st.session_state.active_page = selected

        st.divider()
        with st.expander("LLM Engine Configuration", expanded=False):
            provider = st.selectbox("Provider", list(LLM_PROVIDERS.keys()), key="llm_provider")
            models = LLM_PROVIDERS[provider]["models"]
            selected_model = st.selectbox("Model", models + ["Custom Model ID..."], key="llm_model_select")
            if selected_model == "Custom Model ID...":
                model_id = st.text_input("Enter Custom Model ID", value=models[0], key="llm_custom_model")
            else:
                model_id = selected_model

            if provider.startswith("SAKEC PARAM Shavak"):
                st.text_input("PARAM Shavak Server URL", value="http://localhost:11434", help="Supports Ollama (http://ip:11434) or OpenAI-compatible vLLM/Ollama (http://ip:11434/v1)", key="param_url_input")
                st.text_input("Optional Bearer Token", type="password", key="llm_api_key_input")
            else:
                st.text_input("Optional Session API Key", type="password", help="Leave blank to use deployment secrets/environment variables.", key="llm_api_key_input")

            st.session_state["resolved_model_id"] = model_id

        st.caption(f"Storage: **{db.mode}**")
        if st.button("Sign Out", use_container_width=True):
            st.session_state.user = None
            st.session_state.active_page = "Dashboard"
            st.rerun()


# ==============================================================================
# DASHBOARD VIEW
# ==============================================================================
def render_dashboard(user: Dict):
    fresh_user = db.get_user(user["username"]) or user
    prog = db.get_user_progress(user["username"])
    xp = int(fresh_user.get("xp", 0))
    badges = fresh_user.get("badges_list", [])
    rank_title, _, _ = compute_rank(xp)

    theory_done = sum(1 for m in ["M1", "M2", "M3", "M4"] if prog.get(m, {}).get("theory_completed"))
    labs_done = sum(1 for m in ["M1", "M2", "M3", "M4"] if prog.get(m, {}).get("lab_completed"))
    quizzes_mastered = sum(1 for m in ["M1", "M2", "M3", "M4"] if prog.get(m, {}).get("quiz_best_correct", 0) >= 4)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Mastery XP", f"{xp} XP", delta=rank_title)
    c2.metric("PG Theory Completed", f"{theory_done} / 4 Modules")
    c3.metric("Gamified Missions Cleared", f"{labs_done} / 4 Missions")
    c4.metric("Earned Badges", f"{len(badges)} / 4 Badges", delta=f"{quizzes_mastered}/4 Quizzes Mastered")

    st.markdown("### Your Earned Architecture Badges")
    if badges:
        badge_html = "".join([f'<span class="badge-pill">🏅 {b}</span>' for b in badges])
        st.markdown(badge_html, unsafe_allow_html=True)
    else:
        st.info("Complete any module's Gamified Hands-On Mission to unlock your first PG Architecture Badge!")

    st.markdown("### EP26205 Postgraduate Learning Pathway (FY PG Students)")
    cols = st.columns(2)
    for idx, mod_id in enumerate(["M1", "M2", "M3", "M4"]):
        m = MODULES[mod_id]
        mp = prog.get(mod_id, {})
        pct = int(
            (25 if mp.get("theory_completed") else 0)
            + (20 if mp.get("scenario_completed") else 0)
            + (35 if mp.get("lab_completed") else 0)
            + (min(5, mp.get("quiz_best_correct", 0)) * 4)
        )
        with cols[idx % 2]:
            st.markdown(
                f"""
                <div class="pg-card">
                    <div style="font-size:0.78rem; font-weight:700; color:#14B8A6; text-transform:uppercase;">{m['co_focus']}</div>
                    <h4 style="margin:0.25rem 0 0.45rem 0; color:var(--text-color);">{m['title']}</h4>
                    <p style="font-size:0.87rem; color:var(--text-color); opacity:0.85; margin-bottom:0.7rem;">{m['overview']}</p>
                    <div style="font-size:0.82rem; color:var(--text-color);">
                        Theory: {'✅' if mp.get('theory_completed') else '⬜'} &nbsp;|&nbsp;
                        Scenario: {'✅' if mp.get('scenario_completed') else '⬜'} &nbsp;|&nbsp;
                        Mission: {'✅' if mp.get('lab_completed') else '⬜'} &nbsp;|&nbsp;
                        Best Quiz: <strong>{mp.get('quiz_best_correct', 0)}/5</strong>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.progress(pct / 100.0, text=f"Module Mastery: {pct}%")


# ==============================================================================
# MODULE LEARNING VIEW (THEORY + SCENARIOS + GAMIFIED LAB + QUIZ + REFLECTION)
# ==============================================================================
def render_module_page(module_id: str, user: Dict):
    mod = MODULES[module_id]
    prog = db.get_user_progress(user["username"]).get(module_id, {})

    st.markdown(f"## {mod['title']}")
    st.caption(f"**{mod['co_focus']}** &nbsp;|&nbsp; Target Audience: First Year (FY) PG Students &nbsp;|&nbsp; Mission Badge: **{mod['badge_name']}**")

    t_theory, t_scenarios, t_lab, t_quiz, t_reflect = st.tabs([
        "1. Postgraduate Theory",
        "2. Real-World Cases & Scenario",
        "3. Gamified Hands-On Mission",
        "4. Scenario Mastery Quiz",
        "5. Research Reflection",
    ])

    # --- TAB 1: THEORY ---
    with t_theory:
        st.markdown(f"> {mod['overview']}")
        for sec in mod["theory_sections"]:
            with st.expander(sec["heading"], expanded=True):
                st.markdown(sec["content"])

        if prog.get("theory_completed"):
            st.success("Module theory marked as completed (+50 XP earned).")
        else:
            if st.button(f"Mark {mod['short_title']} Theory as Studied (+50 XP)", type="primary", key=f"th_done_{module_id}"):
                db.update_module_progress(user["username"], module_id, theory_completed=True)
                st.success("Theory mastery recorded! +50 XP added to your profile.")
                st.rerun()

    # --- TAB 2: REAL-WORLD EXAMPLES & DECISION SCENARIO ---
    with t_scenarios:
        st.markdown("### Real-World Industrial & Research Case Studies")
        for ex in mod["real_world_examples"]:
            st.markdown(
                f"""
                <div class="pg-card">
                    <h4 style="margin-top:0; color:var(--text-color);">🏭 {ex['title']}</h4>
                    <p><strong>Engineering Challenge:</strong> {ex['problem']}</p>
                    <p><strong>Cloud-Electronic Architecture:</strong> {ex['architecture']}</p>
                    <p style="margin-bottom:0; color:#14B8A6;"><strong>PG Takeaway:</strong> {ex['lesson']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.divider()
        sc = mod["scenario_challenge"]
        st.markdown(f"### Interactive PG Decision Scenario: {sc['title']}")
        st.info(sc["prompt"])
        sc_choice = st.radio(
            "Select the most defensible postgraduate engineering architecture:",
            sc["options"],
            index=None,
            key=f"sc_radio_{module_id}",
        )
        if st.button("Evaluate Architectural Decision", type="primary", key=f"sc_btn_{module_id}"):
            if sc_choice is None:
                st.warning("Please choose an architectural option before evaluating.")
            elif sc["options"].index(sc_choice) == sc["correct_index"]:
                db.update_module_progress(user["username"], module_id, scenario_completed=True)
                st.success(f"Spot on! (+60 XP) — {sc['explanation']}")
            else:
                st.error(f"Re-evaluate the engineering trade-offs. {sc['explanation']}")

    # --- TAB 3: GAMIFIED HANDS-ON MISSION ---
    with t_lab:
        lab_ctx = render_module_lab(module_id, user["username"], db)
        st.session_state.last_lab_context = lab_ctx

        st.divider()
        with st.expander("Ask the AI Research Mentor to Critique Your Current Simulation", expanded=False):
            st.caption("Uses your active LLM provider from the sidebar (Groq, Gemini, OpenAI, or SAKEC PARAM Shavak).")
            if st.button("Generate PG Architectural Critique", key=f"ai_crit_{module_id}"):
                provider = st.session_state.get("llm_provider", list(LLM_PROVIDERS.keys())[0])
                model_id = st.session_state.get("resolved_model_id", LLM_PROVIDERS[provider]["models"][0])
                api_key = st.session_state.get("llm_api_key_input", "")
                ps_url = st.session_state.get("param_url_input", "")
                with st.spinner(f"Analyzing your architecture with {provider} ({model_id})..."):
                    ok, reply = query_llm(
                        provider=provider,
                        model_id=model_id,
                        user_prompt="Critique my simulation configuration at an M. Tech. research level. Identify bottlenecks, security/latency trade-offs, and one publishable improvement.",
                        context_summary=lab_ctx,
                        api_key_override=api_key,
                        param_shavak_url_override=ps_url,
                    )
                if ok:
                    st.markdown(reply)
                else:
                    st.error(reply)

    # --- TAB 4: SCENARIO MASTERY QUIZ (5 SHUFFLED QUESTIONS, UNPRESELECTED) ---
    with t_quiz:
        st.markdown("### Postgraduate Mastery Check (5 Conceptual & Scenario Questions)")
        st.caption("Select your answers carefully — no options are pre-selected. Each mastered question awards +25 XP.")

        quiz_key = f"shuffled_quiz_{module_id}"
        if quiz_key not in st.session_state:
            qs = list(mod["quiz"])
            random.Random(f"{user['username']}_{module_id}").shuffle(qs)
            st.session_state[quiz_key] = qs

        questions = st.session_state[quiz_key]
        user_answers = []
        for idx, q_item in enumerate(questions):
            st.markdown(f"**Q{idx+1}. {q_item['q']}**")
            choice = st.radio(
                label=f"Select answer for Q{idx+1}",
                options=q_item["options"],
                index=None,
                label_visibility="collapsed",
                key=f"q_{module_id}_{idx}",
            )
            user_answers.append(choice)
            st.write("")

        if st.button("Verify Mastery Answers", type="primary", key=f"quiz_submit_{module_id}"):
            if any(a is None for a in user_answers):
                st.warning("Please answer all 5 questions before verifying.")
            else:
                correct = 0
                for idx, q_item in enumerate(questions):
                    is_ok = q_item["options"].index(user_answers[idx]) == q_item["ans"]
                    if is_ok:
                        correct += 1
                        st.success(f"Q{idx+1}: Correct — {q_item['exp']}")
                    else:
                        st.error(f"Q{idx+1}: Incorrect — {q_item['exp']}")
                db.update_module_progress(user["username"], module_id, quiz_correct=correct)
                st.info(f"Mastery Result: **{correct} / 5** concepts mastered (Best record saved to database).")

    # --- TAB 5: RESEARCH REFLECTION ---
    with t_reflect:
        st.markdown("### Postgraduate Research Reflection & Architecture Log")
        st.caption("Document a real-world electronic system problem where you would apply this module's concepts.")
        note = st.text_area(
            "Your Engineering Reflection",
            value=prog.get("reflection_note", ""),
            height=160,
            placeholder="Describe your target electronic subsystem, expected telemetry rate, latency/security constraints, and cloud architecture...",
            key=f"ref_txt_{module_id}",
        )
        if st.button("Save Research Reflection", type="primary", key=f"ref_save_{module_id}"):
            db.update_module_progress(user["username"], module_id, reflection_note=note)
            st.success("Research reflection saved to your profile.")


# ==============================================================================
# MULTI-LLM AI RESEARCH MENTOR PAGE
# ==============================================================================
def render_ai_mentor():
    st.markdown("## Multi-LLM PG Research Mentor")
    provider = st.session_state.get("llm_provider", list(LLM_PROVIDERS.keys())[0])
    model_id = st.session_state.get("resolved_model_id", LLM_PROVIDERS[provider]["models"][0])
    st.caption(f"Active Engine: **{provider}** — Model: `{model_id}` (Switch anytime in the sidebar: Groq, Google Gemini, OpenAI, or SAKEC PARAM Shavak)")

    quick_prompts = [
        "Compare MQTT QoS 1, CoAP, and gRPC for a 500-node smart-grid substation.",
        "How do I design a Zero-Trust mTLS + K3s pipeline for constrained ARM edge gateways?",
        "Explain how Multi-Krum protects Federated Edge AI against poisoned IoT nodes.",
        "Suggest an IEEE-level experimental verification protocol for an EV Battery Digital Twin.",
    ]
    qcols = st.columns(2)
    selected_quick = None
    for i, qp in enumerate(quick_prompts):
        if qcols[i % 2].button(qp, use_container_width=True, key=f"qp_{i}"):
            selected_quick = qp

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_q = st.chat_input("Ask any postgraduate question on Cloud Architecture, Edge AI, Zero-Trust, or Digital Twins...")
    prompt_to_send = selected_quick or user_q

    if prompt_to_send:
        st.session_state.chat_history.append({"role": "user", "content": prompt_to_send})
        with st.chat_message("user"):
            st.markdown(prompt_to_send)

        with st.chat_message("assistant"):
            with st.spinner(f"Consulting {provider} ({model_id})..."):
                ok, reply = query_llm(
                    provider=provider,
                    model_id=model_id,
                    user_prompt=prompt_to_send,
                    context_summary=st.session_state.get("last_lab_context", ""),
                    api_key_override=st.session_state.get("llm_api_key_input", ""),
                    param_shavak_url_override=st.session_state.get("param_url_input", ""),
                )
            if ok:
                st.markdown(reply)
                st.session_state.chat_history.append({"role": "assistant", "content": reply})
            else:
                st.error(reply)


# ==============================================================================
# LEADERBOARD & FACULTY ANALYTICS
# ==============================================================================
def render_leaderboard():
    st.markdown("## FY PG Cohort Leaderboard & Achievements")
    rows = db.get_all_students_summary()
    if not rows:
        st.info("No FY PG students have registered yet. Once students sign up and complete missions, their XP ranks will appear here.")
        return
    df = pd.DataFrame(rows)
    st.dataframe(df[["Full Name", "Rank", "Total XP", "Theory Modules", "Gamified Missions", "Badges"]], use_container_width=True, hide_index=True)


def render_faculty_analytics():
    st.markdown("## Faculty & Admin Progress Analytics Console")
    st.caption("Monitor First Year (FY) PG student engagement, mission completion, and conceptual mastery across EP26205.")
    rows = db.get_all_students_summary()
    if not rows:
        st.info("No student records available yet.")
        return

    df = pd.DataFrame(rows)
    c1, c2, c3 = st.columns(3)
    c1.metric("Registered FY PG Students", len(df))
    c2.metric("Average Cohort XP", f"{df['Total XP'].mean():.0f} XP")
    c3.metric("Top Cohort XP", f"{df['Total XP'].max()} XP")

    fig = px.bar(df.head(15), x="Full Name", y="Total XP", color="Rank", title="FY PG Student Mastery XP Distribution", template="plotly_white")
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(df, use_container_width=True, hide_index=True)
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button("Export Cohort Progress Report (CSV)", data=csv_bytes, file_name="SAKEC_EP26205_FY_PG_Progress.csv", mime="text/csv", type="primary")



def render_admin_user_management():
    st.markdown("## Admin Console — Manage User Accounts")
    st.caption("Create accounts, reset passwords, update roles, or remove users across FY PG Students, Faculty, and Admins.")

    users = db.get_all_users()
    if users:
        df_u = pd.DataFrame(users)
        cols_order = [c for c in ["username", "full_name", "role", "prn_or_id", "email", "xp"] if c in df_u.columns]
        st.dataframe(
            df_u[cols_order].rename(columns={
                "username": "Username", "full_name": "Full Name", "role": "Role",
                "prn_or_id": "PRN / ID", "email": "Email", "xp": "XP"
            }),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No user accounts found.")

    st.divider()
    tab_add, tab_pwd, tab_role, tab_del = st.tabs([
        "Add New User", "Reset Password", "Change Role", "Delete User"
    ])

    all_usernames = [u["username"] for u in users]

    with tab_add:
        with st.form("admin_add_user_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                nu_name = st.text_input("Full Name", placeholder="e.g., Prof. Anita Deshmukh")
                nu_user = st.text_input("Username", placeholder="lowercase username")
                nu_role = st.selectbox("Role", ["student", "faculty", "admin"])
            with c2:
                nu_prn = st.text_input("PRN / Employee ID", placeholder="e.g., SAKEC-FAC-02")
                nu_email = st.text_input("Email", placeholder="user@sakec.ac.in")
                nu_pass = st.text_input("Initial Password", type="password", placeholder="Min 4 characters")
            if st.form_submit_button("Create Account", type="primary"):
                ok, msg = db.create_user(nu_user, nu_name, nu_email, nu_role, nu_prn, nu_pass)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    with tab_pwd:
        if all_usernames:
            with st.form("admin_reset_pw_form", clear_on_submit=True):
                sel_u = st.selectbox("Select User", all_usernames, key="rst_u")
                new_pw = st.text_input("New Password", type="password", placeholder="Min 4 characters")
                if st.form_submit_button("Reset Password", type="primary"):
                    ok, msg = db.reset_user_password(sel_u, new_pw)
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)

    with tab_role:
        editable_users = [u for u in all_usernames if u != "admin"]
        if editable_users:
            with st.form("admin_role_form"):
                sel_ru = st.selectbox("Select User", editable_users, key="role_u")
                new_r = st.selectbox("Assign New Role", ["student", "faculty", "admin"])
                if st.form_submit_button("Update Role", type="primary"):
                    ok, msg = db.update_user_role(sel_ru, new_r)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
        else:
            st.info("No other user accounts available to update.")

    with tab_del:
        deletable_users = [u for u in all_usernames if u != "admin"]
        if deletable_users:
            with st.form("admin_delete_form"):
                sel_du = st.selectbox("Select User to Delete", deletable_users, key="del_u")
                confirm_del = st.checkbox("I confirm permanently deleting this user and all their progress logs.")
                if st.form_submit_button("Delete User Account", type="primary"):
                    if not confirm_del:
                        st.warning("Please check the confirmation box first.")
                    else:
                        ok, msg = db.delete_user(sel_du)
                        if ok:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)
        else:
            st.info("No removable user accounts available.")


# ==============================================================================
# MAIN ROUTER
# ==============================================================================
if st.session_state.user is None:
    render_login_page()
else:
    render_institutional_header()
    render_sidebar(st.session_state.user)

    page = st.session_state.active_page
    if page == "Dashboard":
        render_dashboard(st.session_state.user)
    elif page.startswith("Module 1"):
        render_module_page("M1", st.session_state.user)
    elif page.startswith("Module 2"):
        render_module_page("M2", st.session_state.user)
    elif page.startswith("Module 3"):
        render_module_page("M3", st.session_state.user)
    elif page.startswith("Module 4"):
        render_module_page("M4", st.session_state.user)
    elif page == "AI Research Mentor":
        render_ai_mentor()
    elif page == "Leaderboard & Achievements":
        render_leaderboard()
    elif page == "Faculty & Admin Analytics":
        render_faculty_analytics()
    elif page == "Manage User Accounts" and st.session_state.user["role"] == "admin":
        render_admin_user_management()

    st.markdown(
        '<div class="footer-bar">Shah &amp; Anchor Kutchhi Engineering College (Autonomous), Mumbai &nbsp;|&nbsp; '
        'EP26205: Cloud Architecture &amp; Electronic Systems (FY PG) &nbsp;|&nbsp; Developed by <strong>Dr. Rohan Borgalli</strong></div>',
        unsafe_allow_html=True,
    )
