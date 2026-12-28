from controller import Robot


class RobotController(Robot):

    def __init__(self):
        super().__init__()

        self.timestep = int(self.getBasicTimeStep())

        # Wheels
        self.front_right_wheel = self.getDevice("wheel1")
        self.front_left_wheel = self.getDevice("wheel2")
        self.back_right_wheel = self.getDevice("wheel3")
        self.back_left_wheel = self.getDevice("wheel4")

        self.wheels = [
            self.front_right_wheel,
            self.front_left_wheel,
            self.back_right_wheel,
            self.back_left_wheel,
        ]

        for wheel in self.wheels:
            wheel.setPosition(float("inf"))
            wheel.setVelocity(0)

        # Arm joints
        self.arm = [
            self.getDevice("arm1"),
            self.getDevice("arm2"),
            self.getDevice("arm3"),
            self.getDevice("arm4"),
            self.getDevice("arm5"),
        ]

        for joint in self.arm:
            joint.setVelocity(1.0)
            joint.setPosition(0.0)

        # Gripper
        self.finger_left = self.getDevice("finger::left")
        self.finger_right = self.getDevice("finger::right")

        self.finger_left.setVelocity(0.03)
        self.finger_right.setVelocity(0.03)

        self.open_gripper()

    # -------------------------
    # Base movement
    # Wheel order: FR, FL, BR, BL
    # -------------------------

    def set_motors_velocity(self, wheel1_v, wheel2_v, wheel3_v, wheel4_v):
        self.front_right_wheel.setVelocity(wheel1_v)
        self.front_left_wheel.setVelocity(wheel2_v)
        self.back_right_wheel.setVelocity(wheel3_v)
        self.back_left_wheel.setVelocity(wheel4_v)

    def move_forward(self, velocity):
        self.set_motors_velocity(velocity, velocity, velocity, velocity)

    def move_backward(self, velocity):
        self.set_motors_velocity(-velocity, -velocity, -velocity, -velocity)

    def move_left(self, velocity):
        self.set_motors_velocity(velocity, -velocity, -velocity, velocity)

    def move_right(self, velocity):
        self.set_motors_velocity(-velocity, velocity, velocity, -velocity)

    def turn_cw(self, velocity):
        self.set_motors_velocity(-velocity, velocity, -velocity, velocity)

    def turn_ccw(self, velocity):
        self.set_motors_velocity(velocity, -velocity, velocity, -velocity)

    def stop(self):
        self.set_motors_velocity(0, 0, 0, 0)

    # -------------------------
    # Arm movement
    # -------------------------

    def move_arm(self, p1, p2, p3, p4, p5):
        positions = [p1, p2, p3, p4, p5]

        for joint, position in zip(self.arm, positions):
            joint.setPosition(position)

    def reset_arm(self):
        self.move_arm(0, 0, 0, 0, 0)

    # -------------------------
    # Gripper
    # -------------------------

    def open_gripper(self):
        self.finger_left.setPosition(0.025)
        self.finger_right.setPosition(0.025)

    def close_gripper(self):
        self.finger_left.setPosition(0.0)
        self.finger_right.setPosition(0.0)

    # -------------------------
    # Timing
    # -------------------------

    def wait(self, seconds):
        steps = int(seconds * 1000 / self.timestep)

        for _ in range(steps):
            if self.step(self.timestep) == -1:
                return False

        return True

    # -------------------------
    # Tests
    # -------------------------

    def test_base(self):
        print("Forward")
        self.move_forward(3.0)
        if not self.wait(2):
            return
        self.stop()
        if not self.wait(1):
            return

        print("Backward")
        self.move_backward(3.0)
        if not self.wait(2):
            return
        self.stop()
        if not self.wait(1):
            return

        print("Strafe left")
        self.move_left(3.0)
        if not self.wait(2):
            return
        self.stop()
        if not self.wait(1):
            return

        print("Strafe right")
        self.move_right(3.0)
        if not self.wait(2):
            return
        self.stop()
        if not self.wait(1):
            return

        print("Rotate clockwise")
        self.turn_cw(3.0)
        if not self.wait(2):
            return
        self.stop()
        if not self.wait(1):
            return

        print("Rotate counterclockwise")
        self.turn_ccw(3.0)
        if not self.wait(2):
            return
        self.stop()

    def test_arm(self):
        print("Arm position 1")
        self.move_arm(0, 0.5, 0, 0, 0)
        if not self.wait(2):
            return

        print("Arm position 2")
        self.move_arm(0, 0.5, 0.5, 0, 0)
        if not self.wait(2):
            return

        print("Arm position 3")
        self.move_arm(0, 0.5, 0.5, 0.5, 0)
        if not self.wait(2):
            return

        print("Arm position 4")
        self.move_arm(0, 0.5, 0.5, 0.5, 1.0)
        if not self.wait(2):
            return

        print("Reset arm")
        self.reset_arm()
        self.wait(2)

    def test_gripper(self):
        print("Opening gripper")
        self.open_gripper()
        if not self.wait(2):
            return

        print("Closing gripper")
        self.close_gripper()
        if not self.wait(2):
            return

        print("Opening gripper")
        self.open_gripper()
        self.wait(2)

    # -------------------------
    # Main
    # -------------------------

    def run(self):
        # Uncomment the tests you want to execute.

        # self.test_base()
        # self.test_arm()
        # self.test_gripper()

        self.stop()

        while self.step(self.timestep) != -1:
            pass


robot = RobotController()
robot.run()
