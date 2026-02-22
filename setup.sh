#!/usr/bin/env bash
# setup.sh — Initialise the Rube Goldberg Automator local environment.
# Usage: bash setup.sh

set -euo pipefail

echo "==> Upgrading pip..."
pip install --upgrade pip

echo "==> Installing Python dependencies..."
pip install reflex pydantic python-dotenv requests supabase-py bandit PyYAML

echo "==> Initialising Reflex project..."
reflex init

echo ""
echo "✅  Setup complete. Run 'reflex run' to start the Automator Dashboard."
