from kps_peli import KpsPeli
from pelaaja import Pelaaja
from tekoaly import Tekoaly
from tekoaly_parannettu import TekoalyParannettu
from tekoaly_satunnainen import TekoalySatunnainen

def main():
    while True:
        print("Valitse pelataanko"
              "\n (a) Ihmistä vastaan"
              "\n (b) Tekoälyä vastaan"
              "\n (c) Parannettua tekoälyä vastaan"
              "\n (d) Satunnaista tekoälyä vastaan"
              "\nMuilla valinnoilla lopetetaan"
              )

        vastaus = input()

        if vastaus.endswith("a"):
            pelaaja1 = Pelaaja("Ensimmäisen")
            pelaaja2 = Pelaaja("Toisen")
            aloita_peli(pelaaja1, pelaaja2)

        elif vastaus.endswith("b"):
            pelaaja1 = Pelaaja("")
            pelaaja2 = Tekoaly()
            aloita_peli(pelaaja1, pelaaja2)

        elif vastaus.endswith("c"):
            pelaaja1 = Pelaaja("")
            pelaaja2 = TekoalyParannettu(10)
            aloita_peli(pelaaja1, pelaaja2)
        elif vastaus.endswith("d"):
            pelaaja1 = Pelaaja("")
            pelaaja2 = TekoalySatunnainen()
            aloita_peli(pelaaja1, pelaaja2)
        else:
            break

def aloita_peli(pelaaja1, pelaaja2):
    print(
        "Peli loppuu, kun jompikumpi pelaajista saa kolme voittoa kahden erolla tai pelaaja antaa virheellisen siirron."
    )
    peli = KpsPeli(pelaaja1, pelaaja2)
    peli.pelaa()


if __name__ == "__main__":
    main()
