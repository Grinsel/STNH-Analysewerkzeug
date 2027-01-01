# A.R.G.U.S. i ddechreuwyr

Mae A.R.G.U.S. (Automated Report Generator & Unified Scanner) yn dy helpu i roi gwybod am namau yn y mod Stellaris Star Trek: New Horizons (STNH). Rwyt ti'n disgrifio beth ddigwyddodd, ac mae'r offeryn yn troi hynny'n adroddiad gorffenedig. Nid yw'n newid dim yn y mod, y gêm na'r ffeiliau cadw. Mae angen Windows, Stellaris, y mod a Discord arnat ti.

## 1. Lawrlwytho a chychwyn

Y ffordd hawsaf yw defnyddio'r pecyn parod, does dim rhaid gosod dim ar ei gyfer:

1. Agor [y dudalen gyda'r pecynnau parod](https://github.com/Spock55000/STNH-ARGUS/releases/latest) a lawrlwytha `ARGUS_….zip`.
2. Clic de ar y ffeil, yna “Extract All …”. Dewisa ffolder yn dy Ddogfennau, nid “Program Files”: chaiff yr offeryn ddim cadw dim yno.
3. Yn y ffolder ARGUS, clicia ddwywaith ar `_ARGUS_START.bat`, y ffeil gyntaf o dan y ffolderi. Efallai y bydd Windows yn gofyn, am nad yw wedi'i llofnodi.

Yn nes ymlaen, cei fersiynau newydd o dan **⚙ Gosodiadau**, yn “Cynnal a chadw”, gyda **⬆ Chwilio am fersiwn newydd …**. Mae dy adroddiadau'n aros.

Os nad oes pecyn yno eto, neu os wyt ti eisiau defnyddio dy Python dy hun:

1. Agor [tudalen yr offeryn](https://github.com/Spock55000/STNH-ARGUS), clicia “Code” ac yna “Download ZIP”.
2. Clic de ar y ffeil, yna “Extract All …”. Dewisa ffolder lle cei di gadw ffeiliau, er enghraifft yn dy Ddogfennau.
3. Yn y ffolder newydd, clicia ddwywaith ar `Starten.bat`.
4. Os yw'r rhaglen rad ac am ddim Python ar goll, bydd y ffenestr yn dweud hynny ac yn agor ei thudalen ar ôl i ti bwyso bysell. Gosod Python 3.12 neu fwy diweddar. Os yw'n gofyn am “Add python.exe to PATH”, ticia hwnnw. Wedyn clicia ddwywaith ar `Starten.bat` eto.

## 2. Pa lefel sy'n addas i mi?

Y tro cyntaf i ti gychwyn, fe weli di dri cherdyn:

- **Dechreuwr**: adrodd namau, gam wrth gam. Clicia **Dechrau yma**.
- **Uwch**: chwilio dy hun a rheoli llawer o adroddiadau ([canllaw](fortgeschritten.md)).
- **Arbenigwr**: ar gyfer chwilio am namau yn y cod, mae angen rhaglenni ychwanegol ([canllaw](experte.md)).

![Y cychwyn cyntaf: “Welcome to A.R.G.U.S.” gyda'r tri cherdyn Beginner, Advanced ac Expert, a'r botwm “Start here” wedi'i amlygu](../en/bilder/anfaenger_1.png)

Gelli newid unrhyw bryd gyda'r botwm ar y dde uchaf sy'n dangos dy lefel. Mae dy adroddiad yn aros. Yr iaith yw un Windows, a gelli ei newid ar y dde uchaf.

Wedyn rwyt ti'n gweld **🏠 Cychwyn** gyda thri cherdyn: **🐞 Adrodd am nam**, **📋 Fy adroddiadau** a **❓ Esboniad byr**. Oddi tanyn nhw mae'r hyn sy'n aros amdanat.

![Tudalen gychwyn i ddechreuwyr: tri cherdyn, oddi tanyn nhw “Parhau” ac “Yn aros amdanat” gydag un cwestiwn](../en/bilder/anfaenger_7.png)

Mae'r offeryn yn chwilio am y mod a Stellaris ei hun a dydy e byth yn gofyn i ti am ffolder. Mae'n cymryd yr argraffiad sydd wedi'i droi ymlaen yn lansiwr Stellaris, fel arall y beta, fel arall yr un o'r Steam Workshop. Os nad yw'n glir beth yw dy ffolder, mae'n gofyn unwaith, gyda dau fotwm: **O'r Steam Workshop** neu **Beta gan y tîm**. Os yw STNH ar goll yn llwyr, tanysgrifia i'r mod yn y Steam Workshop ac yna clicia **↻ Chwilio eto**.

## 3. Dy adroddiad cyntaf

Clicia **🐞 Adrodd am nam**. Mae **Nesaf ▶** yn mynd i'r nesaf o'r pedwar cam, a **◀ Yn ôl** i'r un blaenorol.

### Cam 1: Beth ddigwyddodd?

1. **Teitl byr**: er enghraifft “Event window shows no empire name”.
2. Oddi tano, ysgrifenna beth ddigwyddodd a beth roeddet ti'n ei ddisgwyl. Yn Saesneg os gweli di'n dda, achos Saesneg yw iaith y fforwm. Gall testunau o'r gêm mewn dyfynodau aros yn dy iaith di.
3. **ID digwyddiad neu destun o'r gêm**: mae pennawd ffenestr y digwyddiad yn ddigon. Rhif y digwyddiad yw'r ID digwyddiad. Oddi tano mae'n dweud sut i'w ddangos.
4. “Gweithred ddiwethaf”: beth wnest ti ychydig cyn hynny.
5. Delwedd: yn y gêm pwysa Win + Shift + S, dewisa'r ardal, ac yna yma **📋 Delwedd o'r clipfwrdd**.

![Cam 1 wedi'i lenwi: y teitl “Event window shows no empire name”, dwy frawddeg o ddisgrifiad yn Saesneg, ac un ddelwedd wedi'i hatodi](../en/bilder/anfaenger_2.png)

### Cam 2: Dyma beth a ganfuwyd

Mae'r offeryn yn chwilio am y digwyddiad (event), y ffeil gadw ddiweddaraf, y fersiynau ac `error.log`, sef rhestr wallau Stellaris. Os yw sawl digwyddiad yn cyfateb, clicia ar un. Os nad yw'n canfod yr un, dydy hynny ddim yn broblem. Y ffeil gadw anghywir? Defnyddia **Dewis ffeil gadw arall …**.

![Cam 2 ar ôl y chwilio: llinellau wedi'u ticio ar gyfer y digwyddiad, y ffeil gadw, y fersiynau, error.log a'r sgrinlun, ac oddi tanynt y rhestr gyda dau ddigwyddiad sy'n cyfateb](../en/bilder/anfaenger_3.png)

### Cam 3: Gwirio'r adroddiad

Ychwanega'r ymerodraeth, y flwyddyn a'r map os ydyn nhw ar goll. Ar y gwaelod mae'r postiad, ac uwch ei ben mae golau traffig. Oren: mae rhywbeth angenrheidiol ar goll, neu mae testun Almaeneg yno o hyd. Llwyd: mae rhywbeth defnyddiol ar goll. Gwyrdd: yn barod. Os yw fersiwn y mod ar goll, mae maes yn ymddangos ar ei chyfer. Mae i'w gweld ym mhrif ddewislen y gêm. Nid yw'r offeryn yn gwirio beth sydd i'w weld yn dy ddelwedd.

![Cam 3 gyda golau gwyrdd: yr ymerodraeth, y flwyddyn a'r map wedi'u llenwi, ac oddi tanynt y postiad gorffenedig yn Saesneg](../en/bilder/anfaenger_4.png)

### Cam 4: I Discord

1. Agor y fforwm namau gyda'r botwm ar frig y ffenestr. Yn newydd ar weinydd Discord y mod? Yn gyntaf **↗ Gwahoddiad i'r gweinydd Discord** ([discord.gg/pdg](https://discord.gg/pdg)).
2. Pwysa'r botwm mawr a gluda'r geiriau chwilio yn Discord gyda Ctrl + V. Os yw'r nam yno eisoes, ateba yno yn lle adrodd o'r newydd.
3. Pwysa'r botwm eto a gluda: y teitl yn gyntaf, wedyn y testun, wedyn yr atodiadau. Mae'r botwm bob amser yn dweud beth sydd nesaf.
4. Yn Discord, dewisa'r tagiau (geiriau allweddol) mae'r botwm yn eu henwi ar y diwedd, ac anfona'r postiad.
5. Clic de ar dy bostiad, yna “Copy Link”. Gluda'r ddolen i'r offeryn a chlicia **✓ Gorffen yr adroddiad**.

![Cam 4: ar y brig y botymau ar gyfer y fforwm a'r gwahoddiad, wedyn y botwm mawr ar gyfer y cam nesaf, ac oddi tano'r maes gyda'r ddolen wedi'i rhoi i mewn; mae'r tic “Also report to the public report repo” wedi'i osod](../en/bilder/anfaenger_5.png)

Mae'n gweithio heb Discord hefyd: diffodda **Defnyddio Discord** o dan **⚙ Gosodiadau** → **Negeseuon**. “Anfon yr adroddiad” yw enw'r cam wedyn, a dim ond i'r repo adroddiadau rwyt ti'n adrodd.

### Yn olaf: y repo adroddiadau

Dyma'r casgliad cyhoeddus o adroddiadau ar GitHub. Mae'r tic **Adrodd i'r repo adroddiadau cyhoeddus hefyd** wedi'i osod yn barod, felly mae rhagolwg yn agor ar ôl **✓ Gorffen yr adroddiad**.

- Dim ond cyfrif rhad ac am ddim ar GitHub sydd ei angen, does dim rhaid i neb dy gymeradwyo. Mae **Mewngofnodi i GitHub** yn dangos cod, a ti sy'n ei roi i mewn yn y porwr. Nid yw'r offeryn byth yn gweld dy gyfrinair.
- Dim ond **🌐 Adrodd yn gyhoeddus** sy'n anfon yr adroddiad.
- Heb gyfrif: **Gorffen heb y repo adroddiadau**, ac wedyn ni fydd yr offeryn yn gofyn eto.
- Ti sy'n atodi delweddau a ffeiliau cadw wedyn yn y porwr: mae **📂 Agor ffolder** yn dangos y ffeiliau, ac **↗ Agor adroddiad** y dudalen. Llusga nhw i mewn i sylw yno.
- Os nad yw'r anfon yn gweithio, mae **↗ Ffurflen yn y porwr** yn arwain at yr un nod.

![Y ffenestr “Report to the report repo”, wedi mewngofnodi: rhagolwg o'r adroddiad, ac ar y gwaelod y botwm “🌐 Report publicly”](../en/bilder/anfaenger_6.png)

Mae **＋ Adroddiad newydd** yn dechrau'r un nesaf, ac mae **💡 Awgrym newydd** ar gyfer syniadau. Os yw'r tîm yn gofyn cwestiwn, mae “1 cwestiwn” i'w weld ar “Cychwyn”. Mae clic yn dangos y cwestiwn: ysgrifenna ateb, copïa fe a'i ludo yn y postiad.

## 4. Ble mae fy nata i?

Mae popeth yn ffolder yr offeryn ar dy gyfrifiadur, a'th adroddiadau yn `faelle`. Felly paid â dileu'r ffolder. Mae popeth yn cael ei gadw'n awtomatig.

Yr unig bethau sy'n gadael dy gyfrifiadur yw'r hyn rwyt ti'n ei ludo i Discord a'r hyn rwyt ti'n ei anfon gyda **🌐 Adrodd yn gyhoeddus**. Gall unrhyw un ar y rhyngrwyd ddarllen hwnnw, ac mae o dan dy enw GitHub. Cyn hynny, caiff dy enw defnyddiwr Windows ei dynnu o lwybrau, ac enwau chwaraewyr o ffeiliau cadw. Mewn logiau, mae enwau cyd-chwaraewyr yn aros.
