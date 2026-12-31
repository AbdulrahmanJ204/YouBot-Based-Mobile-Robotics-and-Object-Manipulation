"""SHARED: which color a sensor sees."""
import hardware

# Is there much (red, green, blue)?   For example yellow = much red and much green, no blue.
_NAMES = {
    (True, False, False): "red",
    (True, True, False): "yellow",
    (False, True, False): "green",
    (False, False, True): "blue",
    (True, False, True): "purple",
    (False, False, False): "black",
}


def read_color(sensor):
    """The color that a sensor sees now, or None (white, or nothing there).

    "floor"  Robot 1: looks down on the left side     (the array and the zones)
    "side"   Robot 1: looks to the left               (the cubes)
    "line"   both robots: looks down in the middle    ("black" or "purple")"""
    if sensor == "floor":
        rgb = hardware.floor_rgb()
    elif sensor == "side":
        rgb = hardware.cube_rgb()
    elif sensor == "line":
        rgb = hardware.line_rgb()[1]
    else:
        raise ValueError(f'read_color("{sensor}"): use "floor", "side" or "line"')
    return _NAMES.get(tuple(value > 110 for value in rgb))
