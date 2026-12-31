"""SHARED: driving on the black line, turning, sliding and stopping.

follow_line() and slide() make ONE small step, so call them inside a loop:

    while not at_corner():
        follow_line()
    stop()
"""
import math

import hardware
import settings

LINE_SPEED = 0.3          # m/s
SLIDE_SPEED = 0.2         # m/s
SPEED_UP = 1.0            # m/s per second: start slowly, so the cubes on the plate do not slide

SENSOR_GAP = 0.03         # metres between two line sensors
HALF_LINE = 0.025         # half the width of the black line
LATE = 0.004              # the robot sees things this many metres late (one step of driving)

KP = 4.0                  # how strongly to turn when the line is at one side
KD = 0.2                  # how strongly to turn when the line starts to move away
K_SIDE = 2.0              # the wheels can also push the robot sideways, back to the line

_last_error = 0.0         # where the line was in the last step (metres)
_speed = 0.0              # the speed in the last step
_direction = 0            # the last step on the line: 1 = forward, -1 = reverse, 0 = none
_corner = None            # hardware.distance() at the middle of the corner we are at


# ---------------------------------------------------------------- the line

def _on_line():
    """For each of the 3 line sensors: True on black or purple, False on the floor."""
    return [green < 110 for red, green, blue in hardware.line_rgb()]       # only the floor has green


def _line_error():
    """How far the line is from the middle sensor, in metres.
    Positive = the line is to the left (Robot 2: to the front)."""
    first, middle, last = _on_line()
    if first == last:
        return 0.0 if middle or first else _last_error      # line lost: remember the last side
    distance = SENSOR_GAP / 2 if middle else SENSOR_GAP
    return distance if first else -distance


def _steer():
    """The PD controller. Returns (speed sideways, speed of turning) to go back to the line."""
    global _last_error
    error = _line_error()
    change = (error - _last_error) / hardware.DT
    _last_error = error
    return K_SIDE * error, KP * error + KD * change


def _faster(limit):
    """A little faster in every step, until the limit."""
    global _speed
    _speed = min(limit, _speed + SPEED_UP * hardware.DT)
    return _speed


def follow_line(reverse=False):
    """Drive one small step on the line, forward or in reverse."""
    global _direction
    _direction = -1 if reverse else 1
    side, turning = _steer()
    # In reverse, turning moves the robot to the other side, so turn the other way.
    hardware.drive(forward=_faster(LINE_SPEED) * _direction, left=side, turn=turning * _direction)
    hardware.step()


def slide(side):
    """Robot 2: one small step sideways on the short line, to the "left" or "right"."""
    global _direction
    _direction = 0
    direction = 1 if side == "left" else -1
    front, turning = _steer()
    hardware.drive(forward=front, left=_faster(SLIDE_SPEED) * direction, turn=-turning * direction)
    hardware.step()


def at_corner():
    """True when the line ends: all 3 line sensors see the floor."""
    global _corner
    if any(_on_line()):
        return False
    here = hardware.distance()
    if _corner is None or abs(here - _corner) > 0.10:       # a new corner: remember where it is
        _corner = here - HALF_LINE * _direction             # the line ends just after its middle
    return True


# ---------------------------------------------------------------- without the line

def stop():
    """Stop at the place where the sensors saw the thing you were looking for.
    The robot sees it a little late and rolls a little more, so it goes back a few millimetres."""
    global _last_error, _speed, _direction
    place = hardware.distance() - LATE * _direction
    _last_error = _speed = 0.0
    _direction = 0
    hardware.stop()
    hardware.wait(0.2)
    _drive_to(place)


def _drive_to(goal):
    """Drive straight until hardware.distance() is at the goal. Slow near the end."""
    while abs(goal - hardware.distance()) > 0.001:
        left_to_go = goal - hardware.distance()
        speed = max(0.02, min(LINE_SPEED, 2 * abs(left_to_go)))
        hardware.drive(forward=math.copysign(speed, left_to_go))
        hardware.step()
    hardware.stop()
    hardware.wait(0.2)


def drive_distance(metres):
    """Drive straight, then stop. Negative = backward."""
    _drive_to(hardware.distance() + metres)


def _wheel_turning():
    """How far the wheels have turned the robot, in radians. Left is positive."""
    front_right, front_left, back_right, back_left = hardware.wheel_angles()
    metres = (front_right - front_left + back_right - back_left) / 4 * settings.WHEEL_RADIUS
    return metres / (settings.WHEEL_FORWARD + settings.WHEEL_SIDE)


def turn(side):
    """Turn 90 degrees on the spot, to the "left" or "right", then stop.
    At a corner it first goes back a little, to the middle of the corner."""
    global _corner
    if _corner is not None and abs(hardware.distance() - _corner) < 0.10:
        _drive_to(_corner)
    _corner = None
    direction = 1 if side == "left" else -1
    goal = _wheel_turning() + direction * math.radians(90) * settings.TURN_SLIP
    while (goal - _wheel_turning()) * direction > 0.002:
        left_to_go = abs(goal - _wheel_turning())
        hardware.drive(turn=direction * max(0.1, min(1.0, 3 * left_to_go)))
        hardware.step()
    stop()
