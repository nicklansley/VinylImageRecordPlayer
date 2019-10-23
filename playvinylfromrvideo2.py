from __future__ import print_function

import struct

import cv2
import array
import wave
from tkinter import *
from PIL import Image, ImageTk, ImageDraw

def FindCentreAndBoundariesOfCurrentGroove(videoFrameImage, stylusX, stylusY):
    # Check horizontally to find the darkest part of the current vinyl track position
    # by looking up to 10 pixels either side
    stylusXasInt = int(stylusX)
    maxRightPosition = stylusXasInt
    maxLeftPosition = stylusXasInt

    rightGrooveMaxValue = 0
    for scanX in range(stylusXasInt, stylusXasInt + 15):
        currentStylusValue = int(videoFrameImage[stylusY, scanX, 1])
        if rightGrooveMaxValue < currentStylusValue:
            rightGrooveMaxValue = currentStylusValue
            maxRightPosition = scanX

    leftGrooveMaxValue = 0
    for scanX in range(stylusXasInt, stylusXasInt - 15, -1):
        currentStylusValue = int(videoFrameImage[stylusY, scanX, 1])
        if leftGrooveMaxValue < currentStylusValue:
            leftGrooveMaxValue = currentStylusValue
            maxLeftPosition = scanX

    centreX = maxLeftPosition + ((maxRightPosition - maxLeftPosition) / 2)
    return[centreX, maxLeftPosition, maxRightPosition]


def DrawAWhiteStylus(videoFrameImage, stylusX, stylusY):
    # paint a white point on the image frame  10 x 10 in size so we can see it!
    for x in range(stylusX - 5, stylusX + 5):
        for y in range(stylusY - 5, stylusY + 5):
            videoFrameImage[x, y] = [255, 255, 255]

    return videoFrameImage


def GetAudioValue(grooveArray):
    # 0 = centre of groove, 1 = left edge, 2 = right edge
    # Anecdotally from viewing the image, the groove can be up to 30 pixels wide.
    # We are using 8 bit mono audio samples, so each sample can be a multiplcation
    # of 256 / 30 = 8.533 (we'll use 8)
    grooveWidth = grooveArray[2] - grooveArray[1]
    sampleValue = 8 * grooveWidth
    sampleElement = struct.pack('>h', sampleValue)
    return sampleElement


def DrawImage(videoFrameImage, vinylRotationCount, currentFrame, grooveArray, stylusY):
    stylusX = int(grooveArray[0])
    if vinylRotationCount == 1:
        for drawX in range(grooveArray[1], grooveArray[2]):
            videoFrameImage[stylusY, drawX] = [255, 255, 255]
        videoFrameImage[stylusY, stylusX] = [0, 0, 255]
        cv2.imwrite("VinylImages/frames/frame%d.jpg" % currentFrame, videoFrameImage)
    else:
        videoFrameImageDraw = cv2.imread("VinylImages/frames/frame%d.jpg" % currentFrame)
        for drawX in range(grooveArray[1], grooveArray[2]):
            videoFrameImageDraw[stylusY, drawX] = [255, 255, 255]
        videoFrameImageDraw[stylusY, stylusX] = [0, 0, 255]
        cv2.imwrite("VinylImages/frames/frame%d.jpg" % currentFrame, videoFrameImageDraw)

# Set the stylus at an appropriate start position
stylusX = 3032
stylusY = 1923

# We must take a sample of each frame best on the movement
# of the record since the last frame. It's calculates simply
# because we can look at the pixels of two adjacent frames
vertSampleLineLength = 1855 - 1542

# innermost track position
stylusMinX = 780

# Count the number of times the video is played (one play = 1 rotation of the record)
vinylRotationCount = 0

# These variable are used to find the min and max groove widths in each rotation for reporting purposes
maxGrooveWidth = 0
minGrooveWidth = 255

# This is used as a check that the stylus is at a lower X position at the start of the
# next rotation (detects some skipping)
stylusXValueAtPreviousRotation = stylusX

# frame read fail flag
frameReadFailFlag = False

# Open the video file
video_in = cv2.VideoCapture('VinylImages/vinyl_i_love_to_boogie_marc_bolan_trex.mp4')

if video_in.isOpened():
    # Get some info on the file
    width = video_in.get(cv2.CAP_PROP_FRAME_WIDTH)  # float
    height = video_in.get(cv2.CAP_PROP_FRAME_HEIGHT)  # float
    fps = video_in.get(cv2.CAP_PROP_FPS)
    frameCount = int(video_in.get(cv2.CAP_PROP_FRAME_COUNT))
    print('Incoming Video: Width=', width, ', height=', height, ', fps=', fps, ', framecount=', frameCount)

    # Open an output WAV audio file with a framerate that is calculated from the number of
    # samples taken from each frame multiplied by the number of frames.
    outgoingAudio = 'AudioOutputFile/vinyl_i_love_to_boogie_marc_bolan_trex.wav'
    f = wave.open(outgoingAudio, 'w')
    f.setnchannels(1) # mono
    f.setsampwidth(1) # 8-bits per sample (256 levels)
    f.setframerate(int(frameCount * 0.75 * vertSampleLineLength))

    while stylusX > stylusMinX:
        # remind the video to beginning
        video_in.set(cv2.CAP_PROP_POS_FRAMES, 0)

        vinylRotationCount += 1

        # Check that stylus is travelling OK at the start of the video sequence
        if stylusX > stylusXValueAtPreviousRotation:
            print("Rotation", vinylRotationCount, "  WARNING! STYLUS MAY HAVE JUMPED BACKWARDS! Was:", stylusXValueAtPreviousRotation, " - Now: ", stylusX, "   Groove width - Min:", minGrooveWidth, " Max:" , maxGrooveWidth)
        else:
            print("Rotation", vinylRotationCount, "  Stylus travel is consistent! Was:", stylusXValueAtPreviousRotation, " - Now: ", stylusX, "   Groove width - Min:", minGrooveWidth, " Max:" , maxGrooveWidth)
        stylusXValueAtPreviousRotation = stylusX

        #Reset the groove width variables for the next rotation
        maxGrooveWidth = 0
        minGrooveWidth = 255



        # Process the file frame by frame
        for currentFrame in range(0, frameCount):
            success, videoFrameImage = video_in.read()
            if success:
                videoFrameImageDraw = videoFrameImage
                stylusXAtStartOfFrame = 0
                for verticalTrackY in range(stylusY, stylusY - vertSampleLineLength, -1):
                    grooveArray = FindCentreAndBoundariesOfCurrentGroove(videoFrameImage, stylusX, verticalTrackY)
                    # DrawImage(videoFrameImage, vinylRotationCount, currentFrame, grooveArray, verticalTrackY)
                    # Record the first X-position of the stylus in the frame as we will need to position it here
                    # to start the next frame:
                    if verticalTrackY == stylusY:
                        stylusXAtStartOfFrame = grooveArray[0]

                    if maxGrooveWidth < grooveArray[2] - grooveArray[1]:
                        maxGrooveWidth =  grooveArray[2] - grooveArray[1]

                    if minGrooveWidth > grooveArray[2] - grooveArray[1]:
                        minGrooveWidth = grooveArray[2] - grooveArray[1]

                    audioValue = GetAudioValue(grooveArray)
                    f.writeframesraw(audioValue)
                    stylusX = grooveArray[0]

                # print some ongoing stats
                #print("Rotations: ", vinylRotationCount, "  frameNumber: ", currentFrame, "  current stylus position:", stylusX, " groove from ", grooveArray[1], "to", grooveArray[2], " width: " ,grooveArray[2] - grooveArray[1])

                # cv2.imwrite("VinylImages/test%d.jpg" % currentFrame, videoFrameImageDraw)
                stylusX = stylusXAtStartOfFrame
            else:
                print('Failed to read frame', currentFrame)


    # Close the audio file
    f.close()

    # Close the video file
    video_in.release()
else:
    print("Video file would not open")

print("Completed")