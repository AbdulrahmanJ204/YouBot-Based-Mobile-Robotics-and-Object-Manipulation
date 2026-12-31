"""MEMBER 1: from the start (corner 8) to corner 1.   Mode: read_array

Start:  at corner 8, facing the cubes wall. No colors yet, plate empty.
End:    at corner 1 after the right turn, facing corner 2. The 8 colors are in data.colors.
"""
from shared.arm import fold_arm
from shared.colors import read_color
from shared.driving import at_corner, follow_line, stop, turn


def run(data):
    # 1. Fold the arm.
    # 2. Trip 2: data.colors is already full, so do not read. Only follow the line to corner 1.
    # 3. Follow the line and read_color("floor") in every step.
    #    Save each new color once. Between two colors the sensor sees white (None).
    #    data.colors must be a list of 8 names, for example ["yellow", "green", ...]
    # 4. Colors 1 to 4 must be 4 different colors, and colors 5 to 8 too.
    #    If not: follow_line(reverse=True) back to the start, and read again.
    # 5. At corner 1 turn right.
    raise NotImplementedError       # delete this line when your code is ready
