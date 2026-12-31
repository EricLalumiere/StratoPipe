# StratoPipe

A production pipeline for film and robotics, with motion capture as its first specialty. It is a proof of concept with a Django backend and a Next.js frontend.

Projects, versioned assets, review statuses and comments work today through the API. Capture sessions, motion clips, quality checks, dataset export and robot retargeting are [planned](DESIGN.md).

![Architecture diagram](Architecture_Diagram.png)

For the goals, architecture and roadmap, read the [design summary](DESIGN.md). This repository implements part of it; see [Status](#status).

## Stack

- **Backend:** Django, Django REST Framework, Channels (WebSockets), Celery
- **Frontend:** Next.js 15, React 18, TypeScript, Tailwind CSS
- **Services:** SQLite for development, Redis for the message broker and channel layer

## Quick start

### With Docker

```bash
docker compose up --build
```

This starts Django, a Celery worker, Redis and the frontend.

### Without Docker

Backend (Python 3.13):

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
python manage.py migrate
python manage.py runserver
```

Frontend (Node 22), in a second terminal:

```bash
cd frontend
npm ci
npx next dev
```

Redis is optional. Without `REDIS_URL`, live messages stay within one process and Celery tasks run inline. With it set, start a worker too: `celery -A stratopipe worker -l info`.

### Where things are

| What | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Admin (create a user with `python manage.py createsuperuser`) | http://localhost:8000/admin/ |
| Auth, projects, assets, comments, versions | `/api/auth/`, `/api/projects/`, `/api/assets/`, `/api/collaboration/`, `/api/versions/` |
| Live channel (login required) | `ws://localhost:8000/ws/collaboration/` |

## Tests

```bash
python manage.py test
```

See [testing_instructions.md](testing_instructions.md) for manual checks.

## Status

**Working**

- Registration, session login and password reset
- Project API, scoped to the owner
- Asset upload with version history and review statuses
- Comment API, and a WebSocket channel that broadcasts to logged-in users

**Placeholder**

- The frontend screens show sample data and are not connected to the API yet.
- API calls through the frontend's proxy (`localhost:3000/api/...`) currently loop on trailing-slash redirects. This needs fixing before the screens can use it.
- The Celery tasks (`render_asset`, `generate_thumbnail`, `process_asset_ai`) simulate work, and uploading an asset does not trigger them.
- Twelve older frontend files are not used by any page and do not compile. They are listed under `exclude` in `frontend/tsconfig.json`.

**Next**

1. Fix the proxy redirect loop.
2. Connect the asset screen to the API.
3. Add capture sessions and motion clips, with playback in the browser.
4. Add automatic quality checks: jitter, foot sliding and missing data.
5. Add dataset export, then retargeting to a robot model.
6. Connect the film screens for scenes, sequences and shots.
7. Add project members, and restrict comments by project.
