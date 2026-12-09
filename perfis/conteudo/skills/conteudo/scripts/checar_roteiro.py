#!/usr/bin/env python3
"""Confere se o pacote de roteiros que vai ao dono para GRAVAR está completo.
Uso: python3 checar_roteiro.py <arquivo.txt|.md>
Cada peça começa numa linha "REEL <id>" (ou "PEÇA <id>") e precisa ter os rótulos abaixo, cada um com conteúdo.
Sai com código 1 e a lista do que falta; código 0 quando tudo está presente."""
import re, sys

OBRIGATORIOS = [
    ("GANCHO 1", r"GANCHO\s*1"), ("GANCHO 2", r"GANCHO\s*2"), ("GANCHO 3", r"GANCHO\s*3"),
    ("GANCHO ESCOLHIDO", r"GANCHO\s+ESCOLHIDO"), ("ROTEIRO", r"ROTEIRO"), ("NA TELA", r"NA\s+TELA"),
    ("FECHO E CTA", r"FECHO"), ("DURAÇÃO", r"DURA[CÇ][AÃ]O"), ("LEGENDA", r"LEGENDA"), ("DIRECT", r"DIRECT"), ("TÓPICOS", r"T[OÓ]PICOS"),
]

def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__); return 2
    texto = open(sys.argv[1], encoding="utf-8").read()
    partes = re.split(r"(?im)^\s*(?:REEL|PE[CÇ]A)\s+(\S+)", texto)
    if len(partes) < 3:
        print("FALTA: nenhuma peça encontrada (cada uma começa com 'REEL <id>' ou 'PEÇA <id>')"); return 1
    faltas = []
    for i in range(1, len(partes), 2):
        ident, corpo = partes[i], partes[i + 1]
        for nome, padrao in OBRIGATORIOS:
            m = re.search(rf"(?im)^\s*{padrao}\b[^\n:]*:?[ \t]*(.*(?:\n(?!\s*(?:GANCHO|ROTEIRO|NA\s+TELA|FECHO|DURA|LEGENDA|DIRECT|T[OÓ]PICOS|REEL|PE[CÇ]A)\b).*)*)", corpo)
            if not m:
                faltas.append(f"peça {ident}: falta {nome}")
            elif len(m.group(1).strip()) < 8:
                faltas.append(f"peça {ident}: {nome} está vazio")
    if faltas:
        print("INCOMPLETO"); print("\n".join("- " + f for f in faltas)); return 1
    print(f"COMPLETO: {len(partes)//2} peça(s) com ganchos, roteiro, tela, fecho, duração, legenda, direct e tópicos"); return 0

if __name__ == "__main__":
    sys.exit(main())
