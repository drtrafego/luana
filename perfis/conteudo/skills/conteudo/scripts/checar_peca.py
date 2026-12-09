#!/usr/bin/env python3
"""Confere a legenda e os textos de uma peça antes de mostrar ao dono.

Uso: checar_peca.py --legenda LEGENDA.txt [--palavra PALAVRA] [--conta PERFIL] [TEXTOS...]
TEXTOS são os arquivos com o que aparece escrito na peça (cards, telas, roteiro).

Confere: legenda não vazia; começo com @PERFIL (se --conta); última linha só de
hashtags; a palavra do CTA presente (se --palavra); travessão em texto público;
e as expressões de proibidos.txt (ao lado da pasta scripts/).
Sai com código 1 se achar problema. Só biblioteca padrão.
"""
import argparse
import re
import sys
import unicodedata
from pathlib import Path

ARQ_PROIBIDOS = Path(__file__).resolve().parent.parent / "proibidos.txt"


def proibidos():
    if not ARQ_PROIBIDOS.is_file():
        return []
    out = []
    for l in ARQ_PROIBIDOS.read_text(encoding="utf-8").splitlines():
        l = l.strip()
        if l and not l.startswith("#"):
            try:
                out.append(re.compile(l, re.I))
            except re.error:
                out.append(re.compile(re.escape(l), re.I))
    return out


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def checar_texto(nome, texto, problemas, pads):
    for n, linha in enumerate(texto.splitlines(), 1):
        for pad in pads:
            if pad.search(linha):
                problemas.append(f"{nome}:{n}: expressão proibida ({linha.strip()[:70]})")
                break
        if "—" in linha or "–" in linha:
            problemas.append(f"{nome}:{n}: travessão em texto público")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--legenda", required=True)
    ap.add_argument("--palavra", help="palavra de comentário do CTA")
    ap.add_argument("--conta", help="perfil com que a legenda deve começar, sem @")
    ap.add_argument("textos", nargs="*")
    a = ap.parse_args()

    pads = proibidos()
    problemas = []
    leg = Path(a.legenda).read_text(encoding="utf-8").strip()
    if not leg:
        problemas.append("legenda vazia")
    else:
        if a.conta and not leg.lower().startswith("@" + a.conta.lower().lstrip("@")):
            problemas.append(f"legenda não começa com @{a.conta.lstrip('@')}")
        ultima = [l for l in leg.splitlines() if l.strip()][-1].split()
        if not ultima or not all(p.startswith("#") for p in ultima):
            problemas.append("legenda não termina com a linha de hashtags")
        if a.palavra and sem_acento(a.palavra).lower() not in sem_acento(leg).lower():
            problemas.append(f"palavra do CTA '{a.palavra}' não aparece na legenda")
        checar_texto(Path(a.legenda).name, leg, problemas, pads)

    for t in a.textos:
        checar_texto(Path(t).name, Path(t).read_text(encoding="utf-8"), problemas, pads)

    if problemas:
        print("PROBLEMAS:")
        for p in problemas:
            print(" -", p)
        return 1
    print(f"ok: legenda e {len(a.textos)} texto(s) conferidos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
