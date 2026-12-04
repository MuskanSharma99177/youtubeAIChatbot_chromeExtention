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
