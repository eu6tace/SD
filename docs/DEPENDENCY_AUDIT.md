# Dependency and license audit — 2027-01-02

## Scope and evidence

This is an initial source-manifest audit, not a complete Software Bill of Materials (SBOM). It was performed against `main` at `efddaacaba28ef30568a90df9e10025af1da123d`.

## Frontend direct dependencies

Source: `frontend/package.json`.

| Package | Manifest constraint | Registry license evidence | Audit status |
|---|---:|---|---|
| `@vitejs/plugin-react` | `latest` | MIT | Direct package license identified; exact resolved version is not pinned |
| `vite` | `latest` | Not independently verified in this pass | Pending |
| `typescript` | `latest` | Not independently verified in this pass | Pending |
| `react` | `latest` | MIT | Direct package license identified; exact resolved version is not pinned |
| `react-dom` | `latest` | MIT | Direct package license identified; exact resolved version is not pinned |
| `recharts` | `latest` | Not independently verified in this pass | Pending |
| `@types/react` | `latest` | MIT | Direct package license identified; exact resolved version is not pinned |
| `@types/react-dom` | `latest` | MIT | Direct package license identified; exact resolved version is not pinned |

The repository has no `frontend/package-lock.json`. CI currently runs `npm install`, so transitive dependency versions are not reproducibly fixed. Do not treat this table as a complete license clearance.

## Backend direct dependencies

Source: `backend/requirements.txt`. The manifest uses compatible version ranges rather than an exact lock. Direct requirements are aiogram, FastAPI, uvicorn, SQLAlchemy, asyncpg, pydantic-settings, python-dotenv, pytest, httpx and Alembic. Exact installed versions, transitive packages, hashes and license texts have not yet been inventoried.

## Repository-level findings

- No root `LICENSE` file is present (GitHub contents lookup returned 404).
- No frontend npm lockfile is present.
- Python dependency installation is based on ranges in `backend/requirements.txt`; there is no hash-locked requirements export in the repository.
- The complete transitive license inventory remains pending until dependency resolution is frozen.

## Required completion work

1. Pin compatible direct frontend versions and generate `package-lock.json` with npm.
2. Change CI and the frontend Docker/dev install to `npm ci`.
3. Produce a complete dependency/license report from the resolved npm tree and Python environment, including transitive dependencies and license identifiers.
4. Decide and document the project's own license separately; do not infer one from dependency licenses.
5. Pin backend dependencies or add a reproducible constraints/lock workflow with hashes, then verify clean installs.

## Verification note

The GitHub Actions run 110 for commit `efddaacaba28ef30568a90df9e10025af1da123d` passed Backend tests, Frontend build and PostgreSQL migrations/integration tests. This confirms the current CI state, not reproducible dependency installation.
