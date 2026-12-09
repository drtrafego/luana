#!/usr/bin/env python3
"""Mede o gatilho das skills com pedidos reais do dono (.claude/skills/casos-gatilho.tsv).

  avaliar_gatilho.py --prompt            imprime a pergunta para um ajudante responder
  avaliar_gatilho.py --conferir ARQ.json confere a resposta e mostra acertos e erros

O ajudante vê só o nome e a description de cada skill, como o agente vê na hora
do pedido, e diz qual abriria. Erro aqui se conserta na description da skill.
"""
import json, os, re, sys

AGENTE = os.path.abspath(os.environ.get('AGENTE_HOME') or os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd())
RAIZ = os.path.join(AGENTE, '.claude', 'skills')
CASOS = os.path.join(RAIZ, 'casos-gatilho.tsv')

def casos():
    out = []
    for l in open(CASOS):
        if l.strip() and not l.startswith('#'):
            p, s = l.rstrip('\n').rsplit('\t', 1)
            out.append((p, s.split('|')))
    return out

def descricoes():
    out = {}
    for n in sorted(os.listdir(RAIZ)):
        f = os.path.join(RAIZ, n, 'SKILL.md')
        if os.path.isfile(f):
            m = re.match(r'---\n(.*?)\n---\n', open(f, errors='ignore').read(), re.S)
            d = re.search(r'(?ms)^description:\s*(.+?)(?=^\w[\w-]*:|\Z)', m.group(1)) if m else None
            out[n] = ' '.join((d.group(1) if d else '').split()).lstrip('>-| ')[:700]
    return out

def main():
    if not os.path.isfile(CASOS):
        print(f'Não achei {CASOS}. Crie o arquivo: uma linha por pedido real, no formato pedido<TAB>skill.'); sys.exit(1)
    cs = casos()
    if '--prompt' in sys.argv:
        print('Você é um agente que atende o dono de um negócio. Abaixo estão as skills que você tem '
              '(nome e descrição) e uma lista de mensagens que o dono mandou. Para cada mensagem, diga '
              'qual skill você abriria primeiro, olhando só as descrições. Responda apenas com um JSON '
              'no formato {"1": "nome-da-skill", "2": "..."}; use "nenhuma" se nenhuma servir.\n\nSKILLS')
        for n, d in descricoes().items():
            print(f'- {n}: {d}')
        print('\nMENSAGENS')
        for i, (p, _) in enumerate(cs, 1):
            print(f'{i}. {p}')
        return
    if '--conferir' in sys.argv:
        t = open(sys.argv[sys.argv.index('--conferir') + 1]).read()
        r = json.loads(t[t.index('{'):t.rindex('}') + 1])
        certos = 0
        for i, (p, aceitas) in enumerate(cs, 1):
            g = str(r.get(str(i), '')).strip()
            ok = g in aceitas
            certos += ok
            if not ok:
                print(f'ERROU  "{p[:70]}"  abriu {g or "nada"}, esperado {" ou ".join(aceitas)}')
        print(f'\nGATILHO: {certos} de {len(cs)} pedidos abriram a skill certa')
        sys.exit(0 if certos == len(cs) else 1)
    print(__doc__)

if __name__ == '__main__':
    main()
