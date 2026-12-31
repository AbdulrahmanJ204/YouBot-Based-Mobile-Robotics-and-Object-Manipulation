"""MEMBER 4: from purple mark 2 back to the start (corner 8).   Mode: deliver_cubes

Start:  at purple mark 2, facing corner 5. Cube 1 on plate1, cube 2 on plate2.
End:    at corner 8 after the right turn, facing the cubes wall. Plate empty.

You have: data.zone1 (the zone color for cube 1) and data.zone2 (for cube 2).
"""
import hardware
import settings
from shared.arm import fold_arm, move_cube
from shared.colors import read_color
from shared.driving import at_corner, drive_distance, follow_line, stop, turn

MAX_STEPS = int(30 / hardware.DT)

def _right_at_corner(number):
    for _ in range(MAX_STEPS):
        if at_corner():
            stop()
            turn("right")
            hardware.log(f"turned right at corner {number}")
            return
        follow_line()
    stop()
    raise SystemExit(f"Could not reach corner {number}")


def run(data):
    zones = (data.zone1, data.zone2)
    if any(zone not in settings.COLORS for zone in zones) or zones[0] == zones[1]:
        raise SystemExit(f"Expected two different destination colors, got {zones}")

    fold_arm()
    _right_at_corner(5)
    _right_at_corner(6)

    passed = set()
    for plate, target in zip(("plate1", "plate2"), zones): 
        reverse = target in passed
        for _ in range(MAX_STEPS):
            if at_corner():
                stop()
                raise SystemExit(f"Reached the end of the line before the {target} zone")
            color = read_color("floor")
            if color == target:
                break
            if color in settings.COLORS:
                passed.add(color)
            follow_line(reverse=reverse)
        else:
            stop()
            raise SystemExit(f"Timed out looking for the {target} zone")
        stop()
 
        to_center = -settings.HALF_ZONE if reverse else settings.HALF_ZONE
        drive_distance(to_center - settings.ARM_FORWARD)
        moved = move_cube(plate, "zone")
        fold_arm()
        if not moved:
            raise SystemExit(f"Could not pick up the cube on {plate}")
        hardware.log(f"{plate} to {target}, reverse={reverse}, arm folded")

    _right_at_corner(7)
    _right_at_corner(8)
