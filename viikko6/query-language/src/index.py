from statistics import Statistics
from player_reader import PlayerReader
from matchers import All, And, HasFewerThan, Not, HasAtLeast, PlaysIn

def main():
    url = "https://studies.cs.helsinki.fi/nhlstats/2024-25/players.txt"
    reader = PlayerReader(url)
    stats = Statistics(reader)

    filtered_with_all = stats.matches(All())
    assert len(filtered_with_all) == 899


if __name__ == "__main__":
    main()
