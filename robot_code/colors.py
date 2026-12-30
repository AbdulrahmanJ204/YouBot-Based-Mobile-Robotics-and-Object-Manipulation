"""MEMBER 4 writes this file: reading colors and making the plan.

Use from hardware:  floor_rgb()  cube_rgb()   both give (red, green, blue), 0 to 255
Test with:          the word  colors  in mode.txt
When a function is written, delete the line @todo above it.
"""
import hardware
import settings
from todo import todo


@todo
def floor_color():
    """The color under the floor sensor: "red", "yellow", "green", "blue", or None."""


@todo
def cube_color():
    """The color of the cube beside the robot: "red", "yellow", "green", "blue", or None."""


@todo
def save_tiles():
    """Called in every step while the robot drives over the 8 tiles.
    Save each new tile once (there is a white gap between two tiles).
    Return True when 8 tiles are saved, else False."""


@todo
def forget_tiles():
    """Delete the saved tiles, to read them again."""


@todo
def make_plan():
    """Use the 8 saved tiles. Return 4 pairs (cube, zone) in order, for example
    [("yellow", "blue"), ("green", "green"), ("red", "yellow"), ("blue", "red")].
    Return None if one half does not have all 4 colors once."""
