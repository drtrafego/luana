# Motion, passos 2 e 4: referência e técnica

Motion não conserta peça sem gancho. Gancho e roteiro primeiro (skill `conteudo`).

## Como decidir
1. **Uma técnica por peça.** Estilo gráfico, 3D com física, desenho animado ou corte na música. Misturar três estoura o tempo de render e o resultado fica sem identidade.
2. **O movimento explica.** Cada animação responde a uma pergunta: o que mudou, para onde olhar, o que vem depois. Movimento que não explica nada sai.
3. **Hierarquia do texto animado.** Uma frase por vez na tela, a palavra que importa maior ou em outra cor, tempo de leitura de pelo menos 0,3 segundo por palavra.
4. **Ritmo.** Corte e entrada de elemento caem na batida ou na sílaba forte da fala. Com música, meça a batida (librosa) e marque os cortes nela. A fala fica sempre mais alta que a trilha.
5. **Referência.** Se ele mandou um vídeo de referência, descreva antes o que ele tem (duração dos planos, tipo de transição, fonte, cor, movimento de câmera) e mostre essa leitura a ele. Referência é estilo, não molde: não copie asset, fala nem personagem.

## Vocabulário mínimo
- **Entrada e saída:** surgir, deslizar, escalar, revelar por máscara. Escolha uma família por peça.
- **Curva:** aceleração suave no começo e no fim para objeto; mola para destaque; linear só para contagem e barra de progresso.
- **Câmera:** aproximação lenta para dar peso, corte seco para mudar de ideia, movimento lateral para comparar.
- **Transição:** a mais simples que mantém o olho no lugar certo. Efeito chamativo em toda troca cansa.

## Antes de renderizar inteiro
Renderize 3 segundos da parte mais difícil, abra o primeiro quadro (é a capa) e três quadros do meio. Cena 3D renderiza em CPU no servidor: se 3 segundos demoram minutos, simplifique antes.

## Depois
Confira pelo `conferir_video.sh` da skill `video` e abra o mosaico. O que ele corrigir sobre movimento, ritmo ou estilo entra em `correcoes.md` com a fala literal.
