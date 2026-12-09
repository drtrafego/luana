---
name: backend
description: Roteiro para o lado do servidor de um sistema, com regra de negócio, banco de dados, autenticação, filas, tarefas agendadas, webhooks recebidos, serviço que roda 24 horas e desempenho. Use quando pedirem cadastro, login, permissão, tabela, coluna, migração, consulta lenta, rotina agendada, "o sistema caiu", "não está gravando", "duplicou registro" ou serviço no servidor.
---

# Backend: regra, dado e serviço

Depende de `programar` (roteiro geral, conserto e deploy). Antes de começar, leia `correcoes.md` desta pasta e o arquivo do banco e da hospedagem em `conexoes/`.

## 1. Dado primeiro
- Desenhe a tabela antes da tela. Cada fato mora em um lugar só.
- Toda mudança de estrutura é uma migração versionada, que roda igual em ensaio e em produção. Nada de alterar coluna à mão em produção.
- Migração que apaga ou transforma dado: cópia de segurança conferida antes, e a volta escrita.
- Banco de produção é só leitura sem ordem do dono. Consulta de diagnóstico leva `LIMIT`.
- Dado de um cliente nunca aparece para outro: o filtro por dono do dado fica no servidor, em toda consulta, não na tela.

## 2. Regra de negócio
- A regra fica no servidor. A tela só mostra.
- Valide toda entrada na borda: tipo, tamanho, obrigatório, o que a pessoa pode ou não fazer.
- Operação que pode chegar duas vezes (pagamento, webhook, clique duplo) precisa dar o mesmo resultado na segunda: chave de idempotência ou checagem antes de gravar.
- Dinheiro em centavos, em inteiro, com a moeda ao lado. Data e hora guardadas em UTC e mostradas no fuso de quem lê.

## 3. Segurança
- Segredo em variável de ambiente, fora do repositório. Senha de usuário só com hash próprio para senha.
- Consulta com parâmetro, nunca texto montado com o que o usuário digitou.
- Autorização conferida em cada rota, não só no login.
- Erro para fora é curto; o detalhe fica no registro do servidor, sem senha, token nem documento de cliente.

## 4. Serviço que fica no ar
- Um processo por serviço, com reinício automático e registro em arquivo com rotação. Nunca dois processos do mesmo serviço.
- Tarefa agendada registra quando rodou e o que fez, e avisa quando falha. Tarefa que para em silêncio é o pior caso.
- Chamada para fora tem tempo limite, nova tentativa com espera crescente e um fim. Sem fim, vira fila infinita.
- Servidor pequeno: um build por vez, uma cópia do projeto, processamento em fluxo em vez de carregar tudo na memória.

## 5. Conferir
`conferencia.md` da skill `programar`, mais: releia do banco o que a operação gravou, rode a operação duas vezes para ver se duplica, e teste com um usuário que não deveria ter acesso.

## Correção que ele pedir
Corrija só o apontado, releia o resultado e acrescente em `correcoes.md` a fala literal e a data.
