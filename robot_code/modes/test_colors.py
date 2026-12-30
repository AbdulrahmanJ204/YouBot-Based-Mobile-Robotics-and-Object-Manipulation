"""Mode "colors": tests only colors.py. The robot drives straight, without following the line."""
import colors
import hardware
import settings
import world
from hardware import log

SPEED = 0.2


def drive_until(condition, max_distance):
    """Drive straight until condition() is True. Returns False if it never happens."""
    start = hardware.distance()
    found = condition()
    while not found and hardware.distance() - start < max_distance:
        hardware.drive(SPEED)
        hardware.step()
        found = condition()
    hardware.stop()
    hardware.wait(0.3)
    return found


def result(ok, text):
    log(f"{'PASS' if ok else 'FAIL'}: {text}")


def robot1():
    log("1. the 8 tiles")
    saved = drive_until(colors.save_tiles, 2.4)
    plan = colors.make_plan() if saved else None
    log("your plan :", plan)
    log("real tiles:", world.tiles())
    valid = all(sorted(half) == sorted(settings.COLORS)
                for half in (world.tiles()[:4], world.tiles()[4:]))
    result(plan is not None and [tuple(p) for p in plan] == world.right_plan() if valid
           else saved and plan is None, "the plan" if valid else "the tiles are not valid, plan is None")

    log("2. the cubes")
    x, y = world.corners()[1]
    world.teleport(x + 0.15, y, world.EAST)
    hardware.wait(0.5)
    seen = []

    def look():
        color = colors.cube_color()
        if color and (not seen or seen[-1] != color):
            seen.append(color)
        return False

    drive_until(look, 1.6)
    real = sorted(settings.COLORS, key=lambda c: world.cube_position(c)[0])
    result(seen == real, f"the cubes, you saw {seen}, real {real}")

    log("3. the zones")
    x, y = world.corners()[6]
    for cube, zone in plan or world.right_plan():
        world.teleport(x, y - 0.15, world.SOUTH)
        hardware.wait(0.5)
        found = drive_until(lambda: colors.floor_color() == zone, 2.4)
        sensor = world.point_from_robot(settings.COLOR_SENSOR_FORWARD, 0.15, 0)
        real_zone = world.position("ZONE_" + zone.upper())
        ok = found and abs(sensor[1] - real_zone[1]) < 0.16
        result(ok, f"the {cube} cube goes here, in the {zone} zone")
        hardware.wait(1)
    log("colors test finished")
