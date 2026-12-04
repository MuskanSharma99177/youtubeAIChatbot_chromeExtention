import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import app

def test_health():
    assert app.test_client().get("/health").status_code == 200

def test_missing_key():
    assert app.test_client().post("/api/chat", json={}).status_code == 401

def test_invalid_video():
    assert app.test_client().post("/api/chat", json={"videoId":"bad","message":"hello"}, headers={"Authorization":"Bearer test"}).status_code == 400

def test_invalid_json():
    assert app.test_client().post("/api/chat", data="bad", headers={"Authorization":"Bearer test"}).status_code == 400


def test_audio_requires_permission():
    assert app.test_client().post("/api/transcribe", headers={"Authorization":"Bearer test"}).status_code == 400

def test_audio_requires_file():
    assert app.test_client().post("/api/transcribe", data={"authorized":"yes"}, headers={"Authorization":"Bearer test"}).status_code == 400

def test_chat_mocked(monkeypatch):
    import app as module
    monkeypatch.setattr(module, "build_index", lambda *args: object())
    monkeypatch.setattr(module, "answer", lambda *args: {"reply":"Grounded answer","sources":[{"number":1,"start":42}]})
    response = app.test_client().post("/api/chat", json={"videoId":"abcdefghijk","message":"hello","transcript":"Example"}, headers={"Authorization":"Bearer test"})
    assert response.status_code == 200
    assert response.json["sources"][0]["start"] == 42

def test_caption_opt_in(monkeypatch):
    import pytest
    from services import transcript_documents, ContentUnavailable
    monkeypatch.setenv("ENABLE_EXPERIMENTAL_CAPTIONS","false")
    with pytest.raises(ContentUnavailable):
        transcript_documents("abcdefghijk","")

def test_supplied_transcript(monkeypatch):
    from services import transcript_documents
    monkeypatch.setenv("ENABLE_EXPERIMENTAL_CAPTIONS","false")
    assert transcript_documents("abcdefghijk","Authorized example")[0].page_content == "Authorized example"
