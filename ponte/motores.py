"""Os dois motores que a ponte sabe conduzir. Cada um fica VIVO entre as mensagens.

MotorClaude  Claude Code em modo de conversa continua (recurso oficial):
             claude -p --input-format stream-json --output-format stream-json
             Serve para quem usa chave de API ou gateway, onde o canal oficial
             do Telegram (--channels) nao liga.
MotorCodex   Codex em modo servidor (codex app-server --stdio, marcado como
             experimental pelo proprio Codex: pode mudar entre versoes).

Os dois recebem o texto de um turno e devolvem o texto final do agente.
"""
import asyncio
import json
import os
from contextlib import suppress

LIMITE_LINHA = 64 * 1024 * 1024


class MotorCaiu(RuntimeError):
    pass


def registrar(*partes):
    print(*partes, flush=True)


class _Processo:
    def __init__(self):
        self.processo = None
        self.tarefas = []

    def vivo(self):
        return self.processo is not None and self.processo.returncode is None

    async def _subir(self, comando, pasta, ambiente=None):
        self.processo = await asyncio.create_subprocess_exec(
            *comando, cwd=pasta, env=ambiente or os.environ.copy(), limit=LIMITE_LINHA,
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        self.tarefas = [asyncio.create_task(self._erros())]

    async def _erros(self):
        while True:
            bruto = await self.processo.stderr.readline()
            if not bruto:
                return
            linha = bruto.decode(errors='replace').strip()
            if linha:
                registrar('motor:', linha[:600])

    async def _escrever(self, objeto):
        if not self.vivo():
            raise MotorCaiu('o motor nao esta rodando')
        try:
            self.processo.stdin.write((json.dumps(objeto, ensure_ascii=False) + '\n').encode('utf-8'))
            await self.processo.stdin.drain()
        except (BrokenPipeError, ConnectionResetError):
            raise MotorCaiu('o motor fechou a entrada') from None

    async def fechar(self):
        proc, self.processo = self.processo, None
        if proc and proc.returncode is None:
            with suppress(ProcessLookupError):
                proc.terminate()
            try:
                await asyncio.wait_for(proc.wait(), 10)
            except asyncio.TimeoutError:
                with suppress(ProcessLookupError):
                    proc.kill()
                await proc.wait()
        for t in self.tarefas:
            t.cancel()
            with suppress(asyncio.CancelledError, Exception):
                await t
        self.tarefas = []


class MotorClaude(_Processo):
    nome = 'claude'

    def __init__(self, cfg, memoria):
        super().__init__()
        self.cfg, self.memoria = cfg, memoria
        self.eventos = asyncio.Queue()
        self.retomou = False

    async def iniciar(self):
        if self.vivo():
            return
        await self.fechar()
        self.eventos = asyncio.Queue()
        comando = [self.cfg.claude_bin, '-p', '--input-format', 'stream-json', '--output-format', 'stream-json',
                   '--verbose', '--mcp-config', str(self.cfg.mcp_json)]
        sessao = self.memoria.ler('sessao_claude')
        self.retomou = bool(sessao)
        if sessao:
            comando += ['--resume', sessao]
        if self.cfg.livre:
            comando.append('--dangerously-skip-permissions')
        else:
            comando += ['--allowedTools', 'mcp__telegram__reply,mcp__telegram__react,'
                        'mcp__telegram__edit_message,mcp__telegram__download_attachment']
        if self.cfg.modelo:
            comando += ['--model', self.cfg.modelo]
        if self.cfg.esforco:
            comando += ['--effort', self.cfg.esforco]
        await self._subir(comando, self.cfg.pasta)
        self.tarefas.append(asyncio.create_task(self._saida()))
        registrar('motor claude ligado' + (' (retomando a conversa)' if sessao else ''))

    async def _saida(self):
        try:
            while True:
                bruto = await self.processo.stdout.readline()
                if not bruto:
                    break
                try:
                    evento = json.loads(bruto)
                except ValueError:
                    continue
                if isinstance(evento, dict):
                    await self.eventos.put(evento)
        finally:
            await self.eventos.put({'type': '_fim'})

    async def turno(self, texto):
        try:
            return await self._turno(texto)
        except MotorCaiu:
            if not self.retomou:
                raise
            # A conversa guardada nao existe mais (pasta limpa, outra maquina): comeca uma nova.
            registrar('nao deu para retomar a conversa antiga: comecando uma nova')
            self.memoria.gravar('sessao_claude', '')
            await self.fechar()
            return await self._turno(texto)

    async def _turno(self, texto):
        await self.iniciar()
        await self._escrever({'type': 'user', 'message': {'role': 'user', 'content': [{'type': 'text', 'text': texto}]}})
        while True:
            evento = await self.eventos.get()
            tipo = evento.get('type')
            if tipo == '_fim':
                await self.fechar()
                raise MotorCaiu('o Claude Code encerrou no meio do turno')
            if evento.get('session_id') and evento['session_id'] != self.memoria.ler('sessao_claude'):
                self.memoria.gravar('sessao_claude', evento['session_id'])
            if tipo == 'result':
                self.retomou = False
                return str(evento.get('result') or '')


class MotorCodex(_Processo):
    nome = 'codex'

    def __init__(self, cfg, memoria):
        super().__init__()
        self.cfg, self.memoria = cfg, memoria
        self.avisos = asyncio.Queue()
        self.espera = {}
        self.conta = 0
        self.conversa = None

    async def iniciar(self):
        if self.vivo():
            return
        await self.fechar()
        self.avisos, self.espera, self.conversa = asyncio.Queue(), {}, None
        comando = [self.cfg.codex_bin, 'app-server',
                   '-c', 'mcp_servers.telegram.command=' + json.dumps(self.cfg.python),
                   '-c', 'mcp_servers.telegram.args=' + json.dumps([str(self.cfg.mcp_servidor)]),
                   '--stdio']
        await self._subir(comando, self.cfg.pasta)
        self.tarefas.append(asyncio.create_task(self._saida()))
        await self.pedir('initialize', {'protocolVersion': '2024-11-05', 'capabilities': {},
                                        'clientInfo': {'name': 'ponte-telegram', 'version': '1.0.0'}}, 90)
        await self._escrever({'jsonrpc': '2.0', 'method': 'initialized', 'params': {}})
        registrar('motor codex ligado')

    async def _saida(self):
        try:
            while True:
                bruto = await self.processo.stdout.readline()
                if not bruto:
                    break
                try:
                    m = json.loads(bruto)
                except ValueError:
                    continue
                if not isinstance(m, dict):
                    continue
                if 'id' in m and 'method' not in m:
                    futuro = self.espera.get(m['id'])
                    if futuro and not futuro.done():
                        futuro.set_result(m)
                elif 'id' in m:
                    # O Codex pediu algo a ponte (uma aprovacao, por exemplo). A ponte nao decide nada.
                    with suppress(MotorCaiu):
                        await self._escrever({'jsonrpc': '2.0', 'id': m['id'],
                                              'error': {'code': -32601, 'message': 'a ponte nao atende pedidos'}})
                else:
                    await self.avisos.put(m)
        finally:
            for futuro in self.espera.values():
                if not futuro.done():
                    futuro.set_exception(MotorCaiu('o Codex encerrou'))
            await self.avisos.put({'method': '_fim'})

    async def pedir(self, metodo, parametros, espera=60):
        self.conta += 1
        numero = self.conta
        futuro = asyncio.get_running_loop().create_future()
        self.espera[numero] = futuro
        try:
            await self._escrever({'jsonrpc': '2.0', 'id': numero, 'method': metodo, 'params': parametros})
            resposta = await asyncio.wait_for(futuro, espera)
        except asyncio.TimeoutError:
            raise MotorCaiu(f'o Codex nao respondeu a {metodo}') from None
        finally:
            self.espera.pop(numero, None)
        if 'error' in resposta:
            raise RuntimeError(str((resposta['error'] or {}).get('message') or 'erro do Codex'))
        return resposta.get('result') or {}

    def _politica(self):
        if self.cfg.livre:
            return 'danger-full-access', {'type': 'dangerFullAccess'}
        return 'workspace-write', {'type': 'workspaceWrite'}

    async def _conversa(self):
        if self.conversa:
            return self.conversa
        guardada = self.memoria.ler('conversa_codex')
        if guardada:
            try:
                await self.pedir('thread/resume', {'threadId': guardada, 'cwd': str(self.cfg.pasta),
                                                   'excludeTurns': True})
                self.conversa = guardada
                return guardada
            except RuntimeError as e:
                if isinstance(e, MotorCaiu):
                    raise
                registrar('nao deu para retomar a conversa antiga do Codex: comecando uma nova')
        r = await self.pedir('thread/start', {'cwd': str(self.cfg.pasta), 'approvalPolicy': 'never',
                                              'sandbox': self._politica()[0]}, 90)
        self.conversa = (r.get('thread') or {}).get('id') or r.get('threadId')
        if not self.conversa:
            raise MotorCaiu('o Codex nao devolveu a conversa')
        self.memoria.gravar('conversa_codex', self.conversa)
        return self.conversa

    @staticmethod
    def _final(itens):
        candidatos = []
        for item in itens or []:
            if item.get('type') == 'agentMessage' and item.get('text'):
                if item.get('phase') == 'final_answer':
                    return item['text']
                if item.get('phase') != 'commentary':
                    candidatos.append(item['text'])
        return candidatos[-1] if candidatos else ''

    async def turno(self, texto):
        await self.iniciar()
        conversa = await self._conversa()
        p = {'threadId': conversa, 'input': [{'type': 'text', 'text': texto}], 'cwd': str(self.cfg.pasta),
             'approvalPolicy': 'never', 'sandboxPolicy': self._politica()[1]}
        if self.cfg.modelo:
            p['model'] = self.cfg.modelo
        if self.cfg.esforco:
            p['effort'] = self.cfg.esforco
        r = await self.pedir('turn/start', p, 90)
        turno = (r.get('turn') or {}).get('id') or r.get('turnId')
        final = ''
        while True:
            aviso = await self.avisos.get()
            metodo, dados = aviso.get('method'), aviso.get('params') or {}
            if metodo == '_fim':
                await self.fechar()
                raise MotorCaiu('o Codex encerrou no meio do turno')
            if dados.get('threadId') not in (None, conversa):
                continue
            if (dados.get('turnId') or (dados.get('turn') or {}).get('id')) not in (None, turno):
                continue
            if metodo == 'item/completed':
                final = self._final([dados.get('item') or {}]) or final
            elif metodo == 'turn/completed':
                dono = dados.get('turn') or {}
                final = self._final(dono.get('items')) or final
                if dono.get('status') not in (None, 'completed'):
                    erro = (dono.get('error') or {}).get('message') or dono.get('status')
                    return final or f'O Codex nao concluiu o turno: {erro}'
                return final


MOTORES = {'claude': MotorClaude, 'codex': MotorCodex}
