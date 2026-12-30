"""MEMBER 5 writes this file: the ROS 2 messages between the two robots.

Topics:     /cubes_ready  Robot 1 to Robot 2     /delivered  Robot 2 to Robot 1
            The message is the trip number, 1 or 2 (std_msgs Int32).
Important:  while you wait, call hardware.step() in the loop, or the simulation stops.
Test with:  the word  messages  in mode.txt
When a function is written, delete the line @todo above it. ROS is used only when all 4 are written.
"""
import ros_path      # must stay above "import rclpy"
import rclpy
from std_msgs.msg import Int32

import hardware
from todo import todo


@todo
def send_cubes_ready(trip):
    """Robot 1: tell Robot 2 that the cubes of this trip are on A1 and A2."""


@todo
def wait_cubes_ready(trip):
    """Robot 2: wait until the message for this trip arrives."""


@todo
def send_delivered(trip):
    """Robot 2: tell Robot 1 that the cubes of this trip are on B1 and B2."""


@todo
def wait_delivered(trip):
    """Robot 1: wait until the message for this trip arrives."""
