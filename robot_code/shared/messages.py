"""SHARED: ROS 2 messages between the two robots. The topic is /robot_messages (std_msgs/String).

    send_message("cubes ready")      Robot 1 to Robot 2
    wait_message("delivered")        Robot 1 waits for Robot 2
"""
import os

import hardware

stand_in = None           # in the modes for one member, modes.py plays the other robot here
_node = _publisher = None
_received = []            # messages that nobody has waited for yet


def connect():
    """Start ROS 2. modes.py calls this in the mode "full"."""
    global _node, _publisher
    if "ROS2_PATH" not in os.environ:
        raise SystemExit('The mode "full" needs ROS 2. Open the project with open_webots.bat')
    os.environ["PATH"] += ";" + os.environ["ROS2_PATH"]     # Webots hides it, but ROS 2 needs it
    os.environ.setdefault("ROS_AUTOMATIC_DISCOVERY_RANGE", "LOCALHOST")     # only this computer
    try:
        import rclpy
    except ImportError:
        raise SystemExit("ROS 2 was not found. Copy robot_code/runtime.ini.example to "
                         f"controllers/{hardware.name}/runtime.ini")
    from rclpy.qos import DurabilityPolicy, QoSProfile
    from std_msgs.msg import String

    rclpy.init()
    _node = rclpy.create_node(hardware.name)
    # TRANSIENT_LOCAL: a robot that connects late still gets the old messages.
    quality = QoSProfile(depth=10, durability=DurabilityPolicy.TRANSIENT_LOCAL)
    _publisher = _node.create_publisher(String, "/robot_messages", quality)
    _node.create_subscription(String, "/robot_messages",
                              lambda message: _received.append(message.data), quality)


def send_message(text):
    """Send a text to the other robot."""
    hardware.log(f"message sent: {text}")
    if stand_in:
        stand_in.send(text)
        return
    from std_msgs.msg import String
    _publisher.publish(String(data=text))


def wait_message(text):
    """Wait until this text arrives from the other robot. Each message is used only once."""
    hardware.log(f"waiting for: {text}")
    if stand_in:
        stand_in.wait(text)
    else:
        import rclpy
        while text not in _received:
            rclpy.spin_once(_node, timeout_sec=0)
            hardware.step()
        _received.remove(text)
    hardware.log(f"message received: {text}")
