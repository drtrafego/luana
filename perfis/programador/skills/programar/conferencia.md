# Programar, passo 5: conferir antes de dizer "pronto"

## O que você mesmo confere
- `bash .claude/skills/programar/scripts/conferir_projeto.sh <pasta do projeto>`: roda o que o projeto tiver de checagem (tipos, lint, testes, build) e termina em PASSOU ou REPROVOU. Reprovou, não segue.
- Abra o resultado. Tela: skill `webapp-testing`, com print no celular e no computador, e o console sem erro. API: chame de fora e leia a resposta. Banco: releia o registro gravado. Arquivo: releia do disco.
- Confira o critério de pronto do plano, item por item, e o que não podia quebrar.

## O revisor que não escreveu o código
Mudança que vai para produção passa por um subagente revisor, com `model` escrito no despacho. Ele recebe as falas literais do pedido, o diff e como rodar. Não recebe o seu raciocínio. O mandato é tentar quebrar; ele devolve o comando que rodou e a saída. Até duas rodadas. Revisor que não devolveu relatório não rodou.

## O que vai ao dono
O resultado e pergunta curta: o link, o print, o que mudou em uma linha, o que você não conseguiu conferir. Sem relatório de processo, sem hash, sem nome de etapa.
