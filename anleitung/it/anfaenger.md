# A.R.G.U.S. per principianti

A.R.G.U.S. (Automated Report Generator & Unified Scanner) ti aiuta a segnalare i bug della mod di Stellaris Star Trek: New Horizons (STNH). Tu descrivi cosa è successo, lo strumento ne fa una segnalazione pronta. Non modifica nulla della mod, del gioco o dei salvataggi. Ti servono Windows, Stellaris, la mod e Discord.

## 1. Scaricare e avviare

Il modo più semplice è il pacchetto pronto, così non devi installare nulla:

1. Apri [la pagina con i pacchetti pronti](https://github.com/Spock55000/STNH-ARGUS/releases/latest) e scarica `ARGUS_….zip`.
2. Clic destro sul file, «Estrai tutto…». Scegli una cartella nei tuoi Documenti, non «Programmi»: lì lo strumento non può salvare nulla.
3. Nella cartella ARGUS fai doppio clic su `_ARGUS_START.bat`, il primo file sotto le cartelle. Forse Windows chiede conferma, perché non è firmato.

Le nuove versioni le prendi più tardi in **⚙ Impostazioni**, alla voce «Manutenzione», con **⬆ Cercare nuova versione …**. Le tue segnalazioni restano.

Se lì non c’è ancora un pacchetto, o se vuoi usare il tuo Python:

1. Apri [la pagina dello strumento](https://github.com/Spock55000/STNH-ARGUS), clicca su «Code» e poi su «Download ZIP».
2. Clic destro sul file, «Estrai tutto…». Scegli una cartella in cui puoi salvare, per esempio nei tuoi Documenti.
3. Nella nuova cartella fai doppio clic su `Starten.bat`.
4. Se manca il programma gratuito Python, la finestra te lo dice e, dopo la pressione di un tasto, apre la pagina per scaricarlo. Installa Python 3.12 o successivo. Se chiede «Add python.exe to PATH», spunta la casella. Poi fai di nuovo doppio clic su `Starten.bat`.

## 2. Quale livello fa per me?

Al primo avvio vedi tre schede:

- **Principiante**: segnalare bug, passo per passo. Clicca su **Inizia qui**.
- **Avanzato**: cercare da sé, gestire molte segnalazioni ([guida](fortgeschritten.md)).
- **Esperto**: per la ricerca dei bug nel codice, richiede altri programmi ([guida](experte.md)).

![Primo avvio: «Welcome to A.R.G.U.S.» con le tre schede Beginner, Advanced ed Expert, il pulsante «Start here» è evidenziato](../en/bilder/anfaenger_1.png)

Puoi cambiare in qualsiasi momento con il pulsante in alto a destra su cui c’è il tuo livello. La tua segnalazione resta. La lingua è quella di Windows, in alto a destra la cambi.

Poi vedi **🏠 Inizio** con tre schede: **🐞 Segnala un errore**, **📋 Le mie segnalazioni** e **❓ In breve**. Sotto c’è quello che ti aspetta.

![Pagina iniziale per principianti: tre schede e, sotto, «Continua» e «Ti aspetta» con una domanda](../en/bilder/anfaenger_7.png)

Lo strumento cerca da sé la mod e Stellaris, e non ti chiede mai una cartella. Prende l’edizione attivata nel launcher di Stellaris, altrimenti la beta, altrimenti quella dello Steam Workshop. Se non è chiaro cosa sia la tua cartella, lo chiede una volta, con due pulsanti: **Dallo Steam Workshop** o **Beta del team**. Se STNH manca del tutto, iscriviti alla mod nello Steam Workshop e poi clicca su **↻ Cercare di nuovo**.

## 3. La tua prima segnalazione

Clicca su **🐞 Segnala un errore**. **Avanti ▶** passa al successivo dei quattro passi, **◀ Indietro** a quello precedente.

### Passo 1: Cosa è successo?

1. **Titolo breve**: per esempio «Event window shows no empire name».
2. Scrivi sotto cosa è successo e cosa ti aspettavi. In inglese, per favore: il forum è in inglese. I testi del gioco tra virgolette possono restare nella tua lingua.
3. **ID evento o testo dal gioco**: basta il titolo della finestra dell’evento. L’ID evento è il suo numero. Sotto c’è scritto come visualizzarlo.
4. «Ultima azione»: cosa hai fatto poco prima.
5. Immagine: nel gioco premi Win + Shift + S, seleziona un’area, poi qui usa **📋 Immagine da appunti**.

![Passo 1 compilato: titolo «Event window shows no empire name», due frasi di descrizione in inglese, un’immagine è allegata](../en/bilder/anfaenger_2.png)

### Passo 2: Ecco cosa è stato trovato

Lo strumento cerca l’evento, l’ultimo salvataggio, le versioni e `error.log`, l’elenco degli errori di Stellaris. Se corrispondono più eventi, cliccane uno. Se non ne trova nessuno, non è un problema. Salvataggio sbagliato? Usa **Scegliere altro salvataggio …**.

![Passo 2 dopo la ricerca: righe spuntate per evento, salvataggio, versioni, error.log e screenshot, sotto l’elenco con due eventi corrispondenti](../en/bilder/anfaenger_3.png)

### Passo 3: Controllare la segnalazione

Aggiungi impero, anno e mappa, se mancano. In basso c’è il post, sopra un semaforo. Arancione: manca qualcosa di necessario, oppure c’è ancora del testo in tedesco. Grigio: manca qualcosa di utile. Verde: pronto. Se manca la versione della mod, compare un campo apposito. È indicata nel menu principale del gioco. Lo strumento non controlla cosa si vede nella tua immagine.

![Passo 3 con semaforo verde: impero, anno e mappa sono compilati, sotto il post finito in inglese](../en/bilder/anfaenger_4.png)

### Passo 4: Su Discord

1. Apri il forum dei bug con il pulsante in alto nella finestra. Non sei ancora nel server Discord della mod? Prima usa **↗ Invito al server Discord** ([discord.gg/pdg](https://discord.gg/pdg)).
2. Premi il pulsante grande e incolla le parole di ricerca in Discord con Ctrl + V. Se il bug c’è già, rispondi lì invece di segnalarlo di nuovo.
3. Premi di nuovo il pulsante e incolla: prima il titolo, poi il testo, poi gli allegati. Il pulsante dice sempre cosa viene ora.
4. In Discord scegli i tag (parole chiave) che il pulsante indica alla fine e invia il post.
5. Clic destro sul tuo post, «Copia link». Incolla il link nello strumento e clicca su **✓ Chiudere la segnalazione**.

![Passo 4: in alto i pulsanti per il forum e l’invito, poi il pulsante grande per il passo successivo, sotto il campo con il link inserito, la spunta «Also report to the public report repo» è attiva](../en/bilder/anfaenger_5.png)

Funziona anche senza Discord: disattiva **Usa Discord** in **⚙ Impostazioni** → **Segnalazioni**. Il passo si chiama allora «Invia la segnalazione» e segnali solo nel repo.

### Per finire: il repo delle segnalazioni

È la raccolta pubblica delle segnalazioni su GitHub. La spunta **Segnalare anche al repo pubblico** è già attiva, perciò dopo **✓ Chiudere la segnalazione** si apre un’anteprima.

- Ti serve solo un account gratuito su GitHub, nessuno deve autorizzarti. **Accedere a GitHub** mostra un codice, che inserisci nel browser. Lo strumento non vede mai la tua password.
- La segnalazione parte solo con **🌐 Segnalare pubblicamente**.
- Senza account: **Finire senza repo**, poi lo strumento non lo chiede più.
- Immagini e salvataggi li alleghi dopo, da te, nel browser: **📂 Aprire cartella** mostra i file, **↗ Aprire segnalazione** la pagina. Trascinali lì in un commento.
- Se l’invio non riesce, **↗ Modulo nel browser** porta allo stesso risultato.

![Finestra «Report to the reports repo», con accesso effettuato: anteprima della segnalazione, in basso il pulsante «🌐 Report publicly»](../en/bilder/anfaenger_6.png)

**＋ Nuova segnalazione** inizia la successiva, **💡 Nuovo suggerimento** è per le idee. Se il team fa una domanda, su «Inizio» compare «1 domanda». Un clic mostra la domanda: scrivi la risposta, copiala e incollala nel post.

## 4. Dove sono i miei dati?

Tutto si trova nella cartella dello strumento sul tuo PC, le tue segnalazioni in `faelle`. Perciò non eliminare la cartella. Il salvataggio è automatico.

Dal tuo PC esce solo ciò che incolli in Discord e ciò che invii con **🌐 Segnalare pubblicamente**. Chiunque su Internet può leggerlo, compare sotto il tuo nome GitHub. Il tuo nome utente di Windows viene prima rimosso dai percorsi, i nomi dei giocatori dai salvataggi. Nei log i nomi degli altri giocatori restano.
