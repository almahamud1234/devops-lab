"""Pluggable OpenAI / Ollama LLM adapter using standard library HTTP calls."""

import json
import os
from typing import Any, Dict, Optional
from urllib import error, request


class LLMTriageAdapter:
    def __init__(
        self,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        ollama_url: Optional[str] = None,
        timeout_s: float = 10.0,
    ) -> None:
        self.provider = (provider or os.getenv("LLM_PROVIDER", "none")).strip().lower()
        self.api_key = api_key if api_key is not None else os.getenv("OPENAI_API_KEY", "")
        self.ollama_url = (ollama_url or os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")).rstrip("/")
        default_model = "gpt-4o-mini" if self.provider == "openai" else "llama3.1"
        self.model = model or os.getenv("LLM_MODEL", default_model)
        self.timeout_s = timeout_s

    def is_enabled(self) -> bool:
        if self.provider == "openai":
            return bool(self.api_key)
        if self.provider == "ollama":
            return True
        return False

    def analyze_incident(self, context_summary: Dict[str, Any], candidate_causes: list) -> Optional[Dict[str, Any]]:
        if not self.is_enabled():
            return None

        prompt = (
            "You are an SRE incident triage assistant. Return strictly JSON with keys: "
            "selected_cause_id, confidence_adjustment, reasoning.\n"
            f"Context: {json.dumps(context_summary)}\n"
            f"Candidate causes: {json.dumps(candidate_causes)}"
        )

        try:
            if self.provider == "openai":
                url = "https://api.openai.com/v1/chat/completions"
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.api_key}",
                }
                body = json.dumps({
                    "model": self.model,
                    "temperature": 0.1,
                    "messages": [{"role": "user", "content": prompt}],
                }).encode("utf-8")
                req = request.Request(url, data=body, headers=headers, method="POST")
                with request.urlopen(req, timeout=self.timeout_s) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                content = data["choices"][0]["message"]["content"]
                return json.loads(content)

            if self.provider == "ollama":
                url = f"{self.ollama_url}/api/generate"
                headers = {"Content-Type": "application/json"}
                body = json.dumps({
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json",
                }).encode("utf-8")
                req = request.Request(url, data=body, headers=headers, method="POST")
                with request.urlopen(req, timeout=self.timeout_s) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                return json.loads(data.get("response", "{}"))
        except (error.URLError, error.HTTPError, TimeoutError, ValueError, KeyError, json.JSONDecodeError):
            return None
        return None
