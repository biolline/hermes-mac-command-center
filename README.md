# Hermes Mac Mini Command Center

Local-first FastAPI MVP for monitoring and safely operating a Mac mini running Hermes Agent.

## Features

- Dashboard-ready JSON API:
  - `GET /api/health`
  - `GET /api/system`
  - `GET /api/hermes/status`
  - `GET /api/agents`
  - `GET /api/cron`
  - `GET /api/logs?limit=100`
  - `GET /api/actions`
  - `GET /api/audit`
  - `POST /api/actions/{action_id}`
- System metrics via `psutil`: uptime, CPU, memory, disk, network, temperature/fan if available. Battery is intentionally omitted for Mac mini usage.
- Safe Hermes CLI wrappers with graceful degraded state when `hermes` is unavailable.
- Process discovery for Hermes/Python agent processes.
- Log tailing with secret redaction.
- Allowlisted action registry: `restart_gateway`, `run_doctor`, and disabled-by-default `trigger_cron` placeholder.
- Bearer token auth for mutating endpoints.
- SQLite audit log for actions.
- Minimal static dashboard at `/`.
- Telegram formatter helpers for concise mobile summaries.

## Quick start

```bash
cd /Users/a4nn_adm/github-projects/hermes-mac-command-center
python3.11 -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
cp config.example.yaml config.yaml
export HERMES_MCC_ACTION_TOKEN='change-me-long-random-token'
hermes-mac-command-center --config config.yaml
```

Open http://127.0.0.1:8765/.

## Action auth

Read-only endpoints are local-friendly and unauthenticated. Mutating action calls require:

```bash
curl -X POST http://127.0.0.1:8765/api/actions/run_doctor \
  -H "Authorization: Bearer $HERMES_MCC_ACTION_TOKEN"
```

## Development

```bash
python3.11 -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
pytest
```

## Launchd

1. Edit `examples/com.nous.hermes-mac-command-center.plist` paths and token.
2. Install with:

```bash
./scripts/install_launchd.sh examples/com.nous.hermes-mac-command-center.plist
```

Uninstall:

```bash
./scripts/uninstall_launchd.sh com.nous.hermes-mac-command-center
```

## Configuration

See `config.example.yaml`. Environment variable `HERMES_MCC_ACTION_TOKEN` overrides `action_token` from YAML and is preferred for secrets.
