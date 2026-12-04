# NOVA AI OS 3.0

A local-first Windows personal AI operating system built with FastAPI, SQLite, Ollama, and a futuristic web command center.

## Phase 1 features

- Ollama/Qwen chat with conversation history
- Safe application allowlist
- Approved-directory folder creation
- SQLite memory and task storage
- CPU, memory, disk, and process telemetry
- Web dashboard and WebSocket foundation
- Audit logging for approved actions
- FastAPI health and diagnostics endpoints

## Extended local features

- Screen capture and OCR
- Browser voice recognition and speech output
- Approved-directory file listing, creation, and move operations
- PDF text extraction and summarization
- SQLite task completion
- DuckDuckGo web search
- Home Assistant status and service calls
- API key protection for sensitive endpoints
- Conversation, memory, task, and audit APIs
- Natural-language intent detection
- Structured tool and agent registry
- Windows desktop activation, typing, keyboard, mouse, and lock controls
- Notifications and APScheduler reminders
- Project scaffolding for Python and JavaScript
- Workflow planning and agent execution
- Gmail and Microsoft Calendar API integration
- Mobile status endpoint for private-VPN access

Credential-dependent integrations require `.env` configuration:

- Email: OAuth credential file
- Calendar: OAuth credential file
- Home Assistant: URL and bearer token
- Mobile: VPN/private-network deployment

## Run

```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python main.py
```

Open `http://127.0.0.1:8765`.

Ollama must be running, and the configured model must be installed:

```powershell
ollama pull qwen2.5:1.5b
```

Run tests:

```powershell
python -m pytest -q
```
