"""The modes. The controllers call start(), and mode.txt says what to run.

A mode for one member:  puts the robot, the cubes and the data where the last member stopped,
                        runs the member's task, and checks the end (PASS or FAIL).
The mode "full":        both robots, 2 trips. A task that is not written yet is skipped:
                        the robot and the cubes jump to the end of that task.
"""
import importlib

import arena
import hardware
import settings
from hardware import log
from shared import messages
from shared.data import Data

ROUTE = ("read_array", "collect_cubes", "exchange_cubes", "deliver_cubes")      # Robot 1, in order

#                   the robot starts at   the robot ends at    cube 1 and cube 2 end at
TASKS = {
    "read_array":     ("start",           "corner 1",          "row", "row"),
    "collect_cubes":  ("corner 1",        "corner 2",          "plate1", "plate2"),
    "exchange_cubes": ("corner 2",        "purple mark 2",     "plate1", "plate2"),
    "deliver_cubes":  ("purple mark 2",   "start",             "zone", "zone"),
    "carry_cubes":    ("side A",          "side A",            "B2", "B1"),
}
CUBES_AT_START = {
    "read_array": ("row", "row"),
    "collect_cubes": ("row", "row"),
    "exchange_cubes": ("plate1", "plate2"),
    "deliver_cubes": ("plate1", "plate2"),
    "carry_cubes": ("A2", "A1"),
}


def start():
    mode, trip = settings.read_mode()
    log(f"mode: {mode}" + (f", trip {trip}" if mode != "full" else ""))
    arena.remember_row()
    if mode == "full":
        messages.connect()
        full()
    elif (mode == "carry_cubes") == (hardware.name == "robot2"):
        one_task(mode, trip)
    else:
        log("this robot has no work in this mode")


def full():
    tasks = ROUTE if hardware.name == "robot1" else ("carry_cubes",)
    data = Data()
    for trip in (1, 2):
        data.trip = trip
        log(f"===== trip {trip} =====")
        for task in tasks:
            log(f"--- {task} ---")
            if not run(task, data):
                skip(task, data)
            if hardware.name == "robot1":
                check(task, data)
    log("finished")


def one_task(task, trip):
    # Member 1 reads the colors in trip 1. All the others already have them.
    data = Data(trip, () if task == "read_array" and trip == 1 else arena.array_colors())
    arena.place_robot(TASKS[task][0])
    hardware.wait(0.1)
    for color, place in cube_places(trip, CUBES_AT_START[task]).items():
        arena.place_cube(color, place)
    hardware.wait(0.5)
    messages.stand_in = OtherRobot(trip)
    if run(task, data):
        check(task, data)
        log("finished")
    else:
        log(f"not written yet. Write run(data) in robot_code/tasks/{task}.py")


def run(task, data):
    """Run the task of one member. False = it is not written yet."""
    try:
        importlib.import_module(f"tasks.{task}").run(data)
    except NotImplementedError:
        return False
    hardware.stop()
    return True


# ---------------------------------------------------------------- where the 4 cubes are

def cube_places(trip, places):
    """{color: place} for all 4 cubes, when cube 1 and cube 2 of this trip are at these places."""
    result = {}
    colors = arena.array_colors()
    for number in range(4):
        color, zone = colors[number], colors[number + 4]
        cube_trip = number // 2 + 1
        if cube_trip == trip:
            result[color] = places[number % 2]
        else:
            result[color] = "zone" if cube_trip < trip else "row"
        if result[color] == "zone":
            result[color] = f"zone {zone}"
    return result


def put_cubes(trip, places):
    """Put cube 1 and cube 2 of this trip somewhere. The other two cubes stay."""
    where = cube_places(trip, places)
    for color in arena.array_colors()[2 * trip - 2:2 * trip]:
        arena.place_cube(color, where[color])


def check(task, data):
    """PASS if everything is where the next member needs it."""
    _, end, *places = TASKS[task]
    problems = [arena.robot_problem(end)]
    problems += [arena.cube_problem(*item) for item in cube_places(data.trip, places).items()]
    if data.colors != arena.array_colors():
        problems.append(f"data.colors is {data.colors}, should be {arena.array_colors()}")
    problems = [problem for problem in problems if problem]
    log(f"FAIL: {task}: {', '.join(problems)}" if problems else f"PASS: {task}")


# ---------------------------------------------------------------- playing the missing parts

class OtherRobot:
    """In the mode of Member 3 or Member 5, this plays the other robot, without ROS 2."""

    def __init__(self, trip):
        self.trip = trip

    def send(self, text):
        places = ("A2", "A1") if text == "cubes ready" else ("B2", "B1")
        for color, place in cube_places(self.trip, places).items():
            problem = arena.cube_problem(color, place)
            if problem:
                log(f"FAIL: message '{text}': {problem}")

    def wait(self, text):
        hardware.wait(1)
        if text == "delivered":
            put_cubes(self.trip, ("B2", "B1"))
            hardware.wait(0.5)


def skip(task, data):
    """The task is not written yet: jump to its end."""
    log(f"[SKIP] {task} is not written yet")
    _, end, *places = TASKS[task]
    if task == "read_array":
        data.colors = arena.array_colors()
    if task == "exchange_cubes":
        put_cubes(data.trip, ("A2", "A1"))
        messages.send_message("cubes ready")
        messages.wait_message("delivered")
    if task == "carry_cubes":
        messages.wait_message("cubes ready")
    else:
        arena.place_robot(end)
        hardware.wait(0.1)
    put_cubes(data.trip, places)
    hardware.wait(0.5)
    if task == "carry_cubes":
        messages.send_message("delivered")
