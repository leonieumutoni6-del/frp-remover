#!/data/data/com.termux/files/usr/bin/bash
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install .
echo "✅ Installed. Run: frp-remover --detect --dry-run"
