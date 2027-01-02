"""MEMBER 2: from corner 1 to corner 2.   Mode: collect_cubes

Start:  at corner 1 after the turn, facing corner 2, the cubes are on the left. Plate empty.
End:    at corner 2 after the right turn, facing corner 3. Cube 1 on plate1, cube 2 on plate2.

You have: data.cube1 and data.cube2, the two colors to take, in this order.
"""
import settings
from shared.arm import fold_arm, move_cube
from shared.colors import read_color
from shared.driving import at_corner, drive_distance, follow_line, stop, turn


def run(data):
    # 1. Follow the line until read_color("side") is data.cube1, then stop.
    #    The robot stops when the sensor sees the EDGE of the cube.
    # 2. The arm is in front of the sensor, so put the arm beside the MIDDLE of the cube:
    #    drive_distance(settings.HALF_CUBE - settings.ARM_FORWARD)
    #    (When you came in reverse you saw the other edge: use -settings.HALF_CUBE.)
    # 3. move_cube("floor", "plate1"), then fold the arm.
    # 4. The same for data.cube2, to "plate2".
    #    If you passed it, go back with follow_line(reverse=True). Count the cubes you see:
    #    after the last one there are no more cubes in this direction.
    # 5. At corner 2 turn right.
    second_cube_seen = False
    while read_color("side") != data.cube1:
        cur_color = read_color("side")
        if cur_color == data.cube2:
            second_cube_seen = True
        follow_line()
    stop()    
    drive_distance(settings.HALF_CUBE - settings.ARM_FORWARD)
    move_cube('floor', 'plate1')
    fold_arm()

    while read_color('side') != data.cube2:
        follow_line(reverse=second_cube_seen)
    stop()
    drive_distance((-settings.HALF_CUBE if second_cube_seen else settings.HALF_CUBE) - settings.ARM_FORWARD)
    move_cube('floor', 'plate2')
    fold_arm()
    while not at_corner():
        follow_line()
    stop()
    turn('right')    
        
    # raise NotImplementedError       # delete this line when your code is ready
