"""MEMBER 4: from purple mark 2 back to the start (corner 8).   Mode: deliver_cubes

Start:  at purple mark 2, facing corner 5. Cube 1 on plate1, cube 2 on plate2.
End:    at corner 8 after the right turn, facing the cubes wall. Plate empty.

You have: data.zone1 (the zone color for cube 1) and data.zone2 (for cube 2).
"""
import settings
from shared.arm import fold_arm, move_cube
from shared.colors import read_color
from shared.driving import at_corner, drive_distance, follow_line, stop, turn


def run(data):
    # 1. Turn right at corner 5 and at corner 6.
    # 2. Follow the line until read_color("floor") is data.zone1, then stop.
    #    The robot stops when the sensor sees the EDGE of the zone.
    # 3. The arm is in front of the sensor, so put the arm beside the MIDDLE of the zone:
    #    drive_distance(settings.HALF_ZONE - settings.ARM_FORWARD)
    #    (When you came in reverse you saw the other edge: use -settings.HALF_ZONE.)
    # 4. move_cube("plate1", "zone"), then fold the arm.
    # 5. The same for cube 2 and data.zone2. If its zone is behind you, use
    #    follow_line(reverse=True). You can count the zones, like Member 2 counts the cubes.
    # 6. Turn right at corner 7 and at corner 8.
    while not at_corner():
        follow_line()
    stop()
    turn('right')
    
    while not at_corner():
        follow_line()
    stop()
    turn('right')
    
    second_zone_seen = False
    while read_color("floor") != data.zone1:
        cur_color = read_color("floor")
        if cur_color == data.zone2:
            second_zone_seen = True
        follow_line()
    stop()    
    drive_distance(settings.HALF_ZONE - settings.ARM_FORWARD)
    move_cube('plate1', 'zone')
    fold_arm()

    while read_color('floor') != data.zone2:
        follow_line(reverse=second_zone_seen)
    stop()
    drive_distance((-settings.HALF_ZONE if second_zone_seen else settings.HALF_ZONE) - settings.ARM_FORWARD)
    move_cube('plate2', 'zone')
    fold_arm()
    while not at_corner():
        follow_line()
    stop()
    turn('right')
    while not at_corner():
        follow_line()
    stop()
    turn('right')
        
    # raise NotImplementedError       # delete this line when your code is ready
