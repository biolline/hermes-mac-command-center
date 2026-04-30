from __future__ import annotations

from typing import Any


def _pct(value: Any) -> str:
    try:
        return f"{float(value):.0f}%"
    except Exception:
        return "n/a"


def format_health_summary(health: dict[str, Any], system: dict[str, Any], hermes: dict[str, Any] | None = None) -> str:
    disk = system.get("disk", {}) or {}
    root = disk.get("/") or next(iter(disk.values()), {}) if isinstance(disk, dict) else {}
    lines = [
        "**Hermes Mac Mini**",
        f"Status: `{health.get('status', 'unknown')}`",
        f"CPU: {_pct((system.get('cpu') or {}).get('percent'))} · Memory: {_pct((system.get('memory') or {}).get('percent'))} · Disk: {_pct(root.get('percent') if isinstance(root, dict) else None)}",
    ]
    if hermes:
        lines.append(f"Hermes: `{hermes.get('state', 'unknown')}`")
    return "\n".join(lines)


def format_action_result(result: dict[str, Any]) -> str:
    return f"**Action `{result.get('action_id')}`**: `{result.get('status')}`\n{str(result.get('output', ''))[:500]}"
