#!/usr/bin/env python3
"""Avalia as skills do agente (.claude/skills) nos pontos da palestra da Anthropic.

  estrutura  SKILL.md bem formado, curto, e os arquivos que ele cita existem
  scripts    cada script da skill abre sem erro de sintaxe
  uso        quantas vezes o agente abriu a skill nos últimos N dias

A qualidade da saída não se mede aqui: é o conferidor de cada skill
(scripts/checar_*.py) e o revisor que respondem por ela.

Uso: avaliar_skills.py [--dias 7] [--todas] [skill ...]
Sem --todas, mostra só as skills com problema ou com uso no período.
Rode a partir da pasta do agente (ou defina AGENTE_HOME). Skill de terceiros
(com LICENSE.txt) só recebe aviso de tamanho, nunca erro por isso.
Sai com código 1 se houver ERRO.
"""
import ast, collections, glob, json, os, re, subprocess, sys, time

AGENTE = os.path.abspath(os.environ.get('AGENTE_HOME') or os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd())
RAIZ = os.path.join(AGENTE, '.claude', 'skills')
# o Claude Code guarda o histórico de cada pasta em ~/.claude/projects/<caminho com traços>
HIST = {'agente': [os.path.join(os.path.expanduser('~'), '.claude', 'projects', re.sub(r'[^A-Za-z0-9]', '-', AGENTE))]}
LIMITE = 8000  # caracteres do SKILL.md; acima disso, mover detalhe para arquivo próprio

def estrutura(nome):
    erros, avisos = [], []
    pasta = os.path.join(RAIZ, nome)
    arq = os.path.join(pasta, 'SKILL.md')
    if not os.path.isfile(arq):
        return ['sem SKILL.md'], []
    t = open(arq, errors='ignore').read()
    m = re.match(r'---\n(.*?)\n---\n', t, re.S)
    if not m:
        erros.append('sem cabeçalho (name/description)')
    else:
        cab = m.group(1)
        n = re.search(r'(?m)^name:\s*(.+)$', cab)
        d = re.search(r'(?ms)^description:\s*(.+?)(?=^\w[\w-]*:|\Z)', cab)
        if not n or n.group(1).strip().strip('"\'') != nome:
            avisos.append('name diferente do nome da pasta')
        if not d or len(d.group(1).strip()) < 60:
            erros.append('description curta demais para servir de gatilho')
        elif not re.search(r'\b(use|usar|quando|when|trigger)\b', d.group(1), re.I):
            avisos.append('description não diz quando usar')
    if len(t) > LIMITE:
        avisos.append(f'SKILL.md com {len(t)} caracteres (limite {LIMITE}): mover detalhe para arquivo próprio')
    # arquivo da própria skill: citado como `scripts/x`, `./x` ou `x` desta pasta
    refs = set(re.findall(r'`((?:\./|scripts/)[\w./-]+\.(?:md|py|sh))`', t))
    refs |= set(re.findall(r'`([\w.-]+\.(?:md|py|sh))` desta pasta', t))
    for ref in sorted(refs):
        if os.path.exists(os.path.join(pasta, ref)):
            continue
        if '/' not in ref and glob.glob(os.path.join(pasta, '**', ref), recursive=True):
            continue
        erros.append(f'cita `{ref}` que não existe na pasta')
    for ref in sorted(set(re.findall(r'\.claude/skills/([\w./-]+\.(?:md|py|sh))', t))):
        if not os.path.exists(os.path.join(RAIZ, ref)):
            erros.append(f'cita .claude/skills/{ref} que não existe')
    if not os.path.isfile(os.path.join(pasta, 'correcoes.md')) and not os.path.isfile(os.path.join(pasta, 'LICENSE.txt')):
        avisos.append('sem correcoes.md (onde entram as correções do dono)')
    return erros, avisos

def scripts(nome):
    erros = []
    for f in glob.glob(os.path.join(RAIZ, nome, 'scripts', '*')):
        if f.endswith('.py'):
            try:
                ast.parse(open(f, errors='ignore').read(), f)
            except SyntaxError as e:
                erros.append(f'{os.path.basename(f)}: erro de sintaxe na linha {e.lineno}')
        elif f.endswith('.sh'):
            r = subprocess.run(['bash', '-n', f], capture_output=True, text=True)
            if r.returncode:
                erros.append(f'{os.path.basename(f)}: {r.stderr.strip()[:120]}')
    return erros

def uso(dias):
    corte = time.time() - dias * 86400
    conta = {a: collections.Counter() for a in HIST}
    grav = {a: collections.Counter() for a in HIST}
    for agente, pastas in HIST.items():
        for p in pastas:
            for f in glob.glob(p + '/**/*.jsonl', recursive=True):
                if os.path.getmtime(f) < corte:
                    continue
                for l in open(f, errors='ignore'):
                    if '"tool_use"' not in l or 'kill' not in l:
                        continue
                    try:
                        c = json.loads(l).get('message', {}).get('content')
                    except Exception:
                        continue
                    if not isinstance(c, list):
                        continue
                    for b in c:
                        if not isinstance(b, dict) or b.get('type') != 'tool_use':
                            continue
                        ent = b.get('input', {}) or {}
                        if b.get('name') == 'Skill' and ent.get('skill'):
                            conta[agente][ent['skill'].split(':')[-1]] += 1
                            continue
                        s = json.dumps(ent, ensure_ascii=False)
                        for sk in set(re.findall(r'skills/([\w-]+)/SKILL\.md', s)):
                            if b.get('name') == 'Read':
                                conta[agente][sk] += 1
                        if b.get('name') == 'Bash':
                            for sk in set(re.findall(r'skills/([\w-]+)/SKILL\.md', s)):
                                conta[agente][sk] += 1
                            if '>>' in s or 'tee ' in s:
                                for sk in set(re.findall(r'skills/([\w-]+)/(?:correcoes|registro)', s)):
                                    grav[agente][sk] += 1
                        if b.get('name') in ('Edit', 'Write'):
                            for sk in set(re.findall(r'skills/([\w-]+)/', s)):
                                grav[agente][sk] += 1
    return conta, grav

def main():
    args = sys.argv[1:]
    dias = 7
    if '--dias' in args:
        i = args.index('--dias'); dias = int(args[i + 1]); del args[i:i + 2]
    todas = '--todas' in args
    args = [a for a in args if a != '--todas']
    if not os.path.isdir(RAIZ):
        print(f'Não achei {RAIZ}. Rode a partir da pasta do agente.'); sys.exit(1)
    nomes = args or sorted(d for d in os.listdir(RAIZ)
                           if os.path.isdir(os.path.join(RAIZ, d)) and not d.startswith('.'))
    conta, grav = uso(dias)
    tem_erro = False
    print(f'AVALIAÇÃO DAS SKILLS · {len(nomes)} skills · uso nos últimos {dias} dias\n')
    for n in nomes:
        e, a = estrutura(n)
        e += scripts(n)
        u = ' · '.join(f'abriu {conta[ag][n]}x, gravou {grav[ag][n]}x'
                       for ag in HIST if conta[ag][n] or grav[ag][n])
        if not (e or a or u or todas or args):
            continue
        tem_erro |= bool(e)
        print(f'{"ERRO " if e else ("AVISO" if a else "OK   ")} {n}' + (f'  [{u}]' if u else '  [ninguém abriu]'))
        for x in e: print(f'        erro: {x}')
        for x in a: print(f'        aviso: {x}')
    sem_uso = [n for n in nomes if not any(conta[ag][n] for ag in HIST)]
    print(f'\nSem uso no período ({len(sem_uso)}): ' + ', '.join(sem_uso))
    sys.exit(1 if tem_erro else 0)

if __name__ == '__main__':
    main()
