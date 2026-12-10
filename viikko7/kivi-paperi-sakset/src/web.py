"""Kevyt selainkäyttöliittymä kivi-paperi-sakset-pelille.

Käynnistys projektin juuresta: ``uv run python src/web.py``
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import parse_qs
import uuid

from tuomari import Tuomari
from web_view import SIIRROT, sivu
from tekoaly import Tekoaly
from tekoaly_parannettu import TekoalyParannettu
from tekoaly_satunnainen import TekoalySatunnainen


PELIT = {}
MAX_LOMAKE_KOKO = 8192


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
        try:
            pituus = int(self.headers.get("Content-Length", "0"))
        except ValueError as virhe:
            raise ValueError("Virheellinen Content-Length") from virhe
        if pituus < 0:
            raise ValueError("Virheellinen Content-Length")
        if pituus > MAX_LOMAKE_KOKO:
            raise OverflowError("Lomake on liian suuri")

        data = self.rfile.read(pituus)
        if len(data) != pituus:
            raise ValueError("Pyyntö jäi kesken")
        data = data.decode("utf-8")
        return parse_qs(data)

    def do_GET(self):
        tunniste, uusi = self._istunto()
        self._vastaa(sivu(PELIT[tunniste]), tunniste if uusi else None)

    def do_POST(self):
        tunniste, uusi = self._istunto()
        try:
            lomake = self._lomake()
        except OverflowError:
            self.send_error(413, "Lomake on liian suuri")
            return
        except (ValueError, UnicodeDecodeError):
            self.send_error(400, "Virheellinen lomake")
            return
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
