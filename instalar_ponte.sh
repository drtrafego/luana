#!/usr/bin/env bash
# instalar_ponte.sh - liga a ponte de Telegram do agente como servico.
#
# Quando usar: o canal oficial do Telegram do Claude Code (--channels) so liga com
# login de assinatura (Pro ou Max). Se a conta e de CHAVE DE API ou gateway, ou se
# o agente roda no CODEX, quem escuta o bot e esta ponte (pasta ponte/).
#
# O que ele faz:  confere os requisitos, roda o autoteste da ponte, grava a
#                 configuracao em ~/.config/ponte-<nome>/ e cria o servico de
#                 usuario ponte-<nome>.service (um processo so, que religa sozinho).
# O que ele NAO faz: nao usa sudo, nao pede nem grava token ou chave (isso e
#                 sempre voce quem digita, no arquivo certo) e nao libera ninguem
#                 no bot (o pareamento e um comando seu, no fim).
#
# Uso (como o USUARIO DO AGENTE, sem sudo):
#   bash instalar_ponte.sh --motor claude --pasta <pasta do agente> --nome <nome>
#   bash instalar_ponte.sh --motor codex  --pasta <pasta do agente> --nome <nome>
# Opcoes: --modelo <modelo>   --transcrever "<comando> {arquivo}"   --permissoes padrao
#         --ensaio  (so roda o autoteste da ponte e sai, sem instalar nada)

set -euo pipefail

vermelho() { printf '\033[91m%s\033[0m\n' "$1"; }
verde()    { printf '\033[92m%s\033[0m\n' "$1"; }
amarelo()  { printf '\033[93m%s\033[0m\n' "$1"; }
abortar()  { vermelho "ERRO: $1"; exit 1; }

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PONTE="$AQUI/ponte"
MOTOR="" PASTA="" NOME="agente" MODELO="" TRANSCREVER="" PERMISSOES="livre" ENSAIO=0
while [ $# -gt 0 ]; do
  case "$1" in
    --motor) MOTOR="${2:-}"; shift 2 ;;
    --pasta) PASTA="${2:-}"; shift 2 ;;
    --nome) NOME="${2:-}"; shift 2 ;;
    --modelo) MODELO="${2:-}"; shift 2 ;;
    --transcrever) TRANSCREVER="${2:-}"; shift 2 ;;
    --permissoes) PERMISSOES="${2:-}"; shift 2 ;;
    --ensaio) ENSAIO=1; shift ;;
    -h|--help) sed -n '2,21p' "$0"; exit 0 ;;
    *) abortar "opcao desconhecida: $1 (veja --help)" ;;
  esac
done

command -v python3 >/dev/null 2>&1 || abortar "preciso do python3."
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' \
  || abortar "o Python desta maquina e antigo; a ponte pede 3.9 ou mais novo."
[ -f "$PONTE/ponte_telegram.py" ] || abortar "nao achei a pasta ponte/ ao lado deste script."

echo "Rodando o autoteste da ponte (Telegram e motores de mentira, nada sai da maquina)..."
PYTHONDONTWRITEBYTECODE=1 python3 "$PONTE/testar_ponte.py" || abortar "o autoteste da ponte falhou nesta maquina. Nao instalei nada."
[ "$ENSAIO" -eq 1 ] && exit 0

[ "$(id -u)" -ne 0 ] || abortar "rode como o usuario do agente, sem sudo."
case "$MOTOR" in claude|codex) ;; *) abortar "diga o motor: --motor claude  ou  --motor codex" ;; esac
[ -n "$PASTA" ] && [ -d "$PASTA" ] || abortar "diga a pasta do agente: --pasta <pasta> (ela precisa existir)."
PASTA="$(cd "$PASTA" && pwd)"
NOME="$(printf '%s' "$NOME" | tr '[:upper:]' '[:lower:]' | tr -cd 'a-z0-9-')"
[ -n "$NOME" ] || abortar "nome invalido."
BIN="$(command -v "$MOTOR" || true)"
[ -n "$BIN" ] || abortar "nao achei o comando '$MOTOR' no PATH deste usuario."
command -v systemctl >/dev/null 2>&1 || abortar "este script usa o systemd (Linux). Em outro sistema, rode a ponte na mao: veja o README."
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
[ -d "$XDG_RUNTIME_DIR" ] || abortar "a pasta $XDG_RUNTIME_DIR nao existe. Peca a quem tem sudo: sudo loginctl enable-linger $(id -un)   e rode de novo."

CANAL="${TELEGRAM_STATE_DIR:-$HOME/.claude/channels/telegram}"
if ! grep -qs '^TELEGRAM_BOT_TOKEN=.' "$CANAL/.env"; then
  vermelho "Falta o token do bot. Voce mesmo grava (eu nao pego nem mostro token):"
  cat <<TXT
  mkdir -p "$CANAL" && chmod 700 "$CANAL"
  nano "$CANAL/.env"        # uma linha:  TELEGRAM_BOT_TOKEN=<o token do BotFather>
  chmod 600 "$CANAL/.env"
Depois rode este script de novo.
TXT
  exit 1
fi

if pgrep -u "$(id -u)" -f 'claude .*--channels' >/dev/null 2>&1; then
  abortar "ha um Claude Code com --channels rodando neste usuario. Um bot so aceita um leitor: desligue o outro antes (Passo 12)."
fi

if [ "$MOTOR" = "codex" ] && [ -f "$PASTA/CLAUDE.md" ] && [ ! -e "$PASTA/AGENTS.md" ]; then
  ln -s CLAUDE.md "$PASTA/AGENTS.md"
  verde "Criei AGENTS.md apontando para CLAUDE.md (o Codex le AGENTS.md)."
fi

CFG="$HOME/.config/ponte-$NOME"
mkdir -p "$CFG" && chmod 700 "$CFG"
{
  echo "PONTE_MOTOR=$MOTOR"
  echo "PONTE_PASTA=$PASTA"
  echo "PONTE_PERMISSOES=$PERMISSOES"
  [ -n "$MODELO" ] && echo "PONTE_MODELO=$MODELO"
  [ -n "$TRANSCREVER" ] && echo "PONTE_TRANSCREVER=$TRANSCREVER"
  [ "$MOTOR" = "claude" ] && echo "PONTE_CLAUDE_BIN=$BIN"
  [ "$MOTOR" = "codex" ] && echo "PONTE_CODEX_BIN=$BIN"
  echo "PATH=$PATH"
  [ -n "${TELEGRAM_STATE_DIR:-}" ] && echo "TELEGRAM_STATE_DIR=$TELEGRAM_STATE_DIR"
  true
} > "$CFG/ponte.env"
if [ ! -e "$CFG/segredos.env" ]; then
  cat > "$CFG/segredos.env" <<'TXT'
# Segredos que o motor precisa e que NAO estao no login dele. Voce mesmo digita aqui.
# Uma por linha, sem aspas e sem "export". Exemplos (apague o # da linha que usar):
# ANTHROPIC_API_KEY=
# ANTHROPIC_BASE_URL=
# OPENAI_API_KEY=
TXT
fi
chmod 600 "$CFG/ponte.env" "$CFG/segredos.env"

UNIDADE="$HOME/.config/systemd/user/ponte-$NOME.service"
mkdir -p "$(dirname "$UNIDADE")"
cat > "$UNIDADE" <<TXT
# Gravado pelo instalar_ponte.sh do plugin agente.
[Unit]
Description=Ponte de Telegram do agente $NOME (motor $MOTOR)
After=network-online.target

[Service]
WorkingDirectory=$PASTA
EnvironmentFile=$CFG/ponte.env
EnvironmentFile=-$CFG/segredos.env
ExecStart=$(command -v python3) $PONTE/ponte_telegram.py
Restart=always
RestartSec=5

[Install]
WantedBy=default.target
TXT
systemctl --user daemon-reload
systemctl --user enable ponte-"$NOME".service >/dev/null 2>&1 || true
systemctl --user restart ponte-"$NOME".service

sleep 4
if systemctl --user is-active --quiet ponte-"$NOME".service; then
  verde "Ponte no ar: ponte-$NOME.service (motor $MOTOR)."
  journalctl --user -u ponte-"$NOME" -n 3 --no-pager 2>/dev/null | sed 's/^/  /' || true
else
  vermelho "O servico nao ficou de pe. Veja o motivo:"
  echo "  journalctl --user -u ponte-$NOME -n 30 --no-pager"
  exit 1
fi

if ! loginctl show-user "$(id -un)" 2>/dev/null | grep -q '^Linger=yes'; then
  amarelo "Para a ponte subir sozinha quando o servidor reiniciar, quem tem sudo roda uma vez:"
  echo "  sudo loginctl enable-linger $(id -un)"
fi

cat <<TXT

Falta so o pareamento (uma vez):
  1. Mande qualquer mensagem ao bot pelo Telegram. Ele responde com um comando.
  2. Rode esse comando aqui no servidor:
       python3 $PONTE/ponte_telegram.py aprovar <codigo>
     Isso libera voce e TRANCA o acesso: ninguem mais consegue parear.
  3. Mande "oi" de novo. O agente responde.

Se o motor precisa de chave de API (e ela nao esta no login dele), grave voce mesmo em:
  $CFG/segredos.env      e depois:  systemctl --user restart ponte-$NOME

Dia a dia:
  systemctl --user status ponte-$NOME          # esta de pe?
  journalctl --user -u ponte-$NOME -f          # o que esta acontecendo
  python3 $PONTE/ponte_telegram.py conferir    # bot, acesso e fila
  systemctl --user restart ponte-$NOME         # religar (a conversa continua de onde parou)
TXT
