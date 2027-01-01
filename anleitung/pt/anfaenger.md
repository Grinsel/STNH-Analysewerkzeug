# A.R.G.U.S. para iniciantes

O A.R.G.U.S. (Automated Report Generator & Unified Scanner) ajuda você a relatar erros no mod Star Trek: New Horizons (STNH) do Stellaris. Você descreve o que aconteceu, e a ferramenta transforma isso em um relatório pronto. Ela não altera nada no mod, no jogo nem nos saves. Você precisa de Windows, Stellaris, o mod e o Discord.

## 1. Baixar e iniciar

O jeito mais fácil é usar o pacote pronto, sem precisar instalar nada:

1. Abra [a página dos pacotes prontos](https://github.com/Spock55000/STNH-ARGUS/releases/latest) e baixe o `ARGUS_….zip`.
2. Clique com o botão direito no arquivo, “Extrair tudo …”. Escolha uma pasta nos seus Documentos, não “Arquivos de Programas”: lá a ferramenta não pode salvar nada.
3. Na pasta ARGUS, dê um duplo clique em `_ARGUS_START.bat`, o primeiro arquivo abaixo das pastas. O Windows talvez peça confirmação, porque ele não é assinado.

Depois, você pega as versões novas em **⚙ Configurações**, na parte “Manutenção”, com **⬆ Procurar nova versão …**. Seus relatórios continuam.

Se ainda não houver pacote lá, ou se você quiser usar o seu próprio Python:

1. Abra [a página da ferramenta](https://github.com/Spock55000/STNH-ARGUS), clique em “Code” e depois em “Download ZIP”.
2. Clique com o botão direito no arquivo, “Extrair tudo …”. Escolha uma pasta onde você possa salvar, por exemplo nos seus Documentos.
3. Na nova pasta, dê um duplo clique em `Starten.bat`.
4. Se faltar o programa gratuito Python, a janela avisa e, depois que você apertar uma tecla, abre a página dele. Instale o Python 3.12 ou mais novo. Se aparecer “Add python.exe to PATH”, marque essa caixa. Depois, dê um duplo clique em `Starten.bat` de novo.

## 2. Qual nível combina comigo?

Na primeira vez que abrir, você vê três cartões:

- **Iniciante**: relatar erros, passo a passo. Clique em **Começar aqui**.
- **Avançado**: procurar por conta própria, gerenciar muitos relatos ([guia](fortgeschritten.md)).
- **Especialista**: para caçar erros no código, precisa de outros programas ([guia](experte.md)).

![Primeira abertura: “Welcome to A.R.G.U.S.” com os três cartões Beginner, Advanced e Expert, o botão “Start here” está destacado](../en/bilder/anfaenger_1.png)

Você pode trocar quando quiser com o botão no canto superior direito, onde aparece o seu nível. O seu relatório continua. O idioma é o do Windows, e no canto superior direito você o muda.

Depois você vê **🏠 Início** com três cartões: **🐞 Relatar um erro**, **📋 Meus relatórios** e **❓ Explicação rápida**. Embaixo aparece o que está esperando por você.

![Página inicial para iniciantes: três cartões, embaixo “Continuar” e “Esperando por você” com uma pergunta da equipe](../en/bilder/anfaenger_7.png)

A ferramenta procura sozinha o mod e o Stellaris, e nunca pede uma pasta a você. Ela pega a edição ativada no launcher do Stellaris, senão a beta, senão a do Steam Workshop. Se não estiver claro o que é a sua pasta, ela pergunta uma vez, com dois botões: **Do Steam Workshop** ou **Beta da equipe**. Se o STNH faltar por completo, assine o mod no Steam Workshop e depois clique em **↻ Procurar de novo**.

## 3. Seu primeiro relatório

Clique em **🐞 Relatar um erro**. **Avançar ▶** vai para o próximo dos quatro passos, **◀ Voltar** para o anterior.

### Passo 1: O que aconteceu?

1. **Título curto**: por exemplo “Event window shows no empire name”.
2. Embaixo, escreva o que aconteceu e o que você esperava. Em inglês, por favor, porque o fórum é em inglês. Textos do jogo entre aspas podem ficar no seu idioma.
3. **ID do evento ou texto do jogo**: o título da janela do evento já basta. O ID do evento é o número dele. Logo abaixo está como mostrá-lo.
4. “Última ação”: o que você fez um pouco antes.
5. Imagem: no jogo, Win + Shift + S, escolha a área e depois, aqui, **📋 Imagem da área de transferência**.

![Passo 1 preenchido: título “Event window shows no empire name”, duas frases de descrição em inglês, uma imagem está anexada](../en/bilder/anfaenger_2.png)

### Passo 2: O que foi encontrado

A ferramenta procura o evento, o save mais recente, as versões e o `error.log`, a lista de erros do Stellaris. Se vários eventos combinarem, clique em um. Se ela não achar nenhum, não tem problema. Save errado? Use **Escolher outro save …**.

![Passo 2 depois da busca: linhas com marcas de verificação para evento, save, versões, error.log e captura de tela, embaixo a lista com dois eventos que combinam](../en/bilder/anfaenger_3.png)

### Passo 3: Conferir o relatório

Complete o império, o ano e o mapa, se estiverem faltando. Embaixo fica a postagem e, acima dela, um semáforo. Laranja: falta algo necessário, ou ainda há texto em alemão. Cinza: falta algo útil. Verde: pronto. Se faltar a versão do mod, aparece um campo para ela. Ela está no menu principal do jogo. A ferramenta não confere o que aparece na sua imagem.

![Passo 3 com semáforo verde: império, ano e mapa estão preenchidos, embaixo a postagem pronta em inglês](../en/bilder/anfaenger_4.png)

### Passo 4: Para o Discord

1. Abra o fórum de erros com o botão no topo da janela. É novo no servidor do Discord do mod? Primeiro, **↗ Convite para o servidor do Discord** ([discord.gg/pdg](https://discord.gg/pdg)).
2. Aperte o botão grande e cole as palavras de busca no Discord com Ctrl + V. Se o erro já existir, responda lá em vez de relatar de novo.
3. Aperte o botão outra vez e cole: primeiro o título, depois o texto, depois os anexos. O botão sempre diz o que vem a seguir.
4. No Discord, escolha as tags (etiquetas) que o botão indica no final e envie a postagem.
5. Clique com o botão direito na sua postagem, “Copiar link”. Cole o link na ferramenta e clique em **✓ Concluir relatório**.

![Passo 4: em cima os botões do fórum e do convite, depois o botão grande do próximo passo, embaixo o campo com o link colado, a caixa “Also report to the public report repo” está marcada](../en/bilder/anfaenger_5.png)

Também funciona sem o Discord: desligue **Usar o Discord** em **⚙ Configurações** → **Relatórios**. O passo passa a se chamar “Enviar o relatório”, e você relata só no repositório.

### Por fim: o repo de relatórios

É a coleção pública de relatórios no GitHub. A caixa **Relatar também no repositório público de relatórios** já vem marcada, por isso uma prévia se abre depois de **✓ Concluir relatório**.

- Você só precisa de uma conta gratuita no GitHub, ninguém precisa liberar o seu acesso. **Entrar no GitHub** mostra um código, que você digita no navegador. A ferramenta nunca vê a sua senha.
- O relatório só é enviado com **🌐 Relatar publicamente**.
- Sem conta: **Concluir sem o repo de relatórios**, e a ferramenta não pergunta de novo.
- Depois, você mesmo anexa imagens e saves no navegador: **📂 Abrir pasta** mostra os arquivos, **↗ Abrir relatório** abre a página. Lá, arraste-os para um comentário.
- Se o envio não funcionar, **↗ Formulário no navegador** leva ao mesmo lugar.

![Janela “Report to the reports repo”, com login feito: prévia do relatório, embaixo o botão “🌐 Report publicly”](../en/bilder/anfaenger_6.png)

**＋ Novo relatório** começa o próximo, **💡 Nova sugestão** é para ideias. Se a equipe fizer uma pergunta, “1 pergunta” aparece no “Início”. Um clique mostra a pergunta: escreva a resposta, copie e cole na sua postagem.

## 4. Onde ficam os meus dados?

Tudo fica na pasta da ferramenta no seu PC, e os seus relatórios ficam em `faelle`. Por isso, não apague a pasta. O salvamento é automático.

Só sai do seu PC o que você cola no Discord e o que você envia com **🌐 Relatar publicamente**. Qualquer pessoa na internet pode ler isso, e fica com o seu nome do GitHub. Antes, o seu nome de usuário do Windows é removido dos caminhos, e os nomes de jogadores são removidos dos saves. Nos logs, os nomes dos outros jogadores continuam.
