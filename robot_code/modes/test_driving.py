"""Mode "driving": tests only driving.py. No colors, no arm, no messages."""
import math

import driving
import hardware
import world
from hardware import log

ALLOWED_DISTANCE = 0.08     # metres
ALLOWED_ANGLE = 6           # degrees


def check(what, x=None, y=None, heading=None):
    """Compare where the robot is with where it should be. None = do not check."""
    real_x, real_y, real_heading = world.pose()
    problems = []
    if x is not None and abs(real_x - x) > ALLOWED_DISTANCE:
        problems.append(f"x is {real_x:.2f}, should be {x:.2f}")
    if y is not None and abs(real_y - y) > ALLOWED_DISTANCE:
        problems.append(f"y is {real_y:.2f}, should be {y:.2f}")
    if heading is not None:
        error = math.degrees(math.remainder(real_heading - heading, 2 * math.pi))
        if abs(error) > ALLOWED_ANGLE:
            problems.append(f"turned {error:.0f} degrees too far left")
    log(f"{'FAIL' if problems else 'PASS'}: {what} {', '.join(problems)}")


def robot1():
    corners = world.corners()
    x, y, _ = world.pose()

    log("one full lap")
    after = {1: world.EAST, 2: world.SOUTH, 3: world.EAST, 4: world.NORTH,
             5: world.EAST, 6: world.SOUTH, 7: world.WEST, 8: world.NORTH}
    for number in range(1, 9):
        if number in (3, 5):
            mark = world.position("STOP_A" if number == 3 else "STOP_B")
            driving.follow_to_mark()
            check(f"stop at purple mark {1 if number == 3 else 2}", mark[0], mark[1])
            hardware.wait(2)
        driving.follow_to_corner()
        check(f"stop at corner {number}", *corners[number])
        driving.turn("left" if number in (3, 4) else "right")
        check(f"turn at corner {number}", *corners[number], after[number])

    log("the small movements")
    driving.follow_until(lambda: False, 0.6)
    x, y, _ = world.pose()
    driving.follow_until(lambda: False, 0.3, reverse=True)
    check("follow the line in reverse, 0.3 m", x, y - 0.3, world.NORTH)
    driving.move(0.2)
    check("move 0.2 m", x, y - 0.1, world.NORTH)
    log("driving test finished")


def robot2():
    for side in ("A", "B", "A"):
        driving.slide_to_mark(side)
        check(f"slide to mark {side}", world.pose_robot2(side)[0], 0, world.NORTH)
        hardware.wait(1)
    log("sliding test finished")
