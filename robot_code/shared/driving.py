"""SHARED: driving on the black line, turning, sliding and stopping.

follow_line() and slide() make ONE small step, so call them inside a loop:

    while not at_corner():
        follow_line()
    stop()
"""
import math

import hardware
import settings

# Speeds are wheel speeds in radians per second (like in the omni wheels controller).
LINE_SPEED = 6.0
SLIDE_SPEED = 4.0
SPEED_UP = 20.0           # rad/s per second: start slowly, so the cubes on the plate do not slide
DRIVE_SPEED = 1.6         # when we drive a known distance
TURN_SPEED = 4.0

HALF_LINE = 0.025         # half the width of the black line
LATE = 0.004              # the robot sees things this many metres late

# Weights of the 3 line sensors.  Robot 1: [left, center, right].  Robot 2: [front, center, rear].
WEIGHTS = [-1000, 0, 1000]

# PID factors.  steering is from -100 (turn left) to 100 (turn right), like in the e-puck.
KP = 0.01
KD = 0.5
KI = 0

_last_error = 0           # the last error, used by the PID
_integral = 0             # the sum of the errors, used by the PID
_speed = 0.0              # the speed in the last step
_direction = 0            # the last step on the line: 1 = forward, -1 = reverse, 0 = none
_corner = None            # hardware.distance() at the middle of the corner we are at


# ---------------------------------------------------------------- the sensors

def get_line_state():
    """1 = black line (or purple mark), 0 = floor. One value for each sensor."""
    return [1 if green < 110 else 0 for red, green, blue in hardware.line_rgb()]


def get_sensors_value():
    """The weighted sum of the sensors, divided by the number of sensors on the line.
    0 = the line is in the middle. Returns None if no sensor sees the line."""
    line = get_line_state()
    active_count = sum(line)
    if active_count == 0:
        return None
    value = 0
    for index, active in enumerate(line):
        if active:
            value += WEIGHTS[index]
    return value / active_count


# ---------------------------------------------------------------- steering and PID

def range_conversion(s_start, s_end, d_start, d_end, value):
    """Maps a value from one range to another."""
    ration = abs((value - s_start) / (s_end - s_start))
    if d_start < d_end:
        return d_start + abs(d_end - d_start) * ration
    if d_start > d_end:
        return d_start - abs(d_end - d_start) * ration
    return d_start


def run_motors_stearing(stearing, velocity):
    """From -100 to 0 the robot turns left, from 0 to 100 it turns right."""
    right_velocity = (velocity if stearing < 0
                      else range_conversion(0, 100, velocity, -velocity, stearing))
    left_velocity = (velocity if stearing > 0
                     else range_conversion(0, -100, velocity, -velocity, stearing))
    # The KUKA has 4 wheels: the two right wheels are the same, and the two left wheels.
    hardware.set_motors_velocity(right_velocity, left_velocity, right_velocity, left_velocity)


def pid_step():
    """One step of the PID. Returns the steering."""
    global _last_error, _integral
    value = get_sensors_value()
    error = _last_error if value is None else value     # positive = the line is to the right

    P = KP * error
    D = KD * (error - _last_error)
    I = KI * _integral

    _last_error = error
    _integral += error

    return max(-100, min(100, P + I + D))


def _speed_up(limit):
    """A little faster in every step, until the limit."""
    global _speed
    _speed = min(limit, _speed + SPEED_UP * hardware.DT)
    return _speed


# ---------------------------------------------------------------- following the line

def follow_line(reverse=False):
    """Drive one small step on the line, forward or in reverse."""
    global _direction
    _direction = -1 if reverse else 1
    steering = pid_step()
    # With a negative velocity the robot also turns to the other side, as it must in reverse.
    run_motors_stearing(steering, _speed_up(LINE_SPEED) * _direction)
    hardware.step()


def slide(side):
    """Robot 2: one small step on the short line, to the "left" or "right".
    If the line is not under the middle of the robot, this step goes back to the line."""
    global _direction
    _direction = 0
    speed = _speed_up(SLIDE_SPEED)
    if side == "left":
        hardware.move_left(speed)
    else:
        hardware.move_right(speed)
    hardware.step()


def at_corner():
    """True when the line ends: all 3 line sensors see the floor."""
    global _corner
    if sum(get_line_state()) > 0:
        return False
    here = hardware.distance()
    if _corner is None or abs(here - _corner) > 0.10:       # a new corner: remember where it is
        _corner = here - HALF_LINE * _direction             # the line ends just after its middle
    return True


# ---------------------------------------------------------------- moving with the wheel sensors

def stop():
    """Stop at the place where the sensors saw the thing you were looking for.
    The robot sees it a little late, so it goes back a few millimetres."""
    global _last_error, _integral, _speed, _direction
    place = hardware.distance() - LATE * _direction
    _last_error = _integral = 0
    _speed = 0.0
    _direction = 0
    hardware.stop()
    hardware.wait(0.2)
    _drive_to(place)


def _drive_to(goal):
    """Drive straight until the wheel sensors reach the goal."""
    direction = 1 if goal > hardware.distance() else -1
    if direction == 1:
        hardware.move_forward(DRIVE_SPEED)
    else:
        hardware.move_backward(DRIVE_SPEED)
    while (goal - hardware.distance()) * direction > 0.001:
        hardware.step()
    hardware.stop()
    hardware.wait(0.2)


def drive_distance(metres):
    """Drive straight, then stop. Negative = backward."""
    _drive_to(hardware.distance() + metres)


def turn_angle(angle):
    """Turn on the spot by an angle in degrees. Positive = left, negative = right."""
    # Each wheel moves on a circle around the middle of the robot.
    radius = settings.WHEEL_FORWARD + settings.WHEEL_SIDE
    distance = (2 * math.pi * radius) / (360 / abs(angle))
    wheel_angle = distance / settings.WHEEL_RADIUS * settings.TURN_SLIP

    direction = 1 if angle > 0 else -1
    start = hardware.wheel_angles()[0]                      # the front right wheel
    if direction == 1:
        hardware.turn_ccw(TURN_SPEED)
    else:
        hardware.turn_cw(TURN_SPEED)
    while (hardware.wheel_angles()[0] - start) * direction < wheel_angle:
        hardware.step()
    stop()


def turn(side):
    """Turn 90 degrees on the spot, to the "left" or "right", then stop.
    At a corner it first goes back a little, to the middle of the corner."""
    global _corner
    if _corner is not None and abs(hardware.distance() - _corner) < 0.10:
        _drive_to(_corner)
    _corner = None
    turn_angle(90 if side == "left" else -90)