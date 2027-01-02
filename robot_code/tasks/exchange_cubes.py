"""MEMBER 3: from corner 2 to purple mark 2.   Mode: exchange_cubes

Start:  at corner 2 after the turn, facing corner 3. Cube 1 on plate1, cube 2 on plate2.
End:    at purple mark 2 (side B), facing corner 5. Cube 1 on plate1, cube 2 on plate2 again.
"""
import settings
from shared.arm import fold_arm, move_cube
from shared.colors import read_color
from shared.driving import at_corner, drive_distance, follow_line, stop, turn
from shared.messages import send_message, wait_message


def run(data):
    # 1. Follow the line until read_color("line") is "purple", then stop.
    #    You see the EDGE of the mark. Go to its middle: drive_distance(settings.HALF_MARK)
    # 2. Put cube 2 on A1, then cube 1 on A2. Fold the arm.
    # 3. send_message("cubes ready")
    # 4. Turn left at corner 3 and at corner 4.
    # 5. Stop at the middle of purple mark 2, then wait_message("delivered")
    # 6. Take cube 2 from B1, then cube 1 from B2, back to the same plates. Fold the arm.
    while read_color('line') != 'purple':
        follow_line()
    stop()
    drive_distance(settings.HALF_MARK)
    move_cube('plate2' , 'A1')    
    move_cube('plate1' , 'A2')   
    send_message("cubes ready")
    fold_arm()
    while not at_corner():
        follow_line()
    stop()
    turn('left')
    while not at_corner():
        follow_line()
    stop()
    turn('left')
    while read_color('line') != 'purple':
            follow_line()
    stop()
    drive_distance(settings.HALF_MARK)
    wait_message('delivered')
    move_cube('B1','plate2')
    move_cube('B2','plate1')
    fold_arm()
             
    # raise NotImplementedError       # delete this line when your code is ready
