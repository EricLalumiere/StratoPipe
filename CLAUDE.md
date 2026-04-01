# StratoPipe

Animation asset processing and collaboration platform (proof-of-concept). Django REST API backend with Celery async tasks, Django Channels WebSockets, and a Next.js/TypeScript frontend.

## Architecture

- **Backend**: Django 3.2+ / DRF / Channels / Celery — modular apps: `authentication`, `assets`, `projects`, `collaboration`, `tasks`, `versions`
- **Frontend**: Next.js 15 / React 18 / TypeScript / Tailwind CSS — located in `frontend/`
- **Database**: SQLite (dev)
- **Auth**: DRF token-based auth with custom `CustomUser` model

## Commands

### Backend

```bash
python -m venv venv && source venv/bin/activate
pip install django djangorestframework channels celery django-celery-results redis python-dotenv pillow
python manage.py migrate
python manage.py runserver          # Django dev server on :8000
celery -A stratopipe worker -l info  # Celery worker (separate terminal)
python manage.py test               # Run tests
python manage.py check              # Django system checks
```

### Frontend

```bash
cd frontend
npm install
npm run dev    # Dev server on :3000
npm run build  # Production build
npm run lint   # ESLint
```

## Key Conventions

- REST endpoints follow `/api/{app_name}/{resource}/` pattern
- Asset statuses: `pending` → `processing` → `completed` / `failed`
- Serializers named `{Model}Serializer`; views named `{Model}{Action}View` or `{Model}ViewSet`
- Celery tasks use verb form: `render_asset`, `generate_thumbnail`, `process_asset_ai`
- File uploads organized into: `assets/`, `rendered_images/`, `thumbnails/`, `renders/`
- Frontend proxies API calls to `:8001` (configured in `next.config.js`)
- WebSocket endpoint: `/ws/collaboration/`

## Notable Config

- Source maps and HMR are disabled in the frontend (`next.config.js`)
- CORS allowed origins: `localhost:3000/3001/8000/8001`
- Environment variables loaded from `.env` via `python-dotenv` (not committed)
- Default Django port is 8000; frontend expects backend at 8001 in some configs

## Key Files

| File | Purpose |
|---|---|
| `stratopipe/settings.py` | Django config, CORS, Celery, Channels |
| `stratopipe/celery.py` | Celery app setup |
| `stratopipe/asgi.py` | ASGI / Channels routing |
| `assets/tasks.py` | Background task implementations |
| `frontend/next.config.js` | API proxy, webpack overrides |
| `testing_instructions.md` | Manual API testing guide |
