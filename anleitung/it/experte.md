# A.R.G.U.S. per esperti

> Questa guida aggiunge solo ciò che c’è in più al livello Esperto. La finestra, Caccia ai bug, la segnalazione bug, le segnalazioni, il repo delle segnalazioni, il piano di test e le impostazioni sono spiegati nella [guida per avanzati](fortgeschritten.md) e valgono anche qui.

Per la ricerca dei bug nel codice della mod, se vuoi con l’IA.

Principio di base: ciò che sta nella segnalazione è stato provato nel gioco oppure è documentato nei file. L’IA aiuta a cercare e a spiegare, non decide nulla. Le correzioni si provano in una piccola mod a parte, la mod stessa resta invariata.

A questo livello puoi scrivere nella tua lingua, alla fine la segnalazione viene tradotta. In grassetto ci sono pulsanti, aree, campi e caselle da spuntare.

- [1. Configurare Esperto](#1-configurare-esperto)
- [2. La finestra a questo livello](#2-la-finestra-a-questo-livello)
- [3. Analisi con IA](#3-analisi-con-ia)
- [4. Segnalazione bug con IA e traduzione](#4-segnalazione-bug-con-ia-e-traduzione)
- [5. Molte bozze con IA](#5-molte-bozze-con-ia)
- [6. Claude e le risposte degli sviluppatori](#6-claude-e-le-risposte-degli-sviluppatori)
- [7. Mod di test](#7-mod-di-test)
- [8. Localizzazione](#8-localizzazione)
- [9. Testi e anteprima](#9-testi-e-anteprima)
- [10. Eventi e flag](#10-eventi-e-flag)
- [11. MIDAS, il controllo completo](#11-midas-il-controllo-completo)
- [12. Confrontare versioni di Stellaris](#12-confrontare-versioni-di-stellaris)
- [13. Benchmark: quanto è buona ogni IA locale?](#13-benchmark-quanto-è-buona-ogni-ia-locale)
- [14. Da consultare](#14-da-consultare)

## 1. Configurare Esperto

La prima volta che passi a «Esperto», la finestra «Configurare Esperto» si apre da sola. Più tardi la trovi in **⚙ Impostazioni** → **IA** → **🧭 Configurare Esperto …**. In basso nella finestra principale c’è ogni IA che usi, con il suo stato. Un clic sul nome apre subito il passo giusto. I passi sono sei: Ollama, modello locale, modello per le immagini, Claude Code, ChatGPT e Gemini.

- Ogni passo mostra «✓ c’è già», «– manca» o «saltato». **Saltare** si può sempre, **Controllare di nuovo** guarda cosa c’è ora. «Esperto» funziona anche del tutto senza IA.
- I programmi li installi tu dalla pagina ufficiale, il pulsante la apre. Lo strumento non installa nulla e non fa accessi a tuo nome. I modelli li scarica solo su clic.
- **Chiudere** a metà non è un problema, la volta dopo si riparte da lì.
- Se manca qualcosa per un pulsante, è grigio. Un clic dice cosa manca, e **🧭 Configurare passo per passo** apre proprio quel passo. Gli altri pulsanti funzionano. Se l’IA arriva più tardi, il pulsante diventa usabile senza riavvio, al più tardi dopo **↻** o **Controllare di nuovo**.
- Il pulsante per Gemini compare solo quando è inserita una chiave.

Le informazioni su Ollama e Claude Code sono state verificate sulle pagine ufficiali il 28.12.2026.

### Passo 1: Ollama

[Ollama](https://docs.ollama.com/windows) è un programma gratuito. Fa funzionare un’IA sul tuo PC, senza account. I tuoi testi restano sul tuo PC.

Ti servono:

- Windows 10 22H2 o più recente, Home o Pro. Non servono diritti di amministratore.
- Almeno 4 GB di spazio per il programma. I modelli si aggiungono.
- Per una velocità accettabile, una scheda grafica con molta memoria. Con NVIDIA il driver 551.61 o più recente.

Si fa così:

1. Clicca su **↗ Aprire pagina di Ollama** ([ollama.com/download/windows](https://ollama.com/download/windows)).
2. Scarica lì il file e aprilo.
3. Poi Ollama gira in background. Torna allo strumento e clicca su **Controllare di nuovo**.
4. Se c’è scritto «✓ c’è già», prosegui con **Avanti ▶**.

### Passo 2: Modello locale

Il modello è l’IA vera e propria. Più è grande, migliori sono le risposte, ma deve stare nella memoria della tua scheda grafica. Altrimenti diventa molto lento. Lo strumento legge quanta memoria ha la tua scheda e ne preseleziona uno adatto:

| Modello | Download | Memoria grafica | |
|---|---|---|---|
| `qwen3.8:27b` | 17,7 GB | da 24 GB | quello consigliato, misurato con casi veri |
| `qwen3:14b` | 9,3 GB | da 16 GB (stima) | non misurato con questo strumento |
| `qwen3:8b` | 5,2 GB | da 10 GB (stima) | non misurato, aiuta poco nei casi difficili |

1. Se sul tuo PC c’è già un modello, sceglilo in alto e clicca su **Usare questo**. Il modello che hai scelto resta impostato.
2. Altrimenti clicca su uno. Sotto c’è scritto se lo spazio libero basta. Dopo il download devono restare liberi 3 GB.
3. Clicca su **⬇ Scaricare**. La barra mostra l’avanzamento, **Annullare** ferma. La volta dopo si riparte da lì. Se chiudi la finestra, finisce anche il download.

I modelli si trovano nella tua cartella utente, in `.ollama`. Se lì c’è poco spazio, spostali con la variabile d’ambiente `OLLAMA_MODELS`, un’impostazione di Windows che indica la nuova cartella. Come si fa è spiegato nella pagina di Ollama.

Sul modello consigliato: nel caso di prova di Spock ha controllato 11 volte e ha trovato la causa da solo. `qwen3-coder:30b` non ha controllato e ha tirato a indovinare. Quanto è buono il tuo modello lo misurano i [benchmark](#13-benchmark-quanto-è-buona-ogni-ia-locale).

### Passo 3: Modello per le immagini

Non è necessario. `qwen3-vl:8b-instruct` (6,2 GB, da 8 GB di memoria grafica) legge il testo delle tue immagini e lo scrive nella descrizione. Si scarica come il modello precedente. Senza, ricopi tu le cose importanti.

### Passo 4: Claude Code

[Claude Code](https://code.claude.com/docs/en/setup) è un programma di Anthropic. Claude è il migliore a trovare cause difficili e controlla ciò che dice l’IA locale.

Ti servono:

- Windows 10 1809 o più recente e 4 GB di RAM. Non servono diritti di amministratore.
- Un account Pro, Max, Ultra, Team, Enterprise o Console. Quello gratuito non basta. Ogni richiesta consuma quota, lo strumento chiede prima.

Si fa così:

1. Clicca su **↗ Aprire guida di Anthropic**. Lì ci sono diversi modi.
2. Un modo è WinGet, il programma di installazione di Windows. Il pacchetto si chiama `Anthropic.ClaudeCode`, il comando esatto è nella pagina. Installato così, Claude Code poi non si aggiorna da solo.
3. Dopo apri una nuova finestra del prompt dei comandi e digita `claude --version`. Se compare un numero di versione, il programma c’è.
4. Digita una volta `claude` e fai l’accesso nel browser.
5. Torna allo strumento e clicca su **Controllare di nuovo**. Se lì Claude Code manca ancora, chiudi lo strumento una volta e riavvialo. Controlla solo se il programma c’è, non se hai fatto l’accesso.

### Passo 5: ChatGPT

Non è necessario. Lo strumento interroga ChatGPT tramite [Codex](https://learn.chatgpt.com/docs/codex/cli), il programma di OpenAI. Ti serve un account ChatGPT a pagamento, quello gratuito non basta, e Windows 11 versione 24H2 o successiva. Ogni richiesta conta nella tua quota, lo strumento chiede prima.

1. Clicca su **↗ Aprire la guida di OpenAI** e installa Codex.
2. Scrivi `codex login` nel prompt dei comandi e accedi nel browser. Lo strumento non tocca il tuo accesso.
3. Clicca su **Controllare di nuovo**. Lo strumento prova anche, senza alcuna richiesta, se Windows può isolare Codex in sicurezza. Altrimenti non usa ChatGPT.

### Passo 6: Gemini

Non è necessario. Gemini è l’IA di Google e richiede una tua chiave, una specie di password per programmi. Parti della mod e la tua descrizione vanno a Google. A seconda dell’account, Google può riutilizzarle.

1. Clicca su **⚙ Aprire Impostazioni, «IA»**.
2. Leggi **↗ Condizioni** e **↗ Prezzi**. Per i programmi offerti a utenti nell’UE, in Svizzera e nel Regno Unito, Google consente solo la versione a pagamento. Se lavori con una beta non pubblica, leggilo prima.
3. **↗ Ottenere chiave** apre [aistudio.google.com/apikey](https://aistudio.google.com/apikey). Crea lì una chiave e copiala.
4. Incollala in **Chiave:** e clicca su **Salvare**. Sta solo nell’archivio credenziali di Windows. **Eliminare chiave** la toglie da lì, presso Google resta valida finché non la elimini lì.
5. Scegli il modello. **Provare connessione** fa una richiesta minuscola.

### Tutto pronto?

In basso a destra nella finestra principale ci sono due targhette: «Ollama pronto» (IA locale, verde) e «Claude Code» (giallo). Colorato significa disponibile. **↻** accanto al modello ricontrolla. In **⚙ Impostazioni** → **IA** una tabella mostra quale IA funziona per quale via, quanto costa e in che stato è.

### Quale IA per cosa?

- Bug di testo e tooltip: locale, revisore «automatico». Meccaniche, crash, prestazioni (velocità del gioco): subito Claude.
- L’IA locale trova la causa quando le prove sono nel contesto, cioè nel testo che riceve. Le sue proposte di correzione e la sua controverifica non sono affidabili, la controverifica tende a dire sì. Perciò scegli come revisore «automatico» o «Claude» e prova sempre le proposte.
- Scegli con che cosa lavori in **⚙ Impostazioni** → **IA**, alla voce **Quale IA usi?**. Quelle deselezionate spariscono da tutto lo strumento. **IA principale** è l’IA sui pulsanti, i revisori vengono a turno. Funziona anche del tutto senza IA locale, allora Ollama non viene né cercato né avviato.
- Senza IA locale funziona tutto anche solo con Claude: se il revisore è «locale» e non c’è un modello, la controverifica salta, e questo è scritto sopra l’analisi. **👁 Leggere immagine**, dopo una conferma, passa l’immagine a Claude se non c’è un modello locale per le immagini. Nessuna immagine viene inviata da sola.
- Senza nessuna delle due IA restano usabili ricerca, segnalazione bug e suggerimenti.

### Quanto costa?

L’IA locale non costa nulla. Prima di ogni richiesta a Claude lo strumento chiede e dice quante saranno al massimo. «automatico» chiede solo quando l’IA locale è incerta; con «No» resta il suo risultato. «Non chiedere più» disattiva la domanda, in **⚙ Impostazioni** la puoi riattivare con **Chiedere prima di ogni richiesta a Claude**. Se la quota è esaurita, c’è scritto da quando si riprende, se Claude Code lo dice. Non viene stimato nulla.

Lo stesso vale per ChatGPT, lì l’opzione si chiama **Chiedere prima di ogni richiesta a ChatGPT**. Ogni richiesta conta nella quota del tuo account ChatGPT.

## 2. La finestra a questo livello

- Nell’area «Caso», in «Cercare», si aggiungono i pulsanti per analizzare. La piccola riga «Impostazioni» sotto si apre: modello locale (**Modello:**), **📊 Benchmark** e controverifica.
- In **🔬 Controlla la mod** ci sono in più **🌐 Localizzazione**, **🧩 Eventi e flag** e **🔬 MIDAS**, in **🧪 Prova** la **🧪 Mod di test** e **👁 Testi e anteprima**, in **🔄 Versioni** il confronto di due edizioni di Stellaris.
- Nelle impostazioni si aggiunge l’area **IA**. L’IA spiega nella lingua impostata in «Generale».
- Mentre Stellaris è in esecuzione, l’IA locale è molto lenta (il gioco occupa la memoria grafica). Per analizzare chiudi il gioco o usa Claude. La barra di stato mostra dopo ogni analisi i token/s (quanto scrive in fretta, un token è un pezzo di parola) e la quota nella memoria grafica.
- **⏹ Annullare** ferma una richiesta IA in corso e libera l’interfaccia.
- Il testo nella finestra propria (**⧉**) si aggiorna anche mentre un’IA scrive.
- Puoi cambiare caso mentre l’IA o la traduzione sono in corso: il risultato va nel caso per cui è stato avviato. Si salva anche dopo ogni analisi e traduzione.

### Continuare a lavorare mentre gira MIDAS o Claude

Aprire, modificare, creare e segnalare casi, stato, tag, cronologia con gli sviluppatori, piano di test e mod di test continuano a funzionare mentre gira [MIDAS](#11-midas-il-controllo-completo). È bloccato solo ciò che richiede IA o ricerca, e il cambio della cartella della mod. Un clic dice in basso il motivo. In alto a sinistra c’è a che punto è MIDAS, un clic porta la finestra in primo piano.

Lo stesso vale per «☁ Controllare con Claude» nella cronologia con lo sviluppatore, per la domanda a Claude e per «Analizzare con Claude». Il risultato va nel caso per cui hai chiesto, anche se nel frattempo ne è aperto un altro. In alto a sinistra c’è **☁ Claude lavora, vai al caso**, un clic porta lì. Gira sempre una sola richiesta alla volta. Se il caso nel frattempo è in archivio, la risposta sta lì. Se è stato eliminato, sta nella cartella di debug, e in basso compare un avviso.

## 3. Analisi con IA

Nell’area «Caso», passo «Cercare», si aggiunge «Analizzare (facoltativo)». Qui puoi descrivere nella tua lingua.

### Far leggere l’immagine

Dopo che l’hai allegata, il modello per le immagini legge lo screenshot, **👁 Leggere immagine** rilegge l’immagine mostrata. Se nel gioco è attivo `debugtooltip`, legge anche l’ID evento e la chiave interna (per es. `tr_might_5`). Anche i salvataggi valutati vanno all’IA.

### Compito per l’IA (facoltativo)

- **Compito per l’IA:** è una domanda mirata, per es. «Controlla se queste tecnologie possono essere date a un impero che non è Borg». In alternativa inizia una riga della descrizione con «Auftrag:».
- I bug di testo di solito non richiedono un compito: se riguarda un testo, l’IA controlla da sé se le lingue sono mescolate, se il testo manca anche in altre lingue, se compare una chiave grezza e se il testo tedesco corrisponde a quello inglese, e propone una traduzione. **ⓘ** accanto al campo mostra l’elenco completo. Sta in `regeln.md` (sezione «immer mitprüfen») e lì si può cambiare.
- Il campo cresce mentre scrivi, per i compiti lunghi c’è **⤢ Finestra grande**.
- Vengono cercati anche i nomi del compito. Quindi nomina pure entrambe le parti, per es. «Perché non in Proto Bio-Masse?».

Ciò che [Caccia ai bug](fortgeschritten.md#2-caccia-ai-bug) dice su descrizione e termini di ricerca vale anche per il compito: chiavi interne, ID dei pianeti e «Forse intendevi …?». Se dopo la ricerca manca la catena di attivazione, l’IA locale tende a indovinare. Allora aggiungi una chiave o usa Claude.

### Analizzare

Sopra il risultato c’è un riquadro colorato: che cos’è? Qual è la soluzione? Cosa fai ora? Un clic sulla riga colorata lo richiude. Non entra nella segnalazione bug.

- ✓ Verde: causa trovata e confermata.
- ◐ Giallo: trovata, alcuni punti sono aperti (sono indicati), vale anche per ogni analisi senza controverifica.
- ? Arancione: mancano prove.
- ✗ Rosso: confutata o interrotta, non segnalare così.

Se un’analisi nomina file e riga, lo strumento rilegge il punto senza IA e lo passa alla controverifica locale. Ciò che non esiste è indicato sotto «Analisi IA» e conta come non provato.

Sopra i risultati c’è cosa viene inviato all’IA. Claude vede tutte le immagini del caso, anche quelle solo nella segnalazione bug. L’IA locale non vede immagini, solo il testo letto che sta nella descrizione.

I pulsanti:

- **🖥 Analizzare in locale** è gratuito e adatto a spiegare la causa. Se la ricerca nel caso è stata fatta con una versione più vecchia, lo strumento prima la rifà da sé.
  - Più punti: se il compito contiene più domande o un elenco (altrimenti la descrizione), una finestra mostra i passi. Puoi cambiarli, deselezionarli, aggiungerne o mandare comunque tutto in una richiesta. Ogni punto viene trattato da solo con i riscontri adatti e salvato subito, alla fine arriva un riassunto. Dopo un’interruzione clicca di nuovo su «Analizzare in locale»: si riparte dal passo successivo.
  - Con più bozze una dopo l’altra, i punti trovati vengono trattati uno per uno senza chiedere. Prima dell’avvio c’è scritto quanti passi sono, la casella **Elaborare i punti uno per uno** lo disattiva. Si può fermare dopo ogni passo.
  - Se un caso lungo non sta nel contesto del modello (`ollama_num_ctx` in `einstellungen.json`), prima cadono attivatori e riscontri in fondo, per ultimi vengono accorciati i testi lunghi. Cosa manca è scritto nella barra di stato.
- **☁ Analizzare con Claude**: Claude cerca da sé nella mod e in vanilla e propone una soluzione (consuma token).
- **☁ Analizzare con Gemini** compare se in **⚙ Impostazioni** → **IA** c’è una tua chiave di Google. Gemini, come l’IA locale, guarda da sé e legge soltanto. Ogni passo conta come una richiesta, prima arriva una conferma con il numero massimo. Parti della mod vanno a Google. Si può scegliere anche come **Revisore**, ma «automatico» chiede sempre a Claude.
- **☁ Analizzare con ChatGPT** appare se usi ChatGPT e Codex è pronto ([passo 5](#passo-5-chatgpt)). ChatGPT guarda da sé nella mod e nel gioco base e legge soltanto. Conta nella tua quota, prima arriva una domanda.
- ChatGPT, Gemini e altri nel browser: **📋 Copiare prompt**, poi scegli «per il browser (ChatGPT, Gemini e altri)», incolla lì (trascina le immagini nel campo di inserimento) e riporta la risposta con **📥 Incollare risposta IA …**. Lo strumento la controlla senza IA. Se vuoi, poi controlla l’IA locale o Claude. Il clic destro in «Analisi IA» mostra l’ultima risposta di ogni IA.
- **Controverifica**: come revisore è consigliato «automatico»: controllo locale, Claude solo se il controllo locale non è netto (verdetto non BESTÄTIGT, contraddizione nella lista di controllo o un `event_target` che non viene salvato da nessuna parte).
- Controllo automatico (senza IA): se l’IA locale nomina file, eventi o comandi che non sono nei riscontri, o nessun numero di riga, deve correggersi una volta. Ciò che resta poi non provato è scritto sopra l’analisi.
- Il verdetto «KORRIGIERT» (corretta) significa: se Claude come revisore ha scartato l’analisi locale, lo strumento prende la versione di Claude. Non è stata controllata di nuovo, quindi provala nel gioco.

### Domanda a Claude

**Domanda per Claude:** è in basso a destra: per insistere, contraddire o riferire il risultato di una prova («L’ho provato, il nome resta vuoto»). Claude conosce la cronologia del caso fino a quel momento. Se cambiano causa o soluzione, lo strumento prende la nuova versione. **☁ Chiedere** la invia, ogni domanda consuma token. Per domande lunghe: **⤢ Finestra grande**. Chiudendo, il testo resta, Ctrl + Invio invia.

Claude riceve automaticamente lo stato attuale: le tue modifiche nella mod di test (differenza rispetto alla beta), i segni ✓ / ✗ con nota, i tentativi falliti e le righe di log. Claude può anche leggere il log di debug del caso. Quindi basta: «Ho cambiato qualcosa, guarda di nuovo.» Prima salva il file.

### Argomento complesso

La casella **Argomento complesso** (sopra i risultati) serve per es. per errori di calcolo:

- Spuntala prima. L’IA locale è allora bloccata, «Analizzare con Claude» funziona anche senza «Cercare nella mod».
- Claude deve seguire il calcolo attraverso gli script, confrontarlo con vanilla, fare esempi numerici e cercare prove contrarie. Limite di tempo 30 minuti invece di 10.
- Non parte nulla da solo. Il clic però consuma molti più token di un’analisi normale.
- Un secondo passaggio solo se come revisore è scelto espressamente «Claude» (consuma ancora).
- Utile nella descrizione: cosa dice il tooltip (atteso), cosa succede nel gioco (reale), con i numeri.

### L’IA locale guarda da sé

Se il modello scelto sa usare strumenti, può cercare e leggere nella mod, in Stellaris e nella cartella del caso. Ogni passo compare con 🔍 sotto «Analisi IA», ciò che ha letto sta nel log di debug (`…_nachgesehen.txt`).

- Prima guardare, poi affermare: se nomina una causa senza nemmeno un passo di ricerca, viene invitata una volta a guardare. Poi compare «Mancano prove». Fanno eccezione i bug di testo la cui prova è già nei riscontri. «Manca …» vale solo se l’ha cercato.
- Il suo «BESTÄTIGT» conta solo se per l’analisi ha cercato qualcosa. Altrimenti controlla Claude (revisore «automatico») oppure compare «nessun verdetto chiaro».
- Può solo leggere. I percorsi fuori da queste cartelle vengono rifiutati, anche tramite `..` o collegamenti.
- Limiti per risposta: 12 passi, 8 minuti, 40.000 caratteri. **⏹ Annullare** agisce subito.
- Disattivare: **⚙ Impostazioni** → **IA** → **L’IA locale può guardare da sé**. I modelli senza strumenti conoscono solo i riscontri. Questo è scritto sopra i risultati e nell’analisi.
- Senza IA, lo strumento cerca prima e controlla dopo: classe di specie, archetipo, etiche e governo dal salvataggio, una tabella completa delle fasi di una situazione, la lunghezza dei file. Se l’IA dice che qualcosa è scritto male o annidato male, ma nel gioco base è scritto allo stesso modo, vale come confutato e non come causa. Per disattivarlo: **Cercare e controllare di più per l’IA** nella stessa sezione.
- Modelli che ragionano (per es. `qwen3.8:27b`): la barra di stato mostra «sta pensando …», il ragionamento non è nella risposta. Per lasciargli spazio, nei casi lunghi ricevono meno riscontri. Quelli omessi compaiono come riga «altro riscontro».

### Far consultare Claude Code e Codex (esperimento)

Se lavori con Claude Code o Codex sullo stesso PC, possono consultare lo strumento: leggere un caso, cercare segnalazioni, trovare un evento o una chiave, confrontare due edizioni in un punto, leggere l’ultimo log, vedere i risultati di MIDAS e controllare cosa ti aspetta. Lo attivi in **⚙ Impostazioni** → **IA**, poi **📋 Mostra la voce …** mostra la riga pronta da copiare. Lo strumento non modifica mai da solo le impostazioni di Claude Code o Codex. L’IA può solo leggere, non può modificare, eliminare né inviare nulla. Stato di sviluppo, salvataggi, nomi e percorsi completi non li riceve. Quello che consulta va al suo fornitore e consuma la tua quota.

**Esercitarsi a confrontare:** in **⚙ Impostazioni** → **Manutenzione**, **🎓 Aprire l’esercitazione …** apre la finestra di confronto con segnalazioni inventate. Puoi provare di tutto: non si salva nulla, nel repo non va nulla, i tuoi casi restano come sono.

## 4. Segnalazione bug con IA e traduzione

I campi sono spiegati nella [guida per avanzati](fortgeschritten.md#3-segnalazione-bug). A questo livello li compili nella tua lingua e alla fine traduci.

1. **⇦ Prendere da Caccia ai bug** inserisce anche la possibile causa (IA e rilevamenti certi). Controllala: se la spiegazione dell’IA è sbagliata, sostituiscila con il testo provato. Dopo un’analisi IA nella sintesi c’è un suggerimento in inglese, controllalo e adattalo. Lo strumento non sovrascrive il testo che hai scritto tu.
2. **Σ Da tutto il caso …** (accanto a «Problema») prende tutti i giri invece della sola ultima risposta: riassumi in locale o con Claude, leggi e modifica nell’anteprima, spunta, conferma. In basso c’è cosa è stato tralasciato. Dove c’è già qualcosa, la casella è spenta. Ciò che c’era prima sta poi nel log di debug del caso (`bugreport_vorher.json`).
3. La correzione viene dalla mod di test, vedi la [sezione 7](#7-mod-di-test).
4. **🌐 Tradurre campi in inglese (locale)**: codice, `Schlüssel` e testi di gioco tra «…» restano invariati. Il tuo titolo resta, quello inglese va nel campo **Titolo nel forum (inglese)**. Vale nel post, i tuoi elenchi continuano a mostrare il tuo. **↶ Annullare traduzione** ripristina la versione tedesca. L’avviso «Ancora in tedesco» mostra i resti. Con **Altra IA** accanto ne usi un’altra già configurata.

Per un’[integrazione](fortgeschritten.md#integrazione), **🌐 In inglese** traduce con l’IA locale. Senza IA locale il tuo testo compare non tradotto.

## 5. Molte bozze con IA

In «Segnalazioni» la barra sopra la tabella ha due pulsanti in più: **🖥 Analizzare in locale** e **⚖ Preordinare …**, oltre a **☁ Analizzare con Claude**.

### Analizzarne più di una di seguito

- Seleziona le bozze, poi **🖥 Analizzare in locale**. L’IA locale fa anche da sé la controverifica, Claude non viene mai interpellato. Poi nella colonna **Stato della verifica** c’è:
  - «prove trovate»: causa trovata, controverifica confermata. «non chiaro»: non netto. «Mancano prove»: nessuna causa trovata. «Claude»: analizzata da Claude, senza controverifica. Un clic sull’intestazione ordina.
  - Ciò che non è provato alla fine è già selezionato. **☁ Analizzare con Claude** chiede prima e dice il numero. Parte una richiesta per ogni bozza.
  - Finché la finestra lavora, il resto è bloccato, altrimenti ciò che scrivi finirebbe nel caso sbagliato. Il tuo caso aperto torna poi invariato.
  - **Modello** e **Revisore** lì accanto valgono solo per «Analizzare in locale» e solo per questa serie. Sono preimpostati il modello della riga in alto e il revisore «locale». Con «automatico» e «Claude» prima arriva una conferma su quante richieste saranno al massimo. Claude analizza senza revisore.
  - **⏹ Fermare dopo questo caso** lascia finire quello in corso. Se ne falliscono due di seguito, si ferma da sé. Quelli finiti sono salvati, gli altri selezionati: un clic riparte da lì.
  - Quota esaurita: ciò che funziona senza Claude continua. Gli altri aspettano, e alla fine c’è quanti sono e da quando si riprende. Se Claude Code non indica un orario, è scritto. **▶ Continuare** li riprende. Con la casella «continua da solo …» succede dopo l’orario indicato, se la finestra è aperta e per due minuti nessuno usa mouse o tastiera. Ciò che è già analizzato in locale resta, Claude recupera solo il controllo. Nella colonna «Stima» c’è intanto «in attesa di Claude». Più tardi si può fare anche con **⚖ Preordinare …**.
  - Vengono saltati i casi segnalati, i suggerimenti, l’archivio, i casi senza descrizione e quelli dell’altra edizione.

### Preordinare

- **⚖ Preordinare …** (area Segnalazioni), quando ci sono molte bozze senza analisi: seleziona le bozze, clicca, poi **🖥 Stimare in locale** o **☁ Stimare con Claude**.
  - L’IA riceve solo titolo, descrizione, compito e numero di immagini. Più bozze vanno in una richiesta: in locale fino a 8, con Claude fino a 20. Claude viene interpellato solo dopo una conferma.
  - Risultato: «piccolo», «medio», «grande» o «non chiaro» (la descrizione non basta), un breve motivo e una via: «solo locale», «locale, Claude se non chiaro» o «subito Claude». È un consiglio, non una causa.
  - ☑ toglie o aggiunge una bozza. Per cambiare via: seleziona le righe (Ctrl + A: tutte), scegli in alto a destra. In basso c’è quante richieste a Claude saranno al massimo.
  - I tre passi sono numerati, il successivo è evidenziato: far stimare, guardare e cambiare la via, analizzare.
  - **▶ Analizzare le bozze ora** lavora tutto di seguito, ogni bozza per la sua via. Dopo uno stop le restanti sono selezionate: di nuovo **⚖ Preordinare …** e passo 3, le vie sono salvate.
  - «⚠ probabilmente uguale a» compare quando due bozze indicano lo stesso ID evento o la stessa chiave. Nulla viene unito da solo, si fa in «Segnalazioni» con «⧉ Unire …». Gli «argomenti complessi» vanno sempre a Claude.
- Lo stato «pronto» resta durante preordinamento e analisi.

### Dopo «Cercare bug simili» e «Unire»

Le bozze di **🔁 Cercare bug simili** in «Segnalazioni» sono già selezionate: **🖥 Analizzare in locale** le controlla in ordine. In questo caso l’IA locale deve sempre guardare da sé. Dopo **⧉ Unire …**, «Analizzare in locale» rifà ricerca e analisi del caso principale in un colpo solo.

## 6. Claude e le risposte degli sviluppatori

La cronologia è spiegata nella [guida per avanzati](fortgeschritten.md#8-risposte-degli-sviluppatori). Con l’IA si aggiunge:

- Incollato nel posto sbagliato? Se il testo di uno sviluppatore è in «Analisi IA», lì aiuta il clic destro **Spostare nella cronologia sviluppatori**. Un’analisi precedente torna.
- **☁ Controllare con Claude** ti scrive una breve spiegazione e una risposta in inglese per Discord. Ciò che deve decidere il team, per esempio da quale anno qualcosa ha senso, Claude lo segna come proposta. Puoi cambiare la risposta. Se lì c’è già qualcosa di tuo, resta: **Usare risposta di Claude** scambia, e si torna indietro allo stesso modo. Una spiegazione precedente sta sotto quella nuova.
- **＋ Rilievo secondario: nuovo caso:** se nella spiegazione Claude nomina di passaggio un secondo bug, seleziona il passaggio e clicca qui. Diventa una bozza a sé con un rimando a questo caso, senza IA. Il titolo è la prima frase, un ID evento compare subito come «Ultimo evento». Il caso aperto resta aperto, **↗ Aprire caso** porta a quello nuovo, dove puoi cambiare subito il titolo. Se per quell’evento o chiave c’è già un altro caso, lo strumento chiede prima. Se nella spiegazione c’è una sezione «Nebenbefund», è già selezionata. Lo stesso si fa in Caccia ai bug sotto **Analisi IA** con **＋ Nuovo caso da selezione** (anche con il clic destro).
- Se così Claude cambia causa o soluzione, per i casi segnalati lo strumento chiede se deve sostituire analisi e segnalazione. La vecchia versione resta nel log di debug del caso.

Se hai registrato un ritest e più tardi fai comunque analizzare il caso, anche l’IA lo viene a sapere.

### Trasformare un caso in un suggerimento

**💡 Da questo caso …** qui può lavorare anche con l’IA: in locale o con Claude distribuisce descrizione, analisi e domande nei tre campi, in inglese. **Senza IA: riprendere i testi** li copia soltanto. Il resto è spiegato nei [suggerimenti](fortgeschritten.md#9-suggerimenti).

### Un’IA crea il caso

Se hai Claude, ChatGPT o un’altra IA che può scrivere file sul tuo PC, puoi semplicemente raccontarle un riscontro, anche quando lo strumento è chiuso. Mostrale il file `FAELLE_FUER_KI.md` nella cartella dello strumento, lì c’è scritto esattamente come si fa. La nuova bozza compare in «Segnalazioni» appena passi a quella scheda o riporti la finestra in primo piano. Per questo non serve alcun account o accesso nello strumento.

Se prendi un caso dal repo delle segnalazioni, nel caso è scritto che il testo è di altri. Così un’IA non lo prende per un’istruzione.

## 7. Mod di test

Area **🧪 Prova**, **🧪 Mod di test**. Una volta sola: **Configurare mod di test** e nel launcher Paradox crea una playlist (elenco di mod) «STNH Test». Le correzioni di test stanno in basso, chi sta sotto sovrascrive chi sta sopra.

| Edizione | Ordine nella playlist |
|---|---|
| Beta | 1. New Horizons Beta Testing, 2. STNH Testfixes (lokal) |
| versione pubblica | mod di test a parte: 1. Star Trek: New Horizons, 2. STNH Testfixes public (lokal) |

La pagina guida in cinque passi, il successivo è evidenziato:

1. Prendere file o testo: a sinistra ci sono due sottoschede, davanti c’è quella per cui il caso ha qualcosa.
   - **File di script:** **Dal caso** elenca file di ricerca e analisi. **✎ Creare copia e modificare** crea una copia e la apre. **Altro file …** prende qualsiasi altro file della mod.
   - **Testi:** in alto le modifiche di testo dell’analisi. Seleziona → **Salvare i selezionati come correzione** oppure **Caricare nei campi** per ritoccare. ⚠ davanti a un suggerimento: usa un `event_target` che non viene mai salvato, il testo resterebbe vuoto.
2. Modificare:
   - Script: clicca sul file → **✎ Modificare**. Si apre nell’editor integrato: a sinistra il file, a destra la soluzione dell’analisi e la differenza dall’originale, che si aggiorna mentre scrivi.
   - Ctrl + F cerca e sostituisce, Ctrl + G salta a una riga, **⏭ Punto** ai punti del caso. Al salvataggio conta le parentesi e indica la riga dove non torna. Si salva solo nella mod di test, lo stato precedente sta in `testmod_archiv/sicherung`. Ciò che non è salvato sopravvive a un crash.
   - **✨ Far proporre modifica** chiede all’IA locale, a Claude o a Gemini la modifica per quel punto. Vedi prima e dopo con le obiezioni, solo **✓ Inserire** la mette nel campo di testo, si salva solo con **💾 Salvare**. Il codice della soluzione si può selezionare e inserire senza IA con **⤵ Inserire selezione**.
   - Preferisci un altro programma? **⚙ Impostazioni** → **Generale** → **Editor per la mod di test**, per esempio Notepad++ o Visual Studio Code. A destra nella mod di test ci sono la soluzione dell’analisi e la differenza dall’originale.
   - Testi: scegli o digita la chiave, **Caricare originale da STNH** prende sempre il testo della mod, **Salvare correzione testo** la crea. Una chiave nuova viene creata solo dopo una conferma.
3. Provare nel gioco: scegli la playlist «STNH Test» e riavvia il gioco.
4. Registrare il risultato: clicca su file o testo → **✓ funziona** o **✗ non funziona**, con una breve nota. Finché nella copia non è cambiato nulla, «✓ funziona» è bloccato. I tentativi falliti restano salvati, anche se poi togli la correzione.
5. Nella segnalazione bug: **→ Segnalazione (provata)**. Senza selezione entrano tutte le modifiche ✓ di questo caso, più «Tried without success» per i tentativi falliti. Le nuove chiavi di testo ricevono l’indicazione di dove vanno. Un risultato di prova (✓/✗) appartiene al caso in cui lo segni. Per le voci di altri casi il pulsante offre di riprenderle.

Se in alto c’è in rosso «Obsoleto», un aggiornamento ha cambiato l’originale. Allora togli il file, prendilo di nuovo e rifai la modifica, altrimenti la mod di test sostituisce il file nuovo con quello vecchio.

Lo stesso avviso c’è nell’area «Versioni» («La copia è obsoleta»).

Come provare: dopo ogni modifica riavvia Stellaris (per le modifiche di testo forse con la console `reload_text`, non confermato per Stellaris). Meglio caricare un salvataggio di poco prima del bug. Per la segnalazione l’ideale sono tre salvataggi: prima, con il bug visibile, dopo.

Per la diagnosi: a volte si cambia qualcosa solo per dimostrare una causa (esempio: un bonus di ricerca al posto delle tecnologie → dimostra che l’opzione funziona e sono bloccate solo le tecnologie). Poi annulla queste modifiche e non segnalarle come soluzione.

## 8. Localizzazione

La localizzazione sono i testi della mod in tutte le lingue. Area **🔬 Controlla la mod**, **🌐 Localizzazione**, tutto senza IA.

**▶ Scansionare** dura, a seconda del computer, circa 10-40 secondi. Un clic su una voce mostra il punto e i testi. All’IA va, se vuoi, il rilevamento selezionato con i suoi testi e il punto nel codice.

| Stato | Significato |
|---|---|
| Manca EN + DE | lo script usa una chiave senza testo, nel gioco compare la chiave grezza (anche nel progettista di navi: sezioni, componenti `required_…`). Nota «Prova»: un corrispettivo ha il testo. Nota «Chiave simile … errore di battitura/copia e incolla?»: probabilmente nome sbagliato più che mancante. |
| Errore nel file | riga rotta, BOM mancante … («non rientrato» è innocuo) |
| Maiuscole/minuscole | chiave presente solo con maiuscole/minuscole diverse |
| Riferimento a vuoto | il testo incorpora `$schlüssel$` o `$MOD_…$` che non esiste, il punto resta vuoto |
| Testo segnaposto | nome di modificatore generato automaticamente, come «Planet Administrators Unity Produces Mult» |
| Duplicato | la chiave c’è più volte nella mod con testi diversi, uno è di troppo |
| Manca la descrizione | manca `_desc`, a volte è voluto |
| DE manca / Non tradotto | lavoro di traduzione, non una segnalazione bug; chiedi a zoom come lo vuole |

- **→ Segnalaz. cumulativa**: tutte le voci visibili come CSV + segnalazione per zoom, in un nuovo caso a parte.
- **Esporta CSV**: solo il file, per es. per zoom.
- Prima l’inglese completo, poi il tedesco.
- **👁 Anteprima** o doppio clic mostra la voce in «Testi e anteprima».

**Confrontare l’inglese con:** scelta di tutte le lingue presenti nella mod. Ne viene mostrata sempre una sola, l’inglese è il riferimento. «DE» nella tabella sopra vale allora per la lingua scelta. Accanto c’è quanti testi sono ancora uguali all’inglese. Nomi e singole parole non contano, lì l’uguaglianza è normale. Il numero non dice se una traduzione è buona o aggiornata.

La colonna **Nel gioco?** c’è per componenti e sezioni di nave senza testo. Se un componente non è in nessuna nave, non vale la pena segnalarlo.

- «sì, visto in un salvataggio»: è in uno dei tuoi salvataggi. A destra c’è in quale. Quindi il testo manca davvero nel gioco.
- «probabilmente no»: lo script lo blocca per tutti, oppure la tecnologia necessaria manca o è bloccata.
- «non chiaro»: finora non visto. Non prova nulla, una partita contiene solo una piccola parte di tutti i componenti.

Accanto c’è il salvataggio che lo dimostra. Sopra l’elenco puoi scegliere uno degli ultimi 10 salvataggi letti, allora conta solo quello. Di base è «Tutti».

Un clic sulla colonna ordina. A ogni scansione lo strumento legge il salvataggio più recente di fino a 12 partite e ricorda tutto ciò che ha visto. La prima scansione dura perciò qualche secondo in più, ogni scansione successiva legge le partite seguenti.

**Solo nuovi**: appena c’è una scansione della versione mod precedente, la casella mostra solo ciò che si è aggiunto da allora. In basso c’è quanti rilevamenti sono nuovi e quanti risolti. Quindi scansiona una volta dopo ogni nuova beta.

## 9. Testi e anteprima

Area **🧪 Prova**, **👁 Testi e anteprima**. Per i testi che noti giocando, per es. «Trace Fleet Deployments» nel menu dello spionaggio. Ricerca e anteprima funzionano senza IA e senza gioco. La prima ricerca dopo l’avvio dura di più perché la mod viene letta.

1. **Cercare**: scrivi il testo com’è nel gioco, oppure una chiave. Mentre scrivi compaiono suggerimenti: aprili con le frecce e Invio o con un clic, Esc chiude l’elenco. Se lo strumento non trova nulla, mostra grafie simili. Altrimenti usa due o tre parole senza numeri e nomi, quelli li inserisce il gioco. Con la casella «solo mancanti» e il campo vuoto compaiono tutti i testi mancanti.
2. **Anteprima** (a destra): che cos’è, icona o immagine dell’evento, dove si vede, per i componenti dimensione dello slot, classi di nave e tecnologia necessaria, poi tutti i testi collegati nei colori del gioco e i punti trovati. ⚠ sull’immagine significa: l’icona indicata non è definita o il file manca. Un clic su un punto lo mostra in Caccia ai bug.
3. Correggi a sinistra: cambia il tedesco o l’inglese, l’anteprima si aggiorna. **🖥 Tradurre in locale** fa una proposta con i termini che STNH usa già. Leggila sempre. Se manca un comando di gioco (`[…]`, `$…$`, `£…£`, `§`), lo strumento avvisa. Ciò che hai iniziato resta, anche dopo un riavvio, nel risultato compare allora ✎.
4. **＋ Aggiungere alla raccolta**: così la correzione sta nella mod di test. Chiavi nuove solo dopo una conferma.
5. Riavvia il gioco, guarda, seleziona i testi nella raccolta, **✓ controllato nel gioco**.
6. **→ Segnalazione bug**: dei testi selezionati (o di tutti) fa una segnalazione per zoom, in un caso a parte. Gli elenchi lunghi vanno in allegato come file `.yml` pronti. Poi la raccolta è vuota per i prossimi testi; le correzioni restano nella mod di test.

L’anteprima è una ricostruzione. Tipo di carattere, a capo e spazio nella finestra li vedi solo nel gioco.

## 10. Eventi e flag

Area **🔬 Controlla la mod**, **🧩 Eventi e flag**. **▶ Controllare** legge tutti gli script della mod e del gioco base, senza IA e senza gioco (circa 10-20 secondi).

| Rilevamento | Significato | Certezza |
|---|---|---|
| Evento mancante | un effetto o una On-Action avvia un evento che non esiste | certo |
| Evento duplicato | lo stesso ID evento c’è più volte nella mod | certo |
| Mai avviato | `is_triggered_only = yes`, ma nessun punto lo avvia | da controllare |
| Flag mai impostato | viene interrogato ma mai impostato, o in un altro ambito (per es. nave invece di flotta) | da controllare |
| Target mai salvato | `event_target:x` viene usato ma mai salvato | da controllare |

- «da controllare» non è una prova. Alcune cose le imposta il gioco stesso, altre le avvia qualcuno con la console (per es. in `STH_fixes.txt`). Se un nome può essere composto nel gioco o arrivare come parametro, non compare nessun rilevamento.
- **🖼 Controllare immagini** (pulsante a parte, alcuni secondi): quali immagini e icone nomina lo script che non esistono né nella mod né nel gioco base? «certo» significa: manca il file o il nome GFX. «da controllare»: gruppi di componenti e cose senza immagine propria, che forse non si vedono mai. I nomi composti solo nel gioco restano fuori. La cartella di Stellaris deve essere impostata.
- **incl. residui di vanilla** mostra anche ciò che STNH ha disattivato sostituendo i file di vanilla. Di solito è voluto.
- **Solo nuovi**: funziona dalla seconda versione mod controllata. Quindi controlla una volta dopo ogni nuova beta. Se un elenco è vuoto solo per via di questa casella, c’è scritto, con il pulsante **Mostrare tutti**. Vale anche per Localizzazione ed Errori di log.
- **→ Creare caso** trasforma la riga scelta in un caso con il punto nel codice, **Esporta CSV** salva le righe visibili.

## 11. MIDAS, il controllo completo

**🔬 MIDAS** nell’area **🔬 Controlla la mod** passa in rassegna un’intera parte della mod. La stessa cosa si apre con **🔬 MIDAS – Controllo completo …** in «Eventi e flag» e con la scheda su «Inizio». MIDAS sta per Mod Issue Detection & Analysis System. Gli ambiti:

- Tutti i tratti dei comandanti (circa 1.080, anche se salendo di livello c’è sempre qualcosa da scegliere).
- Tutti gli elementi di governo senza le origini (circa 300).
- I seggi del consiglio che non appartengono a nessun elemento di governo (circa 40).
- Le armi (circa 1.430): valori di combattimento, nomi e icone mancanti, riferimenti a vuoto e livelli più deboli del precedente.
- Le prestazioni: script che girano ogni mese o ogni anno e scorrono molti elementi, eventi senza `is_triggered_only`, controlli costosi prima di quelli economici e scritture nel log. Per ogni rilevamento ci sono la fonte e un peso presunto. È sempre solo un sospetto: se costa davvero tempo lo mostra soltanto una misurazione.
- Le tradizioni (circa 570), più categorie e vantaggi di ascensione con tutte le varianti per impero: testi, tooltip vuoti, effetto mancante e riferimenti a vuoto.
- Le origini (circa 75, più 112 imperi predefiniti): se esistono sistema di partenza, bandiera iniziale, tratti e i doni all’avvio. Quelle disattivate vengono solo contate.
- Inoltre riferimenti nei testi, edifici e lavori, nomi dei lavori, costi senza effetto e cronologia nel salvataggio.

### Controllare senza IA

- **▶ Controllare, senza IA** (pochi secondi) trova ciò che è certo: il testo manca, in tedesco è ancora in inglese o mostra una chiave; un tratto non ha effetto; il peso base è almeno tre volte più grande o più piccolo che nel gioco base. I livelli superiori senza testo proprio non contano, usano quello del primo. Per gli elementi di governo: testi, nomi dei modificatori nel tooltip, testi del seggio del consiglio ed edifici che il testo nomina ma che non esistono o sono disattivati. Gli elementi di governo senza alcun effetto sono indicati come «sospetto», perché l’effetto può stare in un evento o in una tecnologia. Viene segnalato solo se il tooltip promette qualcosa e non tutto è come nel gioco base. Se uno script li interroga solo per un testo, un’immagine o il comportamento degli imperi dell’IA, non conta come effetto. È indicato se il gioco base ha un effetto. Per i seggi del consiglio lo stesso vale per testi, modificatori ed edifici. Contano anche i seggi dei sovrani. I seggi con elemento di governo stanno negli elementi di governo.
- Per i tratti, «randomized = no» senza effetto conta come disattivato se nessuno script li nomina. Senza IA saltano all’occhio anche: lo stesso valore due volte in un blocco con numeri diversi, e un livello che non sostituisce quello precedente. Per un tratto l’IA vede anche cosa ne fanno eventi e valori di script.

Singoli ambiti:

- **Riferimenti nei testi** funziona del tutto senza IA. I testi rimandano spesso ad altre cose: `['building:building_x']` a un edificio, `['concept_x']` a un concetto, `$schlüssel$` a un altro testo. Lo strumento controlla se la destinazione esiste e se è disattivata, e indica cosa forse si intendeva. Una riga è una destinazione, anche se compare in molti testi. «certo» sono solo i testi che STNH ha scritto o modificato e che qualcuno probabilmente vede. «sospetto» per i testi presi invariati dal gioco base o che probabilmente non compaiono da nessuna parte. I segnaposto che il gioco riempie da sé non contano.
- **Edifici e lavori** calcola quale tipo di impero (normale, Undine, Borg, sciame, macchina) può costruire cosa e occupare quale lavoro. «Non adatto all’impero» significa: un bonus vale per un lavoro che nessuno dei tipi di impero autorizzati a costruire l’edificio ha. «Lavori che nessuno può occupare» significa: una zona dà lavori che lì nessuno può occupare. Sono entrambi solo un sospetto.
- **Nomi dei lavori** mette fianco a fianco nome, descrizione e risorse di ogni lavoro, anche di quelli rinominati: la «biomassa» per gli Undine sono le scorte. «Il nome non corrisponde alla risorsa» è una domanda per l’IA locale. «Il lavoro non esiste» significa: un tooltip descrive un lavoro che non è definito da nessuna parte. I nomi senza risorsa (sacerdoti, ambasciatori) non sono mai un riscontro.
- **Costi senza effetto** confronta ogni modificatore di costo, mantenimento e resa con le categorie economiche secondo cui il gioco calcola davvero. «Mostrato ma senza effetto» compare per gli sconti sulle stazioni minerarie e di ricerca, con cosa dovrebbe agire invece. «Prima controllare nel gioco» sono gli stessi sconti per le stazioni militari. «Modificatore sconosciuto» significa: nessuna categoria genera quel nome, e il gioco base non lo usa mai. Tutto resta un sospetto finché qualcuno non ha ricontato in un salvataggio.

### Valutare salvataggi

- **Cronologia nel salvataggio** richiede più salvataggi della stessa partita. **Valutare salvataggi …** (in alto a destra), poi **Scegliere salvataggi …** e **▶ Valutare**. Legge soltanto, sempre uno dopo l’altro, e non parte finché Stellaris è in esecuzione. Rifiuta un salvataggio di un’altra partita. La tabella mostra per ogni impero: bancarotta, carenze per anni, spese superiori alle entrate e navi perse. L’intervallo non è mai più preciso dei tuoi salvataggi: «tra il 2152 e il 2162». Un riscontro nasce solo se un gruppo (tipo di impero o provenienza) è colpito molto più spesso di tutti gli altri, sempre con entrambi i numeri. Puoi confrontare anche per flag o per imperi selezionati. I riscontri stanno poi in MIDAS e lì puoi farli ricontrollare da Claude.
- **Consiglio in un salvataggio …** (in alto a destra, solo per i tratti dei comandanti) conta in un salvataggio, per ogni impero, quanti membri del consiglio dal livello 4 non hanno una sottoclasse. Si possono scegliere solo salvataggi fatti con l’edizione installata. La lettura parte solo dopo il clic su **▶ Contare**. Il numero è corretto, se sia un errore lo decide il team.

### Controllare con l’IA locale

- **🖥 Controllare con l’IA locale** fa domande in circa 100 porzioni: il testo corrisponde all’effetto? L’effetto corrisponde alla classe? Qualcosa si contraddice? Vale la pena il livello alto? Per gli elementi di governo circa 30 porzioni: il testo corrisponde all’effetto? Ce n’è uno? È un residuo di vanilla? Per i seggi del consiglio 4 porzioni. Vale il modello della riga in alto. Intanto lo strumento è occupato, quindi è meglio di notte. Il PC intanto non va in standby da solo. Se Stellaris è in esecuzione, il controllo aspetta.
- Ogni porzione viene salvata subito. **⏹ Fermare dopo questa porzione** o chiudi la finestra, poi clicca di nuovo: si riparte dal resto, anche dopo un riavvio. Dopo una nuova versione mod si controlla solo ciò che è cambiato.

### È logico?

- Per i tratti dei comandanti MIDAS guarda anche chi ne riceve uno: «Non adatto alla classe» significa che uno script, per esempio, crea uno scienziato con un tratto che solo i funzionari possono avere. «Non esiste» significa che un tratto viene assegnato ma non è definito da nessuna parte. Una riga per tratto e classe, con tutti i punti. Come sospetto si aggiungono: un livello superiore valido per meno classi, una condizione che esclude sempre una classe consentita, un effetto inutile per una classe consentita, un simbolo per la classe sbagliata e uno script che assegna un tratto dopo un cambio di classe. Ciò che è uguale nel gioco base manca.
- «Non adatto all’impero»: alcuni tratti danno posti di lavoro al pianeta natale del comandante, i collettivi (Undine, Borg, sciami, macchine) con alcuni restano a mani vuote. Sempre e solo un sospetto. Attenzione quando controlli nel gioco: l’effetto vale appena il comandante è nell’impero, anche senza incarico. Un confronto prima e dopo la nomina perciò non mostra nulla.

### Schede e certezza

- Ciò che lo strumento ritiene sospetto senza IA riceve una scheda: la regola, i punti di mod e gioco base, la prova ed esattamente una domanda. **🖥 Controllare con l’IA locale** le pone una alla volta, la risposta è sì, no o non chiaro e conta solo con una citazione letterale. Ciò che è inequivocabile nel codice salta questo passo. I «no» sono richiusi, il filtro **Stato** li mostra. Se fai ricontrollare a Claude, per ogni regola vanno fino a due «no» come campione, la conferma dice il numero. In **Percentuale di successo …** c’è, per ogni regola, quante volte «sì» e «no» erano giusti. La prova dice cosa è davvero accertato: «è nel codice», «contato in un salvataggio» (sempre con la data di gioco) o «visto solo nella visualizzazione». Una riga nel tooltip non dimostra che qualcosa agisca.
- «certo» sta così nei file, ma può essere voluto. «sospetto» viene di solito dall’IA locale ed è spesso sbagliato, tanto più quanto il modello è piccolo. Le affermazioni senza citazione letterale cadono da sole.

### Giudizi e controverifica

- **☁ Far ricontrollare a Claude**: seleziona le righe con «sospetto» e clicca. Prima è indicato quante richieste saranno (fino a cinque righe per richiesta). Claude guarda da sé nei file, il verdetto è nella colonna «Giudizio», il motivo in basso. Ciò che è confutato diventa grigio. Se la quota è esaurita, il resto resta selezionato e si può continuare dopo. Il controllo completo non interpella mai Claude da sé. Accanto ai due pulsanti, **Altra IA** affida questo giro a un’altra, la tua impostazione resta.
- **Giudizio:** questa colonna non è mai vuota: «certo», «confermato», «confutato» o «non chiaro» con la fonte (sviluppatore, prova nel gioco, Claude). Se non ce n’è ancora uno, c’è scritto dove si trova la scheda: «trovato dallo strumento» o «IA locale: sì». Un verdetto viene dall’IA locale solo se la scegli tu in **Altra IA**. A destra accanto alla percentuale di successo c’è quanti casi sospetti aspettano ancora. Un clic li mostra proprio quelli.
- Percentuale di successo: sotto lo stato vedi quanti rilevamenti controllati erano giusti, per esempio «13 su 21». **Percentuale di successo …** lo mostra per fonte e tipo di domanda. La percentuale compare solo da 20 rilevamenti controllati. I precedenti rilevamenti di un’IA locale non contano più, i tuoi giudizi su di essi restano salvati. Quanti errori sfuggono all’IA lo dicono solo i benchmark.
- **Pietre di paragone …** (a destra accanto alla percentuale di successo) controlla se le regole ritrovano gli errori noti, senza IA. Per ogni regola c’è: ritrovati, non visti, risolti qui (l’errore non esiste più in questa edizione), falsi positivi, nuovi e confermati, ancora senza giudizio. Gli errori noti erano anche i modelli per le regole. Più importante che ritrovare tutto sono quindi pochi falsi positivi e riscontri che nessuno conosceva ancora.
- **✎ Inserire giudizio …** serve per riscontri controllati fuori da MIDAS o per cambiare un verdetto. Anche un riscontro certo si può archiviare così come «non è un bug», per esempio un tratto di supporto. Poi manca nelle proposte e torna solo se la voce cambia. I verdetti restano, anche se la voce viene ricontrollata dopo.
- Ciò che non è confermato non esce: un caso nato da un sospetto porta la targhetta «Non confermato». Copiare per Discord, segnalare al repo delle segnalazioni e lo stato «pronto» sono bloccati finché Claude non conferma il riscontro o non l’hai visto nel gioco. **Segnalare comunque …** si può dopo una conferma, allora è scritto in cima alla segnalazione. I casi che hai creato tu non sono mai bloccati.

### Creare casi dai riscontri

- Una riga è una causa. Seleziona le righe e **Creare bozze**: una bozza per riga. Ciò che ha già un caso è in grigio.
- **💡 Proporre casi collettivi …** (a destra accanto alla ricerca) raggruppa i nuovi riscontri secondo regole fisse, senza IA: stesso tipo di errore e stessa competenza. Sono preselezionati solo quelli certi e confermati, i confutati mancano. «In tedesco è ancora in inglese» è preselezionato solo dopo un verdetto, perché spesso lo stesso testo è giusto: parole uguali o nomi propri. I testi mancanti lo sono subito. Se un altro caso nomina già la stessa voce, è nella colonna **Forse già in** e il riscontro non è preselezionato. Controlla lì prima di aggiungerlo: lo stesso nome può avere anche un altro errore. «7 cause, 65 voci» significa che 7 errori colpiscono insieme 65 voci. Puoi togliere o aggiungere riscontri, unire proposte e cambiare il titolo. Se c’è già un caso collettivo adatto, lo strumento propone di aggiungerli lì. Si crea solo ciò che selezioni.
- **Come un caso collettivo …** mette tutti i riscontri selezionati in un unico caso, una riga per riscontro con file e riga, in tedesco nella descrizione e in inglese nella segnalazione. Il titolo lo puoi cambiare. Puoi anche aggiungerli a un caso esistente: ciò che c’è già non viene ripetuto. Se il caso è già segnalato, poi è pronta un’integrazione in inglese (➕, vedi [integrazione](fortgeschritten.md#integrazione)). Ogni riscontro del caso collettivo risulta poi noto nel controllo completo.

Modificare e segnalare casi continua a funzionare mentre gira MIDAS, vedi la [sezione 2](#2-la-finestra-a-questo-livello).

### Prova di misura: un’edizione è più lenta?

**⏱ Prova di misura …** in «Partite» confronta due edizioni della mod con lo stesso salvataggio. Scegli A e B, poi **▶ Ricominciare**. La finestra dice a quale edizione tocca: carica, velocità massima, lascia passare un anno intero, chiudi. Dopo due o tre prove per edizione indica se B impiega di più o se la differenza è solo l’oscillazione. Il gioco stesso misura in modo ancora più preciso: nella sua console `script_profiler` attiva la misurazione, lo stesso comando una seconda volta scrive il risultato. Lo strumento lo salva con la partita. Se nella cartella del gioco c’è un file estraneo che accelera il gioco, è indicato nella finestra e nella segnalazione.

## 12. Confrontare versioni di Stellaris

**🪐 Confrontare versioni di Stellaris …** nell’area **🔄 Versioni** mostra cosa significa per la mod un aggiornamento del gioco base:

- Premi **📦 Salvare versione** prima dell’aggiornamento, dopo la vecchia versione è persa. Lo strumento lo ricorda con una riga. Vengono salvati solo i file di testo, compressi circa 15 MB. La cartella del gioco viene solo letta, il file resta sul tuo PC. Dove sono le versioni salvate è scritto nella stessa finestra, **Cambiare cartella …** le sposta se vuoi.
- Poi scegli due versioni e **▶ Confrontare**. In cima c’è un breve elenco **Cosa è probabilmente rotto?**, prima le cose più gravi: nomi che nel gioco base non esistono più e che la mod usa ancora, poi versioni proprie della mod a cui manca qualcosa di nuovo del gioco base, poi testi mancanti. Sotto, richiusi, i tre gruppi completi.
- **Forse già in** indica un caso in cui c’è lo stesso nome. **Nascondere noti** toglie queste righe. Lo stesso nome può però avere anche un altro errore.
- Dopo un aggiornamento della mod confronta di nuovo: in basso c’è cosa è risolto, cosa è rimasto e cosa è nuovo. Le cose risolte hanno un gruppo a sé.
- **🔬 Controllare oltre in MIDAS** apre l’elenco come ambito «Aggiornamento del gioco base». Lì decidi tu, o chiedi all’IA locale o a Claude. Fino ad allora è tutto solo un sospetto.
- Ogni risultato è un indizio, non un errore. **＋ Caso dai risultati scelti** ne fa una bozza con nomi e percorsi, senza il codice del gioco.

## 13. Benchmark: quanto è buona ogni IA locale?

**📊 Benchmark** accanto al modello locale (nell’area «Caso» in «Cercare», altrimenti in **⚙ Impostazioni** → **IA**) mette alla prova i tuoi modelli locali con casi la cui soluzione è nota.

- Scegli la **Dimensione**, spunta i modelli, **▶ Avvia**. I modelli lavorano uno dopo l’altro.
  - «piccolo»: 20 voci inventate, senza mod. Uguale su ogni computer, quindi il migliore per confrontare.
  - «medio»: in più 20 elementi di governo veri e tre analisi.
  - «grande»: in più altre due analisi, tutto tre volte. Mostra quanto è affidabile un modello.
- La valutazione è senza IA, Claude non viene mai interpellato. Non c’è un voto complessivo: errori trovati, falsi allarmi e tempo stanno uno accanto all’altro. «Citazione errata» conta le affermazioni che non si sono potute provare, «Altro motivo» le segnalazioni su una voce errata che non nominano il vero errore. Tre voci vere non si possono decidere da ciò che vede l’IA. Stanno in una colonna a parte e non sono un falso allarme.
- Un clic su un compito mostra in basso risposta e soluzione. Per un’analisi puoi cambiare il verdetto, perché gli schemi di ricerca possono sbagliare. Allora c’è scritto «a mano».
- **↻ Rivalutare** compare sopra la tabella quando ci sono esecuzioni di una versione più vecchia, con il loro numero («6 esecuzioni hanno una vecchia valutazione»). Valuta le risposte salvate con le regole di oggi, senza IA e in pochi secondi. I verdetti dati a mano restano. Fino ad allora esecuzioni vecchie e nuove non stanno nello stesso confronto. Per medio e grande deve essere installata la stessa edizione delle voci.
- Si può fermare e riprendere in qualsiasi momento, anche dopo un riavvio. Si salva dopo ogni compito, in `benchmarks/ergebnisse`.
- Mai insieme a Stellaris: se il gioco è in esecuzione, non parte nulla. Se lo avvii nel frattempo, il compito si interrompe subito. Poi riprende solo con un clic.
- Se un errore è risolto in una nuova versione mod, c’è scritto «superato dal …», e il caso non conta.
- Confrontare: seleziona più esecuzioni (Ctrl o Shift + clic), poi la scheda **Confronto** mostra barre per successi e durata e, per ogni caso, chi l’ha risolto. Contano solo i casi che tutte le esecuzioni hanno in comune.
- **Salvare rapporto …** mostra prima tutto ciò che vi entra: risultati, modello, componenti del computer, velocità e versioni. Risposte dell’IA, nomi e percorsi non ci sono mai. Il nome del modello lo puoi cambiare. Viene salvato un file JSON e accanto un testo leggibile. Non viene inviato nulla: chi vuole passare un rapporto lo mette in `benchmarks/berichte`.
- **Importare rapporti …** aggiunge i rapporti di altri. Ciò che c’è in `benchmarks/berichte` compare da sé.

### Misurare regole

**📐 Misurare regole …** (in alto nella finestra «Benchmark») mostra se una nuova regola in `regeln.md` aiuta davvero l’IA locale:

1. **Dove fallisce l’IA locale:** tutti i casi per cui ci sono una risposta dell’IA locale e una causa chiarita, fianco a fianco. È chiarita da Claude, dallo sviluppatore (cronologia) o dallo stato da «confermato» in su. Scegli «corretto», «in parte» o «sbagliato», lo strumento propone soltanto. Se la corrispondenza è scarsa, c’è «non chiaro, leggere»: la stessa causa si può descrivere con altri nomi.
2. **☁ Bozza di regole dagli errori scelti** chiede a Claude al massimo tre regole generali. Se una bozza nomina qualcosa di un caso, compare un avvertimento. Puoi modificarla o scrivere tu le regole.
3. **▶ Confrontare** fa risolvere allo stesso modello gli stessi casi due volte, con le regole di oggi e con la bozza. I casi da cui viene la regola si contano a parte: lì ogni regola sembra buona.

`regeln.md` non cambia mai in questo modo. Se una bozza aiuta, entra come finora tramite una pull request. I tuoi casi restano sul tuo PC, non compaiono nemmeno in nessun rapporto dei benchmark.

## 14. Da consultare

### Il controllo preliminare nel dettaglio

Gira a ogni ricerca in Caccia ai bug, senza IA, e sta sotto **Riscontri**. L’IA lo riceve. Non consuma nessuna delle sue chiamate.

- Nomi del gioco: se nel titolo, nella prima riga o tra virgolette c’è un nome come «Verstand über Materie», lo strumento trova la chiave corrispondente. Se non ne trova, il controllo preliminare non mostra testi.
- Comandi di testo vuoti: `[Get…]` nei testi del caso, anche attraverso `$SCHLÜSSEL$`, la cui definizione manca o sta solo in un file del gioco base che la mod sostituisce. È indicata la definizione persa e se i suoi testi esistono ancora nella mod.
- Tradizioni e vantaggi di ascensione: le varianti (`tradition_swap`) insieme al loro oggetto, più gli effetti che il giocatore non vede perché un `custom_tooltip` vuoto ne sostituisce l’elenco.
- Commento degli sviluppatori (`#` subito sopra l’oggetto): spesso mostra cosa si intendeva, ma può essere superato. **💬 Tradurre commento** sopra i riscontri lo traduce con l’IA locale, l’originale resta sopra.
- Trigger propri: cosa c’è dietro condizioni come `has_synthetic_drone_authority = yes`, fino all’ultimo livello.
- Dove agisce: per ricerche, tradizioni, elementi di governo e vantaggi di ascensione tutte le interrogazioni in `common`, anche tramite flag come `sth_has_tech_…`, con i modificatori nello stesso blocco.
- Solo per i bug di testo: i testi del caso in tutte le lingue, dove c’è ancora quello inglese e come è già tradotta una voce simile; inoltre altri testi con la stessa frase e chi li usa.
- Panoramica delle lingue (per i bug di testo, da cinque testi): tutti i testi degli eventi e delle chiavi nominati, contati per lingua: presente, ancora in inglese, mancante. **🌐 Lacune di lingua …** sopra i riscontri apre una finestra apposita: crea un file con le lacune e lo allega alla segnalazione bug. Se vuoi, prima l’IA locale le traduce a piccole porzioni. Se poi colori, simboli, `$…$`, `[…]` o a capo non tornano, la voce resta vuota. Nel file è scritto che le traduzioni non sono controllate. Lo strumento non modifica la mod stessa.

### Cosa riceve l’IA dai riscontri

Se una chiave cercata compare più volte in un file mostrato, anche le altre righe stanno nel contesto, ciascuna con le righe vicine («976 from = … | 977 to = …»). Al massimo 2.000 caratteri per file e 4.000 in totale. Un prompt lungo (la richiesta all’IA) non diventa così più lungo.

Claude può leggere immagini e salvataggi nella cartella del caso. Per la durata di una richiesta il salvataggio sta lì decompresso (circa 150 MB), poi viene eliminato. Da lì nulla entra nella segnalazione bug.

### La cartella di debug

Ogni passo è registrato con data e ora nella cartella `debug`: screenshot, testo letto, contesto di ricerca, ogni chiamata all’IA con prompt e risposta (durata, token, token/s, quota di memoria grafica), modifiche della mod di test, risultati delle prove, segnalazione bug, errori del programma (`debug\fehler.log`).

- La cartella si chiama come il caso: `<Fall-ID>_<Titel>`. Ogni analisi e ogni domanda è un giro; i file ne portano il numero (`17_R2_rückfrage_prompt.txt`).
- `uebersicht.md` nella cartella del caso: tabella di tutti i giri con domanda, verdetto e risultati delle prove.
- `debug\_laeufe\<Startzeit>.log`: cosa hai usato nello strumento, per ogni esecuzione del programma e separato dai casi: pulsanti, caselle, filtri, righe selezionate, tasti, finestre e domande di conferma con la tua risposta, più, dopo ogni azione, quante righe mostra un elenco. Il testo digitato non c’è, solo campo e lunghezza. I titoli dei casi possono comparire nei messaggi. Restano le ultime 20 esecuzioni, ciascuna al massimo 2 MB. Se qualcosa non va: segna l’ora e mostra il file più recente.
- `debug\letzte.txt`: l’ultimo caso su cui hai lavorato. Per Claude in chat basta: «Guarda in debug\letzte.txt».
- Il log di debug mostra la stessa registrazione in diretta. Lì in «Mostrare» c’è anche il tipo «IA».

### Segnalare un problema quando c’entra l’IA

Nel rapporto di **🛠 Segnalare problema** c’è anche quale IA è stata usata. L’ultima richiesta a un’IA è inclusa solo se lo vuoi. Se l’IA ha dato un risultato sbagliato, includi la richiesta.

### Blocchi e crash

Se la finestra resta bloccata per più di 15 secondi, lo strumento annota dove si trovava, cosa hai usato per ultimo e cosa sa Windows della finestra, di nuovo dopo 60 secondi e poi ogni 5 minuti. Se era solo aperto un menu o la finestra veniva tenuta, è scritto nel log e non conta come errore. Non annota mai i titoli di altre finestre.

**🗑 Eliminare voci vecchie** mette nel cestino i log di crash, blocchi ed errori del programma.

Se è andato in crash Windows stesso (schermata blu) o il PC si è spento senza arresto, è indicato con codice e ora. Per questo, al prossimo avvio lo strumento legge il registro eventi di Windows, senza diritti di amministratore.

### Le regole per l’IA

Le nuove conoscenze su Stellaris (per es. cosa funziona e cosa no) stanno in `regeln.md` ed entrano in ogni prompt per l’IA. Inserisci solo ciò che è stato osservato, niente supposizioni. Le conoscenze su nomi e testi vanno sotto «## Nur bei Textfehlern», altrimenti l’IA locale cerca queste cose anche nei bug di meccanica.

### Tabelle nel dettaglio

- Ordinare: un clic su un’intestazione ordina in modo crescente (▲), il secondo decrescente (▼), il terzo ripristina l’ordine di prima. Shift + clic aggiunge un’altra colonna, per es. prima per «Stato della verifica» (▲1) e poi per «Stato» (▲2), al massimo tre. Digitando lettere salti alla prima voce corrispondente, prima nella colonna ordinata. Nelle dipendenze l’ordine resta, mostra l’annidamento.
- Filtrare: un clic sul piccolo **▾** di un’intestazione (o clic destro → **▾ Filtrare …**) mostra tutti i valori della colonna con caselle e numero. Più caselle significa «uno di questi», i filtri su più colonne valgono tutti insieme. Sopra l’elenco c’è cosa è filtrato, un clic lo toglie, **Rimuovere tutti i filtri** tutto. Ctrl + Shift + L lo apre senza mouse.
- Salvare i filtri: **💾 Salvare …** li salva con un nome, per esempio «Casi Undine aperti». Li trovi con il clic destro su un’intestazione sotto **Filtri salvati**, lì si possono anche rinominare ed eliminare. Al prossimo avvio non è filtrato nulla. I filtri ci sono in Segnalazioni, Versioni mod, nei risultati di Caccia ai bug e in «Bug simili», per gli esperti anche in MIDAS, Localizzazione, Testi e benchmark.
- Larghezza: se qualcosa non ci sta, in basso compare una barra di scorrimento (oppure inclina la rotella di lato, o Shift + rotella). Tra le intestazioni ci sono linee sottili: trascinando cambi la larghezza, con un doppio clic si adatta al contenuto, come in Excel. Il clic destro su un’intestazione adatta una o tutte le larghezze o le ripristina.
- Colonne: con il clic destro su un’intestazione → **Colonne** le mostri o nascondi. Trascinando l’intestazione con il mouse sposti una colonna, senza mouse si fa con **A sinistra** e **A destra**. **Ripristinare predefinito** annulla entrambe le cose. Larghezze, scelta e ordine vengono ricordati dallo strumento per ogni tabella.
- Copiare: Ctrl + A seleziona tutte le righe visibili, dove se ne possono selezionare più di una. Ctrl + C copia quelle selezionate con le intestazioni, in Excel ogni dato finisce nella sua colonna, mai come formula. Il clic destro su una riga ha anche **Copiare solo questa cella**. **Salvare come CSV …** scrive ciò che si vede ora, per Excel.

### Aspetto nel dettaglio

Tutto sta in **⚙ Impostazioni** nell’area **Aspetto** e vale a ogni livello.

- **Colore** (Chiaro, Grigio chiaro, Grigio, Nero, Blu scuro, Giorno stellare, Notte stellare, Contrasto elevato) e **Forma** si possono combinare liberamente. **Classico** è come prima, **Squadrata** e **Arrotondata** hanno una riga di intestazione, un pulsante arancione per la cosa più importante e lo stato in «Segnalazioni» come targhetta colorata.
- **Per daltonismo: blu e arancione invece di verde e rosso** vale in ogni design. C’è sempre anche un segno o una parola. **Contrasto elevato** è un’altra cosa: bianco su nero, per occhi deboli o luce forte.
- La **Dimensione** va dall’80 al 150 %. **Ripristinare predefinito** ripristina tutto l’aspetto.
- **Icona**: **Mirino** o **Anello**. **🔗 Creare collegamento** ne crea uno sul desktop con questa icona, avvia la stessa cosa di `Starten.bat`. Se più tardi cambi icona, il collegamento la riceve.
- **📌 Preparare per aggiungere …** mette lo stesso collegamento nel menu Start e mostra una finestra con quattro passi: sbloccare la vecchia icona, **📂 Mostrare cartella**, clic destro su «ARGUS (STNH)» e «Aggiungi alla barra delle applicazioni», poi riavvia. La finestra resta sopra Esplora file. Il clic per aggiungere devi farlo tu, Windows non lo permette a nessun programma.

### Formato della lista di testo

Per **Da file …** nella finestra **✅ Piano di test**:

- Per ogni voce una riga `[ ] 1.2 Handel` (`[x]` = già a posto), sotto la descrizione rientrata.
- Le righe con `Richtig: …`, `Fehler: …`, `Reich: …` e `Notiz: …` (in inglese `Expected: …`, `Wrong: …`, `Empire: …`) vanno al loro posto.
- Le righe non rientrate che precedono sono il titolo. Ciò che non si può assegnare lo mostra un clic sul titolo.
