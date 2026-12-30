import pytest
from engine import ChatEngine, ConfigurationError

def test_engine_requires_api_key():
    with pytest.raises(ConfigurationError):
        ChatEngine(api_key="", model="test-model").chat("hello")

def test_engine_requires_model():
    with pytest.raises(ConfigurationError):
        ChatEngine(api_key="test-key", model="").chat("hello")
