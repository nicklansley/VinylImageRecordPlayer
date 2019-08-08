from __future__ import print_function
from tkinter import *
from PIL import Image, ImageTk, ImageDraw
from scipy.interpolate import UnivariateSpline
import tkinter as tk
import time

stylusLocationArray = []

def FindEstimaatedNextPosition():
    # Take the last 5 stylus positions and estimate the next
    global stylusLocationArray

    lengthArray = len(stylusLocationArray)
    counter = [1, 2, 3, 4, 5]
    last5Array = []
    for element in range(lengthArray - 5, lengthArray):
        last5Array.append(stylusLocationArray[element])

    spl = UnivariateSpline(counter, last5Array)

    return spl(6)


def CalcAffinity(currentXY, myImage):
    # We need to apply an 'affinity' to push the stylus in the correct direction.
    # To this we work out which of four quadrants in the image the stylus currently is:
    # TL TopLeft    affinity to go right   y can be -1, 0, +1    x can be 0, 1
    # TR TopRight   affinity to go down    y can be 0, 1,        x can be -1, 0, +1
    # BR BotRight   affinity to go left    y can be -1, 0 , +1   x can be -1, 0
    # BL BotLeft    affinity to go up      y can be -1, 0        x xan be -1, 0, +1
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

    # We need to apply an 'affinity' to push the stylus in the correct direction.
    # To this we work out which of four quadrants in the image the stylus currently is:
    # TL TopLeft    affinity to go right   y can be -1, 0, +1    x can be 0, 1
    # TR TopRight   affinity to go down    y can be 0, 1,        x can be -1, 0, +1
    # BR BotRight   affinity to go left    y can be -1, 0 , +1   x can be -1, 0
    # BL BotLeft    affinity to go up      y can be -1, 0        x xan be -1, 0, +1
    affinity = CalcAffinity(currentXY, myImage)

    if affinity[0] == 'T' and affinity[1] == 'L':
        minimumY = currentYPosition - 1
        maximumY = currentYPosition + 0
        minimumX = currentXPosition + 0
        maximumX = currentXPosition + 1
    elif affinity[0] == 'T' and affinity[1] == 'R':
        minimumY = currentYPosition - 0
        maximumY = currentYPosition + 1
        minimumX = currentXPosition - 0
        maximumX = currentXPosition + 1
    elif affinity[0] == 'B' and affinity[1] == 'L':
        minimumY = currentYPosition - 1
        maximumY = currentYPosition + 0
        minimumX = currentXPosition - 1
        maximumX = currentXPosition + 0
    else: # affinity[0] == 'B' and affinity[1] == 'R':
        minimumY = currentYPosition - 0
        maximumY = currentYPosition + 1
        minimumX = currentXPosition - 1
        maximumX = currentXPosition + 1

    print("Current location is", currentXY," and affinity is ", affinity)
    print("looking in X from ", minimumX, "to", maximumX)
    print("looking in Y from ", minimumY, "to", maximumY)

    # range 'to' value stops at 1 less the value provided so we must +1
    for lookingX in range(minimumX, maximumX + 1):
        for lookingY in range(minimumY, maximumY + 1):
            if (lookingX, lookingY) != currentXY:
                # if both positions are the same then we would have been looking at our current position!
                print("looking in ", lookingX, lookingY)
                resultPositionsArray.append((lookingX, lookingY))
                resultValuesArray.append(myImage.getpixel((lookingX, lookingY)))
            else:
                print("Not looking in", lookingX, lookingY)

    # Now search for the darkest pixel!
    print("Values are", resultValuesArray, "and affinity is", affinity)
    minValue = 255
    minValueArrayIndex = 0

    for arrayIndex in range(0, len(resultValuesArray)):
        if resultValuesArray[arrayIndex] < minValue:
            minValue = resultValuesArray[arrayIndex]
            minValueArrayIndex = arrayIndex

    nextXY = resultPositionsArray[minValueArrayIndex]

    print("Chosen new location is", nextXY, "and estimate was", FindEstimaatedNextPosition())

    return nextXY


print("Following the spiral!")

startPosX = 300
startPosY = 88

innerMostX = (325, 361)
innerMostY = (323, 356)

# Open file
root = tk.Tk()

myImage = Image.open("VinylImages/spiral_noisy_blurry.png")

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

    print("Processing image of size %s pixels wide by %s pixels high, starting (from top left) at pixel x=%s, y=%s" % (
    imageSizeX, imageSizeY, startPosX, startPosY))

    stylusXY = (startPosX, startPosY)
    stylusCounter = 0

    while True:
        print(" ----- Stylus counter =", stylusCounter)
        tkimage = ImageTk.PhotoImage(myImage)
        panel.configure(image=tkimage)
        panel.image = tkimage
        stylusXY = DecideNextPixelPosition(stylusXY, myImage)
        editImage.point(stylusXY, 255)
        stylusLocationArray.append((stylusXY))
        print(" ------------------")
        stylusCounter += 1
        #  time.sleep(0.01)
        root.update_idletasks()
        root.update()

print("Completed!")