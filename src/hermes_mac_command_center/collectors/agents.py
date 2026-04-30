from __future__ import annotations

from typing import Any, Callable, Iterable

try:
    import psutil
except Exception:  # pragma: no cover
    psutil = None  # type: ignore

KEYWORDS = ("hermes", "agent", "uvicorn", "fastapi")


def _default_process_iter(attrs: list[str]) -> Iterable[Any]:
    if psutil is None:
        return []
    return psutil.process_iter(attrs)


def discover_agents(process_iter: Callable[[list[str]], Iterable[Any]] | None = None) -> list[dict[str, Any]]:
    iterator = process_iter or _default_process_iter
    agents: list[dict[str, Any]] = []
    for proc in iterator(["pid", "name", "cmdline", "username", "status", "create_time"]):
        try:
            info = proc.info if hasattr(proc, "info") else proc
            cmdline = info.get("cmdline") or []
            text = " ".join(str(p) for p in cmdline).lower()
            name = str(info.get("name") or "").lower()
        except Exception:
            continue
        if "hermes-mac-command-center" in text:
            kind = "command-center"
        elif "hermes" in text or "hermes" in name:
            kind = "hermes"
        elif ("python" in name or "python" in text) and any(k in text for k in KEYWORDS):
            kind = "python-agent"
        else:
            continue
        agents.append({
            "pid": info.get("pid"),
            "name": info.get("name"),
            "cmdline": cmdline,
            "username": info.get("username"),
            "status": info.get("status"),
            "create_time": info.get("create_time"),
            "kind": kind,
        })
    return agents
