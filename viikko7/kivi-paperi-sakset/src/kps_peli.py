from tuomari import Tuomari


class KpsPeli:
    def __init__(self, pelaaja1, pelaaja2) -> None:
        self._tuomari = Tuomari()
        self._pelaaja1 = pelaaja1
        self._pelaaja2 = pelaaja2
    
    def pelaa(self):
        pelaaja1_siirto = self._pelaaja1.anna_siirto()
        pelaaja2_siirto = self._pelaaja2.anna_siirto()

        while (
            self._onko_ok_siirto(pelaaja1_siirto)
            and self._onko_ok_siirto(pelaaja2_siirto)
            and not self._tuomari.peli_paattynyt()
        ):
            self._tuomari.kirjaa_siirto(pelaaja1_siirto,pelaaja2_siirto)
            print(self._tuomari)

            if self._tuomari.peli_paattynyt():
                break

            pelaaja1_siirto = self._pelaaja1.anna_siirto()
            pelaaja2_siirto = self._pelaaja2.anna_siirto()

            self._pelaaja1.aseta_siirto(pelaaja1_siirto)
            self._pelaaja2.aseta_siirto(pelaaja2_siirto)

        print("Kiitos!")
        print(self._tuomari)
        if self._tuomari.voittaja() == 1:
            print("Pelaaja 1 voitti viidellä voitolla!")
        elif self._tuomari.voittaja() == 2:
            print("Pelaaja 2 voitti viidellä voitolla!")

    def _onko_ok_siirto(self, siirto):
        return siirto == "k" or siirto == "p" or siirto == "s"
