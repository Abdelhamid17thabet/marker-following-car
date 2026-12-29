"""Finds an ArUco marker in the camera picture and sends its horizontal error to the Arduino.

On the car:        python marker_follower.py --port /dev/ttyACM0
On a laptop:       python marker_follower.py --camera 0 --no-serial
Record a log:      python marker_follower.py --log run.csv
"""
import argparse
import csv
import math
import time

import cv2

from control import motor_speeds, pixel_error

FRAME_SIZE = (640, 480)


def make_detector():
    """Returns a detect(gray) function that works with OpenCV before and after 4.7."""
    aruco = cv2.aruco
    if hasattr(aruco, "ArucoDetector"):
        detector = aruco.ArucoDetector(
            aruco.getPredefinedDictionary(aruco.DICT_5X5_250), aruco.DetectorParameters())
        return detector.detectMarkers
    dictionary = aruco.Dictionary_get(aruco.DICT_5X5_250)
    parameters = aruco.DetectorParameters_create()
    return lambda gray: aruco.detectMarkers(gray, dictionary, parameters=parameters)


class PiCamera:
    def __init__(self):
        from picamera2 import Picamera2  # only available on the Raspberry Pi
        self.camera = Picamera2()
        self.camera.configure(self.camera.create_video_configuration(main={"size": FRAME_SIZE}))
        self.camera.start()

    def read(self):
        frame = self.camera.capture_array()
        if frame.shape[2] == 4:
            frame = cv2.cvtColor(frame, cv2.COLOR_RGBA2BGR)
        return frame

    def close(self):
        self.camera.stop()


class Webcam:
    def __init__(self, index):
        self.camera = cv2.VideoCapture(index)

    def read(self):
        ok, frame = self.camera.read()
        return frame if ok else None

    def close(self):
        self.camera.release()


def largest_marker(corners, ids):
    """The marker that looks biggest, so a second marker in the background is ignored."""
    best = None
    for points, marker_id in zip(corners, ids.flatten()):
        top_left, top_right, bottom_right, bottom_left = points.reshape((4, 2))
        radius = math.dist(top_right, bottom_left) / 2
        if best is None or radius > best["radius"]:
            best = {
                "id": int(marker_id),
                "radius": radius,
                "x": (top_left[0] + bottom_right[0]) / 2,
                "outline": points.reshape((4, 2)).astype(int),
            }
    return best


def draw(frame, marker, error, fps):
    def text(message, position, colour=(0, 0, 0)):
        cv2.putText(frame, message, position, cv2.FONT_HERSHEY_SIMPLEX, 0.5, colour, 2)

    text(f"FPS: {fps:.0f}", (10, 45))
    if marker is None:
        text("No marker", (10, 30))
        return
    text(f"Error = {error}", (10, 30))
    cv2.polylines(frame, [marker["outline"]], True, (0, 255, 0), 2)
    x, y = (int(v) for v in marker["outline"][0])
    text(f"ID {marker['id']}, radius {marker['radius']:.0f} px", (x, max(15, y - 10)), (255, 0, 0))


def show_steps(gray):
    """The preprocessing pictures used in the report. They are for viewing, not for detection."""
    blurred = cv2.GaussianBlur(gray, (5, 5), 5)
    cv2.imshow("Grayscale", gray)
    cv2.imshow("Blurred", blurred)
    cv2.imshow("Edges", cv2.Canny(blurred, 50, 150))


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("--camera", default="pi", help="'pi' for the Pi camera, or a webcam number")
    options.add_argument("--port", default="/dev/ttyACM0", help="serial port of the Arduino")
    options.add_argument("--no-serial", action="store_true", help="run without the Arduino")
    options.add_argument("--no-window", action="store_true", help="run without a screen, stop with Ctrl+C")
    options.add_argument("--show-steps", action="store_true", help="also show the grayscale, blurred and edge pictures")
    options.add_argument("--log", help="CSV file to write")
    args = options.parse_args()

    arduino = None
    if not args.no_serial:
        import serial
        arduino = serial.Serial(args.port, 9600)
        time.sleep(2)  # the Arduino restarts when the port opens

    detect = make_detector()
    camera = PiCamera() if args.camera == "pi" else Webcam(int(args.camera))
    log_file = open(args.log, "w", newline="") if args.log else None
    log = csv.writer(log_file) if log_file else None
    if log:
        log.writerow(["Frame", "Timestamp", "Marker Detected", "Error", "Processing Time",
                      "Left Motor Speed", "Right Motor Speed"])

    frame_number = 0
    previous = time.time()
    try:
        while True:
            frame = camera.read()
            if frame is None:
                break
            now = time.time()
            elapsed, previous = now - previous, now

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            corners, ids, _ = detect(gray)
            marker = largest_marker(corners, ids) if ids is not None and len(ids) else None
            error = pixel_error(marker["x"], frame.shape[1]) if marker else None

            # With no marker nothing is sent, and the Arduino stops the motors after a short time.
            if arduino and error is not None:
                arduino.write(f"{error}\n".encode())
            # Frames without a marker are logged too, so the detection rate can be measured.
            if log:
                speeds = motor_speeds(error) if marker else ("", "")
                log.writerow([frame_number, now, "Yes" if marker else "No",
                              error if marker else "", elapsed, *speeds])
            frame_number += 1

            if not args.no_window:
                if args.show_steps:
                    show_steps(gray)
                draw(frame, marker, error, 1 / elapsed if elapsed > 0 else 0)
                cv2.imshow("Marker follower, press q to stop", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    except KeyboardInterrupt:
        pass
    finally:
        camera.close()
        cv2.destroyAllWindows()
        if log_file:
            log_file.close()
        if arduino:
            arduino.close()


if __name__ == "__main__":
    main()
