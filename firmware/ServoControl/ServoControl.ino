/*
  Stage 1: move one servo with angles sent over USB.
  Board: Arduino Uno. Servo: SG90, signal on pin 9.
  Reads one number per line at 9600 baud (e.g. "120\n") and moves the servo
  if the number is between 0 and 180. The numbers come from python/ServoControl.py,
  python/CameraTest.py or the Serial Monitor (line ending "Newline").
  Note: toInt() gives 0 for text that is not a number, so "hello" would move the
  servo to 0. The Python scripts only send numbers, so this never happened.
*/

#include <Servo.h>

Servo myServo;

void setup() {

Serial.begin(9600);     // same baud rate as the Python scripts
myServo.attach(9);
myServo.write(90);      // start in the middle, a known position

}

void loop() {
  if (Serial.available() > 0) {
    // "120\n" -> "120"
    String command = Serial.readStringUntil('\n');
    command.trim();     // removes spaces and the "\r" some programs add

    if (command.length() > 0) {
      int angle = command.toInt();   // "120" -> 120

      // only angles the servo can reach
      if (angle >= 0 && angle <= 180) {
        myServo.write(angle);
      }
    }
  }
}
