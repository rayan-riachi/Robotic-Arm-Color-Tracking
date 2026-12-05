/*
  Arm test 3: shoulder servo (GPIO 16), the joint that carries the most weight.
  Moves 0 -> 90 -> 120 -> 150, 20 ms per degree, 0.7 s pause between moves.
  The first write is 0 degrees. The program does not know where the shoulder
  really is, so if it was resting near 90 it first jumps to 0. This is one
  reason ArmControl.ino starts from an assumed pose and only moves on command.
  The motion is in setup(), so the arm moves at every power-up or reset.
  Upload ArmControl.ino again after testing.
*/

#include <ESP32Servo.h>

Servo shoulderServo;

const int SHOULDER_PIN = 16;

// same helper as in BaseServoSlowTest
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

  shoulderServo.setPeriodHertz(50);
  shoulderServo.attach(SHOULDER_PIN, 500, 2400);

  Serial.println("Slow shoulder servo test");

  slowMove(shoulderServo, 0, 90, 20);
  delay(700);

  slowMove(shoulderServo, 90, 120, 20);
  delay(700);

  slowMove(shoulderServo, 120, 150, 20);
  delay(700);

  Serial.println("Done.");
}

void loop() {
}
