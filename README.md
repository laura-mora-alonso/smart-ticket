# SmartTicket

A local IT helpdesk prototype built with Python, FastAPI, SQLite and vanilla JavaScript.

## Features
- Create and list support tickets, with persistent storage.
- Suggest a category and priority using transparent keyword rules.
- Update ticket status and filter the incident list.
- View dashboard metrics and explore the REST API at `/docs`.

## Getting started
Requires Python 3.10+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app:app --reload
```

Open http://localhost:8000. Run the included tests with `python -m pytest`.

## Docker
```bash
docker build -t smart-ticket .
docker run --rm -p 127.0.0.1:8000:8000 smart-ticket
```
The container database is temporary unless storage is mounted.

## Architecture
Browser UI → FastAPI REST endpoints → SQLite. Classification is a pure Python function, separate from persistence. SQL queries use bound parameters; frontend renders user text through textContent.

## Project status
Early MVP. The current classifier is rule-based, not an AI model. Authentication, user management, LLM integration, deployment hardening and a richer frontend are future extensions. Do not expose this unauthenticated prototype to the public internet or enter confidential data. Tests are included but have not yet been executed as part of this initial upload.
