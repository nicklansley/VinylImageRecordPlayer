from __future__ import print_function
from tkinter import *
from PIL import Image, ImageTk, ImageDraw
import tkinter as tk
import time


def main():
    print("Playing back the spiral!")
    vinylImage = sys.argv[1]
    stylusTrackFile = sys.argv[2]

    root = tk.Tk()
    myImage = Image.open(vinylImage)
    myPhotoImage = ImageTk.PhotoImage(myImage)
    panel = tk.Label(root, image=myPhotoImage)
    panel.pack(side="bottom", fill="both", expand="yes")
    editImage = ImageDraw.Draw(myImage)

    with open(stylusTrackFile, 'r', encoding='utf-8') as infile:
        for line in infile:
            coordsArray = line.split(',')
            x = int(coordsArray[0])
            y = int(coordsArray[1])
            tkimage = ImageTk.PhotoImage(myImage)
            panel.configure(image=tkimage)
            panel.image = tkimage
            stylusXY = (x, y)
            print(stylusXY)
            editImage.point(stylusXY, 255)
            root.update_idletasks()
            root.update()

    print('Completed!')

if __name__ == '__main__':
    main()