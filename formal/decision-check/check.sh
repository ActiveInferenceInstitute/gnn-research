#!/bin/sh
set -eu
exec "${PYTHON:-python3.15}" -I -B "$(dirname "$0")/check.py" "$@"
