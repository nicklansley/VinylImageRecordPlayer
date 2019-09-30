<<<<<<< Updated upstream:followthespiral4.py
from __future__ import print_function
from tkinter import *
from PIL import Image, ImageTk, ImageDraw
from scipy.interpolate import UnivariateSpline
import numpy
import tkinter as tk
import time

stylusLocationArray = []
vinylImage = ""
stylusTrackFile = ""
innerMostX = (0, 0)
innerMostY = (0, 0)
startPointX = 0
startPointY = 0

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

    # range 'to' value stops at 1 less the value provided so we must +1
    for lookingX in range(minimumX, maximumX + 1):
        for lookingY in range(minimumY, maximumY + 1):
            if (lookingX, lookingY) != currentXY:
                # if both positions are the same then we would have been looking at our current position!
                # print("looking in ", lookingX, lookingY)
                resultPositionsArray.append((lookingX, lookingY))
                resultValuesArray.append(myImage.getpixel((lookingX, lookingY)))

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

def getParamaters():
    global vinylImage
    vinylImage = sys.argv[1]
    print("Vinyl Image", vinylImage)

    global stylusTrackFile
    stylusTrackFile = sys.argv[2]
    print("Output stylus track file", stylusTrackFile)

    global innerMostX, innerMostY
    innerMostX = (int(sys.argv[3]), int(sys.argv[4]))
    innerMostY = (int(sys.argv[5]), int(sys.argv[6]))
    print("Stylus will stop as it reaches area bounded by rectangle", innerMostX, innerMostY)

    global startPointX, startPointY
    startPointX = int(sys.argv[7])
    startPointY = int(sys.argv[8])
    print("Stylus placed on vinyl at start position", startPointX, startPointY)


def main():
    global vinylImage, stylusTrackFile, innerMostX, innerMostY, startPointX, startPointY
    global stylusLocationArray
    stylusX = 0
    stylusY = 0

    print("Following the spiral!")
    getParamaters()

    stylusTrack = open(stylusTrackFile, "w")


    # Open file
    root = tk.Tk()

    myImage = Image.open(vinylImage)

    myPhotoImage = ImageTk.PhotoImage(myImage)

    panel = tk.Label(root, image=myPhotoImage)
    panel.pack(side="bottom", fill="both", expand="yes")

    editImage = ImageDraw.Draw(myImage)

    # Check that is is a greyscale image
    if myImage.mode != "L":
        print("The image needs to be greyscale (mode L), not " + myImage.mode)
    else:
        imageSizeX = myImage.size[0]
        imageSizeY = myImage.size[1]

        print(
            "Processing image of size %s pixels wide by %s pixels high, starting (from top left) at pixel x=%s, y=%s" % (
                imageSizeX, imageSizeY, startPointX, startPointY))

        stylusXY = (startPointX, startPointY)
        stylusCounter = 0
        estimateModeCount = 0

        playFlag = True
        while playFlag:
            # print(" ----- Stylus counter =", stylusCounter)
            tkimage = ImageTk.PhotoImage(myImage)
            panel.configure(image=tkimage)
            panel.image = tkimage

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
            editImage.point(stylusXY, 255)
            stylusTrack.write(str(stylusX) + "," + str(stylusY) + "\n")

            if estimateModeCount < 5:
                stylusLocationArray.append(imageObserveXY)
            else:
                stylusLocationArray = []
                estimateModeCount = 0

            stylusCounter += 1

            root.update_idletasks()
            root.update()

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

stylusLocationArray = []
vinylImage = ""
stylusTrackFile = ""
innerMostX = (0, 0)
innerMostY = (0, 0)
startPointX = 0
startPointY = 0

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

    # range 'to' value stops at 1 less the value provided so we must +1
    for lookingX in range(minimumX, maximumX + 1):
        for lookingY in range(minimumY, maximumY + 1):
            if (lookingX, lookingY) != currentXY:
                # if both positions are the same then we would have been looking at our current position!
                # print("looking in ", lookingX, lookingY)
                resultPositionsArray.append((lookingX, lookingY))
                resultValuesArray.append(myImage.getpixel((lookingX, lookingY)))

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

def getParamaters():
    global vinylImage
    vinylImage = sys.argv[1]
    print("Vinyl Image", vinylImage)

    global stylusTrackFile
    stylusTrackFile = sys.argv[2]
    print("Output stylus track file", stylusTrackFile)

    global innerMostX, innerMostY
    innerMostX = (int(sys.argv[3]), int(sys.argv[4]))
    innerMostY = (int(sys.argv[5]), int(sys.argv[6]))
    print("Stylus will stop as it reaches area bounded by rectangle", innerMostX, innerMostY)

    global startPointX, startPointY
    startPointX = int(sys.argv[7])
    startPointY = int(sys.argv[8])
    print("Stylus placed on vinyl at start position", startPointX, startPointY)


def main():
    global vinylImage, stylusTrackFile, innerMostX, innerMostY, startPointX, startPointY
    global stylusLocationArray

    print("Following the spiral!")
    getParamaters()

    stylusTrack = open(stylusTrackFile, "w")


    # Open file
    root = tk.Tk()

    myImage = Image.open(vinylImage)

    myPhotoImage = ImageTk.PhotoImage(myImage)

    panel = tk.Label(root, image=myPhotoImage)
    panel.pack(side="bottom", fill="both", expand="yes")

    editImage = ImageDraw.Draw(myImage)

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
            # print(" ----- Stylus counter =", stylusCounter)
            tkimage = ImageTk.PhotoImage(myImage)
            panel.configure(image=tkimage)
            panel.image = tkimage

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
            editImage.point(stylusXY, 255)
            stylusTrack.write(str(stylusX) + "," + str(stylusY) + "\n")

            if estimateModeCount < 5:
                stylusLocationArray.append(imageObserveXY)
            else:
                stylusLocationArray = []
                estimateModeCount = 0

            stylusCounter += 1

            root.update_idletasks()
            root.update()

            # Stop playback when stylus reached inner ring
            if stylusX > innerMostX[0] and stylusX < innerMostX[1] and stylusY > innerMostY[0] and stylusY < innerMostY[
                1]:
                playFlag = False
                print('Reached centre of disc')

    print("Completed! Track saved to", stylusTrackFile)
    stylusTrack.close()


if __name__ == '__main__':
    main()

>>>>>>> Stashed changes:followthespiral_final.py
