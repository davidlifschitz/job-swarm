# Job Swarm

Local-first job catalog and resume matching for curated technical roles. A Python backend (FastAPI) and a macOS SwiftUI app share the same `/api/v1` surface. The GitHub repository is `job-swarm`; the Python package, CLI, and Homebrew cask are still named `ml-job-swarm`.

## Overview

This rebuild starts from the V1 foundation:

- curated company catalog and public career sources
- resume/profile extraction with explicit consent boundaries
- rules-first filtering before LLM fit review
- local SQLite persistence
- grouped company-first job results
- admin visibility for source friction
- **macOS native app** (SwiftUI) with the same Python backend

## Architecture

```text
macOS SwiftUI app (macos/MLJobSwarm) ─┐
Web UI (local, uvicorn)              ─┼─►  Python backend (ml_job_swarm)  ─►  SQLite (default) or Postgres (hosted)
CLI (`ml-job-swarm`)                 ─┘            │
                                                   ├─ public ATS adapters
                                                   └─ optional OpenRouter LLM (disabled without OPENROUTER_API_KEY)
```

Keys entered in the macOS app are stored in Keychain. See [Privacy and what stays local](#privacy-and-what-stays-local).

## Setup and usage

- **macOS app:** see [Install ML Job Swarm (macOS)](#install-ml-job-swarm-macos).
- **Web (local):** `uv sync`, then follow [Run Locally (web)](#run-locally-web).
- **Hosted (Tier 2):** see [Deployment Status](#deployment-status).

## Tests and CI

```bash
uv run pytest
```

GitHub Actions workflows in `.github/workflows/`: `ci.yml` (CI), `cloud-parity.yml` (Cloud Parity), `nightly-browser-e2e.yml` (browser e2e, also on pull requests), `nightly-seed-audit.yml` (nightly seed audit), and `release-macos.yml` (macOS release). See [Development](#development) for the test commands.

## Install ML Job Swarm (macOS)

Prebuilt app for **Apple Silicon, macOS 14+**.

All releases: [GitHub Releases](https://github.com/davidlifschitz/job-swarm/releases)

### Homebrew (recommended)

Requires [Homebrew](https://brew.sh).

```bash
brew tap davidlifschitz/job-swarm https://github.com/davidlifschitz/job-swarm
brew trust davidlifschitz/job-swarm
brew install --cask ml-job-swarm
```

Upgrade later with `brew upgrade --cask ml-job-swarm`.

Optional: submit the cask to [homebrew-cask](https://github.com/Homebrew/homebrew-cask) so users can run `brew install --cask ml-job-swarm` without adding a tap.

### Terminal installer (fallback)

This build is **not Apple-notarized**. Browser downloads may trigger Gatekeeper; the installer clears quarantine and re-signs the app.

**1. Download** the `.tar.gz` to `~/Downloads`:

```bash
curl -L -o ~/Downloads/MLJobSwarm-0.2.1-macos-arm64.tar.gz \
  https://github.com/davidlifschitz/job-swarm/releases/download/v0.2.1/MLJobSwarm-0.2.1-macos-arm64.tar.gz
```

**2. Run the installer** (pick one):

*No git clone needed:*

```bash
curl -fsSL -o /tmp/install-mljobswarm.sh \
  https://raw.githubusercontent.com/davidlifschitz/job-swarm/main/scripts/install-macos-release.sh

bash /tmp/install-mljobswarm.sh ~/Downloads/MLJobSwarm-0.2.1-macos-arm64.tar.gz
```

*If you already cloned this repo:*

```bash
./scripts/install-macos-release.sh ~/Downloads/MLJobSwarm-0.2.1-macos-arm64.tar.gz
```

The installer extracts the archive, copies to `~/Applications/MLJobSwarm.app`, clears quarantine, re-signs the app, and launches it.

**3. Launch later** from Applications or Spotlight (`ML Job Swarm`).

### If the app itself is blocked on launch

```bash
xattr -cr ~/Applications/MLJobSwarm.app
codesign --force --deep --sign - ~/Applications/MLJobSwarm.app
open ~/Applications/MLJobSwarm.app
```

Or right-click the app → **Open** → **Open**. You may also see **System Settings → Privacy & Security → Open Anyway** after the first blocked attempt.

### Avoid Gatekeeper entirely

Build locally (no browser quarantine):

```bash
uv sync
chmod +x scripts/build-macos-app.sh
./scripts/build-macos-app.sh
open ~/Applications/MLJobSwarm.app
```

The release artifact bundles its own Python virtualenv. [uv](https://docs.astral.sh/uv/) is only required when building from source.

**Maintainers:** Tier 1 distribution is complete — see [docs/tier1-macos-release.md](docs/tier1-macos-release.md) and [docs/product-tiers.md](docs/product-tiers.md). Tag `v*.*.*` on `main` to publish a new macOS release and bump the Homebrew cask.

## Run Locally (web)

```bash
uv sync
ML_JOB_SWARM_DB_PATH=jobs.db \
ML_JOB_SWARM_SEED_COMPANIES=data/seed_companies.json \
uv run --with uvicorn uvicorn 'ml_job_swarm.app:create_app_from_env' --factory --host 127.0.0.1 --port 8765
```

Then open:

- `http://127.0.0.1:8765/onboarding`
- `http://127.0.0.1:8765/dashboard`
- `http://127.0.0.1:8765/connections`
- `http://127.0.0.1:8765/admin/sources`

## macOS app (SwiftUI)

Native desktop shell in `macos/MLJobSwarm`. It launches the bundled Python backend locally and talks to `/api/v1/*`.

Install from a GitHub release: see **Install ML Job Swarm (macOS)** above.

`./scripts/run-macos-app.sh` is for terminal dev only (not installed to Applications).

See `macos/README.md` for architecture, LLM settings, and snapshot testing.

### macOS features (v0.2.1)

- Dashboard with referral network, filter chips, and careers refresh
- LinkedIn connections import and catalog matching
- LLM settings with Keychain storage, live usage dashboard, and optional legacy `.env` one-time import (local only)
- Source health with refresh-all
- Saved jobs, job detail, onboarding, and admin source health

The runtime app uses a persistent SQLite database at `~/Library/Application Support/MLJobSwarm/jobs.db` and idempotently imports the reviewed seed company catalog.

## Privacy and what stays local

**Never committed to this repository:**

- `.env` files and API keys (`OPENROUTER_API_KEY`, Telegram tokens, etc.)
- `jobs.db` or any user SQLite database
- LinkedIn export CSVs with real contacts (tests use fictional fixture names only)
- macOS Keychain entries or `~/Library/Application Support/MLJobSwarm/` runtime data
- Resume files uploaded through onboarding

**Local-only by design:**

- OpenRouter API keys in the macOS app are stored in Keychain and injected into the bundled backend process on your machine
- LLM audit metadata stores request hashes, not raw resume text or prompts

Before contributing, run `git status` and confirm you are not staging `.env`, `jobs.db`, `macos/dist/`, or personal exports.

## Deployment Status

**Tier 2 (hosted web):** deploy to Railway with Supabase Auth — see [docs/tier2-hosted-web.md](docs/tier2-hosted-web.md). Copy env vars from `.env.hosted.example`.

Locally the app reports `Deployment: Local development` until `ML_JOB_SWARM_PUBLIC_URL`, `PUBLIC_URL`, or a provider hostname (`RAILWAY_PUBLIC_DOMAIN`, etc.) is set.

Seeded company/source rows are real local catalog data for development and
first-run testing. They are not presented as production job results until source
refresh and match review have run.

## V1 Flow

1. Upload a PDF or DOCX resume.
2. The local parser extracts sections and keywords.
3. Low-confidence parses show a consent prompt before any configured vision
   fallback provider can receive resume-derived content.
4. Answer the fixed preference questions for role, level, location, work mode,
   and company stage.
5. Results are grouped by company. Mismatch-risk jobs are hidden under each
   company by default.
6. Admin source health shows friction events, source status, and safe exports.

OpenRouter calls are behind strict schemas and are mocked in tests. LLM metadata
stores request hashes and input references, not raw private prompts, raw resume
text, cookies, or browser profiles.

## Runtime LLM Configuration

The web app configures real OpenRouter clients only when `OPENROUTER_API_KEY` is
present. Without it, LLM-triggering routes keep returning the existing disabled
client responses.

On macOS, configure the key in **LLM settings** inside the app (stored in Keychain).

Optional environment variables:

- `OPENROUTER_BASE_URL`
- `OPENROUTER_FIT_MODEL`
- `OPENROUTER_RESUME_REWRITE_MODEL`
- `OPENROUTER_VISION_MODEL`
- `OPENROUTER_HTTP_REFERER`
- `OPENROUTER_APP_TITLE`

The default model is `openrouter/auto`; set per-feature model variables when you
want tighter cost, latency, or modality control.

## Development

Product readiness tracking lives in
`docs/superpowers/e2e-product-readiness.md`; active and completed implementation
plans are indexed in `docs/superpowers/plans/README.md`.

```bash
uv run pytest
uv run pytest tests/test_api_v1.py tests/test_api_v1_llm.py tests/test_routes_connections.py -q
```

Cron-friendly public ATS refresh:

```bash
uv run ml-job-swarm refresh --public-ats --db jobs.db --seed data/seed_companies.json
```

On hosted Postgres (`DATABASE_URL`), use the same CLI against the remote database
for cron refresh; catalog import from legacy SQLite (`import_job_catalog`) is
SQLite-only and returns `postgres_unsupported` on Postgres backends.

Public refresh uses reviewed seed sources, source-policy checks, and the built-in
public ATS adapters. Unsupported reviewed source types are skipped and reported
as `sources_skipped`. If a supported source fails, returns suspicious-empty
results, or is blocked by policy, the command records source friction and exits
nonzero so a cron runner can alert on catalog drift.

Matching and fit review run through `/api/v1/dashboard/find-matches`,
`/api/v1/dashboard/review-jobs`, and the macOS app's equivalent actions. Fit review
uses resilient per-job batching: partial LLM failures surface `failures` and
sanitized `failure_messages` without aborting the whole run.

Deterministic fixture refresh for tests and local development:

```bash
uv run ml-job-swarm refresh --db jobs.db --seed data/seed_companies.json --fixture-dir tests/fixtures
```

Fixture refresh skips reviewed source types that do not have a matching
`<source_type>_jobs.json` file and reports `sources_skipped`.

Deterministic browser regression (also runs on pull requests):

```bash
uv run --with playwright python -m playwright install --with-deps chromium
uv run --with playwright pytest -q tests/test_browser_e2e.py
```

This exercises the real browser, routes, Greenhouse parser, bounded reader,
database, save decision, and packet preparation. Only outbound ATS HTTP is
replaced with a valid 400-job board larger than 5 MiB. Ordinary `uv run pytest`
skips this test when Playwright is absent; the browser workflow installs it.

Live no-credentials browser smoke against a temporary DB and one public
Anthropic Greenhouse seed:

```bash
uv run --with uvicorn --with playwright python scripts/live_e2e_smoke.py
```

The smoke uploads a generated DOCX resume, creates a target profile, refreshes
public source data, saves a no-LLM job, and prepares a local manual-submit
packet. It prints progress and the artifact directory to stderr, writes
screenshots plus `uvicorn.log` to that directory, and never submits an external
application.

The nightly/dispatch workflow retains this live check as a separate step;
pull requests run the deterministic check without depending on a public service.
A live-only failure needs inspection of `browser.db` (`ingestion_runs.error`
and `source_friction_events`) and `uvicorn.log` before attribution to an outage.
Run [39591693867](https://github.com/davidlifschitz/job-swarm/actions/runs/39591693867)
failed because a valid Greenhouse full-content listing exceeded the generic
5 MiB response cap introduced in
[`c057428`](https://github.com/davidlifschitz/job-swarm/commit/c0574282cdc5fee7c294613b652eea5d3be42e29).
[Greenhouse documents full-content bulk listings](https://docs.greenhouse.io/job-board.html#list-jobs).
Greenhouse bulk listings now have a
32 MiB cap; other fetches retain 5 MiB. Neither failed refreshes nor their strict
browser assertions are suppressed. Larger boards can still reach the new bound.

V1 does not scrape LinkedIn or Indeed, bypass CAPTCHA/login flows, use hidden
browser sessions, or submit applications. The macOS app uses HTTP adapters for
public careers pages and ATS APIs; browser automation exists only under `Legacy/`.
