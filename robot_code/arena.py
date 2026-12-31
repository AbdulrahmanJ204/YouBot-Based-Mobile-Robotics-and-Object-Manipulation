"""Looks at the real arena and moves the robot and the cubes in it (teleport).
ONLY modes.py uses this file. The members never need it: a real robot cannot do this."""
import math

import hardware
import settings

EAST, NORTH, SOUTH = 0.0, math.pi / 2, -math.pi / 2
ROW = {}                  # where the cubes stood when the simulation started


def _node(name):
    found = hardware.robot.getFromDef(name)
    if found is None:
        raise SystemExit(f"The world has nothing called {name}")
    return found


def _position(name):
    return _node(name).getPosition()


def _cube(color):
    return _node("CUBE_" + color.upper())


def remember_row():
    for color in settings.COLORS:
        ROW[color] = _cube(color).getPosition()


def array_colors():
    """The 8 colors that are really in the array."""
    array = _node("COLOR_MATRIX")
    return [array.getField(f"tile{number}").getSFString() for number in range(1, 9)]


def pose(place):
    """(x, y, heading) of a robot at a place on the route."""
    if place == "start":
        return _position("LOOP_1")[0], _position("LOOP_8")[1], NORTH
    if place == "corner 1":
        return _position("LOOP_1")[0], _position("LOOP_2")[1], EAST
    if place == "corner 2":
        return _position("LOOP_3")[0], _position("LOOP_2")[1], SOUTH
    if place == "purple mark 2":
        return (*_position("STOP_B")[:2], NORTH)
    if place == "side A":                                   # Robot 2 stops at the edge of its mark
        x, y, _ = _position("PLATFORM_STOP_A")
        return x + settings.HALF_MARK, y, NORTH


def robot_pose():
    m = hardware.robot.getSelf().getPose()
    return m[3], m[7], math.atan2(m[4], m[0])


def place_robot(place):
    x, y, heading = pose(place)
    robot = hardware.robot.getSelf()
    height = robot.getField("translation").getSFVec3f()[2]
    robot.getField("translation").setSFVec3f([x, y, height])
    robot.getField("rotation").setSFRotation([0, 0, 1, heading])
    robot.resetPhysics()


def _plate_point(place):
    """Where plate1 or plate2 of this robot is now."""
    forward, left, height = settings.PLACES[hardware.name][place]
    forward += settings.ARM_FORWARD
    x, y, heading = robot_pose()
    ground = hardware.robot.getSelf().getPosition()[2] - 0.105
    return (x + forward * math.cos(heading) - left * math.sin(heading),
            y + forward * math.sin(heading) + left * math.cos(heading), ground + height)


def _point(color, place):
    """Where the cube of this color must be when it is in a place."""
    if place == "row":
        return ROW[color]
    if place.startswith("plate"):
        return _plate_point(place)
    if place.startswith("zone"):                            # "zone red"
        x, y, z = _position("ZONE_" + place.split()[1].upper())
        x = _position("LOOP_7")[0] + settings.PLACES["robot1"]["zone"][1]       # as far as the arm goes
    else:
        x, y, z = _position(place)                          # A1, A2, B1 or B2
    return x, y, z + 0.019


def place_cube(color, place):
    x, y, z = _point(color, place)
    cube = _cube(color)
    cube.getField("translation").setSFVec3f([x, y, z + 0.002])
    cube.getField("rotation").setSFRotation([0, 0, 1, robot_pose()[2] if "plate" in place else 0])
    cube.resetPhysics()


def cube_problem(color, place):
    """Empty text if the cube is in its place, else what is wrong."""
    goal, real = _point(color, place), _cube(color).getPosition()
    allowed = 0.10 if place.startswith("zone") else 0.035   # the whole cube must be in the zone
    away = max(abs(goal[0] - real[0]), abs(goal[1] - real[1]))
    if away <= allowed and abs(goal[2] - real[2]) < 0.03:
        return ""
    return f"the {color} cube is not at {place} ({away * 100:.0f} cm away)"


def robot_problem(place):
    x, y, heading = pose(place)
    real_x, real_y, real_heading = robot_pose()
    away = math.hypot(x - real_x, y - real_y)
    turned = abs(math.degrees(math.remainder(heading - real_heading, 2 * math.pi)))
    if away <= 0.05 and turned <= 8:
        return ""
    return f"the robot is {away * 100:.0f} cm and {turned:.0f} degrees away from {place}"
