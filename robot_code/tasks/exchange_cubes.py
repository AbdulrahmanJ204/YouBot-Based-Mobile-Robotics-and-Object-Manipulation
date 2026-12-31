"""MEMBER 3: from corner 2 to purple mark 2.   Mode: exchange_cubes

Start:  at corner 2 after the turn, facing corner 3. Cube 1 on plate1, cube 2 on plate2.
End:    at purple mark 2 (side B), facing corner 5. Cube 1 on plate1, cube 2 on plate2 again.
"""
import settings
from shared.arm import fold_arm, move_cube
from shared.colors import read_color
from shared.driving import at_corner, drive_distance, follow_line, stop, turn
from shared.messages import send_message, wait_message


def drive_to_purple_mark():
    """Follow the line to the next purple mark, and stop with the robot over its middle."""
    while read_color("line") != "purple":
        follow_line()
    stop()
    drive_distance(settings.HALF_MARK)      # the sensor stopped at the edge of the mark


def turn_left_at_corner():
    """Follow the line to the next corner and turn left there."""
    while not at_corner():
        follow_line()
    stop()
    turn("left")


def run(data):
    fold_arm()

    # Side A: give the two cubes to Robot 2.
    drive_to_purple_mark()
    move_cube("plate2", "A1")
    move_cube("plate1", "A2")
    fold_arm()
    send_message("cubes ready")

    # Drive around the platform to side B, while Robot 2 carries the cubes.
    turn_left_at_corner()                   # corner 3
    turn_left_at_corner()                   # corner 4
    drive_to_purple_mark()

    # Side B: take the two cubes back.
    wait_message("delivered")
    move_cube("B1", "plate2")
    move_cube("B2", "plate1")
    fold_arm()
