"""Mode "messages": tests only messages.py. The robots only make small fake movements."""
import hardware
import world
from hardware import log
from todo import load_messages


def small_movement():
    """Turn a little to the left and back, to show that the robot is "working"."""
    for turn in (0.4, -0.4):
        hardware.drive(turn=turn)
        hardware.wait(1)
    hardware.stop()


def robot1():
    messages = load_messages()
    for trip in (1, 2):
        world.teleport(*world.position("STOP_A")[:2], world.SOUTH)
        small_movement()
        messages.send_cubes_ready(trip)
        log(f"sent: cubes ready {trip}")
        small_movement()
        log(f"waiting for: delivered {trip}")
        messages.wait_delivered(trip)
        log(f"PASS: received delivered {trip}")
        world.teleport(*world.position("STOP_B")[:2], world.NORTH)
        hardware.wait(2)
    log("messages test finished")


def robot2():
    messages = load_messages()
    for trip in (1, 2):
        log(f"waiting for: cubes ready {trip}")
        messages.wait_cubes_ready(trip)
        log(f"PASS: received cubes ready {trip}")
        for _ in range(3):
            small_movement()
        messages.send_delivered(trip)
        log(f"sent: delivered {trip}")
