#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
exec python tools/build_release_artifact.py "$@"
