import os
from auth import verify_owner_code
from engine import ChatEngine, ConfigurationError
from knowledge import extract_text
import pytest

def test_owner_code_requires_config(monkeypatch):
    monkeypatch.delenv("ADMIN_SECRET_CODE", raising=False)
    assert verify_owner_code("anything") is False

def test_owner_code_match(monkeypatch):
    monkeypatch.setenv("ADMIN_SECRET_CODE", "test-secret")
    assert verify_owner_code("test-secret") is True
    assert verify_owner_code("wrong") is False

def test_chat_requires_api_key(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    monkeypatch.delenv("LLM_MODEL", raising=False)
    with pytest.raises(ConfigurationError):
        ChatEngine().chat("hello")

def test_txt_extraction(tmp_path):
    file = tmp_path / "sample.txt"
    file.write_text("Kael AI", encoding="utf-8")
    assert extract_text(file) == "Kael AI"

def test_reject_unknown_file(tmp_path):
    file = tmp_path / "sample.exe"
    file.write_text("x")
    with pytest.raises(ValueError):
        extract_text(file)
