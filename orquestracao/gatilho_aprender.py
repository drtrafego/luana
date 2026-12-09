#!/usr/bin/env python3
"""Gatilho de fim de tarefa (hook Stop): lembra o agente de abrir a skill `aprender`.

Dispara quando a última mensagem do dono no Telegram tem sinal de correção ou
cobrança e, desde ela, o agente não abriu a skill `aprender` nem gravou em
`correcoes.md` de alguma skill nem no `REGISTRO.md`. Dispara uma vez por mensagem dele.

Pluga no evento Stop. Qualquer falha deixa o agente encerrar normalmente (sai com
0, sem bloquear): é fail-open, como os outros portões.
Teste sem efeito: gatilho_aprender.py --teste <transcript.jsonl>
"""
import json, os, re, sys

SINAIS = re.compile(
    r"errad[oa]|de novo|outra vez|cad[eê] |faltou|faltando|incomplet|n[aã]o [eé] isso|n[aã]o era|"
    r"n[aã]o pedi|eu pedi|j[aá] (te )?falei|te cobrar|pregui[cç]a|id[eê]ntic|repetid|quase a mesma|"
    r"veio sem|vieram sem|ficou ruim|n[aã]o gostei|n[aã]o gosto|est[aá] errado|t[aá] errado|"
    r"refaz|refa[cç]a|corrig|n[aã]o ficou|esqueceu|n[aã]o entendi|como assim|n[aã]o pode sair|"
    r"tem \d+ ?(min|hora)[^.]{0,20}que eu pedi|tudo que eu pedi", re.I)
JA_APRENDEU = re.compile(r"skills/aprender|skills/[\w-]+/correcoes\.md|skills/REGISTRO\.md|\"skill\": ?\"(agente:)?aprender\"", re.I)
CAUDA = 6_000_000  # bytes finais do histórico a ler

def texto_de(c):
    if isinstance(c, str):
        return c
    return ' '.join(b.get('text', '') for b in c if isinstance(b, dict) and b.get('type') == 'text')

def analisar(caminho):
    """Devolve (id_da_mensagem, fala_do_dono, ja_aprendeu) da última mensagem do dono."""
    with open(caminho, 'rb') as f:
        f.seek(0, 2); tam = f.tell(); f.seek(max(0, tam - CAUDA))
        linhas = f.read().decode('utf-8', 'ignore').splitlines()[1:]
    regs = []
    for l in linhas:
        try:
            d = json.loads(l)
        except Exception:
            continue
        if d.get('isSidechain') or d.get('type') not in ('user', 'assistant'):
            continue
        regs.append(d)
    # Mensagem do dono: a do canal oficial traz origin.kind == 'channel'; a da ponte
    # (ponte/ponte_telegram.py) chega como mensagem comum, com a mesma marca <channel>.
    def do_dono(d):
        if (d.get('origin') or {}).get('kind') == 'channel':
            return True
        return d.get('type') == 'user' and texto_de(d['message'].get('content')).lstrip().startswith('<channel source="telegram"')
    ini = max((i for i, d in enumerate(regs) if do_dono(d)), default=None)
    if ini is None:
        return None, '', True
    cab = texto_de(regs[ini]['message'].get('content'))
    m = re.search(r'message_id="(\d+)"', cab)
    corpo = re.search(r'>\n?(.*?)</channel>', cab, re.S)
    fala = (corpo.group(1) if corpo else cab).strip()
    usos, espera_audio = [], set()
    for d in regs[ini + 1:]:
        c = d['message'].get('content')
        if not isinstance(c, list):
            continue
        for b in c:
            if not isinstance(b, dict):
                continue
            if b.get('type') == 'tool_use':
                s = json.dumps(b.get('input', {}), ensure_ascii=False)
                usos.append(s)
                if b.get('name') == 'Bash' and ('whisper' in s or 'transcri' in s):
                    espera_audio.add(b.get('id'))
            elif b.get('type') == 'tool_result' and b.get('tool_use_id') in espera_audio:
                fala += ' ' + json.dumps(b.get('content'), ensure_ascii=False)[:3000]
    return (m.group(1) if m else cab[:80]), fala, any(JA_APRENDEU.search(u) for u in usos)

def main():
    if len(sys.argv) > 2 and sys.argv[1] == '--teste':
        mid, fala, ja = analisar(sys.argv[2])
        print('mensagem:', mid, '| sinal:', bool(SINAIS.search(fala)), '| já aprendeu:', ja)
        print('fala:', fala[:300].replace('\n', ' '))
        return
    ent = json.load(sys.stdin)
    if ent.get('stop_hook_active'):
        return
    caminho = ent.get('transcript_path')
    if not caminho or not os.path.isfile(caminho):
        return
    mid, fala, ja = analisar(caminho)
    if mid is None or ja or not SINAIS.search(fala):
        return
    marca = os.path.join(os.path.dirname(caminho), '.gatilho_aprender')
    if os.path.exists(marca) and open(marca).read().strip() == str(mid):
        return
    with open(marca, 'w') as f:
        f.write(str(mid))
    print(json.dumps({
        'decision': 'block',
        'reason': ('Antes de encerrar: a última mensagem do dono parece correção ou cobrança. '
                   'Se foi, abra a skill `/agente:aprender` e grave o aprendizado na skill do '
                   'assunto (siga os passos dela, inclusive o registro). Se não foi correção, '
                   'encerre normalmente. Não mande mensagem a ele só por causa deste lembrete.'),
    }, ensure_ascii=False))

if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
