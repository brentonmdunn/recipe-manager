# Recipe Manager

A lightweight self-hosted recipe manager. Import recipes from URLs or HTML, search by ingredient or tag, scale servings, and share recipes via public links.

## Running Locally

### Prerequisites
- [uv](https://docs.astral.sh/uv/) (Python package manager)
- Node.js 18+

### Setup

```bash
# 1. Install backend dependencies
cd backend
uv sync

# 2. Copy and configure environment
cp .env.example .env
# Edit .env — set APP_ENV=local to skip authentication
```

### Start dev servers

**Backend** (port 8000):
```bash
cd backend
uv run invoke dev
```

**Frontend** (port 5173, proxies /api to backend):
```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173).

With `APP_ENV=local` in `backend/.env`, the login screen is skipped entirely.  
Without it, log in with the credentials set in `ADMIN_USERNAME` / `ADMIN_PASSWORD` (default: `admin` / `changeme`).

---

## Running with Docker

```bash
docker compose up --build
```

Open [http://localhost:8000](http://localhost:8000).

Configure via environment variables in `docker-compose.yml` or a `.env` file at the repo root:

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_ENV` | `production` | Set to `local` to disable auth |
| `SECRET_KEY` | *(insecure default)* | JWT signing key — **change in production** |
| `ADMIN_USERNAME` | `admin` | Login username |
| `ADMIN_PASSWORD` | `changeme` | Login password — **change in production** |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | JWT lifetime |

Data is persisted in a Docker volume (`recipe_data`) mounted at `/data`.

---

## Project Structure

```
recipe-manager/
├── backend/          # FastAPI + SQLite
│   ├── app/
│   │   ├── api/      # Route handlers
│   │   ├── core/     # Config, auth, dependencies
│   │   ├── db/       # Repository pattern + SQLite impl
│   │   ├── schemas/  # Pydantic models
│   │   └── services/ # Recipe importer, image downloader
│   └── main.py
├── frontend/         # Vite + React + TypeScript
│   └── src/
│       ├── api/      # API client + TanStack Query hooks
│       ├── components/
│       └── pages/
├── Dockerfile
└── docker-compose.yml
```
