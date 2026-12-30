# How to work on your part

## Start
1. Open `worlds/sorting_arena.wbt` in Webots. For ROS 2, open it with `open_webots.bat`.
2. In the project folder, make a file `mode.txt` and write one word in it. Reload the world (Ctrl+Shift+R).

| Member | Your file | Your mode | Your test |
|---|---|---|---|
| 2 | `driving.py` | `driving` | `modes/test_driving.py` |
| 3 | `arm.py` | `arm` | `modes/test_arm.py` |
| 4 | `colors.py` | `colors` | `modes/test_colors.py` |
| 5 | `messages.py` | `messages` | `modes/test_messages.py` |
| all | | `full` | the whole project |

## Write a function
Every function in your file has `@todo` above it. It means "not written yet, use the fake one".
Write your code under the description, then **delete the `@todo` line**. Now your code is used.
If it does not work yet, put `@todo` back, and the project runs again.

Example with one function:
```python
def move(distance):
    """Drive straight for this many metres, then stop. Negative = backward."""
    start = hardware.distance()
    ...your code...
```

## Rules
- Change only your own file. The one exception: Member 2 also writes `drive()` in `hardware.py`.
- Do not change the name of a function or its inputs: the brains use them.
- Every loop must call `hardware.step()`, or Webots stops.
- `hardware.py` has the motors and sensors. `settings.py` has the numbers.
- Do not use `world.py` in your file. It is only for tests and fakes.
- Some functions work together, so delete their `@todo` at the same time:
  `pick` and `put`; `save_tiles`, `forget_tiles` and `make_plan`; all four in `messages.py`.

## ROS 2 (Member 5, and `full` with real messages)
1. ROS 2 Jazzy must be in `C:\dev\ros2-windows`.
2. Copy `robot_code/runtime.ini.example` to `controllers/robot1/runtime.ini` and to
   `controllers/robot2/runtime.ini`.
3. Open Webots with `open_webots.bat`.

Without ROS 2, do not make `runtime.ini`. Everything still runs, with fake messages.
