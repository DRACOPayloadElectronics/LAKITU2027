import time
from icm20948 import ICM20948
import math

imu = ICM20948(i2c_addr=0x69)

while True:
	x, y, z = imu.read_magnetometer_data()
	ax, ay, az, gx, gy, gz = imu.read_accelerometer_gyro_data()

	angleRadians = math.atan2(az, ay)
	angleDegrees = (angleRadians * 180) / math.pi

	print(angleDegrees)
	
	# print("""
	# 	Accel: {:05.2f} {:05.2f} {:05.2f}
	# 	Gyro:  {:05.2f} {:05.2f} {:05.2f}
	# 	Mag:   {:05.2f} {:05.2f} {:05.2f}""".format(
	# 			ax, ay, az, gx, gy, gz, x, y, z
    #   ))
	
	time.sleep(0.1)