#!/usr/bin/env bash
# YouTube News Agent - Linux / macOS installer
# Mirrors install.bat (Windows)

set -e

cd "$(dirname "$0")"

echo "============================================"
echo "  YouTube News Agent - Automated Installer"
echo "============================================"
echo
echo "Working directory: $(pwd)"
echo

# ---- 1. Python check ----
echo "[1/4] Checking Python..."

if command -v python3 >/dev/null 2>&1; then
    PY=python3
elif command -v python >/dev/null 2>&1; then
    PY=python
else
    echo
    echo "ERROR: Python not found."
    echo "  Linux:  sudo apt install python3 python3-venv  (or distro equivalent)"
    echo "  macOS:  brew install python@3.12"
    echo
    exit 1
fi

PYVER=$($PY --version 2>&1)
echo "  Found: $PYVER"

if ! $PY -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"; then
    echo
    echo "ERROR: Python 3.10 or newer is required. Detected: $PYVER"
    exit 1
fi
echo "  [OK]"
echo

# ---- 2. Virtual environment ----
echo "[2/4] Preparing virtual environment..."

if [ -d "venv" ]; then
    echo "  Removing previous venv..."
    rm -rf venv
fi

$PY -m venv venv

if [ ! -f "venv/bin/activate" ]; then
    echo "ERROR: Failed to create virtual environment."
    exit 1
fi
echo "  [OK]"
echo

# ---- 3. Install packages ----
echo "[3/4] Installing Python packages..."
echo "  (this may take a few minutes; an internet connection is required)"
echo

# shellcheck disable=SC1091
source venv/bin/activate

pip install --upgrade pip wheel setuptools >/dev/null 2>&1

# pip-system-certs: helps with corporate proxy / MITM SSL setups.
# Harmless when not needed.
echo "  Installing SSL trust helper (pip-system-certs)..."
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org pip-system-certs >/dev/null 2>&1 || true

if ! pip install -r requirements.txt; then
    echo
    echo "First attempt failed; retrying with --no-build-isolation..."
    pip install -r requirements.txt --no-build-isolation
fi

echo
echo "  [OK]"
echo

# ---- 4. Configuration ----
echo "[4/4] Checking configuration files..."

if [ ! -f "config.yaml" ]; then
    if [ -f "config.example.yaml" ]; then
        cp config.example.yaml config.yaml
        echo "  config.yaml created (copied from example)"
        echo "  !! Please edit config.yaml and add your API keys !!"
    else
        echo "  WARNING: config.example.yaml not found."
    fi
else
    echo "  config.yaml [OK]"
fi

mkdir -p output
echo "  output directory [OK]"

echo
echo "============================================"
echo "  INSTALLATION COMPLETE"
echo "============================================"
echo
echo "  Next steps:"
echo "    1. Edit config.yaml in a text editor"
echo "    2. Add your Gemini and Telegram API keys"
echo "    3. Add the YouTube channels you want to follow"
echo "    4. Test with:  ./run.sh --check"
echo "    5. Run a real cycle: ./run.sh"
echo "    6. Schedule via cron / launchd / systemd timer (see README.md)"
echo
