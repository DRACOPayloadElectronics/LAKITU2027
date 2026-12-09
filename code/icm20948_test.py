import time
from icm20948 import ICM20948
import math
from servo import Servo

# imu = ICM20948(i2c_addr=0x69)
servo = Servo(14)

# while True:
# 	x, y, z = imu.read_magnetometer_data()
# 	ax, ay, az, gx, gy, gz = imu.read_accelerometer_gyro_data()

# 	angleRadians = math.atan2(ay, az)
# 	angleDegrees = (angleRadians * 180) / math.pi

# 	time.sleep(0.1)

servo.move(20)