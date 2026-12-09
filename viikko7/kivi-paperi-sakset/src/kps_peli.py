from tuomari import Tuomari


class KpsPeli:
    def __init__(self, pelaaja1, pelaaja2) -> None:
        self._tuomari = Tuomari()
        self._pelaaja1 = pelaaja1
        self._pelaaja2 = pelaaja2
    
    def pelaa(self):
        pelaaja1_siirto = self._pelaaja1.anna_siirto()
        pelaaja2_siirto = self._pelaaja2.anna_siirto()

        while self._onko_ok_siirto(pelaaja1_siirto) and self._onko_ok_siirto(pelaaja2_siirto):
            self._tuomari.kirjaa_siirto(pelaaja1_siirto,pelaaja2_siirto)
            print(self._tuomari)

            pelaaja1_siirto = self._pelaaja1.anna_siirto()
            pelaaja2_siirto = self._pelaaja2.anna_siirto()

            self._pelaaja1.aseta_siirto(pelaaja1_siirto)
            self._pelaaja2.aseta_siirto(pelaaja2_siirto)

        print("Kiitos!")
        print(self._tuomari)

    def _onko_ok_siirto(self, siirto):
        return siirto == "k" or siirto == "p" or siirto == "s"