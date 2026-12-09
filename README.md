# Agente

Monte um agente com nome, personalidade e memória, que conversa por Telegram e
usa **o que o Claude Code já faz de fábrica**. A pasta é o agente. A sessão viva
é a vida dele.

O agente que você vai criar tem o nome que **você** escolher. Neste manual ele
aparece como `<Nome>` (o nome de exibição, por exemplo `Maria`) e `<nome>` (a
versão técnica, por exemplo `maria`). O plugin, que é a ferramenta que constrói,
se chama `agente` e não muda: por isso os comandos são `/agente:setup`,
`/agente:connect` e `/agente:doctor`, sejam quantos agentes forem.

**Este manual assume que o destino é um servidor.** Um agente que só existe
enquanto uma janela está aberta no seu computador serve para aprender e para
testar, mas não é funcionário de ninguém. A Parte 2 é o coração daqui.

**Regra que vale para o manual inteiro: todo comando é digitado no terminal do
SERVIDOR onde o agente vai viver, e não no seu notebook nem no celular.** O
celular só serve para o Telegram. O quadro "ONDE cada coisa é feita", no começo
da seção 0.2, explica como chegar lá.

---

## Índice

- [Parte 0, antes de começar](#parte-0-antes-de-começar)
- [Parte 1, o núcleo (todo mundo faz)](#parte-1-o-núcleo-todo-mundo-faz)
- [Parte 2, colocar no ar 24 horas](#parte-2-colocar-no-ar-24-horas-o-caminho-padrão)
- [Parte 2B, sem assinatura (chave de API) ou com Codex: a ponte](#parte-2b-sem-assinatura-do-claude-chave-de-api-ou-com-codex-a-ponte-de-telegram)
- [Parte 3, a memória (é o que faz durar)](#parte-3-a-memória-é-o-que-faz-durar)
- [Parte 4, a disciplina que faz o agente confiável](#parte-4-a-disciplina-que-faz-o-agente-confiável)
- [Parte 5, os opcionais](#parte-5-os-opcionais)
- [Parte 6, quando dá errado](#parte-6-quando-dá-errado)
- [Parte 7, o que este repositório não resolve](#parte-7-o-que-este-repositório-não-resolve)
- [Parte 8, como saber que ficou igual](#parte-8-como-saber-que-ficou-igual)

---

# Parte 0, antes de começar

## 0.1 O que você vai construir

| | **Modo Servidor (o padrão)** | Modo Pessoal |
|---|---|---|
| Onde roda | num servidor Linux, 24 horas | no seu computador |
| O que segura de pé | serviço do systemd | uma janela de terminal aberta |
| No ar com a sua máquina desligada? | **sim** | não, computador dormindo é agente dormindo |
| Para quem | operação de trabalho, agente que atende gente | experimentar, aprender, aula |
| O que instala | este plugin, mais a unidade do systemd | só este plugin |

**O Modo Servidor é o caminho principal**, e é o que este manual detalha. O Modo
Pessoal continua aqui por um bom motivo: **é a forma mais rápida de provar que a
peça funciona antes de você mexer em systemd**. Depurar identidade, Telegram e
serviço ao mesmo tempo é o caminho mais longo que existe.

A recomendação prática: faça a Parte 1 inteira (vinte minutos, com a janela
aberta), veja o agente responder, e só então promova para serviço na Parte 2. O
núcleo é o mesmo nos dois, então nada do que você fizer na Parte 1 se perde.

## 0.2 Pré-requisitos

> ### ONDE cada coisa é feita (leia antes de digitar qualquer comando)
>
> **1. TERMINAL DO SERVIDOR: aqui você faz TODA a instalação.** Clonar o
> repositório, instalar o plugin, criar o agente, escrever o `.service`, ativar e
> operar. Tudo que está em bloco de comando neste manual é digitado **ali**, na
> máquina onde o agente vai morar, e em nenhum outro lugar.
>
> **Como abrir o terminal do servidor.** Se o servidor é remoto (o normal), você
> entra nele a partir do seu notebook ou PC com uma linha, trocando pelo usuário e
> pelo endereço que o seu provedor de servidor te passou:
>
> ```bash
> ssh usuario@ip-do-servidor
> ```
>
> Depois de entrar, o terminal passa a ser **o do servidor**. Dali em diante,
> cada bloco de comando do manual é colado **nessa mesma janela**. Para sair, digite
> `exit`. No Windows, o `ssh` roda no Prompt de Comando (tecla Windows, `cmd`,
> Enter) ou no Terminal do Windows.
>
> **2. CELULAR, no Telegram: só duas coisas.** Criar o bot no BotFather (Passo 4)
> e conversar com o bot depois que ele estiver no ar (mandar "oi", fazer as
> provas). Nenhum comando de instalação é digitado no celular.
>
> **O erro mais comum:** rodar os comandos no terminal do seu notebook ou PC em vez
> do servidor. O comando até funciona lá, e você acaba com o agente instalado na
> máquina errada, que dorme quando você fecha a tampa. Sinal de que você está no
> lugar errado: o nome que aparece antes do cursor (o prompt) é o do seu
> computador, e não o do servidor. Na dúvida, rode `hostname` e confira que o nome
> é o do servidor.
>
> Escolheu o Modo Pessoal (seção 0.1)? Então o seu "servidor" é o próprio
> computador: o terminal dele é o terminal do servidor, e o `ssh` não se aplica.

**Para todo mundo:**

| O que | Como conferir | Se faltar |
|---|---|---|
| Claude Code instalado e logado | `claude --version` | https://claude.com/claude-code |
| Assinatura Pro ou Max | esta sessão responde | com **chave de API** ou **Codex**, o Telegram entra pela ponte: [Parte 2B](#parte-2b-sem-assinatura-do-claude-chave-de-api-ou-com-codex-a-ponte-de-telegram) |
| Telegram no celular | você abre o app | é o canal de conversa |
| `git` | `git --version` | para clonar |

Referência conhecida boa do Claude Code: `2.1.251`. Mais antigo que isso, rode
`claude update` antes de começar.

**Para o Modo Servidor, acrescente:**

| O que | Como conferir | Por quê |
|---|---|---|
| Linux com systemd | `systemctl --version` | é ele que segura a sessão viva |
| Acesso `sudo` | `sudo -v` | a unidade vive em `/etc/systemd/system/` |
| O comando `script` | `which script` | o Claude Code precisa de terminal de verdade (Passo 9) |
| `curl` | `which curl` | é como a tarefa agendada entrega |
| Disco com folga | `df -h /home` | o canal acumula anexo (Passo 11) |

Faltando o `script`, instale o pacote `util-linux` (`sudo apt install util-linux`
ou `sudo dnf install util-linux`). Ele não é opcional, e o Passo 9 explica por
quê.

**Você não precisa ser administrador de sistemas.** Todo comando da Parte 2 vem
com o que ele faz, o que deve aparecer, e o que fazer quando não aparece. Se
alguma saída não bater com o descrito, pare ali e vá na Parte 6 em vez de
seguir.

## 0.3 As três perguntas que definem sua instalação

Responda antes de rodar qualquer coisa:

1. **Qual o nome do seu agente?** Passo 1.
2. **Servidor ou pessoal?** Se o agente vai trabalhar, é servidor: Parte 1 e
   depois Parte 2. Se é para experimentar, Parte 1 só.
3. **Vai querer algum opcional?** Áudio, Google, Google Ads, Meta. Todos ficam
   para a Parte 5, e nenhum é necessário para o agente funcionar. Se você não
   sabe, a resposta é não: dá para ligar depois, a qualquer momento.

## 0.4 O que instalar: ferramentas e repositórios, com o endereço de cada um

Esta é a lista completa do que o agente usa. **Não instale tudo:** instale o
básico, e o resto conforme o perfil. Para ver o que já existe na máquina e o que
falta, com o endereço e o comando de cada item:

```bash
bash ~/plugin-agente/conferir_ferramentas.sh                       # o básico
bash ~/plugin-agente/conferir_ferramentas.sh --perfil programador
bash ~/plugin-agente/conferir_ferramentas.sh --perfil conteudo
bash ~/plugin-agente/conferir_ferramentas.sh --ponte codex         # conta de API ou Codex
```

Ele **só confere e aponta**, não instala nada. Nos comandos abaixo, `apt` vale
para Ubuntu e Debian; em AlmaLinux, Rocky e Fedora troque por `dnf`.

**Básico, todo agente**

| Ferramenta | Para quê | Endereço oficial | Como instalar |
|---|---|---|---|
| Claude Code | o motor do agente | https://claude.com/claude-code | `npm install -g @anthropic-ai/claude-code` ou o instalador do site |
| Plugin oficial do Telegram | o canal de conversa (assinatura) | https://github.com/anthropics/claude-plugins-official | Passo 3 |
| bun | o plugin do Telegram roda nele | https://github.com/oven-sh/bun | `curl -fsSL https://bun.sh/install \| bash` |
| git, curl, python3, util-linux | clonar, agendar, portões, terminal do serviço | os pacotes do sistema | `sudo apt install git curl python3 util-linux` |
| Este repositório | o plugin `agente` | https://github.com/drtrafego/luana | Passo 2 |

**Parte da instalação padrão**

| Ferramenta | Para quê | Endereço oficial | Como instalar |
|---|---|---|---|
| Obsidian | a memória com busca | https://github.com/obsidianmd/obsidian-releases | `instalar_obsidian.sh` (Passo 10.1) |
| Habblaud | o escritório que mostra os agentes | https://github.com/marmottajr/habblaud | `instalar_habblaud.sh` (Passo 10.2) |
| Node.js 22.12+ | exigido pelo Habblaud e pelo Codex | https://nodejs.org ou https://github.com/nvm-sh/nvm | `nvm install 22` |
| ffmpeg | ouvir áudio, mexer em vídeo | https://ffmpeg.org | `sudo apt install ffmpeg` |
| Whisper | transcrever áudio na própria máquina | https://github.com/openai/whisper (mais leve: https://github.com/SYSTRAN/faster-whisper) | `pipx install openai-whisper` (seção 5.1) |

**Conta de chave de API ou agente no Codex** (Parte 2B)

| Ferramenta | Para quê | Endereço oficial | Como instalar |
|---|---|---|---|
| Ponte de Telegram | substitui o plugin oficial | pasta `ponte/` deste repositório | `instalar_ponte.sh` |
| Codex | o motor, se for esse o caso | https://github.com/openai/codex | `npm install -g @openai/codex` |

**Perfil programador**

| Ferramenta | Para quê | Endereço oficial | Como instalar |
|---|---|---|---|
| Skills da Anthropic | tela, teste em navegador, MCP, criar skill | https://github.com/anthropics/skills | já vêm em `perfis/anthropic/` |
| GitHub CLI (`gh`) | PR e leitura de repositório | https://github.com/cli/cli | `sudo apt install gh` |
| Playwright | testar a tela num navegador | https://github.com/microsoft/playwright | `npx playwright install --with-deps chromium` |
| pnpm, pytest | conforme o projeto | https://github.com/pnpm/pnpm, https://github.com/pytest-dev/pytest | `npm install -g pnpm`, `pipx install pytest` |

**Perfil conteúdo** (editor de vídeo e designer de motion)

| Ferramenta | Para quê | Endereço oficial | Como instalar |
|---|---|---|---|
| ffmpeg e ffprobe | base de todo vídeo | https://ffmpeg.org | `sudo apt install ffmpeg` |
| Whisper | legenda e corte por fala | https://github.com/openai/whisper | `pipx install openai-whisper` |
| Remotion | motion escrito em React | https://github.com/remotion-dev/remotion | `npx create-video@latest` (licença própria para empresa: confira) |
| HyperFrames | vídeo a partir de HTML e CSS | https://github.com/heygen-com/hyperframes | siga o README do repositório |
| three.js, React Three Fiber, Rapier | cena 3D e física | https://github.com/mrdoob/three.js, https://github.com/pmndrs/react-three-fiber, https://github.com/pmndrs/react-three-rapier | dentro do projeto Remotion, só se o pedido exigir |
| Pillow, librosa | quadros por código, batida da música | https://github.com/python-pillow/Pillow, https://github.com/librosa/librosa | `pip install pillow librosa` num venv |
| Playwright | gravar ou fotografar uma página | https://github.com/microsoft/playwright | `npx playwright install --with-deps chromium` |

**Tráfego e Google** (opcionais): skills do Google em
https://github.com/google/skills (seção 5.3) e o MCP da Meta (seção 5.4).

Tudo aqui é de terceiros, cada um com a sua licença. Baixe sempre do endereço
oficial acima, nunca de cópia.

---

# Parte 1, o núcleo (todo mundo faz)

Se o destino é o servidor, **faça esta parte já dentro dele**, conectado por SSH
(veja "ONDE cada coisa é feita", na seção 0.2).
Assim a pasta, o login e o canal do Telegram nascem no lugar definitivo, e você
não precisa migrar nada depois.

## Passo 1, escolher o nome

**Onde:** terminal do servidor.

**O que faz:** define como o agente se chama. Esse nome vai para a pasta, os
arquivos, o serviço e o jeito dele se apresentar. Trocar depois é chato, então
escolha com calma agora.

Você precisa de **duas versões do mesmo nome**:

- **Nome de exibição**, como ele se apresenta: `Maria`, `Tico`, `Jarvis`. Pode
  ter acento e maiúscula.
- **Nome técnico**, para pasta e serviço: `maria`, `tico`, `jarvis`. Precisa
  começar com letra minúscula e ter só letra minúscula, número, hífen e
  sublinhado. Sem acento, sem espaço.

**Comando** (confere formato e colisão de uma vez, trocando `maria` pelo seu):

```bash
NOME=maria
echo "$NOME" | grep -qE '^[a-z][a-z0-9_-]{1,30}$' && echo "formato ok" || echo "FORMATO INVALIDO"
systemctl list-unit-files 2>/dev/null | grep -q "^$NOME.service" && echo "JA EXISTE UM SERVICO COM ESSE NOME" || echo "nome livre"
id "$NOME" >/dev/null 2>&1 && echo "JA EXISTE UM USUARIO COM ESSE NOME" || echo "usuario livre"
```

**Deu certo se:** saiu `formato ok`, `nome livre` e `usuario livre`.

**Deu errado?** Formato inválido quer dizer acento, maiúscula ou espaço: escolha
outro. Nome já usado por serviço ou usuário quer dizer colisão: escolha outro, ou
seu agente vai brigar com algo que já existe. Evite também `claude`, `telegram`,
`network` e `systemd`, que confundem na hora de depurar.

## Passo 2, clonar o repositório

**Onde:** terminal do servidor. (Clonar no notebook é o erro mais comum deste passo.)

**O que faz:** traz o plugin para a máquina onde o agente vai viver.

**Comando:**

```bash
git clone https://github.com/drtrafego/luana.git ~/plugin-agente
ls ~/plugin-agente
```

**Deu certo se:** o `ls` mostra `skills`, `templates`, `.claude-plugin`,
`instalar.sh` e este `README.md`.

**Deu errado?** `git: command not found` quer dizer que falta o git. Erro de
permissão quer dizer que você não escreve em `~`: escolha outro destino.

**Atenção, e isso evita uma dor de cabeça no Passo 5:** esta pasta do plugin
**não é** a pasta do agente. São duas coisas separadas, e misturar as duas causa
o problema descrito lá. Recebeu isto num `.zip` em vez de clonar? Descompacte
numa pasta neutra e leia o `INSTALAR.md`.

## Passo 3, instalar o plugin no Claude Code

**Onde:** terminal do servidor, dentro do Claude Code (abra-o digitando `claude` no terminal do servidor).

**O que faz:** registra o plugin, que traz os comandos `/agente:setup`,
`/agente:connect` e `/agente:doctor`.

**Comando**, dentro do Claude Code, **um por vez**, esperando cada um terminar:

```
/plugin marketplace add ~/plugin-agente
/plugin install agente@agente
/plugin install telegram@claude-plugins-official
```

Depois **feche e reabra o Claude Code**, ou rode `/reload-plugins`.

**Deu certo se:** `claude plugin list` mostra os dois plugins, e digitar
`/agente:` oferece as três skills.

**Deu errado?** Duas falhas são comuns e nenhuma é grave:

- **"Unknown skill"** quer dizer que o plugin entrou no meio da sessão. Feche e
  reabra o Claude Code. Com pressa? Abra `skills/setup/SKILL.md` na pasta do
  plugin e siga o wizard na mão: o resultado é idêntico.
- **Comando bloqueado por permissão.** O Claude Code trata mexer na própria
  configuração como ação sensível, e isso é normal. Comando de barra digitado por
  você no chat sempre funciona: digite você mesmo em vez de pedir para o
  assistente rodar.

## Passo 4, criar o bot no Telegram

**Onde:** celular, no Telegram.

**O que faz:** cria o bot que é a porta de entrada do agente, e devolve o
**token**, a chave que autoriza falar por ele. Você faz isto no Telegram do
celular (ou do computador), não no servidor. Leva uns 3 minutos.

O BotFather vai pedir **duas coisas parecidas e diferentes**, e é aqui que quase
todo mundo se atrapalha:

| | **Nome de exibição** | **Username (o @)** |
|---|---|---|
| O que é | o nome que aparece no topo da conversa | o endereço único do bot no Telegram |
| Exemplo | `Maria Assistente` | `maria_do_fulano_bot` |
| Espaço e acento | pode | **não pode** |
| Pode repetir o de outro bot | pode | **não pode**, é único no Telegram inteiro |
| Precisa terminar em `bot` | não | **sim, obrigatório** |

O BotFather responde em inglês. Não tem versão em português, e está tudo bem: as
frases que aparecem estão abaixo, para você reconhecer.

**Comando**, no Telegram:

1. **Abra o BotFather.** Toque na lupa (busca), digite `BotFather` e escolha o
   perfil **@BotFather** que tem o **selo azul** de verificado ao lado do nome.
   Existem perfis falsos com nome parecido (sem selo, ou com letra trocada). O
   verdadeiro nunca pede a sua senha nem o código de login do Telegram. Abra a conversa e toque em
   **Iniciar** (em inglês, **Start**).
2. **Mande `/newbot`.** Ele responde algo como *"Alright, a new bot. How are we
   going to call it? Please choose a name for your bot."*
3. **Informe o nome de exibição.** É o que vai aparecer na conversa. Pode ter
   espaço, maiúscula e acento. Exemplo: `Maria Assistente`. Se quiser mudar
   depois, dá (`/setname` no BotFather).
4. **Informe o username.** Ele responde *"Now let's choose a username for your
   bot. It must end in `bot`."* As regras:
   - termina em `bot` (`maria_do_fulano_bot`, `mariabot`);
   - de 5 a 32 caracteres;
   - só letras **sem acento**, números e sublinhado (`_`). Sem espaço, sem hífen;
   - único no Telegram inteiro, então nomes curtos e óbvios já estão tomados.
     Ponha algo seu no meio, como o seu nome.

   Atenção: o username **NÃO pode ser trocado depois** (o nome de exibição pode). Escolha com calma.

   Exemplos que **dão erro**, e por quê:
   - `maria do fulano bot`, tem espaço;
   - `maria_do_fulano`, não termina em `bot`;
   - `joão_bot`, tem acento (`joao_bot` passa).

   Se aparecer *"Sorry, this username is already taken"*, o username está certo
   mas alguém já usou. Invente outro, o `@` não precisa ser bonito.
   *"Sorry, this username is invalid"* quer dizer que quebrou uma das regras
   acima. Ele sempre pergunta de novo, é só mandar outro.
   Se aparecer qualquer outra frase começando com "Sorry", leia: ela diz o que faltou (por exemplo, terminar em bot). Depois mande outro username.
5. **Copie o token.** Quando dá certo, ele responde *"Done! Congratulations on
   your new bot"* e mais abaixo *"Use this token to access the HTTP API:"*. O
   token é a linha logo depois: um **número, dois-pontos e uma sequência longa de
   letras e números, que pode ter _ ou -**, mais ou menos assim:

   ```
   1234567890:AAH...(mais uns 30 caracteres)
   ```

   Toque e segure na linha para copiar. **Copie a linha inteira**, do primeiro
   número até o último caractere, **sem espaço** antes nem depois e sem pegar o
6. **Deixe a conversa do BotFather aberta e siga.** O token continua escrito nela, então não precisa guardar em outro lugar. Quando chegar no Passo 6.1, volte aqui, toque e segure na linha do token e copie de novo. Se a conversa sumir, mande `/token` ao BotFather: ele gera um token novo, e é esse que você grava. O link `t.me/<seu_username>` que ele mostra é o seu bot; toque nele, você vai mandar a primeira mensagem no Passo 6.3. **Ele fica mudo até lá, e isso é normal**: o agente só responde depois de acordado no Passo 6.

**Deu certo se:** você tem o token copiado (ou sabe voltar na conversa do BotFather para copiar de novo) e consegue abrir a conversa do bot pelo @username.

**Deu errado?**

- **"Sorry, this username is already taken" ou "is invalid".** Veja as regras do
  item 4 e mande outro username. O nome de exibição não precisa mudar.
- **Não achei o BotFather com selo azul.** Busque exatamente `@BotFather`. Se
  aparecer mais de um, use só o que tem o selo azul. Sem selo, não use: pode ser
  falso.
- **Criei o bot errado ou com o nome errado.** Sem problema: mande `/newbot` de
  novo e crie outro. Para apagar o errado, mande `/deletebot` e escolha o bot.
- **Perdi o token.** Mande `/token` ao BotFather, escolha o bot e ele gera um token novo. Grave o novo.
- **O token não funcionou depois (bot mudo ou "unauthorized").** Quase sempre é
  espaço sobrando no começo ou no fim, ou um pedaço cortado. Copie de novo, a
  linha inteira, e grave outra vez.

**O token é a chave do bot.** Quem tem ele fala pelo seu agente: não mande para
ninguém, não poste em grupo, não coloque em print. Vazou? No BotFather,
`/token` gera um token novo. Grave o novo.

## Passo 5, criar o agente

**Onde:** terminal do servidor.

**O que faz:** cria a pasta do agente e escreve os arquivos de identidade,
memória e socorro, com o nome que você escolheu.

Dois caminhos, mesmo resultado:

**Caminho A, o script** (recomendado no servidor):

```bash
bash ~/plugin-agente/instalar.sh
```

Ele pergunta o nome de exibição, o nome técnico, **qual agente você vai montar**
(geral, programador ou conteúdo e marketing, ver a Parte 4.6) e a pasta, valida
tudo, escreve os arquivos, copia as skills do perfil escolhido e, se você disser
que é servidor, **gera o `<nome>.service` pronto**
para conferir e copiar no Passo 9. O script **não escreve em `/etc`**: essa parte
fica na sua mão, de propósito, porque ninguém deveria rodar de olhos fechados um
script que mexe na configuração do sistema.

**Caminho B, o wizard** (recomendado no Windows e para quem está começando):

```
/agente:setup
```

Ele conduz passo a passo, pergunta nome, personalidade e qual agente montar,
escreve os arquivos e emenda no pareamento do Telegram.

**Deu certo se:** a pasta do agente tem esta cara:

```
<pasta do agente>/
├── CLAUDE.md              identidade: quem ele é, como fala, as regras dele
├── working-memory.md      o caderno do agora
├── TROUBLESHOOTING.md     guia de socorro, em português, para leigo
├── memoria/
│   └── MEMORY.md          o sumário do livro (só índice)
├── diario/                um arquivo por dia, AAAA-MM-DD.md
└── .claude/skills/        só nos perfis programador e conteúdo: uma pasta por skill
```

**Deu errado?** Wizard travado no meio deixa os arquivos já escritos: rode de
novo e diga o que já existe. Script reclamando do nome: volte ao Passo 1.

**Duas regras da pasta, e as duas já causaram problema real:**

1. **A pasta é só do agente.** Nada de zip do instalador, nada da pasta do
   plugin, nada de outro projeto dentro dela.
2. **Não abra sessões avulsas do Claude Code dentro dela.** O religar usa
   `--continue`, que retoma a sessão **mais recente** daquela pasta. Uma sessão
   solta ali é retomada no lugar do agente, e a conversa dele fica para trás.

## Passo 6, primeira partida, parear e trancar a porta

**Onde:** terminal do servidor. A única exceção é mandar mensagem para o bot no 6.3, que você faz do celular, no Telegram.

**O que faz:** acorda o agente pela primeira vez, autoriza o seu Telegram e fecha
a porta para o resto do mundo, na mesma ação.

**6.1 Grave o token.** Dentro do Claude Code:

```
/telegram:configure
```

O token vai para `~/.claude/channels/telegram/.env`, assim:

```
TELEGRAM_BOT_TOKEN=<COLE AQUI O TOKEN DO BOTFATHER>
```

**6.2 Acorde o agente**, uma linha só, num terminal novo:

```bash
cd "<pasta do agente>" && claude --channels plugin:telegram@claude-plugins-official
```

Só no Modo Pessoal, num computador Windows, o terminal é o Prompt de Comando
(tecla Windows, `cmd`, Enter) e a linha leva `/d`: `cd /d "<pasta>" && claude --channels ...`.

Essa janela **é** o agente acordado. Enquanto ela estiver aberta, ele está vivo.

**6.3 Pareie.** Mande qualquer mensagem para o seu bot pelo Telegram. Um código
de pareamento aparece na janela. Aprove com:

```
/telegram:access
```

**6.4 Tranque, agora e não depois.** O arquivo
`~/.claude/channels/telegram/access.json` precisa terminar assim:

```json
{
  "dmPolicy": "allowlist",
  "allowFrom": ["<SEU CHAT ID NUMÉRICO>"],
  "groups": {},
  "pending": {}
}
```

Com `dmPolicy` em `allowlist`, ninguém mais gera código de pareamento e só o seu
Telegram fala com o agente. Para liberar outra pessoa depois: destranque, pareie,
tranque de novo.

**Deu certo se:** você mandou "oi", ele respondeu, e o `access.json` tem o seu
chat id em `allowFrom` com a política em `allowlist`.

**Deu errado?** Nada acontecendo, confira se o comando tinha o pedaço
`--channels`. No Windows, pode aparecer aviso do Defender ou do firewall: é
**Permitir acesso**, e sem isso o bot não fala com o Telegram.

**Onde achar o seu chat id, e uma armadilha real.** Documentação antiga manda ler
o nome do arquivo dentro de `~/.claude/channels/telegram/approved/`. Esse
diretório é transitório e **pode estar vazio com tudo funcionando**: é o caso da
instalação de referência, `approved/` vazio e o agente no ar há meses. A fonte
confiável é o `allowFrom` do `access.json`:

```bash
python3 -c "import json,os;print(json.load(open(os.path.expanduser('~/.claude/channels/telegram/access.json')))['allowFrom'][0])"
```

Guarde esse número. Ele volta na Parte 3, e é lá que ler do lugar errado quebra
sem dar erro.

## Passo 7, as três provas

**Onde:** as mensagens para o bot, no celular (Telegram); abrir arquivos e digitar na janela do agente, no terminal do servidor.

**O que faz:** prova que funciona de verdade. Não confie no comando que você
rodou, abra o resultado.

**Prova 1, a personalidade certa.** Mande "oi" pelo Telegram.

- **Deu certo se:** a resposta chega **e soa como a personalidade escolhida**.
- **Deu errado?** Resposta genérica quer dizer que o `CLAUDE.md` não foi lido:
  confira se ele está na pasta certa e reinicie a janela.

**Prova 2, é a mesma conversa nos dois lugares.** Digite na janela do terminal:
"de que a gente estava falando?".

- **Deu certo se:** ele responde lembrando do "oi" do Telegram. São a mesma
  cabeça, muda só a porta de entrada.
- **Deu errado?** Ele não lembrar quer dizer janela em outra pasta, ou mais de
  uma sessão na mesma pasta.

**Prova 3, ele anota o que importa.** Conte um fato pelo Telegram ("meu cachorro
chama Bidu") e abra o `working-memory.md`.

- **Deu certo se:** o fato está lá, escrito por ele.
- **Deu errado?** A seção de memória do `CLAUDE.md` não pegou. Rode
  `/agente:doctor`.

Passou nas três? **O núcleo está pronto.** Se o destino é o servidor, **feche
esta janela agora** e siga para a Parte 2: deixar a janela aberta enquanto o
serviço sobe é exatamente como se cria o erro 409.

Se você vai ficar no Modo Pessoal, guarde o comando de religar, que é o que você
vai usar todo dia:

```bash
cd "<pasta do agente>" && claude --continue --channels plugin:telegram@claude-plugins-official
```

Quer dois cliques em vez de comando? Peça ao próprio agente: "cria um atalho na
minha área de trabalho pra te acordar". Ele escreve o arquivo para você.

---

# Parte 2, colocar no ar 24 horas (o caminho padrão)

Aqui o agente deixa de depender de uma janela aberta. O systemd passa a segurar a
sessão: sobe sozinho no boot, levanta quando cai, e continua a mesma conversa.

Faça esta parte depois que as três provas do Passo 7 passaram.

## Passo 8, onde o agente vive: usuário, pasta e permissão

**Onde:** terminal do servidor.

**O que faz:** cria uma conta dedicada só para o agente.

**Isto não é formalidade, e é o passo de segurança do manual.** Tem uma
segunda razão, menos óbvia: usuário separado dá `$HOME` separado, e é o
`$HOME` que decide duas coisas que colidem em silêncio se dois agentes
dividirem o mesmo login — a pasta de configuração do canal do Telegram
(`~/.claude/channels/telegram`, com o token e o pareamento de CADA bot) e o
login do próprio Claude Code (`~/.claude/.credentials.json`, cujo refresh
token rotaciona e derruba QUALQUER OUTRO agente que esteja usando o mesmo
arquivo). Pule este passo achando que é só sobre segurança, e o segundo
agente que você instalar nessa máquina compartilhando usuário vai ficar mudo
sem erro nenhum explicando por quê.

No Passo 9 o
agente roda com `--dangerously-skip-permissions`, ou seja: **executa comando e
escreve arquivo sem pedir licença a ninguém**. Num servidor não há quem clique
"permitir", então essa flag é obrigatória. A consequência é direta: **o agente
pode fazer tudo o que o usuário dele pode fazer.**

**Por que não rodar como root**, dito sem rodeio: como root, "tudo o que o
usuário pode fazer" inclui apagar o sistema, ler as credenciais de todos os
outros serviços da máquina, e derrubar coisas que não têm nada a ver com ele. Um
comando mal formado deixa de ser um erro e vira um incidente. Com um usuário
comum, o estrago fica dentro da pasta dele.

**A armadilha que faz isso acontecer por acidente:** se você **esquecer a linha
`User=` no arquivo do serviço, o systemd roda como root**. Não avisa, não
reclama, e o agente funciona igual. Confira essa linha antes de ativar.

**Comando:**

```bash
sudo useradd -m -s /bin/bash <nome>          # usuário dedicado, com HOME próprio
sudo mkdir -p /opt/agentes/<nome>
sudo chown -R <nome>:<nome> /opt/agentes/<nome>
sudo chmod 700 /opt/agentes/<nome>           # só o agente lê a própria memória
```

Agora confirme o ambiente **do usuário novo**, que é o que o serviço vai usar:

```bash
sudo -u <nome> bash -lc 'which claude; echo $HOME; claude --version'
```

**Deu certo se:** as três linhas respondem: o caminho do binário (costuma ser
`/usr/local/bin/claude`), o HOME do usuário novo, e a versão. Anote os dois
primeiros, porque entram no serviço.

**Deu errado?**

- `which claude` não acha nada: o binário está instalado só no seu login.
  Descubra o caminho real com `which claude` no seu usuário e use o caminho
  absoluto no Passo 9.
- `claude --version` pede login: o Claude Code precisa estar logado **para esse
  usuário**. Entre com `sudo -u <nome> -i`, faça o login uma vez, e saia. Sem
  isso o serviço sobe e para pedindo autenticação, num laço.

**Atenção:** esse usuário **não deve ter `sudo`**. Se você criou e depois
adicionou ao grupo de administradores "para facilitar", desfaça: você acabou de
transformar o agente em root com passos extras.

**A pasta do agente e o HOME do usuário precisam bater com o que o Passo 5
criou.** Se você fez a Parte 1 logado como você mesmo, mova a pasta para
`/opt/agentes/<nome>` e ajuste o dono com o `chown` acima. E copie a configuração
do canal, que mora no HOME:

```bash
sudo cp -r ~/.claude/channels /home/<nome>/.claude/
sudo chown -R <nome>:<nome> /home/<nome>/.claude
sudo chmod 600 /home/<nome>/.claude/channels/telegram/.env
```

## Passo 9, escrever o `<nome>.service`

**Onde:** terminal do servidor.

**O que faz:** ensina o systemd a manter o agente vivo.

**Comando:** crie `/etc/systemd/system/<nome>.service` e o wrapper que ele
chama, trocando os placeholders. Se você usou o `instalar.sh`, os dois arquivos
já estão gerados: confira e copie.

⚠️ **O `ExecStart` não chama o `claude` direto: chama um wrapper.** Se ele
chamar `claude --continue` direto no primeiro boot, sem nenhuma conversa
gravada ainda, o Claude sai com "No conversation found to continue" e, com
`Restart=always`, isso vira um laço de reinício antes mesmo da primeira
conversa acontecer. O wrapper só passa `--continue` quando já existe um
`.jsonl` na pasta do projeto.

`/opt/agentes/<nome>/iniciar_<nome>.sh`:

```bash
#!/usr/bin/env bash
PROJ="$HOME/.claude/projects/-opt-agentes-<nome>"
CONT=""
ls "$PROJ"/*.jsonl >/dev/null 2>&1 && CONT="--continue"

exec /usr/bin/script -qfec \
  "/usr/local/bin/claude $CONT --channels plugin:telegram@claude-plugins-official --dangerously-skip-permissions" \
  "$HOME/<nome>-tty.log"
```

```bash
chmod +x /opt/agentes/<nome>/iniciar_<nome>.sh
```

```ini
[Unit]
Description=Agente <Nome> - Claude Code Telegram
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=<nome>
WorkingDirectory=/opt/agentes/<nome>
ExecStart=/opt/agentes/<nome>/iniciar_<nome>.sh
Restart=always
RestartSec=10
Environment=HOME=/home/<nome>
Environment=PATH=/home/<nome>/.bun/bin:/home/<nome>/.local/bin:/usr/local/bin:/usr/bin:/usr/local/sbin:/usr/sbin

[Install]
WantedBy=multi-user.target
```

**Deu certo se:** `sudo systemd-analyze verify /etc/systemd/system/<nome>.service`
não reclama de nada.

**Deu errado?** Erro de sintaxe quase sempre é aspas do `ExecStart`: o comando
inteiro do Claude fica **dentro** das aspas duplas, e o arquivo de log fica fora.

### Cada linha que importa, e por que ela está aí

**`--continue`, o que faz o agente lembrar de tudo.** Retoma a MESMA conversa da
pasta em vez de abrir uma nova. Sem ele, cada reinício começa um agente amnésico,
que perdeu o fio do que estava fazendo. E com `Restart=always` os reinícios
acontecem: queda de rede, atualização, reboot. É a flag mais importante da linha,
e é ela que faz a memória entre reinícios existir.

**`--channels plugin:telegram@claude-plugins-official`, sem ele o bot fica
mudo.** É o que anexa o canal. Sem essa flag o processo sobe normalmente, o
`systemctl status` diz `active (running)`, e **nada chega no Telegram**. Bot
emudeceu depois de você mexer no serviço? Confira esta flag primeiro.

**`WorkingDirectory=`, a identidade do agente.** É dele que saem o `CLAUDE.md`, a
memória e a sessão que o `--continue` retoma. Apontar para a pasta errada dá um
agente sem personalidade e sem passado, e o sintoma é confuso: ele responde, mas
como se fosse outro.

**`Restart=always` e `RestartSec=10`.** Caiu (rede, memória, erro), o systemd
sobe de novo em dez segundos. Junto com o `--continue`, o agente volta na mesma
conversa. É o que transforma "programa que roda" em "serviço que fica no ar".

**`/usr/bin/script -qfec "..." <arquivo de log>`, o pulo do gato.** O Claude Code
espera um terminal de verdade. Sob o systemd não existe TTY, e sem esse embrulho
a sessão se comporta de forma errática ou não sobe. O `script` cria um pseudo
terminal, roda o comando dentro dele e ainda grava tudo num log. Não remova por
parecer supérfluo: é ele que segura a peça.

**`--dangerously-skip-permissions`, necessário e perigoso.** Explicado no Passo 8:
sem ela o agente trava esperando uma aprovação que ninguém vai dar; com ela, o
Passo 8 deixa de ser opcional.

**`User=`.** Sem esta linha o serviço roda como **root**. Confira que ela está
lá e que aponta para o usuário dedicado.

**`Environment=HOME=...`, o esquecimento clássico.** O systemd não herda o seu
ambiente. Sem `HOME`, o Claude Code não acha `~/.claude`: não acha login, nem
plugins, nem canal do Telegram, nem memória. O sintoma é um serviço reiniciando
em laço sem explicação clara.

**`Environment=PATH=...`, o segundo esquecimento clássico.** O PATH do systemd é
mínimo. Inclua o diretório do binário `claude` e o do runtime do plugin do
Telegram, que usa `bun`.

**Duas flags opcionais que a instalação de referência usa:** `--model` e
`--effort` fixam modelo e esforço de raciocínio (por exemplo
`--model claude-opus-5 --effort max`), e `--debug` deixa o log verboso enquanto
você ajusta. Nenhuma das três é necessária para funcionar.

## Passo 10, ativar e provar que está no ar

**Onde:** terminal do servidor. A prova final (mandar mensagem e receber resposta) é no celular, no Telegram.

**O que faz:** liga o serviço, garante que ele volta sozinho depois de um reboot,
e confirma com evidência que está de pé.

**Comando:**

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now <nome>.service
```

O `enable` é o que faz o serviço **subir sozinho quando o servidor reiniciar**. O
`--now` liga agora, sem esperar o próximo boot.

**Deu certo se** os cinco comandos abaixo responderem assim:

```bash
systemctl is-enabled <nome>.service                   # enabled  (sobe no boot)
systemctl is-active  <nome>.service                   # active   (está rodando)
pgrep -af "claude .*--channels" | wc -l               # 1, nunca 2
journalctl -u <nome>.service -n 30 --no-pager         # sem laço de reinício
find /opt/agentes/<nome> -name CLAUDE.md              # a pasta certa está lá
```

**E a prova que vale mais que todas:** mande uma mensagem pelo Telegram e receba
a resposta. **Serviço ativo com bot mudo é o estado de falha mais comum**, e
nenhum comando de status pega isso.

Confirme também que a conversa está sendo gravada, porque é dela que o
`--continue` vive:

```bash
ls -lt /home/<nome>/.claude/projects/<pasta-com-traços>/*.jsonl | head -3
```

O `<pasta-com-traços>` é o caminho da pasta do agente com as barras viradas
traços: `/opt/agentes/maria` vira `-opt-agentes-maria`. O `.jsonl` mais recente
precisa ter sido **modificado agora**, depois da sua última mensagem.

**Deu errado?** Serviço reiniciando em laço, vá para a Parte 6, que lista os
quatro suspeitos na ordem.

## Passo 10.1, instalar o Obsidian (a memória com busca, desde o primeiro dia)

**Onde:** terminal do servidor.

**O que faz:** instala o Obsidian na máquina do agente, apontando para a pasta
`memoria/` dele. O livro de memória (Parte 3) já é feito de arquivos de texto
comuns; o Obsidian lê exatamente esse tipo de pasta e acrescenta **busca no
cofre inteiro** e **ligações entre notas** (`[[nome-da-nota]]`). O agente passa
a achar o que já sabe em um comando, em vez de abrir arquivo por arquivo.

**Faz parte da instalação, não é opcional:** agente que começa com o Obsidian
escreve as notas no formato certo desde a primeira, e não precisa arrumar a
memória depois. Não precisa de conta, de sincronização nem de nada na nuvem: a
memória continua sendo só os arquivos da pasta.

```bash
sudo bash ~/plugin-agente/instalar_obsidian.sh --usuario <usuário do agente> --pasta <pasta do agente>
```

O `instalar.sh` do Passo 5 já imprime essa linha preenchida no final. O script
baixa o Obsidian da página oficial, instala a tela virtual (o Obsidian é um
programa de janela, e no servidor roda numa tela que não existe), grava o cofre,
cria o serviço `obsidian-<nome>.service` com limite de memória e de processador
para nunca disputar a máquina com o agente, e cria o comando `obsidian`.

**Quer ver funcionando antes de instalar?** O ensaio baixa, sobe numa pasta
temporária, prova a busca e apaga tudo, sem tocar no sistema:

```bash
bash ~/plugin-agente/instalar_obsidian.sh --ensaio
```

**Deu certo se**, como o usuário do agente:

```bash
obsidian version                    # responde o número da versão
obsidian search query="uma palavra que está na memória"   # lista as notas
```

**Deu errado?** `obsidian version` sem resposta: o serviço não subiu
(`systemctl status obsidian-<nome>.service`). Busca vazia com nota existente: o
cofre em `~/.config/obsidian/obsidian.json` não aponta para a pasta `memoria/`
certa; rode o script de novo com a pasta correta.

**Memória da máquina:** o Obsidian ocupa perto de 1 GB. O recomendado para o
agente com Obsidian é servidor de 4 GB ou mais; com menos, o script avisa e
instala assim mesmo.

**No Modo Pessoal (seu computador):** baixe o Obsidian em
`https://obsidian.md/download`, instale, escolha "Abrir pasta como cofre",
aponte para a pasta `memoria/` do agente e, em Configurações, Geral, ligue a
interface de linha de comando.

<details>
<summary>O que o script faz, passo a passo (para quem prefere fazer à mão)</summary>

Testado com o Obsidian 1.15 num Linux com systemd. Troque `<nome>` pelo nome
técnico do agente e `<pasta do agente>` pelo caminho dele.

**1. Baixe e extraia o programa** (como root; o arquivo é o AppImage para Linux
da página oficial de download):

```bash
mkdir -p /opt/obsidian && cd /opt/obsidian
# baixe aqui o Obsidian-<versão>.AppImage da página oficial
chmod +x Obsidian-*.AppImage
./Obsidian-*.AppImage --appimage-extract
mv squashfs-root app && rm Obsidian-*.AppImage
```

**2. Instale a tela virtual.** A referência usa `xwfb-run` com `weston`
(pacotes `xwayland-run` e `weston`). Onde esses pacotes não existem, o
`xvfb-run` (pacote `xvfb`) faz o mesmo papel; esse segundo caminho não foi
testado aqui.

**3. Diga qual pasta é o cofre e ligue a linha de comando.** Como o usuário do
agente, crie `~/.config/obsidian/obsidian.json`:

```json
{"vaults":{"memoria":{"path":"<pasta do agente>/memoria","open":true}},"cli":true}
```

**4. Crie o serviço**, em `/etc/systemd/system/obsidian-<nome>.service`:

```ini
[Unit]
Description=Obsidian (memoria do agente <nome>) em tela virtual
After=network.target

[Service]
User=<usuário do agente>
Environment=HOME=/home/<usuário do agente>
Environment=XDG_RUNTIME_DIR=/run/user/<id do usuário>
ExecStart=/usr/bin/xwfb-run -c weston -- /opt/obsidian/app/obsidian --no-sandbox --disable-gpu
Restart=on-failure
RestartSec=20
MemoryMax=1200M
CPUQuota=60%
Nice=10

[Install]
WantedBy=multi-user.target
```

O `id do usuário` sai de `id -u <usuário do agente>`. A pasta `/run/user/<id>`
só existe com o usuário "permanente": `sudo loginctl enable-linger <usuário do
agente>`. Os limites de memória e de processador estão aí para o Obsidian nunca
disputar a máquina com o agente.

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now obsidian-<nome>.service
```

**5. Crie o comando `obsidian`**, em `/usr/local/bin/obsidian` (com `chmod +x`):

```bash
#!/bin/bash
cd /tmp && exec env XDG_RUNTIME_DIR=/run/user/$(id -u) /opt/obsidian/app/obsidian-cli "$@"
```

**Deu certo se**, como o usuário do agente:

```bash
obsidian version                    # responde o número da versão
obsidian search query="uma palavra que está na memória"   # lista as notas
```

**Deu errado?** `obsidian version` sem resposta: o serviço não subiu
(`systemctl status obsidian-<nome>.service`) ou o `XDG_RUNTIME_DIR` do comando
não é o mesmo do serviço. Busca vazia com nota existente: o cofre do
`obsidian.json` não aponta para a pasta `memoria/` certa.

</details>

## Passo 10.2, instalar o Habblaud (o escritório que mostra os agentes)

**Onde:** terminal do servidor, **como o usuário do agente, sem `sudo`**.

**O que faz:** instala o [Habblaud](https://github.com/marmottajr/habblaud), um
projeto de terceiros (licença MIT) que transforma os agentes do Claude Code num
escritório em pixel art: cada pasta vira uma sala e cada agente um personagem
que mostra, ao vivo, o que está fazendo, quem está esperando você e quanto do
plano já foi usado. Ele só **lê** os arquivos que o Claude Code já grava; não
muda nada no agente.

```bash
bash ~/plugin-agente/instalar_habblaud.sh
```

O script confere os requisitos (git, **Node.js 22.12 ou mais novo**, npm), baixa
o Habblaud em `~/habblaud`, roda os comandos oficiais do projeto (`npm install`,
`npm run build`, `npm run service:install`) e grava um ajuste do serviço que
desliga o "Habblaud World" (o servidor externo do projeto) e a consulta de versão
nova, para **nada sair da máquina**. Só quer saber se a máquina atende?
`bash ~/plugin-agente/instalar_habblaud.sh --conferir`.

**Como abrir.** O Habblaud fica só em `127.0.0.1:4747`, de propósito: a página
mostra comandos, arquivos e títulos das sessões, e **não pede senha**. Do seu
notebook, abra um túnel e use o navegador:

```bash
ssh -L 4747:127.0.0.1:4747 <usuário do agente>@<ip-do-servidor>
# e abra http://localhost:4747
```

**Deu certo se:** a página abre e, com o agente ligado, um personagem aparece na
sala da pasta dele.

**Deu errado?** `npm run service:status` dentro de `~/habblaud`, e
`journalctl --user -u habblaud -n 30`. Serviço que some quando você sai do
servidor: falta `sudo loginctl enable-linger <usuário do agente>`.

**Três cuidados, antes de ir além do básico:**

1. **Nunca exponha a porta 4747 na internet** (nada de liberar no firewall nem de
   `HABBLAUD_HOST=0.0.0.0` num servidor). Para ver pelo celular, o Habblaud tem
   uma segunda porta com login e HTTPS (`npm run remote:setup`, no README dele);
   num servidor remoto, publique essa porta só por VPN, como o Tailscale.
2. **O "mod" é opcional e fica na sua mão.** Ele instala um plugin dentro do
   Claude Code do agente para mostrar o uso de 5 horas e da semana. Se instalar,
   use `npm run mod:install -- --sem-permissoes --sem-mensagens`: os outros dois
   plugins deixam a página **digitar na sessão do agente**, e isso não combina
   com um agente que recebe ordens só de você, pelo Telegram.
3. **O terminal interativo e o "Novo agente" (`HABBLAUD_PTY`) ficam desligados.**
   Eles abrem outras sessões do `claude`, e a regra do Passo 12 continua valendo.

## Passo 11, operar no dia a dia

**Onde:** terminal do servidor (todos os comandos deste passo).

Esta é a parte que ninguém escreve e todo mundo precisa. São quatro tarefas.

### 11.1 Ver se está viva

```bash
systemctl status <nome>.service --no-pager
```

Leia três coisas na saída: **`Active:`** (quer dizer `active (running)`), o
**tempo desde que subiu** (`since ...`), e o **`Main PID`**. Um serviço que
mostra poucos minutos de vida toda vez que você olha está reiniciando em laço,
mesmo dizendo `active`.

### 11.2 Ler o log

```bash
journalctl -u <nome>.service -n 50 --no-pager       # as últimas 50 linhas
journalctl -u <nome>.service -f                     # acompanhar ao vivo (Ctrl+C sai)
journalctl -u <nome>.service --since "1 hour ago"   # a última hora
```

O log completo do terminal também fica no arquivo do `script`
(`/home/<nome>/<nome>-tty.log`), e ele é mais verboso.

### 11.3 Reiniciar, e o cuidado que custou caro

```bash
sudo systemctl restart <nome>.service
```

**Reiniciar não é de graça, e este aviso é conhecimento pago.** O processo **não
drena o que está em voo**: mensagem que estava chegando naquele instante
simplesmente some. Não vai para fila, não é reentregue depois, e ninguém é
avisado. Numa operação real, um `restart` engoliu **três mensagens de clientes**
exatamente assim.

A regra que sai disso: **reiniciar por reflexo é caro.** "Vou reiniciar para ver
se resolve" pode custar a mensagem de um cliente que você nunca vai saber que
existiu.

**Antes de todo restart, confira se há conversa em andamento:**

```bash
find /home/<nome>/.claude/projects/<pasta-com-traços>/ -name '*.jsonl' -mmin -5
```

**Vazio quer dizer sem atividade nos últimos cinco minutos: pode reiniciar.**
Voltou algum arquivo, alguém está falando com ele agora: espere.

E quando o restart for inevitável no meio do movimento, avise quem está do outro
lado antes, principalmente se o agente atende cliente. Uma linha de "vou reiniciar
aqui, me manda de novo se algo se perder" resolve o que a infraestrutura não
resolve.

**Reinicie de propósito, em janela de silêncio.** Depois de mexer no `.service`,
lembre do `daemon-reload`:

```bash
sudo systemctl daemon-reload && sudo systemctl restart <nome>.service
```

Para desligar de verdade (por exemplo, para abrir uma janela manual com canal):

```bash
sudo systemctl stop <nome>.service      # para agora
sudo systemctl start <nome>.service     # liga de novo
```

### 11.3.1 Comandos que derrubam o Telegram sem avisar

**Nunca rode `claude mcp list` nem `claude mcp get` na máquina onde o agente está
vivo.** O plugin do Telegram faz long polling, e a API do Telegram aceita **um**
consumidor por bot. Esses comandos fazem health check de cada MCP configurado, o
que sobe uma **segunda cópia** do servidor do Telegram; ela mata o poller da
sessão viva e sai. O bot fica mudo no segundo exato do comando, sem erro. Vale o
mesmo para qualquer comando que abra outra sessão do CLI (`claude -p`,
`claude --agent`, `claude --continue`), inclusive quando é um subagente testando
alguma coisa.

Para ver quais MCPs estão configurados, **leia** `~/.claude.json` com `python`
(só lê o arquivo). `claude mcp add` e `claude mcp remove` são seguros. O
`orquestracao/portao_bloqueio_mcp_list.py` (4.5) nega esses comandos na porta.

### 11.4 Quando o servidor reinicia

Com `enable` feito no Passo 10, o agente sobe sozinho. **Confirme mesmo assim**,
porque subir e falar são coisas diferentes:

```bash
systemctl is-enabled <nome>.service     # enabled
systemctl is-active  <nome>.service     # active
```

E mande um "oi" pelo Telegram. Reboot é o momento clássico de aparecer o cache
travado de MCP: se ele estiver mudo, apague
`/home/<nome>/.claude/mcp-needs-auth-cache.json` e reinicie o serviço.

### 11.5 A manutenção que ninguém lembra: o disco

O canal do Telegram **guarda todo anexo que chega e nunca limpa**. Na instalação
de referência, `~/.claude/channels/telegram/inbox/` acumulou **609 MB em 932
arquivos** em menos de um mês, só de áudio. Num servidor pequeno isso enche o
disco, e disco cheio derruba o agente de um jeito difícil de diagnosticar.

```bash
du -sh /home/<nome>/.claude/channels/telegram/inbox     # quanto está ocupando
find /home/<nome>/.claude/channels/telegram/inbox -type f -mtime +30 -delete
```

O segundo comando apaga anexo com mais de trinta dias. **Rode o `du` primeiro e
confira o que vai sair.** Se o agente precisa consultar anexo antigo, aumente o
prazo em vez de apagar.

## Passo 12, a regra que não tem exceção: nunca duas instâncias

**Onde:** terminal do servidor.

Dois processos com o mesmo token disputam o canal e o Telegram devolve **erro
409**. O resultado prático é bot mudo, e nem sempre é óbvio, porque o serviço
continua `active`.

Acontece de dois jeitos na vida real: você abrir uma janela manual com
`--channels` enquanto o serviço está no ar, ou dois serviços apontando para o
mesmo bot.

**Antes de abrir qualquer janela com canal:**

```bash
sudo systemctl stop <nome>.service
```

**Para conferir a qualquer momento:**

```bash
pgrep -af "claude .*--channels" | wc -l    # tem que dar 1
```

Deu 2 ou mais, encerre o que não deveria estar lá e reinicie o serviço.

**Dois agentes diferentes no mesmo servidor podem conviver**, desde que cada um
tenha o seu bot, o seu token, a sua pasta e o seu `HOME`. O que não pode é dois
processos com o mesmo token.

---

# Parte 2B, sem assinatura do Claude (chave de API) ou com Codex: a ponte de Telegram

**Leia isto se:** a conta do Claude Code é de **chave de API** ou de gateway (não
de assinatura Pro ou Max), ou se o agente vai rodar no **Codex**. Com assinatura
do Claude, pule: o caminho das Partes 1 e 2 é o certo para você.

**O problema.** O canal oficial do Telegram (`--channels`) só liga com login de
assinatura. Com chave de API o Claude Code recusa receber mensagem por ele, e no
Codex esse canal não existe. Também não dá para aproveitar só o envio do plugin
oficial: ele lê o bot ao mesmo tempo, e um bot aceita **um leitor só**.

**A saída.** A pasta `ponte/` traz um carteiro próprio, só com a biblioteca
padrão do Python (3.9 ou mais novo, sem instalar nada):

| Arquivo | Papel |
|---|---|
| `ponte_telegram.py` | **O carteiro.** Escuta o bot, confere a lista de acesso, guarda a mensagem numa fila em disco e entrega ao agente no mesmo formato do plugin oficial (`<channel source="telegram" ...>`). Uma mensagem por vez; mostra "digitando" enquanto o agente trabalha. |
| `mcp_telegram.py` | **As mãos do agente.** Servidor MCP com as mesmas ferramentas do oficial: `reply`, `react`, `edit_message`, `download_attachment`. |
| `motores.py` | **Quem pensa.** Mantém vivo o Claude Code em conversa contínua (`claude -p` com entrada e saída em `stream-json`, recurso oficial) ou o Codex em modo servidor (`codex app-server`, que o próprio Codex marca como experimental). |
| `testar_ponte.py` | Autoteste: Telegram e motores de mentira, nada sai da máquina. |

Para o agente não muda nada: ele recebe a mensagem e responde com `reply`, como
este manual ensina. Os arquivos ficam nos **mesmos lugares** do plugin oficial
(`~/.claude/channels/telegram/.env`, `access.json`, `inbox/`), então a tranca de
acesso e as tarefas agendadas continuam valendo.

## Como ligar

Faça os Passos 1, 2, 4 e 5 normalmente (nome, clonar, criar o bot, criar o
agente). No lugar dos Passos 3, 6, 9 e 10, que são do canal oficial:

1. **Grave o token do bot**, você mesmo:
   ```bash
   mkdir -p ~/.claude/channels/telegram && chmod 700 ~/.claude/channels/telegram
   nano ~/.claude/channels/telegram/.env      # uma linha: TELEGRAM_BOT_TOKEN=<token do BotFather>
   chmod 600 ~/.claude/channels/telegram/.env
   ```
2. **Instale a ponte**, como o usuário do agente, sem `sudo`:
   ```bash
   bash ~/plugin-agente/instalar_ponte.sh --motor claude --pasta <pasta do agente> --nome <nome>
   # ou, para o Codex:
   bash ~/plugin-agente/instalar_ponte.sh --motor codex  --pasta <pasta do agente> --nome <nome>
   ```
   Ele roda o autoteste, grava a configuração em `~/.config/ponte-<nome>/` e cria
   o serviço `ponte-<nome>.service`, que religa sozinho. Não pede nem grava
   chave. Só quer testar a máquina? `bash ~/plugin-agente/instalar_ponte.sh --ensaio`.
3. **Chave de API**, se o motor não estiver logado por conta própria: você
   digita em `~/.config/ponte-<nome>/segredos.env` (o arquivo já vem com os
   nomes comentados) e roda `systemctl --user restart ponte-<nome>`. Serviço não
   herda o que está no seu `~/.bashrc`: a chave precisa estar nesse arquivo ou
   no login do próprio motor.
4. **Pareie e tranque.** Mande qualquer mensagem ao bot; ele responde com um
   comando. Rode no servidor:
   ```bash
   python3 ~/plugin-agente/ponte/ponte_telegram.py aprovar <código>
   ```
   Isso libera você e já deixa o acesso em `allowlist`: ninguém mais pareia.
5. **Prove.** Mande "oi". Depois as três provas do Passo 7.

**Deu certo se:** `systemctl --user is-active ponte-<nome>` responde `active` e o
agente responde no Telegram.

**Deu errado?** `journalctl --user -u ponte-<nome> -n 30 --no-pager`. A linha
`OUTRO LEITOR NO MESMO BOT` quer dizer que o plugin oficial ou outra ponte está
lendo o mesmo bot: desligue o outro. `python3 ponte/ponte_telegram.py conferir`
mostra o bot, o acesso e a fila sem ligar nada.

## O que a ponte garante, e o que não faz

- **Um leitor só.** Uma segunda cópia sai na hora, com aviso. A regra do Passo
  12 continua: nada de `claude --channels` no mesmo bot.
- **Nenhuma mensagem no vácuo.** Se o turno termina sem nenhum `reply`, a ponte
  envia o texto final. Se o motor cai no meio, ela religa e tenta de novo uma
  vez; se falhar de novo, avisa a pessoa.
- **A conversa continua** depois de religar o serviço (ela guarda qual era a
  sessão e retoma).
- **Áudio:** sem ajuste, o agente recebe o anexo e baixa com
  `download_attachment`. Com `--transcrever "<comando> {arquivo}"`, a ponte
  transcreve antes e entrega o texto.
- **Não atende grupos**, só conversa privada. **Não fura a fila:** mensagem que
  chega no meio de um turno espera o turno acabar.
- **Segurança:** só responde a quem está em `allowFrom`; não deixa enviar como
  anexo os arquivos do canal (token, acesso, fila); e neutraliza quem tenta
  forjar outra mensagem dentro do texto.

## Diferenças que você precisa saber

| | Assinatura (canal oficial) | Chave de API (ponte) | Codex (ponte) |
|---|---|---|---|
| Quem escuta o bot | plugin oficial | `ponte_telegram.py` | `ponte_telegram.py` |
| Como o agente responde | `reply` | `reply` | `reply` |
| Instruções do agente | `CLAUDE.md` | `CLAUDE.md` | `AGENTS.md` (o instalador cria apontando para o `CLAUDE.md`) |
| Skills em `.claude/skills/` | carregam sozinhas | carregam sozinhas | o agente **lê o `SKILL.md`** quando o `CLAUDE.md` manda; não carregam sozinhas |
| Portões e gatilho de aprender (hooks) | funcionam | funcionam | **não existem no Codex** |
| Custo | mensalidade | **por uso** | plano ou por uso do Codex |

**Sobre o custo com chave de API:** agente ligado o dia inteiro, com conversa
longa, pode custar bem mais que a mensalidade. Antes de ligar, defina um teto de
gasto no painel da API e escolha o modelo pensando nisso (`--modelo`).

**Sobre o Codex:** a ponte entrega o `CLAUDE.md` como `AGENTS.md` e as skills
ficam na pasta, mas os portões da Parte 4.5 são do Claude Code e não agem lá. O
que era trava vira regra escrita: vale revisar o `AGENTS.md` com isso em mente.

**Fora do Linux** (Windows, Mac): a ponte roda na mão, numa janela que fica
aberta: `PONTE_MOTOR=claude PONTE_PASTA="<pasta>" python3 ponte/ponte_telegram.py`.
A trava de "um leitor só" não existe no Windows: cuide para abrir uma janela só.

---

# Parte 3, a memória (é o que faz durar)

Esta é a parte que quase nenhum manual escreve, e é a que separa um agente que
serve por meses de um que afoga na própria anotação em duas semanas. Não pule por
ser a menos técnica.

O número que justifica a seção: na instalação de referência o `working-memory.md`
chegou a **842 linhas** porque virou um segundo diário. Foi preciso mover o
histórico inteiro para os diários e arquivar a versão antiga. Hoje ele tem 297.

## Os três níveis, e o que vai em cada um

Três, não dois. Confundir os níveis é exatamente como o caderno vira diário.

**1. `working-memory.md`, o caderno do agora.** Fato novo, decisão tomada, tarefa
em aberto: escreve na hora, no mesmo turno, sem esperar "o momento certo". É o
único nível que se **apaga**: o que virou permanente sobe para o livro e **sai
daqui**. Passou de umas 100 linhas, está virando diário.

**2. `memoria/`, o livro de longo prazo.** Arquivos de texto comuns, que o dono
pode abrir e ler quando quiser.

- `memoria/MEMORY.md` é **só o sumário**: uma linha por assunto, apontando o
  arquivo da seção. Nunca conteúdo. Referência real: 74 linhas indexando 15
  seções.
- As seções são os arquivos ao lado (`familia.md`, `trabalho.md`,
  `clientes.md`). Seção passando de umas 200 linhas se divide em duas, e as duas
  entram no sumário.

**3. `diario/AAAA-MM-DD.md`, o que aconteceu no dia.** Cerca de dez linhas por
dia. **É aqui que vai o episódio**, nunca na memória. É o registro que sobrevive
quando o sistema apaga o histórico bruto da conversa. Diário não tem limite de
tamanho e ninguém o enxuga: ele é histórico, cresce mesmo.

## O Obsidian na memória: como o agente usa

A pasta `memoria/` é um cofre do Obsidian desde a instalação (Passo 10.1), e o
`CLAUDE.md` do agente já traz a regra: **a busca na memória começa pelo comando
`obsidian`.** Os comandos do dia a dia:

```bash
obsidian search query="texto"            # em quais notas isso aparece
obsidian read path="clientes.md"         # ler uma nota
obsidian backlinks file="clientes"       # quais notas apontam para esta
obsidian append path="clientes.md" content="linha nova"
```

E o formato das notas segue três regras pequenas, desde a primeira nota:

- **Um assunto, uma nota**, com nome curto e sem espaço (`clientes.md`,
  `conteudo-estilo.md`). O sumário `MEMORY.md` continua sendo a porta de entrada.
- **Ligue as notas** com `[[nome-da-nota]]` sempre que uma citar o assunto da
  outra. É o que transforma arquivos soltos em mapa.
- **Regra superada sai da nota vigente** e vai para uma pasta `memoria/arquivo/`,
  com a data. Nota vigente só tem o que vale hoje.

**O que continua proibido:** segredo, senha e token nunca entram em nota. E dois
agentes na mesma máquina podem dividir um cofre de conhecimento comum, mas cada
um mantém o seu `working-memory.md` e o seu `diario/`.

## As três travas de escrita

Valem para toda linha escrita em `memoria/`.

**1. A regra, não a história.** O episódio vai para o diário. Na memória fica só
o que muda o que o agente faz amanhã. Cinco parágrafos contando que errou não
consertam o erro; um parágrafo dizendo como se faz, sim.

**2. Sem duplicidade.** Antes de escrever, procure se o assunto já existe e
**edite aquela linha**. Um tema, um lugar. A mesma regra em três arquivos vira
três verdades que envelhecem separadas, e um dia se contradizem.

**3. Sem contradição.** Regra nova que muda uma antiga **substitui** a antiga,
não convive com ela. Achou duas se contradizendo, não escolha sozinho: meça qual
é a verdade hoje e, se não der para medir, pergunte ao dono.

## O critério que decide tudo

Do dono da instalação de referência, e vale citar como está:

> "Se aquele ponto está lá, ele está lá por alguma coisa: ele está lá pra não
> repetir um padrão. Então é isso que deve estar."

Antes de escrever qualquer linha: **qual padrão isto impede de repetir?** Se você
não consegue responder numa frase, aquilo é diário, não é memória.

**E só entra o que o agente usa.** Número de contrato, CNPJ, endereço e nome de
pessoa atendida não moram em memória nenhuma: viram ruído entre o agente e o que
importa, e no caso de dado de cliente é informação que não deveria ficar guardada
ali.

**O teste antes de gravar:** isto muda alguma decisão minha? Se não muda, não
entra.

## A rotina que mantém isso vivo

Sem a rotina, os três níveis viram três lugares para a mesma bagunça. Todo dia,
ou pelo menos a cada três dias:

1. Reler o dia.
2. Atualizar o `working-memory.md`: refrescar o agora, riscar o resolvido.
3. **Promover o que virou permanente para a seção certa, e apagar da origem.**
   Promover sem apagar é duplicar.
4. Caçar contradição. Achou, e não dá para medir qual vale? Pergunte ao dono.
5. Escrever o diário do dia, umas dez linhas.
6. Atualizar a data da última manutenção no topo do `working-memory.md`.
7. Fechar com um resumo de duas ou três linhas para o dono.

O agente é o guardião do próprio prazo: passados três dias ou mais, ele mesmo
pede autorização, no máximo um lembrete por dia. Sob demanda funciona também:
"faz sua manutenção de memória".

Algo parecendo errado (mudo, lento, esquecido)? Rode `/agente:doctor`. Ele mede
os arquivos, mostra o inchaço, arruma perguntando antes de mudar e salva um
relatório técnico **sem nenhum dado pessoal**, pronto para enviar a quem entregou
o plugin.

## Tarefas agendadas: a corrente de avulsos

**Nunca crie tarefa agendada repetitiva.** O agendamento repetitivo nativo tem
bug conhecido e para de rodar **em silêncio**, que é o pior jeito de falhar.

Use a **corrente de avulsos**: cada tarefa é um agendamento único que, ao rodar,
(1) faz o trabalho, (2) entrega o resultado e (3) **agenda a próxima ocorrência**.
Se um elo cair, o agente recria o seguinte na primeira oportunidade.

**A execução agendada não é a sessão viva**, e por isso **não tem o Telegram
anexado**. A entrega sai pela API do Bot, com `curl`:

```bash
TOKEN=$(grep TELEGRAM_BOT_TOKEN ~/.claude/channels/telegram/.env | cut -d= -f2)
CHATID=$(python3 -c "import json,os;print(json.load(open(os.path.expanduser('~/.claude/channels/telegram/access.json')))['allowFrom'][0])")
curl -s "https://api.telegram.org/bot$TOKEN/sendMessage" -d "chat_id=$CHATID" \
  --data-urlencode "text=<a mensagem, em texto puro, sem markdown>"
```

**Repare de onde vem o chat id: do `allowFrom` do `access.json`, não do
`approved/`.** Ler do lugar errado é a falha que quebra calada, porque o
`approved/` pode estar vazio numa instalação saudável e o `curl` simplesmente não
entrega nada, sem erro na tela.

---

# Parte 4, a disciplina que faz o agente confiável

Memória arrumada resolve metade do problema. A outra metade é o agente **não
afirmar o que não conferiu**, e a operação **não perder o que já foi corrigido**.
São quatro hábitos, e nenhum deles precisa de ferramenta nova. O quinto (4.5,
quem executa o quê e com qual modelo) traz scripts e é opcional. O sexto (4.6,
as skills) é o que faz o agente ficar bom num ofício e parar de repetir erro.

## 4.1 Conferir o resultado, nunca o comando

O erro mais caro que um agente comete não é errar: é **dizer que deu certo sem
olhar**. `curl` que retornou `200` não prova que a página está certa; script que
rodou sem erro não prova que gravou o arquivo; `{"id": "..."}` de uma API não
prova que o objeto ficou como você queria.

A regra, que já vem escrita no `CLAUDE.md` do agente: **abra o resultado**. A
imagem pelo visualizador, o arquivo relendo do disco, a página por uma chamada
de fora, o registro relido da API. **Não conferiu, não afirma:** diz que ainda
não conferiu, o que é uma resposta perfeitamente aceitável e infinitamente
melhor que uma afirmação falsa.

## 4.2 O verificador: o que impede a correção de voltar

**O problema que ele resolve.** Você corrige algo, confere na mão, e fica
satisfeito. Semanas depois o mesmo defeito está de volta. Isso acontece porque
**conferência na mão morre junto com a sessão**: o próximo agente (ou o próximo
você) começa sem ela e reintroduz o mesmo problema, sem má fé nenhuma.

**A solução é um script que lê o estado real e reprova sozinho.** Ele não
conserta nada: ele mede e imprime APROVADO ou REPROVADO, item por item.

As três regras que fazem um verificador valer alguma coisa:

1. **Ele lê o ESTADO REAL**: o arquivo no disco, o processo vivo, o registro no
   banco, a resposta da API. Nunca a documentação, nunca "foi corrigido ontem",
   nunca o que um agente relatou.
2. **Se não consegue medir, diz INDETERMINADO, nunca APROVADO.** Rede fora e
   "está tudo certo" são coisas diferentes, e confundir as duas é pior que não
   ter verificador.
3. **Ele roda sozinho e avisa só quando reprova.** Verificador que depende de
   alguém lembrar de rodar é uma conferência na mão com passos extras.

Um esqueleto que já serve, e cresce com você:

```bash
#!/usr/bin/env bash
# verificar.sh - as correções continuam de pé? Saída 0 = tudo certo, 1 = reprovou.
FALHAS=0
checar() {  # checar "<nome>" <comando...>
  local nome="$1"; shift
  if "$@" >/dev/null 2>&1; then
    echo "APROVADO   $nome"
  else
    echo "REPROVADO  $nome"; FALHAS=$((FALHAS+1))
  fi
}

checar "serviço no ar"          systemctl is-active --quiet <nome>.service
checar "só uma instância"       test "$(pgrep -cf 'claude .*--channels')" -eq 1
checar "acesso trancado"        grep -q '"dmPolicy": *"allowlist"' ~/.claude/channels/telegram/access.json
checar "caderno não inchou"     test "$(wc -l < /opt/agentes/<nome>/working-memory.md)" -lt 100
checar "sumário é índice"       test "$(wc -l < /opt/agentes/<nome>/memoria/MEMORY.md)" -lt 40
checar "disco do inbox"         test "$(du -sm ~/.claude/channels/telegram/inbox | cut -f1)" -lt 500

echo; [ "$FALHAS" -eq 0 ] && echo "tudo aprovado" || echo "$FALHAS item(ns) reprovado(s)"
exit $([ "$FALHAS" -eq 0 ] && echo 0 || echo 1)
```

Depois é só agendar e mandar avisar quando reprovar:

```
0 8,14,20 * * * /opt/agentes/<nome>/verificar.sh || /opt/agentes/<nome>/avisar.sh
```

**A regra de ouro na hora de fechar uma correção:** não pergunte "está certo
agora?", pergunte **"o que impede isto de voltar sem ninguém ver?"**. Se a
resposta for "eu vou lembrar", não impede nada: vira uma linha no verificador.

## 4.3 Um arquivo por ferramenta conectada

Conforme o agente ganha acesso a coisas (um banco, um painel, uma API, um
serviço de e-mail), cria-se uma pasta `conexoes/` na pasta dele, com **um
arquivo curto por ferramenta**. Cada arquivo responde quatro perguntas:

- **O que é**, em duas linhas, e para que o agente usa.
- **Como se conecta**: o comando, o endpoint, a biblioteca.
- **Onde mora a credencial**: o caminho do arquivo e o **nome** da variável.
  **Nunca o valor.**
- **O que já deu errado ali**, e como se resolveu.

Isso evita duas coisas que corroem operação: o agente redescobrir na marra a
mesma integração toda semana, e credencial espalhada em lugar que ninguém
lembra. E dá para compartilhar o mesmo arquivo entre dois agentes, cada um com
as suas credenciais na própria pasta.

## 4.4 Quem faz não é quem aprova

Quando o agente delega trabalho a subagentes (e conforme a operação cresce, ele
delega), vale a regra que qualquer equipe boa usa: **o revisor não é quem
executou**. Quem fez está comprometido com a própria solução, e revisar o
próprio trabalho é a forma mais educada de não revisar nada.

Três pontos que fazem essa revisão valer:

- **O mandato é adversarial.** Não é "confirme que está certo", é **"tente
  quebrar"**.
- **O revisor entrega prova, não parecer.** Cada afirmação vem com o comando que
  a produziu.
- **Não deu para testar de verdade? O revisor diz isso.** Cobertura menor
  declarada honestamente vale mais que cobertura fingida.

**E o alerta que só se aprende apanhando:** subagente que **não devolveu
relatório é subagente que NÃO RODOU**. Um agente esperando um resultado que
nunca chegou tende a preencher o vazio com o que seria plausível, e conclusão
certa por caminho inventado continua sendo invenção. Silêncio é **ausência de
resultado**, nunca resultado vazio, e se diz isso em vez de completar.

## 4.5 Orquestrar: a régua dos modelos e os portões (opcional)

Só faz sentido quando o agente já delega para subagentes e o custo (ou o limite
do plano) começa a pesar. Se você ainda não delega, pule.

**A régua, em quatro linhas:**

- **Quem conversa com o dono, decide e orquestra é o modelo principal.** Isso
  nunca sai dele.
- **Trabalho mecânico vai para o modelo barato**, ou para um executor externo em
  segundo plano. Mecânico é: varredura de arquivo, contagem, `grep`, rodar um
  verificador e devolver PASS/FAIL cru, build, deploy, `git`, reiniciar, conferir
  se algo existe, um patch já especificado palavra por palavra.
- **Conteúdo, texto público, criativo e qualquer coisa que exija julgamento fica
  no modelo forte.** Não é economia, é qualidade: texto de cliente escrito por
  modelo barato volta como retrabalho, e o retrabalho custa mais que a economia.
- **Nada fecha sem um revisor que não fez o trabalho**, com mandato de tentar
  quebrar e obrigação de trazer prova (ver 4.4).

**Duas armadilhas dessa régua, aprendidas caro:**

1. **A régua de risco não é "que tipo de arquivo", é "o que acontece se eu
   errar".** Um patch de duas linhas, já especificado, parece mecânico. Se o
   arquivo é o que manda mensagem para cliente real, errar é incidente novo, e a
   tarefa fica no modelo padrão. O que autoriza o barato é a precisão do *seu
   plano* (código exato, critério de pronto claro) somada ao custo baixo de
   errar, não o tamanho do diff.
2. **Separe "juntar dado" de "decidir o que o dado significa".** Numa
   investigação grande, o levantamento bruto (`grep`, `find`, contar, listar) vai
   para um agente barato primeiro, e só o resultado dele chega ao agente que
   decide. Um único agente caro fazendo as duas coisas paga preço de decisão pelo
   levantamento.

### Por que são portões (hooks) e não linhas no `CLAUDE.md`

A regra "use o modelo barato para o mecânico" existia escrita, e não foi
seguida: numa instalação real, cerca de **95% de mais de mil despachos** de
subagente saíam sem modelo explícito. Depois, um hook que só *lembrava* (mensagem
no contexto) não mudou o número. Quem está com a cabeça na tarefa lê o lembrete
por cima. O que funcionou foi o hook **negar** a chamada, com o motivo dizendo o
que fazer, para o modelo relançar já corrigida. É a mesma regra da Parte 4:
**a trava mora na porta, não na instrução.**

### O que tem na pasta `orquestracao/`

Scripts de exemplo, todos configuráveis por variável de ambiente (nenhum caminho
fixo) e todos **fail-open**: se o próprio portão quebrar, ele sai em silêncio e
nunca trava o trabalho real.

| Arquivo | Onde pluga | O que faz |
|---|---|---|
| `portao_modelo_barato.py` | `Agent\|Task` | Nega despacho sem `model` explícito ou com `inherit`; nega tarefa de cara mecânica em modelo caro (libera com `[modelo-caro-justificado: motivo]`). |
| `portao_busca_memoria.py` | `Agent\|Task` | Antes de despachar, busca as palavras do briefing na memória (sem acento, com plural, nome próprio primeiro) e injeta o que já está escrito, rotulado como **dado, não ordem**. Termo de credencial nunca vira busca. Registra o **endereço** de cada trecho usado (nunca o texto). |
| `portao_memoria_nova.py` | `Write\|Bash` | Nega criar arquivo novo em `memoria/` sem o marcador `<!-- tema-novo: motivo -->`. Um tema, um arquivo. |
| `portao_delegar.py` | `Bash` | Depois de 15 comandos "na mão" sem delegar, avisa (não bloqueia). Subagente não recebe. |
| `portao_bloqueio_mcp_list.py` | `Bash` | Nega `claude mcp list/get` e qualquer comando que abra outra sessão do `claude`: derrubam o Telegram (ver 11.3.1). |
| `executor_barato.sh` | chamado por você | Roda uma tarefa mecânica num executor externo, em segundo plano, com fila (ocupado = saída 75), fotografia dos arquivos de memória (alterou = saída 79, sem restaurar nada sozinho) e conferência de entrega (`--espera`, saída 78). |
| `uso_memoria.py` | manual | Lê o log de uso: o que a memória entrega e quais arquivos nunca aparecem, para enxugar sem cortar às cegas. |
| `gatilho_aprender.py` | `Stop` | Quando a última mensagem do dono tem cara de correção ou cobrança e o agente vai encerrar sem ter gravado nada numa skill, segura o fim da tarefa uma vez e manda abrir `/agente:aprender` (ver 4.6). |
| `testar_portoes.py` | manual | Alimenta cada portão com um caso que **tem que** ser barrado e um que **tem que** passar. |
| `settings.exemplo.json` | copiar | Os hooks já registrados. |

**Instalar (dois minutos):**

```bash
cd <pasta do agente>
cp -r <este repositório>/orquestracao ./orquestracao
python3 orquestracao/testar_portoes.py        # tem que terminar em "Todos os casos passaram."
```

Depois junte o bloco `hooks` de `orquestracao/settings.exemplo.json` ao
`.claude/settings.json` da pasta do agente. Reinicie a sessão (ou rode `/hooks`
uma vez): o Claude Code só acompanha arquivo de configuração que já existia
quando a sessão abriu.

**Variáveis (todas opcionais):**

- `AGENTE_HOME`: pasta do agente. Padrão: `CLAUDE_PROJECT_DIR`, que o Claude Code
  já define para os hooks.
- `PORTAO_MODELO_BARATO`: nome do modelo barato (padrão `haiku`).
- `PORTAO_EXECUTOR_EXTERNO=1`: mecânico **nunca** vai para subagente do Claude,
  vai para o `executor_barato.sh` (outro provedor ou outro plano, para não gastar
  o mesmo limite). Com `0` (padrão), mecânico passa se o modelo for o barato.
- Só para o `executor_barato.sh`: `EXECUTOR_CMD` (o comando do executor, que
  recebe o prompt como último argumento), `EXECUTOR_MODEL_FLAG` e
  `EXECUTOR_MODELO_BARATO` / `_MEDIO` / `_FORTE`. Ele aceita `--nivel forte` só
  com `--justificativa` concreta. Rode `executor_barato.sh --teste` antes do
  primeiro uso: ele pergunta uma conta e confere a resposta.

**O que estes portões NÃO fazem, dito para ninguém confiar além do que existe:**
são rede contra o descuido, não contra quem quer contornar. O casador de
"mecânico" é uma lista de palavras: mede o piso, nunca o teto, e quando ele errar
duas vezes o certo é trocar o método, não acrescentar mais uma palavra. Hooks de
`settings.json` valem também para as chamadas dos subagentes, mas não alcançam
outro `claude` aberto por fora. E o `portao_memoria_nova.py` cobre os padrões
comuns de escrita em `Bash` (`>`, `tee`, `cp`, `mv`, `touch`, `ln`); caminho
montado por variável de shell ou escrita por `python -c` passa batido.

## 4.6 Skills: um agente só, que aprende o ofício

A ideia vem da palestra da Anthropic "Don't Build Agents, Build Skills Instead"
(resumo em `skills/aprender/referencia-palestra.md`): em vez de um agente por
área, **um agente geral que abre uma skill para cada tipo de trabalho**. Ao
modelo não falta inteligência, falta a experiência do seu negócio, e é isso que
a skill guarda.

**Skill é uma pasta**, dentro de `<pasta do agente>/.claude/skills/<nome>/`:

```
.claude/skills/conteudo/
├── SKILL.md          o mapa: curto, diz quando usar e qual arquivo abrir em cada passo
├── correcoes.md      o que você já corrigiu neste assunto, com a sua fala e a data
├── pauta.md  roteiro.md  ...   o detalhe de cada passo, lido só quando precisa
└── scripts/          o que se repete e o conferidor que barra entrega incompleta
```

O agente enxerga o tempo todo só o nome e a descrição de cada skill. O
`SKILL.md` ele abre quando o pedido bate, e o arquivo do passo só quando chega
nele. É isso que permite ter dezenas de skills sem deixar o agente lento.

### Os perfis: qual agente você vai montar

O instalador (e o `/agente:setup`) pergunta. Cada perfil acrescenta um bloco de
função ao `CLAUDE.md` e copia as skills dele para `.claude/skills/`:

| Perfil | Para quem | Skills que entram |
|---|---|---|
| **Geral** | assistente pessoal | nenhuma de ofício: você ensina, e ele cria as skills com `/agente:aprender` |
| **Programador** | sites, sistemas, automações, bots, integrações | `programar` (roteiro geral, conserto, conferência, deploy), `frontend`, `backend`, `api`, e da Anthropic: `frontend-design`, `webapp-testing`, `mcp-builder`, `web-artifacts-builder`, `skill-creator` |
| **Conteúdo e marketing** | rede social, vídeo, anúncio | `conteudo` (pauta, roteiro, pacote para gravar, produção, entrega, publicação, variedade), `video` (o editor: corte, legenda, montagem, ferramentas), `motion` (o designer de motion: roteiro de quadros, técnica, texto animado), `trafego`, e da Anthropic: `canvas-design`, `theme-factory`, `skill-creator` |

Quer os dois? São dois agentes: rode o instalador duas vezes, com nomes, pastas,
bots e usuários diferentes (Passo 12). Um agente que programa e um que cuida do
conteúdo, cada um com as suas skills, é a montagem que este manual recomenda.

Já tem um agente instalado e quer só as skills? Copie a mão, sem instalar de novo:

```bash
mkdir -p <pasta do agente>/.claude/skills
cp -rn <este repositório>/perfis/conteudo/skills/* <pasta do agente>/.claude/skills/
```

O `-n` não sobrescreve skill que já existe (ela pode ter correções suas). As da
Anthropic estão em `perfis/anthropic/`, e a lista de cada perfil em `anthropic.txt`.

### De onde veio cada skill, e por quê

Onde a Anthropic publica uma skill melhor ou equivalente, o repositório usa a
dela, em cópia fiel (Apache 2.0, origem em `perfis/anthropic/ORIGEM.md`). Onde
ela não tem nada, a skill é própria, escrita a partir de operação real.

| Assunto | O que entra | Por quê |
|---|---|---|
| Visual de interface | `frontend-design` da Anthropic | É mais enxuta e mais exigente contra "cara de modelo pronto" do que os pacotes genéricos de design. A `frontend` própria fica só com o processo: material real, celular primeiro, conferir no navegador. |
| Abrir a tela e testar | `webapp-testing` da Anthropic | Não havia equivalente. É o que permite ao agente ver o que construiu. |
| Servidor MCP | `mcp-builder` da Anthropic | Não havia equivalente. |
| Criar skill | `skill-creator` da Anthropic **e** `/agente:aprender` | Uma não substitui a outra. A `skill-creator` é melhor para escrever uma skill grande do zero. A `aprender` é melhor no dia a dia: pega a sua correção, grava na skill certa, testa a regra e registra. Os scripts de avaliação da `skill-creator` abrem outra sessão do `claude`, o que derruba o Telegram (11.3.1): para medir, use os da `aprender`. |
| Backend e API | próprias | A Anthropic só publica a `claude-api`, que já vem no Claude Code e cobre apenas a API do Claude. |
| Conteúdo, vídeo, tráfego | próprias | A Anthropic não publica nada de marketing. São as skills com mais correção real acumulada. |
| Arte estática | `canvas-design` e `theme-factory` da Anthropic | Licença clara e sem dependência de serviço pago. |
| Word, PDF, PowerPoint, Excel | não vêm aqui | Instale do marketplace oficial quando precisar: `/plugin marketplace add anthropics/skills` e `/plugin install document-skills@anthropic-agent-skills`. |

### Ferramentas de edição e motion (perfil de conteúdo)

A skill `video` traz o arquivo `ferramentas-de-edicao.md`, que o agente consulta
para escolher e instalar o que o pedido exige. Nada disso vem instalado, e ele
avisa antes de instalar:

- **FFmpeg e ffprobe**: medir, cortar, juntar, mixar, conferir. A base de tudo.
- **Whisper ou faster-whisper**: transcrição com tempo por palavra, para legenda
  e corte de silêncio.
- **Remotion**: vídeo escrito em React, para título animado, placa e motion por
  cima de gravação. Tem licença própria para empresas: confira antes.
- **HyperFrames**: reel ou story animado do zero, a partir de HTML e CSS.
- **three.js com React Three Fiber e Rapier**: cena 3D e física.
- **librosa**: achar a batida da música para cortar no ritmo.
- **Pillow**: quadros transparentes desenhados por código.

O editor e o designer de motion são duas skills. A `video` corta, legenda, monta
e entrega o arquivo. A `motion` desenha o movimento: roteiro de quadros antes de
animar, uma técnica por peça, hierarquia do texto animado, corte na batida e
amostra de 3 segundos antes do render inteiro. Programa de edição com janela (After
Effects, Premiere, CapCut) não roda em servidor sem tela.

### Como a skill melhora: `/agente:aprender`

É a skill do próprio plugin, disponível em todos os perfis. O agente a abre
quando você corrige ou cobra, quando um revisor reprova, quando ele escreve o
mesmo código pela segunda vez e ao fechar tarefa que teve tropeço. Ela manda:

1. escrever o que saiu errado, com a sua fala literal;
2. gravar no lugar certo (`correcoes.md`, o arquivo do passo, um script, a
   memória ou uma skill nova);
3. **refazer a entrega reprovada com a regra nova e ver se passa**, antes de
   gravar. Regra não testada é palpite;
4. rodar o avaliador;
5. registrar em `.claude/skills/REGISTRO.md` e gravar a versão com `git` dentro
   de `.claude/skills` (só na máquina, nada é enviado).

Os dois avaliadores, que você também pode rodar a mão, da pasta do agente:

```bash
python3 <este repositório>/skills/aprender/scripts/avaliar_skills.py
python3 <este repositório>/skills/aprender/scripts/avaliar_gatilho.py --prompt
```

O primeiro confere a estrutura de cada skill, os arquivos que ela cita, os
scripts e **quantas vezes cada uma foi aberta** nos últimos dias (skill que
ninguém abre é candidata a sair). O segundo mede o gatilho: você guarda em
`.claude/skills/casos-gatilho.tsv` pedidos reais seus com a skill que devia
abrir, e ele diz em quantos a descrição acerta.

**E para o agente não esquecer de aprender**, o `gatilho_aprender.py` (em
`orquestracao/`, instalado como na 4.5) segura o fim da tarefa uma vez quando a
sua última mensagem tem cara de correção e nada foi gravado. É opcional, e é
portão pelo mesmo motivo dos outros: instrução escrita se lê por cima.

---

# Parte 5, os opcionais

Nenhum é necessário para o agente funcionar. Leia a linha "para quem serve" de
cada um e pule sem culpa se não for o seu caso.

## 5.1 Áudio: ele escuta suas mensagens de voz

**Para quem serve:** quem manda áudio no Telegram em vez de digitar. Sem isto o
agente avisa honestamente que não escuta e pede por texto.

O agente já enxerga foto e lê documento de fábrica. Só o áudio precisa de ajuda,
porque o modelo não tem ouvido: liga-se um serviço que vira voz em texto. Dois
caminhos, configurados num `audio.json` na pasta do agente.

**Caminho 1, Groq (recomendado).** Faixa grátis generosa (2.000 transcrições e
oito horas de áudio por dia), sem cartão. Crie a chave em
https://console.groq.com/keys, clique em `+ Create API Key`, dê um apelido e
copie a chave, que começa com `gsk_`. Ela **aparece uma vez só**: se fechar sem
copiar, apague e crie outra, leva trinta segundos.

```json
{ "provider": "groq", "groq_api_key": "<COLE AQUI SUA CHAVE gsk_>", "modelo_local": "small" }
```

**Caminho 2, local.** Grátis e privado, o áudio não sai da máquina. Em troca
precisa de Python, baixa um modelo de uns 500 MB na primeira vez e, sem placa
NVIDIA, fica lento. O wizard escreve o `transcrever.py` e grava
`"provider": "local"`.

**Como testar:** mande um áudio pelo Telegram. Ele deve responder reconhecendo o
que você falou.

**Deu errado?** Na Groq, dois detalhes da chamada não podem mudar: o
`;filename=audio.ogg` (ela valida pela extensão e recusa `.oga` com HTTP 400) e o
cabeçalho `User-Agent` (sem ele o Cloudflare devolve 403, `error code: 1010`).
Não resolveu? Grave `"provider": "off"` e siga: o agente volta a pedir por texto
e tudo o mais continua funcionando.

## 5.2 Google: Drive, Gmail e Agenda

**Para quem serve:** quem quer o agente lendo e-mail, arquivo e compromisso.

Não precisa de Google Cloud nem de OAuth na mão: são os **connectors nativos** do
Claude Code.

```
/agente:connect
```

Ou, na mão: rode `/mcp`, autorize **Google Drive**, **Gmail** e **Google
Calendar** um de cada vez no navegador, com a conta que o agente deve enxergar, e
confirme no `/mcp` que ficaram conectados.

**O passo que todo mundo esquece:** as conexões valem **por sessão**. Depois de
autorizar, **reinicie o serviço** (ou religue a janela, no Modo Pessoal). A
sessão que já estava de pé continua sem enxergar as ferramentas novas. Lembre do
cuidado do Passo 11.3 antes de reiniciar.

**Como testar:** peça pelo Telegram "vê meus próximos eventos da agenda".

**Deu errado?** Se ele diz que não tem essas ferramentas, quase sempre é o
reinício. Se nenhum connector do Google aparece no `/mcp`, a conta ou o plano
dessa pessoa pode não ter os connectors habilitados: **não é defeito do plugin**,
e não há nada para consertar na pasta do agente.

**Privacidade, dita e não implícita:** conectar dá ao agente acesso real de
leitura e escrita nos serviços escolhidos. Conecte só o que fizer sentido. Para
desligar, remova a autorização pelo `/mcp` ou revogue na sua Conta Google, e
reinicie.

## 5.3 Skills do Google Ads e Analytics

**Para quem serve:** quem gerencia Google Ads ou Google Analytics e quer o agente
consultando conta, diagnosticando queda e montando relatório. Quem usa o agente
para outra coisa não precisa disto.

**O que instala:** skills de texto, do repositório oficial
`github.com/google/skills`. A instalação de referência usa o commit `eba988f`,
clonado em 04/09/2026, e escolheu **6 das 17**:

- `finding-google-skills` (localiza a skill certa sob demanda)
- `google-ads-api-quickstart`
- `google-ads-api-account-diagnostics`
- `google-ads-api-mcp-setup`
- `google-analytics-admin-api-basics`
- `google-analytics-data-api-basics`

**Por que 11 ficaram de fora**, e o critério serve para a sua escolha também: as 6
de `google-mobile-ads-*` e as 2 de `ima-*` são do lado de **quem vende espaço
publicitário**, e uma agência de tráfego está do lado de **quem compra**; as 3 de
`data-manager-*` exigem projeto no Google Cloud, que é uma decisão de infra à
parte.

```bash
git clone https://github.com/google/skills.git /tmp/google-skills
sudo mkdir -p /opt/skills_comuns
for s in finding-google-skills google-ads-api-quickstart \
         google-ads-api-account-diagnostics google-ads-api-mcp-setup \
         google-analytics-admin-api-basics google-analytics-data-api-basics; do
  sudo cp -r "/tmp/google-skills/$s" /opt/skills_comuns/
  sudo -u <nome> ln -sfn "/opt/skills_comuns/$s" "/home/<nome>/.claude/skills/$s"
done
```

Symlink em `~/.claude/skills/` do usuário do agente, em vez de cópia dentro da
pasta dele: assim **vários agentes no mesmo servidor compartilham a mesma
versão**, e a atualização acontece num lugar só. Anote a origem e o critério num
`ORIGEM.txt` ao lado, para a próxima pessoa saber por que aquelas e não outras.

**As credenciais, e sem elas as skills instalam mas não servem para nada:** uma
**conta Google Ads** com acesso, um **developer token** aprovado (no painel de API
do Google Ads) e o **OAuth** configurado (client id, client secret e refresh
token). Conseguir o developer token não é imediato: o Google avalia o pedido, e o
token nasce com acesso de teste.

**Como testar:** peça um diagnóstico de conta. Se ele responde com número real da
sua conta, funcionou. Se responde explicando a API, faltou credencial.

## 5.4 MCP da Meta (tráfego pago)

**Para quem serve:** quem anuncia no Facebook e no Instagram e quer o agente
lendo campanha, medindo e mexendo em anúncio.

Aqui não se instala nada na máquina: é um **connector da sua conta claude.ai**,
autorizado no navegador.

**A parte honesta, medida em 05/09/2026 na instalação de referência:**

- O connector **Meta Ads, o oficial, funciona.** Devolveu a lista de contas com
  nome, moeda, status e orçamento mínimo. **É o que você deve usar.**
- Um MCP caseiro, apontando direto para a Graph API com credencial de aplicativo,
  respondeu **`Invalid appsecret_proof` em toda chamada** (erro 100 da Graph
  API). **Não monte sua operação sobre um MCP caseiro sem antes fazer uma leitura
  simples e olhar o retorno.**

**A armadilha que custa caro, e que a API não avisa.** Um **token de system user
alcança menos contas que o login do dono**. Na medição de referência: **23 contas
pelo token, contra 63 pelo login**. Quem varre a frota pelo token acha que
verificou tudo e deixa quarenta contas de fora, **sem nenhum erro na tela**. Se o
número de contas que voltou parecer baixo, ele provavelmente está.

**Como testar:** peça a lista de contas de anúncio e compare o total com o que
você vê no Gerenciador de Negócios. Bateu, está tudo à vista. Não bateu, você
está olhando por uma fresta.

**Se o agente cria anúncio por API**, duas regras que já custaram retrabalho: o
Instagram vive no **creative** (sem `instagram_user_id` o anúncio nasce só no
Facebook, e a API aceita sem reclamar), e o pixel vive no **anúncio**, em
`tracking_specs`. E um `{"id": "..."}` de sucesso não prova nada: **releia o
anúncio pela API** antes de dizer que ficou pronto.

---

# Parte 6, quando dá errado

| Sintoma | Causa mais provável | Conserto |
|---|---|---|
| Bot mudo | falta `--channels` no `ExecStart` | confira a linha e reinicie |
| Bot mudo, serviço `active` | duas instâncias, erro 409 | `pgrep -af "claude .*--channels" \| wc -l` tem que dar 1 |
| Bot mudo depois de meses | chat id saiu do `allowFrom`, ou token revogado | confira `access.json` e `.env` |
| Bot mudo depois de reboot | cache de MCP travado | apague `~/.claude/mcp-needs-auth-cache.json` e reinicie |
| "Ele esqueceu de tudo" | falta `--continue`, ou sessão avulsa na pasta | veja qual `.jsonl` está crescendo |
| Ele responde como outro | `WorkingDirectory` errado | aponte para a pasta do agente |
| "Unknown skill" | plugin instalado no meio da sessão | feche e reabra o Claude Code |
| Serviço reinicia em laço | falta `Environment=HOME` | veja os quatro suspeitos abaixo |
| Serviço para pedindo login | Claude Code não logado para o usuário do serviço | `sudo -u <nome> -i`, faça o login |
| Mensagens sumiram | restart no meio de conversa | Passo 11.3, o processo não drena o que está em voo |
| Bot ficou mudo no instante de um comando `claude ...` | `claude mcp list/get` ou outra sessão do CLI sobe uma segunda cópia do plugin e mata o poller | Passo 11.3.1; reinicie o serviço e use o portão da 4.5 |
| Agente caiu sem motivo | disco cheio pelo `inbox` | Passo 11.5 |
| Tarefa agendada não entrega | execução agendada não tem canal | entregue pelo `curl` (Parte 3) |
| Tarefa parou sozinha, sem erro | você criou uma repetitiva | troque pela corrente de avulsos |
| Chat id não está em `approved/` | diretório transitório, pode estar vazio | leia o `allowFrom` do `access.json` |
| Áudio não transcreve (Groq) | falta `;filename=audio.ogg` ou `User-Agent` | veja 5.1 |
| Google conectado e ele não vê | a sessão não foi reiniciada | reinicie o serviço (com o cuidado do 11.3) |

**Serviço reiniciando em laço, os quatro suspeitos na ordem:**

1. Falta `Environment=HOME=/home/<nome>`.
2. Falta o embrulho `/usr/bin/script` (o Claude Code precisa de TTY).
3. O binário `claude` não está no `PATH` declarado: confira com
   `sudo -u <nome> which claude`.
4. O `WorkingDirectory` não existe, ou o usuário não tem permissão nele.

O `journalctl -u <nome>.service -n 50 --no-pager` diz qual dos quatro é.

**Nada disso resolveu?** Rode `/agente:doctor`. Ele gera um
`diagnostico-AAAA-MM-DD.md` na pasta do agente, **sem nenhum dado pessoal**, que
você pode abrir, conferir e mandar para quem te entregou o plugin.

---

# Parte 7, o que este repositório não resolve

Dito agora, para você não descobrir travado no meio.

**Depende de conta sua, e nada aqui substitui:**

- **Assinatura Claude Pro ou Max.** O agente não roda sem login, e no Modo
  Servidor o login precisa estar feito **para o usuário dedicado** (Passo 8).
- **Os connectors do Google e da Meta**, que dependem do que a **sua** conta
  claude.ai tem habilitado. Não aparecendo no `/mcp`, não é defeito do plugin: é
  questão da conta.
- **O developer token do Google Ads**, que passa por aprovação do Google e
  demora.
- **O servidor**, que é infra sua, com custo seu, e precisa de alguém que saiba
  reiniciá-lo quando o provedor der problema.

**Não vem no repositório, e é assim de propósito:** nenhuma credencial, nenhum
token, nenhum `.env` preenchido. Todos os campos deste manual são placeholders.

**Não é fornecido aqui, e você monta se precisar:** as skills de negócio (a
instalação de referência tem quinze skills próprias, de tráfego a financeiro, que
são dela e não deste plugin), os subagentes especializados e qualquer verificador
automático da sua operação. Em `orquestracao/` (4.5) vão portões e um executor
de exemplo, configuráveis, para quem já delega e quer segurar o custo. O que este repositório entrega é o **núcleo**: a
pasta, a identidade, a memória com a regra que a mantém enxuta, o canal do
Telegram e o serviço que segura tudo de pé.

**Limites que não têm conserto, só aceitação:**

- **Reiniciar perde o que está em voo.** Não há fila, não há reentrega. É o
  Passo 11.3, e é o limite mais caro desta lista.
- **Nunca duas instâncias com o mesmo bot** (erro 409).
- **O histórico bruto da conversa é apagado pelo sistema** com o tempo. É
  exatamente por isso que o diário existe.
- No Modo Pessoal, computador desligado é agente dormindo, e mensagem enviada
  nesse período se perde. É só reenviar.

---

# Parte 8, como saber que ficou igual

"Instalei" e "funciona" são coisas diferentes. Esta é a checagem que você faz
sozinho, uma semana depois, para saber se o que você montou é de verdade um
agente que trabalha. Cada item tem um teste, e o teste é a resposta.

**Ele está no ar, e volta sozinho.**

- [ ] `systemctl is-active <nome>.service` responde `active`.
- [ ] `systemctl is-enabled <nome>.service` responde `enabled`.
- [ ] Depois de um `sudo reboot`, ele volta sozinho e responde no Telegram sem
      você fazer nada.
- [ ] `pgrep -af "claude .*--channels" | wc -l` responde `1`.
- [ ] `systemctl is-active obsidian-<nome>.service` responde `active`, e
      `obsidian search query="..."`, rodado pelo usuário do agente, acha uma nota.
- [ ] Sem assinatura do Claude (chave de API ou Codex): `python3 ponte/testar_ponte.py`
      termina com "Todos os casos passaram." e `systemctl --user is-active ponte-<nome>`
      responde `active`.
- [ ] `systemctl --user is-active habblaud`, rodado pelo usuário do agente, responde
      `active`, e a porta 4747 **não** responde de fora do servidor.

**Ele lembra.**

- [ ] Você conta um fato hoje, reinicia o serviço, e amanhã ele ainda sabe. Se
      esquece a cada reinício, falta `--continue`.
- [ ] O `.jsonl` da sessão em `~/.claude/projects/<pasta-com-traços>/` cresce
      conforme vocês conversam.
- [ ] Ele volta de uma compactação avisando, e sem perder o assunto.

**Ele fala do jeito certo.**

- [ ] Responde no Telegram com a personalidade que você escolheu, não genérico.
- [ ] Manda texto limpo, sem asterisco e sem tabela, porque o Telegram não
      renderiza markdown.
- [ ] Avisa antes de uma tarefa longa e volta com uma mensagem **nova** ao
      terminar, em vez de editar a antiga.

**A memória está disciplinada, não só cheia.**

- [ ] `wc -l working-memory.md` continua abaixo de ~100 linhas depois de
      semanas de uso.
- [ ] `memoria/MEMORY.md` continua sendo índice, abaixo de ~40 linhas.
- [ ] `ls diario/` tem um arquivo por dia de uso, e é lá que estão os episódios.
- [ ] Um fato que você contou uma vez está em **um** lugar só, não em três.
- [ ] Ele te pede autorização para a manutenção quando passa de três dias.

**Ele não inventa.**

- [ ] Quando não sabe, diz que vai checar, e checa.
- [ ] Quando não conseguiu conferir, diz que não conferiu, em vez de afirmar.
- [ ] Pedido algo de uma ferramenta que ele não tem, ele oferece conectar em vez
      de chutar uma resposta.

**A operação não perde o que já foi corrigido.**

- [ ] Existe um verificador que roda sozinho e avisa quando reprova (Parte 4.2).
- [ ] Toda correção que já voltou uma vez virou uma linha nele.
- [ ] O disco não está enchendo sem ninguém ver (Passo 11.5).

**Ele delega sem gastar à toa (só se você ligou a 4.5).**

- [ ] `python3 orquestracao/testar_portoes.py` termina em "Todos os casos passaram."
- [ ] Um despacho de subagente sem `model` é negado na sua frente, com o motivo.
- [ ] Criar um arquivo novo em `memoria/` sem o marcador é negado.
- [ ] `python3 orquestracao/uso_memoria.py --pasta .` mostra o que a memória
      entrega e o que nunca apareceu.

**Ele aprende o ofício (perfis programador e conteúdo, Parte 4.6).**

- [ ] `ls .claude/skills/` mostra as skills do perfil.
- [ ] Num pedido do assunto, ele abre a skill e o `correcoes.md` antes de produzir.
- [ ] Você corrige uma entrega e, no fim da tarefa, a sua fala está no
      `correcoes.md` da skill e há uma linha nova em `.claude/skills/REGISTRO.md`.
- [ ] `avaliar_skills.py` termina sem ERRO, e o uso de cada skill aparece.
- [ ] O mesmo erro não volta na semana seguinte.

**Se todos os itens passam, você tem um agente que trabalha.** Se algum falha, o
item aponta a parte do manual que resolve. E o que faz o agente durar não é a
instalação, que é de um dia: é a Parte 3 e a Parte 4, que são de todo dia.
