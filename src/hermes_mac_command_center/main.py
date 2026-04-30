from __future__ import annotations

import argparse

import uvicorn

from hermes_mac_command_center.app import create_app
from hermes_mac_command_center.config import load_settings


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Hermes Mac Mini Command Center")
    parser.add_argument("--config", help="Path to YAML config", default=None)
    parser.add_argument("--host", default=None)
    parser.add_argument("--port", type=int, default=None)
    args = parser.parse_args()
    settings = load_settings(args.config)
    app = create_app(config_path=args.config)
    uvicorn.run(app, host=args.host or settings.host, port=args.port or settings.port)


if __name__ == "__main__":
    main()
