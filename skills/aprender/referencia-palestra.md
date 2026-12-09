# Palestra "Don't Build Agents, Build Skills Instead" (Barry Zhang e Mahesh Murag, Anthropic, AI Engineer Code Summit, 16 min)

Vídeo: https://www.youtube.com/watch?v=CEvIs9y1uog . O que os slides mostram, na ordem:

1. **Como pensávamos agentes**: um agente por área (código, pesquisa, finanças, marketing). **Agora**: um agente geral que usa código e arquivos para qualquer caso de uso.
2. **O que falta**: o gênio da matemática não sabe fazer imposto; o profissional experiente sabe. Falta experiência do trabalho, não inteligência.
3. **Skill é uma pasta**. Exemplo na tela: `anthropic_brand/` com `SKILL.md`, `docs.md`, `slide-decks.md` e `apply_template.py`.
4. **Scripts como ferramentas**: `slide-decks.md` traz as regras de cor e termina com "use o script `./apply_template.py` para atualizar o arquivo"; o script faz o trabalho repetido.
5. **Divulgação progressiva**: (a) só `name` e `description` ficam sempre à vista; (b) o `SKILL.md` tem visão geral, cores e uma seção "Workflows" com "ao criar apresentações leia `./slide-decks.md`; ao criar documentos leia `./docs.md`"; (c) os arquivos de detalhe só são lidos quando o trabalho pede.
6. **Tipos de skill**: de base (documentos, ciência), de parceiros (Browserbase, Notion) e de empresa/time (o jeito da casa de trabalhar).
7. **Tendências**: skills mais complexas e de produção; skills completando conexões MCP (MCP conecta, skill ensina); gente que não programa criando skills de alto valor.
8. **Quadro completo**: agente + conexões MCP de um lado + pasta de skills no sistema de arquivos do outro.
9. **Como as skills evoluem**: *Avaliação* (o cartão do exemplo mede quatro coisas: acerto do gatilho, 8 de 10 casos; qualidade da saída no formato esperado; execução do script, que no exemplo falhou; estrutura válida do `SKILL.md`), *Versão* (linha do tempo com datas) e *Composição* (skill que depende de outras skills, de MCP e de pacotes).
10. **Base compartilhada**: vários usuários alimentando a mesma caixa de skills; o que um ensina vale para todos.
11. **Aprendizado contínuo**: dia 1 sem skills (inteligente), dia 5 com algumas (capaz), dia 30 com muitas (útil).
12. **Camadas**: modelo = processador; agente = sistema operacional; skills = aplicativos.

## Como cada ponto aparece neste agente

| Na palestra | Aqui |
|---|---|
| Um agente geral, não um por área | O agente é um só; cada tipo de trabalho é uma skill em `.claude/skills/` |
| Falta experiência, não inteligência | `correcoes.md`: o que o dono já ensinou sobre o assunto |
| Skill é uma pasta | `./modelo-de-skill.md` |
| Scripts como ferramentas | `scripts/` e o conferidor `checar_*.py` |
| Divulgação progressiva | `description` sempre à vista, `SKILL.md` como mapa, arquivo do passo só quando precisa |
| Avaliação | `scripts/avaliar_skills.py` (estrutura, scripts, uso) e `scripts/avaliar_gatilho.py` (gatilho) |
| Versão | `REGISTRO.md` e `git` dentro de `.claude/skills` |
| Composição | Dependências escritas na própria skill; conexões em `conexoes/` |
| Aprendizado contínuo | Esta skill, e o gatilho de fim de tarefa (`orquestracao/gatilho_aprender.py`) |
