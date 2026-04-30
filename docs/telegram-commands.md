# Telegram Commands

This MVP does not include a live Telegram bot. It includes formatter functions that can be reused by Hermes Gateway, a bot adapter, or scheduled summaries.

## Suggested commands

- `/mcc_status` — call `GET /api/health`, `GET /api/system`, and `GET /api/hermes/status`; render with `format_health_summary`.
- `/mcc_agents` — call `GET /api/agents` and list active Hermes/Python agent processes.
- `/mcc_cron` — call `GET /api/cron` and summarize enabled jobs.
- `/mcc_logs` — call `GET /api/logs?limit=20` for a redacted mobile log tail.
- `/mcc_doctor` — call `POST /api/actions/run_doctor` with bearer token.
- `/mcc_restart_gateway` — call `POST /api/actions/restart_gateway` with bearer token.

## Mobile summary shape

```text
**Hermes Mac Mini**
Status: `ok`
CPU: 12% · Memory: 34% · Disk: 56%
Hermes: `ok`
```

## Safety notes

Do not place the action token in public Telegram chats. If using Hermes Gateway, store the token in Hermes config or environment and restrict command access to approved users/chats.
