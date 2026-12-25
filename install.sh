#!/data/data/com.termux/files/usr/bin/bash
set -e
cd "$(dirname "$0")"

echo "==> Installing frp-remover"
python3 -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install .

echo "==> Setting up MTKClient"
MTK_DIR="$HOME/my-new-project/MTKClient-NoRoot-Termux"
if [ ! -f "$MTK_DIR/mtk.py" ]; then
  mkdir -p "$HOME/my-new-project"
  git clone https://github.com/sameenataj427-collab/MTKClient-NoRoot-Termux "$MTK_DIR"
fi

if [ ! -x "$HOME/.venv/bin/python3" ]; then
  python3 -m venv "$HOME/.venv"
fi
"$HOME/.venv/bin/pip" install --upgrade pip
"$HOME/.venv/bin/pip" install --force-reinstall "$MTK_DIR"

echo "==> Writing mtk wrapper"
mkdir -p "$HOME/.venv/bin"
cat > "$HOME/.venv/bin/mtk" << "MTKEOF"
#!/data/data/com.termux/files/usr/bin/bash
cd "$HOME/my-new-project/MTKClient-NoRoot-Termux"
exec "$HOME/.venv/bin/python3" mtk.py "$@"
MTKEOF
chmod +x "$HOME/.venv/bin/mtk"

echo "==> Adding PATH entries to ~/.bashrc"
grep -q "mynewprojectPATHFIX" "$HOME/.bashrc" 2>/dev/null || printf "\n# mynewprojectPATHFIX\nexport PATH=\"\$HOME/.venv/bin:\$PATH\"\n" >> "$HOME/.bashrc"
VENV_BIN="$(pwd)/.venv/bin"
grep -q "frpremoverPATHFIX" "$HOME/.bashrc" 2>/dev/null || printf "\n# frpremoverPATHFIX\nexport PATH=\"%s:\$PATH\"\n" "$VENV_BIN" >> "$HOME/.bashrc"

echo ""
echo "✅ Installed."
echo "Run: source ~/.bashrc && frp-remover --detect --dry-run"
