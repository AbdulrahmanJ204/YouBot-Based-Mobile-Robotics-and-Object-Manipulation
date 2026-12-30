"""All the numbers and names of the project. Distances in metres, angles in radians."""
import os

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODES = ("full", "driving", "arm", "colors", "messages")

COLORS = ("red", "yellow", "green", "blue")

# --- the robot ---
WHEEL_RADIUS = 0.05
WHEEL_FORWARD, WHEEL_SIDE = 0.228, 0.158   # from the middle of the robot to a wheel
ARM_FORWARD = 0.156                        # the arm is this far in front of the middle
COLOR_SENSOR_FORWARD = 0.0                 # the two color sensors are at the middle

# --- lining up the arm (used by the brains) ---
HALF_CUBE, HALF_ZONE, HALF_MARK = 0.025, 0.125, 0.035

# --- how far to search on the line, measured from the corner before it ---
CUBES_SEARCH = (0.15, 1.75)    # corner 1 to the end of the cube row
ZONES_SEARCH = (0.15, 2.60)    # corner 6 to the end of the zones

# --- where the arm must go: (forward, left, height) ---
# forward and left start at the arm's base. height starts at the ground the robot stands on,
# and is the middle of the cube. Right is a negative left.
PLACES = {
    "robot1": {
        "FLOOR": (0.0, 0.30, 0.025),
        "PLATE_1": (-0.256, 0.055, 0.179),
        "PLATE_2": (-0.256, -0.055, 0.179),
        "A1": (-0.06, 0.26, 0.125),
        "A2": (0.06, 0.26, 0.125),
        "B1": (0.06, 0.26, 0.125),
        "B2": (-0.06, 0.26, 0.125),
        "ZONE": (0.0, 0.27, 0.025),
    },
    "robot2": {
        "PLATE_1": (-0.256, 0.055, 0.179),
        "PLATE_2": (-0.256, -0.055, 0.179),
        "A1": (0.06, 0.28, 0.025),
        "A2": (-0.06, 0.28, 0.025),
        "B1": (0.06, -0.28, 0.025),
        "B2": (-0.06, -0.28, 0.025),
    },
}


def read_mode():
    """The first word in mode.txt that is not in a # line. No file means "full"."""
    path = os.path.join(PROJECT, "mode.txt")
    if not os.path.exists(path):
        return "full"
    with open(path, encoding="utf-8-sig") as file:
        words = [line.strip().lower() for line in file
                 if line.strip() and not line.strip().startswith("#")]
    mode = words[0] if words else "full"
    if mode not in MODES:
        raise SystemExit(f"mode.txt says '{mode}'. It must be one of: {', '.join(MODES)}")
    return mode
