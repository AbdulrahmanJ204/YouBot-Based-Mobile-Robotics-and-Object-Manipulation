"""MEMBER 5: Robot 2 on the platform, from side A to side B and back.   Mode: carry_cubes

Start:  at the purple mark of side A, facing the cubes wall. Plate empty.
End:    at the same place. Cube 1 is on B2 and cube 2 is on B1.
"""
from shared.arm import fold_arm, move_cube
from shared.colors import read_color
from shared.driving import slide, stop
from shared.messages import send_message, wait_message


def run(data):
    # 1. Fold the arm, then wait_message("cubes ready")
    # 2. Take cube 2 from A1 to plate2, then cube 1 from A2 to plate1. Fold the arm.
    # 3. slide("right") to side B, and stop when read_color("line") is "purple".
    #    You START on a purple mark, so first slide until you do NOT see purple.
    # 4. Put cube 1 on B2, then cube 2 on B1. Fold the arm.
    # 5. send_message("delivered")
    # 6. slide("left") back to side A in the same way.
    raise NotImplementedError       # delete this line when your code is ready
