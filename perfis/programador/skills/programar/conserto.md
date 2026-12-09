# Programar, passo 2: achar a causa antes de consertar

1. **Sintoma com prova.** O que acontece, onde, desde quando. Peça ou ache a evidência: print, mensagem de erro, horário com fuso.
2. **Reproduza.** Sem reproduzir você não sabe se consertou. Não dá para reproduzir? Diga isso e trabalhe pelos registros.
3. **Siga o caminho real de ponta a ponta.** Uma requisição ou mensagem de verdade, da entrada à saída: quem recebe, o que grava, o que chama, o que devolve. O defeito está no primeiro ponto em que o esperado e o real se separam.
4. **Compare com o que funciona.** Um irmão que funciona (outra rota, outro bot, a versão de ontem pelo `git diff`) mostra a diferença mais rápido que ler o código inteiro.
5. **Feche a causa raiz** com: o comando e a saída reais, o arquivo e a linha, a linha do tempo, e uma hipótese que pudesse ter sido derrubada e não foi. "Deve ser" não é causa.
6. **Conserte em cópia ou em branch**, nunca no arquivo vivo. Diff pequeno, checagem de sintaxe, teste pelo caminho real em ambiente de ensaio, sem mensagem para cliente real.
7. **Meça antes e depois.** Anote o estado antes da troca (o que passa, o que falha). Depois da troca, a mesma medição, e uma segunda conferência com uso real mais tarde. Até lá diga "trocado, aguardando uso real", não "consertado".
8. **Desfazer pronto.** Antes de trocar, tenha escrita a linha que volta ao estado anterior.

Log de container se lê do arquivo, com `tail`, não com comando que fica aberto seguindo a saída. Todo comando de diagnóstico leva `timeout`.

Diferença legítima de negócio entre dois sistemas parecidos não é defeito: confirme com o dono antes de "igualar".
