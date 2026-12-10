from gpiozero import AngularServo
from gpiozero import Device
from gpiozero.pins.lgpio import LGPIOFactory
Device.pin_factory = LGPIOFactory()

class SledServo:

    servo = None

    def __init__(self, pin):
        # Initialize servo and maintain in detach until is used
        # This library is made for angular servos, however the sled servo is a directional/speed servo
        # The angle in this case would be the velocity and the direction would be the sign (+,-) of the sent signal
        # Example: servo.angle = 40 -> this would make the servo rotate to clockwise at a speed of 40 [speed_unit_pending]
        self.servo = AngularServo(pin, min_angle = -180, max_angle = 180, min_pulse_width = 0.0005, max_pulse_width = 0.0025)
        self.servo.detach()
        
    def stop(self):
        self.servo.detach()

    def rotate(self, speed, direction):
        self.servo.angle = (direction * speed)

    def end(self):
        self.servo.close()

class cameraServo:

    servo = None

    def __init__(self, pin):
        self.servo = AngularServo(pin, min_angle = -180, max_angle = 180, minPulseWidth = 0.0005, maxPulseWidth = 0.0025 )

    def move(self, angle):
        self.servo.angle += angle

    def pan(self):
        for ang in range(0, 180):
            self.servo.angle = ang
        
    def stop(self):
        self.servo.detach()

    def end(self):
        self.servo.close()
