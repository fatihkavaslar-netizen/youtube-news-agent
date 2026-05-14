#!/usr/bin/env bash
# YouTube News Agent - Linux / macOS runner
# Mirrors run_daily.bat (Windows)

set -e

cd "$(dirname "$0")"

# Is venv present?
if [ ! -f "venv/bin/activate" ]; then
    echo "ERROR: venv not found. Run ./install.sh first."
    exit 1
fi

# Is venv usable? (it may have been copied from another machine)
VENV_OK=0
if [ -f "venv/pyvenv.cfg" ]; then
    HOME_PATH=$(awk -F'= *' '/^home/{print $2; exit}' venv/pyvenv.cfg)
    if [ -n "$HOME_PATH" ] && { [ -x "$HOME_PATH/python3" ] || [ -x "$HOME_PATH/python" ]; }; then
        VENV_OK=1
    fi
fi

if [ "$VENV_OK" -eq 0 ]; then
    echo "venv looks broken or was copied from another machine."
    echo "Please re-run ./install.sh and try again."
    exit 1
fi

# Is config.yaml present?
if [ ! -f "config.yaml" ]; then
    echo "ERROR: config.yaml not found. Run ./install.sh first and edit config.yaml."
    exit 1
fi

# shellcheck disable=SC1091
source venv/bin/activate

# Forward all CLI args (e.g. --check, --version, --help)
python main.py "$@"
