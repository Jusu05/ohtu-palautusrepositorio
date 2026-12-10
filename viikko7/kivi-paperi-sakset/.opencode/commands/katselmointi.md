---
description: Katselmoi koko projektin koodi, testit ja tietoturva muuttamatta tiedostoja
agent: plan
subagent: false
---

Tee koko projektin itsenäinen koodikatselmointi. Älä rajaa tarkastelua git diffiin, viimeisimpiin muutoksiin tai käyttäjän mahdollisesti antamaan polkuun: arvioi koko projektin nykyinen tila.

## Työskentelytapa

1. Muodosta ensin luettelo projektin kaikista lähdekoodi- ja testitiedostoista. Selvitä tiedostot projektin rakenteesta, älä pelkästään gitin muutoksista. Sisällytä ainakin projektin lähdekoodihakemistot ja testit; tunnista myös muissa hakemistoissa olevat lähde- ja testitiedostot. Älä sisällytä generoituja tai välimuistitiedostoja lähdekoodiksi.
2. Käy luettelon jokainen tiedosto läpi kokonaisuudessaan. Älä tee johtopäätöksiä pelkkien hakutulosten, tiedostonimien tai osittaisten katkelmien perusteella. Seuraa tarvittaessa koodin välisiä riippuvuuksia ja lue asiaankuuluvat asetustiedostot tietoturvan arvioimiseksi.
3. Tee katselmointi itse. Älä delegoi työtä aliagenteille tai pilko sitä aliagenteille annettaviksi tehtäviksi.
4. Älä muuta, luo, poista tai formatoi projektin tiedostoja. Älä suorita komentoja tai testejä, jotka muuttavat projektin tiedostoja. Katselmointi on vain luku -toimintaa.
5. Älä käytä git diffiä katselmoinnin rajauksena. Diffiä voi korkeintaan käyttää lisäkontekstina, mutta se ei korvaa koko projektin tarkastamista.

## Tarkasteltavat näkökulmat

Käsittele jokainen näkökulma raportissa omassa osiossaan:

- **Oikeellisuus ja toiminnalliset virheet:** virheelliset tulokset, rajatapaukset, virheenkäsittely ja koodin sisäinen ristiriitaisuus.
- **Suunnitteluperiaatteet:** arvioi projektin rakenteen ja toteutuksen suunnittelua, erityisesti toisteisuutta, vastuiden selkeyttä, turhia riippuvuuksia ja tarpeetonta kytkentää olio ohjelmoinin näkökulmasta. Nimeä havaitut konkreettiset ongelmat ja niiden vaikutus.
- **Testien kattavuus ja laatu:** arvioi testien olemassaoloa, kattavuutta, olennaisia rajatapauksia, eristystä ja sitä, testaavatko ne todella ilmoitettua käyttäytymistä. Tuo esiin myös tärkeät puuttuvat testit.
- **Tietoturva:** tarkista muun muassa debug-tilassa käynnistäminen (esimerkiksi `debug=True`), kovakoodatut salaisuudet, käyttäjän syötteen validointi ja käsittely, sekä muut sovelluksen rakenteeseen liittyvät olennaiset riskit. Tarkista lähdekoodin lisäksi asiaankuuluvat asetukset.

Jos jostakin näkökulmasta ei löydy huomautettavaa, sisällytä silti kyseinen osio ja kerro lyhyesti, mitä tarkistit ja miksi et havainnut ongelmaa. Älä keksi löydöksiä tai esitä epävarmaa arvausta varmana.

## Raportin muoto

Kirjoita raportti suomeksi. Aloita lyhyellä kokonaisarviolla. Jaa raportti yllä oleviin näkökulmiin. Esitä jokainen löydös erillisenä kohtana ja ilmoita siinä:

- vakavuus (esimerkiksi kriittinen, korkea, keskitaso tai matala)
- tarkka tiedostopolku ja rivinumero tai riviväli
- mitä ongelma on ja millaisessa tilanteessa se ilmenee
- konkreettinen korjausehdotus

Testikattavuuden puutteet voi kuvata ehdotuksina lisättäviksi testeiksi; nimeä testattava käyttäytyminen ja tärkeät tapaukset. Vältä saman löydöksen toistamista useassa osiossa: sijoita se ensisijaiseen osioon ja viittaa siihen tarvittaessa.

Päätä raportti osioon **Läpikäydyt tiedostot**, jossa luettelet kaikki työskentelytavan alussa inventoidut lähdekoodi- ja testitiedostot. Kerro erikseen, jos jokin tiedosto jäi lukematta, äläkä tällöin väitä tarkastelua kattavaksi.
