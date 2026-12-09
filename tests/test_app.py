from fastapi.testclient import TestClient
import app

def test_ticket_lifecycle(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "DB", tmp_path / "test.db")
    client = TestClient(app.app)
    assert client.get("/api/tickets").json() == []
    result = client.post("/api/tickets", json={"title":"VPN outage","description":"Network unavailable"})
    assert result.status_code == 201
    ticket = result.json()
    assert ticket["category"] == "Network"
    assert ticket["priority"] == "High"
    assert client.patch(f"/api/tickets/{ticket['id']}", json={"status":"Resolved"}).json()["status"] == "Resolved"
    assert client.patch("/api/tickets/999", json={"status":"Resolved"}).status_code == 404
    assert client.post("/api/tickets", json={"title":"a","description":"b"}).status_code == 422

def test_classification():
    assert app.classify("suspected phishing")[0] == "Security"
    assert app.classify("printer unavailable")[0] == "Hardware"
