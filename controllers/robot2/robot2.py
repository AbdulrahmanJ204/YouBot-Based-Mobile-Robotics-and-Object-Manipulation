"""ROBOT 2. In mode "full" it moves the cubes across the platform. In the other modes it runs one test."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "robot_code"))

import hardware
import settings
from hardware import log


def full():
    """The whole job of Robot 2 (sheet 4 of the flow chart)."""
    import arm
    import driving
    from todo import load_messages
    messages = load_messages()

    arm.fold()
    driving.slide_to_mark("A")               # at a mark, the arm is between the two spots
    for trip in (1, 2):
        log(f"waiting for: cubes ready {trip}")
        messages.wait_cubes_ready(trip)
        log(f"received: cubes ready {trip}")
        move_cubes(arm, (("A1", "PLATE_2"), ("A2", "PLATE_1")))
        driving.slide_to_mark("B")
        move_cubes(arm, (("PLATE_1", "B2"), ("PLATE_2", "B1")))
        messages.send_delivered(trip)
        log(f"sent: delivered {trip}")
        driving.slide_to_mark("A")
    log("finished")


def move_cubes(arm, moves):
    for start, end in moves:
        pick(arm, start)
        arm.put(end)
    arm.fold()


def pick(arm, place):
    for attempt in (1, 2, 3):
        if arm.pick(place):
            return
        log(f"could not pick from {place} (try {attempt} of 3)")
    raise SystemExit(f"STOP: Robot 2 could not pick the cube from {place}")


def main():
    mode = settings.read_mode()
    log(f"mode: {mode}")
    if mode == "full":
        full()
    elif mode == "driving":
        from modes import test_driving
        test_driving.robot2()
    elif mode == "arm":
        from modes import test_arm
        test_arm.robot2()
    elif mode == "messages":
        from modes import test_messages
        test_messages.robot2()


if __name__ == "__main__":
    try:
        main()
    finally:                                   # also after an error
        hardware.stop()
        hardware.robot.step(hardware.STEP)
