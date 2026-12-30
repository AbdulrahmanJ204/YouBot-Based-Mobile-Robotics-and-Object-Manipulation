"""Webots hides PATH from controllers, but ROS 2 needs it. open_webots.bat saves it in ROS2_PATH."""
import os

if "ROS2_PATH" not in os.environ:
    raise ImportError("Webots was not opened with open_webots.bat")
os.environ["PATH"] += ";" + os.environ["ROS2_PATH"]
