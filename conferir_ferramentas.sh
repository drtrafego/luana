#!/usr/bin/env bash
# conferir_ferramentas.sh - mostra o que ja esta instalado e o que falta para o
# agente, com o endereco oficial e o comando de instalacao de cada item.
# NAO instala nada: so confere e aponta.
#
# Uso:  bash conferir_ferramentas.sh                      (o basico de todo agente)
#       bash conferir_ferramentas.sh --perfil programador
#       bash conferir_ferramentas.sh --perfil conteudo
#       bash conferir_ferramentas.sh --ponte codex        (conta de API ou Codex)
# Saida 0 = nada obrigatorio faltando; 1 = falta item obrigatorio.

set -uo pipefail
PERFIL="geral" PONTE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --perfil) PERFIL="${2:-}"; shift 2 ;;
    --ponte) PONTE="${2:-}"; shift 2 ;;
    -h|--help) sed -n '2,11p' "$0"; exit 0 ;;
    *) echo "opcao desconhecida: $1"; exit 2 ;;
  esac
done

if command -v apt-get >/dev/null 2>&1; then PAC="sudo apt install -y"
elif command -v dnf >/dev/null 2>&1; then PAC="sudo dnf install -y"
elif command -v brew >/dev/null 2>&1; then PAC="brew install"
else PAC="<gerenciador de pacotes> install"; fi

FALTAM=0
# item <obrigatorio|opcional> <nome> <comando que prova> <para que> <endereco> <como instalar>
item() {
  local tipo="$1" nome="$2" prova="$3" para="$4" onde="$5" como="$6"
  if bash -c "$prova" >/dev/null 2>&1; then
    printf '  \033[92mok\033[0m     %-22s %s\n' "$nome" "$para"
  else
    if [ "$tipo" = obrigatorio ]; then FALTAM=$((FALTAM+1)); printf '  \033[91mFALTA\033[0m  %-22s %s\n' "$nome" "$para"
    else printf '  \033[93mopcional\033[0m %-21s %s\n' "$nome" "$para"; fi
    printf '           endereco:  %s\n           instalar:  %s\n' "$onde" "$como"
  fi
}
node_ok='node -e "const [a,b]=process.versions.node.split(\".\").map(Number);process.exit(a>22||(a===22&&b>=12)?0:1)"'

echo "Basico (todo agente):"
item obrigatorio "git" "command -v git" "clonar e versionar as skills" "https://git-scm.com" "$PAC git"
item obrigatorio "curl" "command -v curl" "tarefas agendadas e downloads" "https://curl.se" "$PAC curl"
item obrigatorio "python3 (3.9+)" 'python3 -c "import sys;sys.exit(sys.version_info<(3,9))"' "portoes, avaliador de skills e ponte" "https://www.python.org" "$PAC python3"
if [ -z "$PONTE" ] || [ "$PONTE" = claude ]; then
  item obrigatorio "Claude Code" "command -v claude" "o motor do agente" "https://claude.com/claude-code" "npm install -g @anthropic-ai/claude-code   (ou o instalador do site)"
fi
if [ -z "$PONTE" ]; then
  item obrigatorio "bun" "command -v bun || test -x \$HOME/.bun/bin/bun" "o plugin oficial do Telegram roda nele" "https://github.com/oven-sh/bun" "curl -fsSL https://bun.sh/install | bash"
  item obrigatorio "script (util-linux)" "command -v script" "da terminal de verdade ao servico (Passo 9)" "https://github.com/util-linux/util-linux" "$PAC util-linux"
else
  [ "$PONTE" = codex ] && item obrigatorio "Codex" "command -v codex" "o motor do agente" "https://github.com/openai/codex" "npm install -g @openai/codex"
  echo "           (com a ponte, bun e script nao sao necessarios: ela e Python puro)"
fi
item opcional "Node.js 22.12+" "$node_ok" "Habblaud, Codex, Remotion e projetos web" "https://nodejs.org  (ou https://github.com/nvm-sh/nvm)" "nvm install 22   (siga o README do nvm para instalar o nvm)"
item opcional "Obsidian" "test -x /opt/obsidian/app/obsidian || command -v obsidian" "a memoria com busca (Passo 10.1)" "https://github.com/obsidianmd/obsidian-releases" "sudo bash instalar_obsidian.sh --usuario <usuario> --pasta <pasta> --nome <nome>"
item opcional "Habblaud" "test -d \$HOME/habblaud/.git" "o escritorio que mostra os agentes (Passo 10.2)" "https://github.com/marmottajr/habblaud" "bash instalar_habblaud.sh"
item opcional "ffmpeg" "command -v ffmpeg" "ouvir audio e mexer em video" "https://ffmpeg.org" "$PAC ffmpeg"
item opcional "Whisper" "command -v whisper || command -v whisper-cli || python3 -c 'import faster_whisper'" "transcrever audio na propria maquina (secao 5.1)" "https://github.com/openai/whisper  (mais leve: https://github.com/SYSTRAN/faster-whisper)" "pipx install openai-whisper   (precisa do ffmpeg; sem pipx: $PAC pipx)"

if [ "$PERFIL" = programador ]; then
  echo "Perfil programador:"
  item obrigatorio "Node.js 22.12+" "$node_ok" "rodar e testar projeto web" "https://nodejs.org  (ou https://github.com/nvm-sh/nvm)" "nvm install 22"
  item opcional "gh (GitHub CLI)" "command -v gh" "abrir PR e ler repositorio" "https://github.com/cli/cli" "$PAC gh   (ou as instrucoes do README)"
  item opcional "pnpm" "command -v pnpm" "projetos que usam pnpm" "https://github.com/pnpm/pnpm" "npm install -g pnpm"
  item opcional "Playwright" "ls \$HOME/.cache/ms-playwright 2>/dev/null | grep -q chromium" "testar a tela num navegador (skill webapp-testing)" "https://github.com/microsoft/playwright" "npx playwright install --with-deps chromium"
  item opcional "pytest" "python3 -c 'import pytest'" "testes de projeto em Python" "https://github.com/pytest-dev/pytest" "pipx install pytest"
  echo "  Skills da Anthropic deste perfil (ja vem na pasta perfis/anthropic): https://github.com/anthropics/skills"
fi

if [ "$PERFIL" = conteudo ]; then
  echo "Perfil conteudo (video e motion):"
  item obrigatorio "ffmpeg e ffprobe" "command -v ffmpeg && command -v ffprobe" "base de todo video e a conferencia final" "https://ffmpeg.org" "$PAC ffmpeg"
  item obrigatorio "Whisper" "command -v whisper || command -v whisper-cli || python3 -c 'import faster_whisper'" "legenda e corte por fala" "https://github.com/openai/whisper  (mais leve: https://github.com/SYSTRAN/faster-whisper)" "pipx install openai-whisper"
  item opcional "Node.js 22.12+" "$node_ok" "Remotion e HyperFrames" "https://nodejs.org  (ou https://github.com/nvm-sh/nvm)" "nvm install 22"
  item opcional "Remotion" "false" "motion escrito em React (licenca propria para empresa: confira)" "https://github.com/remotion-dev/remotion" "npx create-video@latest   (uma pasta de projeto, reaproveitada)"
  item opcional "HyperFrames" "false" "video a partir de HTML e CSS" "https://github.com/heygen-com/hyperframes" "siga o README do repositorio"
  item opcional "Pillow" "python3 -c 'import PIL'" "desenhar quadros e texto por codigo" "https://github.com/python-pillow/Pillow" "$PAC python3-pillow   (ou pip install pillow num venv)"
  item opcional "librosa" "python3 -c 'import librosa'" "achar a batida da musica" "https://github.com/librosa/librosa" "pip install librosa   (num venv)"
  item opcional "Playwright" "ls \$HOME/.cache/ms-playwright 2>/dev/null | grep -q chromium" "gravar ou fotografar uma pagina" "https://github.com/microsoft/playwright" "npx playwright install --with-deps chromium"
  echo "  3D e fisica (so se o pedido exigir): https://github.com/mrdoob/three.js  https://github.com/pmndrs/react-three-fiber  https://github.com/pmndrs/react-three-rapier"
  echo "  Remotion e HyperFrames vivem dentro de uma pasta de projeto: aqui aparecem sempre como opcionais."
fi

echo
if [ "$FALTAM" -gt 0 ]; then echo "Falta(m) $FALTAM item(ns) obrigatorio(s). Instale e rode de novo."; exit 1; fi
echo "Nada obrigatorio faltando."
