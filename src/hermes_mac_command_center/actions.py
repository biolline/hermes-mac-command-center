from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from typing import Any

from hermes_mac_command_center.audit import AuditStore
from hermes_mac_command_center.redaction import redact_secrets


@dataclass(frozen=True)
class Action:
    id: str
    label: str
    description: str
    command: list[str] | None
    safe: bool = True
    enabled: bool = True


class ActionRegistry:
    def __init__(self, hermes_command: str = "hermes", timeout: int = 30, allow_trigger_cron: bool = False):
        self.hermes_command = hermes_command
        self.timeout = timeout
        self._actions = {
            "restart_gateway": Action("restart_gateway", "Restart gateway", "Run hermes gateway restart.", [hermes_command, "gateway", "restart"]),
            "run_doctor": Action("run_doctor", "Run doctor", "Run hermes doctor for diagnostics.", [hermes_command, "doctor"]),
            "trigger_cron": Action("trigger_cron", "Trigger cron", "Placeholder for safe manual cron trigger; disabled by default.", None, enabled=allow_trigger_cron),
        }

    def list(self) -> list[dict[str, Any]]:
        return [{"id": a.id, "label": a.label, "description": a.description, "safe": a.safe, "enabled": a.enabled} for a in self._actions.values()]

    def run(self, action_id: str, audit: AuditStore, actor: str | None = None) -> dict[str, Any]:
        if action_id not in self._actions:
            audit.record(action_id, "rejected", actor, "unknown action")
            raise KeyError(action_id)
        action = self._actions[action_id]
        if not action.enabled:
            audit.record(action_id, "disabled", actor, "action disabled")
            return {"action_id": action_id, "status": "disabled", "output": "Action disabled by configuration."}
        if action.command is None:
            audit.record(action_id, "simulated", actor, "no command configured")
            return {"action_id": action_id, "status": "simulated", "output": "No command configured."}
        if shutil.which(action.command[0]) is None:
            audit.record(action_id, "simulated", actor, f"{action.command[0]} unavailable")
            return {"action_id": action_id, "status": "simulated", "output": f"{action.command[0]} CLI unavailable; no-op."}
        try:
            result = subprocess.run(action.command, text=True, capture_output=True, timeout=self.timeout)
            output = redact_secrets(((result.stdout or "") + (result.stderr or "")).strip())
            status = "completed" if result.returncode == 0 else "failed"
            audit.record(action_id, status, actor, output[:1000])
            return {"action_id": action_id, "status": status, "returncode": result.returncode, "output": output}
        except Exception as exc:
            audit.record(action_id, "failed", actor, str(exc))
            return {"action_id": action_id, "status": "failed", "output": str(exc)}
