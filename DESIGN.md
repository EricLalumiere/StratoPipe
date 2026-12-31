# StratoPipe design summary

StratoPipe is a web platform for managing motion capture data on its way into virtual production and robotics. Teams keep takes, versions, reviews and approvals in one place, so everyone knows which data is ready to use. It is a proof of concept, designed by Eric Lalumiere.

The project, version and review foundation works today. Motion capture and robotics support is the next stage and is not built yet.

## Why motion data

Film, games and robotics all need clean human motion. A humanoid robot learning from capture data has the same problems as an animated character: noisy takes, sliding feet, missing markers and skeletons that don't match. StratoPipe applies a production review process to that data before anyone animates or trains with it.

## How a take will move through StratoPipe

1. **Upload.** A motion file joins a project as a versioned asset.
2. **Check.** A background job flags jitter, foot sliding and missing data.
3. **Review.** A person plays the skeleton in the browser, comments, and approves the take or kicks it back.
4. **Retarget.** An approved take is mapped onto a humanoid robot model, within its joint limits.
5. **Export.** Approved takes leave as a dataset that records the source and version of every clip.

## Scope

| Area | What it does | Phase | State today |
|---|---|---|---|
| Accounts and projects | Log in and manage your own projects | 1. Foundation | API working |
| Versioned assets | Keep every version, with a review status | 1. Foundation | API working |
| Comments | Comment on an asset, with a live message channel | 1. Foundation | API and channel working, not yet linked |
| Motion clips | Upload a motion file and play it in the browser | 2. Motion capture | Planned |
| Quality checks | Flag jitter, foot sliding and missing data | 2. Motion capture | Planned |
| Dataset export | Package approved takes with their history | 3. Robotics | Planned |
| Retargeting | Map human motion onto a humanoid robot model | 3. Robotics | Planned |

Task tracking, geometry rendering and AI image tagging are out of scope for now.

## Architecture

StratoPipe is one Django application split into modules, not a set of separate services. The interface talks to it over HTTP, plus a WebSocket for live updates.

```mermaid
flowchart TD
    UI["Next.js frontend"]
    API["Django REST API<br/>accounts, projects, assets, versions, comments"]
    WS["Django Channels<br/>live messages"]
    DB[("Database and files")]
    R["Redis<br/>job queue and message relay"]
    W["Celery workers<br/>motion checks, retargeting, export (planned)"]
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
- **Versions are separate records.** An asset is the container. Each upload adds a numbered version with its own file, author and review status, so earlier work is never overwritten and a dataset can name the exact version it used.
- **Slow work leaves the request.** Motion checks, retargeting and export are designed as background jobs, so an upload never waits for them.
- **Light to run locally.** Redis is optional in development. Without it, jobs run inline and live messages stay in one process.

## Status and next steps

The core API works and its 14 automated tests pass. The screens exist but still show sample data, and nothing is deployed yet.

1. Fix the redirect loop between the frontend and the API.
2. Connect the asset screen to real data.
3. Add motion clips: upload one and play it in the browser.
4. Add automatic quality checks to the review step.
5. Add dataset export, then retargeting to a robot model.
6. Add project members. Today a project is visible only to its owner, and comments are not yet restricted by project.
