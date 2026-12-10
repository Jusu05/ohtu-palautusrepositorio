import random


class TekoalySatunnainen:
    """Valitsee jokaisella kierroksella satunnaisen sallitun siirron."""

    def anna_siirto(self):
        siirto = random.choice(("k", "p", "s"))
        print(f"Tietokone valitsi: {siirto}")
        return siirto

    def aseta_siirto(self, siirto):
        # Satunnainen tekoäly ei tarvitse pelaajan siirtoa.
        pass
