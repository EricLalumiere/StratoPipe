# StratoPipe design summary

StratoPipe is a production pipeline for film and robotics, with motion capture as its first specialty. It manages assets from the moment they are captured until they are approved for use. It is a proof of concept, designed by Eric Lalumiere.

The project, version and review foundation works today. The motion capture and robotics features are the next stage and are not built yet.

## One core, two destinations

A film crew and a robotics team need the same things from their data: know where it came from, keep every version, review it and approve it. StratoPipe does that once, for any kind of asset.

- **The core is general.** Projects, versions, reviews and comments work the same for a storyboard, a prop or a motion capture take.
- **Asset types add their own tools.** A motion clip gets a skeleton player and quality checks. Other types can gain tools later without changing the core.
- **The destination comes last.** The same approved take can go to a film shot or into a robot training dataset.

## From capture to use

1. **Acquire.** Record a capture session: who performed, which system was used, the settings, and the permission to use the data.
2. **Ingest.** Each take joins a project as a versioned asset linked to its session.
3. **Check.** A background job flags jitter, foot sliding and missing data.
4. **Review.** A person plays the skeleton in the browser, comments, and approves the take or kicks it back.
5. **Deliver.** For film, the take is assigned to a shot. For robotics, it is retargeted to a robot model and exported in a dataset that records the source of every clip.

## Scope

The robotics data path is built first. Film uses the same core, and its shot structure follows.

| Area | What it does | Phase | State today |
|---|---|---|---|
| Accounts and projects | Log in and manage your own projects | 1. Foundation | API working |
| Versioned assets | Keep every version, with a review status | 1. Foundation | API working |
| Comments | Comment on an asset, with a live message channel | 1. Foundation | API and channel working, not yet linked |
| Capture sessions | Record how, when and by whom data was captured | 2. Motion data | Planned |
| Motion clips | Upload a motion file and play it in the browser | 2. Motion data | Planned |
| Quality checks | Flag jitter, foot sliding and missing data | 2. Motion data | Planned |
| Dataset export | Package approved takes with their history | 3. Robotics delivery | Planned |
| Retargeting | Map human motion onto a humanoid robot model | 3. Robotics delivery | Planned |
| Film structure | Organize assets by scene, sequence and shot, with tasks | 4. Film delivery | Screens with sample data |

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
- **Specialties sit on top of the core.** Motion capture is added as an asset type with its own checks and viewer, so the pipeline stays useful for film.
- **Versions are separate records.** An asset is the container. Each upload adds a numbered version with its own file, author and review status, so earlier work is never overwritten and a dataset can name the exact version it used.
- **Slow work leaves the request.** Motion checks, retargeting and export are designed as background jobs, so an upload never waits for them.
- **Light to run locally.** Redis is optional in development. Without it, jobs run inline and live messages stay in one process.

## Status and next steps

The core API works and its 14 automated tests pass. The screens exist but still show sample data, and nothing is deployed yet.

1. Fix the redirect loop between the frontend and the API.
2. Connect the asset screen to real data.
3. Add capture sessions and motion clips, with playback in the browser.
4. Add automatic quality checks to the review step.
5. Add dataset export, then retargeting to a robot model.
6. Connect the film screens for scenes, sequences and shots.
7. Add project members. Today a project is visible only to its owner, and comments are not yet restricted by project.
