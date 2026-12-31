# StratoPipe design summary

StratoPipe is a web platform where remote virtual production teams keep their projects, versioned assets and review comments in one place. It is a proof of concept: a Django API with a Next.js interface, designed by Eric Lalumiere.

Each asset, whether an image, video, document or geometry file, belongs to a project and carries its full version history. Every version has a review status, from work in progress through kickback to approved and published. Reviewers comment on the asset itself, so the feedback stays with the work.

## Scope

The core comes first: accounts, projects, assets and comments. Task tracking, rendering and AI build on it later.

| Area | What it does | Phase | State today |
|---|---|---|---|
| Accounts | Register, log in, reset a password | Core | API working |
| Projects | Create, list, update and delete your own projects | Core | API working |
| Assets | Upload files, keep every version, set a review status | Core | API working |
| Comments | Comment on an asset, with a live message channel | Core | API and channel working, not yet linked |
| Task tracking | Assign work with a due date and status | Later | Data model only |
| Rendering | Render geometry and make thumbnails on upload | Later | Simulated |
| AI | Categorize assets and improve thumbnails | Later | Simulated |

## Architecture

StratoPipe is one Django application split into modules, not a set of separate services. The interface talks to it over HTTP, plus a WebSocket for live updates.

```mermaid
flowchart TD
    UI["Next.js frontend"]
    API["Django REST API<br/>accounts, projects, assets, versions, comments"]
    WS["Django Channels<br/>live messages"]
    DB[("Database and files")]
    R["Redis<br/>job queue and message relay"]
    W["Celery workers<br/>thumbnails, renders, AI (simulated)"]
    UI -->|HTTP| API
    UI -->|WebSocket| WS
    API --> DB
    API -->|queues jobs| R
    WS -->|relays messages| R
    R --> W
    style W stroke-dasharray: 5 4
```

## Key design decisions

- **A modular monolith.** Each area is its own Django app inside one codebase, so a single developer can run and change the whole system.
- **Versions are separate records.** An asset is the container. Each upload adds a numbered version with its own file, author and review status, so earlier work is never overwritten.
- **Slow work leaves the request.** Rendering, thumbnails and AI are designed as background jobs, so an upload never waits for a render.
- **Light to run locally.** Redis is optional in development. Without it, jobs run inline and live messages stay in one process.

## Status and next steps

The core API works and its 11 automated tests pass. The screens exist but still show sample data, and nothing is deployed yet.

1. Fix the redirect loop between the frontend and the API.
2. Connect the asset screen to real data, then projects and comments.
3. Add project members. Today a project is visible only to its owner, and comments are not yet restricted by project.
4. Generate real thumbnails on upload, then move on to rendering, task tracking and AI.
