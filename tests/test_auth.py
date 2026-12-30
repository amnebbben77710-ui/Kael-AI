from auth import verify_owner_code

def test_owner_code_matches(monkeypatch):
    monkeypatch.setenv("ADMIN_SECRET_CODE", "test-secret")
    assert verify_owner_code("test-secret")

def test_owner_code_rejects_wrong_value(monkeypatch):
    monkeypatch.setenv("ADMIN_SECRET_CODE", "test-secret")
    assert not verify_owner_code("wrong")

def test_owner_code_fails_closed_when_unset(monkeypatch):
    monkeypatch.delenv("ADMIN_SECRET_CODE", raising=False)
    assert not verify_owner_code("anything")
