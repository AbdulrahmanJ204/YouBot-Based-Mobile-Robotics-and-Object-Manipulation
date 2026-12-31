"""SHARED: what the members give to each other."""


class Data:
    def __init__(self, trip=1, colors=()):
        self.trip = trip                  # 1 or 2
        self.colors = list(colors)        # the 8 colors of the array, in order (Member 1 fills it)

    # Colors 1 to 4 are the cubes, colors 5 to 8 are their zones. Trip 1 uses the first two cubes.
    @property
    def cube1(self):
        return self.colors[2 * self.trip - 2]

    @property
    def cube2(self):
        return self.colors[2 * self.trip - 1]

    @property
    def zone1(self):
        return self.colors[2 * self.trip + 2]

    @property
    def zone2(self):
        return self.colors[2 * self.trip + 3]
