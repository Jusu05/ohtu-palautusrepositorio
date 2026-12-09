class Pelaaja:
    def __init__(self, pelaaja) -> None:
        self._pelaaja = pelaaja
        pass

    def anna_siirto(self):
        return input(f"{self._pelaaja} pelaajan siirto: ")

    def aseta_siirto(self, siirto):
        # ei tehdä mitään
        pass