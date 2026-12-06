#!/usr/bin/env sh
set -eu

if [ $# -ne 1 ]; then
    echo "использование: ./run.sh FILE" >&2
    exit 2
fi

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
PYTHONPATH="$SCRIPT_DIR/src" exec "${PYTHON:-python3}" -m conf_lang --input "$1"
