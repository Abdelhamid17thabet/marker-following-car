# Changes

This is a clean copy of a university project. The original submissions and their history stay in the team's private repository.

## Code

`src` is a cleaned version of the final program.

| Change | Why |
|---|---|
| The Arduino stops the motors after 0.5 s without a message | The Raspberry Pi sends nothing when it does not see the marker, so the car kept driving at its last speeds |
| Works with old and new OpenCV | `Dictionary_get` and `DetectorParameters_create` were removed in OpenCV 4.7 |
| Frames without a marker are logged too | The old log only held frames with a marker, so its detection rate was always 100% |
| With several markers in view, the largest one is followed | The old code followed whichever came last in the list |
| The detector receives the grayscale picture | The picture was converted to grayscale and then not used |
| Camera, serial port, window and log are command options | They were fixed in the code, and the laptop and Raspberry Pi versions were separate files |

The control law, pins, speeds and baud rate are the same.

**Checked:** the unit tests pass, the sketch compiles for the Arduino Uno, and in a PC simulation it gives the same speeds as the original for all 447 logged errors and stops when the messages stop.
**Not checked:** the new Python program has not been run with a camera, and nothing in `src` has been run on the car.

## Report

| Original | Revised |
|---|---|
| "100% detection accuracy" | Removed. The log only contains frames with a marker |
| "Average settling time was 0.02 seconds" | Replaced with the recovery times in the log: 1.2 to 4.5 s |
| Preprocessing described as part of the detection | Described as display only, as in the code |
