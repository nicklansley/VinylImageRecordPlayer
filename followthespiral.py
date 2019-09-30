from __future__ import print_function
from tkinter import *
from PIL import Image, ImageTk, ImageDraw
import tkinter as tk
import time

vinylImage = "VinylImages/spiral_clean_crisp.png"

def DecideNextPixelPosition(currentXY, myImage):
    print("Current location is", currentXY)
    currentXPosition = currentXY[0]
    currentYposition = currentXY[1]
    nextXY = currentXY


    # We need to look around the current position for the darkest pixel and
    # head that way. So let's gather the pixel values around the current position
    lookingPixelValue = 127
    resultValuesArray = []
    resultPositionsArray = []
    for lookingX in range (currentXPosition - 1, currentXPosition + 2):
        for lookingY in range (currentYposition - 1, currentYposition + 2):
            if (lookingX, lookingY) != currentXY:
                # if both positions are the same then we would have been looking at our current position!
                print("looking in ", lookingX, lookingY)
                resultPositionsArray.append((lookingX, lookingY))
                resultValuesArray.append(myImage.getpixel((lookingX, lookingY)))
            else:
                print("Not looking in", lookingX, lookingY)

    # Now search for the darkest pixel!
    print("Values are", resultValuesArray)
    minValue = 255
    minValueArrayIndex = 0

    for arrayIndex in range(0, len(resultValuesArray)):
        if resultValuesArray[arrayIndex] < minValue:
            minValue = resultValuesArray[arrayIndex]
            minValueArrayIndex = arrayIndex

    nextXY = resultPositionsArray[minValueArrayIndex]

    print("Chosen new location is", nextXY)

    return nextXY


print("Following the spiral!")

startPosX = 277
startPosY = 88

innerMostX = (325, 361)
innerMostY = (323, 356)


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



    print("Processing image of size %s pixels wide by %s pixels high, starting (from top left) at pixel x=%s, y=%s" % (imageSizeX, imageSizeY, startPosX, startPosY))

    stylusXY = (startPosX, startPosY)

    while stylusXY[0] < imageSizeX and stylusXY[1] < imageSizeY:
        tkimage = ImageTk.PhotoImage(myImage)
        panel.configure(image=tkimage)
        panel.image = tkimage
        stylusXY = DecideNextPixelPosition(stylusXY, myImage)
        editImage.point(stylusXY, 255)
        time.sleep(0.01)
        root.update_idletasks()
        root.update()


print("Completed!")