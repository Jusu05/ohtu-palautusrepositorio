# Query language

The query language filters hockey players by team and statistics. Use `parse()`
from `query_parser` to turn a query string into a matcher, then pass that matcher
to `Statistics.matches()` (or call its `test(player)` method directly).

```python
from query_parser import parse

matcher = parse(
    "team = PHI and assists >= 10 and goals < 10 "
    "or team = EDM and points >= 50"
)

for player in stats.matches(matcher):
    print(player)
```

## Syntax

The supported comparisons are:

| Form | Meaning | Example |
| --- | --- | --- |
| `team = TEAM` | Player belongs to the named team | `team = PHI` |
| `ATTRIBUTE >= NUMBER` | Numeric statistic is at least the number | `assists >= 10` |
| `ATTRIBUTE < NUMBER` | Numeric statistic is less than the number | `goals < 10` |

Supported numeric attributes are `assists`, `goals`, and `points`. `points` is
the player's goals plus assists. Team names and keywords are case-sensitive;
team names are written without quotes.

Combine comparisons with the Boolean operators `not`, `and`, and `or`. Parentheses
can be used to group expressions. Precedence, from highest to lowest, is:

1. `not`
2. `and`
3. `or`

Operators of the same kind are evaluated left to right. For example:

```text
team = PHI and assists >= 10 and goals < 10
or team = EDM and points >= 50
```

is interpreted as:

```text
(team = PHI and assists >= 10 and goals < 10)
or (team = EDM and points >= 50)
```

Use parentheses when a different grouping is needed:

```text
not (team = PHI or points >= 50)
```

The parser raises `ValueError` for empty, malformed, or unsupported queries.

## How it is implemented

`query_parser.py` tokenizes the input and uses a recursive-descent parser to
create a Boolean expression tree. The parser methods implement the precedence
rules: `_parse_or()` calls `_parse_and()`, which calls `_parse_not()` and then
parses comparisons or parenthesized expressions.

The expression tree is then transformed and built from the existing query
building blocks:

1. Negations are pushed down to individual comparisons using De Morgan's laws.
2. The expression is represented as OR branches containing AND comparisons.
3. Each comparison is built with the corresponding existing `QueryBuilder`
   method (`plays_in`, `has_at_least`, or `has_fewer_than`). Comparisons in an
   AND branch are combined by the existing `And` matcher.
4. OR branches are combined with `QueryBuilder.one_of()`.
5. Negated comparisons are wrapped in the existing `Not` matcher. `And` and `Or`
   matchers evaluate the resulting Boolean structure against a player.

For example, the query above is built conceptually like this:

```mermaid
flowchart TD
    Q[Query string] --> P[Tokenizer and recursive-descent parser]
    P --> AST[Boolean expression tree]
    AST --> N[Push NOT down using De Morgan's laws]
    N --> B[OR branches of AND comparisons]
    B --> QB[Build each branch with QueryBuilder methods]
    QB --> O[Combine branches with QueryBuilder.one_of]
    O --> M[Matcher: Or of And branches]
    M --> T[Evaluate against each player]
```

The query's final matcher structure is:

```mermaid
flowchart LR
    OR[Or]
    OR --> PHI[And]
    PHI --> T1[PlaysIn: PHI]
    PHI --> A[HasAtLeast: assists 10]
    PHI --> G[HasFewerThan: goals 10]
    OR --> EDM[And]
    EDM --> T2[PlaysIn: EDM]
    EDM --> P[HasAtLeast: points 50]
```

## Tests

Run the parser tests from the project directory with:

```sh
python -m unittest discover -s tests -v
```

The tests cover the example query, precedence and parentheses, negation, and
invalid queries.
