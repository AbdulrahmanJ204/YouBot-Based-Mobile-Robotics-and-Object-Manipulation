"""MEMBER 3 writes this file: the arm and the gripper.

Use from hardware:  set_joint(number, angle)  joint(number)  set_gripper(opening)  gripper()  wait()
Where to go:        settings.PLACES[hardware.name][place]  gives (forward, left, height)
Test with:          the word  arm  in mode.txt
When a function is written, delete the line @todo above it.
You can add your own functions, for example move_arm(forward, left, height).
"""
import hardware
import settings
from todo import todo


@todo
def fold():
    """Fold the arm so the robot can drive. It must not touch the cubes on the plate."""


@todo
def pick(place):
    """Take the cube from a place and lift it. Return True if the cube is in the gripper.
    Places: "FLOOR", "PLATE_1", "PLATE_2", "A1", "A2", "B1", "B2"."""


@todo
def put(place):
    """Put the cube in a place, open the gripper and lift the arm.
    Places: "PLATE_1", "PLATE_2", "A1", "A2", "B1", "B2", "ZONE"."""
