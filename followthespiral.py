from __future__ import print_function
from tkinter import *
from PIL import Image, ImageTk, ImageDraw
import tkinter as tk
import time

def DecideNextPixelPosition(currentXY, myImage):
    x = currentXY[0]
    y = currentXY[1]
    nextXY = currentXY
    # We need to look around the current position for the darkest pixel and
    # head that way. So let's gather the pixel values around the current position
    lookingPixelValue = 127
    resultValuesArray = []
    resultPositionsArray = []
    arrayIndex = 0
    for lookingX in range (x - 1, x + 1):
        for lookingY in range (y - 1, y + 1):
            if x != 0 and y != 0:
                resultPositionsArray[arrayIndex] = (lookingX, lookingY)
                resultValuesArray[arrayIndex] = myImage.getpixel((lookingX, lookingY))
                arrayIndex += 1
    # Now search for the darkest pixel!
    for arrayIndex in range(0, len(resultValuesArray)):
        if resultValuesArray[arrayIndex] == 0:
            nextXY = resultPositionsArray[arrayIndex]

    return nextXY


print("Following the spiral!")

startPosX = 277
startPosY = 88

innerMostX = (325, 361)
innerMostY = (323, 356)


# Open file
root = tk.Tk()

myImage = Image.open("VinylImages/spiral.png")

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
        print(stylusXY)
        time.sleep(0.05)
        root.update_idletasks()
        root.update()


print("Completed!")