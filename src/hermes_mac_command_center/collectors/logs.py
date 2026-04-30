from __future__ import annotations

from pathlib import Path

from hermes_mac_command_center.redaction import redact_secrets


def tail_logs(paths: list[Path], limit: int = 100) -> list[dict[str, str]]:
    limit = max(1, min(limit, 1000))
    entries: list[dict[str, str]] = []
    for path in paths:
        if not path.exists():
            continue
        try:
            lines = path.read_text(errors="replace").splitlines()[-limit:]
        except Exception as exc:
            entries.append({"source": str(path), "line": f"[log read error] {exc}"})
            continue
        entries.extend({"source": str(path), "line": redact_secrets(line)} for line in lines)
    return entries[-limit:]
