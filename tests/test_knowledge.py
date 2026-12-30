from pathlib import Path
import pytest
from knowledge import extract_text, SUPPORTED

def test_extract_txt(tmp_path):
    source = tmp_path / "sample.txt"
    source.write_text("Kael knowledge", encoding="utf-8")
    assert extract_text(source) == "Kael knowledge"

def test_reject_unsupported_file(tmp_path):
    source = tmp_path / "sample.bin"
    source.write_bytes(b"data")
    with pytest.raises(ValueError):
        extract_text(source)

def test_supported_formats():
    assert SUPPORTED == {".txt", ".pdf", ".epub"}
