class Tekoaly:
    def __init__(self):
        self._siirto = 0

    def anna_siirto(self):
        self._siirto = self._siirto + 1
        self._siirto = self._siirto % 3

        if self._siirto == 0:
            siirto = "k"
        elif self._siirto == 1:
            siirto = "p"
        else:
            siirto = "s"

        print(f"Tietokone valitsi: {siirto}")

        return siirto


    def aseta_siirto(self, siirto):
        # ei tehdä mitään
        pass
