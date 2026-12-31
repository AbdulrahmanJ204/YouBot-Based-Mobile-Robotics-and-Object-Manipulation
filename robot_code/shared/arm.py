"""SHARED: the arm. move_cube(start, end) and fold_arm()."""
import math

import hardware
import settings

# The arm seen from the side: two links and the hand, in metres.
SHOULDER_FORWARD, SHOULDER_HEIGHT = 0.033, 0.252
LINK_1, LINK_2, HAND = 0.155, 0.135, 0.197
JOINT_LIMITS = ((-1.134, 1.570), (-2.635, 2.548), (-1.780, 1.780))      # joints 2, 3 and 4

SPEED = 1.5               # radians per second
DOWN_SPEED = 0.10         # metres per second, when the hand goes straight down or up
ARRIVED = 0.02            # radians: closer than this, a joint is at its goal
ABOVE = 0.09              # go this high above a cube before and after moving it
TRAVEL = (0.17, 0.28)     # (reach, height) while the arm turns: higher than the cubes on the plate
OPEN = 0.025              # how far each finger moves out from the middle
CLOSED = 0.016            # a little less than half a cube. Not 0: then the two fingers push equally,
                          # nothing keeps them in the middle, and the cube slides out of the hand
HOLDING = (0.018, 0.022)  # with a cube in the hand, the fingers stop between these
TRY = (0.0, 0.007, -0.007)      # if the hand misses the cube, try again a little beside it


def _joint_angles(reach, height):
    """The angles of joints 2, 3 and 4 that put the hand at this place (inverse kinematics).
    The hand points straight down if possible, else it leans a little outward."""
    for lean in range(0, 240):                              # quarters of a degree
        hand = math.radians(180 - lean / 4)                 # 180 = straight down
        x = reach - SHOULDER_FORWARD - HAND * math.sin(hand)            # the wrist
        z = height - SHOULDER_HEIGHT - HAND * math.cos(hand)
        far = math.hypot(x, z)
        if not LINK_1 - LINK_2 <= far <= LINK_1 + LINK_2:
            continue
        # The two links and the line shoulder-wrist are a triangle: the law of cosines.
        elbow = math.acos((far ** 2 - LINK_1 ** 2 - LINK_2 ** 2) / (2 * LINK_1 * LINK_2))
        shoulder = math.atan2(x, z) - math.atan2(LINK_2 * math.sin(elbow),
                                                 LINK_1 + LINK_2 * math.cos(elbow))
        wrist = hand - shoulder - elbow
        angles = (-shoulder, -elbow, -wrist)                # these motors turn the other way
        if all(low <= angle <= high for angle, (low, high) in zip(angles, JOINT_LIMITS)):
            return angles
    raise SystemExit(f"The arm cannot reach {reach:.2f} m far at {height:.2f} m high")


def _set_joints(angles, seconds=5.0):
    """Move all 5 joints and wait until they are there, but not longer than these seconds.
    Returns False if a joint could not get there: something is in the way."""
    for number, angle in enumerate(angles, start=1):
        hardware.set_joint(number, angle, SPEED)
    end = hardware.robot.getTime() + seconds
    while hardware.robot.getTime() < end:
        hardware.step()
        if _farthest(angles) < ARRIVED:
            return True
    return False


def _farthest(angles):
    """How far the joints are from these angles: the worst of the 5."""
    return max(abs(hardware.joint(number) - angle) for number, angle in enumerate(angles, start=1))


def _go(side, reach, height):
    """Turn the arm to a side (radians, left is positive) and put the hand at a place."""
    hand_turn = math.remainder(side, math.pi / 2)           # keep the fingers straight to the cube
    _set_joints((side, *_joint_angles(reach, height), hand_turn))


def _go_straight(side, reach, start, end):
    """Move the hand straight down or up. Returns False if something is in the way."""
    hand_turn = math.remainder(side, math.pi / 2)
    steps = math.ceil(abs(end - start) / (DOWN_SPEED * hardware.DT))
    for step in range(1, steps + 1):
        angles = (side, *_joint_angles(reach, start + (end - start) * step / steps), hand_turn)
        for number, angle in enumerate(angles, start=1):
            hardware.set_joint(number, angle, SPEED)
        hardware.step()
    return _set_joints(angles, seconds=0.6)


def _find(place, beside=0.0):
    """Where a place is: (side, reach, height). beside = metres to move along the fingers."""
    places = settings.PLACES[hardware.name]
    if place not in places:
        raise ValueError(f'{hardware.name} has no place "{place}". Use: {", ".join(places)}')
    forward, left, height = places[place]
    if abs(left) > abs(forward):                            # the place is beside the robot
        forward += beside
    else:                                                   # the place is behind, on the plate
        left += beside
    return math.atan2(left, forward), math.hypot(forward, left), height


def _go_down_to(place, beside=0.0):
    """Returns False if something blocks the hand."""
    side, reach, height = _find(place, beside)
    _go(side, *TRAVEL)
    _go(side, reach, height + ABOVE)
    return _go_straight(side, reach, height + ABOVE, height)


def _go_up_from(place, beside=0.0):
    side, reach, height = _find(place, beside)
    _go_straight(side, reach, height, height + ABOVE)
    _go(side, *TRAVEL)


def _set_hand(opening):
    hardware.set_gripper(opening)
    hardware.wait(0.5)


def _pick(place):
    """Take the cube and lift it. Returns True if the cube is in the hand."""
    for beside in TRY:
        _set_hand(OPEN)
        if _go_down_to(place, beside):                      # else the fingers are on top of the cube
            _set_hand(CLOSED)
        _go_up_from(place, beside)
        if HOLDING[0] < hardware.gripper() < HOLDING[1]:
            return True
        hardware.log(f"the cube at {place} is not in the hand, trying again")
    _set_hand(OPEN)
    return False


def _put(place):
    _go_down_to(place)
    _set_hand(OPEN)
    _go_up_from(place)


def move_cube(start, end):
    """Take the cube from one place and put it in another place, for example
    move_cube("floor", "plate1"). Returns True, or False if it could not take the cube.

    Robot 1: "floor", "plate1", "plate2", "A1", "A2", "B1", "B2", "zone"
    Robot 2: "plate1", "plate2", "A1", "A2", "B1", "B2" """
    _find(end)                                              # a wrong name stops here, not later
    if not _pick(start):
        return False
    _put(end)
    return True


def fold_arm():
    """Fold the arm above the robot, so it can drive."""
    side = hardware.joint(1)
    folded = (1.55, -2.60, 1.75)
    if abs(side) > 0.05:
        _set_joints((0.0, *_joint_angles(*TRAVEL), 0.0))
    _set_joints((0.0, *folded, 0.0))
