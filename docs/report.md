# ArUco Marker Following Vehicle: report

Revised version of the final course report. The project and its results are the same. Two results that the recorded data did not support were replaced, and each number now has a source.

**Team:** five students of the German University in Cairo, including Abdelhamid Thabet
**Course:** MCTR1010, Image Processing for Mechatronics, German University in Cairo, Spring 2025

## 1. Goal

Build a closed-loop system that uses a camera as its feedback sensor: detect an ArUco marker, measure where it is, and drive the motors toward it. The same idea is used in autonomous navigation, object tracking and industrial automation.

## 2. Method

### 2.1 Hardware

A Raspberry Pi 4B processes the picture and an Arduino Uno controls the motors through an L298N driver. A Pi camera gives 640 x 480 pictures. The car steers by differential drive: the two sides run at different speeds.

![Circuit](images/circuit.jpg)

*Figure 1. Circuit design in Proteus.*

### 2.2 Marker detection

`cv2.aruco.detectMarkers` finds the marker, its ID and its four corners. The dictionary is `DICT_5X5_250`. From the corners the program calculates:

- the center of the marker, halfway between two opposite corners
- its radius, half the distance between the other two corners, which grows as the marker gets closer
- the error, which is the marker's horizontal position minus the middle of the frame, limited to -255 to 255 pixels

![Processing steps](images/processing_steps.jpg)

*Figure 2. Detected marker, grayscale, Gaussian blur and Canny edges.*

The grayscale, blur and edge pictures show how the image can be prepared. In the submitted code they were displayed only: the detector received the original frame and did its own processing.

### 2.3 Control

The Raspberry Pi sends the error to the Arduino as text at 9600 baud. The Arduino uses a proportional controller:

```
left  = limit(50 - 0.5 x error, 30, 100)
right = limit(50 + 0.5 x error, 30, 100)
```

With the marker in the center both sides run at 50 PWM and the car drives straight. The speed limits are reached at an error of 40 pixels on the slow side and 100 pixels on the fast side.

"Left" and "right" are the names used in the code.

## 3. Results

The numbers come from [system_logs.csv](../data/system_logs.csv), a 15.35 s run with 447 rows recorded with the laptop webcam version of the program. [analyse_log.py](../src/analysis/analyse_log.py) calculates them.

| Measurement | Value |
|---|---|
| Mean time per frame | 33.4 ms |
| Frame rate | 29.9 frames per second |
| Rows where the motor speeds match the control law | 447 of 447 |
| Time from an error above 50 pixels back to within 20 pixels | 2.42, 4.45, 4.18 and 1.22 s |

The time per frame is the time from one frame to the next. It includes waiting for the camera, so the processing alone may be faster.

![Error over time](images/error_over_time.png)

*Figure 3. The error during the run.*

![Motor speeds](images/motor_speeds.png)

*Figure 4. The motor speeds follow the error and stay between 30 and 100 PWM.*

![Live view](images/live_view_on_pi.png)

*Figure 5. The program on the Raspberry Pi: marker 10, error -13, 29 frames per second.*

### What the log cannot show

- **Detection rate.** The program only wrote a row when it found a marker, so every row says "Yes". 14 frame numbers inside the run are missing. The log does not say why.
- **Settling time.** The marker's own movement was not recorded, so the recovery times above mix the car's response with any movement of the marker.

## 4. Conclusion

The car followed a hand-held marker using only the camera as feedback, at about 30 frames per second. The limits seen in testing were:

- uneven lighting makes detection less reliable
- a plain black or white background works best
- after abrupt marker movements the car needs more time to settle

Next steps are a measured detection rate, better behavior in difficult light, and using the marker's size to keep a distance.

## References

These come from the first course report.

1. R. Jin et al. *DynaVIG: Monocular Vision/INS/GNSS Integrated Navigation and Object Tracking for AGV in Dynamic Scenes.* arXiv:2211.14478, 2022.
2. S. K. Panda, Y. Lee, M. K. Jawed. *Agronav: Autonomous Navigation Framework for Agricultural Robots and Vehicles using Semantic Segmentation and Semantic Line Detection.* arXiv:2304.04333, 2023.
3. A. Sampathkrishna. *ArUco Maker based localization and Node graph approach to mapping.* arXiv:2208.09355, 2022.
4. Z. Zhang, Y. Hu, G. Yu, J. Dai. *DeepTag: A General Framework for Fiducial Marker Design and Detection.* arXiv:2105.13731, 2021.
