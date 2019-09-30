<<<<<<< Updated upstream
from scipy.interpolate import UnivariateSpline
import numpy
import sys



def main():
    originalStylusTrackFile = sys.argv[1]
    smoothedStylusTrackFile = sys.argv[2]

    indexArray = []
    xArray = []
    yArray = []
    indexCounter = 0

    print("Smoothing the spiral!")

    with open(originalStylusTrackFile, 'r', encoding='utf-8') as infile:
        for line in infile:
            coordsArray = line.split(',')
            x = int(coordsArray[0])
            y = int(coordsArray[1])
            xArray.append(x)
            yArray.append(y)
            indexArray.append(indexCounter)
            indexCounter += 1
            if indexCounter % 1000 == 0:
                print(" ----- Reading data points", indexCounter)

    splX = UnivariateSpline(indexArray, xArray)
    splY = UnivariateSpline(indexArray, yArray)

    with open(smoothedStylusTrackFile, 'w') as outfile:
        for playCounter in range(indexCounter):
            estimatedX = int(round(numpy.min(splX(playCounter))))
            estimatedY = int(round(numpy.min(splY(playCounter))))

            outfile.write(str(estimatedX) + "," + str(estimatedY) + "\n")
            if playCounter % 1000 == 0:
                print(" ----- Writing data points", playCounter)

    print('Completed!')

if __name__ == '__main__':
=======
from scipy.interpolate import UnivariateSpline
import numpy

originalStylusTrackFile = "/mnt/c/Users/nick/OneDrive/Documents/IdeaProjects/VinylImageRecordPlayer/StylusTrackFiles/spiral_noisy_blurry_scratches.csv"
smoothedStylusTrackFile = "/mnt/c/Users/nick/OneDrive/Documents/IdeaProjects/VinylImageRecordPlayer/StylusTrackFiles/spiral_noisy_blurry_scratches_smoothed.csv"



def main():
    indexArray = []
    xArray = []
    yArray = []
    indexCounter = 0

    print("Smoothing the spiral!")

    with open(originalStylusTrackFile, 'r', encoding='utf-8') as infile:
        for line in infile:
            coordsArray = line.split(',')
            x = int(coordsArray[0])
            y = int(coordsArray[1])
            xArray.append(x)
            yArray.append(y)
            indexArray.append(indexCounter)
            indexCounter += 1
            if indexCounter % 100 == 0:
                print(" ----- Reading data points", indexCounter)

    splX = UnivariateSpline(indexArray, xArray)
    splY = UnivariateSpline(indexArray, yArray)

    with open(smoothedStylusTrackFile, 'w') as outfile:
        for playCounter in range(indexCounter):
            estimatedX = int(round(numpy.min(splX(playCounter))))
            estimatedY = int(round(numpy.min(splY(playCounter))))

            outfile.write(str(estimatedX) + "," + str(estimatedY) + "\n")
            if playCounter % 100 == 0:
                print(" ----- Writing data points", playCounter)

    print('Completed!')

if __name__ == '__main__':
>>>>>>> Stashed changes
    main()