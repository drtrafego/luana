#!/usr/bin/env bash
# conferir_projeto.sh - roda as checagens que o projeto tiver e diz PASSOU ou REPROVOU.
# Uso: conferir_projeto.sh [pasta do projeto]   (padrao: pasta atual)
# Nao instala nada e nao publica nada. Saida 0 = passou, 1 = reprovou, 2 = nada para rodar.
set -u
DIR="${1:-.}"
cd "$DIR" || { echo "REPROVOU: pasta $DIR nao existe"; exit 1; }
falhou=0; rodou=0
passo() {  # passo <nome> <comando...>
  nome="$1"; shift
  rodou=$((rodou + 1))
  if saida="$(timeout "${CONFERIR_TIMEOUT:-900}" "$@" 2>&1)"; then
    echo "ok       $nome"
  else
    echo "FALHOU   $nome"; echo "$saida" | tail -n 25 | sed 's/^/         /'
    falhou=1
  fi
}
if [ -f package.json ]; then
  GER=npm; [ -f pnpm-lock.yaml ] && GER=pnpm; [ -f yarn.lock ] && GER=yarn; [ -f bun.lockb ] && GER=bun
  tem() { python3 -c "import json,sys;sys.exit(0 if '$1' in json.load(open('package.json')).get('scripts',{}) else 1)" 2>/dev/null; }
  for s in typecheck lint test build; do
    if tem "$s"; then CI=1 passo "$GER run $s" "$GER" run "$s"; fi
  done
fi
if [ -f pyproject.toml ] || [ -f requirements.txt ] || [ -f setup.py ]; then
  PYS="$(git ls-files '*.py' 2>/dev/null | head -n 2000)"
  [ -z "$PYS" ] && PYS="$(find . -name '*.py' -not -path './.venv/*' -not -path './venv/*' -not -path './node_modules/*' | head -n 2000)"
  [ -n "$PYS" ] && passo "python: sintaxe" python3 -m py_compile $PYS
  command -v ruff >/dev/null 2>&1 && passo "ruff" ruff check .
  if command -v pytest >/dev/null 2>&1 && { [ -d tests ] || [ -d test ]; }; then passo "pytest" pytest -q; fi
fi
SHS="$(git ls-files '*.sh' 2>/dev/null | head -n 200)"
for f in $SHS; do passo "bash -n $f" bash -n "$f"; done
[ -f go.mod ] && { passo "go vet" go vet ./...; passo "go test" go test ./...; }
if [ "$rodou" -eq 0 ]; then echo "NADA PARA RODAR: o projeto nao tem checagem conhecida. Confira a mao e diga isso ao dono."; exit 2; fi
if [ "$falhou" -eq 1 ]; then echo "REPROVOU"; exit 1; fi
echo "PASSOU ($rodou checagens)"
