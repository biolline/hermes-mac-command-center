from __future__ import annotations

import shutil
import subprocess
from typing import Any, Callable

CommandRunner = Callable[..., subprocess.CompletedProcess[str]]


def _default_runner(args: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, text=True, capture_output=True, **kwargs)


def collect_hermes_status(command: str = "hermes", command_runner: CommandRunner | None = None) -> dict[str, Any]:
    runner = command_runner or _default_runner
    if command_runner is None and shutil.which(command) is None:
        return {"available": False, "state": "unavailable", "message": f"{command} CLI not found on PATH", "raw": None}
    try:
        result = runner([command, "status", "--all"], timeout=15)
    except FileNotFoundError:
        return {"available": False, "state": "unavailable", "message": f"{command} CLI not found", "raw": None}
    except subprocess.TimeoutExpired:
        return {"available": True, "state": "degraded", "message": "hermes status timed out", "raw": None}
    except Exception as exc:
        return {"available": False, "state": "degraded", "message": str(exc), "raw": None}
    raw = (result.stdout or "") + (result.stderr or "")
    if result.returncode == 0:
        return {"available": True, "state": "ok", "message": "hermes status completed", "raw": raw.strip()}
    return {"available": True, "state": "degraded", "message": f"hermes status exited {result.returncode}", "raw": raw.strip()}


def collect_cron(command: str = "hermes", command_runner: CommandRunner | None = None) -> dict[str, Any]:
    runner = command_runner or _default_runner
    if command_runner is None and shutil.which(command) is None:
        return {"available": False, "jobs": [], "message": f"{command} CLI not found on PATH", "raw": None}
    try:
        result = runner([command, "cron", "list"], timeout=15)
    except FileNotFoundError:
        return {"available": False, "jobs": [], "message": f"{command} CLI not found", "raw": None}
    except Exception as exc:
        return {"available": False, "jobs": [], "message": str(exc), "raw": None}
    raw = (result.stdout or "") + (result.stderr or "")
    jobs = [line.strip() for line in raw.splitlines() if line.strip()]
    return {"available": result.returncode == 0, "jobs": jobs, "message": "ok" if result.returncode == 0 else f"exit {result.returncode}", "raw": raw.strip()}
