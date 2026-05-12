#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
[ -d node_modules ] && echo "yjs-sync: node_modules already installed" && exit 0
npm ci --omit=dev --silent
echo "yjs-sync: dependencies installed"
