# A.R.G.U.S. aloittelijoille

A.R.G.U.S. (Automated Report Generator & Unified Scanner) auttaa sinua ilmoittamaan vioista Stellaris-modissa Star Trek: New Horizons (STNH). Sinä kerrot, mitä tapahtui, ja työkalu tekee siitä valmiin raportin. Se ei muuta modia, peliä eikä tallennuksia. Tarvitset Windowsin, Stellariksen, modin ja Discordin.

## 1. Lataa ja käynnistä

Helpoimmalla pääset valmiilla paketilla. Sitä varten sinun ei tarvitse asentaa mitään:

1. Avaa [valmiiden pakettien sivu](https://github.com/Spock55000/STNH-ARGUS/releases/latest) ja lataa `ARGUS_….zip`.
2. Napsauta tiedostoa hiiren oikealla painikkeella ja valitse ”Pura kaikki …”. Valitse kansio Tiedostot-kansiostasi, älä Ohjelmatiedostot-kansiota: sinne työkalu ei saa tallentaa mitään.
3. Kaksoisnapsauta ARGUS-kansiossa tiedostoa `_ARGUS_START.bat`. Se on ensimmäinen tiedosto kansioiden alapuolella. Windows saattaa kysyä varmistusta, koska sitä ei ole allekirjoitettu.

Uudet versiot haet myöhemmin kohdassa **⚙ Asetukset**, osiossa ”Ylläpito”, painikkeella **⬆ Tarkista uusi versio …**. Raporttisi säilyvät.

Jos sivulla ei vielä ole pakettia tai haluat käyttää omaa Pythoniasi:

1. Avaa [työkalun sivu](https://github.com/Spock55000/STNH-ARGUS), napsauta ”Code” ja sitten ”Download ZIP”.
2. Napsauta tiedostoa hiiren oikealla painikkeella ja valitse ”Pura kaikki …”. Valitse kansio, johon saat tallentaa, esimerkiksi Tiedostot-kansiostasi.
3. Kaksoisnapsauta uudessa kansiossa tiedostoa `Starten.bat`.
4. Jos ilmainen Python-ohjelma puuttuu, ikkuna kertoo sen ja avaa näppäimen painalluksen jälkeen Pythonin sivun. Asenna Python 3.12 tai uudempi. Jos asennus kysyy ”Add python.exe to PATH”, rastita se. Kaksoisnapsauta sen jälkeen `Starten.bat` uudelleen.

## 2. Mikä taso sopii minulle?

Ensimmäisellä käynnistyksellä näet kolme korttia:

- **Aloittelija**: ilmoita vioista vaihe vaiheelta. Napsauta **Aloita tästä**.
- **Edistynyt**: etsi itse ja hallitse monta ilmoitusta ([ohje](fortgeschritten.md)).
- **Asiantuntija**: vikojen etsimiseen koodista, vaatii muita ohjelmia ([ohje](experte.md)).

![Ensimmäinen käynnistys: ”Welcome to A.R.G.U.S.” ja kolme korttia Beginner, Advanced ja Expert, painike ”Start here” on korostettu](../en/bilder/anfaenger_1.png)

Voit vaihtaa tasoa milloin tahansa oikean yläkulman painikkeella, jossa tasosi lukee. Raporttisi säilyy. Kieli on sama kuin Windowsissa, ja voit vaihtaa sen oikeasta yläkulmasta.

Sen jälkeen näet näkymän **🏠 Alku** ja siinä kolme korttia: **🐞 Ilmoita virheestä**, **📋 Ilmoitukseni** ja **❓ Lyhyesti selitettynä**. Niiden alla näkyy, mikä odottaa sinua.

![Aloittelijan aloitussivu: kolme korttia, niiden alla ”Jatka” ja ”Odottaa sinua” sekä yksi kysymys](../en/bilder/anfaenger_7.png)

Työkalu etsii modin ja Stellariksen itse eikä koskaan kysy sinulta kansiota. Se ottaa version, joka on käytössä Stellariksen käynnistimessä, muuten betan, muuten Steam Workshopin version. Jos ei ole selvää, mikä kansiosi on, se kysyy kerran kahdella painikkeella: **Steam Workshopista** tai **Tiimin beta**. Jos STNH puuttuu kokonaan, tilaa modi Steam Workshopista ja napsauta sen jälkeen **↻ Hae uudelleen**.

## 3. Ensimmäinen raporttisi

Napsauta **🐞 Ilmoita virheestä**. **Seuraava ▶** vie seuraavaan neljästä vaiheesta ja **◀ Takaisin** edelliseen.

### Vaihe 1: Mitä tapahtui?

1. **Lyhyt otsikko**: esimerkiksi ”Event window shows no empire name”.
2. Kirjoita sen alle, mitä tapahtui ja mitä odotit tapahtuvan. Kirjoita englanniksi, sillä foorumi on englanninkielinen. Pelistä lainausmerkeissä kopioidut tekstit saavat olla omalla kielelläsi.
3. **Tapahtumatunnus tai teksti pelistä**: tapahtumaikkunan otsikko riittää. Tapahtumatunnus on tapahtuman numero. Kentän alla kerrotaan, miten saat sen näkyviin.
4. ”Viimeisin toiminto”: mitä teit juuri ennen.
5. Kuva: paina pelissä Win + Shift + S, valitse alue ja napsauta sitten täällä **📋 Kuva leikepöydältä**.

![Vaihe 1 täytettynä: otsikko ”Event window shows no empire name”, kaksi englanninkielistä kuvauslausetta ja liitetty kuva](../en/bilder/anfaenger_2.png)

### Vaihe 2: Tämä löytyi

Työkalu etsii tapahtuman, uusimman tallennuksen, versiot ja tiedoston `error.log`, joka on Stellariksen virheluettelo. Jos useampi tapahtuma sopii, napsauta yhtä. Jos yhtään ei löydy, se ei haittaa. Onko tallennus väärä? Valitse **Valitse toinen tallennus …**.

![Vaihe 2 haun jälkeen: rastitut rivit tapahtumalle, tallennukselle, versioille, error.log-tiedostolle ja kuvakaappaukselle, niiden alla kahden sopivan tapahtuman luettelo](../en/bilder/anfaenger_3.png)

### Vaihe 3: Tarkista raportti

Täydennä imperiumi, vuosi ja kartta, jos ne puuttuvat. Alhaalla näkyy viesti ja sen yläpuolella liikennevalo. Oranssi: jotain tarpeellista puuttuu, tai mukana on vielä saksankielistä tekstiä. Harmaa: jotain hyödyllistä puuttuu. Vihreä: valmis. Jos modin versio puuttuu, sille ilmestyy kenttä. Versio näkyy pelin päävalikossa. Työkalu ei tarkista, mitä kuvassasi näkyy.

![Vaihe 3, liikennevalo vihreä: imperiumi, vuosi ja kartta on täytetty, niiden alla valmis englanninkielinen viesti](../en/bilder/anfaenger_4.png)

### Vaihe 4: Discordiin

1. Avaa vikafoorumi ikkunan yläosan painikkeella. Oletko uusi modin Discord-palvelimella? Napsauta ensin **↗ Kutsu Discord-palvelimelle** ([discord.gg/pdg](https://discord.gg/pdg)).
2. Paina isoa painiketta ja liitä hakusanat Discordiin näppäimillä Ctrl + V. Jos vika on jo ilmoitettu, vastaa siihen äläkä tee uutta ilmoitusta.
3. Paina painiketta uudelleen ja liitä: ensin otsikko, sitten teksti ja lopuksi liitteet. Painike kertoo aina, mikä on vuorossa.
4. Valitse Discordissa tagit (tunnisteet), jotka painike lopuksi nimeää, ja lähetä viesti.
5. Napsauta viestiäsi hiiren oikealla painikkeella ja valitse ”Kopioi linkki”. Liitä linkki työkaluun ja napsauta **✓ Viimeistele raportti**.

![Vaihe 4: ylhäällä painikkeet foorumille ja kutsuun, sitten iso painike seuraavaa vaihetta varten, sen alla kenttä, johon linkki on lisätty, ja kohta ”Also report to the public report repo” on rastitettu](../en/bilder/anfaenger_5.png)

Ilman Discordiakin onnistuu: poista **Käytä Discordia** käytöstä kohdassa **⚙ Asetukset** → **Viestit**. Vaiheen nimi on silloin ”Lähetä raportti”, ja ilmoitat vain raporttirepoon.

### Lopuksi: raporttivarasto

Se on julkinen raporttikokoelma GitHubissa. Kohta **Ilmoita myös julkiseen raporttivarastoon** on valmiiksi rastitettu, joten painikkeen **✓ Viimeistele raportti** jälkeen avautuu esikatselu.

- Tarvitset vain ilmaisen GitHub-tilin, eikä kenenkään tarvitse antaa sinulle lupaa. **Kirjaudu GitHubiin** näyttää koodin, jonka kirjoitat selaimeen. Työkalu ei koskaan näe salasanaasi.
- Raportti lähtee vasta, kun napsautat **🌐 Ilmoita julkisesti**.
- Ilman tiliä: **Valmis ilman raporttivarastoa**, niin työkalu ei kysy uudelleen.
- Kuvat ja tallennukset liität sen jälkeen itse selaimessa: **📂 Avaa kansio** näyttää tiedostot ja **↗ Avaa raportti** avaa sivun. Vedä tiedostot siellä kommenttiin.
- Jos lähetys ei onnistu, **↗ Lomake selaimessa** vie samaan paikkaan.

![Ikkuna ”Report to the reports repo”, kirjautuneena: raportin esikatselu, alhaalla painike ”🌐 Report publicly”](../en/bilder/anfaenger_6.png)

**＋ Uusi raportti** aloittaa seuraavan raportin, ja **💡 Uusi ehdotus** on ideoita varten. Jos tiimi kysyy jotain, ”Alku”-näkymässä lukee ”1 kysymys”. Napsautus näyttää kysymyksen: kirjoita vastaus, kopioi se ja liitä viestiketjuun.

## 4. Missä tietoni ovat?

Kaikki on työkalun kansiossa omalla tietokoneellasi, ja raporttisi ovat kansiossa `faelle`. Älä siis poista kansiota. Tallennus tapahtuu itsestään.

Tietokoneeltasi lähtee vain se, minkä liität Discordiin ja minkä lähetät painikkeella **🌐 Ilmoita julkisesti**. Sen voi lukea kuka tahansa internetissä, ja se näkyy GitHub-nimelläsi. Windows-käyttäjänimesi poistetaan sitä ennen tiedostopoluista ja pelaajien nimet tallennuksista. Lokeihin muiden pelaajien nimet jäävät näkyviin.
