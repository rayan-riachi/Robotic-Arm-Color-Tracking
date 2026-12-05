/*
  Stage 4: manual control of the 4-joint arm.
  Board: ESP32 board from the arm kit. Joints: base, shoulder, elbow, claw.

  The arm only moves when a command is typed in the Serial Monitor
  (115200 baud, line ending "Newline"):
      B angle   base      e.g. B 100
      S angle   shoulder  e.g. S 95
      E angle   elbow     e.g. E 90
      G angle   claw      e.g. G 70
  Small letters also work. The joint moves 1 degree every 30 ms and the
  program prints e.g. "Base moved to 100".

  Pins: base 5, shoulder 16, elbow 17, claw 18.
  Use the 18650 battery pack for real moves, USB power is not enough for 4 servos.

  Why no motion in setup(): the ESP32 runs the program every time it is powered
  or reset (also during an upload). My earlier tests moved the arm in setup(),
  and the arm moved by surprise when the power came back.
  The angle variables are only what the program last sent. The servos cannot
  report their real position, so the first move after power-up can be a jump.
  Still missing: safe limits for each joint (any angle 0-180 is accepted).
*/

#include <ESP32Servo.h>   // the normal Servo.h does not work on the ESP32

// One object per servo.
Servo chassisServo;
Servo shoulderServo;
Servo elbowServo;
Servo clawServo;

const int CHASSIS_PIN  = 5;
const int SHOULDER_PIN = 16;
const int ELBOW_PIN    = 17;
const int CLAW_PIN     = 18;

// Starting values I assume for now.
// These are software memory values, not measured real positions.
int chassisAngle  = 90;
int shoulderAngle = 90;
int elbowAngle    = 90;
int clawAngle     = 60;   // claw half open (found by testing)

const int STEP_DELAY = 30;   // ms per 1-degree step, about 33 degrees per second

/*
  Moves the servo from currentAngle to targetAngle, 1 degree at a time.
  &servo: works on the real servo object, not a copy.
  &currentAngle: updates the caller's variable (e.g. shoulderAngle), so the
  program remembers the new angle for the next move.
  Example: 90 -> 95 writes 90, 91, ..., 95 (30 ms apart).
*/
void slowMove(Servo &servo, int &currentAngle, int targetAngle) {
  targetAngle = constrain(targetAngle, 0, 180);   // keeps the target between 0 and 180

  if (currentAngle < targetAngle) {
    for (int angle = currentAngle; angle <= targetAngle; angle++) {
      servo.write(angle);
      delay(STEP_DELAY);
    }
  } else {
    for (int angle = currentAngle; angle >= targetAngle; angle--) {
      servo.write(angle);
      delay(STEP_DELAY);
    }
  }

  currentAngle = targetAngle;
}

void setup() {
  Serial.begin(115200);

  // 50 Hz = one pulse every 20 ms, standard for hobby servos.
  chassisServo.setPeriodHertz(50);
  shoulderServo.setPeriodHertz(50);
  elbowServo.setPeriodHertz(50);
  clawServo.setPeriodHertz(50);

  // 500 us pulse = 0 degrees, 2400 us = 180 degrees.
  // No write() here, so nothing moves until a command arrives.
  chassisServo.attach(CHASSIS_PIN, 500, 2400);
  shoulderServo.attach(SHOULDER_PIN, 500, 2400);
  elbowServo.attach(ELBOW_PIN, 500, 2400);
  clawServo.attach(CLAW_PIN, 500, 2400);

  Serial.println("Robot arm manual control ready.");
  Serial.println("Commands:");
  Serial.println("B angle  = base/chassis");
  Serial.println("S angle  = shoulder");
  Serial.println("E angle  = elbow");
  Serial.println("G angle  = gripper/claw");
  Serial.println("Example: B 100");
}

void loop() {
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');  // e.g. "S 120"
    command.trim();

    // shortest valid command is 3 characters, e.g. "B 5"
    if (command.length() < 3) {
      Serial.println("Invalid command. Example: B 100");
      return;
    }

    char joint = command.charAt(0);         // "S 120" -> 'S'
    int spaceIndex = command.indexOf(' ');  // "S 120" -> 1

    if (spaceIndex == -1) {
      Serial.println("Missing space. Example: B 100");
      return;
    }

    // "S 120" -> "120" -> 120 (text that is not a number gives 0)
    int targetAngle = command.substring(spaceIndex + 1).toInt();

    if (targetAngle < 0 || targetAngle > 180) {
      Serial.println("Angle must be between 0 and 180.");
      return;
    }

    if (joint == 'B' || joint == 'b') {
      slowMove(chassisServo, chassisAngle, targetAngle);
      Serial.print("Base moved to ");
      Serial.println(chassisAngle);
    }
    else if (joint == 'S' || joint == 's') {
      slowMove(shoulderServo, shoulderAngle, targetAngle);
      Serial.print("Shoulder moved to ");
      Serial.println(shoulderAngle);
    }
    else if (joint == 'E' || joint == 'e') {
      slowMove(elbowServo, elbowAngle, targetAngle);
      Serial.print("Elbow moved to ");
      Serial.println(elbowAngle);
    }
    else if (joint == 'G' || joint == 'g') {
      slowMove(clawServo, clawAngle, targetAngle);
      Serial.print("Gripper moved to ");
      Serial.println(clawAngle);
    }
    else {
      Serial.println("Unknown joint. Use B, S, E, or G.");
    }
  }
}
