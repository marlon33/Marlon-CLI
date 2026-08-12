#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${MARLON_CLI_HOME:-$HOME/.local/share/marlon-cli}/venv"
BIN_DIR="${MARLON_CLI_BIN_DIR:-$HOME/.local/bin}"
ALIAS_NAME="${MARLON_CLI_ALIAS:-marlon}"

usage() {
  cat <<'EOF'
Instala o Marlon CLI no usuário atual.

Uso:
  ./install.sh [--alias NOME]

Opções:
  --alias NOME   Define o comando usado no terminal (padrão: marlon).
  -h, --help     Exibe esta ajuda.

Exemplos:
  ./install.sh
  ./install.sh --alias mc
  MARLON_CLI_ALIAS=syskit ./install.sh
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --alias)
      [[ $# -ge 2 ]] || { echo "Informe um nome após --alias." >&2; exit 1; }
      ALIAS_NAME="$2"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Opção desconhecida: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

if [[ ! "$ALIAS_NAME" =~ ^[a-zA-Z][a-zA-Z0-9_-]*$ ]]; then
  echo "Alias inválido: use letras, números, hífen ou sublinhado e comece com uma letra." >&2
  exit 1
fi

LAUNCHER="$BIN_DIR/$ALIAS_NAME"

command -v python3 >/dev/null 2>&1 || { echo "Python 3 não foi encontrado."; exit 1; }
python3 -m venv --help >/dev/null 2>&1 || { echo "O módulo python3-venv não está disponível."; exit 1; }

mkdir -p "$BIN_DIR" "$(dirname "$VENV_DIR")"
python3 -m venv "$VENV_DIR"
"$VENV_DIR/bin/python" -m pip install --upgrade pip
"$VENV_DIR/bin/pip" install -r "$PROJECT_DIR/requirements.txt"

cat > "$LAUNCHER" <<EOF
#!/usr/bin/env bash
MARLON_CLI_COMMAND_NAME="$ALIAS_NAME" exec "$VENV_DIR/bin/python" "$PROJECT_DIR/marlon.py" "\$@"
EOF
chmod +x "$LAUNCHER"

if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
  SHELL_RC="$HOME/.bashrc"
  [[ "${SHELL:-}" == *"zsh"* ]] && SHELL_RC="$HOME/.zshrc"
  {
    echo
    echo '# Marlon CLI'
    echo 'export PATH="$HOME/.local/bin:$PATH"'
  } >> "$SHELL_RC"
  echo "PATH adicionado em $SHELL_RC"
fi

echo
echo "Instalação concluída."
echo "Comando instalado: $ALIAS_NAME"
echo "Execute: $ALIAS_NAME --help"
