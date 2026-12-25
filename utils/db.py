import hashlib
import json
import os
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import streamlit as st

try:
    from supabase import Client, create_client
    SUPABASE_AVAILABLE = True
except Exception:
    SUPABASE_AVAILABLE = False


def _get_secret(key: str, default: str = "") -> str:
    try:
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return os.environ.get(key, default).strip()


def hash_password(password: str) -> str:
    salt = "SAKEC_EP26205_PG_2026"
    return hashlib.sha256(f"{salt}:{password}".encode("utf-8")).hexdigest()


def compute_rank(xp: int) -> Tuple[str, str, int]:
    """Returns (Rank Title, Badge Color, Next Rank XP Threshold)."""
    if xp >= 1200:
        return ("Principal Cloud-Electronics Researcher", "#0F766E", 1500)
    elif xp >= 800:
        return ("Zero-Trust Systems Architect", "#1D4ED8", 1200)
    elif xp >= 450:
        return ("Edge-Cloud Systems Engineer", "#7C3AED", 800)
    elif xp >= 150:
        return ("Cloud-Native Associate", "#B45309", 450)
    return ("FY PG Cloud Initiate", "#475569", 150)


class DatabaseManager:
    """Unified Supabase PostgreSQL manager with seamless local SQLite fallback."""

    def __init__(self):
        self.url = _get_secret("SUPABASE_URL")
        self.key = _get_secret("SUPABASE_KEY")
        self.client: Optional[Any] = None
        self.mode = "SQLite (Local Fallback)"
        self.sqlite_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ep26205_local.db")

        if SUPABASE_AVAILABLE and self.url and self.key and self.url.startswith("http"):
            try:
                self.client = create_client(self.url, self.key)
                # Lightweight connectivity probe
                self.client.table("ep26205_users").select("username").limit(1).execute()
                self.mode = "Supabase PostgreSQL (Live)"
            except Exception:
                self.client = None
                self.mode = "SQLite (Local Fallback)"

        if self.client is None:
            self._init_sqlite()

        self._ensure_bootstrap_accounts()

    def _init_sqlite(self):
        conn = sqlite3.connect(self.sqlite_path)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS ep26205_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                email TEXT,
                role TEXT NOT NULL DEFAULT 'student',
                prn_or_id TEXT,
                password_hash TEXT NOT NULL,
                xp INTEGER NOT NULL DEFAULT 0,
                badges TEXT DEFAULT '[]',
                created_at TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS ep26205_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                module_id TEXT NOT NULL,
                theory_completed INTEGER DEFAULT 0,
                scenario_completed INTEGER DEFAULT 0,
                lab_completed INTEGER DEFAULT 0,
                quiz_best_correct INTEGER DEFAULT 0,
                quiz_total INTEGER DEFAULT 5,
                xp_earned INTEGER DEFAULT 0,
                reflection_note TEXT DEFAULT '',
                updated_at TEXT,
                UNIQUE(username, module_id)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS ep26205_lab_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                module_id TEXT NOT NULL,
                mission_name TEXT NOT NULL,
                config_json TEXT NOT NULL,
                kpi_summary TEXT NOT NULL,
                mission_passed INTEGER DEFAULT 0,
                created_at TEXT
            )
        """)
        conn.commit()
        conn.close()

    def _ensure_bootstrap_accounts(self):
        """Creates admin/faculty accounts silently from environment/secrets if configured."""
        admin_pw = _get_secret("ADMIN_ACCESS_PASSWORD", "SakecAdmin@2026")
        faculty_pw = _get_secret("FACULTY_ACCESS_PASSWORD", "SakecFaculty@2026")
        bootstrap = [
            ("admin", "Platform Administrator", "admin@sakec.ac.in", "admin", "SAKEC-ADM-01", admin_pw),
            ("dr.rohan", "Dr. Rohan Borgalli", "rohan.borgalli@sakec.ac.in", "faculty", "SAKEC-EXTC-01", faculty_pw),
        ]
        for uname, fname, email, role, prn, pw in bootstrap:
            if not self.get_user(uname):
                self.create_user(uname, fname, email, role, prn, pw)

    def get_user(self, username: str) -> Optional[Dict[str, Any]]:
        uname = username.strip().lower()
        if self.client:
            try:
                res = self.client.table("ep26205_users").select("*").eq("username", uname).limit(1).execute()
                if res.data:
                    u = res.data[0]
                    u["badges_list"] = json.loads(u.get("badges") or "[]")
                    return u
                return None
            except Exception:
                return None
        conn = sqlite3.connect(self.sqlite_path)
        conn.row_factory = sqlite3.Row
        row = conn.execute("SELECT * FROM ep26205_users WHERE username = ?", (uname,)).fetchone()
        conn.close()
        if row:
            u = dict(row)
            u["badges_list"] = json.loads(u.get("badges") or "[]")
            return u
        return None

    def create_user(
        self, username: str, full_name: str, email: str, role: str, prn_or_id: str, password: str
    ) -> Tuple[bool, str]:
        uname = username.strip().lower()
        if not uname or not full_name.strip() or len(password) < 4:
            return False, "Please provide a valid username, full name, and password (min 4 characters)."
        if self.get_user(uname):
            return False, "An account with this username already exists."

        now_iso = datetime.now(timezone.utc).isoformat()
        record = {
            "username": uname,
            "full_name": full_name.strip(),
            "email": email.strip(),
            "role": role,
            "prn_or_id": prn_or_id.strip(),
            "password_hash": hash_password(password),
            "xp": 0,
            "badges": "[]",
            "created_at": now_iso,
        }
        if self.client:
            try:
                self.client.table("ep26205_users").insert(record).execute()
                return True, "Account registered successfully. You may now sign in."
            except Exception as e:
                return False, f"Database error: {e}"
        try:
            conn = sqlite3.connect(self.sqlite_path)
            conn.execute(
                """INSERT INTO ep26205_users
                   (username, full_name, email, role, prn_or_id, password_hash, xp, badges, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    record["username"], record["full_name"], record["email"], record["role"],
                    record["prn_or_id"], record["password_hash"], 0, "[]", now_iso
                ),
            )
            conn.commit()
            conn.close()
            return True, "Account registered successfully. You may now sign in."
        except Exception as e:
            return False, f"Registration error: {e}"

    def authenticate(self, username: str, password: str, expected_role: Optional[str] = None) -> Tuple[bool, Optional[Dict[str, Any]], str]:
        user = self.get_user(username)
        if not user:
            return False, None, "Invalid username or password."
        if user["password_hash"] != hash_password(password):
            return False, None, "Invalid username or password."
        if expected_role and user["role"] != expected_role:
            return False, None, f"This account is registered under the '{user['role'].title()}' portal."
        return True, user, "Authenticated successfully."

    def get_user_progress(self, username: str) -> Dict[str, Dict[str, Any]]:
        uname = username.strip().lower()
        rows: List[Dict[str, Any]] = []
        if self.client:
            try:
                res = self.client.table("ep26205_progress").select("*").eq("username", uname).execute()
                rows = res.data or []
            except Exception:
                rows = []
        else:
            conn = sqlite3.connect(self.sqlite_path)
            conn.row_factory = sqlite3.Row
            rows = [dict(r) for r in conn.execute("SELECT * FROM ep26205_progress WHERE username = ?", (uname,)).fetchall()]
            conn.close()

        progress_map: Dict[str, Dict[str, Any]] = {}
        for r in rows:
            progress_map[r["module_id"]] = {
                "theory_completed": bool(r.get("theory_completed", False)),
                "scenario_completed": bool(r.get("scenario_completed", False)),
                "lab_completed": bool(r.get("lab_completed", False)),
                "quiz_best_correct": int(r.get("quiz_best_correct", 0)),
                "quiz_total": int(r.get("quiz_total", 5)),
                "xp_earned": int(r.get("xp_earned", 0)),
                "reflection_note": r.get("reflection_note", "") or "",
            }
        return progress_map

    def update_module_progress(
        self,
        username: str,
        module_id: str,
        theory_completed: Optional[bool] = None,
        scenario_completed: Optional[bool] = None,
        lab_completed: Optional[bool] = None,
        quiz_correct: Optional[int] = None,
        reflection_note: Optional[str] = None,
        award_badge: Optional[str] = None,
    ) -> int:
        uname = username.strip().lower()
        current_map = self.get_user_progress(uname)
        cur = current_map.get(
            module_id,
            {
                "theory_completed": False,
                "scenario_completed": False,
                "lab_completed": False,
                "quiz_best_correct": 0,
                "quiz_total": 5,
                "xp_earned": 0,
                "reflection_note": "",
            },
        )
        if theory_completed is not None:
            cur["theory_completed"] = cur["theory_completed"] or theory_completed
        if scenario_completed is not None:
            cur["scenario_completed"] = cur["scenario_completed"] or scenario_completed
        if lab_completed is not None:
            cur["lab_completed"] = cur["lab_completed"] or lab_completed
        if quiz_correct is not None:
            cur["quiz_best_correct"] = max(cur["quiz_best_correct"], int(quiz_correct))
        if reflection_note is not None:
            cur["reflection_note"] = reflection_note

        # Calculate module XP transparently (no academic marks — pure gamification XP)
        mod_xp = (
            (50 if cur["theory_completed"] else 0)
            + (60 if cur["scenario_completed"] else 0)
            + (120 if cur["lab_completed"] else 0)
            + (cur["quiz_best_correct"] * 25)
        )
        cur["xp_earned"] = mod_xp
        now_iso = datetime.now(timezone.utc).isoformat()

        if self.client:
            try:
                payload = {
                    "username": uname,
                    "module_id": module_id,
                    "theory_completed": cur["theory_completed"],
                    "scenario_completed": cur["scenario_completed"],
                    "lab_completed": cur["lab_completed"],
                    "quiz_best_correct": cur["quiz_best_correct"],
                    "quiz_total": 5,
                    "xp_earned": mod_xp,
                    "reflection_note": cur["reflection_note"],
                    "updated_at": now_iso,
                }
                self.client.table("ep26205_progress").upsert(payload, on_conflict="username,module_id").execute()
            except Exception:
                pass
        else:
            conn = sqlite3.connect(self.sqlite_path)
            conn.execute(
                """INSERT INTO ep26205_progress
                   (username, module_id, theory_completed, scenario_completed, lab_completed,
                    quiz_best_correct, quiz_total, xp_earned, reflection_note, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, 5, ?, ?, ?)
                   ON CONFLICT(username, module_id) DO UPDATE SET
                     theory_completed=excluded.theory_completed,
                     scenario_completed=excluded.scenario_completed,
                     lab_completed=excluded.lab_completed,
                     quiz_best_correct=excluded.quiz_best_correct,
                     xp_earned=excluded.xp_earned,
                     reflection_note=excluded.reflection_note,
                     updated_at=excluded.updated_at""",
                (
                    uname, module_id, int(cur["theory_completed"]), int(cur["scenario_completed"]),
                    int(cur["lab_completed"]), cur["quiz_best_correct"], mod_xp, cur["reflection_note"], now_iso
                ),
            )
            conn.commit()
            conn.close()

        # Recompute total user XP and update badges
        updated_map = self.get_user_progress(uname)
        total_xp = sum(v["xp_earned"] for v in updated_map.values())
        user = self.get_user(uname)
        badges = list(user.get("badges_list", [])) if user else []
        if award_badge and award_badge not in badges:
            badges.append(award_badge)

        if self.client:
            try:
                self.client.table("ep26205_users").update(
                    {"xp": total_xp, "badges": json.dumps(badges)}
                ).eq("username", uname).execute()
            except Exception:
                pass
        else:
            conn = sqlite3.connect(self.sqlite_path)
            conn.execute(
                "UPDATE ep26205_users SET xp = ?, badges = ? WHERE username = ?",
                (total_xp, json.dumps(badges), uname),
            )
            conn.commit()
            conn.close()

        return total_xp

    def log_lab_attempt(self, username: str, module_id: str, mission_name: str, config: Dict[str, Any], kpi_summary: str, passed: bool):
        uname = username.strip().lower()
        now_iso = datetime.now(timezone.utc).isoformat()
        if self.client:
            try:
                self.client.table("ep26205_lab_logs").insert({
                    "username": uname,
                    "module_id": module_id,
                    "mission_name": mission_name,
                    "config_json": json.dumps(config),
                    "kpi_summary": kpi_summary,
                    "mission_passed": passed,
                    "created_at": now_iso,
                }).execute()
            except Exception:
                pass
        else:
            conn = sqlite3.connect(self.sqlite_path)
            conn.execute(
                """INSERT INTO ep26205_lab_logs
                   (username, module_id, mission_name, config_json, kpi_summary, mission_passed, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (uname, module_id, mission_name, json.dumps(config), kpi_summary, int(passed), now_iso),
            )
            conn.commit()
            conn.close()

    def get_all_students_summary(self) -> List[Dict[str, Any]]:
        users: List[Dict[str, Any]] = []
        progress: List[Dict[str, Any]] = []
        if self.client:
            try:
                users = self.client.table("ep26205_users").select("*").eq("role", "student").execute().data or []
                progress = self.client.table("ep26205_progress").select("*").execute().data or []
            except Exception:
                users, progress = [], []
        else:
            conn = sqlite3.connect(self.sqlite_path)
            conn.row_factory = sqlite3.Row
            users = [dict(r) for r in conn.execute("SELECT * FROM ep26205_users WHERE role = 'student'").fetchall()]
            progress = [dict(r) for r in conn.execute("SELECT * FROM ep26205_progress").fetchall()]
            conn.close()

        prog_by_user: Dict[str, List[Dict[str, Any]]] = {}
        for p in progress:
            prog_by_user.setdefault(p["username"], []).append(p)

        summary = []
        for u in users:
            u_prog = prog_by_user.get(u["username"], [])
            labs_done = sum(1 for p in u_prog if bool(p.get("lab_completed")))
            theory_done = sum(1 for p in u_prog if bool(p.get("theory_completed")))
            rank_title, _, _ = compute_rank(int(u.get("xp", 0)))
            badges_list = json.loads(u.get("badges") or "[]")
            summary.append({
                "Username": u["username"],
                "Full Name": u["full_name"],
                "PRN / Roll ID": u.get("prn_or_id") or "-",
                "Total XP": int(u.get("xp", 0)),
                "Rank": rank_title,
                "Theory Modules": f"{theory_done}/4",
                "Gamified Missions": f"{labs_done}/4",
                "Badges": ", ".join(badges_list) if badges_list else "None yet",
            })
        summary.sort(key=lambda x: x["Total XP"], reverse=True)
        return summary

    def get_all_users(self) -> List[Dict[str, Any]]:
        """Returns all registered users (students, faculty, admins) for Admin management."""
        if self.client:
            try:
                res = self.client.table("ep26205_users").select("username,full_name,email,role,prn_or_id,xp,created_at").order("created_at", desc=True).execute()
                return res.data or []
            except Exception:
                return []
        conn = sqlite3.connect(self.sqlite_path)
        conn.row_factory = sqlite3.Row
        rows = [dict(r) for r in conn.execute(
            "SELECT username, full_name, email, role, prn_or_id, xp, created_at FROM ep26205_users ORDER BY id DESC"
        ).fetchall()]
        conn.close()
        return rows

    def update_user_role(self, username: str, new_role: str) -> Tuple[bool, str]:
        uname = username.strip().lower()
        if uname == "admin":
            return False, "Cannot change the role of the primary 'admin' account."
        if new_role not in ("student", "faculty", "admin"):
            return False, "Invalid role specified."
        if self.client:
            try:
                self.client.table("ep26205_users").update({"role": new_role}).eq("username", uname).execute()
                return True, f"Updated role for '@{uname}' to '{new_role}'."
            except Exception as e:
                return False, f"Database error: {e}"
        conn = sqlite3.connect(self.sqlite_path)
        conn.execute("UPDATE ep26205_users SET role = ? WHERE username = ?", (new_role, uname))
        conn.commit()
        conn.close()
        return True, f"Updated role for '@{uname}' to '{new_role}'."

    def reset_user_password(self, username: str, new_password: str) -> Tuple[bool, str]:
        uname = username.strip().lower()
        if len(new_password) < 4:
            return False, "New password must be at least 4 characters."
        pw_hash = hash_password(new_password)
        if self.client:
            try:
                self.client.table("ep26205_users").update({"password_hash": pw_hash}).eq("username", uname).execute()
                return True, f"Password reset successfully for '@{uname}'."
            except Exception as e:
                return False, f"Database error: {e}"
        conn = sqlite3.connect(self.sqlite_path)
        conn.execute("UPDATE ep26205_users SET password_hash = ? WHERE username = ?", (pw_hash, uname))
        conn.commit()
        conn.close()
        return True, f"Password reset successfully for '@{uname}'."

    def delete_user(self, username: str) -> Tuple[bool, str]:
        uname = username.strip().lower()
        if uname == "admin":
            return False, "Cannot delete the primary 'admin' account."
        if self.client:
            try:
                self.client.table("ep26205_users").delete().eq("username", uname).execute()
                return True, f"Deleted user '@{uname}' and associated progress."
            except Exception as e:
                return False, f"Database error: {e}"
        conn = sqlite3.connect(self.sqlite_path)
        conn.execute("DELETE FROM ep26205_lab_logs WHERE username = ?", (uname,))
        conn.execute("DELETE FROM ep26205_progress WHERE username = ?", (uname,))
        conn.execute("DELETE FROM ep26205_users WHERE username = ?", (uname,))
        conn.commit()
        conn.close()
        return True, f"Deleted user '@{uname}' and associated progress."
