# SmartTicket

Authenticated single-operator IT helpdesk prototype with FastAPI, SQLite and JavaScript. Create tickets, suggest categories and priorities, change status and review metrics.

## Run locally
Python 3.10+. Create a virtual environment and install `pip install -r requirements.txt`.

Set `SMARTTICKET_PASSWORD` to a strong local password; `SMARTTICKET_USER` defaults to `admin`. Example (PowerShell): `$env:SMARTTICKET_PASSWORD = 'replace-with-a-strong-password'`. Start `python -m uvicorn app:app --reload` and open http://127.0.0.1:8000. The browser prompts for credentials. Do not commit credentials.

## Optional real AI integration
The default classifier uses deterministic keyword rules. Set `SMARTTICKET_CLASSIFIER=ml` for an offline multinomial Naive Bayes text model trained on 60 synthetic examples. It predicts one of five categories; priority remains rule-based. Run `python local_model.py` for evaluation on 15 distinct synthetic holdout examples and the confusion matrix. This is a small educational dataset, not evidence of real-world accuracy. To enable OpenAI classification, set `SMARTTICKET_AI_ENABLED=1`, `OPENAI_API_KEY` and `SMARTTICKET_AI_MODEL` (a model available to your API account that supports JSON mode). The backend sends ticket title and description to OpenAI only in this mode. Use fictional data; review the provider's privacy and billing terms before processing any real data. Output is checked against allowed values; errors fall back to rules. No API key is included. Live provider integration has not been exercised with real credentials. To run one explicitly authorised, potentially billable request with fictional input, configure your local environment and run `python smoke_live_ai.py`. Do not send API keys in chat or commit them to GitHub.

## Tests
`python -m pytest` includes authorization, ticket lifecycle, mocked LLM, local ML evaluation and fallback tests. 

## Docker
`docker build -t smart-ticket .` then `docker run --rm -e SMARTTICKET_PASSWORD -p 127.0.0.1:8000:8000 smart-ticket` after exporting the password. Mount storage and set SMARTTICKET_DB to persist the database across container removal.

## Limitations
Single shared operator login (HTTP Basic over local connection), not a multi-user authorization system. Do not expose to the public internet without HTTPS, rate limiting, access controls and a security review. The browser portfolio demo is separate and uses fictional examples, not this server.
