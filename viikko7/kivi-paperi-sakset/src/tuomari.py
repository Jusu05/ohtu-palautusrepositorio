
# Luokka pitää kirjaa ensimmäisen ja toisen pelaajan pisteistä sekä tasapelien määrästä.
class Tuomari:
    VOITTORAJA = 3

    def __init__(self):
        self.pelaaja1_pisteet = 0
        self.pelaaja2_pisteet = 0
        self.tasapelit = 0

    def kirjaa_siirto(self, pelaaja1_siirto, pelaaja2_siirto):
        if self.tasapeli(pelaaja1_siirto, pelaaja2_siirto):
            self.tasapelit = self.tasapelit + 1
        elif self.pelaaja1_voittaa(pelaaja1_siirto, pelaaja2_siirto):
            self.pelaaja1_pisteet = self.pelaaja1_pisteet + 1
        else:
            self.pelaaja2_pisteet = self.pelaaja2_pisteet + 1

    def __str__(self):
        return f"Pelitilanne: {self.pelaaja1_pisteet} - {self.pelaaja2_pisteet}\nTasapelit: {self.tasapelit}"

    def peli_paattynyt(self):
        return (
            self.pelaaja1_pisteet >= self.VOITTORAJA and self.pelaaja1_pisteet >= self.pelaaja2_pisteet + 2
            or self.pelaaja2_pisteet >= self.VOITTORAJA and self.pelaaja2_pisteet >= self.pelaaja1_pisteet + 2
        )

    def voittaja(self):
        if self.pelaaja1_pisteet >= self.VOITTORAJA and self.pelaaja1_pisteet >= self.pelaaja2_pisteet + 2:
            return 1
        if self.pelaaja2_pisteet >= self.VOITTORAJA and self.pelaaja2_pisteet >= self.pelaaja1_pisteet + 2:
            return 2
        return None

    # sisäinen metodi, jolla tarkastetaan tuliko tasapeli
    def tasapeli(self, pelaaja1, pelaaja2):
        return pelaaja1 == pelaaja2

    # sisäinen metodi joka tarkastaa voittaako eka pelaaja tokan
    def pelaaja1_voittaa(self, pelaaja1, pelaaja2):
        if pelaaja1 == "k" and pelaaja2 == "s":
            return True
        elif pelaaja1 == "s" and pelaaja2 == "p":
            return True
        elif pelaaja1 == "p" and pelaaja2 == "k":
            return True

        return False
