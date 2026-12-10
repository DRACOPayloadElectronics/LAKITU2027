from time import sleep
from icm20948 import ICM20948
import math
from gpiozero import AngularServo
from gpiozero import Device
from gpiozero.pins.lgpio import LGPIOFactory
#Device.pin_factory = LGPIOFactory()

imu = ICM20948(i2c_addr=0x69)
sledServo = AngularServo(17, min_angle = -180, max_angle = 180, min_pulse_width = 0.0005, max_pulse_width = 0.0025, pin_factory=LGPIOFactory())

while True:
    ax, ay, az, gx, gy, gz = imu.read_accelerometer_gyro_data()
    angleRadians = math.atan2(ay, az)
    angleDegrees = (angleRadians * 180) / math.pi
    print(angleDegrees, 3)
    sledServo.angle = 30
    if angleDegrees > 175:
        sledServo.detach()
        print("sled in place")
        break

    elif angleDegrees >= 0 and angleDegrees <= 176:
        sledServo.angle = 20
        print("rotating right")

    elif angleDegrees >= -176 and angleDegrees < 0:
        sledServo.angle = -20
        print("rotating left")
