# A.R.G.U.S. asiantuntijoille

> Tämä ohje täydentää vain sen, mitä asiantuntijan tasolla on lisäksi. Ikkuna, vianetsintä, vikaraportti, ilmoitukset, raporttivarasto, testaussuunnitelma ja asetukset kerrotaan [edistyneen ohjeessa](fortgeschritten.md), ja ne pätevät tässä samalla tavalla.

Vikojen etsimiseen modin koodista, halutessasi tekoälyn kanssa.

Periaate: kaikki, mitä raportissa sanotaan, on joko testattu pelissä tai todennettu tiedostoista. Tekoäly auttaa etsimään ja selittämään, mutta se ei päätä mitään. Korjauksia kokeillaan omassa pienessä modissa, ja itse modi pysyy muuttumattomana.

Tällä tasolla voit kirjoittaa omalla kielelläsi, ja raportti käännetään lopuksi. Lihavoidut sanat ovat painikkeita, osioita, kenttiä ja valintaruutuja.

- [1. Asiantuntijan käyttöönotto](#1-asiantuntijan-käyttöönotto)
- [2. Ikkuna tällä tasolla](#2-ikkuna-tällä-tasolla)
- [3. Analyysi tekoälyn avulla](#3-analyysi-tekoälyn-avulla)
- [4. Vikaraportti tekoälyllä ja kääntäminen](#4-vikaraportti-tekoälyllä-ja-kääntäminen)
- [5. Monta luonnosta tekoälyllä](#5-monta-luonnosta-tekoälyllä)
- [6. Claude ja kehittäjien vastaukset](#6-claude-ja-kehittäjien-vastaukset)
- [7. Testimodi](#7-testimodi)
- [8. Lokalisointi](#8-lokalisointi)
- [9. Tekstit & esikatselu](#9-tekstit--esikatselu)
- [10. Tapahtumat & liput](#10-tapahtumat--liput)
- [11. MIDAS, laaja tarkistus](#11-midas-laaja-tarkistus)
- [12. Stellaris-versioiden vertailu](#12-stellaris-versioiden-vertailu)
- [13. Vertailutestit: kuinka hyvä mikin paikallinen tekoäly on?](#13-vertailutestit-kuinka-hyvä-mikin-paikallinen-tekoäly-on)
- [14. Hakuosa](#14-hakuosa)

## 1. Asiantuntijan käyttöönotto

Kun vaihdat ensimmäisen kerran tasolle ”Asiantuntija”, ikkuna ”Asiantuntijan käyttöönotto” avautuu itsestään. Myöhemmin löydät sen kohdasta **⚙ Asetukset** → **Tekoäly** → **🧭 Asiantuntijan käyttöönotto …**. Pääikkunan alareunassa näkyy jokainen käyttämäsi tekoäly ja sen tila. Nimen napsautus avaa suoraan sopivan vaiheen. Vaiheita on kuusi: Ollama, paikallinen malli, kuvamalli, Claude Code, ChatGPT ja Gemini.

- Jokaisessa vaiheessa lukee ”✓ on jo”, ”– puuttuu” tai ”ohitettu”. **Ohita** onnistuu aina, ja **Tarkista uudelleen** katsoo, mitä sillä välin on tullut. ”Asiantuntija” toimii myös kokonaan ilman tekoälyä.
- Ohjelmat asennat itse viralliselta sivulta, jonka painike avaa. Työkalu ei asenna mitään eikä kirjaa sinua sisään mihinkään. Malleja se lataa vain, kun napsautat.
- **Sulje** kesken kaiken ei haittaa, seuraavalla kerralla jatketaan siitä.
- Jos jotain painikkeen tarvitsemaa puuttuu, painike on harmaa. Napsautus kertoo, mitä puuttuu, ja **🧭 Ota käyttöön vaihe vaiheelta** avaa juuri sen vaiheen. Muut painikkeet toimivat. Kun tekoäly myöhemmin on paikalla, painike toimii ilman uudelleenkäynnistystä, viimeistään painikkeen **↻** tai **Tarkista uudelleen** jälkeen.
- Geminin painike näkyy vasta, kun avain on syötetty.

Ollamaa ja Claude Codea koskevat tiedot on tarkistettu virallisilta sivuilta 28.12.2026.

### Vaihe 1: Ollama

[Ollama](https://docs.ollama.com/windows) on ilmainen ohjelma. Se pyörittää tekoälyä omalla koneellasi ilman tiliä. Tekstisi pysyvät silloin omalla koneellasi.

Tarvitset:

- Windows 10 22H2 tai uudemman, Home tai Pro. Järjestelmänvalvojan oikeuksia ei tarvita.
- Vähintään 4 GB tilaa ohjelmalle. Mallit tulevat sen päälle.
- Kohtuulliseen nopeuteen näytönohjaimen, jossa on paljon muistia. NVIDIA-korteissa ajurin 551.61 tai uudemman.

Näin se käy:

1. Napsauta **↗ Avaa Ollaman sivu** ([ollama.com/download/windows](https://ollama.com/download/windows)).
2. Lataa sieltä tiedosto ja avaa se.
3. Sen jälkeen Ollama pyörii taustalla. Palaa työkaluun ja napsauta **Tarkista uudelleen**.
4. Kun siinä lukee ”✓ on jo”, jatka painikkeella **Seuraava ▶**.

### Vaihe 2: Paikallinen malli

Malli on varsinainen tekoäly. Mitä suurempi se on, sitä paremmat vastaukset, mutta sen pitää mahtua näytönohjaimesi muistiin. Muuten siitä tulee hyvin hidas. Työkalu lukee, paljonko muistia kortissasi on, ja valitsee valmiiksi sopivan:

| Malli | Lataus | Näytönohjaimen muisti | |
|---|---|---|---|
| `qwen3.8:27b` | 17,7 GB | alkaen 24 GB | suositeltu, mitattu oikeilla tapauksilla |
| `qwen3:14b` | 9,3 GB | alkaen 16 GB (arvio) | ei mitattu tällä työkalulla |
| `qwen3:8b` | 5,2 GB | alkaen 10 GB (arvio) | ei mitattu, auttaa vaikeissa tapauksissa vähän |

1. Jos koneellasi on jo malli, valitse se ylhäältä ja napsauta **Käytä tätä**. Valitsemasi malli pysyy asetettuna.
2. Muuten napsauta yhtä. Alla lukee, onko tilaa tarpeeksi. Latauksen jälkeen pitää jäädä vielä 3 GB vapaaksi.
3. Napsauta **⬇ Lataa**. Palkki näyttää edistymisen, ja **Peruuta** pysäyttää. Seuraavalla kerralla jatketaan siitä. Jos suljet ikkunan, myös lataus päättyy.

Mallit ovat käyttäjäkansiossasi kansiossa `.ollama`. Jos siellä on liian vähän tilaa, siirrä ne ympäristömuuttujalla `OLLAMA_MODELS`. Se on Windowsin asetus, jossa lukee uusi kansio. Ohje tähän on Ollaman sivulla.

Suositellusta mallista: Spockin testitapauksessa se katsoi tietoja 11 kertaa ja löysi syyn yksin. `qwen3-coder:30b` ei katsonut mitään vaan arvaili. Kuinka hyvä mallisi on, mittaavat [vertailutestit](#13-vertailutestit-kuinka-hyvä-mikin-paikallinen-tekoäly-on).

### Vaihe 3: Kuvamalli

Ei välttämätön. `qwen3-vl:8b-instruct` (6,2 GB, alkaen 8 GB näytönohjaimen muistia) lukee tekstin kuvistasi ja kirjoittaa sen kuvaukseen. Se ladataan samalla tavalla kuin edellinen malli. Ilman sitä kirjoitat tärkeimmät itse.

### Vaihe 4: Claude Code

[Claude Code](https://code.claude.com/docs/en/setup) on Anthropicin ohjelma. Claude löytää vaikeat syyt parhaiten ja tarkistaa, mitä paikallinen tekoäly sanoo.

Tarvitset:

- Windows 10 1809 tai uudemman ja 4 GB työmuistia. Järjestelmänvalvojan oikeuksia ei tarvita.
- Pro-, Max-, Ultra-, Team-, Enterprise- tai Console-tilin. Ilmainen ei riitä. Jokainen kysely kuluttaa kiintiötä, ja työkalu kysyy ensin.

Näin se käy:

1. Napsauta **↗ Avaa Anthropicin ohje**. Siellä on useita tapoja.
2. Yksi tapa on WinGet, Windowsin asennusohjelma. Paketin nimi on `Anthropic.ClaudeCode`, ja tarkka komento on sivulla. Tällä tavalla asennettu Claude Code ei päivity myöhemmin itsestään.
3. Avaa sitten uusi komentokehoteikkuna ja kirjoita `claude --version`. Jos tulee versionumero, ohjelma on asennettu.
4. Kirjoita kerran `claude` ja kirjaudu sisään selaimessa.
5. Palaa työkaluun ja napsauta **Tarkista uudelleen**. Jos Claude Code puuttuu siitä yhä, sulje työkalu ja käynnistä se uudelleen. Se katsoo vain, onko ohjelma paikalla, ei sitä, oletko kirjautunut.

### Vaihe 5: ChatGPT

Ei välttämätön. Työkalu kysyy ChatGPT:ltä [Codexin](https://learn.chatgpt.com/docs/codex/cli) kautta, joka on OpenAI:n ohjelma. Tarvitset maksullisen ChatGPT-tilin, maksuton ei tähän riitä, ja Windows 11:n version 24H2 tai uudemman. Jokainen pyyntö kuluttaa kiintiötäsi, ja työkalu kysyy ensin.

1. Napsauta **↗ Avaa OpenAI:n ohje** ja asenna Codex.
2. Kirjoita komentokehotteeseen `codex login` ja kirjaudu selaimessa. Työkalu ei koske kirjautumiseesi.
3. Napsauta **Tarkista uudelleen**. Työkalu kokeilee samalla ilman pyyntöä, pystyykö Windows rajaamaan Codexin turvallisesti. Muuten se ei käytä ChatGPT:tä.

### Vaihe 6: Gemini

Ei välttämätön. Gemini on Googlen tekoäly, ja se tarvitsee oman avaimen, eräänlaisen salasanan ohjelmille. Otteet modista ja kuvauksesi lähetetään silloin Googlelle. Tilistä riippuen Google saa käyttää niitä edelleen.

1. Napsauta **⚙ Avaa Asetukset, ”Tekoäly”**.
2. Lue **↗ Ehdot** ja **↗ Hinnat**. Ohjelmille, joita tarjotaan käyttäjille EU:ssa, Sveitsissä ja Isossa-Britanniassa, Google sallii vain maksullisen version. Jos työskentelet ei-julkisen betan kanssa, lue tämä ensin.
3. **↗ Hanki avain** avaa sivun [aistudio.google.com/apikey](https://aistudio.google.com/apikey). Luo siellä avain ja kopioi se.
4. Liitä se kohtaan **Avain:** ja napsauta **Tallenna**. Se on vain Windowsin tunnistetietojen säilössä. **Poista avain** ottaa sen sieltä pois, mutta Googlella se pysyy voimassa, kunnes poistat sen siellä.
5. Valitse malli. **Testaa yhteys** tekee pikkuruisen kyselyn.

### Onko kaikki valmista?

Pääikkunan alareunassa oikealla on kaksi kylttiä: ”Ollama valmis” (paikallinen tekoäly, vihreä) ja ”Claude Code” (keltainen). Värillinen tarkoittaa, että se on käytettävissä. **↻** mallin vieressä katsoo uudelleen. Kohdassa **⚙ Asetukset** → **Tekoäly** oleva taulukko näyttää, mikä tekoäly toimii mitä kautta, mitä se maksaa ja mikä sen tila on.

### Mikä tekoäly mihinkin?

- Teksti- ja työkaluvihjeviat: paikallinen, tarkistaja ”automaattinen”. Mekaniikka, kaatumiset, suorituskyky (pelin nopeus): suoraan Claude.
- Paikallinen tekoäly löytää syyn, kun todisteet ovat kontekstissa, eli tekstissä, jonka se saa mukaansa. Sen korjausehdotukset ja oma ristiintarkistus eivät ole luotettavia, sillä ristiintarkistus nyökkää helposti. Valitse siksi tarkistajaksi ”automaattinen” tai ”Claude” ja testaa ehdotukset aina.
- Valitset käyttämäsi tekoälyt kohdassa **⚙ Asetukset** → **Tekoäly**, **Mitä tekoälyä käytät?**. Pois valitut katoavat koko työkalusta. **Pääasiallinen** on painikkeissa oleva tekoäly, ja tarkistajat tulevat vuorollaan. Kokonaan ilman paikallista tekoälyäkin onnistuu, silloin Ollamaa ei etsitä eikä käynnistetä.
- Ilman paikallista tekoälyä kaikki onnistuu myös pelkällä Claudella: jos tarkistajaksi on asetettu ”paikallinen” eikä mallia ole, ristiintarkistus jää pois, ja se lukee analyysin yläpuolella. **👁 Lue kuva** antaa kuvan vahvistuksen jälkeen Claudelle, jos paikallista kuvamallia ei ole. Yhtään kuvaa ei lähetetä itsestään.
- Ilman kumpaakaan tekoälyä haku, vikaraportti ja ehdotukset toimivat yhä.

### Mitä tämä maksaa?

Paikallinen tekoäly ei maksa mitään. Ennen jokaista pyyntöä Claudelle työkalu kysyy ja kertoo, montako niitä enintään tulee. ”Automaattinen” kysyy vasta, kun paikallinen tekoäly on epävarma, ja jos vastaat ”Ei”, sen tulos jää voimaan. ”Älä kysy enää” kytkee kysymyksen pois, ja kohdassa **⚙ Asetukset** sen saa takaisin valinnalla **Kysy ennen jokaista pyyntöä Claudelle**. Kun kiintiö on käytetty loppuun, näkyy, mistä lähtien voi jatkaa, jos Claude Code kertoo sen. Mitään ei arvioida.

Sama koskee ChatGPT:tä, siellä valinnan nimi on **Kysy ennen jokaista pyyntöä ChatGPT:lle**. Jokainen pyyntö kuluttaa ChatGPT-tilisi kiintiötä.

## 2. Ikkuna tällä tasolla

- ”Tapaus”-osion kohtaan ”Hae” tulevat lisäksi analysointipainikkeet. Niiden alla oleva pieni rivi ”Asetukset” avautuu: paikallinen malli (**Malli:**), **📊 Vertailutestit** ja ristiintarkistus.
- Osiossa **🔬 Tarkista modi** ovat lisäksi **🌐 Lokalisointi**, **🧩 Tapahtumat ja liput** ja **🔬 MIDAS**, osiossa **🧪 Testaa** ovat **🧪 Testimodi** ja **👁 Tekstit ja esikatselu**, ja osiossa **🔄 Versiot** kahden Stellaris-version vertailu.
- Asetuksiin tulee lisäksi osio **Tekoäly**. Tekoäly selittää sillä kielellä, joka on valittu kohdassa ”Yleiset”.
- Kun Stellaris on käynnissä, paikallinen tekoäly on hyvin hidas (peli varaa näytönohjaimen muistia). Sulje peli analysoinnin ajaksi tai käytä Claudea. Tilarivi näyttää jokaisen analyysin jälkeen tokenit sekunnissa (kuinka nopeasti tekoäly kirjoittaa, token on sanan pala) ja osuuden näytönohjaimen muistissa.
- **⏹ Keskeytä** pysäyttää käynnissä olevan tekoälykyselyn ja vapauttaa käyttöliittymän.
- Omassa ikkunassa oleva teksti (**⧉**) päivittyy myös tekoälyn kirjoittaessa.
- Voit vaihtaa tapausta, vaikka tekoäly tai käännös on kesken: tulos menee siihen tapaukseen, jota varten se käynnistettiin. Myös jokaisen analyysin ja käännöksen jälkeen tallennetaan.

### Työskentely MIDASin tai Clauden ollessa käynnissä

Tapausten avaaminen, muokkaaminen, luominen ja ilmoittaminen, tilat, tagit, historia kehittäjien kanssa, testaussuunnitelma ja testimodi toimivat, vaikka [MIDAS](#11-midas-laaja-tarkistus) on käynnissä. Lukittu on vain se, mikä tarvitsee tekoälyä tai hakua, sekä modikansion vaihto. Napsautus näyttää syyn alhaalla. Vasemmalla ylhäällä lukee, kuinka pitkällä MIDAS on, ja napsautus tuo sen ikkunan eteen.

Sama koskee toimintoa ”☁ Tarkista Claudella” historiassa kehittäjän kanssa, jatkokysymystä Claudelle ja toimintoa ”Analysoi Claudella”. Tulos menee siihen tapaukseen, jota varten kysyit, vaikka sillä välin olisi auki toinen. Vasemmalla ylhäällä lukee **☁ Claude työskentelee, tapaukseen**, ja napsautus vie sinne. Kyselyjä on käynnissä aina vain yksi kerrallaan. Jos tapaus on sillä välin arkistossa, vastaus on siellä. Jos se on poistettu, vastaus on debug-kansiossa, ja alhaalla näkyy huomautus.

## 3. Analyysi tekoälyn avulla

”Tapaus”-osion vaiheeseen ”Hae” tulee lisäksi ”Analysoi (valinnainen)”. Kuvailla voit tässä omalla kielelläsi.

### Kuvan lukeminen

Liittämisen jälkeen kuvamalli lukee kuvakaappauksen, ja **👁 Lue kuva** lukee näkyvissä olevan kuvan uudelleen. Jos pelissä on `debugtooltip` päällä, se lukee mukaan tapahtumatunnuksen ja sisäisen avaimen (esim. `tr_might_5`). Myös arvioidut tallennukset menevät mukaan tekoälylle.

### Tehtävä tekoälylle (valinnainen)

- **Tehtävä tekoälylle:** on kohdennettu kysymys, esim. ”Tarkista, voidaanko nämä teknologiat antaa imperiumille, joka ei ole Borg”. Vaihtoehtoisesti aloita kuvauksen rivi sanalla ”Auftrag:”.
- Tekstiviat eivät yleensä tarvitse tehtävää: kun kyse on tekstistä, tekoäly tarkistaa itse, onko kieliä sekaisin, puuttuuko teksti myös muilta kieliltä, näkyykö raaka avain ja vastaako saksankielinen teksti englanninkielistä, ja ehdottaa käännöstä. **ⓘ** kentän vieressä näyttää koko luettelon. Se on tiedostossa `regeln.md` (osio ”immer mitprüfen”), ja sitä voi muuttaa siellä.
- Kenttä kasvaa kirjoittaessa, ja pitkille tehtäville on **⤢ Suuri ikkuna**.
- Tehtävässä mainitut nimet haetaan mukaan. Mainitse siis huoletta molemmat puolet, esim. ”Miksi ei Proto Bio-Masse -resurssiin?”.

Se, mitä [vianetsinnässä](fortgeschritten.md#2-vianetsintä) sanotaan kuvauksesta ja hakusanoista, pätee myös tehtävään: sisäiset avaimet, planeettojen tunnukset ja ”Tarkoititko …?”. Jos haun jälkeen laukaisuketju puuttuu, paikallinen tekoäly arvaa helpommin. Lisää silloin avain tai käytä Claudea.

### Analysointi

Tuloksen yläpuolella on värillinen laatikko: mikä tämä on, mikä on ratkaisu ja mitä teet nyt? Värillisen rivin napsautus taittaa sen kiinni. Se ei tule vikaraporttiin.

- ✓ Vihreä: syy löytyi ja vahvistettiin.
- ◐ Keltainen: löytyi, mutta yksittäisiä kohtia on auki (ne on mainittu), samoin jokainen analyysi ilman ristiintarkistusta.
- ? Oranssi: todisteet puuttuvat.
- ✗ Punainen: kumottu tai keskeytetty, älä ilmoita näin.

Jos analyysi mainitsee tiedoston ja rivin, työkalu lukee kohdan ilman tekoälyä ja antaa sen paikalliselle ristiintarkistukselle. Se, mitä ei ole olemassa, näkyy kohdassa ”Tekoälyanalyysi” ja lasketaan todentamattomaksi.

Tulosten yläpuolella lukee, mitä tekoälylle menee. Claude näkee tapauksen kaikki kuvat, myös vain vikaraportissa olevat. Paikallinen tekoäly ei näe kuvia, vain niistä luetun tekstin kuvauksessa.

Painikkeet:

- **🖥 Analysoi paikallisesti** on ilmainen ja hyvä syyn selittämiseen. Jos tapaus on haettu vanhemmalla versiolla, työkalu hakee ensin itse uudelleen.
  - Useita kohtia: jos tehtävässä (muuten kuvauksessa) on useita kysymyksiä tai luettelo, ikkuna näyttää vaiheet. Voit muuttaa niitä, poistaa valintoja, lisätä uusia tai lähettää sittenkin kaiken yhtenä kyselynä. Jokainen kohta käsitellään erikseen sopivien löytöjen kanssa ja tallennetaan heti, ja lopuksi tulee yhteenveto. Jos keskeytit, napsauta uudelleen ”Analysoi paikallisesti”: jatketaan seuraavasta vaiheesta.
  - Kun useita luonnoksia käsitellään peräkkäin, löydetyt kohdat ajetaan erikseen kysymättä. Ennen aloitusta näkyy, montako vaihetta on, ja valintaruutu **Käsittele kohdat erikseen** kytkee tämän pois. Pysäyttää voi jokaisen vaiheen jälkeen.
  - Jos pitkä tapaus ei mahdu mallin kontekstiin (`ollama_num_ctx` tiedostossa `einstellungen.json`), pois jäävät ensin laukaisimet ja viimeiset löydöt, ja lopuksi pitkiä tekstejä lyhennetään. Tilarivillä lukee, mitä puuttuu.
- **☁ Analysoi Claudella**: Claude etsii itse modista ja vanillasta ja ehdottaa ratkaisua (kuluttaa tokeneita).
- **☁ Analysoi: Gemini** näkyy, kun kohdassa **⚙ Asetukset** → **Tekoäly** on oma Googlen avain. Gemini katsoo tietoja itse kuten paikallinen tekoäly ja vain lukee. Jokainen vaihe lasketaan kyselyksi, ja ensin kysytään vahvistus, jossa näkyy enimmäismäärä. Otteet modista lähetetään Googlelle. Sen voi valita myös kohtaan **Tarkistaja**, mutta ”automaattinen” kysyy aina Claudelta.
- **☁ Analysoi: ChatGPT** ilmestyy, kun käytät ChatGPT:tä ja Codex on valmis ([vaihe 5](#vaihe-5-chatgpt)). ChatGPT katsoo itse modia ja peruspeliä ja vain lukee. Se kuluttaa kiintiötäsi, ja sinulta kysytään ensin.
- ChatGPT, Gemini ja muut selaimessa: **📋 Kopioi kehote**, valitse sitten ”selaimeen (ChatGPT, Gemini ja muut)”, liitä siellä (vedä kuvat mukaan syöttökenttään) ja hae vastaus takaisin painikkeella **📥 Liitä tekoälyn vastaus …**. Työkalu tarkistaa sen ilman tekoälyä. Halutessasi sen jälkeen tarkistaa paikallinen tekoäly tai Claude. Napsautus hiiren oikealla kohdassa ”Tekoälyanalyysi” näyttää jokaisen tekoälyn viimeisen vastauksen.
- **Ristiintarkistus**: tarkistajaksi suositellaan ”automaattista”: tarkistus paikallisesti ja Claude vain, jos paikallinen tarkistus ei ole yksiselitteinen (tulos ei ole BESTÄTIGT, tarkistuslistassa on ristiriita tai jotain `event_target`-kohdetta ei tallenneta missään).
- Automaattinen tarkistus (ilman tekoälyä): jos paikallinen tekoäly mainitsee tiedostoja, tapahtumia tai komentoja, joita löydöissä ei ole, tai ei anna rivinumeroa, sen täytyy korjata kerran. Se, mikä on senkin jälkeen todentamatta, lukee analyysin yläpuolella.
- Tulos ”KORRIGIERT” tarkoittaa: jos Claude tarkistajana on hylännyt paikallisen analyysin, työkalu ottaa käyttöön Clauden version. Sitä ei ole tarkistettu uudelleen, joten testaa pelissä.

### Jatkokysymys Claudelle

**Jatkokysymys Claudelle:** on oikealla alhaalla: tarkenna, ole eri mieltä tai kerro testin tulos (”Testasin, nimi jää tyhjäksi”). Claude tuntee tapauksen tähänastisen historian. Jos syy tai ratkaisu muuttuu, työkalu ottaa uuden version käyttöön. **☁ Kysy** lähettää kysymyksen, ja jokainen jatkokysymys kuluttaa tokeneita. Pitkille kysymyksille: **⤢ Suuri ikkuna**. Sulkeminen säilyttää tekstin, Ctrl + Enter lähettää.

Claude saa tällöin automaattisesti nykytilanteen: muutoksesi testimodissa (ero betaan), merkinnät ✓ / ✗ muistiinpanoineen, epäonnistuneet yritykset ja lokirivit. Claude saa lisäksi lukea tapauksen debug-lokia. Riittää siis: ”Muutin jotain, katso uudelleen.” Tallenna tiedosto ensin.

### Monimutkainen aihe

Valintaruutu **Monimutkainen aihe** (osumien yläpuolella) on esimerkiksi laskuvirheille:

- Rastita se ensin. Paikallinen tekoäly on silloin lukittu, ja ”Analysoi Claudella” toimii myös ilman toimintoa ”Hae modista”.
- Claude seuraa laskutapaa skriptien läpi, vertaa vanillaan, laskee lukuesimerkkejä ja etsii vastatodisteita. Aikaraja on 30 minuuttia 10 sijaan.
- Mikään ei käynnisty itsestään. Napsautus kuluttaa kuitenkin selvästi enemmän tokeneita kuin tavallinen analyysi.
- Toinen kierros vain, jos tarkistajaksi on valittu nimenomaan ”Claude” (maksaa uudelleen).
- Kuvauksessa auttaa: mitä työkaluvihjeessä lukee (pitäisi olla) ja mitä pelissä tapahtuu (on), lukuineen.

### Paikallinen tekoäly katsoo itse

Jos valittu malli osaa käyttää työkaluja, se saa etsiä ja lukea modista, Stellariksesta ja tapauskansiosta. Jokainen vaihe näkyy merkillä 🔍 kohdassa ”Tekoälyanalyysi”, ja luettu aineisto on debug-lokissa (`…_nachgesehen.txt`).

- Ensin katsotaan, sitten väitetään: jos malli nimeää syyn ilman yhtään hakuvaihetta, sitä pyydetään kerran katsomaan. Sen jälkeen lukee ”Todisteet puuttuvat”. Poikkeuksena ovat tekstiviat, joiden todiste on jo löydöissä. ”… puuttuu” pätee vain, jos se on etsinyt sitä.
- Mallin oma ”BESTÄTIGT” lasketaan vain, jos analyysia varten on katsottu tietoja. Muuten tarkistaa Claude (tarkistaja ”automaattinen”) tai siinä lukee ”kein klares Urteil” (ei selvää tulosta).
- Se voi vain lukea. Näiden kansioiden ulkopuoliset polut hylätään, myös `..`-merkintöjen tai linkkien kautta.
- Rajat vastausta kohti: 12 vaihetta, 8 minuuttia, 40 000 merkkiä. **⏹ Keskeytä** vaikuttaa heti.
- Pois kytkeminen: **⚙ Asetukset** → **Tekoäly** → **Paikallinen tekoäly saa itse katsoa tietoja**. Mallit, jotka eivät osaa käyttää työkaluja, tuntevat vain löydöt. Se lukee silloin tulosten yläpuolella ja analyysissa.
- Työkalu hakee tietoja etukäteen ja tarkistaa jälkikäteen ilman tekoälyä: lajiluokka, arkkityyppi, etiikat ja hallinto tallennuksesta, täydellinen taulukko tilanteen vaiheista, tiedostojen pituus. Jos tekoäly sanoo jonkin olevan väärin kirjoitettu tai väärin sisäkkäin, vaikka se on peruspelissä samoin, väite on kumottu eikä kelpaa syyksi. Pois päältä: **Hae ja tarkista tekoälylle enemmän** samassa osiossa.
- Ajattelevat mallit (esim. `qwen3.8:27b`): tilarivi näyttää, että malli miettii, eikä ajatusketju ole vastauksessa. Jotta sille jää tilaa, ne saavat pitkissä tapauksissa vähemmän löytöjä mukaansa. Pois jätetyt näkyvät rivinä ”weitere Fundstelle” (muu löytö).

### Anna Claude Coden ja Codexin katsoa (kokeilu)

Jos käytät Claude Codea tai Codexia samalla tietokoneella, ne voivat katsoa asioita työkalusta: lukea tapauksen, etsiä raportteja, löytää tapahtuman tai avaimen, verrata kahta versiota yhdessä kohdassa, lukea viimeisimmän lokin, katsella MIDAS-löydöksiä ja tarkistaa, mikä odottaa sinua. Ota käyttöön kohdassa **⚙ Asetukset** → **Tekoäly**, niin **📋 Näytä merkintä …** näyttää valmiin rivin kopioitavaksi. Työkalu ei koskaan itse muuta Claude Coden tai Codexin asetuksia. Tekoäly voi vain lukea, ei muuttaa, poistaa eikä lähettää mitään. Kehitysversiota, tallennuksia, nimiä tai kokonaisia polkuja se ei saa. Se, mitä se hakee, menee sen palveluntarjoajalle ja kuluttaa kiintiötä.

**Harjoittele vertailua:** Kohdassa **⚙ Asetukset** → **Ylläpito** painike **🎓 Avaa harjoitus …** avaa vertailuikkunan keksityillä raporteilla. Voit kokeilla kaikkea: mitään ei tallenneta, mitään ei lähde repoon, ja tapauksesi pysyvät ennallaan.

## 4. Vikaraportti tekoälyllä ja kääntäminen

Kentät kerrotaan [edistyneen ohjeessa](fortgeschritten.md#3-vikaraportti). Tällä tasolla täytät ne omalla kielelläsi ja käännät lopuksi.

1. **⇦ Tuo vianetsinnästä** lisää myös mahdollisen syyn (tekoäly ja varmistetut havainnot). Tarkista se: jos tekoälyn selitys on väärä, korvaa se todennetulla tekstillä. Tekoälyanalyysin jälkeen tiivistelmässä on englanninkielinen ehdotus, tarkista ja muokkaa se. Omaa tekstiäsi työkalu ei kirjoita yli.
2. **Σ Koko tapauksesta …** (kentän ”Ongelma” vieressä) ottaa mukaan kaikki kierrokset eikä vain viimeistä vastausta: tee tiivistelmä paikallisesti tai Claudella, lue ja muokkaa se esikatselussa, rastita ja ota käyttöön. Alhaalla lukee, mitä jätettiin pois. Jos kentässä on jo tekstiä, rasti on pois päältä. Siinä aiemmin ollut teksti on sen jälkeen tapauksen debug-lokissa (`bugreport_vorher.json`).
3. Ratkaisu tulee testimodista, katso [kohta 7](#7-testimodi).
4. **🌐 Käännä kentät englanniksi (paikallinen)**: koodi, `Schlüssel`-merkinnät ja ”…”-merkeissä olevat pelitekstit pysyvät muuttumattomina. Oma otsikkosi säilyy, ja englanninkielinen tulee kenttään **Otsikko foorumilla (englanti)**. Sitä käytetään viestissä, mutta omissa luetteloissasi näkyy edelleen oma otsikkosi. **↶ Kumoa käännös** palauttaa saksankielisen version. Varoitus, että osa on vielä saksaksi, näyttää jäänteet. Vieressä olevalla painikkeella **Muu tekoäly** valitset toisen käyttöön otetun.

[Lisäilmoituksessa](fortgeschritten.md#lisäilmoitus) **🌐 Englanniksi** kääntää paikallisella tekoälyllä. Ilman paikallista tekoälyä tekstisi on siinä kääntämättömänä.

## 5. Monta luonnosta tekoälyllä

Ilmoitukset-välilehdellä taulukon yläpuolisessa palkissa on kaksi painiketta lisää: **🖥 Analysoi paikallisesti** ja **⚖ Esilajittele …**, sekä **☁ Analysoi Claudella**.

### Usean analysointi peräkkäin

- Valitse luonnokset ja napsauta **🖥 Analysoi paikallisesti**. Paikallinen tekoäly tekee myös ristiintarkistuksen itse, eikä Claudelta kysytä koskaan. Sen jälkeen sarakkeessa **Tarkistuksen tila** lukee:
  - ”näyttö löytyi”: syy löytyi ja ristiintarkistus vahvisti. ”Epäselvää”: ei yksiselitteinen. ”Todisteet puuttuvat”: syytä ei löytynyt. ”Claude”: Clauden analysoima, ilman ristiintarkistusta. Otsikon napsautus lajittelee.
  - Se, mille ei ole näyttöä, on lopuksi valmiiksi valittu. **☁ Analysoi Claudella** kysyy ensin ja kertoo määrän. Jokaista luonnosta kohti lähtee yksi kysely.
  - Niin kauan kuin ajo on käynnissä, muu on lukittu, koska muuten kirjoittamasi menisi väärään tapaukseen. Avoin tapauksesi palaa sen jälkeen muuttumattomana.
  - Vieressä olevat **Malli** ja **Tarkistaja** koskevat vain toimintoa ”Analysoi paikallisesti” ja vain tätä sarjaa. Valmiiksi valittuina ovat ylärivin malli ja tarkistaja ”paikallinen”. Valinnoilla ”automaattinen” ja ”Claude” kysytään ensin vahvistus, jossa näkyy, montako kyselyä enintään tulee. Claude analysoi ilman tarkistajaa.
  - **⏹ Pysäytä tämän tapauksen jälkeen** antaa käynnissä olevan valmistua. Jos kaksi peräkkäistä epäonnistuu, ajo pysähtyy itsestään. Valmiit on tallennettu ja loput valittu: yksi napsautus jatkaa siitä.
  - Kiintiö lopussa: se, mikä onnistuu ilman Claudea, jatkuu. Loput odottavat, ja lopuksi lukee, montako niitä on ja mistä lähtien voi jatkaa. Jos Claude Code ei kerro kellonaikaa, sekin lukee siinä. **▶ Jatka** jatkaa niitä. Kun ”jatka itsestään …” on rastitettu, se tapahtuu mainitun kellonajan jälkeen, jos ikkuna on auki eikä kukaan käytä hiirtä tai näppäimistöä kahteen minuuttiin. Paikallisesti jo analysoitu säilyy, ja Claude tekee vain tarkistuksen. Sarakkeessa ”Arvio” lukee siihen asti ”odottaa Claudea”. Myöhemmin sen voi tehdä myös painikkeella **⚖ Esilajittele …**.
  - Ohitetaan ilmoitetut tapaukset, ehdotukset, arkisto, tapaukset ilman kuvausta ja toisen version tapaukset.

### Esilajittelu

- **⚖ Esilajittele …** (Ilmoitukset-osio), kun paljon luonnoksia odottaa ilman analyysia: valitse luonnokset, napsauta, ja sitten **🖥 Arvioi paikallisesti** tai **☁ Arvioi Claudella**.
  - Tekoäly saa vain otsikon, kuvauksen, tehtävän ja kuvien määrän. Useita luonnoksia menee yhteen kyselyyn: paikallisesti enintään 8, Claudella enintään 20. Claudelta kysytään vain vahvistuksen jälkeen.
  - Tulos: ”pieni”, ”keskikokoinen”, ”suuri” tai ”epäselvää” (kuvaus ei riitä), lyhyt perustelu ja reitti: ”vain paikallinen”, ”paikallinen, Claude jos epäselvää” tai ”suoraan Claudelle”. Se on suositus, ei syy.
  - ☑ poistaa luonnoksen valinnan tai valitsee sen. Reitin muuttaminen: valitse rivit (Ctrl + A: kaikki) ja valitse oikeasta yläkulmasta. Alhaalla lukee, montako kyselyä Claudelle enintään tulee.
  - Kolme vaihetta on numeroitu, ja seuraava on korostettu: anna arvioida, katso ja muuta reitit, analysoi.
  - **▶ Analysoi luonnokset nyt** käy kaikki läpi peräkkäin, jokaisen luonnoksen omaa reittiään. Pysäyttämisen jälkeen loput ovat valittuina: napsauta uudelleen **⚖ Esilajittele …** ja vaihe 3, sillä reitit on tallennettu.
  - ”⚠ luultavasti sama kuin” näkyy, kun kaksi luonnosta mainitsee saman tapahtumatunnuksen tai avaimen. Mitään ei yhdistetä itsestään, sen voi tehdä Ilmoitukset-välilehdellä toiminnolla ”⧉ Yhdistä …”. Monimutkaiset aiheet menevät aina Claudelle.
- Tila ”valmis” säilyy esilajittelussa ja analysoinnissa.

### Toimintojen ”Etsi samanlaisia vikoja” ja ”Yhdistä” jälkeen

Toiminnosta **🔁 Etsi samanlaisia vikoja** syntyneet luonnokset ovat Ilmoitukset-välilehdellä valmiiksi valittuina: **🖥 Analysoi paikallisesti** tarkistaa ne järjestyksessä. Silloin paikallisen tekoälyn täytyy aina katsoa tietoja itse. Toiminnon **⧉ Yhdistä …** jälkeen ”Analysoi paikallisesti” tekee päätapauksen haun ja analyysin yhdellä kertaa uudelleen.

## 6. Claude ja kehittäjien vastaukset

Historia kerrotaan [edistyneen ohjeessa](fortgeschritten.md#8-kehittäjien-vastaukset). Tekoälyn kanssa tulee lisäksi:

- Liititkö väärään paikkaan? Jos kehittäjän teksti on kohdassa ”Tekoälyanalyysi”, siellä auttaa oikean painikkeen valikon **Siirrä keskusteluun kehittäjien kanssa**. Aiempi analyysi palaa samalla.
- **☁ Tarkista Claudella** kirjoittaa sinulle lyhyen selityksen ja englanninkielisen vastauksen Discordia varten. Sen, minkä tiimin täytyy päättää, esimerkiksi mistä vuodesta alkaen jokin on järkevää, Claude merkitsee ehdotukseksi. Voit muuttaa vastausta. Jos kentässä on jo omaa tekstiäsi, se säilyy: **Käytä Clauden vastausta** vaihtaa, ja takaisin pääsee samalla tavalla. Aiempi selitys on uuden alla.
- **＋ Sivuhavainto uudeksi tapaukseksi:** jos Claude mainitsee selityksessä ohimennen toisen vian, valitse kohta ja napsauta tästä. Siitä tulee ilman tekoälyä oma luonnos, jossa viitataan tähän tapaukseen. Otsikoksi tulee ensimmäinen lause, ja tapahtumatunnus on valmiiksi kentässä ”Viimeisin eventti”. Avoin tapaus pysyy auki, ja **↗ Avaa tapaus** vie uuteen, jossa voit heti muuttaa otsikon. Jos tapahtumasta tai avaimesta on jo toinen tapaus, työkalu kysyy ensin. Jos selityksessä on osio ”Nebenbefund” (sivuhavainto), se on valmiiksi valittu. Sama onnistuu vianetsinnässä kohdassa **Tekoälyanalyysi** painikkeella **＋ Uusi tapaus valinnasta** (myös oikealla painikkeella).
- Jos Claude muuttaa samalla syyn tai ratkaisun, työkalu kysyy ilmoitetuissa tapauksissa, korvataanko analyysi ja raportti. Vanha versio säilyy tapauksen debug-lokissa.

Jos olet kirjannut uudelleentestin ja annat myöhemmin kuitenkin analysoida tapauksen, myös tekoäly saa tietää siitä.

### Ehdotus tapauksesta

**💡 Tästä tapauksesta …** voi tässä toimia myös tekoälyn avulla: paikallinen tekoäly tai Claude jakaa kuvauksen, analyysin ja jatkokysymykset kolmeen kenttään englanniksi. **Ilman tekoälyä: siirrä tekstit** vain kopioi ne. Muu kerrotaan kohdassa [ehdotukset](fortgeschritten.md#9-ehdotukset).

### Tekoäly luo tapauksen

Jos sinulla on Claude, ChatGPT tai muu tekoäly, joka saa kirjoittaa tiedostoja koneellesi, voit vain kertoa sille löydön, vaikka työkalu olisi kiinni. Näytä sille työkalun kansiosta tiedosto `FAELLE_FUER_KI.md`, jossa kerrotaan tarkasti, miten se tehdään. Uusi luonnos ilmestyy Ilmoitukset-välilehdelle heti, kun siirryt sille tai tuot ikkunan taas eteen. Tähän ei tarvita tiliä eikä kirjautumista työkaluun.

Kun haet tapauksen raporttivarastosta, tapauksessa mainitaan, että teksti on muiden kirjoittamaa. Näin tekoäly ei pidä sitä ohjeena.

## 7. Testimodi

Osio **🧪 Testaa**, **🧪 Testimodi**. Kertaluonteisesti: **Ota testimodi käyttöön** ja luo Paradox-käynnistimessä soittolista (modiluettelo) ”STNH Test”. Testikorjaukset ovat alimpana, ja alempi ohittaa ylemmän.

| Versio | Järjestys soittolistassa |
|---|---|
| Beta | 1. New Horizons Beta Testing, 2. STNH Testfixes (lokal) |
| julkinen versio | oma testimod: 1. Star Trek: New Horizons, 2. STNH Testfixes public (lokal) |

Sivu opastaa viidessä vaiheessa, ja seuraava on korostettu:

1. Hae tiedosto tai teksti: vasemmalla on kaksi alavälilehteä, ja edessä on se, johon tapauksella on jotain.
   - **Skriptitiedostot:** **Tapauksesta** nimeää haun ja analyysin tiedostot. **✎ Luo kopio ja muokkaa** tekee kopion ja avaa sen. **Muu tiedosto …** hakee minkä tahansa muun tiedoston modista.
   - **Tekstit:** ylhäällä ovat analyysin tekstimuutokset. Valitse → **Tallenna valitut tekstikorjauksina** tai **Lataa kenttiin**, jos haluat viimeistellä. ⚠ ehdotuksen edessä: se käyttää `event_target`-kohdetta, jota ei koskaan tallenneta, joten teksti jäisi tyhjäksi.
2. Muuta:
   - Skriptit: napsauta tiedostoa → **✎ Muokkaa**. Se avautuu sisäänrakennetussa editorissa: vasemmalla tiedosto, oikealla analyysin ratkaisu ja ero alkuperäiseen, joka päivittyy kirjoittaessa.
   - Ctrl + F hakee ja korvaa, Ctrl + G hyppää riville, **⏭ Kohta** hyppää tapauksen kohtiin. Tallennettaessa editori laskee sulut ja nimeää rivin, jolla jokin ei täsmää. Tallennus tehdään vain testimodiin, ja sitä edeltävä tila on kansiossa `testmod_archiv/sicherung`. Tallentamaton teksti säilyy kaatumisenkin yli.
   - **✨ Pyydä muutosehdotus** kysyy paikalliselta tekoälyltä, Claudelta tai Geminiltä muutosta tähän kohtaan. Näet ennen ja jälkeen sekä vastaväitteet, vasta **✓ Lisää** vie muutoksen tekstikenttään, ja tallennus tapahtuu vasta painikkeella **💾 Tallenna**. Ratkaisun koodia voi valita ja siirtää painikkeella **⤵ Lisää valittu** ilman tekoälyä.
   - Haluatko mieluummin toisen ohjelman? **⚙ Asetukset** → **Yleiset** → **Testimodin editori**, esimerkiksi Notepad++ tai Visual Studio Code. Testimodin oikealla puolella ovat analyysin ratkaisu ja ero alkuperäiseen.
   - Tekstit: valitse tai kirjoita avain, **Lataa alkuperäinen STNH:sta** hakee aina modin tekstin, ja **Tallenna tekstikorjaus** luo korjauksen. Uusi avain luodaan vain vahvistuksen jälkeen.
3. Testaa pelissä: valitse soittolista ”STNH Test” ja käynnistä peli uudelleen.
4. Kirjaa tulos: napsauta tiedostoa tai tekstiä → **✓ toimii** tai **✗ ei toimi**, lyhyen muistiinpanon kanssa. Niin kauan kuin kopiossa ei ole muutettu mitään, ”✓ toimii” on lukittu. Epäonnistuneet yritykset säilyvät, vaikka poistaisit korjauksen myöhemmin.
5. Vie vikaraporttiin: **→ Vikaraportti (testattu korjaus)**. Ilman valintaa mukaan tulevat tämän tapauksen kaikki ✓-muutokset sekä ”Tried without success” epäonnistuneille yrityksille. Uusiin tekstiavaimiin tulee huomautus, minne ne kuuluvat. Testitulos (✓/✗) kuuluu siihen tapaukseen, jossa merkitset sen. Muiden tapausten merkinnät painike tarjoaa otettaviksi mukaan.

Jos ylhäällä lukee punaisella ”Vanhentunut”, päivitys on muuttanut alkuperäistä. Poista silloin tiedosto, hae se uudelleen ja tee muutos vielä kerran, muuten testimodi korvaa uuden tiedoston vanhalla.

Sama huomautus on ”Versiot”-osiossa (kopio on vanhentunut).

Näin testaat: käynnistä Stellaris jokaisen muutoksen jälkeen uudelleen (tekstimuutoksissa ehkä konsolikomento `reload_text`, Stellaris-pelille ei vahvistettu). Parasta on ladata tallennus juuri ennen vikaa. Raporttiin ihanteellisia ovat kolme tallennusta: ennen, vika näkyvissä ja jälkeen.

Vianmäärityksestä: joskus jotain muutetaan vain syyn todistamiseksi (esimerkki: tutkimuspalkinto teknologioiden tilalle → todistaa, että vaihtoehto toimii ja vain teknologiat on estetty). Peru tällainen sen jälkeen äläkä ilmoita sitä ratkaisuna.

## 8. Lokalisointi

Lokalisointi tarkoittaa modin tekstejä kaikilla kielillä. Osio **🔬 Tarkista modi**, **🌐 Lokalisointi**, kaikki ilman tekoälyä.

**▶ Skannaa** kestää koneesta riippuen noin 10–40 sekuntia. Merkinnän napsautus näyttää kohdan ja tekstit. Halutessasi valittu havainto menee teksteineen ja koodikohtineen tekoälylle.

| Tila | Merkitys |
|---|---|
| Puuttuu EN + DE | skripti käyttää avainta, jolla ei ole tekstiä, ja pelissä näkyy raaka avain (myös alussuunnittelussa: lohkot ja `required_…`-komponentit). Huomautus ”Beleg” (näyttö): vastinparilla on teksti. Huomautus ”Ähnlicher Schlüssel … Tippfehler/Copy-Paste?” (samankaltainen avain): luultavasti väärin nimetty eikä puuttuva. |
| Tiedostovirhe | rikkinäinen rivi, puuttuva BOM … (”nicht eingerückt” eli sisentämätön on harmiton) |
| Kirjainkoko | avain on olemassa vain eri isoilla ja pienillä kirjaimilla |
| Viittaus tyhjään | teksti liittää avaimen `$schlüssel$` tai `$MOD_…$`, jota ei ole, ja kohta jää tyhjäksi |
| Paikkamerkkiteksti | automaattisesti muodostettu modifier-nimi kuten ”Planet Administrators Unity Produces Mult” |
| Kaksoiskappale | avain on modissa useaan kertaan eri teksteillä, ja yksi niistä on turha |
| Kuvaus puuttuu | `_desc` puuttuu, joskus tarkoituksella |
| DE puuttuu / Kääntämättä | käännöstyötä, ei vikaraportti; selvitä zoomin kanssa, miten hän haluaa ne |

- **→ Koosteraportti**: kaikki näkyvät merkinnät CSV-tiedostona + raportti zoomille omassa uudessa tapauksessaan.
- **CSV-vienti**: vain tiedosto, esim. zoomille.
- Ensin englanti kokonaan valmiiksi, sitten saksa.
- **👁 Esikatselu** tai kaksoisnapsautus näyttää merkinnän kohdassa ”Tekstit ja esikatselu”.

**Vertaa englantia kieleen:** valikossa ovat kaikki modin kielet. Kerrallaan näytetään vain yksi, ja englanti on mittapuu. ”DE” ylhäällä taulukossa tarkoittaa silloin valittua kieltä. Vieressä lukee, montako tekstiä on yhä samanlaisia kuin englanniksi. Nimiä ja yksittäisiä sanoja ei lasketa, niissä samanlaisuus on normaalia. Siitä, onko käännös hyvä tai ajantasainen, luku ei kerro.

Sarake **Pelissä?** näkyy tekstittömien aluskomponenttien ja aluslohkojen kohdalla. Jos komponentti ei ole missään aluksessa, ilmoitusta ei kannata tehdä.

- ”kyllä, nähty tallennuksessa”: se on jossakin tallennuksessasi. Oikealla lukee, missä. Teksti siis todella puuttuu pelistä.
- ”luultavasti ei”: skripti estää sen kaikilta, tai siihen tarvittava teknologia puuttuu tai on estetty.
- ”epäselvää”: toistaiseksi ei ole nähty. Se ei todista mitään, sillä yksi peli sisältää vain pienen osan kaikista komponenteista.

Vieressä lukee tallennus, joka sen todistaa. Luettelon yläpuolella voit valita yhden 10 viimeksi luetusta tallennuksesta, ja silloin vain se lasketaan. Oletuksena on ”Kaikki”.

Sarakkeen napsautus lajittelee. Jokaisella skannauksella työkalu lukee enintään 12 pelin uusimman tallennuksen ja muistaa kaiken näkemänsä. Ensimmäinen skannaus kestää siksi muutaman sekunnin kauemmin, ja jokainen seuraava lukee seuraavat pelit.

**Vain uudet**: heti kun modin edellisestä versiosta on skannaus, rasti näyttää vain sen jälkeen tulleet. Alhaalla lukee, montako havaintoa on uusia ja montako korjattu. Skannaa siis kerran jokaisen uuden betan jälkeen.

## 9. Tekstit & esikatselu

Osio **🧪 Testaa**, **👁 Tekstit ja esikatselu**. Teksteille, jotka pistävät silmään pelatessa, esim. ”Trace Fleet Deployments” vakoiluvalikossa. Haku ja esikatselu toimivat ilman tekoälyä ja ilman peliä. Ensimmäinen haku käynnistyksen jälkeen kestää kauemmin, koska modi luetaan sisään.

1. **Hae**: kirjoita teksti sellaisena kuin se on pelissä, tai avain. Kirjoittaessa tulee ehdotuksia: avaa nuolinäppäimillä ja Enterillä tai napsauttamalla, Esc sulkee luettelon. Jos työkalu ei löydä mitään, se näyttää samankaltaisia kirjoitusasuja. Muuten ota kaksi tai kolme sanaa ilman lukuja ja nimiä, sillä peli lisää ne vasta itse. Kun ”vain puuttuvat” on rastitettu ja kenttä tyhjä, tulevat kaikki puuttuvat tekstit.
2. **Esikatselu** (oikealla): mikä se on, kuvake tai tapahtumakuva, missä se näkyy, komponenteissa paikan koko, alusluokat ja tarvittava teknologia, lisäksi kaikki siihen kuuluvat tekstit pelin väreissä ja löydöt. ⚠ kuvan kohdalla tarkoittaa: annettua kuvaketta ei ole määritelty tai tiedosto puuttuu. Löydön napsautus näyttää sen vianetsinnässä.
3. Korjaa vasemmalla: muuta saksan- tai englanninkielistä tekstiä, ja esikatselu päivittyy mukana. **🖥 Käännä paikallisesti** tekee ehdotuksen termeillä, joita STNH jo käyttää. Lue se aina. Jos pelikomento (`[…]`, `$…$`, `£…£`, `§`) puuttuu, työkalu varoittaa. Keskeneräinen säilyy myös uudelleenkäynnistyksen yli, ja osumassa näkyy silloin ✎.
4. **＋ Lisää kokoelmaan**: korjaus on nyt testimodissa. Uudet avaimet vain vahvistuksen jälkeen.
5. Käynnistä peli uudelleen, katso, valitse kokoelman tekstit ja paina **✓ tarkistettu pelissä**.
6. **→ Vikaraportti**: tekee valituista (tai kaikista) teksteistä raportin zoomille omaan tapaukseensa. Pitkät luettelot tulevat liitteeseen valmiina `.yml`-tiedostoina. Sen jälkeen kokoelma on tyhjä seuraavia tekstejä varten; korjaukset jäävät testimodiin.

Esikatselu on jäljitelmä. Kirjasimen, rivityksen ja tilan ikkunassa näet vain pelissä.

## 10. Tapahtumat & liput

Osio **🔬 Tarkista modi**, **🧩 Tapahtumat ja liput**. **▶ Tarkista** lukee modin ja peruspelin kaikki skriptit ilman tekoälyä ja ilman peliä (noin 10–20 sekuntia).

| Havainto | Merkitys | Varmuus |
|---|---|---|
| Tapahtuma puuttuu | vaikutus tai On-Action käynnistää tapahtuman, jota ei ole | varma |
| Tapahtuma kahdesti | sama tapahtumatunnus on modissa useaan kertaan | varma |
| Ei koskaan laukaista | `is_triggered_only = yes`, mutta mikään kohta ei käynnistä sitä | tarkista |
| Lippua ei aseteta | kysytään mutta ei koskaan aseteta, tai asetetaan toisella alueella (esim. alus laivaston sijaan) | tarkista |
| Kohdetta ei tallenneta | `event_target:x`-kohdetta käytetään, mutta sitä ei koskaan tallenneta | tarkista |

- ”tarkista” ei ole todiste. Osan asettaa peli itse, ja osan joku käynnistää konsolista (esim. tiedostossa `STH_fixes.txt`). Jos nimi voidaan koota pelissä tai se voi tulla parametrina, havaintoa ei näytetä.
- **🖼 Tarkista kuvat** (oma painike, muutama sekunti): mitä kuvia ja kuvakkeita skripti mainitsee, joita ei ole modissa eikä peruspelissä? ”varma” tarkoittaa: tiedosto tai GFX-nimi puuttuu. ”tarkista”: komponenttiryhmät ja asiat ilman omaa kuvaa, joita ei ehkä koskaan näe. Nimet, jotka kootaan vasta pelissä, jätetään pois. Stellariksen kansion täytyy olla asetettu.
- **myös vanillan jäänteet** näyttää lisäksi, mitä STNH on kytkenyt pois korvatessaan vanillan tiedostoja. Yleensä tarkoituksella.
- **Vain uudet**: toimii toisesta tarkistetusta modiversiosta alkaen. Tarkista siis kerran jokaisen uuden betan jälkeen. Jos luettelo on tyhjä vain tämän rastin takia, siellä kerrotaan se ja näkyy painike **Näytä kaikki**. Tämä koskee myös lokalisointia ja lokivirheitä.
- **→ Luo tapaus** tekee valitusta rivistä tapauksen koodikohtineen, ja **CSV-vienti** tallentaa näkyvät rivit.

## 11. MIDAS, laaja tarkistus

**🔬 MIDAS** osiossa **🔬 Tarkista modi** käy läpi kokonaisen osan modista. Saman avaavat **🔬 MIDAS – Laaja tarkistus …** kohdassa ”Tapahtumat ja liput” ja ”Alku”-näkymän kortti. MIDAS tulee sanoista Mod Issue Detection & Analysis System. Alueet:

- Kaikki johtajien ominaisuudet (noin 1 080, myös se, onko tasonnousussa aina jotain valittavaa).
- Kaikki valtioelementit ilman alkuperiä (noin 300).
- Neuvoston paikat, jotka eivät kuulu mihinkään valtioelementtiin (noin 40).
- Aseet (noin 1 430): puuttuvat taisteluarvot, nimet ja kuvakkeet, viittaukset tyhjään ja tasot, jotka ovat heikompia kuin edeltäjänsä.
- Suorituskyky: skriptit, jotka käyvät joka kuukausi tai joka vuosi ja käyvät läpi paljon, tapahtumat ilman kohtaa `is_triggered_only`, kalliit tarkistukset ennen halpoja ja tulosteet lokiin. Jokaisessa löydössä on lähde ja oletettu paino. Se on aina vain epäily, ja vasta mittaus näyttää, viekö se todella aikaa.
- Perinteet (noin 570) sekä kategoriat ja nousuedut (ascension perks) kaikkine imperiumikohtaisine muunnelmineen: tekstit, tyhjät työkaluvihjeet, puuttuva vaikutus ja viittaukset tyhjään.
- Alkuperät (noin 75, lisäksi 112 valmista imperiumia): onko aloitusjärjestelmä, aloituslippu, ominaisuudet ja alussa annettavat lahjat olemassa. Pois kytketyt vain lasketaan.
- Lisäksi viittaukset teksteissä, rakennukset ja työpaikat, työpaikkojen nimet, kustannukset ilman vaikutusta ja tallennusten aikajana.

### Tarkistus ilman tekoälyä

- **▶ Tarkista ilman tekoälyä** (muutama sekunti) löytää sen, mikä on varmaa: teksti puuttuu, on saksaksi yhä englantia tai näyttää avaimen; ominaisuudella ei ole vaikutusta; peruspaino on vähintään kolme kertaa niin suuri tai pieni kuin peruspelissä. Ylempiä tasoja ilman omaa tekstiä ei lasketa, ne käyttävät ensimmäisen tason tekstiä. Valtioelementeissä: tekstit, muuntimien nimet työkaluvihjeessä, neuvoston paikan tekstit ja rakennukset, jotka teksti mainitsee mutta joita ei ole tai jotka on kytketty pois. Valtioelementit, joilla ei ole mitään vaikutusta, merkitään ”epäilyksi”, koska vaikutus voi olla tapahtumassa tai teknologiassa. Siitä ilmoitetaan vain, jos työkaluvihje lupaa jotain eikä kaikki ole kuten peruspelissä. Jos skripti kysyy asiaa vain tekstiä, kuvaa tai tekoälyimperiumien käytöstä varten, sitä ei lasketa vaikutukseksi. Mukana lukee, onko peruspelissä vaikutus. Neuvoston paikoissa sama koskee tekstejä, muuntimia ja rakennuksia. Hallitsijoiden paikat lasketaan mukaan. Valtioelementtiin kuuluvat paikat ovat valtioelementtien joukossa.
- Ominaisuuksissa ”randomized = no” ilman vaikutusta lasketaan pois kytketyksi, jos mikään skripti ei mainitse sitä. Ilman tekoälyä paljastuvat myös: sama arvo kahdesti samassa lohkossa eri luvuilla ja taso, joka ei korvaa edellistä tasoaan. Tekoäly näkee ominaisuudesta myös sen, mitä tapahtumat ja skriptiarvot tekevät sillä.

Yksittäiset alueet:

- **Viittaukset teksteissä** toimii kokonaan ilman tekoälyä. Tekstit viittaavat usein muihin asioihin: `['building:building_x']` rakennukseen, `['concept_x']` käsitteeseen, `$schlüssel$` toiseen tekstiin. Työkalu katsoo, onko kohde olemassa ja onko se kytketty pois, ja kertoo, mitä ehkä tarkoitettiin. Yksi rivi on yksi kohde, vaikka se esiintyisi monessa tekstissä. ”varma” ovat vain tekstit, jotka STNH on itse kirjoittanut tai muuttanut ja jotka joku todennäköisesti näkee. ”epäily” merkitään teksteille, jotka ovat muuttumattomina peruspelistä tai eivät luultavasti näy missään. Paikkamerkkejä, jotka peli täyttää itse, ei lasketa.
- **Rakennukset ja työpaikat** laskee, mikä imperiumityyppi (tavallinen, Undine, Borg, parvi, kone) saa rakentaa mitä ja täyttää minkä työpaikan. ”Ei sovi valtakunnalle” tarkoittaa: bonus koskee työpaikkaa, jota ei ole millään niistä imperiumityypeistä, jotka saavat rakentaa rakennuksen. ”Työpaikat, joita kukaan ei voi täyttää” tarkoittaa: vyöhyke antaa työpaikkoja, joita kukaan siellä ei saa täyttää. Molemmat ovat vain epäilyjä.
- **Työpaikkojen nimet** vertaa rinnakkain jokaisen työpaikan nimeä, kuvausta ja resursseja, myös uudelleen nimettyjä: ”Biomasse” on Undine-lajilla huoltotarvikkeet. ”Nimi ei sovi resurssiin” on kysymys paikalliselle tekoälylle. ”Työpaikkaa ei ole” tarkoittaa: työkaluvihje kuvaa työpaikkaa, jota ei ole määritelty missään. Nimet, joissa ei ole resurssia (papit, lähettiläät), eivät koskaan ole löytöjä.
- **Kustannukset ilman vaikutusta** vertaa jokaista kustannusten, ylläpidon ja tuoton muuntajaa niihin talouskategorioihin, joiden mukaan peli todella laskee. ”Näkyy mutta ei vaikuta” lukee kaivos- ja tutkimusasemien alennusten kohdalla, ja mukana kerrotaan, minkä pitäisi vaikuttaa sen sijaan. ”Tarkista ensin pelissä” ovat samat alennukset sotilasasemille. ”Tuntematon muuntaja” tarkoittaa: mikään kategoria ei tuota nimeä, eikä peruspeli käytä sitä koskaan. Kaikki pysyy epäilynä, kunnes joku on laskenut sen tallennuksesta.

### Tallennusten arviointi

- **Tallennusten aikajana** tarvitsee useita saman pelin tallennuksia. **Arvioi tallennuksia …** (oikealla ylhäällä), sitten **Valitse tallennukset …** ja **▶ Arvioi**. Se vain lukee, aina yhden kerrallaan, eikä käynnisty, kun Stellaris on käynnissä. Toisen pelin tallennuksen se hylkää. Taulukko näyttää imperiumeittain: vararikko, puute vuosien ajan, menot yli tulojen ja menetetyt alukset. Ajanjakso ei ole koskaan tarkempi kuin tallennuksesi: ”vuosien 2152 ja 2162 välillä”. Löytö syntyy vain, kun jokin ryhmä (imperiumityyppi tai alkuperä) kärsii selvästi useammin kuin kaikki muut, ja aina näytetään molemmat luvut. Voit verrata myös lipun tai valittujen imperiumien mukaan. Löydöt näkyvät sen jälkeen MIDASissa, ja siellä Claude voi tarkistaa ne.
- **Neuvosto tallennuksessa …** (oikealla ylhäällä, vain johtajien ominaisuuksissa) laskee yhdestä tallennuksesta imperiumeittain, monellako vähintään tason 4 neuvoston jäsenellä ei ole alaluokkaa. Valittavissa ovat vain tallennukset, jotka on tallennettu asennetulla versiolla. Luetaan vasta, kun napsautat **▶ Laske**. Luku pitää paikkansa, mutta tiimi päättää, onko kyseessä vika.

### Tarkistus paikallisella tekoälyllä

- **🖥 Tarkista paikallisella tekoälyllä** kysyy noin 100 pienessä erässä: sopiiko teksti vaikutukseen? Sopiiko vaikutus luokkaan? Onko jokin ristiriidassa? Kannattaako korkea taso? Valtioelementeissä noin 30 erää: sopiiko teksti vaikutukseen? Onko vaikutusta ollenkaan? Onko se vanillan jäänne? Neuvoston paikoissa 4 erää. Käytössä on ylärivin malli. Työkalu on sen ajan varattu, joten paras ajankohta on yö. Tietokone ei silloin mene itsestään lepotilaan. Jos Stellaris on käynnissä, tarkistus odottaa.
- Jokainen erä tallennetaan heti. Napsauta **⏹ Pysähdy tämän erän jälkeen** tai sulje ikkuna, ja napsauta myöhemmin uudelleen: jatketaan lopuista, myös uudelleenkäynnistyksen jälkeen. Modin uuden version jälkeen tarkistetaan vain se, mikä on muuttunut.

### Onko se loogista?

- Johtajien ominaisuuksissa MIDAS katsoo myös, kuka saa minkäkin: ”Ei sovi luokkaan” tarkoittaa, että skripti luo esimerkiksi tutkijan, jolla on vain virkamiehille sallittu ominaisuus. ”Ei ole olemassa” tarkoittaa, että ominaisuus annetaan, mutta sitä ei ole määritelty missään. Yksi rivi ominaisuutta ja luokkaa kohti, kaikkine kohtineen. Epäilyinä tulevat lisäksi: korkeampi taso, joka pätee harvemmille luokille, ehto, joka sulkee aina pois sallitun luokan, vaikutus, josta jollekin sallitulle luokalle ei ole hyötyä, väärän luokan symboli ja skripti, joka antaa ominaisuuden luokanvaihdon jälkeen. Se, mikä on samoin peruspelissä, puuttuu.
- ”Ei sovi valtakunnalle”: osa ominaisuuksista antaa työpaikkoja johtajan kotiplaneetalle, ja kollektiivit (Undine, Borg, parvet, koneet) jäävät joissakin ilman. Aina vain epäily. Ole varovainen, kun tarkistat pelissä: vaikutus on voimassa heti, kun johtaja on imperiumissa, ilman virkaakin. Vertailu ennen nimittämistä ja sen jälkeen ei siksi näytä mitään.

### Kortit ja varmuus

- Se, mitä työkalu pitää ilman tekoälyä epäilyttävänä, saa kortin: sääntö, kohdat modista ja peruspelistä, näyttö ja tasan yksi kysymys. **🖥 Tarkista paikallisella tekoälyllä** kysyy kortit yksitellen, vastaus on kyllä, ei tai epäselvää, ja se lasketaan vain sanatarkan lainauksen kanssa. Koodista yksiselitteinen ohittaa tämän vaiheen. ”Ei” on taitettu kiinni, ja suodatin **Tila** näyttää ne. Kun annat Clauden tarkistaa, sääntöä kohti menee mukaan enintään kaksi ”ei”-tapausta otoksena, ja vahvistuskysymys kertoo määrän. **Osumatarkkuus …** näyttää sääntöä kohti, kuinka usein ”kyllä” ja ”ei” ovat osuneet oikeaan. Näyttö kertoo, mikä on todella varmaa: ”on koodissa”, ”laskettu tallennuksesta” (aina pelin päivämäärän kanssa) tai ”nähty vain näytöllä”. Työkaluvihjeessä näkyvä asia ei todista, että jokin vaikuttaa.
- ”varma” on näin tiedostoissa, mutta voi olla tarkoituksellista. ”epäily” tulee yleensä paikalliselta tekoälyltä ja on usein väärä, sitä useammin, mitä pienempi malli. Väitteet ilman sanatarkkaa lainausta putoavat pois itsestään.

### Arviot ja ristiintarkistus

- **☁ Anna Clauden tarkistaa**: valitse ”epäily”-rivit ja napsauta. Ensin näkyy, montako kyselyä siitä tulee (enintään viisi riviä kyselyä kohti). Claude katsoo itse tiedostoista, arvio näkyy sarakkeessa ”Arvio” ja perustelu alhaalla. Kumotut muuttuvat harmaiksi. Jos kiintiö loppuu, loput jäävät valituiksi ja niitä voi jatkaa myöhemmin. Laaja tarkistus ei koskaan kysy Claudelta itsestään. Kummankin painikkeen vieressä **Muu tekoäly** antaa tämän ajon toiselle tekoälylle, asetuksesi säilyy.
- **Arvio:** tämä sarake ei ole koskaan tyhjä: ”varma”, ”vahvistettu”, ”kumottu” tai ”epäselvää” ja perässä lähde (kehittäjä, testi pelissä, Claude). Jos arviota ei vielä ole, siinä lukee, missä kortti on menossa: ”työkalun löytämä” tai ”paikallinen tekoäly: kyllä”. Arvio tulee paikalliselta tekoälyltä vain, jos valitset sen itse kohdasta **Muu tekoäly**. Osumatarkkuuden oikealla puolella lukee, montako epäilyä vielä odottaa. Sen napsautus näyttää juuri ne.
- Osumatarkkuus: tilan alla näkyy, moniko tarkistettu löytö piti paikkansa, esimerkiksi ”13/21”. **Osumatarkkuus …** näyttää sen lähteen ja kysymyslajin mukaan. Prosentti näkyy vasta 20 tarkistetusta löydöstä alkaen. Paikallisen tekoälyn aiemmat löydöt eivät enää laske mukaan, mutta arviosi niistä säilyvät. Vain benchmarkit kertovat, montako virhettä tekoäly ei huomaa.
- **Koetinkivet …** (osumatarkkuuden oikealla puolella) katsoo ilman tekoälyä, löytävätkö säännöt tunnetut viat uudelleen. Jokaiselle säännölle näkyy: löydetty uudelleen, jäänyt huomaamatta, täällä korjattu (vikaa ei enää ole tässä versiossa), väärät osumat, uusi ja vahvistettu, vielä ilman arviota. Tunnetut viat olivat myös sääntöjen mallit. Kaiken löytämistä tärkeämpää on siksi, että vääriä osumia on vähän ja löytyy sellaista, mitä kukaan ei vielä tiennyt.
- **✎ Kirjaa arvio …** on löydöille, jotka on tarkistettu MIDASin ulkopuolella, tai arvion muuttamiseen. Myös varman löydön voi näin kirjata ”ei virheeksi”, esimerkiksi apuominaisuuden. Se puuttuu sen jälkeen ehdotuksista ja palaa vasta, kun merkintä muuttuu. Arviot säilyvät, vaikka merkintä tarkistettaisiin myöhemmin uudelleen.
- Vahvistamaton ei lähde ulos: epäilystä tehdyssä tapauksessa on kyltti ”Vahvistamatta”. Kopiointi Discordia varten, ilmoittaminen raporttivarastoon ja tila ”valmis” ovat lukittuina, kunnes Claude vahvistaa löydön tai olet nähnyt sen pelissä. **Ilmoita silti …** toimii vahvistuksen jälkeen, ja silloin se lukee raportin alussa. Itse luomiasi tapauksia ei koskaan lukita.

### Tapausten luominen löydöistä

- Yksi rivi on yksi syy. Valitse rivit ja napsauta **Luo luonnokset**: yksi luonnos riviä kohti. Ne, joista on jo tapaus, näkyvät harmaina.
- **💡 Ehdota kokoomatapauksia …** (haun oikealla puolella) ryhmittelee uudet löydöt kiinteiden sääntöjen mukaan ilman tekoälyä: sama vian laji ja sama vastuualue. Valmiiksi valittuina ovat vain varmat ja vahvistetut, kumotut puuttuvat. ”Saksaksi yhä englantia” valitaan valmiiksi vasta arvion jälkeen, koska usein sama teksti on oikein: samat sanat tai erisnimet. Puuttuvat tekstit valitaan heti. Jos toinen tapaus mainitsee jo saman merkinnän, se näkyy sarakkeessa **Ehkä jo tapauksessa**, eikä löytöä valita valmiiksi. Katso sieltä, ennen kuin otat sen mukaan: samalla nimellä voi olla myös toinen vika. ”7 syytä, 65 merkintää” tarkoittaa, että 7 vikaa koskee yhteensä 65 merkintää. Voit poistaa tai lisätä löytöjä, yhdistää ehdotuksia ja muuttaa otsikon. Jos sopiva kokoomatapaus on jo olemassa, työkalu ehdottaa lisäämistä siihen. Vain valitsemasi luodaan.
- **Yhdeksi koontitapaukseksi …** vie kaikki valitut löydöt yhteen tapaukseen, yksi rivi löytöä kohti tiedostoineen ja riveineen, saksaksi kuvauksessa ja englanniksi raportissa. Otsikon voit muuttaa. Löydöt voi myös liittää olemassa olevaan tapaukseen: siellä jo oleva ei tule kahteen kertaan. Jos tapaus on jo ilmoitettu, sen jälkeen on valmiina englanninkielinen lisäilmoitus (➕, katso [Lisäilmoitus](fortgeschritten.md#lisäilmoitus)). Jokainen kokoomatapauksen löytö lasketaan sen jälkeen laajassa tarkistuksessa tunnetuksi.

Tapausten muokkaaminen ja ilmoittaminen toimivat MIDASin ollessa käynnissä, katso [kohta 2](#2-ikkuna-tällä-tasolla).

### Mittausajo: onko jokin versio hitaampi?

**⏱ Mittausajo …** kohdassa ”Pelit” vertaa kahta modin versiota samalla tallennuksella. Valitse A ja B, sitten **▶ Aloita alusta**. Ikkuna kertoo, minkä version vuoro on: lataa, suurin nopeus, anna kokonaisen vuoden kulua, sulje. Kahden tai kolmen ajon jälkeen versiota kohden näkyy, kestääkö B kauemmin vai onko ero vain vaihtelua. Vielä tarkemmin mittaa peli itse: sen konsolissa `script_profiler` kytkee mittauksen päälle, ja sama komento uudelleen kirjoittaa tuloksen. Työkalu tallentaa sen pelin mukana. Jos pelin kansiossa on vieras tiedosto, joka nopeuttaa peliä, se mainitaan ikkunassa ja raportissa.

## 12. Stellaris-versioiden vertailu

**🪐 Vertaa Stellaris-versioita …** osiossa **🔄 Versiot** näyttää, mitä peruspelin päivitys merkitsee modille:

- Paina **📦 Tallenna tämä versio** ennen päivitystä, sen jälkeen vanha versio on poissa. Työkalu muistuttaa tästä yhdellä rivillä. Vain tekstitiedostot tallennetaan, pakattuina noin 15 MB. Pelikansiota vain luetaan, ja tiedosto pysyy koneellasi. Samassa ikkunassa lukee, missä tallennetut versiot ovat, ja **Vaihda kansio …** siirtää ne halutessasi.
- Valitse sitten kaksi versiota ja **▶ Vertaa**. Ylimpänä on lyhyt luettelo **Mikä on todennäköisesti rikki?**, pahin ensin: nimet, joita peruspelissä ei enää ole ja joita modi yhä käyttää, sitten modin omat versiot, joista puuttuu jotain uutta peruspelistä, ja sitten puuttuvat tekstit. Niiden alla on kiinni taitettuina kolme täydellistä ryhmää.
- **Ehkä jo tapauksessa** nimeää tapauksen, jossa on sama nimi. **Piilota tunnetut** jättää nämä rivit pois. Samalla nimellä voi kuitenkin olla myös toinen vika.
- Vertaa modin päivityksen jälkeen uudelleen: alhaalla lukee, mikä on hoidettu, mikä jäljellä ja mikä on tullut uutena. Hoidetuilla on oma ryhmänsä.
- **🔬 Tarkista lisää MIDASissa** avaa luettelon alueena ”Peruspelin päivitys”. Siellä päätät itse tai kysyt paikalliselta tekoälyltä tai Claudelta. Siihen asti kaikki on vain epäilyä.
- Jokainen osuma on vihje, ei vika. **＋ Tapaus valituista osumista** tekee siitä luonnoksen nimineen ja polkuineen, ilman pelin koodia.

## 13. Vertailutestit: kuinka hyvä mikin paikallinen tekoäly on?

**📊 Vertailutestit** paikallisen mallin vieressä (”Tapaus”-osion kohdassa ”Hae”, muuten kohdassa **⚙ Asetukset** → **Tekoäly**) testaa paikalliset mallisi tapauksilla, joiden ratkaisu on varma.

- Valitse **Koko**, rastita mallit ja napsauta **▶ Aloita**. Mallit ajetaan peräkkäin.
  - ”pieni”: 20 keksittyä merkintää, ilman modia. Sama joka koneella, joten paras vertailuun.
  - ”keskikokoinen”: lisäksi 20 oikeaa valtioelementtiä ja kolme analyysia.
  - ”suuri”: lisäksi kaksi analyysia, kaikki kolme kertaa. Näyttää, kuinka luotettava malli on.
- Arviointi tehdään ilman tekoälyä, eikä Claudelta kysytä koskaan. Kokonaisarvosanaa ei ole: löydetyt viat, väärät hälytykset ja aika näkyvät rinnakkain. ”Väärä lainaus” laskee väitteet, joita ei voitu todentaa, ”Muu syy” ilmoitukset viallisesta merkinnästä, jotka eivät nimeä varsinaista vikaa. Kolmea oikeaa merkintää ei voi ratkaista siitä, mitä tekoäly näkee. Ne ovat omassa sarakkeessaan eivätkä ole vääriä hälytyksiä.
- Tehtävän napsautus näyttää alhaalla vastauksen ja ratkaisun. Analyysin arviota voit muuttaa, koska hakukaavat voivat erehtyä. Silloin mukana lukee ”käsin”.
- **↻ Arvioi uudelleen** näkyy taulukon yläpuolella, kun mukana on ajoja vanhemmasta versiosta, ja niiden määrä kerrotaan (”6 ajolla on vanha arvio”). Se arvioi tallennetut vastaukset nykyisten sääntöjen mukaan ilman tekoälyä sekunneissa. Käsin tehdyt arviot säilyvät. Siihen asti vanhat ja uudet ajot eivät ole samassa vertailussa. Keskikokoisessa ja suuressa pitää olla asennettuna sama versio merkinnöistä.
- Pysäyttää ja jatkaa voi milloin tahansa, myös uudelleenkäynnistyksen jälkeen. Jokaisen tehtävän jälkeen tallennetaan kansioon `benchmarks/ergebnisse`.
- Ei koskaan Stellariksen rinnalla: jos peli on käynnissä, mikään ei käynnisty. Jos käynnistät pelin kesken ajon, tehtävä keskeytyy heti. Sen jälkeen jatketaan vasta napsautuksella.
- Jos vika on korjattu modin uudessa versiossa, siinä lukee ”vanhentunut versiosta … alkaen”, eikä tapausta lasketa.
- Vertailu: valitse useita ajoja (Ctrl tai Shift + napsautus), niin välilehti **Vertailu** näyttää palkit osumille ja kestolle sekä tapauskohtaisesti, kuka sen ratkaisi. Vain kaikille ajoille yhteiset tapaukset lasketaan.
- **Tallenna raportti …** näyttää ensin kaiken, mitä siihen tulee: tulokset, mallin, koneen osat, nopeuden ja versiot. Tekoälyn vastauksia, nimiä ja polkuja siinä ei ole koskaan. Mallin nimeä voit muuttaa. Tallennetaan JSON-tiedosto ja sen viereen luettava teksti. Mitään ei lähetetä: joka haluaa jakaa raportin, laittaa sen kansioon `benchmarks/berichte`.
- **Tuo raportteja …** ottaa mukaan muiden raportit. Kansiossa `benchmarks/berichte` olevat näkyvät itsestään.

### Sääntöjen mittaaminen

**📐 Mittaa sääntöjä …** (ikkunan ”Vertailutestit” yläosassa) näyttää, auttaako uusi sääntö tiedostossa `regeln.md` todella paikallista tekoälyä:

1. **Missä paikallinen tekoäly epäonnistuu:** kaikki tapaukset, joihin on paikallisen tekoälyn vastaus ja selvitetty syy, molemmat vierekkäin. Syyn on selvittänyt Claude tai kehittäjä (historia), tai tila on vähintään ”vahvistettu”. Valitset ”oikein”, ”osittain” tai ”väärin”, työkalu vain ehdottaa. Jos yhtäläisyyttä on vähän, siinä lukee ”epäselvä, lue itse”: saman syyn voi kuvata eri nimillä.
2. **☁ Sääntöluonnos valituista virheistä** pyytää Claudelta enintään kolme yleistä sääntöä. Jos luonnos mainitsee jotain jostakin tapauksesta, mukana on varoitus. Voit muuttaa sitä tai kirjoittaa sääntöjä itse.
3. **▶ Vertaa** antaa saman mallin ratkaista samat tapaukset kahdesti, nykyisillä säännöillä ja luonnoksen kanssa. Tapaukset, joista sääntö on peräisin, lasketaan erikseen: niissä jokainen sääntö näyttää hyvältä.

`regeln.md` ei muutu tässä koskaan. Jos luonnos auttaa, se lisätään kuten tähänkin asti pull requestin kautta. Tapauksesi pysyvät omalla koneellasi, eivätkä ne ole myöskään missään vertailutestien raportissa.

## 14. Hakuosa

### Esitarkistus yksityiskohtaisesti

Se ajetaan jokaisella vianetsinnän haulla ilman tekoälyä ja näkyy kohdassa **Löydöt**. Tekoäly saa sen mukaansa. Se ei kuluta yhtään sen kutsuista.

- Nimet pelistä: jos otsikossa, ensimmäisellä rivillä tai lainausmerkeissä on nimi kuten ”Verstand über Materie”, työkalu etsii sen avaimen. Jos avainta ei löydy, esitarkistus ei näytä tekstejä.
- Tyhjät tekstikomennot: tapauksen tekstien `[Get…]`, myös `$SCHLÜSSEL$`-viittausten kautta, joiden määritelmä puuttuu tai on vain modin korvaamassa peruspelin tiedostossa. Kadonnut määritelmä näytetään mukana sekä se, onko sen tekstejä yhä modissa.
- Perinteet ja nousuedut: muunnelmat (`tradition_swap`) yhdessä kohteensa kanssa sekä vaikutukset, joita pelaaja ei näe, koska tyhjä `custom_tooltip` korvaa niiden luettelon.
- Kehittäjien kommentti (`#` suoraan kohteen yläpuolella): näyttää usein, mitä tarkoitettiin, mutta voi olla vanhentunut. **💬 Käännä kommentti** löytöjen yläpuolella kääntää sen paikallisella tekoälyllä, ja alkuperäinen jää sen yläpuolelle.
- Omat laukaisimet: mitä on ehtojen kuten `has_synthetic_drone_authority = yes` takana, viimeiseen tasoon asti.
- Missä se vaikuttaa: tutkimuksille, perinteille, valtioelementeille ja nousueduille kaikki `common`-kansion kyselyt, myös lippujen kuten `sth_has_tech_…` kautta, saman lohkon muuntimineen.
- Vain tekstivioissa: tapauksen tekstit kaikilla kielillä, missä on vielä englanninkielinen teksti ja miten samankaltainen merkintä on jo käännetty; lisäksi muut samaa lausetta käyttävät tekstit ja niiden käyttäjät.
- Kieliyleiskuva (tekstivioissa, viidestä tekstistä alkaen): mainittujen tapahtumien ja avaimien kaikki tekstit kielittäin laskettuina: olemassa, yhä englanniksi, puuttuu. **🌐 Kieliaukot …** löytöjen yläpuolella avaa ikkunan: se luo tiedoston aukoista ja liittää sen vikaraporttiin. Halutessasi paikallinen tekoäly kääntää ne ensin pieninä erinä. Jos värit, symbolit, `$…$`, `[…]` tai rivinvaihdot eivät sen jälkeen täsmää, merkintä jää tyhjäksi. Tiedostossa lukee, että käännöksiä ei ole tarkistettu. Itse modia työkalu ei muuta.

### Mitä tekoäly saa löydöistä

Jos haettu avain esiintyy näytetyssä tiedostossa useammin, myös muut rivit ovat kontekstissa, kukin viereisine riveineen (”976 from = … | 977 to = …”). Enintään 2 000 merkkiä tiedostoa kohti ja 4 000 yhteensä. Pitkä prompt (tekoälylle lähtevä kysely) ei pitene tästä.

Claude saa lukea tapauskansion kuvat ja tallennukset. Kyselyn ajaksi tallennus on siellä purettuna (noin 150 MB), ja sen jälkeen se poistetaan. Vikaraporttiin siitä ei tule mitään.

### Debug-kansio

Jokainen vaihe kirjataan aikaleiman kanssa kansioon `debug`: kuvakaappaus, luettu teksti, hakukonteksti, jokainen tekoälykutsu promptteineen ja vastauksineen (kesto, tokenit, tokenit sekunnissa, näytönohjaimen muistin osuus), testimodin muutokset, testitulokset, vikaraportti ja ohjelmavirheet (`debug\fehler.log`).

- Kansion nimi on sama kuin tapauksen: `<Fall-ID>_<Titel>`. Jokainen analyysi ja jatkokysymys on yksi kierros; tiedostoissa on sen numero (`17_R2_rückfrage_prompt.txt`).
- `uebersicht.md` tapauskansiossa: taulukko kaikista kierroksista kysymyksineen, arvioineen ja testituloksineen.
- `debug\_laeufe\<Startzeit>.log`: mitä olet tehnyt työkalussa, ohjelman käynnistyskertaa kohti ja tapauksista erillään: painikkeet, rastit, suodattimet, valitut rivit, näppäimet, ikkunat ja vahvistuskysymykset vastauksineen sekä jokaisen toimen jälkeen, montako riviä luettelo näyttää. Kirjoitettua tekstiä siinä ei ole, vain kenttä ja pituus. Tapausten otsikoita voi esiintyä viesteissä. 20 viimeisintä ajoa säilyy, kukin enintään 2 MB. Jos jokin ei täsmää: paina kellonaika mieleen ja näytä uusin tiedosto.
- `debug\letzte.txt`: viimeksi muokattu tapaus. Claudelle keskustelussa riittää: ”Katso tiedostoa debug\letzte.txt”.
- Virheenjäljitysloki näyttää saman kirjauksen reaaliajassa. Kohdassa ”Näytä” on myös laji ”Tekoäly”.

### Ongelman ilmoittaminen, kun tekoäly oli mukana

Painikkeella **🛠 Ilmoita ongelmasta** tehtävään raporttiin kuuluu myös tieto, mitä tekoälyä käytettiin. Viimeisin tekoälylle tehty kysely tulee mukaan vain, jos haluat. Jos tekoälyn tulos on väärä, liitä kysely mukaan.

### Jumiutumiset ja kaatumiset

Jos ikkuna jumiutuu yli 15 sekunniksi, työkalu kirjaa, missä se oli, mitä painoit viimeksi ja mitä Windows tietää ikkunasta, ja uudelleen 60 sekunnin kuluttua ja sitten 5 minuutin välein. Jos vain valikko oli auki tai ikkunaa pidettiin paikallaan, se lukee lokissa eikä sitä lasketa virheeksi. Muiden ikkunoiden otsikoita se ei koskaan kirjaa.

**🗑 Poista vanhat merkinnät** siirtää kaatumisten, jumiutumisten ja ohjelmavirheiden lokit roskakoriin.

Jos Windows itse on kaatunut (sininen ruutu) tai tietokone sammui ilman sammutusta, se lukee mukana koodin ja kellonajan kanssa. Tätä varten työkalu lukee seuraavalla käynnistyksellä Windowsin tapahtumalokin ilman järjestelmänvalvojan oikeuksia.

### Tekoälyn säännöt

Uudet havainnot Stellariksesta (esim. mikä toimii ja mikä ei) ovat tiedostossa `regeln.md`, ja ne menevät jokaiseen tekoälyn promptiin. Kirjaa vain havaittu, ei arvailuja. Nimiä ja tekstejä koskevat havainnot kuuluvat otsikon ”## Nur bei Textfehlern” alle, muuten paikallinen tekoäly etsii niitä myös mekaniikkavioissa.

### Taulukot yksityiskohtaisesti

- Lajittelu: otsikon napsautus lajittelee nousevasti (▲), toinen laskevasti (▼) ja kolmas palauttaa vanhan järjestyksen. Shift + napsautus ottaa mukaan toisen sarakkeen, esim. ensin ”Tarkistuksen tila” (▲1) ja sen sisällä ”Tila” (▲2), enintään kolme. Kirjainten kirjoittaminen hyppää ensimmäiseen sopivaan merkintään, ensin lajitellussa sarakkeessa. Riippuvuuksissa järjestys säilyy, sillä se näyttää sisäkkäisyyden.
- Suodattaminen: otsikon pienen **▾**-merkin napsautus (tai oikea painike otsikossa → **▾ Suodata …**) näyttää sarakkeen kaikki arvot rasteineen ja lukumäärineen. Useampi rasti tarkoittaa ”jokin näistä”, ja usean sarakkeen suodattimet pätevät kaikki yhtä aikaa. Luettelon yläpuolella lukee, mitä on suodatettu, sen napsautus poistaa sen, ja **Poista kaikki suodattimet** poistaa kaikki. Ctrl + Shift + L avaa tämän ilman hiirtä.
- Suodattimien muistaminen: **💾 Tallenna …** tallentaa ne nimellä, esimerkiksi ”Avoimet Undine-tapaukset”. Löydät ne napsauttamalla otsikkoa oikealla painikkeella kohdasta **Tallennetut suodattimet**, ja siellä niitä voi myös nimetä uudelleen ja poistaa. Seuraavalla käynnistyksellä mitään ei ole suodatettu. Suodattimet ovat Ilmoitukset-välilehdellä, Modin versiot -välilehdellä, vianetsinnän osumissa ja ”Samanlaisissa vioissa”, asiantuntijoille myös MIDASissa, lokalisoinnissa, teksteissä ja vertailutesteissä.
- Leveys: jos jokin ei mahdu, alhaalle tulee vierityspalkki (tai kallista hiiren rulla sivulle tai paina Shift + rulla). Otsikoiden välissä on ohuet viivat: vetäminen muuttaa leveyttä, ja kaksoisnapsautus sovittaa sen sisältöön kuten Excelissä. Otsikon napsautus oikealla painikkeella sovittaa tai palauttaa yhden tai kaikki leveydet.
- Sarakkeet: napsauta otsikkoa oikealla painikkeella → **Sarakkeet**, niin voit näyttää ja piilottaa niitä. Otsikon vetäminen hiirellä siirtää saraketta, ilman hiirtä se onnistuu valinnoilla **Vasemmalle** ja **Oikealle**. **Palauta oletus** palauttaa molemmat. Leveydet, valinnan ja järjestyksen työkalu muistaa taulukoittain.
- Kopioiminen: Ctrl + A valitsee kaikki näkyvät rivit, jos useita voi valita. Ctrl + C kopioi valitut otsikoineen, ja Excelissä jokainen tieto päätyy omaan sarakkeeseensa, ei koskaan kaavana. Rivin napsautus oikealla painikkeella tarjoaa myös **Kopioi vain tämä solu**. **Tallenna CSV-tiedostona …** kirjoittaa Exceliä varten sen, mitä juuri näkyy.

### Ulkoasu yksityiskohtaisesti

Kaikki on kohdassa **⚙ Asetukset** osiossa **Ulkoasu** ja pätee joka tasolla.

- **Väri** (Vaalea, Vaaleanharmaa, Harmaa, Musta, Tummansininen, Tähtipäivä, Tähtiyö, Suuri kontrasti) ja **Muoto** voi yhdistellä vapaasti. **Klassinen** on kuten ennen, **Kulmikas** ja **Pyöreä** tuovat otsikkorivin, oranssin painikkeen tärkeimmälle ja Ilmoitukset-välilehden tilan värillisenä kylttinä.
- **Värisokeille: sininen ja oranssi vihreän ja punaisen sijaan** toimii joka teemassa. Mukana on aina merkki tai sana. **Suuri kontrasti** on eri asia: valkoista mustalla, heikoille silmille tai kirkkaaseen valoon.
- **Koko** vaihtelee välillä 80–150 %. **Palauta oletukset** palauttaa koko ulkoasun.
- **Kuvake**: **Tähtäin** tai **Rengas**. **🔗 Luo pikakuvake** tekee työpöydälle pikakuvakkeen tällä kuvakkeella, ja se käynnistää saman kuin `Starten.bat`. Jos vaihdat kuvaketta myöhemmin, pikakuvake saa sen myös.
- **📌 Valmistele kiinnitys …** lisää saman pikakuvakkeen Käynnistä-valikkoon ja näyttää ikkunan, jossa on neljä vaihetta: irrota vanha kuvake, **📂 Näytä kansio**, napsauta ”ARGUS (STNH)” oikealla painikkeella ja valitse ”Kiinnitä tehtäväpalkkiin”, ja käynnistä sen jälkeen uudelleen. Ikkuna pysyy Resurssienhallinnan päällä. Kiinnitysnapsautus sinun pitää tehdä itse, sillä Windows ei salli sitä millekään ohjelmalle.

### Tekstiluettelon muoto

Toimintoa **Tiedostosta …** varten ikkunassa **✅ Testaussuunnitelma**:

- Jokainen kohta on yksi rivi `[ ] 1.2 Handel` (`[x]` = jo kunnossa) ja sen alla sisennettynä kuvaus.
- Rivit `Richtig: …`, `Fehler: …`, `Reich: …` ja `Notiz: …` (englanniksi `Expected: …`, `Wrong: …`, `Empire: …`) menevät paikoilleen.
- Niiden edellä olevat sisentämättömät rivit ovat otsikko. Se, mitä ei voida kohdistaa, näkyy napsauttamalla otsikkoa.
