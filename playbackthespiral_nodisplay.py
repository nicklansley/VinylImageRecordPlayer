from __future__ import print_function
from tkinter import *
from PIL import Image, ImageTk, ImageDraw

def main():
    vinylImage = sys.argv[1]
    stylusTrackFile = sys.argv[2]
    outputStylusTrackImage = sys.argv[3]

    print("Playing back the spiral into image file", outputStylusTrackImage)

    myImage = Image.open(vinylImage)
    editImage = ImageDraw.Draw(myImage)

    with open(stylusTrackFile, 'r', encoding='utf-8') as infile:
        for line in infile:
            coordsArray = line.split(',')
            x = int(coordsArray[0])
            y = int(coordsArray[1])
            stylusXY = (x, y)
            editImage.point(stylusXY, 255)

    myImage.save(outputStylusTrackImage)
    print("Completed! Stylus output image saved to", outputStylusTrackImage)

if __name__ == '__main__':
    main()