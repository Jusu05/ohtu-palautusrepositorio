
# Luokka pitää kirjaa ensimmäisen ja toisen pelaajan pisteistä sekä tasapelien määrästä.
class Tuomari:
    def __init__(self):
        self._pelaaja1_pisteet = 0
        self._pelaaja2_pisteet = 0
        self._tasapelit = 0

    def kirjaa_siirto(self, pelaaja1_siirto, pelaaja2_siirto):
        if self._tasapeli(pelaaja1_siirto, pelaaja2_siirto):
            self._tasapelit = self._tasapelit + 1
        elif self._pelaaja1_voittaa(pelaaja1_siirto, pelaaja2_siirto):
            self._pelaaja1_pisteet = self._pelaaja1_pisteet + 1
        else:
            self._pelaaja2_pisteet = self._pelaaja2_pisteet + 1

    def __str__(self):
        return f"Pelitilanne: {self._pelaaja1_pisteet} - {self._pelaaja2_pisteet}\nTasapelit: {self._tasapelit}"

    # sisäinen metodi, jolla tarkastetaan tuliko tasapeli
    def _tasapeli(self, pelaaja1, pelaaja2):
        return pelaaja1 == pelaaja2

    # sisäinen metodi joka tarkastaa voittaako eka pelaaja tokan
    def _pelaaja1_voittaa(self, pelaaja1, pelaaja2):
        if pelaaja1 == "k" and pelaaja2 == "s":
            return True
        elif pelaaja1 == "s" and pelaaja2 == "p":
            return True
        elif pelaaja1 == "p" and pelaaja2 == "k":
            return True

        return False
