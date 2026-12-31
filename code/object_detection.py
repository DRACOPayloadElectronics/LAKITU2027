# HSV Color Segmentation and Contour
import cv2
import numpy as np
import os
from picamera2 import Picamera2

class ObjectDetector():
    '''
    lower: lower threshold \n
    upper: upper threshold
    '''
    # Thresholds
    lowerThreshold = np.array([0,0,0])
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
            
        cv2.createTrackbar("hue_lower", "LAB Calibration Sliders" , 0, 255, updateThreshold)
        cv2.createTrackbar("sat_lower", "LAB Calibration Sliders" , 0, 255, updateThreshold)
        cv2.createTrackbar("val_lower", "LAB Calibration Sliders" , 0, 255, updateThreshold)
        cv2.createTrackbar("hue_upper", "LAB Calibration Sliders" , 0, 255, updateThreshold)
        cv2.createTrackbar("sat_upper", "LAB Calibration Sliders" , 0, 255, updateThreshold)
        cv2.createTrackbar("val_upper", "LAB Calibration Sliders" , 0, 255, updateThreshold)
        
        while True:
            updateThreshold(0)
            if cv2.waitKey(100) == 13:
                cv2.destroyAllWindows()
                return

    def findSquare(self, frame):
        """Return (contour, mask). contour is the largest matching square, or None."""
        frameLAB = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        mask = cv2.inRange(frameLAB, self.lowerThreshold, self.upperThreshold)

        # Clean up: open removes specks, close fills small gaps
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

        contours, _ = cv2.findContours(
            mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        for contour in sorted(contours, key=cv2.contourArea, reverse=True):
            if cv2.contourArea(contour) < 150:
                break  # sorted by area, so the rest are smaller still

            approx = cv2.approxPolyDP(contour, 0.03 * cv2.arcLength(contour, True), True)

            if len(approx) == 4 and cv2.isContourConvex(approx):
                return approx, mask

        return None, mask

    def processFrame(self, frame, outputDir="captures"):
        """Save the frame and return its path if a square is found, else None."""
        square, _ = self.findSquare(frame)
        if square is None:
            return None

        os.makedirs(outputDir, exist_ok=True)
        name = "test_1.jpg"
        path = os.path.join(outputDir, name)
        if not cv2.imwrite(path, frame):
            raise IOError(f"Could not save frame to {path}")
        return path

def main():
    objectDetection = ObjectDetector([100, 135, 100], [255, 166, 136]) 
    objectDetection.calibrateHSVRange()      

main()
