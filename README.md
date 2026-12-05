# Robotic Arm with Colour Tracking (Arduino, ESP32, Python, OpenCV)

Personal project to learn robotics by building: first one servo moved from the laptop,
then a webcam that finds a green object and turns the servo toward it, then a 4-joint
ESP32 robot arm controlled by typed commands. The long-term goal is an arm that sees an
object and picks it up by itself.

Full write-up: [`report/Robot_Arm_Report.pdf`](report/Robot_Arm_Report.pdf)

## Results

| Stage | Result |
|---|---|
| 1. Move one servo | done: Arduino Uno + SG90 servo, angle typed on the laptop and sent over USB |
| 2. Find an object | done: OpenCV finds a green object (HSV mask, erode/dilate, image moments) and its pixel error |
| 3. Vision to motion | software works (1 degree steps toward the object, ±30 px dead zone), but the camera was not mounted on the servo, so real tracking is not shown yet |
| 4. Build the arm | done: base, shoulder, elbow and claw tested one by one, then the whole arm moved by commands like `S 95`; it grabbed an object, but sometimes glitches |
| 5-7. Kinematics, vision pick-and-place, AI | not started |

The vision program and the arm are two separate systems for now: they use different
boards and command formats.

## Project layout

```
firmware/                Arduino IDE sketches
  ServoControl/          Uno, 1 servo on pin 9, commands like "90", 9600 baud
  ArmControl/            ESP32 arm, commands like "B 90" or "S 120", 115200 baud
  tests/                 the four single-joint tests I used while building the arm
python/
  ServoControl.py        type an angle -> the servo moves
  CameraTest.py          green-object detection + one-servo tracking
report/                  LaTeX report + the script that made its figures
```

## How to run

- **Sketches:** open the `.ino` in the Arduino IDE. For the arm, choose "ESP32 Wrover
  Module" (or "ESP32 Dev Module") and install the ESP32 board package and the ESP32Servo
  library. Then open the Serial Monitor at the baud rate above, line ending "Newline".
- **Python** (from the `python` folder, Serial Monitor closed, right COM port in the script):

```
pip install -r requirements.txt
python ServoControl.py
python CameraTest.py      # press q in a video window to stop
```

Note: the test sketches move the arm as soon as they start, so upload `ArmControl.ino`
again after testing.

---

© 2026 Rayan Riachi. All rights reserved.
