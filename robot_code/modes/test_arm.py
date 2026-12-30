"""Mode "arm": tests only arm.py. The robots teleport to every place where the arm works."""
import arm
import hardware
import world
from hardware import log


def move(start, end):
    if not arm.pick(start):
        raise SystemExit(f"FAIL: could not pick from {start}")
    arm.put(end)
    log(f"moved a cube from {start} to {end}")


def go(pose):
    arm.fold()
    world.teleport(*pose)
    hardware.wait(0.5)


def wait_for_cubes(color1, spot1, color2, spot2):
    """Wait until the other robot has put both cubes down and has folded its arm."""
    end = hardware.robot.getTime() + 180
    while not (world.cube_is_at(color1, spot1) and world.cube_is_at(color2, spot2)):
        if hardware.robot.getTime() > end:
            raise SystemExit(f"FAIL: the cubes did not arrive at {spot1} and {spot2}")
        hardware.step()
    hardware.wait(5)


def robot1():
    (cube1, zone1), (cube2, zone2) = world.right_plan()[:2]

    for color, plate in ((cube1, "PLATE_1"), (cube2, "PLATE_2")):
        go(world.pose_beside_cube(color))
        move("FLOOR", plate)

    go(world.pose_beside_platform("A"))
    move("PLATE_2", "A1")
    move("PLATE_1", "A2")

    go(world.pose_beside_platform("B"))
    log("waiting for Robot 2")
    wait_for_cubes(cube2, "B1", cube1, "B2")
    move("B1", "PLATE_2")
    move("B2", "PLATE_1")

    for zone, plate in ((zone1, "PLATE_1"), (zone2, "PLATE_2")):
        go(world.pose_beside_zone(zone))
        move(plate, "ZONE")
    arm.fold()
    world.check_cubes([(cube1, zone1), (cube2, zone2)])
    log("arm test finished")


def robot2():
    (cube1, _), (cube2, _) = world.right_plan()[:2]
    go(world.pose_robot2("A"))
    log("waiting for Robot 1")
    wait_for_cubes(cube2, "A1", cube1, "A2")
    move("A1", "PLATE_2")
    move("A2", "PLATE_1")
    go(world.pose_robot2("B"))
    move("PLATE_1", "B2")
    move("PLATE_2", "B1")
    arm.fold()
    log("Robot 2 finished")
