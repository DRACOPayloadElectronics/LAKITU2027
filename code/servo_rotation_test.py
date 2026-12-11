from time import sleep
from icm20948 import ICM20948
import math
from gpiozero import AngularServo
from gpiozero import Device
from gpiozero.pins.lgpio import LGPIOFactory

servo1 = AngularServo(17, min_angle = 0, max_angle = 720, min_pulse_width = 0.0005, max_pulse_width = 0.0025, pin_factory=LGPIOFactory())

# while True:
    
#     for i in range(0, 180):
#         servo1.angle = i
#         sleep(0.05)

#     for i in range(180, 0, -1):
#         servo1.angle = i
#         sleep(0.05)

# servo1.angle = 0
# sleep(1)
# servo1.angle = 90

while True:
    servo1.angle = 90