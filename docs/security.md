# Security

## Local-first defaults

- The server binds to `127.0.0.1` by default.
- Read-only endpoints are unauthenticated for local dashboards.
- Mutating endpoints require `Authorization: Bearer <token>`.

## Token handling

Set the action token with `HERMES_MCC_ACTION_TOKEN`. Avoid committing `config.yaml`, `.env`, launchd plists with real tokens, or SQLite audit databases.

## Action safety

Actions are allowlisted in code. User-provided commands are never executed. MVP actions:

- `restart_gateway`: `hermes gateway restart`
- `run_doctor`: `hermes doctor`
- `trigger_cron`: represented, disabled by default

When the Hermes CLI is missing, actions return a simulated no-op result and still write an audit row.

## Redaction

Log and action output redaction masks common API keys, GitHub tokens, and generic `token=`, `secret=`, `password=`, `api_key=` forms. This is defense-in-depth, not a guarantee. Do not intentionally route secrets through logs.

## Recommended hardening

- Keep bound to localhost and access with SSH forwarding.
- Use a long random bearer token.
- Restrict file permissions on `config.yaml`, launchd plist, and `data_dir`.
- Review audit logs regularly.
- Put remote access behind TLS and additional authentication if exposed outside the machine.
