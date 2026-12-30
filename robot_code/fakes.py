"""A fake version of every function the members must write.

They use world.py to move things without wheels or arm, so the whole project runs from day one.
They also check the brain: a fake arm refuses a cube that the real arm could not reach.
"""
import math

import hardware
import settings
import world

SPEED = 1.6             # m/s, faster than the real robot, to save time
TURN_SPEED = 6.0        # rad/s
_held = None            # color of the cube in the fake gripper
_tiles = []
_on_tile = False


# ---------------------------------------------------------------- hardware.drive

def hardware_drive(forward=0.0, left=0.0, turn=0.0):
    """Move the robot a little after every step, as if the wheels were turning."""
    def move_a_little():
        x, y, h = world.pose()
        f, l = forward * hardware.DT, left * hardware.DT
        world.teleport(x + f * math.cos(h) - l * math.sin(h),
                       y + f * math.sin(h) + l * math.cos(h), h + turn * hardware.DT)
        hardware.add_fake_distance(f)

    hardware.after_step = move_a_little if forward or left or turn else None


# ---------------------------------------------------------------- driving

def _go(forward=0.0, left=0.0):
    """One small step of the fake wheels."""
    if _held:
        raise SystemExit("ERROR in the brain: driving with a cube in the gripper")
    x, y, h = world.pose()
    world.teleport(x + forward * math.cos(h) - left * math.sin(h),
                   y + forward * math.sin(h) + left * math.cos(h), h)
    hardware.add_fake_distance(forward)
    hardware.step()


def _go_exactly(distance, sideways=False):
    small = SPEED * hardware.DT
    while abs(distance) > 1e-6:
        part = max(-small, min(small, distance))
        _go(left=part) if sideways else _go(forward=part)
        distance -= part


def _ahead(points):
    """Distance to the nearest point that is straight ahead."""
    seen = [world.seen_from_robot((p[0], p[1], 0)) for p in points]
    ahead = [forward for forward, left, _ in seen if forward > 0.05 and abs(left) < 0.1]
    if not ahead:
        raise SystemExit("ERROR in the brain: there is nothing ahead on the line")
    return min(ahead)


def driving_follow_to_corner():
    _go_exactly(_ahead(world.corners().values()))


def driving_follow_to_mark():
    marks = [world.position("STOP_A"), world.position("STOP_B")]
    _go_exactly(_ahead(marks) - settings.HALF_MARK)


def driving_follow_until(condition, max_distance, reverse=False):
    driven, small = 0.0, 0.8 * hardware.DT
    while driven < max_distance:
        if condition():
            return True
        _go(forward=-small if reverse else small)
        driven += small
    return False


def driving_turn(side):
    x, y, heading = world.pose()
    goal = round(heading / (math.pi / 2)) + (1 if side == "left" else -1)
    goal *= math.pi / 2
    while abs(goal - heading) > 1e-6:
        small = TURN_SPEED * hardware.DT
        heading += max(-small, min(small, goal - heading))
        world.teleport(x, y, heading)
        hardware.step()


def driving_move(distance):
    _go_exactly(distance)


def driving_slide_to_mark(side):
    goal = world.pose_robot2(side)[0]
    _go_exactly(world.pose()[0] - goal, sideways=True)      # it faces north: left is minus x


# ---------------------------------------------------------------- arm

def _target(place):
    """Where a place really is, as (forward, left, height) from the arm's base."""
    if place in ("A1", "A2", "B1", "B2"):
        x, y, z = world.position(place)
        forward, left, height = world.seen_from_robot((x, y, z + 0.024))
        return forward - settings.ARM_FORWARD, left, height
    if place == "FLOOR":                                    # the cube beside the arm, near or far
        for color in settings.COLORS:
            forward, left, height = world.seen_from_robot(world.cube_position(color))
            if abs(forward - settings.ARM_FORWARD) < 0.04 and 0.2 < left < 0.6 and height < 0.05:
                return forward - settings.ARM_FORWARD, left, height
    return settings.PLACES[hardware.name][place]


def _can_reach(target):
    far = math.hypot(target[0], target[1])
    limit = 0.33 if target[2] < 0.1 else 0.44               # measured with the real arm
    if far > limit:
        hardware.log(f"the arm cannot reach: {far:.2f} m, the limit is {limit} m")
    return far <= limit


def _find_cube(target, tolerance):
    for color in settings.COLORS:
        forward, left, height = world.seen_from_robot(world.cube_position(color))
        if (abs(forward - settings.ARM_FORWARD - target[0]) < tolerance
                and abs(left - target[1]) < tolerance and abs(height - target[2]) < 0.03):
            return color
    return None


def arm_fold():
    hardware.wait(0.2)


def arm_pick(place):
    global _held
    if _held:
        raise SystemExit("ERROR in the brain: pick, but the gripper is full")
    target = _target(place)
    color = _find_cube(target, 0.04)
    hardware.wait(0.3)
    if color is None:
        hardware.log(f"there is no cube at {place}")
        return False
    if not _can_reach(target):
        return False
    _held = color
    return True


def arm_put(place):
    global _held
    if not _held:
        raise SystemExit("ERROR in the brain: put, but the gripper is empty")
    target = _target(place)
    other = _find_cube(target, 0.045)
    if other and other != _held:
        raise SystemExit(f"ERROR in the brain: {place} is not free, the {other} cube is there")
    if not _can_reach(target):
        raise SystemExit(f"ERROR in the brain: {place} is too far")
    forward, left, height = target
    world.move_cube(_held, world.point_from_robot(forward + settings.ARM_FORWARD, left,
                                                  height + 0.002), world.pose()[2])
    _held = None
    hardware.wait(0.3)


# ---------------------------------------------------------------- colors

def _inside(point, center, half):
    return abs(point[0] - center[0]) < half and abs(point[1] - center[1]) < half


def colors_floor_color():
    point = world.point_from_robot(settings.COLOR_SENSOR_FORWARD, 0.15, 0)
    x, y, _ = world.position("COLOR_MATRIX")
    for i, color in enumerate(world.tiles()):
        if _inside(point, (x, y + 0.23 * i), 0.09):
            return color
    for color in settings.COLORS:
        if _inside(point, world.position("ZONE_" + color.upper()), 0.125):
            return color
    return None


def colors_cube_color():
    for color in settings.COLORS:
        forward, left, height = world.seen_from_robot(world.cube_position(color))
        if (abs(forward - settings.COLOR_SENSOR_FORWARD) < 0.025
                and 0.18 < left < 0.42 and height < 0.05):
            return color
    return None


def colors_save_tiles():
    global _on_tile
    color = colors_floor_color()
    if color and not _on_tile:
        _tiles.append(color)
    _on_tile = color is not None
    return len(_tiles) >= 8


def colors_forget_tiles():
    global _on_tile
    _tiles.clear()
    _on_tile = False


def colors_make_plan():
    cubes, zones = _tiles[:4], _tiles[4:8]
    if sorted(cubes) != sorted(settings.COLORS) or sorted(zones) != sorted(settings.COLORS):
        return None
    return list(zip(cubes, zones))


# ---------------------------------------------------------------- messages
# Without ROS: each robot writes in its own customData field, and the other one reads it.

def _send(text):
    hardware.robot.getSelf().getField("customData").setSFString(text)


def _wait(robot_def, text):
    field = world.node(robot_def).getField("customData")
    next_print = hardware.robot.getTime() + 20
    while field.getSFString() != text:
        hardware.step()
        if hardware.robot.getTime() > next_print:
            next_print += 20
            hardware.log(f"still waiting for '{text}'")


def messages_send_cubes_ready(trip):
    _send(f"cubes ready {trip}")


def messages_wait_cubes_ready(trip):
    _wait("ROBOT_1", f"cubes ready {trip}")


def messages_send_delivered(trip):
    _send(f"delivered {trip}")


def messages_wait_delivered(trip):
    _wait("ROBOT_2", f"delivered {trip}")
