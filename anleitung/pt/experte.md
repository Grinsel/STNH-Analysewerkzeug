# A.R.G.U.S. para especialistas

> Este guia só acrescenta o que existe a mais no nível especialista. A janela, a caça a bugs, o relatório de bug, os relatórios, o repo de relatórios, o plano de teste e as configurações estão no [guia para usuários avançados](fortgeschritten.md) e valem aqui do mesmo jeito.

Para caçar erros no código do mod, com IA se você quiser.

Princípio: o que está no relatório foi testado no jogo ou está comprovado nos arquivos. A IA ajuda a procurar e explicar, ela não decide nada. As correções são testadas em um pequeno mod próprio, e o mod em si continua sem alterações.

Neste nível você pode escrever no seu idioma, o relatório é traduzido no final. Em negrito estão botões, áreas, campos e caixas de marcar.

- [1. Configurar Especialista](#1-configurar-especialista)
- [2. A janela neste nível](#2-a-janela-neste-nível)
- [3. Análise com IA](#3-análise-com-ia)
- [4. Relatório de bug com IA e tradução](#4-relatório-de-bug-com-ia-e-tradução)
- [5. Muitos rascunhos com IA](#5-muitos-rascunhos-com-ia)
- [6. Claude e as respostas dos desenvolvedores](#6-claude-e-as-respostas-dos-desenvolvedores)
- [7. Mod de teste](#7-mod-de-teste)
- [8. Localização](#8-localização)
- [9. Textos e prévia](#9-textos-e-prévia)
- [10. Eventos e flags](#10-eventos-e-flags)
- [11. MIDAS, a verificação geral](#11-midas-a-verificação-geral)
- [12. Comparar versões do Stellaris](#12-comparar-versões-do-stellaris)
- [13. Benchmarks: quão boa é cada IA local?](#13-benchmarks-quão-boa-é-cada-ia-local)
- [14. Para consulta](#14-para-consulta)

## 1. Configurar Especialista

Na primeira vez que você muda para “Especialista”, a janela “Configurar Especialista” abre sozinha. Depois, você a encontra em **⚙ Configurações** → **IA** → **🧭 Configurar Especialista …**. Embaixo, na janela principal, aparece cada IA que você usa, com o seu estado. Um clique no nome abre direto o passo certo. Ela tem seis passos: Ollama, modelo local, modelo de imagem, Claude Code, ChatGPT e Gemini.

- Cada passo mostra “✓ já existe”, “– falta” ou “pulado”. **Pular** sempre funciona, e **Verificar de novo** olha o que já está presente. O “Especialista” também funciona totalmente sem IA.
- Você mesmo instala os programas pela página oficial, o botão a abre. A ferramenta não instala nada e não faz login por você em lugar nenhum. Modelos, ela só baixa com um clique.
- **Fechar** no meio não é problema, da próxima vez continua de onde parou.
- Se faltar algo para um botão, ele fica cinza. Um clique nele diz o que falta, e **🧭 Configurar passo a passo** abre exatamente esse passo. Os outros botões continuam funcionando. Quando a IA existir depois, o botão passa a funcionar sem reiniciar, no máximo depois de **↻** ou **Verificar de novo**.
- O botão do Gemini só aparece quando há uma chave cadastrada.

As informações sobre Ollama e Claude Code foram conferidas nas páginas oficiais em 28.12.2026.

### Passo 1: Ollama

O [Ollama](https://docs.ollama.com/windows) é um programa gratuito. Ele faz uma IA rodar no seu PC, sem conta. Os seus textos ficam no seu PC.

Você precisa de:

- Windows 10 22H2 ou mais novo, Home ou Pro. Não precisa de direitos de administrador.
- Pelo menos 4 GB de espaço para o programa. Os modelos são à parte.
- Para uma velocidade razoável, uma placa de vídeo com muita memória. Na NVIDIA, o driver 551.61 ou mais novo.

Como fazer:

1. Clique em **↗ Abrir a página do Ollama** ([ollama.com/download/windows](https://ollama.com/download/windows)).
2. Baixe o arquivo lá e abra.
3. Depois disso, o Ollama roda em segundo plano. Volte à ferramenta e clique em **Verificar de novo**.
4. Se aparecer “✓ já existe”, siga com **Avançar ▶**.

### Passo 2: Modelo local

O modelo é a IA em si. Quanto maior, melhores as respostas, mas ele precisa caber na memória da sua placa de vídeo. Senão, fica muito lento. A ferramenta lê quanta memória a sua placa tem e já escolhe um adequado:

| Modelo | Download | Memória de vídeo | |
|---|---|---|---|
| `qwen3.8:27b` | 17,7 GB | a partir de 24 GB | o recomendado, medido com casos reais |
| `qwen3:14b` | 9,3 GB | a partir de 16 GB (estimado) | não medido com esta ferramenta |
| `qwen3:8b` | 5,2 GB | a partir de 10 GB (estimado) | não medido, ajuda pouco em casos difíceis |

1. Se já houver um modelo no seu PC, escolha-o no topo e clique em **Usar este**. O modelo que você escolheu continua configurado.
2. Senão, clique em um. Embaixo aparece se há espaço livre suficiente. Depois do download, devem sobrar 3 GB livres.
3. Clique em **⬇ Baixar**. A barra mostra o progresso, **Cancelar** interrompe. Da próxima vez, continua de onde parou. Se você fechar a janela, o download também termina.

Os modelos ficam na sua pasta de usuário, em `.ollama`. Se houver pouco espaço lá, você pode movê-los com a variável de ambiente `OLLAMA_MODELS`, que é uma configuração do Windows em que fica a nova pasta. Como fazer isso está na página do Ollama.

Sobre o modelo recomendado: no caso de teste do Spock, ele consultou 11 vezes e achou a causa sozinho. O `qwen3-coder:30b` não consultou e chutou. Os [benchmarks](#13-benchmarks-quão-boa-é-cada-ia-local) medem quão bom é o seu modelo.

### Passo 3: Modelo de imagem

Não é necessário. O `qwen3-vl:8b-instruct` (6,2 GB, a partir de 8 GB de memória de vídeo) lê o texto das suas imagens e escreve na descrição. Ele é baixado do mesmo jeito que o modelo anterior. Sem ele, você mesmo digita o mais importante.

### Passo 4: Claude Code

O [Claude Code](https://code.claude.com/docs/en/setup) é um programa da Anthropic. O Claude é o melhor para achar causas difíceis e confere o que a IA local diz.

Você precisa de:

- Windows 10 1809 ou mais novo e 4 GB de memória RAM. Não precisa de direitos de administrador.
- Uma conta Pro, Max, Ultra, Team, Enterprise ou Console. A gratuita não basta. Cada consulta usa parte da sua cota, e a ferramenta pergunta antes.

Como fazer:

1. Clique em **↗ Abrir o guia da Anthropic**. Lá há vários caminhos.
2. Um deles é o WinGet, o instalador do Windows. O pacote se chama `Anthropic.ClaudeCode`, e o comando exato está na página. Por esse caminho, o Claude Code não se atualiza sozinho depois.
3. Depois, abra uma nova janela do prompt de comando e digite `claude --version`. Se aparecer um número de versão, o programa está instalado.
4. Digite uma vez `claude` e faça login no navegador.
5. De volta à ferramenta, clique em **Verificar de novo**. Se o Claude Code ainda aparecer como ausente, feche a ferramenta uma vez e abra de novo. Ela só verifica se o programa existe, não se você fez login.

### Passo 5: ChatGPT

Não é necessário. A ferramenta consulta o ChatGPT pelo [Codex](https://learn.chatgpt.com/docs/codex/cli), o programa da OpenAI. Você precisa de uma conta paga do ChatGPT, a gratuita não basta, e do Windows 11 versão 24H2 ou mais nova. Cada consulta conta na sua cota, a ferramenta pergunta antes.

1. Clique em **↗ Abrir o guia da OpenAI** e instale o Codex.
2. Digite `codex login` no prompt de comando e entre pelo navegador. A ferramenta não mexe no seu login.
3. Clique em **Verificar de novo**. A ferramenta também testa, sem nenhuma consulta, se o Windows consegue isolar o Codex com segurança. Senão, ela não usa o ChatGPT.

### Passo 6: Gemini

Não é necessário. O Gemini é a IA do Google e precisa de uma chave própria, um tipo de senha para programas. Trechos do mod e a sua descrição vão para o Google. Dependendo da conta, o Google pode reutilizá-los.

1. Clique em **⚙ Abrir Configurações, “IA”**.
2. Leia **↗ Termos** e **↗ Preços**. Para programas oferecidos a usuários na UE, na Suíça e no Reino Unido, o Google só permite a versão paga. Se você trabalha com uma beta não pública, leia isso antes.
3. **↗ Obter chave** abre [aistudio.google.com/apikey](https://aistudio.google.com/apikey). Crie ali uma chave e copie.
4. Cole em **Chave:** e clique em **Salvar**. Ela fica só no cofre de credenciais do Windows. **Excluir chave** a remove dali; no Google, ela continua válida até você excluir lá.
5. Escolha o modelo. **Testar conexão** faz uma consulta minúscula.

### Tudo pronto?

Embaixo, na janela principal, há à direita duas etiquetas: “Ollama pronto” (IA local, verde) e “Claude Code” (amarela). Colorida quer dizer disponível. **↻**, ao lado do modelo, verifica de novo. Em **⚙ Configurações** → **IA**, uma tabela mostra qual IA funciona por qual caminho, quanto custa e como está.

### Qual IA para quê?

- Erros de texto e de tooltip: local, revisor “automático”. Mecânica, travamentos, desempenho (velocidade do jogo): direto ao Claude.
- A IA local acha a causa quando as provas estão no contexto, ou seja, no texto que ela recebe. As sugestões de correção e a verificação cruzada feita por ela mesma não são confiáveis; a verificação cruzada costuma concordar fácil. Por isso, escolha o revisor “automático” ou “Claude” e sempre teste as sugestões.
- Você escolhe com o que trabalha em **⚙ Configurações** → **IA**, em **Qual IA você usa?**. As desmarcadas somem de toda a ferramenta. **IA principal** é a IA nos botões, e os revisores entram um após o outro. Também funciona totalmente sem IA local: o Ollama então não é procurado nem iniciado.
- Sem IA local, tudo funciona também só com o Claude: se o revisor estiver em “local” e não houver modelo, não há verificação cruzada, e isso aparece acima da análise. **👁 Ler imagem** envia a imagem ao Claude, depois de uma pergunta, quando não há modelo de imagem local. Nenhuma imagem é enviada sozinha.
- Sem as duas IAs, a busca, o relatório de bug e as sugestões continuam funcionando.

### Quanto custa?

A IA local não custa nada. Antes de cada consulta ao Claude, a ferramenta pergunta e diz quantas serão no máximo. “Automático” só pergunta quando a IA local está em dúvida; se você disser “Não”, o resultado dela fica. “Não perguntar de novo” desliga isso, e em **⚙ Configurações** dá para religar com **Perguntar antes de cada consulta ao Claude**. Se a cota acabar, aparece a partir de quando continua, caso o Claude Code informe. Nada é estimado.

O mesmo vale para o ChatGPT; lá a opção se chama **Perguntar antes de cada consulta ao ChatGPT**. Cada consulta conta na cota da sua conta do ChatGPT.

## 2. A janela neste nível

- Na área “Caso”, em “Buscar”, aparecem a mais os botões de análise. A pequena linha “Configurações” embaixo deles abre: modelo local (**Modelo:**), **📊 Benchmarks** e verificação cruzada.
- Em **🔬 Verificar o mod** há também **🌐 Localização**, **🧩 Eventos e flags** e **🔬 MIDAS**; em **🧪 Testar**, o **🧪 Mod de teste** e **👁 Textos e prévia**; em **🔄 Versões**, a comparação de duas versões do Stellaris.
- Nas configurações aparece a mais a área **IA**. A IA explica no idioma definido em “Geral”.
- Enquanto o Stellaris está rodando, a IA local fica muito lenta (o jogo ocupa a memória de vídeo). Para analisar, feche o jogo ou use o Claude. Depois de cada análise, a barra de status mostra tokens/s (a velocidade de escrita; um token é um pedaço de palavra) e a parte que está na memória de vídeo.
- **⏹ Cancelar** interrompe uma consulta de IA em andamento e libera a interface.
- O texto na janela própria (**⧉**) também é atualizado enquanto uma IA escreve.
- Você pode trocar de caso enquanto a IA ou a tradução está rodando: o resultado vai para o caso em que foi iniciado. Também há salvamento depois de cada análise e tradução.

### Continuar trabalhando enquanto o MIDAS ou o Claude roda

Abrir, editar, criar e relatar casos, status, tags, histórico com desenvolvedores, plano de teste e mod de teste continuam funcionando enquanto o [MIDAS](#11-midas-a-verificação-geral) roda. Só fica bloqueado o que precisa de IA ou busca, e a troca da pasta do mod. Um clique nisso mostra o motivo embaixo. No canto superior esquerdo aparece até onde o MIDAS chegou, e um clique traz a janela para a frente.

O mesmo vale para “Verificar com Claude” no histórico com o desenvolvedor, para a pergunta ao Claude e para “Analisar com Claude”. O resultado vai para o caso sobre o qual você perguntou, mesmo que outro esteja aberto. No canto superior esquerdo aparece **☁ Claude trabalhando, ir ao caso**, e um clique leva até lá. Só roda uma consulta de cada vez. Se o caso estiver no arquivo, a resposta fica lá. Se tiver sido excluído, ela fica na pasta de depuração, e um aviso aparece embaixo.

## 3. Análise com IA

Na área “Caso”, passo “Buscar”, aparece a mais “Analisar (opcional)”. Aqui você pode descrever no seu idioma.

### Ler a imagem

Depois de anexar, o modelo de imagem lê a captura de tela, e **👁 Ler imagem** lê de novo a imagem mostrada. Se o `debugtooltip` estiver ligado no jogo, ele também lê o ID do evento e a chave interna (por ex. `tr_might_5`). Os saves avaliados também vão para a IA.

### Tarefa para a IA (opcional)

- **Tarefa para a IA:** é uma pergunta específica, por ex. “Verifique se essas tecnologias podem ser dadas a um império que não é Borg”. Outra opção é começar uma linha na descrição com “Auftrag:”.
- Erros de texto geralmente não precisam de tarefa: quando se trata de um texto, a IA verifica sozinha se há idiomas misturados, se o texto também falta em outros idiomas, se aparece uma chave crua e se o texto em alemão bate com o inglês, e sugere uma tradução. **ⓘ**, ao lado do campo, mostra a lista completa. Ela está em `regeln.md` (seção “immer mitprüfen”, o que sempre conferir) e pode ser alterada ali.
- O campo cresce enquanto você escreve; para tarefas longas há **⤢ Janela grande**.
- Nomes da tarefa também são buscados. Então, pode citar os dois lados, por ex. “Por que não em Proto Bio-Masse?”.

O que a [caça a bugs](fortgeschritten.md#2-caça-a-bugs) diz sobre descrição e termos de busca vale também para a tarefa: chaves internas, IDs de planetas e “Você quis dizer …?”. Se depois da busca faltar a cadeia de disparo, a IA local tende a chutar. Nesse caso, acrescente uma chave ou use o Claude.

### Analisar

Acima do resultado há uma caixa colorida: O que é? Qual é a correção? O que fazer agora? Um clique na linha colorida a recolhe. Ela não vai para o relatório de bug.

- ✓ Verde: causa encontrada e confirmada.
- ◐ Amarelo: encontrada, mas há pontos em aberto (listados ali), também toda análise sem verificação cruzada.
- ? Laranja: faltam provas.
- ✗ Vermelho: refutada ou interrompida, não relate assim.

Se uma análise citar arquivo e linha, a ferramenta relê o trecho sem IA e o passa junto para a verificação cruzada local. O que não existe aparece em “Análise da IA” e conta como não comprovado.

Acima dos resultados está o que vai para a IA. O Claude vê todas as imagens do caso, mesmo as que só estão no relatório de bug. A IA local não vê imagens, só o texto lido na descrição.

Os botões:

- **🖥 Analisar localmente** é gratuito e bom para explicar a causa. Se o caso foi buscado com uma versão antiga, a ferramenta busca de novo sozinha antes.
  - Vários pontos: se a tarefa (senão, a descrição) tiver várias perguntas ou uma lista, uma janela mostra os passos. Você pode mudar, desmarcar, acrescentar ou enviar tudo em uma consulta só. Cada ponto é tratado separadamente com as ocorrências certas e salvo na hora, e no final vem um resumo. Depois de uma interrupção, clique de novo em “Analisar localmente”: ela continua no próximo passo.
  - Com vários rascunhos em sequência, os pontos encontrados são tratados um a um sem perguntar. Antes de começar, aparece quantos passos são; a caixa **Trabalhar os pontos separadamente** desliga isso. Dá para parar depois de cada passo.
  - Se um caso longo não couber no contexto do modelo (`ollama_num_ctx` em `einstellungen.json`), primeiro saem os gatilhos e as últimas ocorrências, e por fim os textos longos são encurtados. O que falta aparece na barra de status.
- **☁ Analisar com Claude**: o Claude busca sozinho no mod e no vanilla e sugere uma correção (gasta tokens).
- **☁ Analisar com Gemini** aparece quando há uma chave própria do Google em **⚙ Configurações** → **IA**. O Gemini consulta sozinho, como a IA local, e só lê. Cada passo conta como uma consulta, e antes vem uma pergunta com o número máximo. Trechos do mod vão para o Google. Também pode ser escolhido como **Revisor**, mas “automático” sempre usa o Claude.
- **☁ Analisar com ChatGPT** aparece se você usa o ChatGPT e o Codex está pronto ([passo 5](#passo-5-chatgpt)). O ChatGPT olha sozinho no mod e no jogo base e só lê. Conta na sua cota, e antes vem uma pergunta.
- ChatGPT, Gemini e outros no navegador: **📋 Copiar prompt**, depois escolha “para o navegador (ChatGPT, Gemini e outros)”, cole lá (arraste as imagens para a caixa de entrada) e traga a resposta de volta com **📥 Colar resposta da IA …**. A ferramenta a confere sem IA. Se você quiser, a IA local ou o Claude conferem depois. O botão direito em “Análise da IA” mostra a última resposta de cada IA.
- **Verificação cruzada**: como revisor, recomenda-se “automático”: verificar localmente, e o Claude só se a verificação local não for clara (veredito diferente de CONFIRMADO, contradição na lista de verificação ou um `event_target` que não é salvo em lugar nenhum).
- Verificação automática (sem IA): se a IA local citar arquivos, eventos ou comandos que não estão nas ocorrências, ou não der número de linha, ela precisa corrigir uma vez. O que continuar sem prova aparece acima da análise.
- “CORRIGIDO” como veredito quer dizer: se o Claude, como revisor, rejeitou a análise local, a ferramenta adota a versão do Claude. Ela não foi conferida outra vez, então teste no jogo.

### Pergunta ao Claude

**Pergunta ao Claude:** fica embaixo, à direita: insista, discorde ou informe o resultado de um teste (“Testei, o nome continua vazio”). O Claude conhece o histórico do caso até ali. Se a causa ou a correção mudar, a ferramenta adota a nova versão. **☁ Perguntar** envia, e cada pergunta gasta tokens. Para perguntas longas: **⤢ Janela grande**. Fechar mantém o texto, Ctrl + Enter envia.

O Claude recebe automaticamente o estado atual: suas mudanças no mod de teste (diferença em relação à beta), as marcas ✓ / ✗ com nota, as tentativas sem sucesso e as linhas de log. O Claude também pode ler o log de depuração do caso. Então basta: “Mudei algo, olhe de novo.” Salve o arquivo antes.

### Assunto complexo

A caixa **Assunto complexo** (acima dos resultados) serve, por exemplo, para erros de cálculo:

- Marque antes. A IA local fica bloqueada, e “Analisar com Claude” funciona mesmo sem “Buscar no mod”.
- O Claude deve seguir o caminho do cálculo pelos scripts, comparar com o vanilla, calcular exemplos com números e procurar provas contrárias. Limite de tempo de 30 minutos em vez de 10.
- Nada começa sozinho. Mas o clique gasta bem mais tokens que uma análise normal.
- Segunda rodada só se “Claude” for escolhido expressamente como revisor (custa mais uma vez).
- Ajuda na descrição: o que o tooltip diz (esperado) e o que acontece no jogo (real), com números.

### A IA local consulta sozinha

Se o modelo escolhido souber usar ferramentas, ele pode buscar e ler no mod, no Stellaris e na pasta do caso. Cada passo aparece com 🔍 em “Análise da IA”, e o que foi lido fica no log de depuração (`…_nachgesehen.txt`).

- Primeiro consultar, depois afirmar: se ele citar uma causa sem fazer nenhuma busca, é pedido uma vez que consulte. Depois disso, aparece “Faltam provas”. As exceções são erros de texto cuja prova já está nas ocorrências. “Falta …” só vale se ele procurou.
- O próprio “CONFIRMADO” só conta se houve consulta para a análise. Senão, o Claude verifica (revisor “automático”) ou aparece “sem veredito claro”.
- Ele só pode ler. Caminhos fora dessas pastas são recusados, também por `..` ou atalhos.
- Limites por resposta: 12 passos, 8 minutos, 40.000 caracteres. **⏹ Cancelar** vale na hora.
- Para desligar: **⚙ Configurações** → **IA** → **IA local pode consultar sozinha**. Modelos sem ferramentas só conhecem as ocorrências. Isso aparece acima dos resultados e na análise.
- Sem IA, a ferramenta consulta antes e verifica depois: classe da espécie, arquétipo, éticas e governo do jogo salvo, uma tabela completa das etapas de uma situação, o tamanho dos arquivos. Se a IA disser que algo está escrito errado ou aninhado errado, mas no jogo base está igual, isso conta como refutado e não como causa. Para desligar: **Consultar e verificar mais para a IA** na mesma seção.
- Modelos que pensam (por ex. `qwen3.8:27b`): a barra de status mostra “pensando …”, e o raciocínio não aparece na resposta. Para sobrar espaço, eles recebem menos ocorrências em casos longos. As que ficaram de fora aparecem como uma linha “outra ocorrência”.

### Deixar o Claude Code e o Codex consultarem (experimento)

Se você trabalha com o Claude Code ou o Codex no mesmo PC, eles podem consultar a ferramenta: ler um caso, procurar relatórios, achar um evento ou uma chave, comparar duas edições em um trecho, ler o último log, ver achados do MIDAS e conferir o que está esperando por você. Ative em **⚙ Configurações** → **IA**, e então **📋 Mostrar a entrada …** mostra a linha pronta para copiar. A ferramenta nunca muda sozinha as configurações do Claude Code ou do Codex. A IA só pode ler, não pode alterar, apagar nem enviar nada. Ela não recebe o estado de desenvolvimento, os saves, os nomes nem os caminhos completos. O que ela consulta vai para o provedor dela e gasta a sua cota.

**Treinar a comparação:** em **⚙ Configurações** → **Manutenção**, **🎓 Abrir o treino …** abre a janela de comparação com relatórios inventados. Você pode experimentar tudo: nada é salvo, nada vai para o repo, seus casos ficam como estão.

## 4. Relatório de bug com IA e tradução

Os campos estão no [guia para usuários avançados](fortgeschritten.md#3-relatório-de-bug). Neste nível, você preenche no seu idioma e traduz no final.

1. **⇦ Trazer da caça a bugs** também preenche a possível causa (IA e fatos confirmados). Confira: se a explicação da IA estiver errada, troque pelo texto comprovado. Depois de uma análise de IA, o resumo traz uma sugestão em inglês; confira e ajuste. A ferramenta não sobrescreve o seu próprio texto.
2. **Σ Do caso inteiro …** (ao lado de “Problema”) usa todas as rodadas, não só a última resposta: resumir localmente ou com o Claude, ler e alterar na prévia, marcar, aceitar. Embaixo está o que ficou de fora. Onde já há texto, a caixa vem desmarcada. O que estava antes fica no log de depuração do caso (`bugreport_vorher.json`).
3. A correção vem do mod de teste, veja a [seção 7](#7-mod-de-teste).
4. **🌐 Traduzir campos p/ inglês (local)**: código, `Schlüssel` e textos do jogo entre “…” ficam sem mudança. O seu título continua, e o inglês vai para o campo **Título no fórum (inglês)**. Ele vale na postagem; as suas listas continuam mostrando o seu. **↶ Desfazer tradução** traz de volta a versão em alemão. O aviso “Ainda em alemão” mostra os restos. Com **Outra IA** ao lado você usa outra que esteja configurada.

Em um [complemento](fortgeschritten.md#complemento), **🌐 Para inglês** traduz com a IA local. Sem IA local, o seu texto fica sem tradução.

## 5. Muitos rascunhos com IA

Em “Relatórios”, a barra acima da tabela tem mais dois botões: **🖥 Analisar localmente** e **⚖ Pré-triar …**, além de **☁ Analisar com Claude**.

### Analisar vários em sequência

- Selecione os rascunhos e depois **🖥 Analisar localmente**. A própria IA local também faz a verificação cruzada, e o Claude nunca é consultado. Na coluna **Situação da verificação**, aparece depois:
  - “com prova”: causa encontrada, verificação cruzada confirmada. “incerto”: não está claro. “Faltam provas”: nenhuma causa encontrada. “Claude”: analisado pelo Claude, sem verificação cruzada. Um clique no título da coluna ordena.
  - O que não está comprovado já vem selecionado no final. **☁ Analisar com Claude** pergunta antes e diz a quantidade. Para cada rascunho, sai uma consulta.
  - Enquanto a janela está rodando, o resto fica bloqueado, senão o que você digitasse iria para o caso errado. O seu caso aberto volta depois sem mudanças.
  - **Modelo** e **Revisor**, ao lado, valem só para “Analisar localmente” e só para essa fila. Já vêm escolhidos o modelo da linha de cima e o revisor “local”. Com “automático” e “Claude”, vem antes uma pergunta sobre quantas consultas serão no máximo. O Claude analisa sem revisor.
  - **⏹ Parar após este caso** deixa o atual terminar. Se dois falharem seguidos, ela para sozinha. Os prontos estão salvos, os demais selecionados: um clique continua dali.
  - Cota esgotada: o que funciona sem o Claude continua rodando. Os demais esperam, e no final aparece quantos são e a partir de quando continua. Se o Claude Code não informar o horário, isso é avisado. **▶ Continuar** os retoma. Com a caixa “continuar automaticamente …”, isso acontece depois do horário informado, se a janela estiver aberta e ninguém usar mouse ou teclado por dois minutos. O que já foi analisado localmente fica, e o Claude só faz a verificação. Na coluna “Avaliação” aparece “aguardando o Claude” enquanto isso. Depois, também dá para fazer por **⚖ Pré-triar …**.
  - São pulados casos relatados, sugestões, o arquivo, casos sem descrição e casos da outra edição.

### Pré-triar

- **⚖ Pré-triar …** (área Relatórios), quando há muitos rascunhos sem análise: selecione os rascunhos, clique e depois **🖥 Avaliar localmente** ou **☁ Avaliar com Claude**.
  - A IA recebe só título, descrição, tarefa e o número de imagens. Vários rascunhos vão em uma consulta: até 8 no local, até 20 no Claude. O Claude só é consultado depois de uma pergunta.
  - Resultado: “pequeno”, “médio”, “grande” ou “incerto” (a descrição não basta), um motivo curto e um caminho: “só local”, “local, Claude se incerto” ou “direto ao Claude”. É uma recomendação, não uma causa.
  - ☑ desmarca ou marca um rascunho. Para mudar o caminho: selecione linhas (Ctrl + A: todas) e escolha no canto superior direito. Embaixo aparece quantas consultas ao Claude serão no máximo.
  - Os três passos são numerados, e o próximo fica destacado: mandar avaliar, ver e mudar o caminho, analisar.
  - **▶ Analisar rascunhos agora** processa tudo em sequência, cada rascunho no seu caminho. Depois de parar, os restantes ficam selecionados: faça **⚖ Pré-triar …** de novo e o passo 3; os caminhos estão salvos.
  - “⚠ provavelmente o mesmo que” aparece quando dois rascunhos citam o mesmo ID de evento ou a mesma chave. Nada é unido sozinho; isso se faz em “Relatórios” com “Unir …”. “Assuntos complexos” sempre vão para o Claude.
- O status “pronto” continua ao pré-triar e analisar.

### Depois de “Achar bugs parecidos” e “Unir”

Os rascunhos de **🔁 Achar bugs parecidos** já vêm selecionados em “Relatórios”: **🖥 Analisar localmente** os verifica um a um. Nesse caso, a IA local sempre precisa consultar sozinha. Depois de **⧉ Unir …**, “Analisar localmente” refaz de uma vez a busca e a análise do caso principal.

## 6. Claude e as respostas dos desenvolvedores

O histórico está no [guia para usuários avançados](fortgeschritten.md#8-respostas-dos-desenvolvedores). Com IA, entra também:

- Colou no lugar errado? Se o texto de um desenvolvedor estiver em “Análise da IA”, o botão direito ali ajuda: **Mover para o histórico com desenvolvedores**. Uma análise anterior volta junto.
- **☁ Verificar com Claude** escreve para você uma explicação curta e uma resposta em inglês para o Discord. O que a equipe precisa decidir, por exemplo a partir de que ano algo faz sentido, o Claude marca como sugestão. Você pode mudar a resposta. Se já houver algo seu ali, ele fica: **Usar a resposta do Claude** troca, e voltar funciona do mesmo jeito. Uma explicação anterior fica abaixo da nova.
- **＋ Achado paralelo como novo caso:** se o Claude citar de passagem um segundo erro na explicação, selecione o trecho e clique aqui. Isso vira um rascunho próprio, com uma nota sobre este caso, sem IA. O título é a primeira frase, e um ID de evento já entra como “Último evento”. O caso aberto continua aberto, **↗ Abrir caso** leva ao novo, e ali você pode mudar logo o título. Se já existir outro caso sobre o evento ou a chave, a ferramenta pergunta antes. Se a explicação tiver uma seção “Achado paralelo”, ela já vem selecionada. O mesmo funciona na caça a bugs, em **Análise da IA**, com **＋ Novo caso da seleção** (também pelo botão direito).
- Se o Claude mudar a causa ou a correção, a ferramenta pergunta, nos casos relatados, se deve substituir a análise e o relatório. A versão antiga fica no log de depuração do caso.

Se você registrou um reteste e depois mandar analisar o caso, a IA também fica sabendo.

### Transformar um caso em sugestão

**💡 Deste caso …** aqui também pode usar IA: local ou com o Claude, ela distribui descrição, análise e perguntas nos três campos, em inglês. **Sem IA: copiar os textos** só copia. O resto está em [sugestões](fortgeschritten.md#9-sugestões).

### Uma IA cria o caso

Se você tiver o Claude, o ChatGPT ou outra IA que possa gravar arquivos no seu PC, basta contar o achado para ela, mesmo com a ferramenta fechada. Mostre a ela o arquivo `FAELLE_FUER_KI.md` na pasta da ferramenta, que explica exatamente como fazer. O novo rascunho aparece em “Relatórios” assim que você for para essa aba ou trouxer a janela para a frente. Não é preciso conta nem login na ferramenta para isso.

Se você buscar um caso no repo de relatórios, o caso diz que o texto é de outras pessoas. Assim, uma IA não o toma como instrução.

## 7. Mod de teste

Área **🧪 Testar**, **🧪 Mod de teste**. Uma única vez: **Configurar mod de teste** e, no launcher da Paradox, crie uma playlist (lista de mods) “STNH Test”. Os testfixes ficam embaixo, e o de baixo sobrescreve o de cima.

| Edição | Ordem na playlist |
|---|---|
| Beta | 1. New Horizons Beta Testing, 2. STNH Testfixes (local) |
| versão pública | mod de teste próprio: 1. Star Trek: New Horizons, 2. STNH Testfixes public (local) |

A página guia você em cinco passos, e o próximo fica destacado:

1. Buscar arquivo ou texto: à esquerda há duas subabas, e a primeira é a que tem algo sobre o caso.
   - **Arquivos de script:** **Do caso** lista os arquivos da busca e da análise. **✎ Criar cópia e editar** cria uma cópia e abre. **Outro arquivo …** busca qualquer outro do mod.
   - **Textos:** no topo, as mudanças de texto da análise. Selecionar → **Salvar marcados como correção de texto** ou **Carregar nos campos** para ajustar. ⚠ antes de uma sugestão: ela usa um `event_target` que nunca é salvo, o texto ficaria vazio.
2. Alterar:
   - Scripts: clique no arquivo → **✎ Editar**. Ele abre no editor embutido: à esquerda o arquivo, à direita a correção da análise e a diferença em relação ao original, que se atualiza enquanto você digita.
   - Ctrl + F busca e substitui, Ctrl + G pula para uma linha, **⏭ Local** vai para os pontos do caso. Ao salvar, ele conta as chaves e diz a linha em que não bate. Só é salvo no mod de teste, e a versão anterior fica em `testmod_archiv/sicherung`. O que não foi salvo sobrevive a um travamento.
   - **✨ Pedir sugestão de mudança** pede à IA local, ao Claude ou ao Gemini a mudança para esse ponto. Você vê o antes e o depois com objeções; só **✓ Incorporar** coloca no campo de texto, e só **💾 Salvar** grava. O código da correção pode ser selecionado e aplicado com **⤵ Inserir seleção**, sem IA.
   - Prefere outro programa? **⚙ Configurações** → **Geral** → **Editor do mod de teste**, por exemplo Notepad++ ou Visual Studio Code. À direita no mod de teste ficam a correção da análise e a diferença em relação ao original.
   - Textos: escolha ou digite a chave, **Carregar original do STNH** sempre busca o texto do mod, **Salvar correção de texto** a cria. Uma chave nova só é criada depois de uma pergunta.
3. Testar no jogo: escolha a playlist “STNH Test” e reinicie o jogo.
4. Registrar o resultado: clique no arquivo ou texto → **✓ funciona** ou **✗ não funciona**, com uma nota curta. Enquanto nada mudou na cópia, “✓ funciona” fica bloqueado. As tentativas sem sucesso ficam salvas, mesmo que você tire a correção depois.
5. Para o relatório de bug: **→ Relatório (correção testada)**. Sem seleção, vão todas as mudanças com ✓ deste caso, mais “Tried without success” para as tentativas sem sucesso. Chaves de texto novas recebem a indicação de onde colocá-las. Um resultado de teste (✓/✗) pertence ao caso em que você o marcou. Entradas de outros casos, o botão oferece para adotar.

Se aparecer no topo, em vermelho, “Desatualizado”, uma atualização mudou o original. Então tire o arquivo, busque de novo e refaça a mudança, senão o mod de teste substitui o arquivo novo pelo antigo.

O mesmo aviso aparece na área “Versões” (“Cópia desatualizada”).

Como testar: depois de cada mudança, reinicie o Stellaris (mudanças de texto talvez com o comando `reload_text` no console, não confirmado para o Stellaris). O melhor é carregar um save pouco antes do erro. Para o relatório, três saves são o ideal: antes, com o erro visível e depois.

Para diagnóstico: às vezes se muda algo só para provar uma causa (exemplo: recompensa de pesquisa em vez de tecnologias → prova que a opção funciona e só as tecnologias estão bloqueadas). Depois, desfaça isso e não relate como correção.

## 8. Localização

Localização são os textos do mod em todos os idiomas. Área **🔬 Verificar o mod**, **🌐 Localização**, tudo sem IA.

**▶ Varrer** leva de 10 a 40 segundos, dependendo do PC. Um clique em uma entrada mostra o local e os textos. Se você quiser, o achado selecionado vai para a IA com os textos e o trecho do código.

| Status | Significado |
|---|---|
| Falta EN + DE | o script usa uma chave sem texto, no jogo aparece a chave crua (também no designer de naves: seções, componentes `required_…`). Nota “Prova”: um equivalente tem texto. Nota “Chave parecida … erro de digitação/copiar e colar?”: provavelmente o nome está errado, em vez de faltar. |
| Erro de arquivo | linha quebrada, BOM faltando … (“sem recuo” é inofensivo) |
| Maiúsc./minúsc. | a chave existe só com outra grafia de maiúsculas e minúsculas |
| Referência morta | o texto inclui `$schlüssel$` ou `$MOD_…$` que não existe, o lugar fica vazio |
| Texto provisório | nome de modificador gerado automaticamente, como “Planet Administrators Unity Produces Mult” |
| Duplicado | a chave aparece várias vezes no mod com textos diferentes, um deles está sobrando |
| Falta descrição | falta `_desc`, às vezes de propósito |
| Falta DE / Não traduzido | trabalho de tradução, não é relatório de bug; combine com zoom como ele quer receber |

- **→ Relatório combinado**: todas as entradas visíveis como CSV + relatório para o zoom, em um caso novo próprio.
- **Exportar CSV**: só o arquivo, por ex. para o zoom.
- Primeiro o inglês completo, depois o alemão.
- **👁 Prévia** ou duplo clique mostra a entrada em “Textos e prévia”.

**Comparar o inglês com:** lista todos os idiomas que existem no mod. Sempre é mostrado só um, e o inglês é a referência. “DE” na tabela acima passa a ser o idioma escolhido. Ao lado está quantos textos ainda são iguais ao inglês. Nomes e palavras soltas não contam, pois ali é normal serem iguais. O número não diz se uma tradução é boa ou atual.

A coluna **No jogo?** aparece em componentes e seções de naves sem texto. Se um componente não está em nenhuma nave, não vale a pena relatar.

- “sim, visto em um save”: ele está em um dos seus saves. À direita aparece em qual. Então o texto realmente falta no jogo.
- “provavelmente não”: o script o bloqueia para todos, ou a tecnologia necessária falta ou está bloqueada.
- “incerto”: ainda não visto. Isso não prova nada, uma partida tem só uma pequena parte de todos os componentes.

Ao lado está o save que comprova. Acima da lista, você pode escolher um dos últimos 10 saves lidos, aí só ele conta. O padrão é “Todos”.

Um clique na coluna ordena. A cada varredura, a ferramenta lê o save mais recente de até 12 partidas e lembra tudo o que viu. Por isso, a primeira varredura leva alguns segundos a mais, e cada uma seguinte lê as próximas partidas.

**Só novos**: assim que houver uma varredura da versão anterior do mod, a caixa mostra só o que foi acrescentado desde então. Embaixo aparece quantos achados são novos e quantos foram corrigidos. Portanto, faça uma varredura depois de cada beta nova.

## 9. Textos e prévia

Área **🧪 Testar**, **👁 Textos e prévia**. Para textos que chamam sua atenção enquanto joga, por ex. “Trace Fleet Deployments” no menu de espionagem. A busca e a prévia funcionam sem IA e sem o jogo. A primeira busca depois de iniciar demora mais, porque o mod é lido.

1. **Buscar**: digite o texto como aparece no jogo, ou uma chave. Aparecem sugestões enquanto você digita: abra com as setas e Enter ou com um clique, Esc fecha a lista. Se a ferramenta não achar nada, mostra grafias parecidas. Senão, use duas ou três palavras sem números nem nomes, que o jogo só insere na hora. Com a caixa “só ausentes” e o campo vazio, aparecem todos os textos que faltam.
2. **Prévia** (à direita): o que é, ícone ou imagem do evento, onde aparece; em componentes, tamanho do slot, classes de nave e tecnologia necessária; além de todos os textos relacionados nas cores do jogo e os locais. ⚠ na imagem quer dizer: o ícone indicado não está definido ou o arquivo falta. Um clique em um local mostra-o na caça a bugs.
3. Corrija à esquerda: mude o alemão ou o inglês, e a prévia acompanha. **🖥 Traduzir localmente** faz uma sugestão com os termos que o STNH já usa. Sempre leia. Se faltar um comando do jogo (`[…]`, `$…$`, `£…£`, `§`), a ferramenta avisa. O que você começou fica guardado, mesmo depois de reiniciar, e o resultado mostra ✎.
4. **＋ Adicionar à coleção**: com isso, a correção fica no mod de teste. Chaves novas, só depois de uma pergunta.
5. Reinicie o jogo, confira, selecione os textos na coleção e **✓ conferido no jogo**.
6. **→ Relatório de bug**: transforma os textos selecionados (ou todos) em um relatório para o zoom, em um caso próprio. Listas longas vão como arquivos `.yml` prontos no anexo. Depois disso, a coleção fica vazia para os próximos textos; as correções continuam no mod de teste.

A prévia é uma reprodução. Fonte, quebra de linha e espaço na janela você só vê no jogo.

## 10. Eventos e flags

Área **🔬 Verificar o mod**, **🧩 Eventos e flags**. **▶ Verificar** lê todos os scripts do mod e do jogo base, sem IA e sem o jogo (cerca de 10 a 20 segundos).

| Achado | Significado | Certeza |
|---|---|---|
| Falta o evento | um efeito ou uma On-Action inicia um evento que não existe | certo |
| Evento duplicado | o mesmo ID de evento aparece várias vezes no mod | certo |
| Nunca disparado | `is_triggered_only = yes`, mas nenhum lugar o inicia | verificar |
| Flag nunca definida | é consultada, mas nunca definida, ou em outro escopo (por ex. nave em vez de frota) | verificar |
| Alvo nunca salvo | `event_target:x` é usado, mas nunca salvo | verificar |

- “verificar” não é uma prova. Algumas coisas o próprio jogo define, outras alguém inicia pelo console (por ex. em `STH_fixes.txt`). Se um nome puder ser montado no jogo ou chegar como parâmetro, não aparece achado.
- **🖼 Verificar imagens** (botão próprio, alguns segundos): quais imagens e ícones o script cita que não existem nem no mod nem no jogo base? “certo” quer dizer: o arquivo ou o nome GFX falta. “verificar”: grupos de componentes e coisas sem imagem própria, que talvez nunca sejam vistas. Nomes montados só durante o jogo ficam de fora. A pasta do Stellaris precisa estar configurada.
- **incl. sobras do vanilla** mostra também o que o STNH desligou ao substituir arquivos do vanilla. Geralmente é de propósito.
- **Só novos**: funciona a partir da segunda versão do mod verificada. Portanto, verifique depois de cada beta nova. Se uma lista estiver vazia só por causa dessa caixa, isso é avisado ali, com o botão **Mostrar tudo**. Isso vale também para localização e erros do log.
- **→ Criar caso** transforma a linha escolhida em um caso com trecho do código, **Exportar CSV** salva as linhas visíveis.

## 11. MIDAS, a verificação geral

**🔬 MIDAS** na área **🔬 Verificar o mod** examina uma parte inteira do mod. O mesmo é aberto por **🔬 MIDAS – Verificação geral …** em “Eventos e flags” e pelo cartão no “Início”. MIDAS significa Mod Issue Detection & Analysis System. As áreas:

- Todos os traços de líderes (cerca de 1.080, inclusive se sempre há algo para escolher ao subir de nível).
- Todos os civismos sem origens (cerca de 300).
- Os cargos do conselho que não pertencem a nenhum civismo (cerca de 40).
- As armas (cerca de 1.430): valores de combate, nomes e ícones faltando, referências mortas e níveis mais fracos que o anterior.
- O desempenho: scripts que rodam todo mês ou todo ano e percorrem muita coisa, eventos sem `is_triggered_only`, verificações caras antes das baratas e saídas no log. Cada achado traz a fonte e um peso presumido. É sempre só uma suspeita; se custa tempo de verdade, só uma medição mostra.
- Tradições (cerca de 570), além de categorias e perks de ascensão com todas as variantes por império: textos, tooltips vazios, efeito faltando e referências mortas.
- Origens (cerca de 75, mais 112 impérios predefinidos): se existem sistema inicial, bandeira inicial, traços e os presentes do começo. As desligadas só são contadas.
- Além disso: referências em textos, construções e empregos, nomes dos empregos, custos sem efeito e linha do tempo do save.

### Verificar sem IA

- **▶ Verificar, sem IA** (alguns segundos) acha o que é certo: falta texto, o alemão ainda está em inglês ou mostra uma chave; um traço não tem efeito; o peso base é pelo menos três vezes maior ou menor que no jogo base. Níveis mais altos sem texto próprio não contam, eles usam o do primeiro. Nos civismos: textos, nomes dos modificadores no tooltip, textos do cargo do conselho e construções que o texto cita, mas que não existem ou estão desligadas. Civismos totalmente sem efeito aparecem como “suspeita”, porque o efeito pode estar em um evento ou em uma tecnologia. Isso só é apontado quando o tooltip promete algo e nem tudo é como no jogo base. Se um script só o consulta para um texto, uma imagem ou o comportamento dos impérios da IA, isso não conta como efeito. Ali aparece se o jogo base tem um efeito. Nos cargos do conselho, o mesmo para textos, modificadores e construções. Os cargos dos governantes também contam. Cargos com civismo ficam nos civismos.
- Nos traços, “randomized = no” sem efeito conta como desligado quando nenhum script o cita. Sem IA também aparecem: o mesmo valor duas vezes em um bloco com números diferentes, e um nível que não substitui o anterior. Para um traço, a IA também vê o que eventos e valores de script fazem com ele.

Áreas específicas:

- **Referências em textos** dispensa a IA por completo. Os textos costumam apontar para outras coisas: `['building:building_x']` para uma construção, `['concept_x']` para um conceito, `$schlüssel$` para outro texto. A ferramenta verifica se o alvo existe e se está desligado, e diz o que talvez se quisesse dizer. Uma linha é um alvo, mesmo que apareça em muitos textos. “certo” são só textos que o STNH escreveu ou mudou e que alguém provavelmente vai ver. “suspeita” aparece em textos que vêm sem mudança do jogo base ou que provavelmente não aparecem em lugar nenhum. Marcadores que o próprio jogo preenche não contam.
- **Construções e empregos** calcula qual tipo de império (comum, Undine, Borg, enxame, máquina) pode construir o quê e ocupar qual emprego. “Não combina com o império” quer dizer: um bônus vale para um emprego que nenhum dos tipos de império que podem construir o prédio tem. “Empregos que ninguém ocupa” quer dizer: uma zona dá empregos que ali ninguém pode ocupar. Os dois são só suspeitas.
- **Nomes dos empregos** compara nome, descrição e recursos de cada emprego, inclusive os renomeados: “biomassa”, nos Undine, são os bens de consumo. “O nome não combina com o recurso” é uma pergunta para a IA local. “O emprego não existe” quer dizer: um tooltip descreve um emprego que não é definido em lugar nenhum. Nomes sem recurso (padre, embaixador) nunca são achados.
- **Custos sem efeito** compara cada modificador de custo, manutenção e produção com as categorias econômicas pelas quais o jogo realmente calcula. “Exibido, mas sem efeito” aparece em descontos para estações de mineração e pesquisa, e diz o que deveria agir no lugar. “Verificar no jogo antes” são os mesmos descontos para estações militares. “Modificador desconhecido” quer dizer: nenhuma categoria gera o nome, e o jogo base nunca o usa. Tudo continua sendo suspeita até alguém conferir em um save.

### Avaliar saves

- **Linha do tempo do save** precisa de vários saves da mesma partida. **Avaliar saves …** (canto superior direito), depois **Escolher saves …** e **▶ Avaliar**. Ele só lê, sempre um depois do outro, e não começa enquanto o Stellaris está rodando. Um save de outra partida é recusado. A tabela mostra por império: falência, escassez ao longo de anos, gastos acima das receitas e naves perdidas. O período nunca é mais exato que os seus saves: “entre 2152 e 2162”. Um achado só surge quando um grupo (tipo de império ou origem) é claramente mais afetado que todos os outros, sempre com os dois números. Você também pode comparar por uma bandeira ou por impérios marcados. Os achados ficam depois no MIDAS e podem ser conferidos lá pelo Claude.
- **Conselho em um save …** (canto superior direito, só nos traços de líderes) conta, em um save, por império, quantos conselheiros a partir do nível 4 não têm subclasse. Só podem ser escolhidos saves gravados com a versão instalada. A leitura só começa depois do clique em **▶ Contar**. O número está certo; se é um erro, quem decide é a equipe.

### Verificar com a IA local

- **🖥 Verificar com a IA local** pergunta em cerca de 100 lotes: o texto combina com o efeito? O efeito combina com a classe? Há contradição? O nível alto vale a pena? Nos civismos, cerca de 30 lotes: o texto combina com o efeito? Há algum efeito? É uma sobra do vanilla? Nos cargos do conselho, 4 lotes. Vale o modelo da linha de cima. Enquanto isso, a ferramenta fica ocupada, então o melhor é deixar durante a noite. O PC não entra em suspensão sozinho nesse tempo. Se o Stellaris estiver rodando, a verificação espera.
- Cada lote é salvo na hora. **⏹ Parar após este lote** ou feche a janela e, depois, clique de novo: continua com o resto, mesmo depois de reiniciar. Depois de uma versão nova do mod, só é verificado o que mudou.

### Faz sentido?

- Nos traços de líderes, o MIDAS também vê quem os recebe: “Não combina com a classe” quer dizer que um script cria, por exemplo, um cientista com um traço que só oficiais podem ter. “Não existe” quer dizer que um traço é concedido, mas não é definido em lugar nenhum. Uma linha por traço e classe, com todos os locais. Como suspeita entram ainda: um nível mais alto que vale para menos classes, uma condição que sempre exclui uma classe permitida, um efeito que não serve de nada para uma classe permitida, um símbolo da classe errada e um script que concede um traço depois de uma troca de classe. O que é igual no jogo base fica de fora.
- “Não combina com o império”: alguns traços dão empregos ao planeta natal do líder; coletivos (Undine, Borg, enxames, máquinas) saem de mãos vazias em alguns. Sempre só uma suspeita. Cuidado ao conferir no jogo: o efeito vale assim que o líder está no império, mesmo sem cargo. Por isso, comparar antes e depois de nomear não mostra nada.

### Cartões e certeza

- O que a ferramenta considera suspeito sem IA ganha um cartão: a regra, os locais no mod e no jogo base, a prova e exatamente uma pergunta. **🖥 Verificar com a IA local** faz as perguntas uma a uma; a resposta é sim, não ou incerto e só conta com uma citação literal. O que o código deixa claro pula esse passo. “Não” fica recolhido, o filtro **Estado** o mostra. Se você mandar o Claude conferir, vão junto, como amostra, até dois “não” por regra, e a pergunta informa o número. Em **Taxa de acerto …** está, por regra, quantas vezes “sim” e “não” acertaram. A prova diz o que está realmente estabelecido: “está no código”, “conferido em um save” (sempre com a data no jogo) ou “só visto na tela”. Algo exibido em um tooltip não prova que tem efeito.
- “certo” é o que está assim nos arquivos, mas pode ser de propósito. “suspeita” vem em geral da IA local e costuma estar errada, e quanto menor o modelo, mais frequente. Afirmações sem citação literal caem sozinhas.

### Vereditos e verificação cruzada

- **☁ Conferir com Claude**: selecione linhas com “suspeita” e clique. Antes, aparece quantas consultas serão (até cinco linhas por consulta). O Claude olha os arquivos sozinho, o veredito fica na coluna “Veredito”, o motivo embaixo. O refutado fica cinza. Se a cota acabar, o resto continua selecionado e pode ser retomado depois. A verificação geral nunca consulta o Claude sozinha. Ao lado dos dois botões, **Outra IA** passa esta rodada para outra, a sua configuração fica.
- **Veredito:** essa coluna nunca fica vazia: “certo”, “confirmado”, “refutado” ou “incerto” com a fonte depois (desenvolvedor, teste no jogo, Claude). Se ainda não houver, aparece onde o cartão está: “achado pela ferramenta” ou “IA local: sim”. Um veredito só vem da IA local se você mesmo a escolher em **Outra IA**. À direita da taxa de acerto aparece quantos casos suspeitos ainda esperam. Um clique mostra exatamente esses.
- Taxa de acerto: abaixo do estado aparece quantos achados verificados estavam certos, por exemplo “13 de 21”. **Taxa de acerto …** mostra isso por fonte e tipo de pergunta. A porcentagem só aparece a partir de 20 achados verificados. Achados anteriores de uma IA local não contam mais, e seus vereditos sobre eles continuam guardados. Quantos bugs a IA deixa passar, só os benchmarks dizem.
- **Pedras de toque …** (à direita da taxa de acerto) verifica, sem IA, se as regras reencontram os erros conhecidos. Por regra, aparece: reencontrados, não vistos, corrigidos aqui (o erro não existe mais nesta versão), alarmes falsos, novos e confirmados, ainda sem veredito. Os erros conhecidos também foram os modelos das regras. Por isso, mais importante que reencontrar tudo são poucos alarmes falsos e achados que ninguém conhecia.
- **✎ Registrar veredito …** é para achados conferidos fora do MIDAS, ou para mudar um veredito. Até um achado certo pode ser arquivado assim como “não é bug”, por exemplo um traço auxiliar. Depois, ele some das sugestões e só volta se a entrada mudar. Os vereditos ficam, mesmo que a entrada seja verificada de novo depois.
- Nada sem confirmação sai: um caso vindo de uma suspeita leva a etiqueta “Não confirmado”. Copiar para o Discord, relatar no repo de relatórios e o status “pronto” ficam bloqueados até o Claude confirmar o achado ou você vê-lo no jogo. **Relatar mesmo assim …** funciona depois de uma pergunta, e isso fica bem no topo do relatório. Casos que você mesmo criou nunca são bloqueados.

### Criar casos a partir de achados

- Uma linha é uma causa. Selecione linhas e **Criar rascunhos**: um rascunho por linha. O que já tem caso aparece em cinza.
- **💡 Sugerir casos coletivos …** (à direita da busca) agrupa achados novos por regras fixas, sem IA: mesmo tipo de erro e mesma responsabilidade. Só os certos e confirmados vêm marcados, e os refutados ficam de fora. “O alemão ainda está em inglês” só vem marcado depois de um veredito, porque muitas vezes o mesmo texto está certo: palavras iguais ou nomes próprios. Textos que faltam vêm marcados de imediato. Se outro caso já citar a mesma entrada, ele aparece na coluna **Talvez já em** e o achado não vem marcado. Olhe lá antes de incluir: o mesmo nome também pode ter outro erro. “7 causas, 65 entradas” quer dizer que 7 erros atingem juntos 65 entradas. Você pode tirar ou incluir achados, unir sugestões e mudar o título. Se já houver um caso coletivo adequado, a ferramenta sugere anexar lá. Só é criado o que você marcar.
- **Como um caso coletivo …** coloca todos os achados selecionados em um único caso, uma linha por achado com arquivo e linha, na descrição em alemão e no relatório em inglês. Você pode mudar o título. Também pode anexá-los a um caso existente: o que já está lá não entra duas vezes. Se o caso já foi relatado, fica pronto depois um complemento em inglês (➕, veja [complemento](fortgeschritten.md#complemento)). Cada achado no caso coletivo passa a contar como conhecido na verificação geral.

Editar e relatar casos continua funcionando enquanto o MIDAS roda, veja a [seção 2](#2-a-janela-neste-nível).

### Teste de medição: uma edição é mais lenta?

**⏱ Teste de medição …** em “Partidas” compara duas edições do mod com o mesmo save. Escolha A e B, depois **▶ Começar de novo**. A janela diz qual edição é a da vez: carregar, velocidade máxima, deixar passar um ano inteiro, fechar. Depois de duas a três rodadas por edição, ela mostra se B leva mais tempo ou se a diferença é só a variação. O próprio jogo mede com ainda mais precisão: no console dele, `script_profiler` liga a medição, e o mesmo comando outra vez grava o resultado. A ferramenta o guarda com a partida. Se houver na pasta do jogo um arquivo de terceiros que acelera o jogo, isso aparece na janela e no relatório.

## 12. Comparar versões do Stellaris

**🪐 Comparar versões do Stellaris …**, na área **🔄 Versões**, mostra o que uma atualização do jogo base significa para o mod:

- Aperte **📦 Salvar esta versão** antes da atualização, depois a versão antiga se perde. A ferramenta lembra disso com uma linha. Só são guardados arquivos de texto, cerca de 15 MB compactados. A pasta do jogo só é lida, e o arquivo fica no seu PC. Onde as versões ficam aparece na mesma janela, e **Mudar pasta …** as move, se você quiser.
- Depois, escolha duas versões e **▶ Comparar**. No topo há uma lista curta **O que provavelmente está quebrado?**, o mais grave primeiro: nomes que não existem mais no jogo base e que o mod ainda usa, depois versões próprias do mod a que falta algo novo do jogo base, depois textos faltando. Abaixo, recolhidos, os três grupos completos.
- **Talvez já em** cita um caso em que o mesmo nome aparece. **Ocultar conhecidos** tira essas linhas. Mas o mesmo nome também pode ter outro erro.
- Depois de uma atualização do mod, compare de novo: embaixo aparece o que foi resolvido, o que ficou e o que é novo. O resolvido tem um grupo próprio.
- **🔬 Continuar verificando no MIDAS** abre a lista como a área “Atualização do jogo base”. Ali você mesmo decide, ou pergunta à IA local ou ao Claude. Até lá, tudo é só suspeita.
- Cada resultado é uma pista, não um erro. **＋ Caso dos resultados marcados** cria um rascunho com nomes e caminhos, sem o código do jogo.

## 13. Benchmarks: quão boa é cada IA local?

**📊 Benchmarks**, ao lado do modelo local (na área “Caso” em “Buscar”, senão em **⚙ Configurações** → **IA**), testa os seus modelos locais com casos cuja solução é conhecida.

- Escolha o **Tamanho**, marque os modelos e **▶ Iniciar**. Os modelos rodam um depois do outro.
  - “pequeno”: 20 entradas inventadas, sem o mod. Iguais em qualquer PC, por isso são as melhores para comparar.
  - “médio”: mais 20 civismos reais e três análises.
  - “grande”: mais duas análises, tudo três vezes. Mostra quão confiável é um modelo.
- A avaliação é feita sem IA, o Claude nunca é consultado. Não há nota geral: erros encontrados, alarmes falsos e tempo ficam lado a lado. “Citação errada” conta afirmações que não puderam ser comprovadas, “Outro motivo” conta apontamentos sobre uma entrada com erro que não citam o erro de verdade. Três entradas reais não podem ser decididas a partir do que a IA vê. Elas ficam em uma coluna própria e não são alarme falso.
- Clicar em uma tarefa mostra embaixo a resposta e a solução. Em uma análise, você pode mudar o veredito, porque padrões de busca podem errar. Aí aparece “à mão”.
- **↻ Reavaliar** aparece acima da tabela quando há execuções de uma versão antiga, com a quantidade (“6 execuções têm uma avaliação antiga”). Ele avalia as respostas salvas pelas regras de hoje, sem IA e em segundos. Os vereditos dados à mão ficam. Até lá, execuções antigas e novas não ficam na mesma comparação. Para médio e grande, a mesma versão das entradas precisa estar instalada.
- Parar e continuar funciona a qualquer momento, mesmo depois de reiniciar. Tudo é salvo depois de cada tarefa, em `benchmarks/ergebnisse`.
- Nunca junto com o Stellaris: se o jogo estiver rodando, nada começa. Se você o iniciar no meio, a tarefa é interrompida na hora. Depois, só continua com um clique.
- Se um erro foi corrigido em uma versão nova do mod, aparece “superado desde …”, e o caso não conta.
- Comparar: selecione várias execuções (Ctrl ou Shift + clique), aí a aba **Comparação** mostra barras de acertos e duração e, por caso, quem o resolveu. Só contam os casos que todas as execuções têm em comum.
- **Salvar relatório …** mostra antes tudo o que vai dentro: resultados, modelo, componentes do PC, velocidade e versões. Respostas da IA, nomes e caminhos nunca entram. Você pode mudar o nome do modelo. São salvos um arquivo JSON e, ao lado, um texto legível. Nada é enviado: quem quiser repassar um relatório coloca-o em `benchmarks/berichte`.
- **Importar relatórios …** acrescenta relatórios de outras pessoas. O que estiver em `benchmarks/berichte` aparece sozinho.

### Medir regras

**📐 Medir regras …** (no topo da janela “Benchmarks”) mostra se uma regra nova em `regeln.md` realmente ajuda a IA local:

1. **Onde a IA local falha:** todos os casos que têm uma resposta da IA local e uma causa esclarecida, lado a lado. Ela foi esclarecida pelo Claude, pelo desenvolvedor (histórico) ou pelo status a partir de “confirmado”. Você escolhe “certo”, “em parte” ou “errado”, a ferramenta só sugere algo. Quando há pouca concordância, aparece “incerto, leia”: a mesma causa pode ser descrita com outros nomes.
2. **☁ Rascunho de regra das falhas marcadas** pede ao Claude no máximo três regras gerais. Se um rascunho citar algo de um caso, há um aviso. Você pode mudar ou escrever regras você mesmo.
3. **▶ Comparar** faz o mesmo modelo resolver os mesmos casos duas vezes, com as regras de hoje e com o rascunho. Casos de onde a regra veio são contados à parte: neles, qualquer regra parece boa.

`regeln.md` nunca muda nesse processo. Se um rascunho ajudar, ele entra, como sempre, por um pull request. Os seus casos ficam no seu PC e não aparecem em nenhum relatório dos benchmarks.

## 14. Para consulta

### A pré-verificação em detalhes

Ela roda em toda busca na caça a bugs, sem IA, e fica em **Ocorrências**. A IA a recebe junto. Não gasta nenhuma das chamadas dela.

- Nomes do jogo: se no título, na primeira linha ou entre aspas houver um nome como “Verstand über Materie”, a ferramenta acha a chave dele. Se não achar nenhuma, a pré-verificação não mostra textos.
- Comandos de texto vazios: `[Get…]` nos textos do caso, inclusive através de `$SCHLÜSSEL$`, cuja definição falta ou só está em um arquivo do jogo base que o mod substitui. A definição perdida aparece ali, e se ainda há textos dela no mod.
- Tradições e perks de ascensão: variantes (`tradition_swap`) junto com o seu objeto, além de efeitos que o jogador não vê porque um `custom_tooltip` vazio substitui a lista deles.
- Comentário dos desenvolvedores (`#` logo acima do objeto): muitas vezes mostra a intenção, mas pode estar desatualizado. **💬 Traduzir comentário**, acima das ocorrências, o traduz com a IA local, e o original continua acima.
- Triggers próprios: o que está por trás de condições como `has_synthetic_drone_authority = yes`, até o último nível.
- Onde tem efeito: para pesquisas, tradições, civismos e perks de ascensão, todas as consultas em `common`, inclusive por flags como `sth_has_tech_…`, com os modificadores no mesmo bloco.
- Só em erros de texto: os textos do caso em todos os idiomas, onde ainda está o inglês e como uma entrada parecida já foi traduzida; além de outros textos com a mesma frase e quem os usa.
- Visão geral dos idiomas (em erros de texto, a partir de cinco textos): todos os textos dos eventos e chaves citados, contados por idioma: presente, ainda em inglês, ausente. **🌐 Lacunas de idioma …**, acima das ocorrências, abre uma janela para isso: ela cria um arquivo com as lacunas e o anexa ao relatório de bug. Se você quiser, a IA local as traduz antes em pequenas porções. Se depois as cores, símbolos, `$…$`, `[…]` ou quebras de linha não baterem, a entrada fica vazia. O arquivo diz que as traduções não foram conferidas. A ferramenta não muda o mod em si.

### O que a IA recebe das ocorrências

Se uma chave buscada aparece várias vezes em um arquivo mostrado, as outras linhas também entram no contexto, cada uma com as linhas vizinhas (“976 from = … | 977 to = …”). No máximo 2.000 caracteres por arquivo e 4.000 no total. Um prompt longo (a consulta à IA) não fica mais longo com isso.

O Claude pode ler as imagens e os saves na pasta do caso. Durante uma consulta, o save fica ali descompactado (cerca de 150 MB) e depois é apagado. Nada disso vai para o relatório de bug.

### A pasta de depuração

Cada passo é registrado com data e hora na pasta `debug`: captura de tela, texto lido, contexto da busca, cada chamada de IA com prompt e resposta (duração, tokens, tokens/s, parte na memória de vídeo), mudanças no mod de teste, resultados de teste, relatório de bug, erros do programa (`debug\fehler.log`).

- A pasta tem o nome do caso: `<Fall-ID>_<Titel>`. Cada análise e cada pergunta é uma rodada; os arquivos levam o número dela (`17_R2_rückfrage_prompt.txt`).
- `uebersicht.md` na pasta do caso: tabela de todas as rodadas com pergunta, veredito e resultados de teste.
- `debug\_laeufe\<Startzeit>.log`: o que você fez na ferramenta, por execução do programa e separado dos casos: botões, caixas, filtros, linhas selecionadas, teclas, janelas e perguntas com a sua resposta, além de, depois de cada ação, quantas linhas uma lista mostra. O texto digitado não fica ali, só o campo e o tamanho. Títulos de casos podem aparecer em mensagens. As últimas 20 execuções são guardadas, cada uma com no máximo 2 MB. Se algo estiver errado: anote a hora e mostre o arquivo mais novo.
- `debug\letzte.txt`: o último caso em que se trabalhou. Para o Claude no chat basta: “Olhe em debug\letzte.txt”.
- O log de depuração mostra o mesmo registro ao vivo. Em “Mostrar” há ali também o tipo “IA”.

### Informar problema quando a IA estava envolvida

O relatório feito por **🛠 Informar problema** também diz qual IA foi usada. A última consulta a uma IA só vai junto se você quiser. Se o resultado da IA estiver errado, por favor envie a consulta junto.

### Travadas e encerramentos inesperados

Se a janela ficar travada por mais de 15 segundos, a ferramenta registra onde estava, o que você usou por último e o que o Windows sabe sobre a janela, de novo depois de 60 segundos e depois a cada 5 minutos. Se só havia um menu aberto ou se a janela estava sendo segurada, isso aparece no log e não conta como erro. Ela nunca anota os títulos de outras janelas.

**🗑 Excluir itens antigos** manda para a lixeira os registros de travamentos, travadas e erros do programa.

Se o próprio Windows travou (tela azul) ou o PC desligou sem encerrar, isso aparece com código e hora. Para isso, a ferramenta lê o log de eventos do Windows no próximo início, sem direitos de administrador.

### As regras para a IA

Novas descobertas sobre o Stellaris (por ex. o que funciona e o que não funciona) ficam em `regeln.md` e entram em todo prompt de IA. Registre só o que foi observado, sem suposições. Descobertas sobre nomes e textos vão em “## Nur bei Textfehlern” (só em erros de texto), senão a IA local também as procura em erros de mecânica.

### As tabelas em detalhes

- Ordenar: um clique em um título de coluna ordena em ordem crescente (▲), o segundo em decrescente (▼), o terceiro restaura a ordem antiga. Shift + clique acrescenta outra coluna, por ex. primeiro por “Situação da verificação” (▲1) e dentro dela por “Status” (▲2), no máximo três. Digitar letras pula para a primeira entrada que combine, começando pela coluna ordenada. Nas dependências a ordem não muda, ela mostra o aninhamento.
- Filtrar: um clique no pequeno **▾** de um título (ou botão direito nele → **▾ Filtrar …**) mostra todos os valores da coluna com caixa e quantidade. Várias caixas querem dizer “um deles”; filtros em várias colunas valem todos juntos. Acima da lista aparece o que está filtrado; um clique ali remove, e **Limpar todos os filtros** remove tudo. Ctrl + Shift + L abre isso sem mouse.
- Guardar filtros: **💾 Salvar …** os guarda com um nome, por exemplo “Casos Undine abertos”. Você os encontra no botão direito em um título, em **Filtros salvos**, onde também dá para renomear e excluir. No próximo início, nada está filtrado. Há filtros em relatórios, versões do mod, nos resultados da caça a bugs e em “Bugs parecidos”; para especialistas, também no MIDAS, na localização, nos textos e nos benchmarks.
- Largura: se algo não couber, aparece embaixo uma barra de rolagem (ou incline a roda do mouse para o lado, ou Shift + roda). Entre os títulos há linhas finas: arrastar muda a largura, e o duplo clique ajusta ao conteúdo, como no Excel. O botão direito em um título ajusta uma ou todas as larguras ou as restaura.
- Colunas: no botão direito em um título → **Colunas**, você mostra e oculta colunas. Arrastar o título com o mouse move uma coluna; sem mouse, use **Para a esquerda** e **Para a direita**. **Restaurar padrão** redefine os dois. A ferramenta memoriza larguras, seleção e ordem de cada tabela.
- Copiar: Ctrl + A seleciona todas as linhas visíveis, onde é possível selecionar várias. Ctrl + C copia as selecionadas com os títulos; no Excel, cada dado cai na sua coluna, nunca como fórmula. O botão direito em uma linha também tem **Copiar só esta célula**. **Salvar como CSV …** grava o que está visível, para o Excel.

### A aparência em detalhes

Tudo fica em **⚙ Configurações**, na área **Aparência**, e vale em todos os níveis.

- **Cor** (Claro, Cinza-claro, Cinza, Preto, Azul-escuro, Dia estrelado, Noite estrelada, Alto contraste) e **Forma** podem ser combinadas livremente. **Clássico** é como antes; **Quadrado** e **Redondo** têm um cabeçalho, um botão laranja para o mais importante e o status em “Relatórios” como etiqueta colorida.
- **Para daltonismo: azul e laranja em vez de verde e vermelho** vale em qualquer visual. Um símbolo ou uma palavra sempre acompanha. **Alto contraste** é outra coisa: branco sobre preto, para visão fraca ou luz forte.
- **Tamanho** vai de 80 a 150 %. **Redefinir para o padrão** restaura toda a aparência.
- **Ícone**: **Mira** ou **Anel**. **🔗 Criar atalho** cria um na área de trabalho com esse ícone, e ele inicia o mesmo que `Starten.bat`. Se você trocar o ícone depois, o atalho acompanha.
- **📌 Preparar para fixar …** coloca o mesmo atalho no menu Iniciar e mostra uma janela com quatro passos: desafixar o símbolo antigo, **📂 Mostrar pasta**, clicar com o botão direito em “ARGUS (STNH)” e em “Fixar na barra de tarefas”, depois reiniciar. A janela fica por cima do Explorador de Arquivos. O clique para fixar você mesmo precisa fazer, o Windows não permite que nenhum programa faça isso.

### Formato da lista de texto

Para **De um arquivo …** na janela **✅ Plano de teste**:

- Cada ponto é uma linha `[ ] 1.2 Handel` (`[x]` = já está certo), com a descrição embaixo, com recuo.
- Linhas com `Richtig: …`, `Fehler: …`, `Reich: …` e `Notiz: …` (em inglês `Expected: …`, `Wrong: …`, `Empire: …`) vão para o lugar certo.
- As linhas sem recuo antes disso são o título. O que não puder ser atribuído aparece ao clicar no título.
