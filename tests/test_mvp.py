from pathlib import Path

from fastapi.testclient import TestClient


def test_secret_redaction_masks_common_tokens():
    from hermes_mac_command_center.redaction import redact_secrets

    text = "OPENAI_API_KEY=sk-abcdefghijklmnopqrstuvwxyz1234567890 and token=ghp_abcdefghijklmnopqrstuvwxyz123456"
    redacted = redact_secrets(text)
    assert "sk-abcdefghijklmnopqrstuvwxyz" not in redacted
    assert "ghp_abcdefghijklmnopqrstuvwxyz" not in redacted
    assert "[REDACTED" in redacted


def test_system_collector_returns_no_battery_and_core_metrics():
    from hermes_mac_command_center.collectors.system import collect_system_metrics

    data = collect_system_metrics()
    assert data["uptime_seconds"] >= 0
    assert "cpu" in data and "percent" in data["cpu"]
    assert "memory" in data and "percent" in data["memory"]
    assert "disk" in data and data["disk"]
    assert "network" in data
    assert "battery" not in data
    assert "temperature" in data
    assert "fan" in data


def test_hermes_collector_degrades_when_cli_missing():
    from hermes_mac_command_center.collectors.hermes import collect_hermes_status

    data = collect_hermes_status(command_runner=lambda *_args, **_kwargs: (_ for _ in ()).throw(FileNotFoundError()))
    assert data["state"] == "unavailable"
    assert data["available"] is False
    assert "not found" in data["message"].lower()


def test_process_discovery_filters_agents():
    from hermes_mac_command_center.collectors.agents import discover_agents

    fake = [
        {"pid": 1, "name": "Python", "cmdline": ["python", "-m", "hermes.gateway"]},
        {"pid": 2, "name": "Safari", "cmdline": ["/Applications/Safari"]},
    ]
    data = discover_agents(process_iter=lambda attrs: fake)
    assert len(data) == 1
    assert data[0]["pid"] == 1
    assert data[0]["kind"] in {"hermes", "python-agent"}


def test_telegram_summary_is_concise():
    from hermes_mac_command_center.telegram import format_health_summary

    msg = format_health_summary({"status": "ok"}, {"cpu": {"percent": 12}, "memory": {"percent": 34}, "disk": {"/": {"percent": 56}}})
    assert "Hermes Mac Mini" in msg
    assert "CPU" in msg
    assert len(msg) < 500


def test_api_read_endpoints_and_static_dashboard(tmp_path):
    from hermes_mac_command_center.app import create_app

    app = create_app(data_dir=tmp_path, config_overrides={"action_token": "secret-token"})
    client = TestClient(app)
    for path in ["/api/health", "/api/system", "/api/hermes/status", "/api/agents", "/api/cron", "/api/logs?limit=5", "/api/actions", "/api/audit"]:
        response = client.get(path)
        assert response.status_code == 200, path
    page = client.get("/")
    assert page.status_code == 200
    assert "Hermes Mac Mini Command Center" in page.text


def test_actions_require_token_and_write_audit(tmp_path):
    from hermes_mac_command_center.app import create_app

    app = create_app(data_dir=tmp_path, config_overrides={"action_token": "secret-token"})
    client = TestClient(app)

    denied = client.post("/api/actions/run_doctor")
    assert denied.status_code == 401

    accepted = client.post("/api/actions/run_doctor", headers={"Authorization": "Bearer secret-token"})
    assert accepted.status_code == 200
    payload = accepted.json()
    assert payload["action_id"] == "run_doctor"
    assert payload["status"] in {"completed", "failed", "simulated"}

    audit = client.get("/api/audit").json()["items"]
    assert any(item["action_id"] == "run_doctor" for item in audit)


def test_required_github_files_exist():
    root = Path(__file__).resolve().parents[1]
    for rel in [
        "README.md",
        "LICENSE",
        ".gitignore",
        "pyproject.toml",
        "config.example.yaml",
        "scripts/install_launchd.sh",
        "scripts/uninstall_launchd.sh",
        "examples/com.nous.hermes-mac-command-center.plist",
        "docs/architecture.md",
        "docs/security.md",
        "docs/telegram-commands.md",
    ]:
        assert (root / rel).exists(), rel
