"""ROBOT 1. It only starts robot_code/modes.py, which reads mode.txt."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "robot_code"))

import hardware
import modes

try:
    modes.start()
finally:                                   # also after an error
    hardware.stop()
    hardware.robot.step(hardware.STEP)
