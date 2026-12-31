# StratoPipe detailed design

Working reference, updated December 2026 to match the code. For a short overview, read [DESIGN.md](../../DESIGN.md).

This replaces the [original 44-page design from March 2025](original-design-2025-03.pdf). [What changed since the original](#12-what-changed-since-the-original) lists the differences.

1. [Phases](#1-phases)
2. [Requirements and state](#2-requirements-and-state)
3. [Code layout](#3-code-layout)
4. [Data model](#4-data-model)
5. [API](#5-api)
6. [Upload and versioning](#6-upload-and-versioning)
7. [Live updates](#7-live-updates)
8. [Background jobs](#8-background-jobs)
9. [Frontend](#9-frontend)
10. [Security](#10-security)
11. [Running, testing and deploying](#11-running-testing-and-deploying)
12. [What changed since the original](#12-what-changed-since-the-original)
13. [Motion capture and robotics plan](#13-motion-capture-and-robotics-plan)

## 1. Phases

1. **Foundation:** accounts, projects, assets and comments, working from the screen to the database.
2. **Motion data:** capture sessions, motion clips, browser playback and automatic quality checks.
3. **Robotics delivery:** dataset export, then retargeting to a humanoid robot model.
4. **Film delivery:** scenes, sequences, shots and tasks.

Each phase starts once the one before it works end to end.

The core stays general. Projects, versions, reviews and comments must never depend on motion data, so a film team can use StratoPipe without it. Anything specific to one kind of asset belongs to that asset type.

Geometry rendering and AI image tagging are out of scope for now; their placeholder jobs remain in the code.

## 2. Requirements and state

"API" means the backend does it but no screen uses it yet.

| Area | Requirement | State |
|---|---|---|
| Accounts | Register with username, email and password | API |
| | Log in | API |
| | Reset a password | API; email prints to the console in development |
| | Update your profile | API |
| Projects | Create, list, view, update and delete your own | API |
| | Share a project with other members | Not started |
| Assets | Upload a file to a project | API |
| | Version history with review status | API |
| | Type: image, video, document or geometry | API |
| | Download a file | Partial: image files stored on the asset only, not on versions |
| | Delete an asset | Not started |
| | Browse by category | Not started |
| Comments | Comment on an asset | API |
| | Push new comments to other viewers | Not started: the channel exists, but comments do not use it |
| Capture sessions | Record performer, system, settings and permissions | Planned |
| Motion clips | Upload a motion file and play the skeleton | Planned |
| Quality checks | Flag jitter, foot sliding and missing data | Planned |
| Dataset export | Package approved takes with their history | Planned |
| Retargeting | Map a take onto a humanoid robot model | Planned |
| Film structure | Organize assets by scene, sequence and shot | Screens with sample data, no data model |
| Tasks | Create, assign, set status and due date | Data model only |
| Rendering | Render geometry on upload | Simulated, not triggered by upload |
| | Generate thumbnails | Simulated, not triggered by upload |
| AI | Classify assets | Simulated, not triggered by upload |
| | Object detection for thumbnails, image enhancement | Not started |

## 3. Code layout

| Path | Holds |
|---|---|
| `stratopipe/` | Settings, URL routing, ASGI entry point, Celery setup |
| `authentication/` | Custom user model, registration, login, password reset |
| `projects/` | Projects |
| `assets/` | Assets, uploads, simulated background jobs |
| `versions/` | Asset versions and the review status list |
| `collaboration/` | Comments and the WebSocket channel |
| `tasks/` | Production task model (not background jobs) |
| `frontend/` | Next.js interface |

## 4. Data model

```mermaid
erDiagram
    USER ||--o{ PROJECT : owns
    PROJECT ||--o{ ASSET : contains
    USER ||--o{ ASSET : owns
    ASSET ||--o{ VERSION : has
    ASSET ||--o{ COMMENT : receives
    USER ||--o{ COMMENT : writes
    PROJECT ||--o{ TASK : contains
```

| Model | Main fields |
|---|---|
| User | Django's user plus `bio` and `avatar` |
| Project | `name`, `description`, `owner`, `active` |
| Asset | `name`, `description`, `asset_type`, `project`, `owner`, `status`, and fields reserved for thumbnails, renders and AI |
| Version | `asset`, `number`, `file`, `description`, `user`, `status`; the number is unique within an asset |
| Comment | `asset`, `author`, `content`, `timestamp` |
| Task | `name`, `description`, `project`, `assigned_to`, `created_by`, `status`, `due_date` |

There are two kinds of status:

- **Asset status** tracks background processing: `pending`, `processing`, `completed`, `failed`.
- **Version status** tracks review: `placeholder`, `ready_to_start`, `work_in_progress`, `kickback`, `ready_for_review`, `approved`, `published`.

## 5. API

Every endpoint needs a logged-in session except registration, login and password reset.

| Endpoint | Methods | Does |
|---|---|---|
| `/api/auth/register/` | POST | Create an account |
| `/api/auth/register/<id>/` | GET, PUT, PATCH, DELETE | Your own account, whatever id is given |
| `/api/auth/login/` | POST | Start a session |
| `/api/auth/whoami/` | GET | Current username |
| `/api/auth/password-reset-by-username/` | POST | Send a reset email; the reply never reveals whether the user exists |
| `/api/projects/` | GET, POST | List or create your projects |
| `/api/projects/<id>/` | GET, PUT, PATCH, DELETE | One of your projects |
| `/api/assets/` | GET | Your assets; filter with `?project=<id>` |
| `/api/assets/<id>/` | GET | One asset with its versions |
| `/api/assets/upload/` | POST | Upload a file, creating the asset if needed |
| `/api/assets/<id>/version-up/` | POST | Add a version with a review status |
| `/api/assets/<id>/versions/` | GET | Version history |
| `/api/assets/<id>/image/`, `/thumbnail/` | GET | Image stored on the asset |
| `/api/assets/project-images/?project=<id>` | GET | Image assets in a project |
| `/api/collaboration/comments/` | GET, POST | List or add comments |
| `/api/collaboration/comments/<id>/` | GET, PUT, PATCH, DELETE | One comment |
| `/api/versions/statuses/` | GET | Allowed review statuses |

Tasks have no API yet.

## 6. Upload and versioning

1. The client posts `project`, `name` and `file` to `/api/assets/upload/`.
2. The backend checks that the project belongs to the user.
3. It finds the asset with that name in the project, or creates it.
4. It saves the file under `media/USER_DATA/<username>/<project>/`.
5. It records a new version with the next number.

`version-up` does the same for an existing asset, and requires a review status.

**Known gaps**

- The file lives on the version, but the image endpoints read the asset's own file field, which this upload path leaves empty.
- Two simultaneous uploads to one asset can pick the same number. The database rejects the second, and the user sees an error.

## 7. Live updates

`ws://<host>/ws/collaboration/` accepts logged-in users from allowed origins. It broadcasts each message to everyone connected.

To finish the feature:

1. Use one group per project instead of one for everybody.
2. Broadcast from the server when a comment is saved.
3. Reconnect in the browser when the connection drops.

## 8. Background jobs

`assets/tasks.py` defines `render_asset`, `generate_thumbnail` and `process_asset_ai`. Each waits a few seconds and saves placeholder data. Nothing calls them yet.

Planned flow for the first real job, a motion check:

1. Upload saves the version and queues a job.
2. The worker sets the asset to `processing`, runs the checks and saves a report.
3. The worker sets `completed` or `failed` and sends a live update.

**Error handling, when jobs are real**

- Retry temporary failures up to three times, then mark the asset `failed`.
- Do not retry an unsupported file. Tell the user straight away.
- Log every failure with the asset id.

Uploaded files are untrusted. The motion parser needs size limits and must reject malformed files.

## 9. Frontend

Next.js 15 with React 18, TypeScript and Tailwind. Routes live in `frontend/src/app/`, with the screens behind them in `frontend/src/app/screens/`.

- Screens show sample data. Only the project image lookup in `frontend/src/lib/imageUtils.ts` calls the API.
- `next.config.js` forwards `/api/...` to Django. These calls currently loop, because Next.js removes the trailing slash and Django adds it back. This is the first thing to fix.
- Twelve older files are unused and excluded in `frontend/tsconfig.json`.

## 10. Security

**In place**

- Django password hashing and validation rules, session login, CSRF protection
- Projects and assets visible only to their owner
- Comments editable and deletable only by their author or an admin
- Secret key and debug mode read from the environment, with debug off by default
- WebSocket connections checked for login and origin

**To fix before any deployment**

- Any logged-in user can read every comment, and comment on any asset. Limit both to the project once projects have members.
- Registration does not apply Django's full password rules, only a minimum of 8 characters.
- Uploads have no file type or size limits.
- Login has no rate limit.

## 11. Running, testing and deploying

Setup is in the [README](../../README.md). In development, StratoPipe uses SQLite and local files. Redis is optional.

`python manage.py test` runs 14 tests covering registration, login, project ownership, assets, comment permissions and the WebSocket. Uploads, versions and the frontend have no automated tests yet.

Nothing is deployed. A first deployment would need:

- PostgreSQL in place of SQLite
- Cloud storage for uploaded files
- Redis and one Celery worker
- HTTPS and a real email service

## 12. What changed since the original

| March 2025 design | Now |
|---|---|
| General virtual production platform | General core for film and robotics, with motion capture as the first specialty |
| Seven areas built together | Foundation, motion data, robotics delivery, then film delivery |
| Single file per asset | Numbered versions with review status |
| React app with a few components | Next.js with a screen per production area |
| Notifications sent to each user | One shared channel; per-project groups planned |
| Sample code in the document | Code lives in the repository only |
| Kubernetes, ELK, Prometheus, Grafana, load testing | Out of scope for the proof of concept |
| Formal error escalation workflow | Three retries, then mark as failed |

## 13. Motion capture and robotics plan

Nothing in this section is built yet.

### Capture sessions

A session describes one recording event. Every take links back to its session.

| Field | Why it matters |
|---|---|
| Date, place and operator | Trace a problem to the day it happened |
| Source | Optical, inertial, video or robot teleoperation |
| System and settings | Hardware, software, frame rate and calibration |
| Performer reference | A code rather than a name, to protect privacy |
| Permission and license | Shows what the data may be used for |

The first version imports files after a session. Live streaming from capture hardware is not planned yet.

### Motion clips

- Add `motion` to the asset types.
- Start with BVH, a plain text format that holds both the skeleton and the motion. FBX and C3D can follow.
- Store the frame rate, frame count, duration and joint list with each version.
- Play the skeleton in the browser, with a timeline to scrub.

### Quality checks

Each check returns a score and the frame ranges to look at. Results help the reviewer and never approve a take by themselves.

| Check | Looks for |
|---|---|
| Jitter | Sudden changes in joint acceleration |
| Foot sliding | A foot moving while it is in contact with the ground |
| Missing data | Gaps, or channels frozen for many frames |
| Joint limits | Rotations a human joint cannot reach |

Thresholds should be settings per project, because a stunt and a walk need different limits.

### Dataset export

- Include only approved versions.
- Write joint data plus a manifest listing the asset, version, frame rate, skeleton and check results for each clip.
- Give each export a number and never change it afterwards, so training results can be traced to exact data.

### Retargeting

- Start with one publicly available humanoid model.
- Map the human skeleton to the robot's joints, scale it, and respect joint limits.
- Save the result as a new asset linked to its source version.
- Run the same quality checks on the result.

### Test data

Use only public motion data whose license allows it, and record the license with each clip.

### Open questions

- Which humanoid model to support first
- Which dataset format to export
- Whether to use an existing retargeting library or write a simple one
