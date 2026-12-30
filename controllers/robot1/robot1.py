"""ROBOT 1. In mode "full" it follows the flow chart. In the other modes it runs one test."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "robot_code"))

import hardware
import settings
from hardware import log


def full():
    """The whole job of Robot 1 (sheets 2 to 5 of the flow chart)."""
    import arm
    import colors
    import driving
    from todo import load_messages
    messages = load_messages()

    arm.fold()
    plan = read_plan(driving, colors)
    log("plan:", ", ".join(f"{cube} to {zone}" for cube, zone in plan))

    for trip in (1, 2):
        cube1, cube2 = plan[2 * trip - 2], plan[2 * trip - 1]
        log(f"--- trip {trip}: {cube1[0]} and {cube2[0]} ---")
        take_cubes_from_row(driving, arm, colors, [cube1[0], cube2[0]])
        cubes_to_platform(driving, arm)
        messages.send_cubes_ready(trip)
        log(f"sent: cubes ready {trip}")

        for _ in ("corner 3", "corner 4"):
            driving.follow_to_corner()
            driving.turn("left")
        go_beside_platform(driving)
        log(f"waiting for: delivered {trip}")
        messages.wait_delivered(trip)
        log(f"received: delivered {trip}")
        cubes_from_platform(driving, arm)

        put_cubes_in_zones(driving, arm, colors, [cube1[1], cube2[1]])
        for _ in ("corner 7", "corner 8"):
            driving.follow_to_corner()
            driving.turn("right")

    log("finished")
    if hardware.robot.getSupervisor():
        import world
        world.check_cubes(world.right_plan())


# ---------------------------------------------------------------- sheet 2

def read_plan(driving, colors):
    """Read the 8 tiles. If they are not valid, go back and read them again."""
    for attempt in (1, 2, 3):
        start = hardware.distance()
        all_saved = driving.follow_until(colors.save_tiles, max_distance=2.4)
        plan = colors.make_plan() if all_saved else None
        if plan:
            return plan
        log(f"the 8 colors are not valid (try {attempt} of 3)")
        colors.forget_tiles()
        driving.follow_until(lambda: False, hardware.distance() - start, reverse=True)
    raise SystemExit("STOP: each half of the color array must have all 4 colors once")


# ---------------------------------------------------------------- sheet 3

def take_cubes_from_row(driving, arm, colors, wanted):
    driving.follow_to_corner()                                    # corner 1
    driving.turn("right")
    corner = hardware.distance()
    direction = "forward"
    for number, color in enumerate(wanted, start=1):
        direction = find(driving, lambda: colors.cube_color() == color, f"{color} cube",
                         corner, settings.CUBES_SEARCH, settings.HALF_CUBE, direction)
        pick(arm, "FLOOR")
        arm.put(f"PLATE_{number}")
        arm.fold()
        log(f"{color} cube is on the plate")
    driving.follow_to_corner()                                    # corner 2
    driving.turn("right")


# ---------------------------------------------------------------- sheet 4

def go_beside_platform(driving):
    """Stop with the middle of the robot on the purple mark. Then the arm is between the two spots."""
    driving.follow_to_mark()
    driving.move(settings.HALF_MARK)


def cubes_to_platform(driving, arm):
    go_beside_platform(driving)
    for plate, spot in (("PLATE_2", "A1"), ("PLATE_1", "A2")):
        pick(arm, plate)
        arm.put(spot)
    arm.fold()


def cubes_from_platform(driving, arm):
    for spot, plate in (("B1", "PLATE_2"), ("B2", "PLATE_1")):
        pick(arm, spot)
        arm.put(plate)
    arm.fold()


# ---------------------------------------------------------------- sheet 5

def put_cubes_in_zones(driving, arm, colors, zones):
    for _ in ("corner 5", "corner 6"):
        driving.follow_to_corner()
        driving.turn("right")
    corner = hardware.distance()
    direction = "forward"
    for number, zone in enumerate(zones, start=1):
        direction = find(driving, lambda: colors.floor_color() == zone, f"{zone} zone",
                         corner, settings.ZONES_SEARCH, settings.HALF_ZONE, direction)
        pick(arm, f"PLATE_{number}")
        arm.put("ZONE")
        arm.fold()
        log(f"cube {number} is in the {zone} zone")


# ---------------------------------------------------------------- used by the sheets above

def find(driving, condition, what, corner, search, half_size, direction):
    """Drive on the line until condition() is True, then line up the arm with the thing we found.
    At the end of the search area, change direction. Returns the direction we found it in."""
    first, last = search
    for _ in range(3):
        here = hardware.distance() - corner
        reverse = direction == "reverse"
        room = here - first if reverse else last - here
        if room > 0 and driving.follow_until(condition, room, reverse=reverse):
            # We stopped at the edge of the thing. Its middle is half a size further.
            to_middle = -half_size if reverse else half_size
            driving.move(to_middle + settings.COLOR_SENSOR_FORWARD - settings.ARM_FORWARD)
            return direction
        direction = "forward" if reverse else "reverse"
        log(f"no {what} yet, now driving {direction}")
    raise SystemExit(f"STOP: Robot 1 cannot find the {what}")


def pick(arm, place):
    for attempt in (1, 2, 3):
        if arm.pick(place):
            return
        log(f"could not pick from {place} (try {attempt} of 3)")
    raise SystemExit(f"STOP: Robot 1 could not pick the cube from {place}")


def main():
    mode = settings.read_mode()
    log(f"mode: {mode}")
    if mode == "full":
        full()
    elif mode == "driving":
        from modes import test_driving
        test_driving.robot1()
    elif mode == "arm":
        from modes import test_arm
        test_arm.robot1()
    elif mode == "colors":
        from modes import test_colors
        test_colors.robot1()
    elif mode == "messages":
        from modes import test_messages
        test_messages.robot1()


if __name__ == "__main__":
    try:
        main()
    finally:                                   # also after an error
        hardware.stop()
        hardware.robot.step(hardware.STEP)
