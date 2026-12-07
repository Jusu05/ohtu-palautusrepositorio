class Sovelluslogiikka:
    def __init__(self, arvo=0):
        self._arvo = arvo

    def erotus(self, operandi):
        self._arvo = self._arvo - operandi

    def summa(self, operandi):
        self._arvo = self._arvo + operandi

    def kumoa(self, operandi):
        pass

    def nollaa(self, operandi):
        self._arvo = 0

    def aseta_arvo(self, arvo):
        self._arvo = arvo

    def arvo(self):
        return self._arvo
