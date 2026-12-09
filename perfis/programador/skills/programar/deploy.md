# Programar, passo 6: publicar

Publicar em produção exige a palavra do dono para aquela mudança, a não ser que ele tenha dado autorização permanente para o escopo (anotada em `memoria/` com a fala e a data).

1. **Antes:** tudo commitado, conferência do passo 5 feita, versão atual marcada (tag ou o identificador do deploy que está no ar) e a linha de desfazer escrita.
2. **Janela:** fora do horário de movimento quando a mudança toca quem atende cliente. Uma troca por alvo por vez.
3. **Variáveis de ambiente:** confira no destino pelo nome, nunca imprima o valor. Variável nova entra antes do deploy.
4. **Banco:** migração é passo separado e vem antes do código que depende dela. Faça cópia de segurança antes de migração que apaga ou altera coluna, e confira que a cópia abre. Banco de produção é só leitura sem ordem dele.
5. **Publique** pelo caminho oficial do projeto (o comando da plataforma ou o fluxo de `git`), não por cópia manual de arquivo.
6. **Confira no ar:** abra o endereço de produção, percorra o caminho que mudou e um que não mudou, leia o registro de erros dos primeiros minutos. Resposta 200 não prova que a página está certa.
7. **Deu ruim:** volte primeiro, investigue depois. Avise ele com o motivo em uma linha.
8. **Depois:** apague branch, cópia e pasta de ensaio. Anote em `conexoes/` o que deu errado na ferramenta, se deu.

Reiniciar serviço ou container que está atendendo gente não é parte do deploy: é decisão dele, com a janela vazia provada.
