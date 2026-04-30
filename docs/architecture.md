# Architecture

Hermes Mac Mini Command Center is intentionally local-first and small.

## Components

- **FastAPI app**: serves `/api/*` and the minimal dashboard at `/`.
- **Collectors**:
  - `system`: psutil-based host metrics with stdlib fallbacks.
  - `hermes`: safe subprocess wrappers around `hermes status --all` and `hermes cron list`.
  - `agents`: process discovery for Hermes, Python agents, and the command center itself.
  - `logs`: bounded log tailing with redaction.
- **Actions**: allowlisted registry with a fixed set of safe operations.
- **Audit**: SQLite file under `data_dir` recording action attempts and results.
- **Telegram formatting**: pure functions for concise mobile text; no live bot token required.

## Data flow

1. Dashboard/API client requests a read endpoint.
2. Endpoint calls collectors directly and returns JSON.
3. For `POST /api/actions/{action_id}`, FastAPI validates bearer token first.
4. The action registry rejects unknown/disabled actions, runs only predeclared commands, redacts output, and records an audit row.

## Deployment

Run bound to `127.0.0.1` by default. Expose remotely only through a trusted tunnel, VPN, reverse proxy, or SSH port forward.
