# HSV Color Segmentation and Contour
import cv2
import numpy as np
from picamera2 import Picamera2

class ObjectDetector():
    '''
    lower: lower threshold \n
    upper: upper threshold
    '''
    # Thresholds
    lowerThreshold= np.array([0,0,0])
    upperThreshold = np.array([255,255,255])

    # Camera Initialization
    picam2 = Picamera2()

    def __init__(self, lower: list[int], upper: list[int]):
        self.lowerThreshold = np.array(lower)
        self.upperThreshold = np.array(upper)

        # Configure resolution and color format
        # 'RGB888' outputs 3-channel arrays ready for OpenCV
        config = self.picam2.create_preview_configuration(main={"size": (640, 480), "format": "RGB888"})
        self.picam2.configure(config)

    def calibrateHSVRange(self):
        
        self.picam2.start()

        cv2.namedWindow("LAB Calibration Sliders", cv2.WINDOW_NORMAL)

        def updateThreshold(arg):

            L_upper = cv2.getTrackbarPos("hue_upper", "LAB Calibration Sliders")
            A_upper = cv2.getTrackbarPos("sat_upper", "LAB Calibration Sliders")
            B_upper = cv2.getTrackbarPos("val_upper", "LAB Calibration Sliders")

            L_lower = cv2.getTrackbarPos("hue_lower", "LAB Calibration Sliders")
            A_lower = cv2.getTrackbarPos("sat_lower", "LAB Calibration Sliders")
            B_lower = cv2.getTrackbarPos("val_lower", "LAB Calibration Sliders")

            self.lowerThreshold = np.array([L_lower, A_lower, B_lower])
            self.upperThreshold = np.array([L_upper, A_upper, B_upper])
            print(self.lowerThreshold)
            print(self.upperThreshold)
            
            frame = self.picam2.capture_array()
            
            frameLAB= cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            maskedFrame = cv2.inRange(frameLAB, self.lowerThreshold, self.upperThreshold)
            colored_frame = cv2.bitwise_and(frame, frame, mask=maskedFrame)
            
            # cv2.imshow("PI CAMERA FEED OG", frame)
            cv2.imshow("Pi Camera Feed", colored_frame)
            
        cv2.createTrackbar("hue_lower", "LAB Calibration Sliders" , 0, 179, updateThreshold)
        cv2.createTrackbar("sat_lower", "LAB Calibration Sliders" , 0, 255, updateThreshold)
        cv2.createTrackbar("val_lower", "LAB Calibration Sliders" , 0, 255, updateThreshold)
        cv2.createTrackbar("hue_upper", "LAB Calibration Sliders" , 0, 179, updateThreshold)
        cv2.createTrackbar("sat_upper", "LAB Calibration Sliders" , 0, 255, updateThreshold)
        cv2.createTrackbar("val_upper", "LAB Calibration Sliders" , 0, 255, updateThreshold)
        
        while True:
            updateThreshold(0)
            if cv2.waitKey(100) == 13:
                cv2.destroyAllWindows()
                return

    def processFrame(self, frame):
        # Clean up (specks removal and gap filling) (still pending)

        frameLBA = cv2.cvtColor(frame, cv2.COLOR_BGR2LBA)
        mask = cv2.inRange(frameLBA, self.lowerThreshold, self.upperThreshold)

        # Define contour
        contours, hierarchy = cv2.findContours(
            mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        for contour in contours:
            approx = cv2.approxPolyDP(contour, 0.1 * cv2.arcLength(contour, True), True)

            if len(approx) == 4 and cv2.contourArea(contour) >= 150:
                processed_frame = cv2.drawContours(mask.copy(), contours, -1, (140, 255, 0), 2)

        cv2.destroyAllWindows()
        return

def main():
    objectDetection = ObjectDetector([0,0,0],[255,255,255]) 
    objectDetection.calibrateHSVRange()      

main()
