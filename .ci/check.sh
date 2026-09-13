#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
project_root=$(pwd)
cd "$project_root/."
python -m pip install -e ".[dev]"
cd "$project_root/."
python -m pytest -q
