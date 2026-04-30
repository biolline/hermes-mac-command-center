#!/usr/bin/env bash
set -euo pipefail
LABEL="${1:-com.nous.hermes-mac-command-center}"
DEST="$HOME/Library/LaunchAgents/${LABEL}.plist"
launchctl stop "$LABEL" >/dev/null 2>&1 || true
launchctl unload "$DEST" >/dev/null 2>&1 || true
rm -f "$DEST"
echo "Uninstalled $LABEL"
