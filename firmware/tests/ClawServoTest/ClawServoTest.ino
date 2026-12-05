/*
  Arm test 4: claw servo (GPIO 18).
  Moves 60 -> 80 -> 40 -> 60, slowly (50 ms per degree). The claw jams easily
  at its fully open or closed end, so I kept to a small range instead of 0-180.
  Result: it worked, and the claw later gripped an object with ArmControl.ino.
  The motion is in setup(), so the arm moves at every power-up or reset.
  Upload ArmControl.ino again after testing.
*/

#include <ESP32Servo.h>

Servo clawServo;

const int CLAW_PIN = 18;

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

  clawServo.setPeriodHertz(50);
  clawServo.attach(CLAW_PIN, 500, 2400);

  Serial.println("Slow claw servo test");

  slowMove(clawServo, 60, 80, 50);
  delay(700);

  slowMove(clawServo, 80, 40, 50);
  delay(700);

  slowMove(clawServo, 40, 60, 50);
  delay(700);

  Serial.println("Done.");
}

void loop() {
}
