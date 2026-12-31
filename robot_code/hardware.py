"""The motors and sensors of the robot, with simple names. Members use this file, not Webots."""
from controller import Supervisor

import settings

robot = Supervisor()
name = robot.getName()                     # "robot1" or "robot2"
STEP = 16                                  # milliseconds between two readings
DT = STEP / 1000                           # the same in seconds, for the PID


def _device(device_name):
    if device_name not in _names:
        return None
    return robot.getDevice(device_name)


_names = [robot.getDeviceByIndex(i).getName() for i in range(robot.getNumberOfDevices())]
_wheels = [_device(f"wheel{i}") for i in (1, 2, 3, 4)]
_wheel_sensors = [_device(f"wheel{i}sensor") for i in (1, 2, 3, 4)]
_joints = [_device(f"arm{i}") for i in (1, 2, 3, 4, 5)]
_joint_sensors = [_device(f"arm{i}sensor") for i in (1, 2, 3, 4, 5)]
_fingers = [_device("finger::left"), _device("finger::right")]
_finger_sensors = [_device("finger::leftsensor"), _device("finger::rightsensor")]
_LINE = {"robot1": ("line_sensor_left", "line_sensor_center", "line_sensor_right"),
         "robot2": ("platform_line_sensor_front", "platform_line_sensor_center",
                    "platform_line_sensor_rear")}[name]
_cameras = {n: _device(n) for n in _LINE + ("ground_color_sensor", "side_color_sensor")}

for _wheel in _wheels:
    _wheel.setPosition(float("inf"))
    _wheel.setVelocity(0.0)
for _finger in _fingers:
    _finger.setAvailableForce(10)          # newtons. With the full 100, the cube jumps out of the hand
for _sensor in _wheel_sensors + _joint_sensors + _finger_sensors + list(_cameras.values()):
    if _sensor:
        _sensor.enable(STEP)


# ---------------------------------------------------------------- time

def step():
    """Let the simulation run for one step. Call it in every loop."""
    if robot.step(STEP) == -1:
        raise SystemExit


def wait(seconds):
    end = robot.getTime() + seconds
    while robot.getTime() < end:
        step()


def log(*words):
    print(f"[{name} {robot.getTime():6.1f}s]", *words, flush=True)


# ---------------------------------------------------------------- wheels
# All speeds here are wheel speeds in radians per second.

def set_motors_velocity(wheel1_v, wheel2_v, wheel3_v, wheel4_v):
    """Front right, front left, back right, back left."""
    for wheel, velocity in zip(_wheels, (wheel1_v, wheel2_v, wheel3_v, wheel4_v)):
        wheel.setVelocity(velocity)


def move_forward(velocity):
    set_motors_velocity(velocity, velocity, velocity, velocity)


def move_backward(velocity):
    set_motors_velocity(-velocity, -velocity, -velocity, -velocity)


def move_left(velocity):
    set_motors_velocity(velocity, -velocity, -velocity, velocity)


def move_right(velocity):
    set_motors_velocity(-velocity, velocity, velocity, -velocity)


def turn_cw(velocity):
    set_motors_velocity(-velocity, velocity, -velocity, velocity)


def turn_ccw(velocity):
    set_motors_velocity(velocity, -velocity, velocity, -velocity)


def stop():
    set_motors_velocity(0, 0, 0, 0)


def wheel_angles():
    """Front right, front left, back right, back left, in radians."""
    return [sensor.getValue() for sensor in _wheel_sensors]


def distance():
    """Metres driven forward since the start. Reverse makes it smaller."""
    return sum(wheel_angles()) / 4 * settings.WHEEL_RADIUS


# ---------------------------------------------------------------- sensors

def rgb(sensor_name):
    """(red, green, blue) from 0 to 255 at the middle of a sensor's picture."""
    camera = _cameras[sensor_name]
    if camera is None:
        raise SystemExit(f"{name} has no sensor called {sensor_name}. Member 1 must add it.")
    image, width, height = camera.getImage(), camera.getWidth(), camera.getHeight()
    total = [0, 0, 0]
    for y in (height // 2 - 1, height // 2):
        for x in (width // 2 - 1, width // 2):
            i = 4 * (y * width + x)                      # Webots stores blue, green, red, alpha
            total = [total[0] + image[i + 2], total[1] + image[i + 1], total[2] + image[i]]
    return tuple(value // 4 for value in total)


def line_rgb():
    """The three line sensors, each one (red, green, blue).
    Robot 1: [left, center, right].  Robot 2: [front, center, rear]."""
    return [rgb(sensor_name) for sensor_name in _LINE]


def floor_rgb():
    """Robot 1 only: the color sensor that looks at the floor (tiles and zones)."""
    return rgb("ground_color_sensor")


def cube_rgb():
    """Robot 1 only: the color sensor that looks to the left (cubes)."""
    return rgb("side_color_sensor")


# ---------------------------------------------------------------- arm

def set_joint(number, angle, speed=1.0):
    """Move arm joint 1 to 5 to an angle. It moves while step() is called."""
    _joints[number - 1].setVelocity(speed)
    _joints[number - 1].setPosition(angle)


def joint(number):
    """The angle of arm joint 1 to 5 now."""
    return _joint_sensors[number - 1].getValue()


def set_gripper(opening):
    """How far each finger moves out: 0.0 = closed, 0.025 = open."""
    for finger in _fingers:
        finger.setPosition(opening)


def gripper():
    """How far the fingers are open now (average of the two)."""
    return sum(sensor.getValue() for sensor in _finger_sensors) / 2


step()                                     # so the first readings are valid