from matchers import All, HasAtLeast, HasFewerThan, PlaysIn


class QueyBuilder:
    def __init__(self) -> None:
        self._matchers = []

    def plays_in(self, team):
        self._matchers.append(PlaysIn(team))
        return self

    def has_at_least(self, value, attr):
        self._matchers.append(HasAtLeast(value, attr))
        return self

    def has_fewer_than(self, value, attr):
        self._matchers.append(HasFewerThan(value, attr))
        return self       

    def build(self):
        return All(*self._matchers)