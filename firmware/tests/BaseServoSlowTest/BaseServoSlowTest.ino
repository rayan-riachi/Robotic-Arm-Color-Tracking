/*
  Arm test 2: base servo (GPIO 5), same moves as test 1 but slow.
  slowMove() steps 1 degree every 30 ms instead of jumping.
  Moves 90 -> 100 -> 80 -> 90, then 90 -> 0 to check the end of the range.
  The motion is in setup(), so the arm moves at every power-up or reset.
  Upload ArmControl.ino again after testing.
*/

#include <ESP32Servo.h>

Servo chassisServo;

const int CHASSIS_PIN = 5;

// Moves from startAngle to endAngle, 1 degree at a time, stepDelay ms per degree.
// e.g. slowMove(chassisServo, 90, 100, 30) writes 90, 91, ..., 100 (about 0.33 s)
void slowMove(Servo &servo, int startAngle, int endAngle, int stepDelay) {
  if (startAngle < endAngle) {
    for (int angle = startAngle; angle <= endAngle; angle++) {
      servo.write(angle);
      delay(stepDelay);
    }
  } else {
    for (int angle = startAngle; angle >= endAngle; angle--) {
      servo.write(angle);
      delay(stepDelay);
    }
  }
}

void setup() {
  Serial.begin(115200);

  chassisServo.setPeriodHertz(50);
  chassisServo.attach(CHASSIS_PIN, 500, 2400);

  Serial.println("Slow chassis servo test");

  slowMove(chassisServo, 90, 100, 30);
  delay(500);

  slowMove(chassisServo, 100, 80, 30);
  delay(500);

  slowMove(chassisServo, 80, 90, 30);
  delay(500);

  slowMove(chassisServo, 90, 0, 30);   // to the end of the range, about 2.7 s
  delay(500);

  Serial.println("Done.");
}

void loop() {
}
