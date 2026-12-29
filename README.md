# ArUco Marker Following Vehicle

A small car that finds an ArUco marker with its camera and steers to keep it in the center of the picture.

![The car following a hand-held marker](docs/images/car_following_marker.gif)

University project for *Image Processing for Mechatronics* (MCTR1010), German University in Cairo, Spring 2025.

## How it works

```mermaid
flowchart LR
    A[Pi camera<br>640 x 480] --> B[Raspberry Pi<br>OpenCV finds the marker]
    B -->|error in pixels<br>serial, 9600 baud| C[Arduino Uno<br>P controller]
    C -->|PWM| D[H-bridge driver]
    D --> E[Left and right motors]
    E -.->|the car turns, the picture changes| A
```

1. The Raspberry Pi reads a frame and looks for a 5x5 ArUco marker.
2. It measures how far the marker is from the middle of the frame, limited to -255 to 255 pixels.
3. The Arduino turns that error into two motor speeds: `50 - 0.5 x error` on the left and `50 + 0.5 x error` on the right, both kept between 30 and 100 PWM.
4. If no error arrives for half a second, the motors stop.

| What the camera program shows | Preprocessing steps shown in the report |
|---|---|
| ![Marker outline, ID and error](docs/images/camera_view.gif) | ![Detected marker, grayscale, blurred, edges](docs/images/processing_steps.jpg) |

## Results

| Measurement | Value | Source |
|---|---|---|
| Time per frame | 33.4 ms on average | [system_logs.csv](data/system_logs.csv), 447 rows |
| Frame rate | 29.9 frames per second in the log, 29 shown on the Raspberry Pi | the log and a [screenshot from the Pi](docs/images/live_view_on_pi.png) |
| Motor speeds that match the control law | 447 of 447 rows | recalculated from the log |
| Time from an error above 50 pixels back to within 20 pixels | 2.4, 4.5, 4.2 and 1.2 s | the four cases in the log |

The log is one 15 s run recorded with the laptop webcam version of the program. It only contains frames where a marker was found, so it cannot give a detection rate. The new program also records the frames without a marker, so a detection rate can be measured next time.

You can check every number:

```
python src/analysis/analyse_log.py data/system_logs.csv
```

| Error over time | Motor speeds over time |
|---|---|
| ![Error](docs/images/error_over_time.png) | ![Motor speeds](docs/images/motor_speeds.png) |

## Hardware

| Part | Job |
|---|---|
| Raspberry Pi 4B | Reads the camera and finds the marker |
| Raspberry Pi camera, 640 x 480 | Looks ahead of the car |
| Arduino Uno | Receives the error and controls the motors |
| L298N H-bridge driver | Powers the motors |
| 4 DC motors | Two sides, steered by their speed difference |

| Circuit | CAD model |
|---|---|
| ![Circuit](docs/images/circuit.jpg) | ![CAD model](docs/images/cad_model.jpg) |

| Arduino pin | Connected to |
|---|---|
| 5, 6 | Left motor direction |
| 9, 10 | Right motor direction |
| 3, 11 | Left and right enable (PWM) |

## Run it

1. Upload [motor_controller.ino](src/arduino/motor_controller/motor_controller.ino) to the Arduino Uno.
2. Install the Python packages: `pip install -r requirements.txt`
3. On the car: `python src/raspberry_pi/marker_follower.py --port /dev/ttyACM0`

To try the detection on a laptop without the car:

```
python src/raspberry_pi/marker_follower.py --camera 0 --no-serial
```

Use any marker from the `DICT_5X5_250` set. Add `--log run.csv` to record a run and `--show-steps` to see the preprocessing pictures. Run the tests with `python -m unittest discover tests`.

## What is in this repository

| Folder | Content |
|---|---|
| [src](src) | The cleaned program for the Raspberry Pi, the Arduino and the log analysis |
| [docs](docs) | The revised [report](docs/report.md) and the pictures |
| [data](data) | The recorded log |
| [tests](tests) | Tests for the control law and for the numbers above |

The changes to the original code and report are listed in [CHANGES.md](CHANGES.md).

## Limits

- Detection depends on even lighting and works best with a plain background.
- The car steers but does not measure distance, so it does not stop in front of the marker.
- The cleaned program in `src` was checked with the recorded log and a simulated Arduino. It has not been run on the car yet. The version that ran on the car is in the team's private repository.

## Team

Built by a team of five students at the German University in Cairo. This copy is published by Abdelhamid Thabet, one of the five. The other names will be added when each member agrees.

## License

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

This project is under the [MIT License](LICENSE), with the agreement of the whole team.
