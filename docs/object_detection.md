# Object Detection
This document contains the approach to detect the 

## Components used for object detection
- Camera
- Raspberry Pi 5
- Servo-motors for pan and tilt

## Object Description
The target will be a 40' x 40' pink canvas tarp. The intended target elevation is approximately 80' above ground.

    Approximate RGB: 242, 119, 144
    Approximate Hex Color Code: #F27790
    Approximate HSV: 348, 50.8, 94.9

## LAB color segmentation and contour

## ALGORITHM (general description)
1. Transform BGR into LAB
2. Define LAB thresholds
3. Apply masking
4. Clean up (specks removal and gap filling)
5. Define contour on areas that meet the color threshold
6. Extract contoured areas that are quadrilateral

Note: This method assumes that there is going to be only one quadrilateral object with the approximate color on the field.

## What is masking?
Masking refers to the step where we turn every pixel that is outside our HSV thresholds to black and the rest (pixels inside the threshold) to white. The areas created by this white pixels are what will be contoured for geometry matching.

## Why the switch from HSV to LAB?

HSV was selected because [ask Jereniel]...or...because it was the simplest method to identify an object by color. 

The LAB color space provides a separation of the color channels. This separation is not available when using HSV becuase all the color channels are inside the hue channel. The HSV segmenetation method was more subsceptible to errors when lightness was a variable factor. The target we need to identify will be outdoors and we will not be able to predict how lightness is going to affect the color of the object. For this reason the HSV color space has been replaced with LAB. 

Another key factor we identified is that determining the values by hand or by "smart" guesses was resulting in deficient thresholds. To tackle this 

## What is LAB color space?

L* (Lightness) 

a* (Green–Red)

b* (Blue–Yellow)

## How are threhsolds for this color space identified?

At first the thresholds where tried to be selected manually. This resulted in thresholds that were not optimal.

The strategy to select the LAB values tresholds was to do it through a quantitative method. The method chosen was a 2D histogram, to observe the density of a* and b* values. L* values where given a range from (10 up to MAX) because this is the lightness parameter. We wanted to be able to detect the color under any lightness parameter, therefore the analysis did not include this channel.

The analysis can be found at [LAB Density Analysis](../code/LAB_Density_Plot.ipynb)

# References 
    1. https://docs.opencv.org/5.0