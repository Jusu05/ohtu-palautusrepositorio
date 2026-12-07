class Sovelluslogiikka:
    def __init__(self, arvo=0):
        self._arvo = arvo
        self._laskut = []

    def erotus(self, operandi):
        self._arvo = self._arvo - operandi
        self._laskut.append(operandi)

    def summa(self, operandi):
        self._arvo = self._arvo + operandi
        self._laskut.append(-operandi)

    def kumoa(self, operandi):
        if len(self._laskut):
            self._arvo += self._laskut.pop()

    def nollaa(self, operandi):
        self._arvo = 0

    def aseta_arvo(self, arvo):
        self._arvo = arvo

    def arvo(self):
        return self._arvo
