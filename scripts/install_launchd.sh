#!/usr/bin/env bash
set -euo pipefail
PLIST_SOURCE="${1:-examples/com.nous.hermes-mac-command-center.plist}"
LABEL="com.nous.hermes-mac-command-center"
DEST="$HOME/Library/LaunchAgents/${LABEL}.plist"
mkdir -p "$HOME/Library/LaunchAgents"
cp "$PLIST_SOURCE" "$DEST"
launchctl unload "$DEST" >/dev/null 2>&1 || true
launchctl load "$DEST"
launchctl start "$LABEL" || true
echo "Installed and started $LABEL from $DEST"
