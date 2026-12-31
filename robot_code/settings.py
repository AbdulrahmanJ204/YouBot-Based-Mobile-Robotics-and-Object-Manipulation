"""All the numbers and names of the project. Distances in metres, angles in radians."""
import os

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODES = ("full", "read_array", "collect_cubes", "exchange_cubes", "deliver_cubes", "carry_cubes")

COLORS = ("red", "yellow", "green", "blue")

# --- the robot ---
WHEEL_RADIUS = 0.05
WHEEL_FORWARD, WHEEL_SIDE = 0.228, 0.158   # from the middle of the robot to a wheel
TURN_SLIP = 1.085                          # the wheels slip, so they must turn 8.5% more (measured)
ARM_FORWARD = 0.156                        # the arm is this far in front of the middle
COLOR_SENSOR_FORWARD = 0.0                 # the two color sensors are at the middle

# --- lining up the arm ---
HALF_CUBE, HALF_ZONE, HALF_MARK = 0.02, 0.125, 0.035

# --- where the arm must go: (forward, left, height) ---
# forward and left start at the arm's base. height starts at the ground the robot stands on,
# and is the middle of the cube. Right is a negative left.
PLACES = {
    "robot1": {
        "floor": (0.0, 0.30, 0.02),
        "plate1": (-0.256, 0.055, 0.174),
        "plate2": (-0.256, -0.055, 0.174),
        "A1": (-0.06, 0.26, 0.12),
        "A2": (0.06, 0.26, 0.12),
        "B1": (0.06, 0.26, 0.12),
        "B2": (-0.06, 0.26, 0.12),
        "zone": (0.0, 0.27, 0.02),
    },
    "robot2": {
        "plate1": (-0.256, 0.055, 0.174),
        "plate2": (-0.256, -0.055, 0.174),
        "A1": (0.06, 0.28, 0.02),
        "A2": (-0.06, 0.28, 0.02),
        "B1": (0.06, -0.28, 0.02),
        "B2": (-0.06, -0.28, 0.02),
    },
}


def read_mode():
    """Read mode.txt, for example "collect_cubes" or "collect_cubes trip2".
    Lines that start with # are not used. Returns (mode, trip)."""
    path = os.path.join(PROJECT, "mode.txt")
    words = []
    if os.path.exists(path):
        with open(path, encoding="utf-8-sig") as file:
            for line in file:
                if not line.strip().startswith("#"):
                    words += line.lower().split()
    mode = words[0] if words else "full"
    trip = words[1] if len(words) > 1 else "trip1"
    if mode not in MODES or trip not in ("trip1", "trip2"):
        raise SystemExit(f"mode.txt says '{' '.join(words)}'. Write one of: {', '.join(MODES)}. "
                         "You can add trip2 after it.")
    return mode, int(trip[-1])
