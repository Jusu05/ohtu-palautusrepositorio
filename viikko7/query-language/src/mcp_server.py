from mcp.server import MCPServer
from statistics import Statistics
from player_reader import PlayerReader
from query_builder import QueryBuilder
from query_parser import parse

URL = "https://studies.cs.helsinki.fi/nhlstats/2024-25/players"
stats = Statistics(PlayerReader(URL))

mcp = MCPServer("NHL-tilastot")
LOG_FILE = Path(__file__).parent.parent / "mcp.log"

def log(message: str):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        print(message, file=f)

@mcp.tool()
def top_scorers(how_many: int) -> list[str]:
    """Return the players with the most points in the NHL 2024-25 season."""
    log(f"team_players(team={team!r})")
    
    query = QueryBuilder()
    query.has_at_least(how_many, "score")
    matcher = query.build()

    return [str(player) for player in stats.matches(matcher)]


@mcp.tool()
def team_players(team: str) -> list[str]:
    """Return players in team"""
    query = QueryBuilder()
    query.plays_in(team)
    matcher = query.build()

    return [str(player) for player in stats.matches(matcher)]

@mcp.tool()
def query_players(query: str) -> list[str]:
    """Parse a query string and return its matched players.

    Supported comparisons are ``team = NAME``, numeric ``>=`` and numeric
    ``<``. Parentheses can be used to override the usual not/and/or precedence.
    """

    matcher = parse(query)
    return [str(player) for player in stats.matches(matcher)]


if __name__ == "__main__":
    mcp.run()