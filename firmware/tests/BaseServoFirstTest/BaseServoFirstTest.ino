/*
  Arm test 1: base servo (GPIO 5), first test of the ESP32 arm board.
  Checks the board, the servo header, the ESP32Servo library and the wiring.
  Moves 90 -> 100 -> 80 -> 90, one jump each, 1.5 s apart, then stops.
  Result: it worked, but every move was a fast jump, so test 2 moves slowly.
  The motion is in setup(), so the arm moves at every power-up or reset.
  Upload ArmControl.ino again after testing.
*/

#include <ESP32Servo.h>

Servo chassisServo;

const int CHASSIS_PIN = 5; // Base / chassis servo

void setup() {
  Serial.begin(115200);

  chassisServo.setPeriodHertz(50);              // 50 Hz servo signal
  chassisServo.attach(CHASSIS_PIN, 500, 2400);  // 500 us = 0 deg, 2400 us = 180 deg

  Serial.println("Moving chassis servo...");

  chassisServo.write(90);
  delay(1500);
  chassisServo.write(100);   // small moves only for the first test
  delay(1500);
  chassisServo.write(80);
  delay(1500);
  chassisServo.write(90);
  delay(1500);

  Serial.println("Done.");
}

void loop() {
  // empty: the test runs only once
}
