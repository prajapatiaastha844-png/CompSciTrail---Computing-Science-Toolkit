# CompSciTrail - Computing Science Toolkit

Starter project structure following **Section 20** (Django + Django REST Framework + PostgreSQL + React User Panel) with mentor-owned shared core folders and contracts.

## Folder Structure

```text
CompSciTrail - Computing Science Toolkit/
├── .env.example
├── .gitignore
├── README.md
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── config/                  # Django project settings, URLs, WSGI/ASGI
│   └── apps/
│       ├── core/                # Mentor-owned shared core contracts, pagination, permissions, responses
│       ├── public_site/         # Public landing & announcements API
│       └── curriculum/          # Computing Science tracks & topics API
└── frontend/                    # React + Vite User Panel
    ├── index.html
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── App.jsx
        ├── main.jsx
        ├── index.css
        ├── components/
        │   └── common/          # Header, Footer, Button, Input, Table, Dialog
        └── helpers/             # api.js, jwt.js, auth.js
```

## Notes from Specification

- **API Endpoints**: No `/setup` endpoint; no `/health` endpoint (Not in DOCX).
- **Filenames & Start Command**: Confirm final production conventions with client.

## Quick Start

### 1. Backend (Django + DRF)

```powershell
# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Run migrations (uses SQLite by default if DB_ENGINE is unset; set DB_ENGINE=postgresql in .env for PostgreSQL)
python backend\manage.py migrate

# Run tests
python backend\manage.py test apps --verbosity 2

# Start backend server
python backend\manage.py runserver
```

### 2. Frontend (User Panel)

```powershell
cd frontend
npm install
npm run dev
```
