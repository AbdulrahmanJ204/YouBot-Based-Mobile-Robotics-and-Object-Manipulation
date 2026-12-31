# How to work on your task

## The team

| Member | Your file in `tasks/` | Your mode | Robot starts at | Robot ends at |
|---|---|---|---|---|
| 1 | `read_array.py` | `read_array` | start (corner 8) | corner 1, turned right |
| 2 | `collect_cubes.py` | `collect_cubes` | corner 1 | corner 2, turned right |
| 3 | `exchange_cubes.py` | `exchange_cubes` | corner 2 | purple mark 2 |
| 4 | `deliver_cubes.py` | `deliver_cubes` | purple mark 2 | start (corner 8) |
| 5 | `carry_cubes.py` | `carry_cubes` | Robot 2, side A | Robot 2, side A |

## Start
1. In the main project folder make a file `mode.txt` and write your mode in it, for example `collect_cubes`.
2. Open `worlds/sorting_arena.wbt` in Webots and press Run.
3. The robot jumps to your start, with the cubes and the colors that you need.
4. Write `run(data)` in your file. The steps are written there. **Delete the line `raise NotImplementedError`.**
5. Save, press Ctrl+Shift+R in Webots, and Run. At the end you see `PASS` or `FAIL` and what is wrong.

For the second trip write `trip2` after the mode: `collect_cubes trip2`. Test both trips.

## The shared functions

| Function | What it does |
|---|---|
| `follow_line()`, `follow_line(reverse=True)` | ONE small step on the line. Call it in a loop |
| `at_corner()` | True when the line ends |
| `stop()` | Stop. Always call it after a `follow_line` or `slide` loop |
| `turn("left")`, `turn("right")` | Turn 90 degrees. At a corner it first goes to the middle of the corner |
| `drive_distance(metres)` | Drive straight. Negative = backward |
| `slide("left")`, `slide("right")` | Robot 2: ONE small step sideways. Call it in a loop |
| `read_color("floor")`, `("side")`, `("line")` | `"red"`, `"yellow"`, `"green"`, `"blue"`, `"purple"`, `"black"` or `None` |
| `move_cube("floor", "plate1")` | Take a cube and put it somewhere. True if it worked |
| `fold_arm()` | Fold the arm. Do it before you drive |
| `send_message("cubes ready")` | Send a text to the other robot |
| `wait_message("delivered")` | Wait for a text from the other robot |

Example, drive to the next corner and turn:
```python
while not at_corner():
    follow_line()
stop()
turn("right")
```

## The data

| Name | Example in trip 1 |
|---|---|
| `data.trip` | `1` |
| `data.colors` | the 8 colors of the array. Member 1 fills it |
| `data.cube1`, `data.cube2` | `"yellow"`, `"green"` |
| `data.zone1`, `data.zone2` | `"blue"`, `"green"` |

Cube 1 is always on `plate1`, `A2` and `B2`. Cube 2 is always on `plate2`, `A1` and `B1`.

## Rules
- Change only your own file in `tasks/`.
- Do not use `arena.py` in your task. It is only for the modes.
- `mode.txt` is only on your computer. Git ignores it.

## The mode `full`: both robots, two trips, with ROS 2
1. ROS 2 Jazzy must be in `C:\dev\ros2-windows`.
2. Copy `robot_code/runtime.ini.example` to `controllers/robot1/runtime.ini` and `controllers/robot2/runtime.ini`.
3. Write `full` in `mode.txt` and open the project with `open_webots.bat`.

A task that is not written yet is skipped: the robot and the cubes jump to its end. So `full` always runs.
