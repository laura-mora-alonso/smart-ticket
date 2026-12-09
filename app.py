"""SmartTicket: local helpdesk prototype with SQLite persistence."""
from pathlib import Path
import sqlite3
from contextlib import contextmanager
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

ROOT = Path(__file__).parent
DB = ROOT / "tickets.db"
app = FastAPI(title="SmartTicket")

@contextmanager
def database():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("""CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY, title TEXT NOT NULL, description TEXT NOT NULL,
            category TEXT NOT NULL, priority TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Open'
        )""")
        yield conn
        conn.commit()
    finally:
        conn.close()

def classify(text: str):
    """Deterministic baseline; not an LLM."""
    text = text.casefold()
    groups = {"Security": ["phishing", "breach", "malware", "stolen"],
              "Network": ["wifi", "network", "internet", "vpn"],
              "Software": ["app", "error", "crash", "login"],
              "Hardware": ["screen", "printer", "keyboard", "battery"]}
    category = next((name for name, words in groups.items()
                     if any(word in text for word in words)), "Other")
    priority = "High" if category == "Security" or any(
        word in text for word in ["outage", "urgent", "blocked"]) else "Medium"
    return category, priority

class Ticket(BaseModel):
    title: str = Field(min_length=3, max_length=120, pattern=r"\S")
    description: str = Field(min_length=5, max_length=2000, pattern=r"\S")

class Status(BaseModel):
    status: Literal["Open", "In progress", "Resolved"]

@app.get("/")
def home():
    return FileResponse(ROOT / "index.html")

@app.get("/api/tickets")
def tickets():
    with database() as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM tickets ORDER BY id DESC")]

@app.post("/api/tickets", status_code=201)
def create(ticket: Ticket):
    category, priority = classify(ticket.title + " " + ticket.description)
    with database() as conn:
        cursor = conn.execute("INSERT INTO tickets(title,description,category,priority) VALUES (?,?,?,?)",
                              (ticket.title, ticket.description, category, priority))
        return dict(conn.execute("SELECT * FROM tickets WHERE id=?", (cursor.lastrowid,)).fetchone())

@app.patch("/api/tickets/{ticket_id}")
def change_status(ticket_id: int, payload: Status):
    with database() as conn:
        cursor = conn.execute("UPDATE tickets SET status=? WHERE id=?", (payload.status, ticket_id))
        if not cursor.rowcount:
            raise HTTPException(404, "Ticket not found")
        return dict(conn.execute("SELECT * FROM tickets WHERE id=?", (ticket_id,)).fetchone())
