import os
from typing import Dict, List, Optional, Tuple

import requests
import streamlit as st


def _secret(key: str, default: str = "") -> str:
    try:
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return os.environ.get(key, default).strip()


# Verified late-2026 production model catalog per provider
LLM_PROVIDERS: Dict[str, Dict] = {
    "Groq (Ultra-Fast Inference)": {
        "env_key": "GROQ_API_KEY",
        "models": [
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "qwen/qwen3.8-27b",
            "llama-3.3-70b-versatile",
        ],
        "endpoint": "https://api.groq.com/openai/v1/chat/completions",
        "requires_key": True,
    },
    "Google Gemini": {
        "env_key": "GEMINI_API_KEY",
        "models": [
            "gemini-helium",
            "gemini-4-hydrogen",
            "gemini-3.8-flash",
            "gemini-3.5-flash-lite",
            "gemini-4-neon",
        ],
        "endpoint": "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        "requires_key": True,
    },
    "OpenAI": {
        "env_key": "OPENAI_API_KEY",
        "models": [
            "gpt-6-luna",
            "gpt-6-sol",
            "gpt-6-astra",
            "gpt-4o-mini",
        ],
        "endpoint": "https://api.openai.com/v1/chat/completions",
        "requires_key": True,
    },
    "SAKEC PARAM Shavak (Local Ollama / vLLM)": {
        "env_key": "PARAM_SHAVAK_URL",
        "models": [
            "llama3.2:1b",
            "qwen2.5:7b",
            "qwen3:8b",
            "mistral:7b",
        ],
        "endpoint": "http://localhost:11434/api/chat",
        "requires_key": False,
    },
}


SYSTEM_MENTOR_PROMPT = """You are an expert Postgraduate (M. Tech.) Research Mentor in Cloud Architecture & Electronic Systems (Course EP26205) at Shah & Anchor Kutchhi Engineering College (SAKEC), Mumbai.
Guide First Year (FY) PG students with rigorous, research-grade insights covering:
- Cloud-native architectural principles (IaaS/PaaS/SaaS, elasticity, fault tolerance)
- Device-to-cloud protocols (MQTT, CoAP, HTTP/REST, gRPC, DDS) & latency budgets
- Edge-cloud co-processing, TinyML, DAG task partitioning, and dynamic offloading
- Virtualization vs Docker containers, Kubernetes/K3s, Time-Series DBs, TLS 1.3, X.509 mTLS, Zero-Trust & STRIDE threat modeling
- Digital Twins, Federated Edge Intelligence (FedAvg, Byzantine resilience), Kafka/Flink analytics, and IEEE research verification methodologies.

Never mention academic marks or grading schemes. Frame feedback around architectural resilience, latency/throughput trade-offs, security posture, and research rigor. Keep answers structured, concise, and actionable."""


def query_llm(
    provider: str,
    model_id: str,
    user_prompt: str,
    context_summary: str = "",
    api_key_override: str = "",
    param_shavak_url_override: str = "",
    temperature: float = 0.35,
) -> Tuple[bool, str]:
    """Unified REST router for Groq, Google Gemini, OpenAI, and SAKEC PARAM Shavak."""
    full_user_msg = user_prompt
    if context_summary:
        full_user_msg = (
            f"Context from Student Simulation / Module:\n{context_summary}\n\n"
            f"Student Question:\n{user_prompt}"
        )

    try:
        # 1. Groq (OpenAI-compatible REST)
        if provider.startswith("Groq"):
            key = api_key_override.strip() or _secret("GROQ_API_KEY")
            if not key:
                return False, "Groq API key not configured. Add GROQ_API_KEY in Streamlit secrets/env or paste it in the sidebar."
            resp = requests.post(
                LLM_PROVIDERS[provider]["endpoint"],
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json={
                    "model": model_id,
                    "temperature": temperature,
                    "messages": [
                        {"role": "system", "content": SYSTEM_MENTOR_PROMPT},
                        {"role": "user", "content": full_user_msg},
                    ],
                },
                timeout=45,
            )
            if resp.status_code != 200:
                return False, f"Groq API error ({resp.status_code}): {resp.text[:300]}"
            return True, resp.json()["choices"][0]["message"]["content"]

        # 2. Google Gemini REST API
        if provider.startswith("Google Gemini"):
            key = api_key_override.strip() or _secret("GEMINI_API_KEY")
            if not key:
                return False, "Gemini API key not configured. Add GEMINI_API_KEY in secrets/env or paste it in the sidebar."
            url = LLM_PROVIDERS[provider]["endpoint"].format(model=model_id) + f"?key={key}"
            resp = requests.post(
                url,
                headers={"Content-Type": "application/json"},
                json={
                    "system_instruction": {"parts": [{"text": SYSTEM_MENTOR_PROMPT}]},
                    "contents": [{"role": "user", "parts": [{"text": full_user_msg}]}],
                    "generationConfig": {"temperature": temperature},
                },
                timeout=45,
            )
            if resp.status_code != 200:
                return False, f"Gemini API error ({resp.status_code}): {resp.text[:300]}"
            data = resp.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            return True, text

        # 3. OpenAI REST API
        if provider.startswith("OpenAI"):
            key = api_key_override.strip() or _secret("OPENAI_API_KEY")
            if not key:
                return False, "OpenAI API key not configured. Add OPENAI_API_KEY in secrets/env or paste it in the sidebar."
            resp = requests.post(
                LLM_PROVIDERS[provider]["endpoint"],
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json={
                    "model": model_id,
                    "temperature": temperature,
                    "messages": [
                        {"role": "system", "content": SYSTEM_MENTOR_PROMPT},
                        {"role": "user", "content": full_user_msg},
                    ],
                },
                timeout=45,
            )
            if resp.status_code != 200:
                return False, f"OpenAI API error ({resp.status_code}): {resp.text[:300]}"
            return True, resp.json()["choices"][0]["message"]["content"]

        # 4. SAKEC PARAM Shavak (Ollama / OpenAI-compatible Local Endpoint)
        if provider.startswith("SAKEC PARAM Shavak"):
            base_url = param_shavak_url_override.strip() or _secret("PARAM_SHAVAK_URL", "http://localhost:11434")
            base_url = base_url.rstrip("/")
            # Support both OpenAI-compatible (/v1/chat/completions) and native Ollama (/api/chat)
            if base_url.endswith("/v1"):
                endpoint = f"{base_url}/chat/completions"
                headers = {"Content-Type": "application/json"}
                if api_key_override.strip():
                    headers["Authorization"] = f"Bearer {api_key_override.strip()}"
                resp = requests.post(
                    endpoint,
                    headers=headers,
                    json={
                        "model": model_id,
                        "temperature": temperature,
                        "messages": [
                            {"role": "system", "content": SYSTEM_MENTOR_PROMPT},
                            {"role": "user", "content": full_user_msg},
                        ],
                    },
                    timeout=60,
                )
                if resp.status_code != 200:
                    return False, f"PARAM Shavak OpenAI-compat error ({resp.status_code}): {resp.text[:300]}"
                return True, resp.json()["choices"][0]["message"]["content"]
            else:
                endpoint = f"{base_url}/api/chat"
                resp = requests.post(
                    endpoint,
                    headers={"Content-Type": "application/json"},
                    json={
                        "model": model_id,
                        "stream": False,
                        "messages": [
                            {"role": "system", "content": SYSTEM_MENTOR_PROMPT},
                            {"role": "user", "content": full_user_msg},
                        ],
                    },
                    timeout=60,
                )
                if resp.status_code != 200:
                    return False, f"PARAM Shavak Ollama error ({resp.status_code}): {resp.text[:300]}"
                return True, resp.json()["message"]["content"]

        return False, "Unsupported LLM provider selected."
    except requests.exceptions.ConnectionError:
        return False, f"Could not reach {provider}. If using SAKEC PARAM Shavak, verify your campus/SSH tunnel or endpoint URL."
    except Exception as e:
        return False, f"LLM request failed: {e}"
