"""Looks at the real world and moves things in it (teleport).

ONLY for the test modes and the fakes. Never use it in driving, arm, colors or messages:
a real robot cannot do this.
"""
import functools
import math

import hardware
import settings

if not hardware.robot.getSupervisor():
    raise SystemExit(f"Set 'supervisor TRUE' on {hardware.name} in the world, then reload.")

_me = hardware.robot.getSelf()
EAST, NORTH, WEST, SOUTH = 0.0, math.pi / 2, math.pi, -math.pi / 2


@functools.lru_cache(None)
def node(def_name):
    found = hardware.robot.getFromDef(def_name)
    if found is None:
        raise SystemExit(f"The world has nothing called {def_name}")
    return found


@functools.lru_cache(None)
def position(def_name):
    """Where a thing of the arena is. Only for things that never move, not for cubes."""
    return tuple(node(def_name).getPosition())


def _where(thing):
    """(x, y, height, heading) of a robot or a cube now."""
    m = thing.getPose()                     # Webots sends it in every step, see below
    return m[3], m[7], m[11], math.atan2(m[4], m[0])


def _cube(color):
    return node("CUBE_" + color.upper())


def cube_position(color):
    return _where(_cube(color))[:3]


def pose():
    """x, y and heading of this robot."""
    x, y, _, heading = _where(_me)
    return x, y, heading


_me.enablePoseTracking(hardware.STEP)
for _color in settings.COLORS:
    _cube(_color).enablePoseTracking(hardware.STEP)
hardware.step()


def ground(x, y):
    """Height of the floor: the platform is 0.1 m high."""
    return 0.1 if abs(x) < 0.75 and abs(y) < 0.75 else 0.0


def seen_from_robot(point):
    """A point in the world as (forward, left, height) from the middle of the robot."""
    x, y, heading = pose()
    dx, dy = point[0] - x, point[1] - y
    return (dx * math.cos(heading) + dy * math.sin(heading),
            dy * math.cos(heading) - dx * math.sin(heading),
            point[2] - ground(x, y))


def point_from_robot(forward, left, height):
    """The opposite of seen_from_robot."""
    x, y, heading = pose()
    return [x + forward * math.cos(heading) - left * math.sin(heading),
            y + forward * math.sin(heading) + left * math.cos(heading),
            ground(x, y) + height]


def move_cube(color, point, heading=0.0):
    thing = _cube(color)
    thing.getField("translation").setSFVec3f(list(point))
    thing.getField("rotation").setSFRotation([0, 0, 1, heading])
    thing.resetPhysics()


def cubes_on_plate():
    result = []
    for color in settings.COLORS:
        forward, left, height = seen_from_robot(cube_position(color))
        if -0.32 < forward < 0.05 and abs(left) < 0.16 and height > 0.14:
            result.append(color)
    return result


def teleport(x, y, heading):
    """Put this robot somewhere else, together with the cubes on its plate."""
    carried = [(color, seen_from_robot(cube_position(color)),
                _where(_cube(color))[3] - pose()[2]) for color in cubes_on_plate()]
    _me.getField("translation").setSFVec3f([x, y, ground(x, y) + 0.105])
    _me.getField("rotation").setSFRotation([0, 0, 1, heading])
    _me.resetPhysics()
    cos, sin = math.cos(heading), math.sin(heading)
    for color, (forward, left, height), turned in carried:
        move_cube(color, (x + forward * cos - left * sin, y + forward * sin + left * cos,
                          ground(x, y) + height), heading + turned)


# ---------------------------------------------------------------- places on the line

@functools.lru_cache(None)
def corners():
    """The 8 corners of the line, number: (x, y)."""
    x = {i: position(f"LOOP_{i}")[0] for i in (1, 3, 5, 7)}
    y = {i: position(f"LOOP_{i}")[1] for i in (2, 4, 6, 8)}
    return {1: (x[1], y[2]), 2: (x[3], y[2]), 3: (x[3], y[4]), 4: (x[5], y[4]),
            5: (x[5], y[6]), 6: (x[7], y[6]), 7: (x[7], y[8]), 8: (x[1], y[8])}


def pose_beside_cube(color):
    """Robot 1 on the line with its arm beside a cube."""
    return (cube_position(color)[0] - settings.ARM_FORWARD,
            corners()[1][1], EAST)


def pose_beside_platform(side):
    """Robot 1 with its arm between the two spots of side "A" or "B"."""
    x, y, _ = position("STOP_" + side)
    return x, y, SOUTH if side == "A" else NORTH


def pose_beside_zone(color):
    """Robot 1 on the line with its arm beside a zone."""
    return corners()[6][0], position("ZONE_" + color.upper())[1] + settings.ARM_FORWARD, SOUTH


def pose_robot2(side):
    """Robot 2 with its arm between the two spots of side "A" or "B"."""
    x, y, _ = position("PLATFORM_STOP_" + side)
    inner_edge = settings.HALF_MARK if side == "A" else -settings.HALF_MARK
    return x + inner_edge, y, NORTH


# ---------------------------------------------------------------- the right answers

@functools.lru_cache(None)
def tiles():
    """The 8 colors of the array, in order."""
    matrix = node("COLOR_MATRIX")
    return [matrix.getField(f"tile{i}").getSFString() for i in range(1, 9)]


def right_plan():
    """The 4 pairs (cube, zone) that make_plan() should return."""
    colors = tiles()
    return list(zip(colors[:4], colors[4:]))


def cube_is_at(color, def_name, tolerance=0.035):
    x, y, z = cube_position(color)
    sx, sy, sz = position(def_name)
    return (abs(x - sx) < tolerance and abs(y - sy) < tolerance
            and abs(z - sz - 0.025) < 0.02)


def cube_in_zone(color, zone):
    return cube_is_at(color, "ZONE_" + zone.upper(), tolerance=0.125)


def check_cubes(plan):
    """Print PASS or FAIL for every cube of the plan."""
    good = True
    for color, zone in plan:
        ok = cube_in_zone(color, zone)
        good = good and ok
        hardware.log(f"{'PASS' if ok else 'FAIL'}: {color} cube in the {zone} zone")
    return good
