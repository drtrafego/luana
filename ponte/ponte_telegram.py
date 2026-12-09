#!/usr/bin/env python3
"""Ponte de Telegram: o carteiro do agente.

Para que serve: o canal oficial do Telegram do Claude Code (--channels) so liga com
login de assinatura. Com chave de API, gateway ou Codex, quem escuta o bot e esta ponte.
Ela entrega cada mensagem ao agente no MESMO formato do plugin oficial
(<channel source="telegram" ...>), e o agente responde pelas mesmas ferramentas
(reply, react, edit_message, download_attachment), servidas por mcp_telegram.py.

    python3 ponte_telegram.py            liga a ponte (um processo so, sempre)
    python3 ponte_telegram.py conferir   mostra o bot, o acesso e a fila, sem ligar nada
    python3 ponte_telegram.py aprovar CODIGO   libera quem mandou o codigo de pareamento

Ajustes por variavel de ambiente:
    PONTE_MOTOR        claude (padrao) ou codex
    PONTE_PASTA        pasta do agente (padrao: a pasta atual)
    PONTE_MODELO       modelo, se quiser fixar      PONTE_ESFORCO   esforco, se quiser fixar
    PONTE_PERMISSOES   livre (padrao: o agente executa sem pedir) ou padrao
    PONTE_TRANSCREVER  comando que transcreve audio; {arquivo} vira o caminho. Ex.: "whisper-cli -f {arquivo}"
    PONTE_CLAUDE_BIN / PONTE_CODEX_BIN   executavel do motor, se nao estiver no PATH

So usa a biblioteca padrao do Python (3.9+).
"""
import asyncio
import html
import json
import os
import shlex
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import telegram_comum as tg  # noqa: E402
from motores import MOTORES, MotorCaiu, registrar  # noqa: E402

AQUI = Path(__file__).resolve().parent
TENTATIVAS = 2
LEMBRETE_CODEX = ('[ponte] Esta mensagem veio do Telegram. A pessoa so ve o que voce mandar pela ferramenta '
                  'reply do servidor MCP "telegram" (passe o chat_id abaixo); se nao usar, a ponte envia o seu '
                  'texto final. Siga AGENTS.md.\n')


class Config:
    def __init__(self):
        e = os.environ.get
        self.motor = (e('PONTE_MOTOR') or 'claude').lower()
        self.pasta = Path(e('PONTE_PASTA') or os.getcwd()).resolve()
        self.modelo = e('PONTE_MODELO') or None
        self.esforco = e('PONTE_ESFORCO') or None
        self.livre = (e('PONTE_PERMISSOES') or 'livre').lower() != 'padrao'
        self.transcrever = e('PONTE_TRANSCREVER') or None
        self.claude_bin = e('PONTE_CLAUDE_BIN') or 'claude'
        self.codex_bin = e('PONTE_CODEX_BIN') or 'codex'
        self.python = sys.executable or 'python3'
        self.mcp_servidor = AQUI / 'mcp_telegram.py'
        self.mcp_json = tg.CANAL / 'ponte-mcp.json'

    def gravar_mcp_json(self):
        tg.CANAL.mkdir(parents=True, exist_ok=True)
        self.mcp_json.write_text(json.dumps({'mcpServers': {'telegram': {
            'command': self.python, 'args': [str(self.mcp_servidor)]}}}, indent=2) + '\n', encoding='utf-8')


class Memoria:
    def __init__(self, banco):
        self.banco = banco

    def ler(self, nome):
        linha = self.banco.execute('SELECT valor FROM anotacoes WHERE nome=?', (nome,)).fetchone()
        return linha[0] if linha and linha[0] else None

    def gravar(self, nome, valor):
        self.banco.execute('INSERT OR REPLACE INTO anotacoes VALUES (?,?)', (nome, str(valor)))
        self.banco.commit()


def trancar():
    """Um leitor so por bot. Segunda copia sai na hora, com aviso."""
    try:
        import fcntl
    except ImportError:
        return None
    tg.CANAL.mkdir(parents=True, exist_ok=True)
    tranca = open(tg.CANAL / 'ponte.lock', 'w')
    try:
        fcntl.flock(tranca, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit('ja existe uma ponte rodando para este bot. Um bot so aceita um leitor: nao ligue a segunda.')
    tranca.write(str(os.getpid()))
    tranca.flush()
    return tranca


# ---------------------------------------------------------------- entrada
ANEXOS = (('voice', 'voice'), ('audio', 'audio'), ('document', 'document'), ('video', 'video'),
          ('video_note', 'video_note'), ('sticker', 'sticker'), ('animation', 'animation'))


def montar_carga(mensagem):
    """Mensagem do Telegram -> {content, meta}, com os mesmos campos do plugin oficial."""
    de, chat = mensagem.get('from') or {}, mensagem.get('chat') or {}
    meta = {
        'chat_id': str(chat.get('id')), 'message_id': str(mensagem.get('message_id')),
        'user': de.get('username') or str(de.get('id')), 'user_id': str(de.get('id')),
        'ts': datetime.fromtimestamp(mensagem.get('date') or 0, timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z'),
    }
    texto = mensagem.get('text') or mensagem.get('caption') or ''
    if mensagem.get('photo'):
        maior = max(mensagem['photo'], key=lambda f: f.get('file_size') or 0)
        meta['_foto'] = maior['file_id']
        texto = texto or '(foto)'
    for campo, tipo in ANEXOS:
        anexo = mensagem.get(campo)
        if isinstance(anexo, dict) and anexo.get('file_id'):
            meta['attachment_kind'] = tipo
            meta['attachment_file_id'] = anexo['file_id']
            if anexo.get('file_size') is not None:
                meta['attachment_size'] = str(anexo['file_size'])
            if anexo.get('mime_type'):
                meta['attachment_mime'] = anexo['mime_type']
            if anexo.get('file_name'):
                meta['attachment_name'] = anexo['file_name']
            texto = texto or f'({tipo})'
            break
    return {'content': texto, 'meta': meta}


def texto_do_turno(carga):
    meta = {k: v for k, v in carga['meta'].items() if not k.startswith('_')}
    marcas = ' '.join(f'{k}="{html.escape(str(v), quote=True)}"' for k, v in meta.items())
    # Quem escreve nao pode fechar a marca por conta propria e forjar outra mensagem.
    corpo = str(carga.get('content') or '').replace('</channel', '<​/channel').replace('<channel', '<​channel')
    return f'<channel source="telegram" {marcas}>\n{corpo}\n</channel>'


class Ponte:
    def __init__(self, cfg):
        self.cfg = cfg
        self.banco = tg.abrir_banco()
        self.memoria = Memoria(self.banco)
        self.motor = MOTORES[cfg.motor](cfg, self.memoria)
        self.acordar = asyncio.Event()
        # Turno interrompido por queda: volta para a fila, a menos que a resposta ja tenha saido.
        self.banco.execute("UPDATE caixa SET estado='pendente' WHERE estado='rodando'")
        self.banco.commit()

    # ------------------------------------------------------------ portaria
    def portaria(self, mensagem):
        chat, de = mensagem.get('chat') or {}, mensagem.get('from') or {}
        if chat.get('type') != 'private' or de.get('is_bot') or de.get('id') is None:
            return False
        quem = str(de['id'])
        acesso = tg.ler_acesso()
        if quem in acesso['allowFrom']:
            return True
        if acesso['dmPolicy'] != 'pairing':
            return False
        agora = time.time() * 1000
        pendentes = {c: p for c, p in acesso['pending'].items() if p.get('expiresAt', 0) > agora}
        codigo = next((c for c, p in pendentes.items() if p.get('senderId') == quem), None)
        if not codigo:
            if len(pendentes) >= 3:
                return False
            codigo = tg.novo_codigo()
            pendentes[codigo] = {'senderId': quem, 'chatId': str(chat.get('id')),
                                 'createdAt': agora, 'expiresAt': agora + 3600 * 1000}
        acesso['pending'] = pendentes
        tg.gravar_acesso(acesso)
        try:
            tg.chamar('sendMessage', {'chat_id': str(chat.get('id')), 'text':
                      f'Pareamento necessario. No servidor, o dono roda:\n\n'
                      f'python3 {Path(__file__).resolve()} aprovar {codigo}'})
        except tg.ErroTelegram as e:
            registrar('nao consegui mandar o codigo de pareamento:', e)
        return False

    def guardar(self, mensagem):
        carga = montar_carga(mensagem)
        chave = f"{carga['meta']['chat_id']}:{carga['meta']['message_id']}"
        novo = self.banco.execute('INSERT OR IGNORE INTO caixa (chave,carga,estado,criada) VALUES (?,?,?,?)',
                                  (chave, json.dumps(carga, ensure_ascii=False), 'pendente', time.time())).rowcount
        self.banco.commit()
        return bool(novo)

    async def leitor(self):
        proximo = int(self.memoria.ler('proximo_update') or 0)
        while True:
            try:
                lote = await asyncio.to_thread(tg.chamar, 'getUpdates', {
                    'offset': proximo, 'timeout': 50, 'allowed_updates': ['message']}, 70)
            except tg.ErroTelegram as e:
                if 'onflict' in str(e):
                    registrar('OUTRO LEITOR NO MESMO BOT (plugin oficial ou outra ponte). Desligue o outro.')
                else:
                    registrar('leitura do Telegram falhou:', e)
                await asyncio.sleep(10)
                continue
            for item in lote or []:
                proximo = max(proximo, int(item.get('update_id', 0)) + 1)
                mensagem = item.get('message')
                if mensagem and self.portaria(mensagem) and self.guardar(mensagem):
                    self.acordar.set()
            if lote:
                self.memoria.gravar('proximo_update', proximo)

    # ------------------------------------------------------------- preparo
    def _transcrever(self, caminho):
        comando = [p.replace('{arquivo}', caminho) for p in shlex.split(self.cfg.transcrever)]
        r = subprocess.run(comando, capture_output=True, text=True, timeout=900)
        return r.stdout.strip()

    async def preparar(self, carga):
        meta = carga['meta']
        foto = meta.pop('_foto', None)
        if foto:
            try:
                meta['image_path'] = await asyncio.to_thread(tg.baixar, foto)
            except tg.ErroTelegram as e:
                registrar('foto nao baixada:', e)
                meta['attachment_kind'], meta['attachment_file_id'] = 'photo', foto
        if self.cfg.transcrever and meta.get('attachment_kind') in ('voice', 'audio'):
            try:
                caminho = await asyncio.to_thread(tg.baixar, meta['attachment_file_id'])
                fala = await asyncio.to_thread(self._transcrever, caminho)
                if fala:
                    carga['content'] = f'[audio transcrito pela ponte] {fala}'
                    meta['audio_path'] = caminho
            except (tg.ErroTelegram, OSError, ValueError, subprocess.SubprocessError) as e:
                registrar('audio nao transcrito:', type(e).__name__)
        return carga

    # -------------------------------------------------------------- turnos
    async def digitando(self, chat):
        while True:
            try:
                await asyncio.to_thread(tg.chamar, 'sendChatAction', {'chat_id': chat, 'action': 'typing'}, 15)
            except tg.ErroTelegram:
                pass
            await asyncio.sleep(4)

    def respondeu(self, chat, desde):
        return self.banco.execute('SELECT 1 FROM entregas WHERE chat=? AND criada>=? LIMIT 1',
                                  (chat, desde)).fetchone() is not None

    async def avisar(self, chat, texto, responder_a=None, origem='ponte'):
        try:
            await asyncio.to_thread(tg.enviar_texto, chat, texto, responder_a)
            tg.anotar_entrega(self.banco, chat, origem, texto)
        except tg.ErroTelegram as e:
            registrar('nao consegui enviar ao Telegram:', e)

    async def atender(self, chave, carga, tentativas):
        chat = carga['meta']['chat_id']
        inicio = time.time()
        carga = await self.preparar(carga)
        texto = texto_do_turno(carga)
        if self.cfg.motor == 'codex':
            texto = LEMBRETE_CODEX + texto
        digitando = asyncio.create_task(self.digitando(chat))
        try:
            final = await self.motor.turno(texto)
        except MotorCaiu as e:
            registrar(f'turno {chave} caiu ({e}); tentativa {tentativas}')
            if self.respondeu(chat, inicio) or tentativas >= TENTATIVAS:
                if not self.respondeu(chat, inicio):
                    await self.avisar(chat, 'Tive um problema tecnico e nao consegui concluir este pedido. '
                                            'Pode mandar de novo?', carga['meta']['message_id'])
                return 'falhou'
            return 'pendente'
        except Exception as e:
            registrar(f'turno {chave} falhou: {type(e).__name__}: {e}')
            await self.motor.fechar()
            if not self.respondeu(chat, inicio):
                await self.avisar(chat, 'Tive um problema tecnico e nao consegui concluir este pedido. '
                                        'Pode mandar de novo?', carga['meta']['message_id'])
            return 'falhou'
        finally:
            digitando.cancel()
        # Rede de seguranca: turno que terminou sem nenhum reply nao deixa a pessoa no vacuo.
        if not self.respondeu(chat, inicio):
            await self.avisar(chat, final.strip() or 'Terminei, mas fiquei sem resposta para mostrar. '
                                                      'Pode repetir o pedido?', origem='final')
        return 'feito'

    async def trabalhador(self):
        while True:
            linha = self.banco.execute("SELECT chave,carga,tentativas FROM caixa WHERE estado='pendente' "
                                       'ORDER BY criada LIMIT 1').fetchone()
            if not linha:
                self.acordar.clear()
                await self.acordar.wait()
                continue
            chave, carga, tentativas = linha[0], json.loads(linha[1]), linha[2] + 1
            self.banco.execute("UPDATE caixa SET estado='rodando', tentativas=? WHERE chave=?", (tentativas, chave))
            self.banco.commit()
            estado = await self.atender(chave, carga, tentativas)
            self.banco.execute('UPDATE caixa SET estado=? WHERE chave=?', (estado, chave))
            self.banco.execute("DELETE FROM caixa WHERE estado IN ('feito','falhou') AND criada<?",
                               (time.time() - 30 * 86400,))
            self.banco.execute('DELETE FROM entregas WHERE criada<?', (time.time() - 30 * 86400,))
            self.banco.commit()

    async def rodar(self):
        eu = await asyncio.to_thread(tg.chamar, 'getMe')
        registrar(f"ponte ligada: bot @{eu.get('username')}, motor {self.cfg.motor}, pasta {self.cfg.pasta}")
        try:
            await asyncio.gather(self.leitor(), self.trabalhador())
        finally:
            await self.motor.fechar()


# -------------------------------------------------------------- comandos
def conferir():
    acesso = tg.ler_acesso()
    eu = tg.chamar('getMe')
    banco = tg.abrir_banco()
    fila = dict(banco.execute('SELECT estado, COUNT(*) FROM caixa GROUP BY estado').fetchall())
    print(f"bot: @{eu.get('username')}")
    print(f"acesso: {acesso['dmPolicy']}, {len(acesso['allowFrom'])} liberado(s), "
          f"{len(acesso['pending'])} pareamento(s) pendente(s)")
    print(f'fila: {fila or "vazia"}')


def aprovar(codigo):
    acesso = tg.ler_acesso()
    pedido = acesso['pending'].pop(codigo.strip().lower(), None)
    if not pedido:
        sys.exit('codigo nao encontrado (ou vencido). Peca para a pessoa mandar outra mensagem ao bot.')
    if pedido['senderId'] not in acesso['allowFrom']:
        acesso['allowFrom'].append(pedido['senderId'])
    acesso['dmPolicy'] = 'allowlist'
    acesso['pending'] = {}
    tg.gravar_acesso(acesso)
    print('liberado. O acesso ficou trancado na lista (allowlist): ninguem mais consegue parear.')
    try:
        tg.chamar('sendMessage', {'chat_id': pedido.get('chatId') or pedido['senderId'],
                                  'text': 'Pareado. Pode mandar a primeira mensagem.'})
    except tg.ErroTelegram as e:
        print('aviso: nao consegui confirmar pelo Telegram:', e)


def main():
    argumentos = sys.argv[1:]
    try:
        if argumentos[:1] == ['conferir']:
            return conferir()
        if argumentos[:1] == ['aprovar'] and len(argumentos) == 2:
            return aprovar(argumentos[1])
        if argumentos:
            sys.exit(__doc__)
        cfg = Config()
        if cfg.motor not in MOTORES:
            sys.exit('PONTE_MOTOR precisa ser claude ou codex')
        tg.token()
        tranca = trancar()  # noqa: F841  (fica aberta enquanto a ponte vive)
        cfg.gravar_mcp_json()
        asyncio.run(Ponte(cfg).rodar())
    except tg.ErroTelegram as e:
        sys.exit(f'ERRO: {e}')
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
