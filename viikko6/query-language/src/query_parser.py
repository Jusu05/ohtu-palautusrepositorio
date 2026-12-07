import re

from matchers import And, Not
from query_builder import QueryBuilder


_TOKEN = re.compile(r"\s*(>=|<=|!=|=|>|<|\(|\)|[A-Za-z_][A-Za-z0-9_]*|\d+)\s*")
_NUMERIC_ATTRIBUTES = {"assists", "goals", "points"}


def _tokenize(query):
    query = query.strip()
    tokens = []
    position = 0

    while position < len(query):
        match = _TOKEN.match(query, position)
        if match is None:
            raise ValueError(f"Invalid query syntax at position {position}")
        tokens.append(match.group(1))
        position = match.end()

    if not tokens:
        raise ValueError("Query cannot be empty")
    return tokens


class _Parser:
    def __init__(self, tokens):
        self._tokens = tokens
        self._position = 0

    def parse(self):
        expression = self._parse_or()
        if self._position != len(self._tokens):
            raise ValueError(f"Unexpected token: {self._tokens[self._position]}")
        return expression

    def _parse_or(self):
        expression = self._parse_and()
        while self._accept("or"):
            expression = ("or", expression, self._parse_and())
        return expression

    def _parse_and(self):
        expression = self._parse_not()
        while self._accept("and"):
            expression = ("and", expression, self._parse_not())
        return expression

    def _parse_not(self):
        if self._accept("not"):
            return ("not", self._parse_not())
        return self._parse_term()

    def _parse_term(self):
        if self._accept("("):
            expression = self._parse_or()
            self._expect(")")
            return expression
        return self._parse_comparison()

    def _parse_comparison(self):
        attribute = self._take("attribute")
        operator = self._take("operator")
        value = self._take("value")

        if attribute == "team" and operator == "=":
            return ("comparison", attribute, operator, value)
        if attribute in _NUMERIC_ATTRIBUTES and operator in (">=", "<"):
            if not value.isdigit():
                raise ValueError(f"Expected a number for {attribute}")
            return ("comparison", attribute, operator, int(value))
        raise ValueError(f"Unsupported comparison: {attribute} {operator} {value}")

    def _accept(self, expected):
        if self._position < len(self._tokens) and self._tokens[self._position] == expected:
            self._position += 1
            return True
        return False

    def _expect(self, expected):
        if not self._accept(expected):
            raise ValueError(f"Expected '{expected}'")

    def _take(self, description):
        if self._position >= len(self._tokens):
            raise ValueError(f"Expected {description}")
        token = self._tokens[self._position]
        self._position += 1
        return token


def _without_negations(expression, negate=False):
    """Push NOT operators down to comparisons using De Morgan's laws."""
    kind = expression[0]
    if kind == "comparison":
        return ("not_comparison", *expression[1:]) if negate else expression
    if kind == "not":
        return _without_negations(expression[1], not negate)
    if kind in ("and", "or"):
        if negate:
            kind = "or" if kind == "and" else "and"
        return (
            kind,
            _without_negations(expression[1], negate),
            _without_negations(expression[2], negate),
        )
    raise ValueError("Invalid query expression")


def _conjunctions(expression):
    kind = expression[0]
    if kind in ("comparison", "not_comparison"):
        return [[expression]]
    if kind == "or":
        return _conjunctions(expression[1]) + _conjunctions(expression[2])

    # Distribute AND over OR so every resulting branch can be built by
    # chaining QueryBuilder's existing predicate methods.
    left = _conjunctions(expression[1])
    right = _conjunctions(expression[2])
    return [left_branch + right_branch for left_branch in left for right_branch in right]


def _build_branch(comparisons):
    matchers = []
    for kind, attribute, operator, value in comparisons:
        query = QueryBuilder()
        if attribute == "team":
            query = query.plays_in(value)
        elif operator == ">=":
            query = query.has_at_least(value, attribute)
        else:
            query = query.has_fewer_than(value, attribute)
        matcher = query.build()
        matchers.append(Not(matcher) if kind == "not_comparison" else matcher)
    return QueryBuilder(And(*matchers))


def parse(query):
    """Parse a query string and return its matcher.

    Supported comparisons are ``team = NAME``, numeric ``>=`` and numeric
    ``<``. Parentheses can be used to override the usual not/and/or precedence.
    """
    expression = _without_negations(_Parser(_tokenize(query)).parse())
    branches = [_build_branch(branch) for branch in _conjunctions(expression)]
    if len(branches) == 1:
        return branches[0].build()
    return QueryBuilder().one_of(*branches).build()
