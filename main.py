#!/usr/bin/env pybricks-micropython

from pybricks import ev3brick as brick
from pybricks.ev3devices import Motor
from pybricks.parameters import Port
import struct

# --- Motors ---
left_motor = Motor(Port.B)
right_motor = Motor(Port.A)
shoot_motor = Motor(Port.C)

# --- Initial stick positions ---
right_stick_x = 124
right_stick_y = 124

# --- Mode ---
mode = "soccer"  # soccer = controller mode, auto = testing mode

# --- Helper function to scale values ---
def scale(val, src, dst):
    return (float(val - src[0]) / (src[1] - src[0])) * (dst[1] - dst[0]) + dst[0]

# --- PS4 Gamepad device ---
infile_path = "/dev/input/event4"
in_file = open(infile_path, "rb")

FORMAT = 'llHHI'
EVENT_SIZE = struct.calcsize(FORMAT)
event = in_file.read(EVENT_SIZE)

# --- Shooter initial position ---
shoot_initial_angle = shoot_motor.angle()

while event:
    tv_sec, tv_usec, ev_type, code, value = struct.unpack(FORMAT, event)

    # --- Mode switching ---
    if ev_type == 1 and value == 1:  # button pressed
        if code == 311:  # R1 pressed -> auto mode
            mode = "auto"
            print("Mode switched to AUTO")
        if code == 310:  # L1 pressed -> soccer mode
            mode = "soccer"
            print("Mode switched to SOCCER")

    if mode == "soccer":
        # --- Analog sticks for driving ---
        if ev_type == 3 and code == 3:
            right_stick_x = value
        if ev_type == 3 and code == 4:
            right_stick_y = value

        forward = scale(right_stick_y, (0,255), (100,-100))
        turn = scale(right_stick_x, (0,255), (100,-100))

        left_motor.dc(forward + turn)
        right_motor.dc(forward - turn)

        # --- Shooting with X button ---
        if ev_type == 1 and code == 304:
            if value == 1:
                shoot_motor.dc(-100)
            else:
                shoot_motor.dc(50)

    elif mode == "auto":
        # --- Auto mode for testing ---
        left_motor.dc(50)
        right_motor.dc(50)
        shoot_motor.dc(-20)

    # --- Read next event ---
    event = in_file.read(EVENT_SIZE)

in_file.close()
