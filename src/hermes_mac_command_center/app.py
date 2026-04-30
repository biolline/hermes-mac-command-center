from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import HTMLResponse

from hermes_mac_command_center.actions import ActionRegistry
from hermes_mac_command_center.audit import AuditStore
from hermes_mac_command_center.collectors.agents import discover_agents
from hermes_mac_command_center.collectors.hermes import collect_cron, collect_hermes_status
from hermes_mac_command_center.collectors.logs import tail_logs
from hermes_mac_command_center.collectors.system import collect_system_metrics
from hermes_mac_command_center.config import Settings, load_settings

DASHBOARD_HTML = """<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hermes Mac Mini Command Center</title>
<style>body{font-family:-apple-system,BlinkMacSystemFont,sans-serif;margin:2rem;background:#0b1020;color:#eef}pre{background:#151b2f;padding:1rem;border-radius:8px;overflow:auto}.card{border:1px solid #2c365f;border-radius:12px;padding:1rem;margin:1rem 0}</style></head>
<body><h1>Hermes Mac Mini Command Center</h1><p>Local-first API dashboard stub. Refresh to inspect health.</p><div class="card"><pre id="out">Loading…</pre></div>
<script>Promise.all(['/api/health','/api/system','/api/hermes/status','/api/actions'].map(u=>fetch(u).then(r=>r.json()))).then(v=>{out.textContent=JSON.stringify({health:v[0],system:v[1],hermes:v[2],actions:v[3]},null,2)}).catch(e=>out.textContent=e)</script></body></html>"""


def create_app(data_dir: str | Path | None = None, config_path: str | Path | None = None, config_overrides: dict[str, Any] | None = None) -> FastAPI:
    overrides = dict(config_overrides or {})
    if data_dir is not None:
        overrides["data_dir"] = Path(data_dir)
    settings: Settings = load_settings(config_path, overrides)
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    audit = AuditStore(settings.data_dir / "audit.sqlite3")
    actions = ActionRegistry(settings.hermes_command, settings.action_timeout_seconds, settings.allow_trigger_cron)

    app = FastAPI(title="Hermes Mac Mini Command Center", version="0.1.0")
    app.state.settings = settings
    app.state.audit = audit
    app.state.actions = actions

    def require_action_token(authorization: str | None = Header(default=None)) -> str:
        if not settings.action_token:
            raise HTTPException(status_code=503, detail="Action token is not configured")
        expected = f"Bearer {settings.action_token}"
        if authorization != expected:
            raise HTTPException(status_code=401, detail="Missing or invalid bearer token")
        return "token-auth"

    @app.get("/", response_class=HTMLResponse)
    def dashboard() -> str:
        return DASHBOARD_HTML

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {"status": "ok", "service": "hermes-mac-command-center", "version": "0.1.0"}

    @app.get("/api/system")
    def system() -> dict[str, Any]:
        return collect_system_metrics()

    @app.get("/api/hermes/status")
    def hermes_status() -> dict[str, Any]:
        return collect_hermes_status(settings.hermes_command)

    @app.get("/api/agents")
    def agents() -> dict[str, Any]:
        return {"items": discover_agents()}

    @app.get("/api/cron")
    def cron() -> dict[str, Any]:
        return collect_cron(settings.hermes_command)

    @app.get("/api/logs")
    def logs(limit: int = 100) -> dict[str, Any]:
        return {"items": tail_logs(settings.log_paths, limit)}

    @app.get("/api/actions")
    def list_actions() -> dict[str, Any]:
        return {"items": actions.list()}

    @app.get("/api/audit")
    def audit_log(limit: int = 100) -> dict[str, Any]:
        return {"items": audit.list(limit)}

    @app.post("/api/actions/{action_id}")
    def run_action(action_id: str, request: Request, actor: str = Depends(require_action_token)) -> dict[str, Any]:
        try:
            return actions.run(action_id, audit, actor=f"{actor}:{request.client.host if request.client else 'unknown'}")
        except KeyError:
            raise HTTPException(status_code=404, detail="Unknown action")

    return app


app = create_app()
