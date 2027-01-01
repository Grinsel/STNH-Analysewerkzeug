# A.R.G.U.S. i arbenigwyr

> Dim ond yr hyn sydd ar gael yn ychwanegol ar y lefel Arbenigwr mae'r canllaw hwn yn ei ychwanegu. Mae'r ffenestr, Hela namau, yr adroddiad nam, yr adroddiadau, y repo adroddiadau, y cynllun profi a'r gosodiadau yn y [canllaw ar gyfer y lefel uwch](fortgeschritten.md), ac maen nhw'n wir yma yn yr un modd.

Ar gyfer chwilio am namau yng nghod y mod, gydag AI os wyt ti eisiau.

Yr egwyddor: mae'r hyn sydd yn yr adroddiad naill ai wedi'i brofi yn y gêm neu wedi'i ategu yn y ffeiliau. Mae'r AI yn helpu i chwilio ac esbonio, nid yw'n penderfynu dim. Rhoddir cynnig ar drwsiadau mewn mod bach ar wahân, ac mae'r mod ei hun yn aros heb ei newid.

Ar y lefel hon gelli ysgrifennu yn dy iaith di, a chyfieithir yr adroddiad ar y diwedd. Mewn print trwm mae botymau, ardaloedd, meysydd a blychau ticio.

- [1. Gosod Arbenigwr](#1-gosod-arbenigwr)
- [2. Y ffenestr ar y lefel hon](#2-y-ffenestr-ar-y-lefel-hon)
- [3. Dadansoddi gydag AI](#3-dadansoddi-gydag-ai)
- [4. Adroddiad nam gydag AI a chyfieithu](#4-adroddiad-nam-gydag-ai-a-chyfieithu)
- [5. Llawer o ddrafftiau gydag AI](#5-llawer-o-ddrafftiau-gydag-ai)
- [6. Claude ac atebion y datblygwyr](#6-claude-ac-atebion-y-datblygwyr)
- [7. Mod prawf](#7-mod-prawf)
- [8. Lleoleiddio](#8-lleoleiddio)
- [9. Testunau a rhagolwg](#9-testunau-a-rhagolwg)
- [10. Digwyddiadau a fflagiau](#10-digwyddiadau-a-fflagiau)
- [11. MIDAS, y gwiriad llawn](#11-midas-y-gwiriad-llawn)
- [12. Cymharu fersiynau Stellaris](#12-cymharu-fersiynau-stellaris)
- [13. Meincnodau: pa mor dda yw pa AI lleol?](#13-meincnodau-pa-mor-dda-yw-pa-ai-lleol)
- [14. Deunydd cyfeirio](#14-deunydd-cyfeirio)

## 1. Gosod Arbenigwr

Y tro cyntaf i ti newid i “Arbenigwr”, mae'r ffenestr “Gosod Arbenigwr” yn agor ohoni ei hun. Yn nes ymlaen cei hyd iddi o dan **⚙ Gosodiadau** → **AI** → **🧭 Gosod Arbenigwr …**. Ar waelod y brif ffenestr mae pob AI rwyt ti'n ei ddefnyddio, gyda'i gyflwr. Mae clic ar ei enw yn agor y cam addas yn syth. Mae chwe cham iddi: Ollama, model lleol, model delweddau, Claude Code, ChatGPT a Gemini.

- Mae pob cam yn dangos “✓ yno eisoes”, “– ar goll” neu “hepgorwyd”. Mae **Hepgor** bob amser yn gweithio, ac mae **Gwirio eto** yn edrych beth sydd yno erbyn hyn. Mae “Arbenigwr” yn gweithio heb unrhyw AI hefyd.
- Ti sy'n gosod y rhaglenni o'r dudalen swyddogol, ac mae'r botwm yn ei hagor. Nid yw'r offeryn yn gosod dim ac nid yw'n dy fewngofnodi yn unman. Dim ond ar glic mae'n llwytho modelau.
- Nid yw **Cau** ar y canol yn broblem, y tro nesaf mae'n parhau oddi yno.
- Os oes rhywbeth ar goll ar gyfer botwm, mae'n llwyd. Mae clic arno yn dweud beth sydd ar goll, ac mae **🧭 Gosod gam wrth gam** yn agor yr union gam hwnnw. Mae'r botymau eraill yn dal i weithio. Os daw'r AI yn nes ymlaen, gellir defnyddio'r botwm heb ailgychwyn, ar yr hwyraf ar ôl **↻** neu **Gwirio eto**.
- Dim ond pan fydd allwedd wedi'i rhoi i mewn mae'r botwm ar gyfer Gemini yn ymddangos.

Gwiriwyd y manylion am Ollama a Claude Code ar y tudalennau swyddogol ar 28.12.2026.

### Cam 1: Ollama

Rhaglen rad ac am ddim yw [Ollama](https://docs.ollama.com/windows). Mae'n gadael i AI redeg ar dy gyfrifiadur, heb gyfrif. Mae dy destunau'n aros ar dy gyfrifiadur.

Mae angen:

- Windows 10 22H2 neu fwy diweddar, Home neu Pro. Does dim angen hawliau gweinyddwr.
- O leiaf 4 GB o le i'r rhaglen. Mae'r modelau ar ben hynny.
- Er mwyn cyflymder derbyniol, cerdyn graffeg gyda llawer o gof. Gyda NVIDIA, gyrrwr 551.61 neu fwy diweddar.

Fel hyn mae'n gweithio:

1. Clicia **↗ Agor tudalen Ollama** ([ollama.com/download/windows](https://ollama.com/download/windows)).
2. Lawrlwytha'r ffeil yno a'i hagor.
3. Wedyn mae Ollama yn rhedeg yn y cefndir. Cer yn ôl i'r offeryn a chlicia **Gwirio eto**.
4. Os yw'n dweud “✓ yno eisoes” yno, cer ymlaen gyda **Nesaf ▶**.

### Cam 2: Model lleol

Y model yw'r AI ei hun. Mwyaf oll yw, gorau oll yw'r atebion, ond rhaid iddo ffitio yng nghof dy gerdyn graffeg. Fel arall mae'n mynd yn araf iawn. Mae'r offeryn yn darllen faint o gof sydd gan dy gerdyn ac yn dewis un addas ymlaen llaw:

| Model | Lawrlwythiad | Cof graffeg | |
|---|---|---|---|
| `qwen3.8:27b` | 17,7 GB | o 24 GB | yr un a argymhellir, wedi'i fesur gydag achosion go iawn |
| `qwen3:14b` | 9,3 GB | o 16 GB (amcangyfrif) | heb ei fesur gyda'r offeryn hwn |
| `qwen3:8b` | 5,2 GB | o 10 GB (amcangyfrif) | heb ei fesur, nid yw'n helpu llawer gydag achosion anodd |

1. Os oes model ar dy gyfrifiadur eisoes, dewisa fe ar y brig a chlicia **Defnyddio hwn**. Mae'r model a ddewisaist yn aros wedi'i osod.
2. Fel arall clicia un. Oddi tano mae'n dweud a oes digon o le yn rhydd. Ar ôl y lawrlwytho dylai 3 GB fod yn rhydd o hyd.
3. Clicia **⬇ Lawrlwytho**. Mae'r bar yn dangos y cynnydd, ac mae **Canslo** yn ei stopio. Y tro nesaf mae'n parhau oddi yno. Os wyt ti'n cau'r ffenestr, mae'r lawrlwytho'n gorffen hefyd.

Mae'r modelau yn dy ffolder defnyddiwr o dan `.ollama`. Os nad oes digon o le yno, symuda nhw gyda'r newidyn amgylchedd `OLLAMA_MODELS`, sef gosodiad yn Windows sy'n nodi'r ffolder newydd. Mae sut i wneud hyn ar dudalen Ollama.

Am y model a argymhellir: yn achos prawf Spock edrychodd 11 gwaith a chanfod y rheswm ar ei ben ei hun. Ni wnaeth `qwen3-coder:30b` edrych, dim ond dyfalu. Mae'r [meincnodau](#13-meincnodau-pa-mor-dda-yw-pa-ai-lleol) yn mesur pa mor dda yw dy fodel.

### Cam 3: Model delweddau

Nid oes ei angen. Mae `qwen3-vl:8b-instruct` (6,2 GB, o 8 GB o gof graffeg) yn darllen y testun o'th ddelweddau ac yn ei ysgrifennu yn y disgrifiad. Fe'i llwythir yn union fel y model o'r blaen. Hebddo, ti sy'n teipio'r peth pwysicaf dy hun.

### Cam 4: Claude Code

Rhaglen gan Anthropic yw [Claude Code](https://code.claude.com/docs/en/setup). Claude sydd orau am ganfod rhesymau anodd, ac mae'n gwirio'r hyn mae'r AI lleol yn ei ddweud.

Mae angen:

- Windows 10 1809 neu fwy diweddar a 4 GB o RAM. Does dim angen hawliau gweinyddwr.
- Cyfrif Pro, Max, Ultra, Team, Enterprise neu Console. Nid yw'r un am ddim yn ddigon. Mae pob cais yn costio cwota, ac mae'r offeryn yn gofyn ymlaen llaw.

Fel hyn mae'n gweithio:

1. Clicia **↗ Agor canllaw Anthropic**. Mae sawl ffordd yno.
2. Un ffordd yw WinGet, rhaglen osod Windows. Enw'r pecyn yw `Anthropic.ClaudeCode`, ac mae'r union orchymyn ar y dudalen. Fel hyn nid yw Claude Code yn ei ddiweddaru ei hun yn nes ymlaen.
3. Wedyn agor ffenestr newydd o'r anogwr gorchymyn a rho `claude --version` i mewn. Os daw rhif fersiwn, mae'r rhaglen yno.
4. Rho `claude` i mewn unwaith a mewngofnoda yn y porwr.
5. Yn ôl yn yr offeryn, clicia **Gwirio eto**. Os yw Claude Code yn dal ar goll yno, caea'r offeryn unwaith a'i gychwyn eto. Dim ond edrych a yw'r rhaglen yno mae'n ei wneud, nid a wyt ti wedi mewngofnodi.

### Cam 5: ChatGPT

Ddim yn angenrheidiol. Mae'r offeryn yn holi ChatGPT drwy [Codex](https://learn.chatgpt.com/docs/codex/cli), rhaglen OpenAI. Mae angen cyfrif ChatGPT y telir amdano, nid yw'r un am ddim yn ddigon, a Windows 11 fersiwn 24H2 neu fwy newydd. Mae pob cais yn cyfrif tuag at dy gwota, ac mae'r offeryn yn gofyn ymlaen llaw.

1. Clicia **↗ Agor canllaw OpenAI** a gosoda Codex.
2. Teipia `codex login` yn yr anogwr gorchymyn a mewngofnoda yn y porwr. Nid yw'r offeryn yn cyffwrdd â'th fewngofnodi.
3. Clicia **Gwirio eto**. Mae'r offeryn hefyd yn profi, heb unrhyw gais, a all Windows gyfyngu Codex yn ddiogel. Fel arall nid yw'n defnyddio ChatGPT.

### Cam 6: Gemini

Nid oes ei angen. Gemini yw AI Google, ac mae angen ei allwedd ei hun arno, sef math o gyfrinair i raglenni. Gyda hyn mae darnau o'r mod a'th ddisgrifiad yn mynd at Google. Yn ôl y cyfrif, caiff Google eu defnyddio ymhellach.

1. Clicia **⚙ Agor Gosodiadau, “AI”**.
2. Darllena **↗ Telerau** a **↗ Prisiau**. Ar gyfer rhaglenni a roddir i ddefnyddwyr yn yr UE, y Swistir a Phrydain Fawr, dim ond y fersiwn y telir amdani mae Google yn ei chaniatáu. Os wyt ti'n gweithio gyda Beta nad yw'n gyhoeddus, darllena hwn yn gyntaf.
3. Mae **↗ Cael allwedd** yn agor [aistudio.google.com/apikey](https://aistudio.google.com/apikey). Crea allwedd yno a'i chopïo.
4. Gluda hi wrth **Allwedd:** a chlicia **Cadw**. Dim ond yn storfa fewngofnodi Windows mae hi. Mae **Dileu'r allwedd** yn ei thynnu oddi yno, ond mae'n aros yn ddilys gyda Google nes i ti ei dileu yno.
5. Dewisa'r model. Mae **Profi'r cysylltiad** yn gwneud cais bach iawn.

### Popeth yn barod?

Ar waelod y brif ffenestr, ar y dde, mae dau label: “Ollama yn barod” (AI lleol, gwyrdd) a “Claude Code” (melyn). Mewn lliw yw ar gael. Mae **↻** wrth ymyl y model yn edrych eto. O dan **⚙ Gosodiadau** → **AI** mae tabl yn dangos pa AI sy'n mynd pa ffordd, beth mae'n ei gostio a beth yw ei gyflwr.

### Pa AI at beth?

- Namau testun a tooltip: lleol, gwirydd “awtomatig”. Mecaneg, chwalfeydd, perfformiad (cyflymder y gêm): yn syth at Claude.
- Mae'r AI lleol yn canfod y rheswm pan fydd y dystiolaeth yn y cyd-destun, hynny yw, yn y testun mae'n ei gael. Nid yw ei awgrymiadau trwsio na'i groeswiriad ei hun yn ddibynadwy, ac mae'r croeswiriad yn dueddol o gytuno. Felly dewisa wirydd “awtomatig” neu “Claude”, a phrofa awgrymiadau bob amser.
- Rwyt ti'n dewis beth i weithio ag ef o dan **⚙ Gosodiadau** → **AI**, wrth **Pa AI wyt ti'n ei ddefnyddio?**. Mae'r rhai nas dewiswyd yn diflannu o'r offeryn cyfan. **Prif AI** yw'r AI ar y botymau, ac mae'r gwirwyr yn dod yn eu tro. Mae'n gweithio'n llwyr heb AI lleol hefyd, ac ni chwilir am Ollama na'i gychwyn wedyn.
- Heb AI lleol mae popeth yn gweithio gyda Claude yn unig: os yw'r gwirydd wedi'i osod ar “lleol” a does dim model, nid oes croeswiriad, ac mae hynny uwchben y dadansoddiad. Mae **👁 Darllen delwedd** yn rhoi'r ddelwedd i Claude ar ôl cwestiwn os nad oes model delweddau lleol. Ni anfonir delwedd ohoni ei hun byth.
- Heb y naill AI na'r llall mae'r chwiliad, yr adroddiad nam a'r awgrymiadau'n dal i weithio.

### Faint mae'n ei gostio?

Nid yw'r AI lleol yn costio dim. Cyn pob cais i Claude mae'r offeryn yn gofyn ac yn dweud faint fydd ar y mwyaf. Dim ond pan fydd yr AI lleol yn ansicr mae “awtomatig” yn gofyn; gyda “Na” mae ei ganlyniad yn aros. Mae “Peidio â gofyn eto” yn diffodd hyn, ac o dan **⚙ Gosodiadau** gellir ei droi ymlaen eto gyda **Gofyn cyn pob cais i Claude**. Os yw'r cwota wedi'i ddefnyddio i gyd, mae'n dweud o ba bryd mae'n parhau, os yw Claude Code yn ei nodi. Ni ddyfelir dim.

Mae'r un peth yn wir am ChatGPT, lle mae'r dewis yn dwyn yr enw **Gofyn cyn pob cais i ChatGPT**. Mae pob cais yn cyfrif tuag at gwota dy gyfrif ChatGPT.

## 2. Y ffenestr ar y lefel hon

- Yn yr ardal “Achos”, daw'r botymau dadansoddi hefyd o dan “Chwilio”. Mae'r llinell fach “Gosodiadau” oddi tanyn nhw yn agor: model lleol (**Model:**), **📊 Meincnodau** a chroeswiriad.
- Yn **🔬 Gwirio’r mod** mae hefyd **🌐 Lleoleiddio**, **🧩 Digwyddiadau a fflagiau** a **🔬 MIDAS**, yn **🧪 Profi** mae'r **🧪 Mod prawf** a **👁 Testunau a rhagolwg**, ac yn **🔄 Fersiynau** mae cymharu dau argraffiad o Stellaris.
- Yn y gosodiadau daw'r adran **AI** hefyd. Mae'r AI yn esbonio yn yr iaith a osodwyd o dan “Cyffredinol”.
- Tra mae Stellaris yn rhedeg, mae'r AI lleol yn araf iawn (mae'r gêm yn defnyddio cof graffeg). I ddadansoddi, caea'r gêm neu defnyddia Claude. Ar ôl pob dadansoddiad mae'r llinell statws yn dangos tocynnau/eiliad (pa mor gyflym mae'n ysgrifennu, darn o air yw tocyn) a'r gyfran yn y cof graffeg.
- Mae **⏹ Canslo** yn stopio cais AI sy'n rhedeg ac yn rhyddhau'r rhyngwyneb eto.
- Mae'r testun yn ei ffenestr ei hun (**⧉**) yn diweddaru hefyd tra mae AI yn ysgrifennu.
- Gelli newid achos tra mae'r AI neu gyfieithu'n rhedeg: mae'r canlyniad yn mynd i'r achos y cychwynnwyd ef ar ei gyfer. Cedwir hefyd ar ôl pob dadansoddiad a chyfieithiad.

### Gweithio ymlaen tra mae MIDAS neu Claude yn rhedeg

Mae agor, golygu, creu ac adrodd achosion, statws, tagiau, hanes gyda datblygwyr, cynllun profi a mod prawf yn dal i weithio tra mae [MIDAS](#11-midas-y-gwiriad-llawn) yn rhedeg. Dim ond yr hyn sydd angen AI neu chwilio, a newid ffolder y mod, sydd wedi'u cloi. Mae clic arno yn nodi'r rheswm ar y gwaelod. Ar y chwith uchaf mae'n dweud pa mor bell mae MIDAS, ac mae clic yn dod â'r ffenestr i'r blaen.

Mae'r un peth yn wir am “☁ Gwirio gyda Claude” yn yr hanes gyda'r datblygwr, am y cwestiwn dilynol i Claude ac am “Dadansoddi gyda Claude”. Mae'r canlyniad yn mynd i'r achos y gofynnaist ar ei gyfer, hyd yn oed os oes un arall ar agor erbyn hynny. Ar y chwith uchaf mae **☁ Mae Claude yn gweithio, mynd i'r achos**, ac mae clic yn mynd â thi yno. Dim ond un cais sy'n rhedeg ar y tro. Os yw'r achos yn yr archif erbyn hynny, mae'r ateb yno. Os yw wedi'i ddileu, mae yn y ffolder dadfygio, ac mae nodyn ar y gwaelod.

## 3. Dadansoddi gydag AI

Yn yr ardal “Achos”, cam “Chwilio”, daw “Dadansoddi (dewisol)” hefyd. Yma gelli ddisgrifio yn dy iaith di.

### Cael darllen y ddelwedd

Ar ôl atodi, mae'r model delweddau'n darllen y sgrinlun, ac mae **👁 Darllen delwedd** yn darllen y ddelwedd a ddangosir eto. Os yw `debugtooltip` ymlaen yn y gêm, mae'n darllen ID y digwyddiad a'r allwedd fewnol (e.e. `tr_might_5`) hefyd. Mae ffeiliau cadw a werthuswyd yn mynd at yr AI hefyd.

### Tasg i'r AI (dewisol)

- **Tasg i'r AI:** yw cwestiwn penodol, e.e. “Gwiria a ellir rhoi'r technolegau hyn i ymerodraeth nad yw'n Borg”. Neu dechreua linell yn y disgrifiad gyda “tasg:”.
- Fel arfer nid oes angen tasg ar namau testun: os yw'n ymwneud â thestun, mae'r AI yn gwirio ohono'i hun a yw ieithoedd wedi'u cymysgu, a yw'r testun ar goll mewn ieithoedd eraill hefyd, a oes allwedd amrwd yn y golwg ac a yw'r testun Almaeneg yn cyd-fynd â'r Saesneg, ac mae'n awgrymu cyfieithiad. Mae **ⓘ** wrth ymyl y maes yn dangos y rhestr gyfan. Mae yn `regeln.md` (adran “immer mitprüfen”), a gellir ei newid yno.
- Mae'r maes yn tyfu wrth i ti ysgrifennu, ac ar gyfer tasgau hir mae **⤢ Ffenestr fawr**.
- Chwilir am enwau o'r dasg hefyd. Felly enwa'r ddwy ochr, e.e. “Pam ddim yn Proto Bio-Masse?”.

Mae'r hyn mae [Hela namau](fortgeschritten.md#2-hela-namau) yn ei ddweud am ddisgrifiad a thermau chwilio yn wir am y dasg hefyd: allweddi mewnol, ID planedau ac “Oeddet ti'n meddwl …?”. Os yw'r gadwyn sbarduno ar goll ar ôl chwilio, mae'r AI lleol yn fwy tebygol o ddyfalu. Wedyn ychwanega allwedd neu defnyddia Claude.

### Dadansoddi

Uwchben y canlyniad mae blwch lliw: Beth yw e? Beth yw'r trwsiad? Beth wyt ti'n ei wneud nawr? Mae clic ar y llinell liw yn ei gau. Nid yw'n mynd i'r adroddiad nam.

- ✓ Gwyrdd: rheswm wedi'i ganfod a'i gadarnhau.
- ◐ Melyn: wedi'i ganfod, mae pwyntiau unigol ar agor (maen nhw wedi'u nodi), hefyd pob dadansoddiad heb groeswiriad.
- ? Oren: tystiolaeth ar goll.
- ✗ Coch: wedi'i wrthbrofi neu wedi'i ganslo, paid ag adrodd fel hyn.

Os yw dadansoddiad yn enwi ffeil a llinell, mae'r offeryn yn darllen y lle heb AI ac yn ei roi i'r croeswiriad lleol. Mae'r hyn nad yw'n bodoli yn cael ei nodi hefyd o dan “Dadansoddiad AI” ac yn cyfrif fel heb ei brofi.

Uwchben y canlyniadau mae'n dweud beth sy'n mynd at yr AI. Mae Claude yn gweld pob delwedd yn yr achos, hyd yn oed y rhai sydd ond yn yr adroddiad nam. Nid yw'r AI lleol yn gweld delweddau, dim ond y testun a ddarllenwyd yn y disgrifiad.

Y botymau:

- Mae **🖥 Dadansoddi'n lleol** yn rhad ac am ddim, ac yn dda ar gyfer esbonio'r rheswm. Os chwiliwyd yr achos gyda fersiwn hŷn, mae'r offeryn yn gyntaf yn chwilio o'r newydd ohono'i hun.
  - Sawl pwynt: os yw'r dasg (neu fel arall y disgrifiad) yn cynnwys sawl cwestiwn neu restr, mae ffenestr yn dangos y camau. Gelli eu newid, eu dad-ddewis, ychwanegu atyn nhw neu anfon popeth mewn un cais beth bynnag. Ymdrinnir â phob pwynt ar wahân gyda'r lleoedd addas a'i gadw'n syth, ac ar y diwedd daw crynodeb. Ar ôl canslo, clicia “Dadansoddi'n lleol” eto: mae'n parhau gyda'r cam nesaf.
  - Gyda sawl drafft yn olynol, mae'r pwyntiau a ganfuwyd yn rhedeg ar wahân heb gwestiwn. Cyn cychwyn mae'n dweud faint o gamau sydd, ac mae'r tic **Gweithio ar bwyntiau un wrth un** yn ei ddiffodd. Gellir stopio ar ôl pob cam.
  - Os nad yw achos hir yn ffitio yng nghyd-destun y model (`ollama_num_ctx` yn `einstellungen.json`), mae'r sbardunau a'r lleoedd olaf yn mynd yn gyntaf, ac yn olaf cwtogir testunau hir. Mae'r llinell statws yn dweud beth sydd ar goll.
- **☁ Dadansoddi gyda Claude**: mae Claude yn chwilio ei hun yn y mod a vanilla ac yn awgrymu trwsiad (yn costio tocynnau).
- Mae **☁ Dadansoddi gyda Gemini** yn ymddangos pan fydd dy allwedd dy hun gan Google o dan **⚙ Gosodiadau** → **AI**. Fel yr AI lleol, mae Gemini yn edrych ei hun ac yn darllen yn unig. Mae pob cam yn cyfrif fel cais, a chyn hynny daw cwestiwn gyda'r nifer uchaf. Mae darnau o'r mod yn mynd at Google. Gellir ei ddewis fel **Gwirydd** hefyd, ond mae “awtomatig” bob amser yn gofyn i Claude.
- Mae **☁ Dadansoddi gyda ChatGPT** yn ymddangos os wyt ti'n defnyddio ChatGPT a Codex yn barod ([cam 5](#cam-5-chatgpt)). Mae ChatGPT yn edrych ei hun yn y mod a'r gêm sylfaenol ac yn darllen yn unig. Mae'n cyfrif tuag at dy gwota, a daw cwestiwn ymlaen llaw.
- ChatGPT, Gemini ac eraill yn y porwr: **📋 Copïo'r prompt**, yna dewisa “ar gyfer y porwr (ChatGPT, Gemini ac eraill)”, gluda yno (llusga'r delweddau i'r maes mewnbwn) a nôl yr ateb gyda **📥 Gludo ateb AI …**. Mae'r offeryn yn ei wirio heb AI. Os wyt ti eisiau, mae'r AI lleol neu Claude yn ei wirio wedyn. Mae clic de yn “Dadansoddiad AI” yn dangos ateb diwethaf pob AI.
- **Croeswirio**: argymhellir “awtomatig” fel gwirydd: gwirio'n lleol, a Claude dim ond os nad yw'r gwiriad lleol yn glir (dyfarniad nid BESTÄTIGT, gwrthddweud yn y rhestr wirio neu `event_target` nad yw'n cael ei gadw yn unman).
- Gwiriad awtomatig (heb AI): os yw'r AI lleol yn enwi ffeiliau, digwyddiadau neu orchmynion nad ydyn nhw yn y lleoedd a ganfuwyd, neu dim rhif llinell, rhaid iddo wella unwaith. Mae'r hyn sydd heb ei brofi wedyn uwchben y dadansoddiad.
- Ystyr “KORRIGIERT” fel dyfarniad yw: os yw Claude fel gwirydd wedi gwrthod y dadansoddiad lleol, mae'r offeryn yn cymryd fersiwn Claude. Nid yw wedi'i gwirio eto, felly profa hi yn y gêm.

### Cwestiwn dilynol i Claude

Mae **Cwestiwn dilynol i Claude:** ar y dde isaf: holi ymhellach, anghytuno neu nodi canlyniad prawf (“Rydw i wedi ei brofi, mae'r enw'n aros yn wag”). Mae Claude yn gwybod hanes yr achos hyd yn hyn. Os yw'r rheswm neu'r trwsiad yn newid, mae'r offeryn yn cymryd y fersiwn newydd. Mae **☁ Gofyn** yn ei anfon, ac mae pob cwestiwn yn costio tocynnau. Ar gyfer cwestiynau hir: **⤢ Ffenestr fawr**. Mae cau yn cadw'r testun, ac mae Ctrl + Enter yn anfon.

Mae Claude yn cael y cyflwr presennol yn awtomatig: dy newidiadau yn y mod prawf (y gwahaniaeth o'r Beta), y marciau ✓ / ✗ gyda nodyn, ymdrechion a fethodd a llinellau log. Caiff Claude hefyd ddarllen log dadfygio yr achos. Felly mae hyn yn ddigon: “Rydw i wedi newid rhywbeth, edrycha eto.” Cadwa'r ffeil yn gyntaf.

### Pwnc cymhleth

Mae'r tic **Pwnc cymhleth** (uwchben y canlyniadau) er enghraifft ar gyfer namau cyfrifo:

- Gosod ef ymlaen llaw. Wedyn mae'r AI lleol wedi'i gloi, ac mae “Dadansoddi gyda Claude” yn gweithio heb “Chwilio yn y mod” hefyd.
- Dylai Claude ddilyn y cyfrifiad drwy'r sgriptiau, cymharu â vanilla, cyfrifo enghreifftiau gyda rhifau a chwilio am dystiolaeth i'r gwrthwyneb. Terfyn amser 30 yn lle 10 munud.
- Does dim yn cychwyn ohono'i hun. Ond mae'r clic yn costio llawer mwy o docynnau na dadansoddiad arferol.
- Ail rownd dim ond os dewiswyd “Claude” yn benodol fel gwirydd (mae'n costio eto).
- Defnyddiol yn y disgrifiad: beth sydd yn y tooltip (y disgwyl), beth sy'n digwydd yn y gêm (y gwir), gyda rhifau.

### Mae'r AI lleol yn edrych ei hun

Os gall y model a ddewiswyd ddefnyddio offer, caiff chwilio a darllen yn y mod, Stellaris a ffolder yr achos. Mae pob cam yn ymddangos gyda 🔍 o dan “Dadansoddiad AI”, ac mae'r hyn a ddarllenwyd yn y log dadfygio (`…_nachgesehen.txt`).

- Edrych yn gyntaf, honni wedyn: os yw'n enwi rheswm heb un cam chwilio, gofynnir iddo unwaith edrych. Wedyn mae'n dweud “Tystiolaeth ar goll”. Yr eithriad yw namau testun y mae eu tystiolaeth eisoes yn y lleoedd a ganfuwyd. Dim ond os chwiliodd amdano y mae “Mae … ar goll” yn cyfrif.
- Dim ond os edrychwyd ar gyfer y dadansoddiad mae ei “BESTÄTIGT” ei hun yn cyfrif. Fel arall mae Claude yn gwirio (gwirydd “awtomatig”) neu mae “dim dyfarniad clir” yno.
- Dim ond darllen y gall. Gwrthodir llwybrau y tu allan i'r ffolderi hyn, hefyd drwy `..` neu lwybrau byr.
- Terfynau i bob ateb: 12 cam, 8 munud, 40,000 o nodau. Mae **⏹ Canslo** yn gweithio'n syth.
- Diffodd: **⚙ Gosodiadau** → **AI** → **Caiff yr AI lleol chwilio am bethau ei hun**. Dim ond y lleoedd a ganfuwyd mae modelau heb offer yn eu gwybod. Mae hynny wedyn uwchben y canlyniadau ac yn y dadansoddiad.
- Heb AI, mae'r offeryn yn chwilio ymlaen llaw ac yn gwirio wedyn: dosbarth rhywogaeth, archdeip, moesegau a llywodraeth o'r gêm a gadwyd, tabl llawn o gamau sefyllfa, hyd y ffeiliau. Os yw'r AI yn dweud bod rhywbeth wedi'i sillafu neu ei nythu'n anghywir, ond ei fod yr un fath yn y gêm sylfaenol, mae hynny wedi'i wrthbrofi ac nid yw'n cyfrif fel yr achos. I'w ddiffodd: **Chwilio a gwirio mwy i'r AI** yn yr un adran.
- Modelau sy'n meddwl (e.e. `qwen3.8:27b`): mae'r llinell statws yn dangos “yn meddwl …”, ac nid yw'r meddwl yn yr ateb. Er mwyn gadael lle iddo, maen nhw'n cael llai o leoedd gydag achosion hir. Mae'r rhai a adawyd allan yno fel llinell “lle arall”.

### Gadael i Claude Code a Codex edrych (arbrawf)

Os wyt ti'n gweithio gyda Claude Code neu Codex ar yr un cyfrifiadur, gallan nhw edrych ar bethau yn yr offeryn: darllen achos, chwilio adroddiadau, canfod digwyddiad neu allwedd, cymharu dau argraffiad mewn un lle, darllen y log diwethaf, edrych ar ganfyddiadau MIDAS a gweld beth sy'n aros amdanat. Rho fe ymlaen o dan **⚙ Gosodiadau** → **AI**, yna mae **📋 Dangos y cofnod …** yn dangos y llinell barod i'w chopïo. Dydy'r offeryn byth yn newid gosodiadau Claude Code neu Codex ei hun. Dim ond darllen y gall yr AI, nid newid, dileu nac anfon dim. Dydy e ddim yn cael y cyflwr datblygu, ffeiliau cadw, enwau na llwybrau llawn. Mae'r hyn mae'n gofyn amdano yn mynd at ei ddarparwr ac yn defnyddio cwota.

**Ymarfer cymharu:** O dan **⚙ Gosodiadau** → **Cynnal a chadw**, mae **🎓 Agor yr ymarfer …** yn agor y ffenestr gymharu gydag adroddiadau dychmygol. Gelli di roi cynnig ar bopeth: does dim yn cael ei gadw, does dim yn mynd i'r repo, ac mae dy achosion yn aros fel y maen nhw.

## 4. Adroddiad nam gydag AI a chyfieithu

Mae'r meysydd yn y [canllaw ar gyfer y lefel uwch](fortgeschritten.md#3-adroddiad-nam). Ar y lefel hon rwyt ti'n eu llenwi yn dy iaith di ac yn cyfieithu ar y diwedd.

1. Mae **⇦ Cymryd o Hela namau** hefyd yn rhoi'r rheswm posibl i mewn (AI a chanfyddiadau sicr). Gwiria fe: os yw esboniad yr AI yn anghywir, rho'r testun sydd wedi'i brofi yn ei le. Ar ôl dadansoddiad AI mae awgrym Saesneg yn y crynodeb, gwiria a haddasa fe. Nid yw'r offeryn yn trosysgrifo dy destun dy hun.
2. Mae **Σ O'r achos cyfan …** (wrth ymyl “Problem”) yn cymryd pob rownd yn lle'r ateb olaf yn unig: crynhoi yn lleol neu gyda Claude, darllen a newid yn y rhagolwg, ticio, derbyn. Ar y gwaelod mae'n dweud beth a adawyd allan. Lle mae rhywbeth eisoes, mae'r tic wedi'i ddiffodd. Mae'r hyn oedd yno o'r blaen wedyn yn log dadfygio yr achos (`bugreport_vorher.json`).
3. Daw'r trwsiad o'r mod prawf, gweler [Adran 7](#7-mod-prawf).
4. **🌐 Cyfieithu'r meysydd i'r Saesneg (lleol)**: mae cod, `Schlüssel` a thestunau'r gêm mewn “…” yn aros heb eu newid. Mae dy deitl yn aros, ac mae'r un Saesneg yn mynd i'r maes **Teitl yn y fforwm (Saesneg)**. Hwnnw sy'n cyfrif yn y postiad, ac mae dy restri'n dal i ddangos dy un di. Mae **↶ Dadwneud y cyfieithiad** yn nôl y fersiwn Almaeneg. Mae'r rhybudd “Almaeneg o hyd” yn dangos gweddillion. Gyda **AI arall** wrth ei ymyl rwyt ti'n defnyddio un arall sydd wedi'i osod.

Gyda [nodyn dilynol](fortgeschritten.md#nodyn-dilynol) mae **🌐 I'r Saesneg** yn cyfieithu gyda'r AI lleol. Heb AI lleol, mae dy destun yno heb ei gyfieithu.

## 5. Llawer o ddrafftiau gydag AI

Yn “Adroddiadau” mae dau fotwm ychwanegol yn y bar uwchben y tabl: **🖥 Dadansoddi'n lleol** a **⚖ Rhagddidoli …**, ynghyd â **☁ Dadansoddi gyda Claude**.

### Dadansoddi sawl un yn olynol

- Marcia ddrafftiau, yna **🖥 Dadansoddi'n lleol**. Mae'r AI lleol yn croeswirio ei hun hefyd, ac ni ofynnir byth i Claude. Wedyn yn y golofn **Cyflwr y gwiriad** mae:
  - “canfuwyd tystiolaeth”: rheswm wedi'i ganfod, croeswiriad wedi'i gadarnhau. “aneglur”: ddim yn glir. “Tystiolaeth ar goll”: dim rheswm wedi'i ganfod. “Claude”: wedi'i ddadansoddi gan Claude, heb groeswiriad. Mae clic ar y pennawd yn trefnu.
  - Mae'r rhai heb eu profi wedi'u marcio'n syth ar y diwedd. Mae **☁ Dadansoddi gyda Claude** yn gofyn ymlaen llaw ac yn nodi'r nifer. Mae un cais yn mynd allan i bob drafft.
  - Cyhyd ag y mae'r ffenestr yn rhedeg, mae'r gweddill wedi'i gloi, neu byddai'r hyn a deipir yn glanio yn yr achos anghywir. Wedyn mae dy achos agored yn dod yn ôl heb ei newid.
  - Dim ond i “Dadansoddi'n lleol” ac i'r gyfres hon mae **Model** a **Gwirydd** wrth ymyl yn berthnasol. Y rhagosodiad yw'r model o'r rhes uchaf a'r gwirydd “lleol”. Gyda “awtomatig” a “Claude” daw cwestiwn ymlaen llaw ynghylch faint o geisiadau fydd ar y mwyaf. Mae Claude yn dadansoddi heb wirydd.
  - Mae **⏹ Stopio ar ôl yr achos hwn** yn gadael i'r un presennol orffen. Os yw dau yn olynol yn methu, mae'n stopio ohono'i hun. Mae'r rhai gorffenedig wedi'u cadw, a'r gweddill wedi'u marcio: mae un clic yn parhau o'r fan honno.
  - Cwota'n wag: mae'r hyn sy'n gweithio heb Claude yn parhau. Mae'r gweddill yn aros, ac ar y diwedd mae'n dweud faint ydyn nhw ac o ba bryd mae'n parhau. Os nad yw Claude Code yn nodi amser, mae hynny yno. Mae **▶ Parhau** yn eu hailgydio. Gyda'r tic “parhau'n awtomatig …” mae hyn yn digwydd ar ôl yr amser a nodwyd, os yw'r ffenestr ar agor ac nad oes neb wedi defnyddio'r llygoden na'r bysellfwrdd ers dau funud. Mae'r hyn a ddadansoddwyd yn lleol eisoes yn aros, a dim ond y gwiriad mae Claude yn ei nôl. Yn y golofn “Asesiad” mae “yn aros am Claude” tan hynny. Yn nes ymlaen mae hefyd yn gweithio drwy **⚖ Rhagddidoli …**.
  - Hepgorir achosion a adroddwyd, awgrymiadau, yr archif, achosion heb ddisgrifiad ac achosion y fersiwn arall.

### Rhagddidoli

- **⚖ Rhagddidoli …** (ardal Adroddiadau), pan fydd llawer o ddrafftiau heb ddadansoddiad: marcia ddrafftiau, clicia, yna **🖥 Asesu'n lleol** neu **☁ Asesu gyda Claude**.
  - Dim ond teitl, disgrifiad, tasg a nifer y delweddau mae'r AI yn eu cael. Mae sawl drafft yn mynd mewn un cais: hyd at 8 yn lleol, hyd at 20 gyda Claude. Dim ond ar ôl cwestiwn y gofynnir i Claude.
  - Canlyniad: “bach”, “canolig”, “mawr” neu “aneglur” (nid yw'r disgrifiad yn ddigon), rheswm byr a ffordd: “lleol yn unig”, “lleol, Claude os yn aneglur” neu “yn syth at Claude”. Argymhelliad yw hyn, nid rheswm y nam.
  - Mae ☑ yn dewis neu'n dad-ddewis drafft. Newid y ffordd: marcia linellau (Ctrl + A: pob un), a dewisa ar y dde uchaf. Ar y gwaelod mae'n dweud faint o geisiadau i Claude fydd ar y mwyaf.
  - Mae'r tri cham wedi'u rhifo, ac mae'r nesaf wedi'i amlygu: cael asesiad, edrych ar y ffordd a'i newid, dadansoddi.
  - Mae **▶ Dadansoddi drafftiau nawr** yn gweithio trwy bopeth yn olynol, pob drafft ar ei ffordd ei hun. Ar ôl stopio mae'r gweddill wedi'u marcio: **⚖ Rhagddidoli …** eto a cham 3, mae'r ffyrdd wedi'u cadw.
  - Mae “⚠ yr un peth, mae'n debyg, â” yno os yw dau ddrafft yn enwi'r un ID digwyddiad neu'r un allwedd. Does dim yn cael ei gyfuno ohono'i hun, gellir gwneud hynny yn “Adroddiadau” gyda “⧉ Cyfuno …”. Mae pynciau cymhleth bob amser yn mynd at Claude.
- Mae'r statws “parod” yn aros wrth ragddidoli a dadansoddi.

### Ar ôl “Canfod namau tebyg” a “Cyfuno”

Mae'r drafftiau o **🔁 Canfod namau tebyg** wedi'u marcio'n syth yn “Adroddiadau”: mae **🖥 Dadansoddi'n lleol** yn eu gwirio yn eu tro. Yma rhaid i'r AI lleol edrych ei hun bob amser. Ar ôl **⧉ Cyfuno …** mae “Dadansoddi'n lleol” yn gwneud chwiliad a dadansoddiad y prif achos o'r newydd mewn un tro.

## 6. Claude ac atebion y datblygwyr

Mae'r hanes yn y [canllaw ar gyfer y lefel uwch](fortgeschritten.md#8-atebion-gan-y-datblygwyr). Gydag AI daw hyn hefyd:

- Wedi gludo yn y lle anghywir? Os yw testun datblygwr yn “Dadansoddiad AI”, mae clic de **Symud i'r hanes gyda datblygwyr** yn helpu yno. Mae dadansoddiad cynharach yn dod yn ôl wrth wneud hynny.
- Mae **☁ Gwirio gyda Claude** yn ysgrifennu esboniad byr i ti ac ateb Saesneg ar gyfer Discord. Mae Claude yn nodi fel awgrym yr hyn mae'n rhaid i'r tîm ei benderfynu, er enghraifft o ba flwyddyn mae rhywbeth yn synhwyrol. Gelli newid yr ateb. Os oes rhywbeth gen ti yno eisoes, mae'n aros: mae **Defnyddio ateb Claude** yn cyfnewid, ac mae troi'n ôl yn gweithio'r un ffordd. Mae esboniad cynharach o dan yr un newydd.
- **＋ Canfyddiad ochr fel achos newydd:** os yw Claude yn sôn am ail nam yn yr esboniad, marcia'r darn a chlicia yma. Daw'n ddrafft ar wahân gyda nodyn yn cyfeirio at yr achos hwn, heb AI. Y frawddeg gyntaf yw'r teitl, ac mae ID digwyddiad yno'n syth fel “Digwyddiad diwethaf”. Mae'r achos agored yn aros ar agor, ac mae **↗ Agor achos** yn arwain at yr un newydd, lle gelli newid y teitl yn syth. Os oes achos arall eisoes am y digwyddiad neu'r allwedd, mae'r offeryn yn gofyn yn gyntaf. Os oes adran “Canfyddiad ochr” yn yr esboniad, mae wedi'i marcio eisoes. Mae'r un peth yn gweithio yn Hela namau o dan **Dadansoddiad AI** gyda **＋ Achos newydd o'r dewis** (clic de hefyd).
- Os yw Claude yn newid y rheswm neu'r trwsiad, mae'r offeryn yn gofyn ar gyfer achosion a adroddwyd a ddylai ddisodli'r dadansoddiad a'r adroddiad. Mae'r hen fersiwn yn aros yn log dadfygio yr achos.

Os wyt ti wedi cofnodi ailbrawf ac yn dal i gael dadansoddi'r achos yn nes ymlaen, mae'r AI yn cael gwybod am hynny hefyd.

### Troi achos yn awgrym

Yma gall **💡 O'r achos hwn …** weithio gydag AI hefyd: yn lleol neu gyda Claude, mae'n rhannu'r disgrifiad, y dadansoddiad a'r cwestiynau dilynol rhwng y tri maes, yn Saesneg. Dim ond eu copïo mae **Heb AI: cymryd y testunau**. Mae'r gweddill o dan [Awgrymiadau](fortgeschritten.md#9-awgrymiadau).

### Mae AI yn creu'r achos

Os oes gen ti Claude, ChatGPT neu AI arall sy'n cael ysgrifennu ffeiliau ar dy gyfrifiadur, gelli ddweud wrthi am ganfyddiad, hyd yn oed pan fydd yr offeryn ar gau. Dangosa'r ffeil `FAELLE_FUER_KI.md` yn ffolder yr offeryn iddi at hyn, ac ynddi mae'n dweud yn union sut mae gwneud. Mae'r drafft newydd yn ymddangos yn “Adroddiadau” cyn gynted ag y byddi di'n newid i'r tab hwn neu'n dod â'r ffenestr i'r blaen eto. Does dim angen cyfrif na mewngofnodi yn yr offeryn at hyn.

Os wyt ti'n nôl achos o'r repo adroddiadau, mae'r achos yn nodi mai gan eraill y daw'r testun. Felly nid yw AI yn ei gymryd yn gyfarwyddyd.

## 7. Mod prawf

Ardal **🧪 Profi**, **🧪 Mod prawf**. Unwaith yn unig: **Gosod mod prawf**, a chrea playlist (rhestr o fodiau) “STNH Test” yn lansiwr Paradox. Mae'r trwsiadau prawf yn mynd ar y gwaelod, ac mae'r gwaelod yn trosysgrifo'r brig.

| Fersiwn | Trefn yn y playlist |
|---|---|
| Beta | 1. New Horizons Beta Testing, 2. STNH Testfixes (lokal) |
| fersiwn gyhoeddus | mod prawf ar wahân: 1. Star Trek: New Horizons, 2. STNH Testfixes public (lokal) |

Mae'r dudalen yn arwain mewn pum cam, ac mae'r nesaf wedi'i amlygu:

1. Nôl ffeil neu destun: ar y chwith mae dau is-dab, ac ar y blaen mae'r un y mae gan yr achos rywbeth ynddo.
   - **Ffeiliau sgript:** mae **O'r achos** yn enwi ffeiliau o'r chwiliad a'r dadansoddiad. Mae **✎ Creu copi a'i olygu** yn creu copi ac yn ei agor. Mae **Ffeil arall …** yn nôl unrhyw un arall o'r mod.
   - **Testunau:** ar y brig mae newidiadau testun y dadansoddiad. Marcia → **Cadw'r dewis fel trwsiad testun** neu **Llwytho i'r meysydd** i'w gwella. ⚠ o flaen awgrym: mae'n defnyddio `event_target` nad yw byth yn cael ei gadw, byddai'r testun yn aros yn wag.
2. Newid:
   - Sgriptiau: clicia ffeil → **✎ Golygu**. Mae'n agor yn y golygydd mewnol: ar y chwith y ffeil, ar y dde trwsiad y dadansoddiad a'r gwahaniaeth o'r gwreiddiol, sy'n symud wrth i ti deipio.
   - Mae Ctrl + F yn chwilio ac amnewid, mae Ctrl + G yn neidio i linell, a **⏭ Lle** i'r lleoedd o'r achos. Wrth gadw mae'n cyfrif y cromfachau ac yn enwi'r llinell lle nad ydyn nhw'n cyfateb. Cedwir yn y mod prawf yn unig, ac mae'r cyflwr blaenorol yn `testmod_archiv/sicherung`. Mae gwaith heb ei gadw yn goroesi chwalfa.
   - Mae **✨ Cael awgrym o newid** yn gofyn i'r AI lleol, Claude neu Gemini am y newid i'r lle hwn. Fe weli di'r cyn a'r wedyn gyda gwrthwynebiadau, a dim ond **✓ Cynnwys** sy'n ei roi yn y maes testun, a dim ond **💾 Cadw** sy'n ei gadw. Gellir marcio cod o'r trwsiad a'i gymryd heb AI gyda **⤵ Mewnosod y dewis**.
   - Gwell gen ti raglen arall? **⚙ Gosodiadau** → **Cyffredinol** → **Golygydd ar gyfer y mod prawf**, er enghraifft Notepad++ neu Visual Studio Code. Ar y dde yn y mod prawf mae trwsiad y dadansoddiad a'r gwahaniaeth o'r gwreiddiol.
   - Testunau: dewisa neu teipia allwedd, mae **Llwytho'r gwreiddiol o STNH** bob amser yn nôl testun y mod, ac mae **Cadw trwsiad testun** yn ei greu. Dim ond ar ôl cwestiwn y crëir allwedd newydd.
3. Profi yn y gêm: dewisa'r playlist “STNH Test” ac ailgychwyn y gêm.
4. Cofnodi'r canlyniad: clicia ffeil neu destun → **✓ yn gweithio** neu **✗ ddim yn gweithio**, gyda nodyn byr. Cyhyd nad oes dim wedi'i newid yn y copi, mae “✓ yn gweithio” wedi'i gloi. Mae ymdrechion a fethodd yn aros wedi'u cadw, hyd yn oed os wyt ti'n tynnu'r trwsiad allan wedyn.
5. I'r adroddiad nam: **→ Adroddiad nam (trwsiad wedi'i brofi)**. Heb farcio, daw pob newid ✓ o'r achos hwn, ynghyd â “Tried without success” ar gyfer yr ymdrechion a fethodd. Mae allweddi testun newydd yn cael nodyn ynghylch lle maen nhw'n perthyn. Mae canlyniad prawf (✓/✗) yn perthyn i'r achos lle rwyt ti'n ei farcio. Mae'r botwm yn cynnig cymryd cofnodion o achosion eraill.

Os oes “Wedi dyddio” mewn coch ar y brig, mae diweddariad wedi newid y gwreiddiol. Wedyn tynna'r ffeil allan, nôl hi o'r newydd a rho'r newid i mewn eto, neu mae'r mod prawf yn disodli'r ffeil newydd â'r hen un.

Mae'r un nodyn yn yr ardal “Fersiynau” (“mae'r copi wedi dyddio”).

Fel hyn rwyt ti'n profi: ailgychwyn Stellaris ar ôl pob newid (newidiadau testun efallai gyda `reload_text` yn y consol, heb ei gadarnhau ar gyfer Stellaris). Gorau oll llwytho ffeil gadw ychydig cyn y nam. Mae tair ffeil gadw yn ddelfrydol ar gyfer yr adroddiad: cyn, nam yn y golwg, wedyn.

At ddiagnosis: weithiau mae rhywun yn newid rhywbeth dim ond i brofi rheswm (enghraifft: gwobr ymchwil yn lle technolegau → yn profi bod y dewis yn rhedeg a mai dim ond y technolegau sydd wedi'u rhwystro). Dadwna beth felly wedyn a phaid â'i adrodd fel trwsiad.

## 8. Lleoleiddio

Lleoleiddiad yw testunau'r mod ym mhob iaith. Ardal **🔬 Gwirio’r mod**, **🌐 Lleoleiddio**, popeth heb AI.

Mae **▶ Sganio** yn cymryd tua 10 i 40 eiliad yn ôl y cyfrifiadur. Mae clic ar gofnod yn dangos y lle a'r testunau. Os wyt ti eisiau, mae'r canfyddiad a farciwyd yn mynd at yr AI gyda'i destunau a'r darn cod.

| Statws | Ystyr |
|---|---|
| EN + DE ar goll | Mae sgript yn defnyddio allwedd heb destun, yn y gêm mae'r allwedd amrwd yn y golwg (hefyd yn y dylunydd llongau: adrannau, cydrannau `required_…`). Nodyn “Tystiolaeth”: mae testun gan gymar. Nodyn “Allwedd debyg … gwall teipio/copïo-gludo?”: mae'n debyg wedi'i enwi'n anghywir yn hytrach nag ar goll. |
| Gwall ffeil | llinell wedi torri, BOM ar goll … (mae “heb ei mewnoli” yn ddiniwed) |
| Priflythrennau | allwedd yno ond gyda phriflythrennau gwahanol yn unig |
| Cyfeiriad gwag | mae testun yn cynnwys `$schlüssel$` neu `$MOD_…$` nad yw'n bodoli, mae'r lle yn aros yn wag |
| Testun dalfan | enw addasydd a ffurfiwyd yn awtomatig fel “Planet Administrators Unity Produces Mult” |
| Dyblyg | mae'r allwedd sawl gwaith yn y mod gyda thestun gwahanol, mae un ohonyn nhw'n ddiangen |
| Disgrifiad ar goll | `_desc` ar goll, weithiau'n fwriadol |
| DE ar goll / Heb ei gyfieithu | gwaith cyfieithu, nid adroddiad nam; gofynna i zoom sut mae eisiau iddyn nhw fod |

- **→ Adroddiad cyfun**: pob cofnod yn y golwg fel CSV + adroddiad i zoom, mewn achos newydd ar wahân.
- **Allforio CSV**: y ffeil yn unig, e.e. ar gyfer zoom.
- Yn gyntaf Saesneg yn gyflawn, yna Almaeneg.
- Mae **👁 Rhagolwg** neu glic dwbl yn dangos y cofnod yn “Testunau a rhagolwg”.

**Cymharu'r Saesneg â:** dewis o bob iaith sydd yn y mod. Dim ond un a ddangosir ar y tro, a Saesneg yw'r safon. Mae “DE” yn y tabl uchod wedyn yn sefyll am yr iaith a ddewiswyd. Wrth ymyl mae'n dweud faint o destunau sydd yr un fath â'r Saesneg o hyd. Nid yw enwau a geiriau unigol yn cyfrif, achos mae bod yn unfath yn arferol yno. Nid yw'r rhif yn dweud a yw cyfieithiad yn dda neu'n gyfredol.

Mae'r golofn **Yn y gêm?** gyda chydrannau llong ac adrannau llong heb destun. Os nad yw cydran mewn unrhyw long, nid yw'n werth ei hadrodd.

- “ie, gwelwyd mewn ffeil gadw”: mae yn un o'th ffeiliau cadw. Ar y dde mae'n dweud pa un. Felly mae'r testun wir ar goll yn y gêm.
- “nac ydy, mwy na thebyg”: mae'r sgript yn ei rhwystro i bawb, neu mae'r dechnoleg ar ei chyfer ar goll neu wedi'i rhwystro.
- “aneglur”: heb ei gweld hyd yn hyn. Nid yw hynny'n profi dim, dim ond rhan fach o'r holl gydrannau sydd mewn un gêm.

Wrth ymyl mae'r ffeil gadw sy'n ei brofi. Uwchben y rhestr gelli ddewis un o'r 10 ffeil gadw ddiwethaf a ddarllenwyd, ac wedyn dim ond honno sy'n cyfrif. Y rhagosodiad yw “Pob un”.

Mae clic ar y golofn yn trefnu. Ym mhob sgan mae'r offeryn yn darllen y ffeil gadw ddiweddaraf o hyd at 12 gêm ac yn cofio popeth a welwyd. Felly mae'r sgan cyntaf yn cymryd ychydig eiliadau yn hwy, ac mae pob un wedyn yn darllen y gemau nesaf.

**Newydd yn unig**: cyn gynted ag y bydd sgan o'r fersiwn mod flaenorol, dim ond yr hyn a ychwanegwyd ers hynny mae'r tic yn ei ddangos. Ar y gwaelod mae'n dweud faint o ganfyddiadau sy'n newydd a faint sydd wedi'u trwsio. Felly sgania unwaith ar ôl pob Beta newydd.

## 9. Testunau a rhagolwg

Ardal **🧪 Profi**, **👁 Testunau a rhagolwg**. Ar gyfer testunau sy'n tynnu dy sylw wrth chwarae, e.e. “Trace Fleet Deployments” yn y ddewislen ysbïo. Mae'r chwiliad a'r rhagolwg yn rhedeg heb AI a heb y gêm. Mae'r chwiliad cyntaf ar ôl cychwyn yn cymryd yn hwy oherwydd bod y mod yn cael ei ddarllen i mewn.

1. **Chwilio**: rho'r testun i mewn fel y mae yn y gêm, neu allwedd. Wrth deipio daw awgrymiadau: agor gyda'r bysellau saeth ac Enter neu drwy glicio, ac mae Esc yn cau'r rhestr. Os nad yw'r offeryn yn canfod dim, mae'n dangos sillafiadau tebyg. Fel arall cymer ddau neu dri gair heb rifau ac enwau, achos y gêm sy'n rhoi'r rheini i mewn. Gyda'r tic “dim ond ar goll” a maes gwag, daw pob testun sydd ar goll.
2. **Rhagolwg** (ar y dde): beth yw e, eicon neu ddelwedd digwyddiad, lle mae i'w weld, gyda chydrannau maint y slot, dosbarthiadau llong a'r dechnoleg angenrheidiol, ynghyd â phob testun perthnasol yn lliwiau'r gêm a'r lleoedd a ganfuwyd. Ystyr ⚠ wrth y ddelwedd yw: nid yw'r eicon a nodwyd wedi'i ddiffinio neu mae'r ffeil ar goll. Mae clic ar le a ganfuwyd yn ei ddangos yn Hela namau.
3. Cywiro ar y chwith: newidia'r Almaeneg neu'r Saesneg, ac mae'r rhagolwg yn dilyn. Mae **🖥 Cyfieithu'n lleol** yn gwneud awgrym gyda'r termau mae STNH eisoes yn eu defnyddio. Darllena bob amser. Os oes gorchymyn gêm ar goll (`[…]`, `$…$`, `£…£`, `§`), mae'r offeryn yn rhybuddio. Mae gwaith ar ei hanner yn aros, hyd yn oed ar ôl ailgychwyn, ac wedyn mae ✎ wrth y canlyniad.
4. **＋ Ychwanegu at y casgliad**: gyda hyn mae'r cywiriad yn y mod prawf. Allweddi newydd dim ond ar ôl cwestiwn.
5. Ailgychwyn y gêm, edrych, marcia'r testunau yn y casgliad, **✓ wedi'i wirio yn y gêm**.
6. **→ Adroddiad nam**: mae'n troi'r testunau a farciwyd (neu bob un) yn adroddiad i zoom, mewn achos ar wahân. Daw rhestri hir fel ffeiliau `.yml` parod yn yr atodiad. Wedyn mae'r casgliad yn wag ar gyfer y testunau nesaf; mae'r cywiriadau'n aros yn y mod prawf.

Efelychiad yw'r rhagolwg. Dim ond yn y gêm y gweli di'r ffont, toriadau llinell a'r lle yn y ffenestr.

## 10. Digwyddiadau a fflagiau

Ardal **🔬 Gwirio’r mod**, **🧩 Digwyddiadau a fflagiau**. Mae **▶ Gwirio** yn darllen pob sgript yn y mod a'r gêm sylfaenol, heb AI a heb y gêm (tua 10 i 20 eiliad).

| Canfyddiad | Ystyr | Sicrwydd |
|---|---|---|
| Digwyddiad ar goll | mae effaith neu On-Action yn tanio digwyddiad nad yw'n bodoli | sicr |
| Digwyddiad dyblyg | mae'r un ID digwyddiad sawl gwaith yn y mod | sicr |
| Byth yn cael ei danio | `is_triggered_only = yes`, ond does dim yn ei danio | angen gwirio |
| Fflag byth yn cael ei gosod | holir amdani ond ni osodir hi byth, neu mewn maes arall (e.e. llong yn lle fflyd) | angen gwirio |
| Targed byth yn cael ei gadw | defnyddir `event_target:x` ond ni chedwir byth | angen gwirio |

- Nid yw “angen gwirio” yn brawf. Mae'r gêm ei hun yn gosod rhai pethau, ac mae rhywun yn tanio eraill gyda'r consol (e.e. yn `STH_fixes.txt`). Os gellir llunio enw yn y gêm neu ei fwydo i mewn fel paramedr, nid oes canfyddiad yn ymddangos.
- **🖼 Gwirio delweddau** (botwm ar wahân, ychydig eiliadau): pa ddelweddau ac eiconau mae'r sgript yn eu henwi nad ydyn nhw yn y mod nac yn y gêm sylfaenol? Ystyr “sicr” yw: mae'r ffeil neu'r enw GFX ar goll. “angen gwirio”: grwpiau cydrannau a phethau heb ddelwedd eu hunain, na welir byth efallai. Gadewir allan enwau a lunnir yn y gêm yn unig. Rhaid bod ffolder Stellaris wedi'i osod.
- Mae **gan gynnwys gweddillion vanilla** yn dangos hefyd yr hyn mae STNH wedi'i ddiffodd wrth ddisodli ffeiliau vanilla. Bwriadol gan amlaf.
- **Newydd yn unig**: yn gweithio o'r ail fersiwn mod a wiriwyd. Felly gwiria unwaith ar ôl pob Beta newydd. Os yw rhestr yn wag oherwydd y tic hwn yn unig, mae'n dweud hynny yno, gyda'r botwm **Dangos pob un**. Mae hyn yn wir hefyd am Lleoleiddio a Gwallau log.
- Mae **→ Creu achos** yn troi'r llinell a ddewiswyd yn achos gyda'r darn cod, ac mae **Allforio CSV** yn cadw'r llinellau yn y golwg.

## 11. MIDAS, y gwiriad llawn

Mae **🔬 MIDAS** yn yr ardal **🔬 Gwirio’r mod** yn mynd trwy ran gyfan o'r mod. Mae **🔬 MIDAS – Gwiriad llawn …** yn “Digwyddiadau a fflagiau” a'r cerdyn ar “Cychwyn” yn agor yr un peth. Ystyr MIDAS yw Mod Issue Detection & Analysis System. Y meysydd:

- Pob nodwedd arweinydd (tua 1,080, hefyd a oes rhywbeth i'w ddewis bob amser wrth godi lefel).
- Pob elfen wladwriaeth heb darddiadau (tua 300).
- Y swyddi cyngor nad ydyn nhw'n perthyn i unrhyw elfen wladwriaeth (tua 40).
- Yr arfau (tua 1,430): gwerthoedd ymladd, enwau ac eiconau ar goll, cyfeiriadau gwag a lefelau sy'n wannach na'r un o'u blaen.
- Perfformiad: sgriptiau sy'n rhedeg bob mis neu bob blwyddyn ac yn mynd drwy lawer, digwyddiadau heb `is_triggered_only`, gwiriadau drud cyn rhai rhad, ac allbwn i'r log. Gyda phob canfyddiad dangosir y ffynhonnell a phwysau tybiedig. Amheuaeth yn unig yw hi bob amser, dim ond mesuriad sy'n dangos a yw'n costio amser mewn gwirionedd.
- Traddodiadau (tua 570), ynghyd â chategorïau a manteision esgyniad gyda phob amrywiad i bob ymerodraeth: testunau, tooltips gwag, effaith ar goll a chyfeiriadau gwag.
- Tarddiadau (tua 75, ynghyd â 112 o ymerodraethau parod): a oes system gychwyn, baner gychwyn, nodweddion a'r rhoddion wrth gychwyn. Dim ond cyfrif y rhai a ddiffoddwyd a wneir.
- Hefyd cyfeiriadau mewn testunau, adeiladau a swyddi, enwau swyddi, costau heb effaith a llinell amser mewn ffeiliau cadw.

### Gwirio heb AI

- Mae **▶ Gwirio, heb AI** (ychydig eiliadau) yn canfod yr hyn sy'n sicr: testun ar goll, yn dal yn Saesneg yn yr Almaeneg neu'n dangos allwedd; nodwedd heb effaith; y pwysau sylfaenol o leiaf dair gwaith mor fawr neu mor fach ag yn y gêm sylfaenol. Nid yw lefelau uwch heb destun eu hunain yn cyfrif, achos maen nhw'n defnyddio testun y gyntaf. Gydag elfennau gwladwriaeth: testunau, enwau'r addaswyr yn y tooltip, testunau'r swydd gyngor ac adeiladau mae'r testun yn eu henwi ond nad ydyn nhw'n bodoli neu sydd wedi'u diffodd. Mae elfennau gwladwriaeth heb effaith o gwbl yno fel “amheuaeth”, achos gall yr effaith fod mewn digwyddiad neu dechnoleg. Dim ond os yw'r tooltip yn addo rhywbeth ac nad yw popeth fel yn y gêm sylfaenol yr adroddir hyn. Os yw sgript ond yn holi amdani ar gyfer testun, delwedd neu ymddygiad ymerodraethau AI, nid yw'n cyfrif fel effaith. Mae'n dweud a oes effaith yn y gêm sylfaenol. Gyda swyddi cyngor, yr un peth am destunau, addaswyr ac adeiladau. Mae swyddi'r llywodraethwyr yn cyfrif hefyd. Mae swyddi ag elfen wladwriaeth gyda'r elfennau gwladwriaeth.
- Gyda nodweddion, mae “randomized = no” heb effaith yn cyfrif fel wedi'i ddiffodd os nad oes sgript yn ei henwi. Heb AI sylwir hefyd ar: yr un gwerth ddwywaith mewn un bloc gyda rhifau gwahanol, a lefel nad yw'n disodli ei lefel flaenorol. Ar gyfer nodwedd mae'r AI hefyd yn gweld beth mae digwyddiadau a gwerthoedd sgript yn ei wneud â hi.

Meysydd unigol:

- Mae **Cyfeiriadau mewn testunau** yn gwneud heb AI o gwbl. Mae testunau yn aml yn cyfeirio at bethau eraill: `['building:building_x']` at adeilad, `['concept_x']` at derm, `$schlüssel$` at destun arall. Mae'r offeryn yn edrych a yw'r targed yn bodoli ac a yw wedi'i ddiffodd, ac yn enwi beth a olygwyd efallai. Un targed yw un llinell, hyd yn oed os yw mewn llawer o destunau. “sicr” yn unig yw testunau mae STNH wedi'u hysgrifennu neu eu newid ei hun ac y mae'n debyg y bydd rhywun yn eu gweld. Mae “amheuaeth” gyda thestunau sy'n dod heb eu newid o'r gêm sylfaenol neu nad ydyn nhw'n ymddangos yn unman, mae'n debyg. Nid yw dalfannau mae'r gêm ei hun yn eu llenwi yn cyfrif.
- Mae **Adeiladau a swyddi** yn cyfrifo pa fath o ymerodraeth (cyffredin, Undine, Borg, haid, peiriant) sy'n cael adeiladu beth a llenwi pa swydd. Ystyr “Ddim yn ffitio'r ymerodraeth” yw: mae bonws yn berthnasol i swydd nad oes gan yr un o'r mathau ymerodraeth sy'n cael adeiladu'r adeilad. Ystyr “Swyddi na all neb eu llenwi” yw: mae parth yn rhoi swyddi na chaiff neb eu llenwi yno. Amheuaeth yn unig yw'r ddau.
- Mae **Enwau swyddi** yn gosod enw, disgrifiad ac adnoddau pob swydd ochr yn ochr, hefyd y rhai a ailenwyd: cyflenwadau yw “Biomasse” gyda'r Undine. Cwestiwn i'r AI lleol yw “Dydy'r enw ddim yn ffitio'r adnodd”. Ystyr “Dydy'r swydd ddim yn bodoli” yw: mae tooltip yn disgrifio swydd nad yw wedi'i diffinio yn unman. Nid yw enwau heb adnodd (offeiriad, llysgennad) byth yn ganfyddiad.
- Mae **Yn costio heb effaith** yn cymharu pob addasydd ar gyfer cost, cynhaliaeth ac enillion â'r categorïau economi mae'r gêm wir yn cyfrifo ar eu sail. Mae “Dangosir ond heb effaith” gyda gostyngiadau ar orsafoedd mwyngloddio ac ymchwil, ac mae'n dweud beth ddylai weithio yn lle hynny. “Gwirio yn y gêm gyntaf” yw'r un gostyngiadau ar gyfer gorsafoedd milwrol. Ystyr “Addasydd anhysbys” yw: nid oes categori yn creu'r enw, ac nid yw'r gêm sylfaenol byth yn ei ddefnyddio. Amheuaeth yw popeth nes bod rhywun wedi cyfrif mewn ffeil gadw.

### Gwerthuso ffeiliau cadw

- Mae **Llinell amser ffeiliau cadw** angen sawl ffeil gadw o'r un gêm. **Gwerthuso ffeiliau cadw …** (ar y dde uchaf), yna **Dewis ffeiliau cadw …** a **▶ Gwerthuso**. Dim ond darllen mae'n ei wneud, un ar ôl y llall, ac nid yw'n cychwyn tra mae Stellaris yn rhedeg. Mae'n gwrthod ffeil gadw o gêm arall. Mae'r tabl yn dangos i bob ymerodraeth: methdaliad, prinder dros flynyddoedd, gwariant uwchben incwm a llongau a gollwyd. Nid yw'r cyfnod byth yn fanylach na'th ffeiliau cadw: “rhwng 2152 a 2162”. Dim ond os yw grŵp (math o ymerodraeth neu darddiad) wedi'i effeithio'n amlwg yn amlach na phawb arall y daw canfyddiad, bob amser gyda'r ddau rif. Gelli hefyd gymharu yn ôl baner neu yn ôl ymerodraethau a farciwyd. Wedyn mae'r canfyddiadau yn MIDAS a gellir cael Claude i'w hailwirio yno.
- Mae **Y cyngor mewn ffeil gadw …** (ar y dde uchaf, gyda nodweddion arweinydd yn unig) yn cyfrif mewn un ffeil gadw, i bob ymerodraeth, faint o aelodau cyngor o lefel 4 sydd heb is-ddosbarth. Dim ond ffeiliau cadw a gadwyd gyda'r fersiwn a osodwyd sydd ar gael i'w dewis. Dim ond ar ôl clicio **▶ Cyfrif** y darllenir. Mae'r rhif yn gywir, a'r tîm sy'n penderfynu a yw'n nam.

### Gwirio gyda'r AI lleol

- Mae **🖥 Gwirio gyda'r AI lleol** yn gofyn mewn tua 100 cyfran: A yw'r testun yn cyd-fynd â'r effaith? A yw'r effaith yn gweddu i'r dosbarth? A oes rhywbeth yn gwrthddweud ei hun? A yw'r lefel uchel yn werth chweil? Gydag elfennau gwladwriaeth tua 30 cyfran: A yw'r testun yn cyd-fynd â'r effaith? A oes un o gwbl? A yw'n weddill o vanilla? Gyda swyddi cyngor 4 cyfran. Y model o'r rhes uchaf sy'n cael ei ddefnyddio. Mae'r offeryn yn brysur tan hynny, felly gorau oll dros nos. Nid yw'r cyfrifiadur yn mynd i gysgu ohono'i hun. Os yw Stellaris yn rhedeg, mae'r gwiriad yn aros.
- Cedwir pob cyfran yn syth. **⏹ Stopio ar ôl y gyfran hon** neu cau'r ffenestr, a chlicio eto yn nes ymlaen: mae'n parhau gyda'r gweddill, hyd yn oed ar ôl ailgychwyn. Ar ôl fersiwn mod newydd dim ond yr hyn a newidiodd a wirir.

### A yw'n rhesymegol?

- Gyda nodweddion arweinydd mae MIDAS hefyd yn edrych pwy sy'n cael un: ystyr “Ddim yn ffitio'r dosbarth” yw bod sgript, er enghraifft, yn creu gwyddonydd gyda nodwedd mai dim ond swyddogion sy'n cael ei chael. Ystyr “Ddim yn bodoli” yw bod nodwedd yn cael ei rhoi ond heb ei diffinio yn unman. Un llinell i bob nodwedd a dosbarth, gyda phob lle. Fel amheuaeth daw hefyd: lefel uwch sy'n berthnasol i lai o ddosbarthiadau, amod sydd bob amser yn eithrio dosbarth a ganiateir, effaith nad yw o ddefnydd i ddosbarth a ganiateir, symbol i'r dosbarth anghywir a sgript sy'n rhoi nodwedd ar ôl newid dosbarth. Mae'r hyn sydd yr un fath yn y gêm sylfaenol yn absennol.
- “Ddim yn ffitio'r ymerodraeth”: mae rhai nodweddion yn rhoi swyddi i blaned gartref yr arweinydd, ac mae'r cyd-ymwybyddiaethau (Undine, Borg, heidiau, peiriannau) yn cael dim gyda rhai. Amheuaeth yn unig bob amser. Gofal wrth ailwirio yn y gêm: mae'r effaith yn berthnasol cyn gynted ag y bydd yr arweinydd yn yr ymerodraeth, hyd yn oed heb swydd. Felly nid yw cymhariaeth cyn ac ar ôl penodi yn dangos dim.

### Cardiau a sicrwydd

- Mae'r hyn mae'r offeryn yn ei ystyried yn amheus heb AI yn cael cerdyn: y rheol, y lleoedd o'r mod a'r gêm sylfaenol, y dystiolaeth ac un cwestiwn yn union. Mae **🖥 Gwirio gyda'r AI lleol** yn eu gofyn fesul un, ie, na neu aneglur yw'r ateb, a dim ond gyda dyfyniad gair am air mae'n cyfrif. Mae'r hyn sy'n glir o'r cod yn hepgor y cam hwn. Mae “na” wedi'i blygu ar gau, ac mae'r hidlydd **Cyflwr** yn ei ddangos. Os wyt ti'n cael Claude i ailwirio, mae hyd at ddau “na” i bob rheol yn mynd fel sampl, ac mae'r cwestiwn yn nodi'r nifer. Yn **Cyfradd taro …** mae, i bob rheol, pa mor aml oedd “ie” a “na” yn gywir. Mae'r dystiolaeth yn dweud beth sydd wir wedi'i sefydlu: “yn y cod”, “cyfrifwyd mewn ffeil gadw” (bob amser gyda'r dyddiad yn y gêm) neu “gwelwyd yn yr arddangosiad yn unig”. Nid yw arddangosiad mewn tooltip yn profi bod rhywbeth yn gweithio.
- Mae “sicr” yn y ffeiliau felly, ond gall fod yn fwriadol. Gan yr AI lleol y daw “amheuaeth” gan amlaf, ac mae'n aml yn anghywir, po leiaf y model, amlaf. Mae honiadau heb ddyfyniad gair am air yn cwympo i ffwrdd ohonynt eu hunain.

### Dyfarniadau ac ailwirio

- **☁ Gofyn i Claude ailwirio**: marcia linellau “amheuaeth” a chlicia. Cyn hynny mae'n dweud faint o geisiadau fydd (hyd at bum llinell i bob cais). Mae Claude yn edrych ei hun yn y ffeiliau, mae'r dyfarniad yn y golofn “Dyfarniad”, a'r rheswm ar y gwaelod. Mae'r hyn a wrthbrofwyd yn troi'n llwyd. Os yw'r cwota'n wag, mae'r gweddill yn aros wedi'i farcio a gellir parhau yn nes ymlaen. Nid yw'r gwiriad llawn byth yn gofyn i Claude ohono'i hun. Wrth ymyl y ddau fotwm, mae **AI arall** yn rhoi'r rhediad hwn i un arall, ac mae dy osodiad yn aros.
- **Dyfarniad:** nid yw'r golofn hon byth yn wag: “sicr”, “cadarnhawyd”, “gwrthbrofwyd” neu “aneglur” gyda'r ffynhonnell ar ei ôl (datblygwr, prawf yn y gêm, Claude). Os nad oes un eto, mae'n dweud lle mae'r cerdyn ar hyn o bryd: “canfuwyd gan yr offeryn” neu “AI lleol: ie”. Dim ond os dewisi di'r AI lleol dy hun o dan **AI arall** y daw dyfarniad ganddo. Ar y dde wrth ymyl y gyfradd taro mae'n dweud faint o achosion amheus sy'n dal i aros. Mae clic arno yn dangos y rhain yn union.
- Cyfradd taro: o dan y cyflwr gwelir faint o'r canfyddiadau a wiriwyd oedd yn gywir, er enghraifft “13 o 21”. Mae **Cyfradd taro …** yn dangos hyn yn ôl ffynhonnell a math o gwestiwn. Dim ond o 20 canfyddiad a wiriwyd ymlaen y mae canran yn ymddangos. Nid yw canfyddiadau cynharach gan AI lleol yn cyfrif mwyach, mae dy ddyfarniadau arnyn nhw yn aros wedi'u cadw. Dim ond y meincnodau sy'n dweud faint o namau mae'r AI yn eu methu.
- Mae **Meini prawf …** (ar y dde wrth ymyl y gyfradd taro) yn edrych a yw'r rheolau'n canfod y namau hysbys eto, heb AI. I bob rheol mae: canfuwyd eto, methwyd, trwsiwyd yma (nid yw'r nam yn bod mwyach yn y fersiwn hon), trawiadau ffug, newydd ac wedi'i gadarnhau, heb ddyfarniad eto. Y namau hysbys oedd hefyd yn batrymau i'r rheolau. Felly pwysicach na chanfod popeth eto yw ychydig o drawiadau ffug a chanfyddiadau nad oedd neb yn eu gwybod.
- Mae **✎ Rhoi dyfarniad …** ar gyfer canfyddiadau a wiriwyd y tu allan i MIDAS, neu i newid dyfarniad. Gellir gosod canfyddiad sicr hefyd fel “nid nam” fel hyn, er enghraifft nodwedd gynorthwyol. Wedyn mae'n absennol o'r awgrymiadau ac ond yn dod yn ôl pan fydd y cofnod yn newid. Mae dyfarniadau'n aros hyd yn oed os gwirir y cofnod eto yn nes ymlaen.
- Nid yw'r hyn sydd heb ei gadarnhau yn mynd allan: mae achos o amheuaeth yn cario'r label “Heb ei gadarnhau”. Mae copïo i Discord, adrodd i'r repo adroddiadau a'r statws “parod” wedi'u cloi nes bod Claude yn cadarnhau'r canfyddiad neu dy fod wedi'i weld yn y gêm. Mae **Adrodd beth bynnag …** yn gweithio ar ôl cwestiwn, ac wedyn mae hynny ar frig yr adroddiad. Nid yw achosion a greaist dy hun byth wedi'u cloi.

### Creu achosion o ganfyddiadau

- Un rheswm yw un llinell. Marcia linellau a **Creu drafftiau**: un drafft i bob llinell. Mae'r hyn sydd ag achos eisoes yno mewn llwyd.
- Mae **💡 Awgrymu achosion cyfunol …** (ar y dde wrth ymyl y chwiliad) yn grwpio canfyddiadau newydd yn ôl rheolau sefydlog, heb AI: yr un math o nam a'r un cyfrifoldeb. Dim ond y rhai sicr a chadarnhawyd sydd wedi'u dewis ymlaen llaw, ac mae'r rhai a wrthbrofwyd yn absennol. Dim ond ar ôl dyfarniad y dewisir “Yn dal yn Saesneg yn yr Almaeneg” ymlaen llaw, achos yn aml mae'r un testun yn gywir: geiriau unfath neu enwau priod. Mae testunau sydd ar goll wedi'u dewis yn syth. Os yw achos arall eisoes yn enwi'r un cofnod, mae yn y golofn **Efallai eisoes yn** ac nid yw'r canfyddiad wedi'i ddewis. Edrycha yno cyn ei ychwanegu: gall yr un enw fod â nam arall hefyd. Ystyr “7 rheswm, 65 cofnod” yw bod 7 nam gyda'i gilydd yn taro 65 cofnod. Gelli dynnu canfyddiadau allan neu eu hychwanegu, cyfuno awgrymiadau a newid y teitl. Os oes achos cyfunol addas eisoes, mae'r offeryn yn awgrymu atodi yno. Dim ond yr hyn a farci di a grëir.
- Mae **Fel un achos cyfunol …** yn rhoi pob canfyddiad a farciwyd mewn un achos, un llinell i bob canfyddiad gyda ffeil a llinell, yn Almaeneg yn y disgrifiad ac yn Saesneg yn yr adroddiad. Gelli newid y teitl. Gelli hefyd eu hatodi i achos sydd eisoes yn bod: ni ddaw'r hyn sydd yno eisoes ddwywaith. Os yw'r achos eisoes wedi'i adrodd, mae nodyn dilynol Saesneg yn barod wedyn (➕, gweler [Nodyn dilynol](fortgeschritten.md#nodyn-dilynol)). Wedyn ystyrir pob canfyddiad yn yr achos cyfunol yn hysbys yn y gwiriad llawn.

Mae golygu ac adrodd achosion yn dal i weithio tra mae MIDAS yn rhedeg, gweler [Adran 2](#2-y-ffenestr-ar-y-lefel-hon).

### Rhediad mesur: a yw un argraffiad yn arafach?

Mae **⏱ Rhediad mesur …** yn “Gemau” yn cymharu dau argraffiad o'r mod gyda'r un ffeil gadw. Dewisa A a B, yna **▶ Dechrau o'r newydd**. Mae'r ffenestr yn dweud tro pa argraffiad yw hi: llwytho, cyflymder cyflymaf, gadael i flwyddyn gyfan redeg, cau. Ar ôl dau neu dri rhediad i bob argraffiad, mae'n dweud a yw B yn cymryd mwy o amser neu ai dim ond yr amrywiad yw'r gwahaniaeth. Mae'r gêm ei hun yn mesur yn fwy manwl fyth: yn ei chonsol, mae `script_profiler` yn troi'r mesuriad ymlaen, ac mae'r un gorchymyn eto yn ysgrifennu'r canlyniad. Mae'r offeryn yn ei gadw gyda'r gêm. Os oes ffeil ddieithr yn ffolder y gêm sy'n cyflymu'r gêm, mae'r ffenestr a'r adroddiad yn dweud hynny.

## 12. Cymharu fersiynau Stellaris

Mae **🪐 Cymharu fersiynau Stellaris …** yn yr ardal **🔄 Fersiynau** yn dangos beth mae diweddariad i'r gêm sylfaenol yn ei olygu i'r mod:

- Pwysa **📦 Cadw'r fersiwn hon** cyn y diweddariad, achos wedyn mae'r hen fersiwn wedi mynd. Mae'r offeryn yn atgoffa gydag un llinell. Dim ond ffeiliau testun a gedwir wrth gefn, tua 15 MB wedi'u pacio. Darllen yn unig a wneir o ffolder y gêm, ac mae'r ffeil yn aros ar dy gyfrifiadur. Mae lle mae'r fersiynau yn yr un ffenestr, ac mae **Newid ffolder …** yn eu symud os wyt ti eisiau.
- Wedyn dewisa ddwy fersiwn a **▶ Cymharu**. Ar y brig mae rhestr fer **Beth sydd wedi torri, mwy na thebyg?**, y trymaf yn gyntaf: enwau nad ydyn nhw yn y gêm sylfaenol mwyach ac y mae'r mod yn dal i'w defnyddio, yna fersiynau'r mod ei hun sydd heb rywbeth newydd o'r gêm sylfaenol, yna testunau sydd ar goll. Oddi tano, wedi'u plygu ar gau, y tri grŵp cyflawn.
- Mae **Efallai eisoes yn** yn enwi achos lle mae'r un enw. Mae **Cuddio rhai hysbys** yn gadael y llinellau hyn allan. Ond gall yr un enw fod â nam arall hefyd.
- Cymhara eto ar ôl diweddariad i'r mod: ar y gwaelod mae beth sydd wedi'i wneud, beth sydd ar ôl a beth sy'n newydd. Mae gan yr hyn a wnaed ei grŵp ei hun.
- Mae **🔬 Gwirio ymhellach yn MIDAS** yn agor y rhestr fel maes “Diweddariad y gêm sylfaenol”. Yno ti sy'n penderfynu, neu gelli ofyn i'r AI lleol neu Claude. Tan hynny amheuaeth yn unig yw popeth.
- Awgrym yw pob trawiad, nid nam. Mae **＋ Achos o'r trawiadau a ddewiswyd** yn ei droi'n ddrafft gydag enwau a llwybrau, heb god y gêm.

## 13. Meincnodau: pa mor dda yw pa AI lleol?

Mae **📊 Meincnodau** wrth ymyl y model lleol (yn yr ardal “Achos” o dan “Chwilio”, fel arall o dan **⚙ Gosodiadau** → **AI**) yn profi dy fodelau lleol gydag achosion y mae eu datrysiad wedi'i sefydlu.

- Dewisa **Maint**, ticia fodelau, **▶ Cychwyn**. Mae'r modelau'n rhedeg un ar ôl y llall.
  - “bach”: 20 cofnod dychmygol, heb y mod. Yr un fath ar bob cyfrifiadur, felly gorau ar gyfer cymharu.
  - “canolig”: ynghyd â 20 elfen wladwriaeth go iawn a thri dadansoddiad.
  - “mawr”: ynghyd â dau ddadansoddiad arall, popeth deirgwaith. Yn dangos pa mor ddibynadwy yw model.
- Sgorir heb AI, ac ni ofynnir byth i Claude. Nid oes marc cyfan: mae namau a ganfuwyd, rhybuddion ffug ac amser ochr yn ochr. Mae “Dyfyniad anghywir” yn cyfrif honiadau na ellid eu profi, a “Rheswm arall” adroddiadau am gofnod diffygiol nad ydyn nhw'n enwi'r nam go iawn. Ni ellir penderfynu tri chofnod go iawn o'r hyn mae'r AI yn ei weld. Maen nhw mewn colofn ar wahân ac nid ydyn nhw'n rhybudd ffug.
- Mae clic ar dasg yn dangos yr ateb a'r datrysiad ar y gwaelod. Gyda dadansoddiad gelli newid y dyfarniad, achos gall patrymau chwilio gamgymryd. Wedyn mae “â llaw” yno.
- Mae **↻ Ailsgorio** yn ymddangos uwchben y tabl os oes rhediadau o fersiwn hŷn, gyda'u nifer (“Mae gan 6 rhediad hen sgôr”). Mae'n sgorio'r atebion a gadwyd yn ôl rheolau heddiw, heb AI ac mewn eiliadau. Mae dyfarniadau â llaw yn aros. Tan hynny nid yw hen rediadau a rhai newydd yn yr un gymhariaeth. Ar gyfer canolig a mawr rhaid bod yr un fersiwn o'r cofnodion wedi'i gosod.
- Gellir stopio a pharhau unrhyw bryd, hyd yn oed ar ôl ailgychwyn. Cedwir ar ôl pob tasg, yn `benchmarks/ergebnisse`.
- Byth wrth ymyl Stellaris: os yw'r gêm yn rhedeg, nid oes dim yn cychwyn. Os wyt ti'n ei chychwyn yn y cyfamser, mae'r dasg yn canslo'n syth. Wedyn dim ond ar glic mae'n parhau.
- Os trwsiwyd nam mewn fersiwn mod newydd, mae “wedi dyddio ers …” yno, ac nid yw'r achos yn cyfrif.
- Cymharu: marcia sawl rhediad (Ctrl neu Shift + clic), ac wedyn mae'r tab **Cymhariaeth** yn dangos bariau ar gyfer trawiadau a hyd, ac i bob achos pwy a'i datrysodd. Dim ond achosion sy'n gyffredin i bob rhediad sy'n cyfrif.
- Mae **Cadw adroddiad …** yn gyntaf yn dangos popeth sy'n mynd i mewn: canlyniadau, model, cydrannau'r cyfrifiadur, cyflymder a fersiynau. Nid yw atebion yr AI, enwau na llwybrau byth ynddo. Gelli newid enw'r model. Cedwir ffeil JSON a thestun darllenadwy wrth ei hymyl. Does dim yn cael ei anfon: os yw rhywun eisiau rhannu adroddiad, mae'n ei roi yn `benchmarks/berichte`.
- Mae **Mewnforio adroddiadau …** yn ychwanegu adroddiadau gan eraill. Mae'r hyn sydd yn `benchmarks/berichte` yn ymddangos ohono'i hun.

### Mesur rheolau

Mae **📐 Mesur rheolau …** (ar frig y ffenestr “Meincnodau”) yn dangos a yw rheol newydd yn `regeln.md` wir yn helpu'r AI lleol:

1. **Ble mae'r AI lleol yn methu:** pob achos sydd ag ateb gan yr AI lleol a rheswm a eglurwyd, y ddau ochr yn ochr. Fe'i heglurwyd gan Claude, gan y datblygwr (hanes) neu gan y statws o “cadarnhawyd” ymlaen. Ti sy'n dewis “cywir”, “yn rhannol” neu “anghywir”, mae'r offeryn ond yn awgrymu rhywbeth. Os oes ychydig o gytundeb, mae “aneglur, darllena” yno: gellir disgrifio'r un rheswm gydag enwau eraill.
2. Mae **☁ Drafftio rheolau o'r methiannau a ddewiswyd** yn gofyn i Claude am dair rheol gyffredinol ar y mwyaf. Os yw drafft yn enwi rhywbeth o achos, mae rhybudd yno. Gelli ei newid neu ysgrifennu rheolau dy hun.
3. Mae **▶ Cymharu** yn cael yr un model i ddatrys yr un achosion ddwywaith, gyda rheolau heddiw a chyda'r drafft. Cyfrifir ar wahân yr achosion y daw'r rheol ohonyn nhw: gyda'r rhain mae pob rheol yn edrych yn dda.

Nid yw `regeln.md` byth yn newid wrth wneud hyn. Os yw drafft yn helpu, mae'n dod i mewn drwy Pull Request fel o'r blaen. Mae dy achosion yn aros ar dy gyfrifiadur, ac nid ydyn nhw mewn unrhyw adroddiad meincnod chwaith.

## 14. Deunydd cyfeirio

### Y rhag-wiriad yn fanwl

Mae'n rhedeg gyda phob chwiliad yn Hela namau, heb AI, ac mae o dan **Lleoedd a ganfuwyd**. Mae'r AI yn ei gael hefyd. Nid yw'n costio un o'i alwadau.

- Enwau o'r gêm: os oes enw fel “Verstand über Materie” yn y teitl, yn y llinell gyntaf neu mewn dyfynodau, mae'r offeryn yn canfod yr allwedd iddo. Os nad yw'n canfod un, nid yw'r rhag-wiriad yn dangos testunau.
- Gorchmynion testun gwag: `[Get…]` yn nhestunau'r achos, hefyd drwy `$SCHLÜSSEL$`, y mae eu diffiniad ar goll neu ond mewn ffeil o'r gêm sylfaenol mae'r mod yn ei disodli. Mae'r diffiniad a gollwyd wedi'i nodi, ac a yw eu testunau'n dal yn y mod.
- Traddodiadau a manteision esgyniad: amrywiadau (`tradition_swap`) ynghyd â'u gwrthrych, ac effeithiau nad yw'r chwaraewr yn eu gweld am fod `custom_tooltip` gwag yn disodli eu rhestr.
- Sylw'r datblygwyr (`#` yn union uwchben y gwrthrych): yn aml yn dangos beth a olygwyd, ond gall fod wedi dyddio. Mae **💬 Cyfieithu'r sylw** uwchben y lleoedd a ganfuwyd yn ei gyfieithu gyda'r AI lleol, ac mae'r gwreiddiol yn aros uwchben.
- Sbardunau'r mod ei hun: beth sydd y tu ôl i amodau fel `has_synthetic_drone_authority = yes`, hyd at y lefel olaf.
- Lle mae'n gweithio: ar gyfer ymchwil, traddodiadau, elfennau gwladwriaeth a manteision esgyniad, pob ymholiad yn `common`, hefyd drwy fflagiau fel `sth_has_tech_…`, gyda'r addaswyr yn yr un bloc.
- Gyda namau testun yn unig: testunau'r achos ym mhob iaith, lle mae'r Saesneg yno o hyd a sut mae cofnod tebyg eisoes wedi'i gyfieithu; ynghyd â thestunau eraill gyda'r un frawddeg a phwy sy'n eu defnyddio.
- Trosolwg ieithoedd (gyda namau testun, o bum testun ymlaen): pob testun i'r digwyddiadau a'r allweddi a enwyd, wedi'u cyfrif i bob iaith: ar gael, yn dal yn Saesneg, ar goll. Mae **🌐 Bylchau iaith …** uwchben y lleoedd a ganfuwyd yn agor ffenestr at hyn: mae'n creu ffeil gyda'r bylchau ac yn ei hatodi i'r adroddiad nam. Os wyt ti eisiau, mae'r AI lleol yn eu cyfieithu ymlaen llaw mewn darnau bach. Os nad yw lliwiau, symbolau, `$…$`, `[…]` neu doriadau llinell yn cyfateb wedyn, mae'r cofnod yn aros yn wag. Mae'r ffeil yn nodi nad yw'r cyfieithiadau wedi'u gwirio. Nid yw'r offeryn yn newid y mod ei hun.

### Beth mae'r AI yn ei gael o'r lleoedd a ganfuwyd

Os yw allwedd a chwiliwyd yn digwydd sawl gwaith mewn ffeil a ddangosir, mae'r llinellau eraill yn y cyd-destun hefyd, bob un gyda'r llinellau wrth ei ymyl (“976 from = … | 977 to = …”). Ar y mwyaf 2,000 o nodau i bob ffeil a 4,000 i gyd. Nid yw prompt hir (y cais i'r AI) yn mynd yn hwy oherwydd hyn.

Caiff Claude ddarllen y delweddau a'r ffeiliau cadw yn ffolder yr achos. Am hyd cais mae'r ffeil gadw yno wedi'i dadbacio (tua 150 MB), ac wedyn caiff ei dileu. Does dim o hynny yn mynd i'r adroddiad nam.

### Y ffolder dadfygio

Cofnodir pob cam gyda stamp amser yn y ffolder `debug`: sgrinlun, testun a ddarllenwyd, cyd-destun chwilio, pob galwad AI gyda'r prompt a'r ateb (hyd, tocynnau, tocynnau/eiliad, cyfran cof graffeg), newidiadau mod prawf, canlyniadau profion, adroddiad nam, gwallau rhaglen (`debug\fehler.log`).

- Mae gan y ffolder yr un enw â'r achos: `<Fall-ID>_<Titel>`. Mae pob dadansoddiad a phob cwestiwn dilynol yn rownd; mae ffeiliau'n cario eu rhif (`17_R2_rückfrage_prompt.txt`).
- `uebersicht.md` yn ffolder yr achos: tabl o bob rownd gyda chwestiwn, dyfarniad a chanlyniadau profion.
- `debug\_laeufe\<Startzeit>.log`: beth wnest ti yn yr offeryn, i bob rhediad rhaglen ac ar wahân i'r achosion: botymau, ticiau, hidlyddion, llinellau a farciwyd, bysellau, ffenestri a chwestiynau gyda'th ateb, ac ar ôl pob gweithred faint o linellau mae rhestr yn eu dangos. Nid yw testun a deipiwyd ynddo, dim ond maes a hyd. Gall teitlau achosion ymddangos mewn negeseuon. Cedwir yr 20 rhediad diwethaf, pob un 2 MB ar y mwyaf. Os oes rhywbeth o'i le: cofia'r amser a dangosa'r ffeil ddiweddaraf.
- `debug\letzte.txt`: yr achos y gweithiwyd arno ddiwethaf. Mae hyn yn ddigon i Claude yn y sgwrs: “Edrycha yn debug\letzte.txt”.
- Mae'r log dadfygio yn dangos yr un cofnod yn fyw. Wrth “Dangos” mae yno hefyd y math “AI”.

### Adrodd am broblem pan oedd yr AI yn rhan

Mae'r adroddiad drwy **🛠 Adrodd am broblem** hefyd yn cynnwys pa AI a ddefnyddiwyd. Dim ond os wyt ti eisiau mae'r cais olaf i AI yn mynd. Gyda chanlyniad anghywir gan yr AI, anfona'r cais hefyd os gweli di'n dda.

### Rhewi a chwalu

Os yw'r ffenestr wedi rhewi am fwy na 15 eiliad, mae'r offeryn yn cofnodi lle'r oedd, beth wnest ti ddiwethaf a beth mae Windows yn ei wybod am y ffenestr, ar ôl 60 eiliad ac wedyn bob 5 munud eto. Os dim ond dewislen oedd ar agor neu os oedd y ffenestr yn cael ei dal, mae hynny yn y log ac nid yw'n cyfrif fel gwall. Nid yw byth yn ysgrifennu teitlau ffenestri eraill.

Mae **🗑 Dileu hen gofnodion** yn rhoi logiau chwalfeydd, rhewi a gwallau rhaglen yn y bin ailgylchu.

Os chwalodd Windows ei hun (sgrin las) neu os diffoddodd y cyfrifiadur heb gau i lawr, nodir hynny gyda chod ac amser. At hyn mae'r offeryn yn darllen log digwyddiadau Windows ar y cychwyn nesaf, heb hawliau gweinyddwr.

### Y rheolau i'r AI

Mae pethau newydd a ddysgwyd am Stellaris (e.e. beth sy'n gweithio a beth sydd ddim) yn `regeln.md` ac yn mynd i bob prompt AI. Rho i mewn yn unig yr hyn a welwyd, nid dyfaliadau. Mae pethau am enwau a thestunau yn perthyn o dan “## Nur bei Textfehlern”, neu mae'r AI lleol yn chwilio amdanyn nhw gyda namau mecaneg hefyd.

### Tablau yn fanwl

- Trefnu: mae clic ar bennawd yn trefnu am i fyny (▲), yr ail am i lawr (▼), ac mae'r trydydd yn adfer yr hen drefn. Mae Shift + clic yn ychwanegu colofn arall, e.e. yn gyntaf yn ôl “Cyflwr y gwiriad” (▲1) ac o fewn hynny yn ôl “Statws” (▲2), tair ar y mwyaf. Mae teipio llythrennau yn neidio i'r cofnod addas cyntaf, yn gyntaf yn y golofn a drefnwyd. Gyda'r dibyniaethau mae'r drefn yn aros, achos mae'n dangos y nythu.
- Hidlo: mae clic ar y **▾** bach wrth bennawd (neu glic de arno → **▾ Hidlo …**) yn dangos pob gwerth yn y golofn gyda thic a nifer. Ystyr sawl tic yw “un o'r rhain”, ac mae hidlyddion mewn sawl colofn i gyd yn berthnasol ar unwaith. Uwchben y rhestr mae beth sydd wedi'i hidlo, mae clic arno yn ei dynnu, a **Clirio pob hidlydd** y cyfan. Mae Ctrl + Shift + L yn agor hyn heb lygoden.
- Cofio hidlyddion: mae **💾 Cadw …** yn eu cadw o dan enw, er enghraifft “Achosion Undine agored”. Cei hyd iddyn nhw drwy glic de ar bennawd o dan **Hidlyddion a gadwyd**, ac yno gellir eu hailenwi a'u dileu hefyd. Ar y cychwyn nesaf does dim wedi'i hidlo. Mae hidlyddion yn Adroddiadau, Fersiynau'r mod, canlyniadau Hela namau a “Namau tebyg”, ac i arbenigwyr hefyd yn MIDAS, Lleoleiddio, Testunau a'r meincnodau.
- Lled: os nad yw rhywbeth yn ffitio, mae bar sgrolio yn ymddangos ar y gwaelod (neu gogwydda olwyn y llygoden i'r ochr, neu Shift + olwyn). Mae llinellau tenau rhwng y penawdau: mae llusgo yn newid y lled, ac mae clic dwbl yn ei addasu i'r cynnwys, fel yn Excel. Mae clic de ar bennawd yn addasu un neu bob lled neu'n eu hailosod.
- Colofnau: o dan glic de ar bennawd → **Colofnau** rwyt ti'n eu dangos a'u cuddio. Mae llusgo'r pennawd â'r llygoden yn symud colofn, a heb lygoden mae'n gweithio gyda **I'r chwith** ac **I'r dde**. Mae **Adfer y rhagosodiad** yn ailosod y ddau. Mae'r offeryn yn cofio lledau, dewis a threfn i bob tabl.
- Copïo: mae Ctrl + A yn marcio pob llinell yn y golwg lle gellir marcio sawl un. Mae Ctrl + C yn copïo'r rhai a farciwyd gyda phenawdau, ac yn Excel mae pob manylyn yn glanio yn ei golofn, byth fel fformiwla. Mae clic de ar linell hefyd yn cynnig **Copïo'r gell hon yn unig**. Mae **Cadw fel CSV …** yn ysgrifennu'r hyn sydd i'w weld ar hyn o bryd, ar gyfer Excel.

### Golwg yn fanwl

Mae popeth o dan **⚙ Gosodiadau** yn yr adran **Golwg** ac yn berthnasol ar bob lefel.

- Gellir cyfuno **Lliw** (golau, llwyd golau, llwyd, du, glas tywyll, diwrnod sêr, noson sêr, cyferbyniad uchel) a **Siâp** yn rhydd. Mae **Clasurol** fel o'r blaen, ac mae gan **Sgwâr** a **Crwn** linell bennawd, botwm oren ar gyfer y peth pwysicaf a'r statws yn “Adroddiadau” fel label lliw.
- Mae **Ar gyfer dallineb lliw: glas ac oren yn lle gwyrdd a choch** yn berthnasol ym mhob dyluniad. Mae arwydd neu air yno bob amser hefyd. Peth arall yw **Cyferbyniad uchel**: gwyn ar ddu, ar gyfer llygaid gwan neu olau llachar.
- Mae **Maint** yn mynd o 80 i 150 %. Mae **Ailosod i'r rhagosodiad** yn adfer yr holl olwg.
- **Eicon**: **Croeswallt** neu **Cylch**. Mae **🔗 Creu llwybr byr** yn creu un ar y bwrdd gwaith gyda'r eicon hwn, ac mae'n cychwyn yr un peth â `Starten.bat`. Os wyt ti'n newid yr eicon yn nes ymlaen, mae'r llwybr byr yn ei gael hefyd.
- Mae **📌 Paratoi i binio …** yn rhoi'r un llwybr byr yn y ddewislen Start ac yn dangos ffenestr gyda phedwar cam: dadbinio'r hen eicon, **📂 Dangos y ffolder**, clic de ar “ARGUS (STNH)” a “Pin to taskbar”, ac wedyn ailgychwyn. Mae'r ffenestr yn aros uwchben yr Explorer. Rhaid i ti wneud y clic i binio dy hun, nid yw Windows yn ei ganiatáu i unrhyw raglen.

### Fformat y rhestr destun

Ar gyfer **O ffeil …** yn y ffenestr **✅ Cynllun profi**:

- Un llinell `[ ] 1.2 Handel` i bob pwynt (`[x]` = eisoes yn iawn), ac oddi tani'r disgrifiad wedi'i fewnoli.
- Mae llinellau gyda `Richtig: …`, `Fehler: …`, `Reich: …` a `Notiz: …` (yn Saesneg `Expected: …`, `Wrong: …`, `Empire: …`) yn mynd i'w lle.
- Llinellau heb eu mewnoli o'u blaen yw'r pennawd. Mae clic ar y pennawd yn dangos yr hyn na ellir ei neilltuo.
