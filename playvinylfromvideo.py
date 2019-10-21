from __future__ import print_function
import cv2
import array
import wave
from tkinter import *
from PIL import Image, ImageTk, ImageDraw


# Set the stylus at an appropriate start position
stylusX = 3080
stylusY = 1100

# innermost track position
stylusMinX = 780

# Count the number of times the video is played (one play = 1 rotation of the record)
vinylRotationCount = 0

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

    # Define the codec and create VideoWriter object.The output is stored in 'outpy.avi' file.
    # Define the fps to be equal to 10. Also frame size is passed.
    video_out = cv2.VideoWriter('C:\\Users\\nick\\Downloads\\outpy.avi', cv2.VideoWriter_fourcc('M', 'J', 'P', 'G'), int(fps), (int(width), int(height)))

    while stylusX > stylusMinX:
        # remind the video to beginning
        video_in.set(cv2.CAP_PROP_POS_FRAMES, 0)
        vinylRotationCount += 1

        # Check that stylus is travelling OK
        print("Rotations: ", vinylRotationCount)
        if stylusX > stylusXValueAtPreviousRotation:
            print("WARNING! STYLUS MAY HAVE JUMPED BACKWARDS! Was:", stylusXValueAtPreviousRotation, " - Now: ", stylusX)
        else:
            print("Stylus travel is consistent! Was:", stylusXValueAtPreviousRotation, " - Now: ", stylusX)
        stylusXValueAtPreviousRotation = stylusX

        # Process the file frame by frame
        for currentFrame in range(0, frameCount):
            success, videoFrameImage = video_in.read()
            if success:
                # Check horizontally to find the darkest part of the current vinyl track position
                # by looking up to 10 pixels either side
                stylusValueAtMinimumRGB = 255
                stylusXAtMinimumRGB = stylusX

                scannedValues = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
                scannedXPosition = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
                for scanX in range(0, 20):
                    # Find the current summed RGB value of the current position:
                    scannedXPosition[scanX] = stylusX + scanX - 10
                    scannedValues[scanX]  = int(videoFrameImage[stylusY, scannedXPosition[scanX], 1])

                 # Set the new StylusX position:
                stylusX = stylusXAtMinimumRGB
                # print(scannedXPosition, scannedValues)

                # Find the darkest pixel within the same groove (so extremes might be in the next groove!)
                for scanX in range(0, 20):
                    lowestPosition = scannedValues.index(min(scannedValues))
                    stylusX = scannedXPosition[lowestPosition]

            else:
                print('Failed to read frame', currentFrame)
                frameReadFailFlag = True

            if not frameReadFailFlag:
                # paint a white point on the image frame  10 x 10 in size so we can see it!
                for x in range (stylusX - 10, stylusX + 10):
                    for y in range(stylusY - 10, stylusY + 10):
                        videoFrameImage[y, x] = [255, 255, 255]

                # Write the frame to the new video file
                video_out.write(videoFrameImage)

                # print some ongoing stats
                # print("Rotations: ", vinylRotationCount, "  frameNumber: ", currentFrame, "  current stylus position:", stylusX)

    # Close the video files
    video_in.release()
    video_out.release()
else:
    print("Video file would not open")

print("Completed")