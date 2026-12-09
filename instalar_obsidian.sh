#!/usr/bin/env bash
# instalar_obsidian.sh - instala o Obsidian na maquina do agente, apontando para
# a pasta memoria/ dele, com o comando `obsidian` para o agente buscar na memoria.
#
# O que ele faz:  baixa o Obsidian oficial (AppImage), extrai em /opt/obsidian,
#                 instala a tela virtual, grava o cofre do usuario do agente,
#                 cria o servico obsidian-<nome>.service e o comando `obsidian`.
# Precisa de root porque escreve em /opt, /etc/systemd e /usr/local/bin.
#
# Uso:    sudo bash instalar_obsidian.sh --usuario <usuario do agente> --pasta <pasta do agente> [--nome <nome tecnico>]
# Ensaio: bash instalar_obsidian.sh --ensaio   (baixa, sobe numa pasta temporaria,
#         prova a busca e apaga tudo; nao instala nada no sistema)

set -euo pipefail

vermelho() { printf '\033[91m%s\033[0m\n' "$1"; }
verde()    { printf '\033[92m%s\033[0m\n' "$1"; }
amarelo()  { printf '\033[93m%s\033[0m\n' "$1"; }
abortar()  { vermelho "ERRO: $1"; exit 1; }

USUARIO=""; PASTA=""; NOME=""; ENSAIO=0
while [ $# -gt 0 ]; do
  case "$1" in
    --usuario) USUARIO="${2:-}"; shift 2 ;;
    --pasta)   PASTA="${2:-}"; shift 2 ;;
    --nome)    NOME="${2:-}"; shift 2 ;;
    --ensaio)  ENSAIO=1; shift ;;
    -h|--help) sed -n '2,13p' "$0"; exit 0 ;;
    *) abortar "opcao desconhecida: $1" ;;
  esac
done

command -v python3 >/dev/null 2>&1 || abortar "preciso do python3."
command -v curl >/dev/null 2>&1 || abortar "preciso do curl."

case "$(uname -m)" in
  x86_64|amd64)  SUFIXO=".AppImage"; FORA="arm64" ;;
  aarch64|arm64) SUFIXO="-arm64.AppImage"; FORA="" ;;
  *) abortar "processador $(uname -m) sem versao do Obsidian para Linux." ;;
esac

# ------------------------------------------------------------------ funcoes
baixar_e_extrair() {  # baixar_e_extrair <pasta de destino, que recebe app/>
  local destino="$1"
  if [ -x "$destino/app/obsidian" ] && [ -x "$destino/app/obsidian-cli" ]; then
    verde "Obsidian ja esta em $destino/app: mantive."
    return 0
  fi
  mkdir -p "$destino"
  local url
  url="$(curl -fsSL -H 'User-Agent: instalador-agente' \
    https://api.github.com/repos/obsidianmd/obsidian-releases/releases/latest \
    | SUF="$SUFIXO" FORA="$FORA" python3 -c '
import json, os, sys
suf, fora = os.environ["SUF"], os.environ["FORA"]
for a in json.load(sys.stdin).get("assets", []):
    n = a["name"]
    if n.endswith(suf) and not (fora and fora in n):
        print(a["browser_download_url"]); break
')" || true
  [ -n "$url" ] || abortar "nao consegui achar o arquivo do Obsidian na pagina oficial de versoes. Tente de novo em alguns minutos."
  echo "Baixando $url"
  curl -fL --retry 3 -o "$destino/Obsidian.AppImage" "$url"
  chmod +x "$destino/Obsidian.AppImage"
  ( cd "$destino" && ./Obsidian.AppImage --appimage-extract >/dev/null )
  rm -rf "$destino/app"
  mv "$destino/squashfs-root" "$destino/app"
  rm -f "$destino/Obsidian.AppImage"
  chmod -R a+rX "$destino/app"
  [ -x "$destino/app/obsidian-cli" ] || abortar "esta versao do Obsidian nao trouxe o obsidian-cli (precisa da 1.12 ou mais nova)."
}

comando_tela() {  # imprime o comando da tela virtual disponivel, ou nada
  if command -v xwfb-run >/dev/null 2>&1 && command -v weston >/dev/null 2>&1; then
    echo "$(command -v xwfb-run) -c weston --"
  elif command -v xvfb-run >/dev/null 2>&1; then
    echo "$(command -v xvfb-run) -a"
  fi
}

instalar_tela() {
  [ -n "$(comando_tela)" ] && return 0
  amarelo "Instalando a tela virtual..."
  if command -v apt-get >/dev/null 2>&1; then
    apt-get update -qq || true
    apt-get install -y -qq xwayland-run weston >/dev/null 2>&1 || apt-get install -y -qq xvfb xauth >/dev/null 2>&1 || true
    # bibliotecas que o Obsidian pede em servidor sem tela (nomes mudam entre versoes: uma a uma)
    for p in libnss3 libgbm1 libgtk-3-0 libgtk-3-0t64 libasound2 libasound2t64 libxss1 libatk-bridge2.0-0 libatk-bridge2.0-0t64; do
      apt-get install -y -qq "$p" >/dev/null 2>&1 || true
    done
  elif command -v dnf >/dev/null 2>&1; then
    dnf install -y -q xwayland-run weston >/dev/null 2>&1 || dnf install -y -q xorg-x11-server-Xvfb xorg-x11-xauth >/dev/null 2>&1 || true
    dnf install -y -q nss gtk3 mesa-libgbm alsa-lib libXScrnSaver at-spi2-atk >/dev/null 2>&1 || true
  fi
  [ -n "$(comando_tela)" ] || abortar "nao consegui instalar a tela virtual. Instale 'xwayland-run' e 'weston' (ou 'xvfb') e rode de novo."
}

gravar_cofre() {  # gravar_cofre <home do usuario> <pasta do cofre>
  mkdir -p "$1/.config/obsidian"
  ARQ="$1/.config/obsidian/obsidian.json" COFRE="$2" python3 - <<'PY'
import json, os, time
arq, cofre = os.environ["ARQ"], os.environ["COFRE"]
try:
    d = json.load(open(arq, encoding="utf-8"))
except Exception:
    d = {}
vaults = d.setdefault("vaults", {})
for v in vaults.values():
    v.pop("open", None)
chave = next((k for k, v in vaults.items() if v.get("path") == cofre), None) or "memoriadoagente01"
vaults[chave] = {"path": cofre, "ts": int(time.time() * 1000), "open": True}
d["cli"] = True
json.dump(d, open(arq, "w", encoding="utf-8"))
PY
}

esperar_resposta() {  # esperar_resposta <segundos> <comando do cli...>: 0 se o Obsidian respondeu
  local limite="$1"; shift
  local i=0
  while [ "$i" -lt "$limite" ]; do
    if "$@" version 2>/dev/null | grep -qE '[0-9]+\.[0-9]+'; then return 0; fi
    sleep 3; i=$((i + 3))
  done
  return 1
}

# ------------------------------------------------------------------- ensaio
if [ "$ENSAIO" -eq 1 ]; then
  TELA="$(comando_tela)"
  [ -n "$TELA" ] || abortar "o ensaio precisa da tela virtual ja instalada (xwfb-run com weston, ou xvfb-run)."
  T="$(mktemp -d)"
  limpar_ensaio() {  # derruba tudo o que o ensaio subiu (grupo de processos proprio) e apaga a pasta
    [ -n "${PID_OBS:-}" ] && kill -- "-$PID_OBS" 2>/dev/null || true
    pkill -f "$T/obsidian/app/" 2>/dev/null || true
    sleep 2
    [ -n "${PID_OBS:-}" ] && kill -9 -- "-$PID_OBS" 2>/dev/null || true
    rm -rf "$T"
  }
  trap limpar_ensaio EXIT
  mkdir -p "$T/home" "$T/run" "$T/memoria"; chmod 700 "$T/run"
  printf '# Nota de ensaio\n\nA palavra secreta do ensaio e abacaxi-azul.\n' > "$T/memoria/ensaio.md"
  baixar_e_extrair "$T/obsidian"
  gravar_cofre "$T/home" "$T/memoria"
  ( cd "$T" && HOME="$T/home" XDG_RUNTIME_DIR="$T/run" XDG_CONFIG_HOME="$T/home/.config" \
      exec setsid $TELA "$T/obsidian/app/obsidian" --no-sandbox --disable-gpu >"$T/obsidian.log" 2>&1 ) &
  PID_OBS=$!
  CLI=(env HOME="$T/home" XDG_RUNTIME_DIR="$T/run" XDG_CONFIG_HOME="$T/home/.config" "$T/obsidian/app/obsidian-cli")
  esperar_resposta 90 "${CLI[@]}" || { tail -n 15 "$T/obsidian.log"; abortar "o Obsidian nao respondeu no ensaio."; }
  echo "versao: $("${CLI[@]}" version 2>/dev/null | head -1)"
  ACHOU="$("${CLI[@]}" search query="abacaxi-azul" 2>/dev/null || true)"
  echo "busca:  $ACHOU"
  echo "$ACHOU" | grep -q "ensaio" || abortar "o Obsidian subiu, mas a busca nao achou a nota de ensaio."
  verde "ENSAIO PASSOU: o Obsidian sobe em tela virtual e a busca acha a nota."
  exit 0
fi

# --------------------------------------------------------------- instalacao
[ "$(id -u)" -eq 0 ] || abortar "rode com sudo: sudo bash instalar_obsidian.sh --usuario <usuario> --pasta <pasta do agente>"
[ -n "$USUARIO" ] || abortar "faltou --usuario <usuario do agente>."
[ -n "$PASTA" ] || abortar "faltou --pasta <pasta do agente>."
id "$USUARIO" >/dev/null 2>&1 || abortar "o usuario $USUARIO nao existe."
[ "$USUARIO" != "root" ] || abortar "o Obsidian nao roda como root: use o usuario dedicado do agente (Passo 8 do README)."
[ -d "$PASTA" ] || abortar "a pasta $PASTA nao existe. Crie o agente antes (instalar.sh)."
COFRE="$PASTA/memoria"
[ -d "$COFRE" ] || abortar "nao achei $COFRE. Esta e mesmo a pasta de um agente?"
NOME="${NOME:-$(basename "$PASTA" | sed 's/^agente-//' | tr '[:upper:]' '[:lower:]' | tr -cd 'a-z0-9_-')}"
echo "$NOME" | grep -qE '^[a-z][a-z0-9_-]{1,30}$' || abortar "nome tecnico invalido: passe --nome <nome>."
UID_AG="$(id -u "$USUARIO")"; GRUPO="$(id -gn "$USUARIO")"
HOME_AG="$(getent passwd "$USUARIO" | cut -d: -f6)"
[ -d "$HOME_AG" ] || abortar "o usuario $USUARIO nao tem pasta pessoal."

MEM_MB="$(awk '/MemTotal/ {print int($2/1024)}' /proc/meminfo)"
[ "$MEM_MB" -ge 3500 ] || amarelo "AVISO: esta maquina tem ${MEM_MB} MB de memoria. O Obsidian ocupa perto de 1 GB; o recomendado e 4 GB ou mais."

baixar_e_extrair /opt/obsidian
instalar_tela
TELA="$(comando_tela)"

gravar_cofre "$HOME_AG" "$COFRE"
chown -R "$USUARIO:$GRUPO" "$HOME_AG/.config/obsidian"

loginctl enable-linger "$USUARIO" >/dev/null 2>&1 || true
i=0; while [ ! -d "/run/user/$UID_AG" ] && [ "$i" -lt 10 ]; do sleep 1; i=$((i + 1)); done
[ -d "/run/user/$UID_AG" ] || abortar "a pasta /run/user/$UID_AG nao apareceu. Rode: loginctl enable-linger $USUARIO"

SVC="/etc/systemd/system/obsidian-${NOME}.service"
cat > "$SVC" <<UNIT
[Unit]
Description=Obsidian (memoria do agente ${NOME}) em tela virtual
After=network.target

[Service]
User=${USUARIO}
Environment=HOME=${HOME_AG}
Environment=XDG_RUNTIME_DIR=/run/user/${UID_AG}
WorkingDirectory=${HOME_AG}
ExecStart=${TELA} /opt/obsidian/app/obsidian --no-sandbox --disable-gpu
Restart=on-failure
RestartSec=20
MemoryMax=1200M
CPUQuota=60%
Nice=10

[Install]
WantedBy=multi-user.target
UNIT

cat > /usr/local/bin/obsidian <<'CMD'
#!/bin/bash
# Comando do Obsidian do agente: fala com o servico obsidian-<nome> do usuario que chama.
cd /tmp && exec env XDG_RUNTIME_DIR="/run/user/$(id -u)" /opt/obsidian/app/obsidian-cli "$@"
CMD
chmod 755 /usr/local/bin/obsidian

systemctl daemon-reload
systemctl enable --now "obsidian-${NOME}.service" >/dev/null 2>&1 || abortar "o servico obsidian-${NOME}.service nao subiu: systemctl status obsidian-${NOME}.service"

if esperar_resposta 90 runuser -u "$USUARIO" -- /usr/local/bin/obsidian; then
  verde "Obsidian instalado e respondendo: $(runuser -u "$USUARIO" -- /usr/local/bin/obsidian version 2>/dev/null | head -1)"
  echo "Cofre: $COFRE"
  echo "Servico: obsidian-${NOME}.service (sobe sozinho quando o servidor reinicia)"
  echo "Teste, como o usuario do agente:  obsidian search query=\"uma palavra da memoria\""
else
  vermelho "O servico subiu, mas o comando obsidian nao respondeu em 90 segundos."
  echo "Veja: systemctl status obsidian-${NOME}.service   e   journalctl -u obsidian-${NOME}.service -n 30"
  exit 1
fi
