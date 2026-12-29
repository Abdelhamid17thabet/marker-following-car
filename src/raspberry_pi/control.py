"""Control law shared by the car, the log analysis and the tests. No camera or OpenCV needed."""

ERROR_LIMIT = 255   # pixels, the range the Arduino expects
KP = 0.5            # proportional gain
BASE_SPEED = 50     # PWM when the marker is centred
MIN_SPEED = 30
MAX_SPEED = 100


def limit(value, low, high):
    return max(low, min(value, high))


def pixel_error(marker_x, frame_width):
    """Horizontal distance from the middle of the frame. Positive means the marker is on the right."""
    return limit(int(marker_x) - frame_width // 2, -ERROR_LIMIT, ERROR_LIMIT)


def motor_speeds(error):
    """The (left, right) PWM the Arduino sets for this error."""
    left = limit(BASE_SPEED - KP * error, MIN_SPEED, MAX_SPEED)
    right = limit(BASE_SPEED + KP * error, MIN_SPEED, MAX_SPEED)
    return left, right
