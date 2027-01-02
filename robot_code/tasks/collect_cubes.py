"""MEMBER 2: from corner 1 to corner 2.   Mode: collect_cubes

Start:  at corner 1 after the turn, facing corner 2, the cubes are on the left. Plate empty.
End:    at corner 2 after the right turn, facing corner 3. Cube 1 on plate1, cube 2 on plate2.

You have: data.cube1 and data.cube2, the two colors to take, in this order.
"""

import settings

from shared.arm import fold_arm, move_cube
from shared.colors import read_color
from shared.driving import at_corner, drive_distance, follow_line, stop, turn


def run(data):
    seen_cubes = set()

    # Search for the first cube and record the colors we pass
    while True:
        color = read_color("side")

        if color in ("red", "green", "yellow", "blue"):
            seen_cubes.add(color)

            if color == data.cube1:
                break

        follow_line()

    # Pick the first cube
    stop()
    drive_distance(settings.HALF_CUBE - settings.ARM_FORWARD)
    move_cube("floor", "plate1")
    fold_arm()

    # Search for the second cube
    if data.cube2 in seen_cubes:

        # Search backward until the second cube is detected
        while True:
            color = read_color("side")

            if color == data.cube2:
                break

            follow_line(reverse=True)

    else:

        # Search forward until the second cube is detected
        while True:
            color = read_color("side")

            if color == data.cube2:
                break

            follow_line()

    # Pick the second cube
    stop()

    if data.cube2 in seen_cubes:
        drive_distance(settings.HALF_CUBE - settings.ARM_FORWARD)
        drive_distance(-0.032)

    else:
        drive_distance(settings.HALF_CUBE - settings.ARM_FORWARD)

    move_cube("floor", "plate2")
    fold_arm()

    # Continue to corner 2
    while not at_corner():
        follow_line()

    stop()
    turn("right")