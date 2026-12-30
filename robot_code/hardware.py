"""The motors and sensors of the robot, with simple names. Members use this file, not Webots."""
from controller import Supervisor

import settings
from todo import todo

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
for _sensor in _wheel_sensors + _joint_sensors + _finger_sensors + list(_cameras.values()):
    if _sensor:
        _sensor.enable(STEP)
_extra_distance = 0.0                      # used only by the fake driving
after_step = None                          # used only by the fake drive()


# ---------------------------------------------------------------- time

def step():
    """Let the simulation run for one step. Call it in every loop."""
    if robot.step(STEP) == -1:
        raise SystemExit
    if after_step:
        after_step()


def wait(seconds):
    end = robot.getTime() + seconds
    while robot.getTime() < end:
        step()


def log(*words):
    print(f"[{name} {robot.getTime():6.1f}s]", *words, flush=True)


# ---------------------------------------------------------------- wheels

@todo
def drive(forward=0.0, left=0.0, turn=0.0):
    """MEMBER 2 writes this function.
    Set the speed: forward and left in m/s, turn in rad/s (positive = to the left).
    The robot keeps this speed until you call drive() or stop() again.

    Turn the three speeds into 4 wheel speeds, then call _wheels[i].setVelocity(radians per second):
    _wheels[0] = front right, [1] = front left, [2] = back right, [3] = back left.
    You need settings.WHEEL_RADIUS, WHEEL_FORWARD and WHEEL_SIDE."""


def stop():
    drive(0, 0, 0)


def wheel_angles():
    """Front right, front left, back right, back left, in radians."""
    return [sensor.getValue() for sensor in _wheel_sensors]


def distance():
    """Metres driven forward since the start. Reverse makes it smaller."""
    return sum(wheel_angles()) / 4 * settings.WHEEL_RADIUS + _extra_distance


def add_fake_distance(metres):
    global _extra_distance
    _extra_distance += metres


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
