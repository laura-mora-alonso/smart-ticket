from fastapi.testclient import TestClient
import app
import json
import pytest

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(app,"DB",tmp_path/"test.db")
    monkeypatch.setenv("SMARTTICKET_PASSWORD","test-only-password")
    monkeypatch.setenv("SMARTTICKET_USER","admin")
    monkeypatch.delenv("SMARTTICKET_AI_ENABLED",raising=False)
    monkeypatch.delenv("SMARTTICKET_CLASSIFIER",raising=False)
    return TestClient(app.app)

def test_authentication(client):
    assert client.get("/api/tickets").status_code == 401
    assert client.get("/api/tickets",auth=("admin","wrong")).status_code == 401

def test_ticket_lifecycle(client):
    auth=("admin","test-only-password")
    assert client.get("/api/tickets",auth=auth).json() == []
    r=client.post("/api/tickets",json={"title":"VPN outage","description":"Network unavailable"},auth=auth)
    assert r.status_code==201
    t=r.json()
    assert (t["category"],t["priority"],t["classification_source"]) == ("Network","High","rules")
    assert client.patch(f"/api/tickets/{t['id']}",json={"status":"Resolved"},auth=auth).json()["status"]=="Resolved"
    assert client.patch("/api/tickets/999",json={"status":"Resolved"},auth=auth).status_code==404
    assert client.post("/api/tickets",json={"title":"a","description":"b"},auth=auth).status_code==422

def test_ai_validated_output(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY","fake")
    monkeypatch.setenv("SMARTTICKET_AI_MODEL","test-model")
    monkeypatch.setenv("SMARTTICKET_AI_ENABLED","1")
    class Response:
        def __enter__(self): return self
        def __exit__(self,*args): return False
        def read(self,*args): return json.dumps({"choices":[{"message":{"content":'{"category":"Hardware","priority":"Low"}'}}]}).encode()
    monkeypatch.setattr(app,"urlopen",lambda *a,**kw: Response())
    assert app.classify_with_source("Printer","Paper jam")==("Hardware","Low","llm")

def test_ai_failure_falls_back(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY","fake")
    monkeypatch.setenv("SMARTTICKET_AI_MODEL","test-model")
    monkeypatch.setenv("SMARTTICKET_AI_ENABLED","1")
    def fail(*a,**kw): raise OSError("offline")
    monkeypatch.setattr(app,"urlopen",fail)
    assert app.classify_with_source("VPN outage","Network unavailable")==("Network","High","rules")

def test_offline_ml_endpoint(client, monkeypatch):
    monkeypatch.setenv("SMARTTICKET_CLASSIFIER","ml")
    auth=("admin","test-only-password")
    r=client.post("/api/tickets",json={"title":"Printer paper jam","description":"Printer cannot feed paper"},auth=auth)
    assert r.status_code == 201
    assert r.json()["category"] == "Hardware"
    assert r.json()["classification_source"] == "ml"

def test_local_model_evaluation():
    from local_model import evaluate, MODEL, TRAINING, HELD_OUT
    train_text={text for texts in TRAINING.values() for text in texts}
    assert not any(text in train_text for _,text in HELD_OUT)
    result=evaluate()
    assert result["test_examples"] == 15
    assert result["accuracy"] >= .70
    assert MODEL.predict("xyzzy zzzz")=="Other"
