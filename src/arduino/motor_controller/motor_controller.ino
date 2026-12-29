// Receives the marker's horizontal error from the Raspberry Pi and steers the car.
// Each message is one whole number from -255 to 255 followed by a new line, at 9600 baud.

const int LEFT_FORWARD = 5;
const int LEFT_BACKWARD = 6;
const int RIGHT_FORWARD = 9;
const int RIGHT_BACKWARD = 10;
const int LEFT_ENABLE = 3;    // PWM
const int RIGHT_ENABLE = 11;  // PWM

const int BASE_SPEED = 50;
const int MIN_SPEED = 30;
const int MAX_SPEED = 100;
const float KP = 0.5;

// Stop when no error arrives for this long: the marker is out of view or the cable is out.
const unsigned long LOST_AFTER_MS = 500;
unsigned long lastMessage = 0;

void setMotor(int forwardPin, int backwardPin, int enablePin, int speed) {
  digitalWrite(forwardPin, speed > 0 ? HIGH : LOW);
  digitalWrite(backwardPin, LOW);
  analogWrite(enablePin, speed);
}

void drive(int left, int right) {
  setMotor(LEFT_FORWARD, LEFT_BACKWARD, LEFT_ENABLE, left);
  setMotor(RIGHT_FORWARD, RIGHT_BACKWARD, RIGHT_ENABLE, right);
}

void setup() {
  pinMode(LEFT_FORWARD, OUTPUT);
  pinMode(LEFT_BACKWARD, OUTPUT);
  pinMode(RIGHT_FORWARD, OUTPUT);
  pinMode(RIGHT_BACKWARD, OUTPUT);
  pinMode(LEFT_ENABLE, OUTPUT);
  pinMode(RIGHT_ENABLE, OUTPUT);
  drive(0, 0);
  Serial.begin(9600);
  Serial.setTimeout(50);
}

void loop() {
  if (Serial.available() > 0) {
    int error = constrain(Serial.readStringUntil('\n').toInt(), -255, 255);
    int left = constrain(BASE_SPEED - KP * error, MIN_SPEED, MAX_SPEED);
    int right = constrain(BASE_SPEED + KP * error, MIN_SPEED, MAX_SPEED);
    drive(left, right);
    lastMessage = millis();
  } else if (millis() - lastMessage > LOST_AFTER_MS) {
    drive(0, 0);
  }
}
