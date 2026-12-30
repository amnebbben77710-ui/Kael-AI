"""Provider-agnostic chat engine for OpenAI-compatible APIs."""
from __future__ import annotations
import os
import requests

class ConfigurationError(RuntimeError):
    pass

class ChatEngine:
    def __init__(self, api_key: str | None = None, base_url: str | None = None,
                 model: str | None = None, timeout: int | None = None):
        self.api_key = (os.getenv("LLM_API_KEY", "") or os.getenv("OPENROUTER_API_KEY", "")) if api_key is None else api_key
        self.base_url = (os.getenv("LLM_BASE_URL", "https://openrouter.ai/api/v1") if base_url is None else base_url).rstrip("/")
        self.model = os.getenv("LLM_MODEL", "openrouter/free") if model is None else model
        self.timeout = int(os.getenv("LLM_TIMEOUT", "45")) if timeout is None else timeout

    def chat(self, message: str, history: list | None = None, system_prompt: str | None = None) -> str:
        if not self.api_key:
            raise ConfigurationError("Set OPENROUTER_API_KEY (or LLM_API_KEY) in the server environment. Keep API keys on the server.")
        if not self.model:
            raise ConfigurationError("Set LLM_MODEL to a model supported by your provider.")
        messages = [{"role": "system", "content": system_prompt or
                     "You are Kael-AI, a helpful bilingual assistant. Reply in the user's language."}]
        for item in (history or [])[-12:]:
            if isinstance(item, dict) and item.get("role") in ("user", "assistant") and isinstance(item.get("content"), str):
                messages.append({"role": item["role"], "content": item["content"]})
            elif isinstance(item, (list, tuple)) and len(item) == 2:
                if item[0]: messages.append({"role": "user", "content": str(item[0])})
                if item[1]: messages.append({"role": "assistant", "content": str(item[1])})
        messages.append({"role": "user", "content": message})
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            json={"model": self.model, "messages": messages, "temperature": 0.7},
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()
        return payload["choices"][0]["message"]["content"]
