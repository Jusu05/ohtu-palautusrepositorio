class Player:
    def __init__(self, name) -> None:
        self._name = name
        pass

    def anna_siirto(self):
        return input(f"{self._name} pelaajan siirto: ")

    def aseta_siirto(self, siirto):
        # ei tehdä mitään
        pass