"""Partes comuns da ponte: pasta de estado, token, lista de acesso e chamadas ao Telegram.

So usa a biblioteca padrao do Python (3.9+). Os arquivos ficam nos mesmos lugares do
plugin oficial do Telegram, para o resto do manual continuar valendo:

    ~/.claude/channels/telegram/.env          TELEGRAM_BOT_TOKEN=...
    ~/.claude/channels/telegram/access.json   dmPolicy, allowFrom, pending
    ~/.claude/channels/telegram/inbox/        anexos recebidos
"""
import json
import mimetypes
import os
import secrets
import sqlite3
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

CANAL = Path(os.environ.get('TELEGRAM_STATE_DIR') or Path.home() / '.claude' / 'channels' / 'telegram')
ARQ_ENV = CANAL / '.env'
ARQ_ACESSO = CANAL / 'access.json'
CAIXA = CANAL / 'inbox'
BANCO = CANAL / 'ponte.sqlite3'
API = (os.environ.get('TELEGRAM_API_BASE') or 'https://api.telegram.org').rstrip('/')
LIMITE_TEXTO = 4000
FOTOS = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}


class ErroTelegram(RuntimeError):
    pass


def token():
    valor = os.environ.get('TELEGRAM_BOT_TOKEN')
    if not valor and ARQ_ENV.is_file():
        for linha in ARQ_ENV.read_text(encoding='utf-8').splitlines():
            chave, _, resto = linha.strip().partition('=')
            if chave.strip() == 'TELEGRAM_BOT_TOKEN':
                valor = resto.strip().strip('"\'')
    if not valor:
        raise ErroTelegram(f'falta o token do bot: crie {ARQ_ENV} com a linha TELEGRAM_BOT_TOKEN=...')
    return valor


def _resposta(pedido, espera):
    try:
        with urllib.request.urlopen(pedido, timeout=espera) as r:
            dados = json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        try:
            dados = json.loads(e.read().decode('utf-8'))
        except Exception:
            raise ErroTelegram(f'Telegram respondeu HTTP {e.code}') from None
    except (urllib.error.URLError, OSError, ValueError) as e:
        # A mensagem de erro da biblioteca pode trazer o endereco com o token: nunca repassar.
        raise ErroTelegram(f'sem resposta do Telegram ({type(e).__name__})') from None
    if not dados.get('ok'):
        raise ErroTelegram(f"Telegram recusou: {dados.get('description', 'sem descricao')}")
    return dados.get('result')


def chamar(metodo, parametros=None, espera=30):
    corpo = json.dumps(parametros or {}).encode('utf-8')
    pedido = urllib.request.Request(f'{API}/bot{token()}/{metodo}', data=corpo,
                                    headers={'Content-Type': 'application/json'})
    return _resposta(pedido, espera)


def enviar_arquivo(metodo, campo, caminho, parametros):
    """sendPhoto / sendDocument com o arquivo no corpo (multipart feito na mao)."""
    caminho = Path(caminho)
    limite = uuid.uuid4().hex
    partes = []
    for chave, valor in parametros.items():
        if valor is None:
            continue
        if not isinstance(valor, str):
            valor = json.dumps(valor)
        partes.append(f'--{limite}\r\nContent-Disposition: form-data; name="{chave}"\r\n\r\n{valor}\r\n'.encode('utf-8'))
    tipo = mimetypes.guess_type(caminho.name)[0] or 'application/octet-stream'
    nome = caminho.name.replace('"', '')
    partes.append((f'--{limite}\r\nContent-Disposition: form-data; name="{campo}"; filename="{nome}"\r\n'
                   f'Content-Type: {tipo}\r\n\r\n').encode('utf-8') + caminho.read_bytes() + b'\r\n')
    partes.append(f'--{limite}--\r\n'.encode('utf-8'))
    pedido = urllib.request.Request(f'{API}/bot{token()}/{metodo}', data=b''.join(partes),
                                    headers={'Content-Type': f'multipart/form-data; boundary={limite}'})
    return _resposta(pedido, 180)


def baixar(file_id, limite_bytes=20 * 1024 * 1024):
    """Baixa um anexo do Telegram para a caixa de entrada e devolve o caminho."""
    info = chamar('getFile', {'file_id': file_id})
    origem = info.get('file_path')
    if not origem:
        raise ErroTelegram('o Telegram nao devolveu o caminho do arquivo')
    if int(info.get('file_size') or 0) > limite_bytes:
        raise ErroTelegram('arquivo maior que 20 MB: o Telegram nao deixa o bot baixar')
    CAIXA.mkdir(parents=True, exist_ok=True)
    extensao = ''.join(c for c in Path(origem).suffix if c.isalnum() or c == '.')[:10]
    unico = ''.join(c for c in str(info.get('file_unique_id') or '') if c.isalnum() or c in '-_') or 'arq'
    destino = CAIXA / f'{int(time.time() * 1000)}-{unico}{extensao}'
    pedido = urllib.request.Request(f'{API}/file/bot{token()}/{origem}')
    try:
        with urllib.request.urlopen(pedido, timeout=180) as r:
            destino.write_bytes(r.read(limite_bytes + 1))
    except (urllib.error.URLError, OSError) as e:
        raise ErroTelegram(f'nao consegui baixar o anexo ({type(e).__name__})') from None
    return str(destino)


# ------------------------------------------------------------------ acesso
def ler_acesso():
    try:
        dados = json.loads(ARQ_ACESSO.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        dados = {}
    return {
        **dados,
        'dmPolicy': dados.get('dmPolicy') or 'pairing',
        'allowFrom': [str(x) for x in dados.get('allowFrom') or []],
        'groups': dados.get('groups') or {},
        'pending': dados.get('pending') or {},
    }


def gravar_acesso(acesso):
    CANAL.mkdir(parents=True, exist_ok=True)
    provisorio = ARQ_ACESSO.with_suffix('.json.tmp')
    provisorio.write_text(json.dumps(acesso, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    os.chmod(provisorio, 0o600)
    os.replace(provisorio, ARQ_ACESSO)


def liberado(chat_id):
    return str(chat_id) in ler_acesso()['allowFrom']


def novo_codigo():
    return secrets.token_hex(3)


# ------------------------------------------------------------------- banco
def abrir_banco():
    CANAL.mkdir(parents=True, exist_ok=True)
    banco = sqlite3.connect(BANCO, timeout=30)
    banco.execute('PRAGMA journal_mode=WAL')
    banco.execute('CREATE TABLE IF NOT EXISTS caixa (chave TEXT PRIMARY KEY, carga TEXT NOT NULL, '
                  'estado TEXT NOT NULL, criada REAL NOT NULL, tentativas INTEGER NOT NULL DEFAULT 0)')
    banco.execute('CREATE TABLE IF NOT EXISTS entregas (criada REAL NOT NULL, chat TEXT NOT NULL, '
                  'origem TEXT NOT NULL, texto TEXT NOT NULL)')
    banco.execute('CREATE TABLE IF NOT EXISTS anotacoes (nome TEXT PRIMARY KEY, valor TEXT NOT NULL)')
    banco.commit()
    return banco


def anotar_entrega(banco, chat, origem, texto):
    banco.execute('INSERT INTO entregas VALUES (?,?,?,?)', (time.time(), str(chat), origem, texto[:2000]))
    banco.commit()


def pedacos(texto, limite=LIMITE_TEXTO):
    texto = texto.strip()
    while len(texto) > limite:
        corte = texto.rfind('\n', 0, limite)
        if corte < limite // 2:
            corte = texto.rfind(' ', 0, limite)
        if corte < limite // 2:
            corte = limite
        yield texto[:corte].rstrip()
        texto = texto[corte:].lstrip()
    if texto:
        yield texto


def enviar_texto(chat, texto, responder_a=None, formato=None):
    """Manda texto (cortado em pedacos de ate 4000 letras). Devolve os ids das mensagens."""
    ids = []
    for i, parte in enumerate(pedacos(texto)):
        p = {'chat_id': str(chat), 'text': parte}
        if formato == 'markdownv2':
            p['parse_mode'] = 'MarkdownV2'
        if responder_a and i == 0:
            p['reply_parameters'] = {'message_id': int(responder_a), 'allow_sending_without_reply': True}
        ids.append(chamar('sendMessage', p).get('message_id'))
    return ids
