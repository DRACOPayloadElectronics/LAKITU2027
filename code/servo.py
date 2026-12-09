"""
@author: Jereniel Mendoza De Jesús 
"""

from gpiozero import AngularServo
from time import sleep 

class Servo:

    servo = None

    def __init__(self, pin):
        self.servo = AngularServo(pin, min_angle = 0, max_angle = 180, min_pulse_width = 0.0005, max_pulse_width = 0.0025)

    def pan(self):
        for angle in range(0, 180):
            self.move(angle)

        for angle in range(180, 0, -1):
            self.move(angle)

    def move(self, angle):
        self.servo.angle = angle

    def end(self):
        self.servo.close()