# StratoPipe

Virtual production collaboration platform for remote teams. Django REST API backend with Celery async tasks, Django Channels WebSockets, and a Next.js/TypeScript frontend. Designed to handle project management, asset management, task tracking, and real-time collaboration for animation/virtual production workflows.

## Architecture

- **Backend**: Django 3.2+ / DRF / Channels / Celery — modular apps: `authentication`, `assets`, `projects`, `collaboration`, `tasks`, `versions`
- **Frontend**: Next.js 15 / React 18 / TypeScript / Tailwind CSS — located in `frontend/`
- **Database**: SQLite (dev) → PostgreSQL (production target)
- **Storage**: Local media (dev) → AWS S3 (production target)
- **Auth**: DRF token-based auth with custom `CustomUser` model
- **Async**: Celery workers + Redis broker
- **WebSockets**: Django Channels + Daphne/Uvicorn (production)

## Commands

### Backend

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver          # Django dev server on :8000
celery -A stratopipe worker -l info  # Celery worker (separate terminal)
python manage.py test               # Run tests
python manage.py check              # Django system checks
coverage run --source=. manage.py test && coverage report  # Test coverage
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

## Implementation Status

### What's Built
- Token auth, registration, login, profile management (`authentication/`)
- Project and asset CRUD (`projects/`, `assets/`)
- Asset versioning (`versions/`)
- Comment model and WebSocket consumer for real-time collaboration (`collaboration/`)
- Celery task pipeline wired up (`render_asset`, `generate_thumbnail`, `process_asset_ai`)
- Next.js frontend with full production management UI: Projects, Shots, Scenes, Sequences, Storyboards, ShootingDays, StudioActors, ConceptArts, EDLs, VideoReferences, PhysicalProps, AssetDatabase, Tasks, Clips, Takes, Schedule

### What's Stubbed / Not Yet Implemented
- **Celery tasks are all stubs** — `time.sleep()` placeholders, no real rendering or AI logic
- **Rendering**: Design calls for an open-source 3D renderer invoked via `subprocess.run(['renderer', '--input', ..., '--output', ...])` + Pillow for thumbnail extraction
- **AI pipeline**: Design specifies PyTorch — ResNet50 for image classification, Faster R-CNN for object detection/thumbnail enhancement, ESRGAN for image enhancement. All currently return fake data.
- **No CI/CD** (no GitHub Actions, no Docker)
- **No requirements.txt** (testing_instructions.md references it but it doesn't exist yet)
- **Test coverage is sparse** — test files exist but need substantial work (target: >80% per app)
- **Production infra not configured** — PostgreSQL, AWS S3, Daphne/Uvicorn, Redis all documented as targets but not set up

## Designed Error Handling (Not Yet Implemented)

The design doc specifies a Unified Error Handling Workflow:
- Centralized error detection across Rendering, WebSocket, and AI Processing
- ELK Stack logging with timestamps, error codes, and component info
- Automated retries (max 3 attempts) for rendering and AI tasks
- WebSocket fallback to HTTP polling + comment buffering on disconnect
- Real-time user notifications for failures
- Escalation to admins for unresolved errors

## AI Functionalities (Designed, Not Implemented)

Per design document — all currently stubbed in `assets/tasks.py`:

1. **Image Classification** — ResNet50 (pretrained) assigns categories to uploaded images
2. **Object Detection** — Faster R-CNN crops thumbnails to focus on prominent objects
3. **Image Enhancement** — ESRGAN improves quality of rendered images and thumbnails

All three run as Celery tasks via `process_asset_ai(asset_id)`.

## Notable Config

- Source maps and HMR are disabled in the frontend (`next.config.js`)
- CORS allowed origins: `localhost:3000/3001/8000/8001`
- Environment variables loaded from `.env` via `python-dotenv` (not committed)
- Default Django port is 8000; frontend expects backend at 8001 in some configs
- `MEDIA_URL` / `MEDIA_ROOT` must be configured for file serving

## Production Targets (Per Design Doc)

- **ASGI server**: Daphne or Uvicorn for WebSocket support
- **Database**: PostgreSQL
- **Storage**: AWS S3 (`MEDIA_URL`, `MEDIA_ROOT` → S3)
- **Monitoring**: Prometheus + Grafana for metrics; ELK Stack for logs
- **Scaling**: Kubernetes for Celery workers and WebSocket servers
- **Load testing**: Locust or Apache JMeter

## Key Files

| File | Purpose |
|---|---|
| `stratopipe/settings.py` | Django config, CORS, Celery, Channels |
| `stratopipe/celery.py` | Celery app setup |
| `stratopipe/asgi.py` | ASGI / Channels routing |
| `assets/tasks.py` | Background task stubs (render, thumbnail, AI) |
| `assets/models.py` | Asset model with status, rendering, and AI fields |
| `frontend/next.config.js` | API proxy, webpack overrides |
| `frontend/src/app/` | Next.js pages (Projects, Shots, Scenes, etc.) |
| `frontend/src/components/` | Shared UI components |
| `testing_instructions.md` | Manual API testing guide |
| `StratoPipe_DesignDocument.pdf` | Full design spec (Eric Lalumiere, 03/10/2025) |
