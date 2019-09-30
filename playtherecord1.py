<<<<<<< Updated upstream
from __future__ import print_function
from tkinter import *
from PIL import Image, ImageTk, ImageDraw
from scipy.interpolate import UnivariateSpline
import numpy
import tkinter as tk
import time

# vinylImage = "VinylImages/spiral_clean_crisp_reduced_contrast.png"
vinylImage = "VinylImages/Humanoid_Slam.png"
stylusTrackFile = "StylusTrackFiles/slam.csv"
stylusLocationArray = []
innerMostX = (2024, 8000)
innerMostY = (2068, 7931)


def FindEstimatedNextPosition(stylusXY):
    # Take the last 5 stylus positions and estimate the next
    global stylusLocationArray
    smoothingHistoryLookup = len(stylusLocationArray) - 1
    if len(stylusLocationArray) > 10:
        lengthArray = len(stylusLocationArray)
        counter = range(1, smoothingHistoryLookup)
        last10XArray = []
        last10YArray = []
        for element in range(lengthArray - (smoothingHistoryLookup), lengthArray - 1):
            last10XArray.append(stylusLocationArray[element][0])
            last10YArray.append(stylusLocationArray[element][1])

        splX = UnivariateSpline(counter, last10XArray)
        splY = UnivariateSpline(counter, last10YArray)

        estimatedX = int(round(numpy.min(splX(smoothingHistoryLookup + 2))))
        estimatedY = int(round(numpy.min(splY(smoothingHistoryLookup + 2))))
    else:
        estimatedX = stylusXY[0]
        estimatedY = stylusXY[1]

    '''
    if len(stylusLocationArray) > 300:
        stylusLocationArray = stylusLocationArray[1:]
    '''
    return (estimatedX, estimatedY)


def CalcAffinity(currentXY, myImage):
    # We need to apply an 'affinity' to push the stylus in the correct direction.
    # To this we work out which of four quadrants in the image the stylus currently is:

    imageSizeX = myImage.size[0]
    imageSizeY = myImage.size[1]

    currentX = currentXY[0]
    currentY = currentXY[1]

    if currentY < imageSizeY / 2:
        affinityTB = 'T'
    else:
        affinityTB = 'B'

    if currentX < imageSizeX / 2:
        affinityLR = 'L'
    else:
        affinityLR = 'R'

    return (affinityTB, affinityLR)


def DecideNextPixelPosition(currentXY, myImage):
    currentXPosition = currentXY[0]
    currentYPosition = currentXY[1]
    nextXY = currentXY

    # We need to look around the current position for the darkest pixel and
    # head that way. So let's gather the pixel values around the current position
    resultValuesArray = []
    resultPositionsArray = []

    affinity = CalcAffinity(currentXY, myImage)

    if affinity[0] == 'B' and affinity[1] == 'R':
        minimumY = currentYPosition - 1
        maximumY = currentYPosition + 0
        minimumX = currentXPosition + 0
        maximumX = currentXPosition + 1
    elif affinity[0] == 'B' and affinity[1] == 'L':
        minimumY = currentYPosition - 0
        maximumY = currentYPosition + 1
        minimumX = currentXPosition - 0
        maximumX = currentXPosition + 1
    elif affinity[0] == 'T' and affinity[1] == 'R':
        minimumY = currentYPosition - 1
        maximumY = currentYPosition + 0
        minimumX = currentXPosition - 1
        maximumX = currentXPosition + 0
    else:  # affinity[0] == 'B' and affinity[1] == 'R':
        minimumY = currentYPosition - 0
        maximumY = currentYPosition + 1
        minimumX = currentXPosition - 1
        maximumX = currentXPosition + 0

    # print("Current location is", currentXY," and affinity is ", affinity)
    # print("looking in X from ", minimumX, "to", maximumX)
    # print("looking in Y from ", minimumY, "to", maximumY)

    # range 'to' value stops at 1 less the value provided so we must +1
    for lookingX in range(minimumX, maximumX + 1):
        for lookingY in range(minimumY, maximumY + 1):
            if (lookingX, lookingY) != currentXY:
                # if both positions are the same then we would have been looking at our current position!
                # print("looking in ", lookingX, lookingY)
                resultPositionsArray.append((lookingX, lookingY))
                resultValuesArray.append(myImage.getpixel((lookingX, lookingY)))
            # else:
            # print("Not looking in", lookingX, lookingY)

    # Now search for the darkest pixel!
    # print("Values are", resultValuesArray, "and affinity is", affinity)
    minValue = 255
    minValueArrayIndex = 0

    for arrayIndex in range(0, len(resultValuesArray)):
        if resultValuesArray[arrayIndex] < minValue:
            minValue = resultValuesArray[arrayIndex]
            minValueArrayIndex = arrayIndex

    nextXY = resultPositionsArray[minValueArrayIndex]

    return nextXY


def main():
    global stylusLocationArray
    print("Following the spiral!")

    stylusTrack = open(stylusTrackFile, "w")

    startPosX = 2805
    startPosY = 990

    innerMostX = (2002, 7986)
    innerMostY = (2002, 7964)

    # Open file
    root = tk.Tk()

    myImage = Image.open(vinylImage)

    # Check that is is a greyscale image
    if myImage.mode != "L":
        print("The image needs to be greyscale (mode L), not " + myImage.mode)
    else:
        imageSizeX = myImage.size[0]
        imageSizeY = myImage.size[1]

        print(
            "Processing image of size %s pixels wide by %s pixels high, starting (from top left) at pixel x=%s, y=%s" % (
                imageSizeX, imageSizeY, startPosX, startPosY))

        stylusXY = (startPosX, startPosY)
        stylusCounter = 0
        estimateModeCount = 0

        playFlag = True
        while playFlag:
            if stylusCounter % 1000 == 0:
                print(" ----- Stylus counter =", stylusCounter, "current stylus location is", stylusXY)

            imageObserveXY = DecideNextPixelPosition(stylusXY, myImage)
            estimateXY = FindEstimatedNextPosition(imageObserveXY)

            estimateModeFlag = False

            if abs(imageObserveXY[0] - estimateXY[0]) < 5:
                stylusX = imageObserveXY[0]
            else:
                stylusX = estimateXY[0] + int((estimateXY[0] - stylusX) / 2)
                estimateModeFlag = True

            if abs(imageObserveXY[1] - estimateXY[1]) < 5:
                stylusY = imageObserveXY[1]
            else:
                stylusY = imageObserveXY[1] + int((estimateXY[1] - stylusY) / 2)
                estimateModeFlag = True

            if estimateModeFlag:
                estimateModeCount += 1

            stylusXY = (stylusX, stylusY)

            stylusTrack.write(str(stylusX) + "," + str(stylusY) + "\n")

            # print("Chosen new location is", imageObserveXY, "and estimate was", estimateXY, ", decision was", stylusXY, ", stylusLocationArray lenth = ", len(stylusLocationArray))

            if estimateModeCount < 5:
                stylusLocationArray.append(imageObserveXY)
            else:
                stylusLocationArray = []
                estimateModeCount = 0

            # print(" ------------------")
            stylusCounter += 1

            '''
            if stylusCounter > 1180:
                time.sleep(1.00)
            '''

            # Stop playback when stylus reached inner ring
            if stylusX > innerMostX[0] and stylusX < innerMostX[1] and stylusY > innerMostY[0] and stylusY < innerMostY[1]:
                playFlag = False
                print('Reached centre of disc')

    print("Completed! Track saved to", stylusTrackFile)
    stylusTrack.close()


if __name__ == '__main__':
    main()

=======
from __future__ import print_function
from tkinter import *
from PIL import Image, ImageTk, ImageDraw
from scipy.interpolate import UnivariateSpline
import numpy
import tkinter as tk
import time

# vinylImage = "VinylImages/spiral_clean_crisp_reduced_contrast.png"
vinylImage = "VinylImages/Humanoid Slam - 10Kpixel squared dust and scrath removal.png"
stylusTrackFile = "StylusTrackFiles/slam.csv"
stylusLocationArray = []
innerMostX = (2024, 8000)
innerMostY = (2068, 7931)


def FindEstimatedNextPosition(stylusXY):
    # Take the last 5 stylus positions and estimate the next
    global stylusLocationArray
    smoothingHistoryLookup = len(stylusLocationArray) - 1
    if len(stylusLocationArray) > 10:
        lengthArray = len(stylusLocationArray)
        counter = range(1, smoothingHistoryLookup)
        last10XArray = []
        last10YArray = []
        for element in range(lengthArray - (smoothingHistoryLookup), lengthArray - 1):
            last10XArray.append(stylusLocationArray[element][0])
            last10YArray.append(stylusLocationArray[element][1])

        splX = UnivariateSpline(counter, last10XArray)
        splY = UnivariateSpline(counter, last10YArray)

        estimatedX = int(round(numpy.min(splX(smoothingHistoryLookup + 2))))
        estimatedY = int(round(numpy.min(splY(smoothingHistoryLookup + 2))))
    else:
        estimatedX = stylusXY[0]
        estimatedY = stylusXY[1]

    '''
    if len(stylusLocationArray) > 300:
        stylusLocationArray = stylusLocationArray[1:]
    '''
    return (estimatedX, estimatedY)


def CalcAffinity(currentXY, myImage):
    # We need to apply an 'affinity' to push the stylus in the correct direction.
    # To this we work out which of four quadrants in the image the stylus currently is:

    imageSizeX = myImage.size[0]
    imageSizeY = myImage.size[1]

    currentX = currentXY[0]
    currentY = currentXY[1]

    if currentY < imageSizeY / 2:
        affinityTB = 'T'
    else:
        affinityTB = 'B'

    if currentX < imageSizeX / 2:
        affinityLR = 'L'
    else:
        affinityLR = 'R'

    return (affinityTB, affinityLR)


def DecideNextPixelPosition(currentXY, myImage):
    currentXPosition = currentXY[0]
    currentYPosition = currentXY[1]
    nextXY = currentXY

    # We need to look around the current position for the darkest pixel and
    # head that way. So let's gather the pixel values around the current position
    resultValuesArray = []
    resultPositionsArray = []

    affinity = CalcAffinity(currentXY, myImage)

    if affinity[0] == 'B' and affinity[1] == 'R':
        minimumY = currentYPosition - 1
        maximumY = currentYPosition + 0
        minimumX = currentXPosition + 0
        maximumX = currentXPosition + 1
    elif affinity[0] == 'B' and affinity[1] == 'L':
        minimumY = currentYPosition - 0
        maximumY = currentYPosition + 1
        minimumX = currentXPosition - 0
        maximumX = currentXPosition + 1
    elif affinity[0] == 'T' and affinity[1] == 'R':
        minimumY = currentYPosition - 1
        maximumY = currentYPosition + 0
        minimumX = currentXPosition - 1
        maximumX = currentXPosition + 0
    else:  # affinity[0] == 'B' and affinity[1] == 'R':
        minimumY = currentYPosition - 0
        maximumY = currentYPosition + 1
        minimumX = currentXPosition - 1
        maximumX = currentXPosition + 0

    # print("Current location is", currentXY," and affinity is ", affinity)
    # print("looking in X from ", minimumX, "to", maximumX)
    # print("looking in Y from ", minimumY, "to", maximumY)

    # range 'to' value stops at 1 less the value provided so we must +1
    for lookingX in range(minimumX, maximumX + 1):
        for lookingY in range(minimumY, maximumY + 1):
            if (lookingX, lookingY) != currentXY:
                # if both positions are the same then we would have been looking at our current position!
                # print("looking in ", lookingX, lookingY)
                resultPositionsArray.append((lookingX, lookingY))
                resultValuesArray.append(myImage.getpixel((lookingX, lookingY)))
            # else:
            # print("Not looking in", lookingX, lookingY)

    # Now search for the darkest pixel!
    # print("Values are", resultValuesArray, "and affinity is", affinity)
    minValue = 255
    minValueArrayIndex = 0

    for arrayIndex in range(0, len(resultValuesArray)):
        if resultValuesArray[arrayIndex] < minValue:
            minValue = resultValuesArray[arrayIndex]
            minValueArrayIndex = arrayIndex

    nextXY = resultPositionsArray[minValueArrayIndex]

    return nextXY


def main():
    global stylusLocationArray
    print("Following the spiral!")

    stylusTrack = open(stylusTrackFile, "w")

    startPosX = 2805
    startPosY = 990

    innerMostX = (2002, 7986)
    innerMostY = (2002, 7964)

    # Open file
    root = tk.Tk()

    myImage = Image.open(vinylImage)

    # Check that is is a greyscale image
    if myImage.mode != "L":
        print("The image needs to be greyscale (mode L), not " + myImage.mode)
    else:
        imageSizeX = myImage.size[0]
        imageSizeY = myImage.size[1]

        print(
            "Processing image of size %s pixels wide by %s pixels high, starting (from top left) at pixel x=%s, y=%s" % (
                imageSizeX, imageSizeY, startPosX, startPosY))

        stylusXY = (startPosX, startPosY)
        stylusCounter = 0
        estimateModeCount = 0

        playFlag = True
        while playFlag:
            if stylusCounter % 1000 == 0:
                print(" ----- Stylus counter =", stylusCounter, "current stylus location is", stylusXY)

            imageObserveXY = DecideNextPixelPosition(stylusXY, myImage)
            estimateXY = FindEstimatedNextPosition(imageObserveXY)

            estimateModeFlag = False

            if abs(imageObserveXY[0] - estimateXY[0]) < 5:
                stylusX = imageObserveXY[0]
            else:
                stylusX = estimateXY[0] + int((estimateXY[0] - stylusX) / 2)
                estimateModeFlag = True

            if abs(imageObserveXY[1] - estimateXY[1]) < 5:
                stylusY = imageObserveXY[1]
            else:
                stylusY = imageObserveXY[1] + int((estimateXY[1] - stylusY) / 2)
                estimateModeFlag = True

            if estimateModeFlag:
                estimateModeCount += 1

            stylusXY = (stylusX, stylusY)

            stylusTrack.write(str(stylusX) + "," + str(stylusY) + "\n")

            # print("Chosen new location is", imageObserveXY, "and estimate was", estimateXY, ", decision was", stylusXY, ", stylusLocationArray lenth = ", len(stylusLocationArray))

            if estimateModeCount < 5:
                stylusLocationArray.append(imageObserveXY)
            else:
                stylusLocationArray = []
                estimateModeCount = 0

            # print(" ------------------")
            stylusCounter += 1

            '''
            if stylusCounter > 1180:
                time.sleep(1.00)
            '''

            # Stop playback when stylus reached inner ring
            if stylusX > innerMostX[0] and stylusX < innerMostX[1] and stylusY > innerMostY[0] and stylusY < innerMostY[1]:
                playFlag = False
                print('Reached centre of disc')

    print("Completed! Track saved to", stylusTrackFile)
    stylusTrack.close()


if __name__ == '__main__':
    main()

>>>>>>> Stashed changes
