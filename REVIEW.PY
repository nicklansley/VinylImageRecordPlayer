r"""
REVIEW OF VinylImageRecordPlayer
================================

Read this review:          python3 REVIEW.PY
Hear what the video holds: python3 REVIEW.PY VinylImages/vinyl_i_love_to_boogie_marc_bolan_trex.mp4 decoded.wav
                           (needs numpy, scipy and opencv-python; took 4.5 minutes on this Mac)


1. VERDICT
----------
The idea works, and your T. Rex video does contain music. The decoder at the bottom of this file
gets 141 seconds of it: a quiet intro, then clear drum hits and bass notes. It is low-fidelity:
good below about 300 Hz, weak from 300 to 600 Hz, and nothing useful above that. Expect the
rhythm section through a wall, not vocals.

  * T. Rex video     Partly recoverable. The treble is not in this recording, whatever the code.
  * New Order GIF    Not recoverable. The image is about ten times too small.
  * 78rpm record     Not reviewed. No 78rpm image is in the project. Humanoid_Slam.png, which
                     processslamrecord.sh needs, is missing too.

You were closer than you thought. playvinylfromrvideo2.py measured real music on several of the
turns I checked, then lost it while writing the WAV file.


2. HOW I KNOW IT IS MUSIC AND NOT NOISE
---------------------------------------
I followed each groove line to a fraction of a pixel in all 377 frames, worked out how far the
record turned between frames, and averaged the roughly 14 views of each piece of groove.

  * Even and odd frames were decoded separately and compared. Only real groove shape can agree
    (1.0 = identical, 0 = unrelated):

          60- 150 Hz   0.95
         150- 300 Hz   0.77
         300- 600 Hz   0.39
         600-1000 Hz   0.08
        1000-2000 Hz   0.02

  * The end of each groove line matches the start of the next line inwards (0.39), as a spiral
    must. In an earlier pass the match was 0.35 for the next line inwards and under 0.08 for the
    same line or the other lines within two either side.
  * The beat repeats every 0.68 s, in both halves of the side. One turn takes 1.333 s, so this is
    not an effect of the rotation.
  * The groove radius from the length of one turn (7800 px) agrees with the radius from the
    curvature of the lines (7759 px).

Not checked: I have not listened to the result or compared it with the commercial recording.
Experiment 1 does that.


3. WHAT STOPPED THE VIDEO PLAYERS
---------------------------------
playvinylfromrvideo2.py (the best of the series)

  a) The WAV format is wrong. setsampwidth(1) promises one byte per sample, but
     struct.pack('>h', ...) writes two, and the first is always 0. Every other sample is
     therefore a full-scale negative spike, and each turn lasts 2.67 s instead of 1.33 s.
     This alone would hide the music.
  b) Each stretch of groove is played about 2.5 times. The code reads 313 rows per frame, but the
     record moves only about 127 (85 to 177, because the speed varies). The movement must be
     measured for every pair of frames; a constant will not do.
  c) It skips turns. In the 42 passes I logged, the stylus crossed about 58 turns of groove, so it
     missed about one in four. The "travel is consistent" message only notices outward jumps, but
     the skips are inward: steps of 45-50 px where one turn is about 23 px.
  d) It mixes two turns. "Groove width" is the gap between two neighbouring bright lines, and each
     line belongs to a different turn. The result is one turn minus the next, 1.33 s apart. On
     louder turns it matched one line at up to +0.65 and its neighbour at -0.56, where a perfect
     difference would score about 0.71 each way. So the music was there, with an echo.
     On a mono, side-to-side cut the groove keeps its width: the music is in the POSITION of one
     line, after its smooth curve is removed.
  e) Whole pixels are too coarse. The groove moves only about 0.64 px (6 microns) on average
     (rms). Rounding to whole pixels adds about 0.29 px of noise.

playvinylfromvideo3.py (mostly a step back)

  * The fixed "< 128" brightness test follows the lighting, which changes across the picture.
    Its match with the music was weaker, at most about 0.37 on the turns I checked.
  * Writing each frame's samples backwards is wrong. Moving UP the picture is forwards in time,
    so version 2 had the right order.
  * It keeps faults (a), (b) and (c).

playvinylfromvideo.py

  * It makes a marked-up video, not audio, and saves it to a Windows path (C:\Users\nick\...).
  * Looking for the darkest pixel within 10 px either side lets it hop between grooves.


4. THE SPIRAL FOLLOWERS
-----------------------
The tracking idea is sound. On spiral_noisy_blurry_scratches.png, followthespiral4_nodisplay.py
followed 8.6 turns where 8 to 9 exist, so it stayed on the groove despite the scratches.
It cannot lead to audio as it stands, for these reasons:

  * No script in this series turns the track into sound. The output is a list of coordinates.
  * The coordinates are whole pixels, with the rounding problem in 3(e).
  * smooththespiral.py removes the music. UnivariateSpline's default setting lets the curve miss
    the points by up to 1 px rms, which is more than the whole 0.64 px wiggle seen in the video.
    A smooth spline is the right tool for finding the groove's PATH. The audio is the difference
    between the exact position and that path, which is the part being thrown away.
  * The test spirals are plain, with no sound in them, so they can test tracking but not playback.
  * playtherecord1.py stops at once: the New Order GIF has mode "P" and the script needs "L". Its
    stop box reaches x=7986, but the GIF is 3160 px wide, so it was set up for a larger image.
  * followthespiral4.py reads the stop box as x1 x2 y1 y2, but the no-display version and the
    shell scripts use x1 y1 x2 y2. The shell script's values would give it a box it can never enter.
  * The spline is refitted to the whole history at every pixel, so long tracks get very slow. The
    comment says it uses the last 5 points.
  * The estimate step treats X and Y differently (estimateXY for X, imageObserveXY for Y). This
    looks like a typing slip.
  * StylusTrackFiles and AudioOutputFile are not in the project, so a fresh copy fails when it
    opens its output. The Dockerfile starts a script that needs a display.


5. THE REAL LIMITS
------------------
Pixel size. The music moves the groove by microns, so this decides everything:

      image                         microns per pixel    typical wiggle in pixels
      New Order GIF (3160 px)              55                  0.11
      T. Rex video                          9 (estimated)      0.64
      Flatbed scan at 4800 dpi              5.3 (nominal)      1.1

  (This applies the T. Rex wiggle of about 6 microns to all three; other records will differ.)
  The New Order GIF has only about 3 px from one groove to the next. No code can restore that
  detail. Your screenshots show a 4800 dpi scan, which would be about 33,000 px across, so the
  original file may be usable even though the GIF is not.

Motion blur. This is the likeliest reason the video has no treble. The record moves about 127 px
  per frame, which smears fine wiggles along the groove. The frames where it moved fastest lose
  the high notes first: response halves near 370 Hz in the fast frames and near 490 Hz in the slow
  ones. Video compression may add to this; I could not separate the two.

Sampling is NOT the problem. There are about 36,000 px of groove per second of music, enough for
  the whole audible range. A sharper picture of the same size could hold much more.

Stereo. A picture from above shows side-to-side movement, which is the mono sum. The up-and-down
  part, which carries the stereo difference, is mostly lost.

Others have done this. Ofer Springer played records from flatbed scans in 2002, roughly and at
  up to 2400 dpi. IRENE (Haber and Fadeyev, Berkeley Lab) and VisualAudio (Stotzer and others)
  recover good audio from 78s, using microscope-grade imaging or large photographs on film.


6. WHAT TO TRY NEXT, IN ORDER
-----------------------------
1. Listen to what you already have.
   Run the decoder below on the video. Then low-pass a normal copy of the song at 600 Hz and play
   the two together.
   Success: the drum hits line up all the way through.
   If they do not, my reading of the evidence in section 2 is wrong and needs another look.

2. Build a test record with a known answer.
   Draw a spiral whose radius wiggles with a sound you choose, such as a 200 Hz tone and then
   speech. Use a 1 px rms wiggle, then add blur, noise and scratches one at a time.
   Success: the recovered sound matches the original. This tests the code without a camera, and
   shows how much blur and noise it can stand.

3. Photograph the T. Rex single in still steps. This is the most promising experiment.
   Fix the camera above the record at the same magnification or closer. Turn the record a few
   degrees, let it stop, take a RAW photo, and repeat for a full turn with at least half of each
   photo overlapping the last. Keep the light fixed and off to one side, clear of the label glare.
   Success: even/odd agreement above 0.5 beyond 1000 Hz. That would confirm blur was the limit.

4. If you prefer video, use a much faster shutter.
   At the same turning speed and magnification, keeping 3000 Hz needs about 1/1400 s, and 5000 Hz
   about 1/2300 s. Use bright light, lock focus and exposure, and turn the record more slowly.
   Success: the same test as experiment 3.

5. Go back to the original 4800 dpi New Order scan.
   Crop a small piece at full size, with no resizing and no GIF. Check that single groove lines
   are sharp and that their wiggle is visible. If so, scan the record again at several rotations,
   because the scanner's fixed light shows the groove walls well only at some angles.
   Stop here if the lines are blurred: the scanner's true sharpness is often below its stated dpi.

6. Then try the 78.
   It should be the easiest record: the cut is mono and side to side, the groove is wide, and the
   high speed stretches each sound over more groove. Aim for 10 microns per pixel or finer, using
   whichever of experiments 3 to 5 worked best.

For the code, build on playvinylfromrvideo2.py and drop the pixel-by-pixel spiral walk. For still
images, unwrap the disc around its centre so the grooves become nearly straight lines, then follow
each line to a fraction of a pixel. The decoder below does the same job on the video frames.
Its settings are measured from this one video, so other footage will need new ones.
"""
import sys
import wave

try:
    import numpy as np
except ImportError:
    np = None       # the review can still be read without numpy

# Geometry measured from vinyl_i_love_to_boogie_marc_bolan_trex.mp4. Another video needs new values.
firstGrooveX, lastGrooveX = 700, 3120      # columns holding music at the start row
radiusSlope, radiusOffset = 0.0001215, 0.7753   # groove radius / mean radius = offset + slope * x
revolutionPixels = 49010                   # length of one turn at the mean radius
revolutionSeconds = 60 / 45
edgeRows = 60                              # rows ignored at the top and bottom of each frame
outputRate = 16000


def HighBand(tracks):
    from scipy.ndimage import gaussian_filter1d
    return np.clip(gaussian_filter1d(tracks, 1.5, axis=0) - gaussian_filter1d(tracks, 12, axis=0), -1, 1)


def TrackFrame(green):
    # Follow every bright groove line up and down from the middle row. The result is the
    # sub-pixel X position of each groove on each row: array [row, groove].
    import cv2
    from scipy.ndimage import gaussian_filter1d
    from scipy.signal import find_peaks
    image = cv2.GaussianBlur(green.astype(np.float32), (0, 0), 1.0)
    image -= cv2.GaussianBlur(image, (0, 0), 14)
    image /= np.sqrt(cv2.GaussianBlur(image * image, (0, 0), 14)) + 2
    height, width = image.shape
    middle = height // 2
    profile = gaussian_filter1d(image[middle - 3:middle + 4].mean(0), 1.5)
    start = find_peaks(profile[firstGrooveX:lastGrooveX], distance=12, prominence=.5)[0] + firstGrooveX
    window = np.arange(-6, 7)
    tracks = np.zeros((height, len(start)))
    for step in (1, -1):
        centre, slope, y = start.astype(float), np.zeros(len(start)), middle
        while 0 <= y < height:
            predicted = centre + slope
            nearest = np.clip(np.round(predicted).astype(int), 6, width - 7)
            columns = nearest[:, None] + window
            weight = image[y, columns]
            weight = (weight - weight.min(1, keepdims=True)) ** 3
            weight = weight * np.exp(-.5 * ((columns - predicted[:, None]) / 4) ** 2)
            newCentre = (weight * columns).sum(1) / (weight.sum(1) + 1e-6)
            slope = .9 * slope + .1 * (newCentre - centre)
            centre = newCentre
            tracks[y] = centre
            y += step
    return tracks


def LabelGrooves(allTracks):
    # Give each groove the same number in every frame, allowing for sideways camera/record drift.
    middle = allTracks[0].shape[0] // 2
    last = dict(enumerate(allTracks[0][middle]))
    labels, nextLabel = [np.arange(len(last))], len(last)
    for tracks in allTracks[1:]:
        x = tracks[middle]
        keys, lastX = np.array(list(last)), np.array(list(last.values()))
        shifts = np.arange(-10, 10.1, .5)
        score = [np.exp(-.5 * (np.abs(x[None] - (lastX + s)[:, None]).min(1) / 2) ** 2).sum() for s in shifts]
        distance = np.abs(x[None] - (lastX + shifts[int(np.argmax(score))])[:, None])
        expected = lastX + shifts[int(np.argmax(score))]
        label, current = np.full(len(x), -1), {}
        for row, key in enumerate(keys):
            column = distance[row].argmin()
            if distance[row, column] < 8 and distance[:, column].argmin() == row:
                label[column] = key
                current[key] = x[column]
            else:
                current[key] = expected[row]
        for column in np.where(label < 0)[0]:
            if min(abs(np.array(list(current.values())) - x[column])) > 12:
                label[column] = nextLabel
                current[nextLabel] = x[column]
                nextLabel += 1
        last = {k: v for k, v in current.items() if firstGrooveX - 50 < v < lastGrooveX + 30}
        labels.append(label)
    return labels


def GetWiggles(allTracks, labels):
    # Remove the smooth curve of the groove, then whatever stays fixed to the camera (light, lens).
    # Rows are flipped so that time runs forwards. Grooves are ordered outer to inner = playing order.
    from scipy.ndimage import gaussian_filter1d
    height = allTracks[0].shape[0]
    y = (np.arange(height) - height // 2) / 1000
    poly = np.polynomial.polynomial
    frames, seen, position = [], {}, {}
    for tracks, label in zip(allTracks, labels):
        wiggle = tracks - poly.polyval(y, poly.polyfit(y, tracks, 4)).T
        wiggle = wiggle - gaussian_filter1d(wiggle, 150, axis=0)
        frame = {}
        for column, key in enumerate(label):
            if key >= 0 and wiggle[100:-100, column].std() < 3:
                frame[key] = np.clip(wiggle[:, column], -3, 3)
                seen.setdefault(key, []).append(frame[key])
                position.setdefault(key, []).append(tracks[height // 2, column])
        frames.append(frame)
    fixed = {k: np.mean(v, 0) for k, v in seen.items() if len(v) > 100}
    order = sorted(fixed, key=lambda k: -np.mean(position[k]))
    gain = radiusOffset + radiusSlope * np.array([np.mean(position[k]) for k in order])
    result = []
    for frame in frames:
        rows = [g for g, k in enumerate(order) if k in frame]
        result.append((np.array(rows), np.stack([(frame[order[g]] - fixed[order[g]])[::-1] for g in rows], 1)))
    return result, gain


def MeasureShift(first, second, gain):
    # How many pixels did the record turn between two frames? Compare all grooves together.
    common, a, b = np.intersect1d(first[0], second[0], return_indices=True)
    before, after = HighBand(first[1][:, a]), HighBand(second[1][:, b])
    height, shifts = before.shape[0], np.arange(30, 260)
    found, score = [], []
    for middle in range(height - 1700, height - 150, 150):
        rows = np.arange(middle - 150, middle + 150)[:, None]
        piece = before[rows[:, 0]]
        result = []
        for shift in shifts:
            other = rows - np.round(shift * gain[common]).astype(int)
            valid = other >= 0
            match = after[np.maximum(other, 0), np.arange(len(common))] * valid
            result.append((piece * match).sum() / np.sqrt(((piece * valid) ** 2).sum() * (match ** 2).sum() + 1e-9))
        found.append(shifts[int(np.argmax(result))])
        score.append(max(max(result), .01))
    typical = np.median(found)
    return np.average(np.clip(found, typical - 6, typical + 6), weights=score)


def AddFrame(total, count, grooves, start, wiggle, gain):
    first = start * gain[grooves] + 200
    whole = np.floor(first).astype(int)
    for n, g in enumerate(grooves):
        values = wiggle[edgeRows:-edgeRows, n]
        for offset, share in ((0, 1 - first[n] + whole[n]), (1, first[n] - whole[n])):
            begin = whole[n] + edgeRows + offset
            total[g, begin:begin + len(values)] += share * values
            count[g, begin:begin + len(values)] += share


def AlignFrames(frames, gain, starts, length):
    # Fine-tune where each frame sits by matching it to the average of the frames before it.
    starts, drift = starts.copy(), 0
    total, count = np.zeros((len(gain), length)), np.zeros((len(gain), length))
    shifts = np.arange(-6, 7)
    for i, (grooves, wiggle) in enumerate(frames):
        band = HighBand(wiggle)
        starts[i] += drift
        if i:
            rows, score = np.arange(edgeRows, len(band) - edgeRows)[:, None], []
            for shift in shifts:
                index = np.round((starts[i] + shift) * gain[grooves] + 200).astype(int) + rows
                seen = count[grooves, index]
                mean = np.where(seen > .9, total[grooves, index] / np.maximum(seen, .9), 0)
                part = band[rows[:, 0]] * (seen > .9)
                score.append((mean * part).sum() / np.sqrt((mean ** 2).sum() * (part ** 2).sum() + 1e-9))
            best = shifts[int(np.argmax(score))]
            starts[i] += best
            drift += best
        AddFrame(total, count, grooves, starts[i], band, gain)
    return starts


def Unroll(average, count, gain):
    # One turn per groove, each starting where the previous one ended.
    samples = int(outputRate * revolutionSeconds)
    angle = np.arange(samples) / samples * revolutionPixels + 1500
    turns = []
    for g in range(len(gain)):
        place, pixels = angle * gain[g] + 200, np.arange(average.shape[1])
        turn = np.interp(place, pixels, average[g])
        turn[np.interp(place, pixels, count[g]) < 1] = 0
        turns.append(turn)
    return np.concatenate(turns)


def Decode(videoFile, wavFile):
    import cv2
    from scipy.signal import butter, csd, sosfiltfilt, welch
    video, allTracks = cv2.VideoCapture(videoFile), []
    while True:
        success, image = video.read()
        if not success:
            break
        allTracks.append(TrackFrame(image[:, :, 1]))
        if len(allTracks) % 50 == 0:
            print("Tracked", len(allTracks), "frames")
    frames, gain = GetWiggles(allTracks, LabelGrooves(allTracks))
    print("Grooves followed:", len(gain))
    moves = [MeasureShift(a, b, gain) for a, b in zip(frames, frames[1:])]
    starts = np.r_[0, np.cumsum(moves)]
    length = int(starts[-1] * 1.25) + 3 * len(allTracks[0]) + 800
    starts = AlignFrames(frames, gain, starts, length)
    print("Record moved %.0f px over the video; one turn is %d px" % (starts[-1], revolutionPixels))

    halves = []
    for parity in (0, 1):
        total, count = np.zeros((len(gain), length)), np.zeros((len(gain), length))
        for i in range(parity, len(frames), 2):
            AddFrame(total, count, *frames[i][:1], starts[i], frames[i][1], gain)
        halves.append((total, count))
    count = halves[0][1] + halves[1][1]
    both = Unroll((halves[0][0] + halves[1][0]) / np.maximum(count, .5), count, gain)

    # Even and odd frames are separate looks at the same groove: only real groove shape can agree.
    odd, even = [Unroll(t / np.maximum(c, .5), np.minimum(halves[0][1], halves[1][1]) * 2, gain) for t, c in halves]
    freq, cross = csd(odd, even, outputRate, nperseg=1024)
    agree = cross.real / np.sqrt(welch(odd, outputRate, nperseg=1024)[1] * welch(even, outputRate, nperseg=1024)[1])
    for low, high in ((60, 150), (150, 300), (300, 600), (600, 1000), (1000, 2000), (2000, 4000)):
        print("%5d-%4d Hz  even/odd agreement %.2f" % (low, high, agree[(freq >= low) & (freq < high)].mean()))

    audio = sosfiltfilt(butter(4, [50, 700], "band", fs=outputRate, output="sos"), both)
    audio = np.clip(audio / np.percentile(abs(audio), 99.8) * .8, -1, 1)
    with wave.open(wavFile, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(outputRate)
        f.writeframes((audio * 32767).astype("<i2").tobytes())
    print("Wrote %.1f seconds to %s" % (len(audio) / outputRate, wavFile))


if __name__ == '__main__':
    if len(sys.argv) == 3:
        Decode(sys.argv[1], sys.argv[2])
    else:
        print(__doc__)
