import time
# from icm20948 import ICM20948
import math
from gpiozero import AngularServo

# imu = ICM20948(i2c_addr=0x69)

servo = AngularServo(14, min_angle = 0, max_angle = 180, min_pulse_width = 0.0005, max_pulse_width = 0.0025)
servo.angle = 90

# while True:
# 	x, y, z = imu.read_magnetometer_data()
# 	ax, ay, az, gx, gy, gz = imu.read_accelerometer_gyro_data()

# 	angleRadians = math.atan2(ay, az)
# 	angleDegrees = (angleRadians * 180) / math.pi

# 	time.sleep(0.1)