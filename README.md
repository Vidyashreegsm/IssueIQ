# IssueIQ — Smart Civic Issue Tracker

A full-stack civic reporting dashboard built with React, Vite, FastAPI, and SQLite. Residents can report neighborhood issues and track progress; the dashboard summarizes issue volume, category, priority, and resolution status.

## Features
- Create, search, filter, update, and delete reports
- Automatic **rule-based** category/priority suggestions from text keywords
- Overview metrics and category/status charts
- SQLite persistence and sample records on first run
- Responsive dark dashboard

> Triage is a transparent keyword-based demo, not a trained AI model. Suggested priorities are not a substitute for emergency services.

## Run on Windows
### 1. Backend (terminal 1)
```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```
Health check: http://127.0.0.1:8000/api/health

### 2. Frontend (terminal 2)
```powershell
cd frontend
npm install
npm run dev
```
Open the Vite URL, usually http://localhost:5173.

## API
- `GET /api/issues` — list reports
- `POST /api/issues` — create report
- `PATCH /api/issues/{id}/status` — update status
- `DELETE /api/issues/{id}` — delete report
- `GET /api/stats` — dashboard aggregates

SQLite database `issueiq.db` is created automatically in the backend directory.
