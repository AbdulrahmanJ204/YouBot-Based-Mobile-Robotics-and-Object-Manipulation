"""The @todo mark: "this function is not written yet, use the fake one".

When you write a function, delete the line @todo above it. Then your code is used.
"""
import functools
import importlib

_printed = set()


def todo(function):
    module = function.__module__

    @functools.wraps(function)
    def use_fake(*args, **kwargs):
        import fakes
        label = f"{module}.{function.__name__}"
        if label not in _printed:
            _printed.add(label)
            import hardware
            hardware.log(f"[FAKE] {label} is not written yet")
        return getattr(fakes, f"{module}_{function.__name__}")(*args, **kwargs)

    use_fake.is_todo = True
    return use_fake


def load_messages():
    """The messages file. Both robots must talk in the same way, so if one function is missing,
    or ROS is not on this computer, all four are fake."""
    import hardware
    names = ("send_cubes_ready", "wait_cubes_ready", "send_delivered", "wait_delivered")
    try:
        module = importlib.import_module("messages")
    except ImportError as error:
        hardware.log(f"[FAKE] messages: ROS 2 is not available here ({error})")
        hardware.log("       To use ROS 2: open_webots.bat and runtime.ini, see robot_code/README.md")
        return _FakeMessages(names)
    missing = [n for n in names if hasattr(getattr(module, n), "is_todo")]
    if missing:
        hardware.log(f"[FAKE] messages: not written yet: {', '.join(missing)}")
        return _FakeMessages(names)
    return module


class _FakeMessages:
    def __init__(self, names):
        import fakes
        for name in names:
            setattr(self, name, getattr(fakes, "messages_" + name))
