#!/usr/bin/env bash
# instalar_habblaud.sh - instala o Habblaud, o escritorio em pixel art que mostra
# ao vivo o que cada agente do Claude Code esta fazendo.
# Projeto de terceiros, licenca MIT: https://github.com/marmottajr/habblaud
#
# O que ele faz:  confere git, Node.js 22.12+ e npm; baixa o Habblaud em
#                 ~/habblaud; roda os comandos oficiais do projeto (npm install,
#                 npm run build, npm run service:install); e grava um ajuste do
#                 servico que desliga o "Habblaud World" e a consulta de versao,
#                 para nada sair da maquina.
# O que ele NAO faz: nao usa sudo, nao instala o Node, nao abre porta para fora
#                 (o Habblaud fica so em 127.0.0.1:4747) e nao instala o "mod"
#                 dentro do Claude Code (isso e opcional e fica na sua mao).
#
# Uso:  bash instalar_habblaud.sh          (como o USUARIO DO AGENTE, sem sudo)
#       bash instalar_habblaud.sh --conferir   (so confere os requisitos e sai)

set -euo pipefail

vermelho() { printf '\033[91m%s\033[0m\n' "$1"; }
verde()    { printf '\033[92m%s\033[0m\n' "$1"; }
amarelo()  { printf '\033[93m%s\033[0m\n' "$1"; }
abortar()  { vermelho "ERRO: $1"; exit 1; }

REPO="https://github.com/marmottajr/habblaud.git"
DESTINO="${HABBLAUD_PASTA:-$HOME/habblaud}"
SO_CONFERIR=0
[ "${1:-}" = "--conferir" ] && SO_CONFERIR=1
[ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ] && { sed -n '2,17p' "$0"; exit 0; }

[ "$(id -u)" -ne 0 ] || abortar "rode como o usuario do agente, sem sudo: o Habblaud le as sessoes do Claude Code desse usuario."

# ---------------------------------------------------------------- requisitos
command -v git >/dev/null 2>&1 || abortar "preciso do git."
command -v npm >/dev/null 2>&1 || abortar "preciso do npm (vem com o Node.js)."
command -v node >/dev/null 2>&1 || abortar "preciso do Node.js 22.12 ou mais novo. Instale e rode de novo."
node -e 'const [a,b]=process.versions.node.split(".").map(Number);process.exit(a>22||(a===22&&b>=12)?0:1)' \
  || abortar "o Node.js desta maquina e o $(node --version); o Habblaud pede 22.12 ou mais novo."
command -v systemctl >/dev/null 2>&1 || abortar "este script usa o systemd (Linux). Em outro sistema, siga o README do Habblaud."
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
if [ ! -d "$XDG_RUNTIME_DIR" ]; then
  abortar "a pasta $XDG_RUNTIME_DIR nao existe. Peca a quem tem sudo: sudo loginctl enable-linger $(id -un)   e rode de novo."
fi
verde "Requisitos ok: git, $(node --version), npm $(npm --version), systemd."
[ "$SO_CONFERIR" -eq 1 ] && exit 0

# ------------------------------------------------------------------- baixar
if [ -d "$DESTINO/.git" ]; then
  amarelo "Habblaud ja esta em $DESTINO: atualizando."
  git -C "$DESTINO" pull --ff-only
else
  [ ! -e "$DESTINO" ] || abortar "$DESTINO existe e nao e o Habblaud. Apague ou defina HABBLAUD_PASTA=<outro caminho>."
  git clone --depth 1 "$REPO" "$DESTINO"
fi
cd "$DESTINO"

# ------------------------------------------------- comandos oficiais do projeto
npm install
npm run build
npm run service:install

# --------------------------------- ajuste do servico: nada sai da maquina
AJUSTE="$HOME/.config/systemd/user/habblaud.service.d"
mkdir -p "$AJUSTE"
cat > "$AJUSTE/agente.conf" <<'CONF'
# Gravado pelo instalar_habblaud.sh do plugin agente.
# Desliga o Habblaud World (servidor externo do projeto) e a consulta de versao nova.
# Para religar, apague a linha e rode: systemctl --user daemon-reload && systemctl --user restart habblaud
[Service]
Environment=HABBLAUD_WORLD=0
Environment=HABBLAUD_UPDATE_CHECK=0
CONF
systemctl --user daemon-reload
systemctl --user restart habblaud.service

# ------------------------------------------------------------------ conferir
ok=0
for _ in 1 2 3 4 5 6 7 8 9 10; do
  if curl -fsS -o /dev/null --max-time 3 http://127.0.0.1:4747/ 2>/dev/null; then ok=1; break; fi
  sleep 2
done
if [ "$ok" -eq 1 ]; then
  verde "Habblaud no ar em http://127.0.0.1:4747 (so nesta maquina)."
else
  vermelho "O servico foi instalado, mas a pagina nao respondeu em 20 segundos."
  echo "Veja: npm run service:status   e   journalctl --user -u habblaud -n 30"
  exit 1
fi

if ! loginctl show-user "$(id -un)" 2>/dev/null | grep -q '^Linger=yes'; then
  amarelo "Para o Habblaud subir sozinho quando o servidor reiniciar, quem tem sudo roda uma vez:"
  echo "  sudo loginctl enable-linger $(id -un)"
fi

cat <<TXT

Como abrir, do seu notebook (a pagina nao fica exposta na internet):
  ssh -L 4747:127.0.0.1:4747 $(id -un)@<ip-do-servidor>
  e abra http://localhost:4747 no navegador do notebook.

Opcional, na sua mao: o "mod" mostra o uso de 5 horas e da semana de cada conta.
  cd "$DESTINO" && npm run mod:install -- --sem-permissoes --sem-mensagens
  Ele instala um plugin dentro do Claude Code do agente; o agente so carrega
  depois de reiniciar. Leia mod/README.md do Habblaud antes.

Atualizar depois:  bash $(basename "$0")   (ele faz git pull, npm install e build)
                   systemctl --user restart habblaud
TXT
