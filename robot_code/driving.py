"""MEMBER 2 writes this file: the line, the corners, stopping and sliding.

Use from hardware:  drive(forward, left, turn)  stop()  step()  line_rgb()  distance()  DT
First:              write drive() in hardware.py. Everything here needs it.
Test with:          the word  driving  in mode.txt
When a function is written, delete the line @todo above it.
"""
import hardware
from todo import todo


@todo
def follow_to_corner():
    """Follow the line until the middle of the robot is over the next corner, then stop.
    Drive over purple marks without stopping."""


@todo
def follow_to_mark():
    """Follow the line until the line sensors see purple, then stop."""


@todo
def follow_until(condition, max_distance, reverse=False):
    """Follow the line until condition() is True, then stop and return True.
    If max_distance metres pass first, stop and return False.
    reverse=True: drive backward. Call condition() once in every step."""


@todo
def turn(side):
    """At a corner: turn 90 degrees to the "left" or "right" on the spot, then stop."""


@todo
def move(distance):
    """Drive straight for this many metres, then stop. Negative = backward."""


@todo
def slide_to_mark(side):
    """Robot 2 only: slide along the short line until the sensors see the purple mark of
    side "A" (left) or "B" (right), then stop."""
