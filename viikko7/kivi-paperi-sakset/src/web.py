"""Kevyt selainkäyttöliittymä kivi-paperi-sakset-pelille.

Käynnistys projektin juuresta: ``uv run python src/web.py``
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import parse_qs
import html
import uuid

from tuomari import Tuomari
from tekoaly import Tekoaly
from tekoaly_parannettu import TekoalyParannettu
from tekoaly_satunnainen import TekoalySatunnainen


SIIRROT = {
    "k": ("Kivi", "✊"),
    "p": ("Paperi", "✋"),
    "s": ("Sakset", "✌️"),
}

PELIT = {}


def uusi_peli(vaikeus="perus"):
    tekoalytyypit = {
        "perus": Tekoaly,
        "parannettu": lambda: TekoalyParannettu(10),
        "satunnainen": TekoalySatunnainen,
    }
    vaikeus = vaikeus if vaikeus in tekoalytyypit else "perus"
    tekoaly = tekoalytyypit[vaikeus]()
    return {
        "tuomari": Tuomari(),
        "tekoaly": tekoaly,
        "vaikeus": vaikeus,
        "historia": [],
    }


def sivu(peli, ilmoitus=""):
    tuomari = peli["tuomari"]
    voittaja = tuomari.voittaja()
    if voittaja == 1:
        ilmoitus = "Sinä voitit pelin viidellä voitolla!"
    elif voittaja == 2:
        ilmoitus = "Tietokone voitti pelin viidellä voitolla!"

    historia = "".join(
        f"<li><span class='round-number'>Kierros {numero}</span>"
        f"<span>{SIIRROT[oma][1]} {SIIRROT[oma][0]}</span>"
        f"<span class='versus'>vs.</span>"
        f"<span>{SIIRROT[kone][1]} {SIIRROT[kone][0]}</span>"
        f"<strong>{html.escape(tulos)}</strong></li>"
        for numero, (oma, kone, tulos) in reversed(list(enumerate(peli["historia"], 1)))
    )
    if not historia:
        historia = "<li class='empty-history'>Ensimmäinen kierros odottaa — valitse siirtosi!</li>"

    vaikeus = peli["vaikeus"]
    vaikeustekstit = {
        "perus": "Tekoäly",
        "parannettu": "Parannettu tekoäly",
        "satunnainen": "Satunnainen tekoäly",
    }
    vaikeusteksti = vaikeustekstit[vaikeus]
    viimeinen = ""
    if peli["historia"]:
        oma, kone, tulos = peli["historia"][-1]
        viimeinen = (
            "<section class='last-round' aria-live='polite'>"
            f"<div><small>Sinä valitsit</small><strong>{SIIRROT[oma][1]} {SIIRROT[oma][0]}</strong></div>"
            f"<span class='versus'>VS</span>"
            f"<div><small>{vaikeusteksti} valitsi</small><strong>{SIIRROT[kone][1]} {SIIRROT[kone][0]}</strong></div>"
            f"<p class='result'>{html.escape(tulos)}</p></section>"
        )

    ilmoitus_html = f"<p class='notice' role='status'>{html.escape(ilmoitus)}</p>" if ilmoitus else ""
    siirto_lomake = ""
    if not tuomari.peli_paattynyt():
        siirto_lomake = """<form class='moves' method='post' action='/play'>
        <button class='move' name='siirto' value='k' type='submit'><span class='move-icon'>✊</span><span class='move-name'>Kivi</span><span class='move-key'>K</span></button>
        <button class='move' name='siirto' value='p' type='submit'><span class='move-icon'>✋</span><span class='move-name'>Paperi</span><span class='move-key'>P</span></button>
        <button class='move' name='siirto' value='s' type='submit'><span class='move-icon'>✌️</span><span class='move-name'>Sakset</span><span class='move-key'>S</span></button>
      </form>"""
    valintaotsikko = "Valitse siirtosi" if not tuomari.peli_paattynyt() else "Peli päättyi"
    return f"""<!doctype html>
<html lang="fi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f5f2e9">
  <title>Kivi · paperi · sakset</title>
  <style>
    :root {{ color-scheme: light; --ink: #172c27; --green: #254f40; --cream: #f5f2e9; --orange: #ef7954; --muted: #75817a; }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; min-height: 100vh; background: var(--cream); color: var(--ink); font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }}
    .page {{ width: min(100% - 32px, 760px); margin: 0 auto; padding: 38px 0 56px; }}
    header {{ display: flex; align-items: center; justify-content: space-between; gap: 20px; margin-bottom: 48px; }}
    .brand {{ font-size: 14px; font-weight: 800; letter-spacing: .13em; text-transform: uppercase; }}
    .brand-mark {{ display: inline-grid; width: 34px; height: 34px; margin-right: 9px; place-items: center; border-radius: 11px; background: var(--green); color: white; font-size: 19px; vertical-align: middle; }}
    .new-game {{ padding: 11px 16px; border: 1px solid #d9ddd5; border-radius: 999px; background: transparent; color: var(--ink); font: inherit; font-size: 13px; font-weight: 700; cursor: pointer; }}
    .mode-select {{ max-width: 170px; padding: 10px 12px; border: 1px solid #d9ddd5; border-radius: 999px; background: transparent; color: var(--ink); font: inherit; font-size: 12px; }}
    .new-game:hover {{ background: white; }}
    .eyebrow {{ margin: 0 0 12px; color: var(--orange); font-size: 12px; font-weight: 800; letter-spacing: .16em; text-transform: uppercase; }}
    h1 {{ margin: 0; font-size: clamp(40px, 8vw, 68px); letter-spacing: -.065em; line-height: .98; }}
    .intro {{ margin: 16px 0 0; color: var(--muted); font-size: 16px; line-height: 1.6; }}
    .score-card {{ display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 14px; margin: 34px 0 25px; padding: 22px 25px; border-radius: 20px; background: var(--green); color: white; box-shadow: 0 14px 35px #254f401a; }}
    .score {{ display: grid; gap: 5px; }}
    .score:last-child {{ text-align: right; }}
    .score-label {{ color: #c7d5cd; font-size: 12px; }}
    .score-value {{ font-size: 34px; font-weight: 800; letter-spacing: -.04em; }}
    .score-divider {{ color: #9caf9f; font-size: 13px; }}
    .ties {{ grid-column: 1 / -1; padding-top: 12px; border-top: 1px solid #ffffff2b; color: #d7e1da; font-size: 13px; text-align: center; }}
    .panel {{ padding: clamp(20px, 5vw, 34px); border: 1px solid #e8e5dc; border-radius: 22px; background: #fffefa; }}
    .panel-heading {{ display: flex; align-items: baseline; justify-content: space-between; gap: 12px; margin-bottom: 22px; }}
    h2 {{ margin: 0; font-size: 19px; letter-spacing: -.03em; }}
    .mode {{ color: var(--muted); font-size: 12px; }}
    .moves {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }}
    .move {{ display: grid; min-height: 130px; place-content: center; gap: 8px; border: 1px solid #e7e6df; border-radius: 17px; background: white; color: var(--ink); font: inherit; cursor: pointer; transition: transform .15s, border-color .15s, box-shadow .15s; }}
    .move:hover, .move:focus-visible {{ transform: translateY(-3px); border-color: #9eb5a7; box-shadow: 0 9px 20px #172c2710; outline: none; }}
    .move-icon {{ font-size: 38px; }}
    .move-name {{ font-size: 14px; font-weight: 750; }}
    .move-key {{ color: #9aa19b; font-size: 10px; text-transform: uppercase; }}
    .notice {{ margin: 16px 0 0; color: var(--green); font-size: 14px; font-weight: 700; }}
    .last-round {{ position: relative; display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 14px; margin-top: 18px; padding: 18px 20px 42px; border-radius: 16px; background: #e9eee8; }}
    .last-round div {{ display: grid; gap: 5px; }}
    .last-round div:nth-of-type(2) {{ text-align: right; }}
    .last-round small {{ color: var(--muted); font-size: 11px; }}
    .last-round strong {{ font-size: 15px; }}
    .versus {{ color: #9ba79d; font-size: 11px; font-weight: 800; }}
    .result {{ position: absolute; right: 0; bottom: 0; left: 0; margin: 0; padding: 9px; border-radius: 0 0 16px 16px; background: #dce6dc; color: var(--green); font-size: 12px; font-weight: 800; text-align: center; }}
    .history {{ margin-top: 30px; }}
    .history-title {{ display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 12px; }}
    .history-title h2 {{ font-size: 15px; }}
    .history-title span {{ color: var(--muted); font-size: 12px; }}
    .history-list {{ display: grid; gap: 7px; margin: 0; padding: 0; list-style: none; }}
    .history-list li {{ display: grid; grid-template-columns: 1fr auto auto auto 1fr; align-items: center; gap: 10px; padding: 12px 14px; border: 1px solid #e9e7df; border-radius: 12px; background: #ffffff80; font-size: 13px; }}
    .history-list strong {{ justify-self: end; color: var(--green); font-size: 12px; }}
    .round-number, .empty-history {{ color: var(--muted); font-size: 12px; }}
    .empty-history {{ grid-column: 1 / -1; text-align: center; }}
    footer {{ margin-top: 30px; color: #929b93; font-size: 11px; text-align: center; }}
    @media (max-width: 520px) {{ .page {{ padding-top: 24px; }} header {{ margin-bottom: 36px; }} .score-card {{ padding: 18px; }} .move {{ min-height: 112px; }} .history-list li {{ grid-template-columns: 1fr auto auto auto; }} .history-list .round-number {{ display: none; }} }}
  </style>
</head>
<body>
  <main class="page">
    <header>
      <div class="brand"><span class="brand-mark">✦</span>Pieni pelihetki</div>
      <form method="post" action="/new" style="display:flex;align-items:center;gap:8px"><label class="mode" for="vaikeus">Vastustaja</label><select class="mode-select" id="vaikeus" name="vaikeus"><option value="perus" {'selected' if vaikeus == 'perus' else ''}>Tekoäly</option><option value="parannettu" {'selected' if vaikeus == 'parannettu' else ''}>Parannettu tekoäly</option><option value="satunnainen" {'selected' if vaikeus == 'satunnainen' else ''}>Satunnainen tekoäly</option></select><button class="new-game" type="submit">↻ &nbsp;Uusi peli</button></form>
    </header>
    <p class="eyebrow">Klassinen peli</p>
    <h1>Kivi, paperi<br>vai sakset?</h1>
    <p class="intro">Valitse siirtosi ja katso, voitatko tietokoneen.</p>
    <section class="score-card" aria-label="Pelitilanne">
      <div class="score"><span class="score-label">Sinä</span><span class="score-value">{peli['tuomari'].pelaaja1_pisteet}</span></div>
      <span class="score-divider">PISTETILANNE</span>
      <div class="score"><span class="score-label">{vaikeusteksti}</span><span class="score-value">{peli['tuomari'].pelaaja2_pisteet}</span></div>
      <div class="ties">Tasapelit &nbsp;·&nbsp; {peli['tuomari'].tasapelit}</div>
    </section>
    <section class="panel">
      <div class="panel-heading"><h2>{valintaotsikko}</h2><span class="mode">Vastassa: {vaikeusteksti}</span></div>
      {siirto_lomake}
      {ilmoitus_html}
      {viimeinen}
    </section>
    <section class="history">
      <div class="history-title"><h2>Kierrosten historia</h2><span>{len(peli['historia'])} kierrosta</span></div>
      <ul class="history-list">{historia}</ul>
    </section>
    <footer>Ensimmäinen viiteen voittoon voittaa pelin.</footer>
  </main>
</body>
</html>"""


class Pelipalvelin(BaseHTTPRequestHandler):
    def _vastaa(self, sisalto, istunto=None):
        sisalto = sisalto.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(sisalto)))
        if istunto:
            self.send_header("Set-Cookie", f"peli={istunto}; Path=/; HttpOnly; SameSite=Lax")
        self.end_headers()
        self.wfile.write(sisalto)

    def _istunto(self):
        evaste = SimpleCookie(self.headers.get("Cookie", ""))
        tunniste = evaste.get("peli")
        if tunniste and tunniste.value in PELIT:
            return tunniste.value, False
        tunniste = uuid.uuid4().hex
        PELIT[tunniste] = uusi_peli()
        return tunniste, True

    def _lomake(self):
        pituus = int(self.headers.get("Content-Length", "0"))
        data = self.rfile.read(pituus).decode("utf-8")
        return parse_qs(data)

    def do_GET(self):
        tunniste, uusi = self._istunto()
        self._vastaa(sivu(PELIT[tunniste]), tunniste if uusi else None)

    def do_POST(self):
        tunniste, uusi = self._istunto()
        lomake = self._lomake()
        peli = PELIT[tunniste]
        if self.path == "/new":
            vaikeus = lomake.get("vaikeus", ["perus"])[0]
            PELIT[tunniste] = uusi_peli(vaikeus)
            self._vastaa(sivu(PELIT[tunniste], "Uusi peli alkoi!"), tunniste if uusi else None)
            return

        siirto = lomake.get("siirto", [""])[0]
        if self.path != "/play" or siirto not in SIIRROT:
            self._vastaa(sivu(peli, "Valitse kivi, paperi tai sakset."), tunniste if uusi else None)
            return

        if peli["tuomari"].peli_paattynyt():
            self._vastaa(sivu(peli), tunniste if uusi else None)
            return

        koneen_siirto = peli["tekoaly"].anna_siirto()
        tuomari = peli["tuomari"]
        tuomari.kirjaa_siirto(siirto, koneen_siirto)
        # Parannettu tekoäly hyödyntää käyttäjän edellisen kierroksen siirtoa.
        peli["tekoaly"].aseta_siirto(siirto)
        if tuomari.tasapeli(siirto, koneen_siirto):
            tulos = "Tasapeli!"
        elif tuomari.pelaaja1_voittaa(siirto, koneen_siirto):
            tulos = "Sinä voitit!"
        else:
            tulos = "Tietokone voitti!"
        peli["historia"].append((siirto, koneen_siirto, tulos))
        self._vastaa(sivu(peli), tunniste if uusi else None)

    def log_message(self, format, *args):
        # Pidä palvelimen loki selkeänä; tekoälyjen siirrot näkyvät tarvittaessa.
        pass


if __name__ == "__main__":
    osoite = ("127.0.0.1", 8000)
    print(f"Peli on käynnissä: http://{osoite[0]}:{osoite[1]}")
    try:
        ThreadingHTTPServer(osoite, Pelipalvelin).serve_forever()
    except KeyboardInterrupt:
        print("\nPalvelin suljettiin.")
