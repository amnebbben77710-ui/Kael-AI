import pytest
import media


def test_media_requires_token(monkeypatch):
    monkeypatch.setenv("IMAGE_MODEL", "owner/image-model")
    monkeypatch.delenv("REPLICATE_API_TOKEN", raising=False)
    with pytest.raises(media.MediaConfigurationError):
        media.generate_media("A test image", "image")


def test_media_rejects_invalid_model(monkeypatch):
    monkeypatch.setenv("REPLICATE_API_TOKEN", "test-token")
    monkeypatch.setenv("IMAGE_MODEL", "not-a-model")
    with pytest.raises(media.MediaConfigurationError):
        media.generate_media("A test image", "image")


def test_media_options_must_be_object():
    with pytest.raises(ValueError):
        media._decode_options('["not", "an", "object"]')


def test_media_invalid_json():
    with pytest.raises(ValueError):
        media._decode_options("{bad json")


def test_media_prompt_overrides_option_prompt(monkeypatch):
    monkeypatch.setenv("REPLICATE_API_TOKEN", "test-token")
    monkeypatch.setenv("IMAGE_MODEL", "owner/image-model")

    class Response:
        status_code = 200
        def json(self):
            return {"id": "abcdefgh1234", "status": "succeeded",
                    "output": ["https://example.com/image.png"], "urls": {}}

    captured = {}
    def fake_post(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return Response()

    monkeypatch.setattr(media.requests, "post", fake_post)
    result = media.generate_media("trusted prompt", "image",
                                  {"prompt": "untrusted override", "width": 2048})
    assert captured["url"].endswith("/models/owner/image-model/predictions")
    assert captured["json"]["input"]["prompt"] == "trusted prompt"
    assert captured["json"]["input"]["width"] == 2048
    assert result["status"] == "succeeded"


def test_invalid_prediction_id_rejected():
    with pytest.raises(ValueError):
        media.get_prediction("../invalid")
