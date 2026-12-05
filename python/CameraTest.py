# Stages 2 and 3: find a green object with the webcam and turn one servo toward it.
# Works with firmware/ServoControl/ServoControl.ino on the Arduino Uno (9600 baud).
# It is not connected to the 4-joint arm, which uses "B 90" commands at 115200 baud.
#
# Every frame:
#   BGR frame -> HSV -> green mask (0 or 255) -> erode, dilate -> moments
#   -> centre of the green pixels -> error_x = object_x - image centre
#   -> LEFT / RIGHT / CENTERED with a +-30 px dead zone
#   -> at most every 0.05 s, change the servo angle by 1 degree and send it
# Press q in one of the two windows to stop. The servo goes back to 90 at the end.
#
# The step is always 1 degree, whatever the size of the error (not proportional control).
# It can only centre the object if the camera turns with the servo. With a fixed
# camera the error never changes, so the angle keeps stepping until 0 or 180.
#
# Run from the python/ folder: python CameraTest.py

import cv2      # OpenCV
import serial   # pyserial
import time

# -----------------------------
# Serial setup
# -----------------------------
# Same port settings as ServoControl.py.
arduino = serial.Serial("COM3", 9600)
time.sleep(2)  # Give Arduino time to reset after opening serial port.

def send_angle(angle):
    # e.g. 89 -> "89\n"
    command = f"{angle}\n"
    arduino.write(command.encode())


# -----------------------------
# Camera setup
# -----------------------------
# Index 1 is the USB webcam. Index 0 is usually the laptop's own camera.
cap = cv2.VideoCapture(1)

# Minimum green area (in pixels) before the object centre is trusted.
# This stops tiny green noise from being treated like the real object.
MIN_AREA = 500

# If the object is within +-30 px of the image centre, it counts as centred.
# Without this the servo would keep shaking left and right around the centre.
DEAD_ZONE = 30


# Servo control variables.
servo_angle = 90        # last angle sent (the servo cannot report its real angle)
STEP = 1                # degrees per update

SERVO_DIRECTION = 1     # set to -1 if the servo turns the wrong way

UPDATE_INTERVAL = 0.05  # seconds between servo updates
last_update_time = time.time()

# Send initial servo position.
send_angle(servo_angle)

try:
    while True:
        # frame: array of shape (height, width, 3), BGR order, values 0-255
        ret, frame = cap.read()

        if not ret:
            print("Failed to read from camera.")
            break

        height, width, channels = frame.shape   # e.g. 480, 640, 3

        center_x = width // 2
        center_y = height // 2

        # Convert to HSV before drawing anything, so the drawings never show up in the mask.
        # HSV keeps the colour (hue) apart from the brightness, so one hue range
        # finds green in light and in shade.
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # OpenCV hue goes from 0 to 179, so 40-80 is green.
        # Saturation and value of at least 80 reject grey, white and very dark pixels.
        lower_green = (40, 80, 80)
        upper_green = (80, 255, 255)

        # Mask: 255 where the pixel is green, 0 everywhere else. Shape (height, width).
        mask = cv2.inRange(hsv, lower_green, upper_green)

        # Erode removes small white noise, then dilate grows the real blob back
        # (default 3x3 kernel).
        mask = cv2.erode(mask, None, iterations=1)
        mask = cv2.dilate(mask, None, iterations=2)

        # m00 = sum of the pixel values, m10 = sum of x * value, m01 = sum of y * value
        moments = cv2.moments(mask)

        # The mask is 0 or 255, so m00 / 255 is the number of white pixels.
        green_area = moments["m00"] / 255

        direction = "NO OBJECT"

        if green_area > MIN_AREA:
            # Centre of the white pixels (this also means m00 is not 0 here).
            object_x = int(moments["m10"] / moments["m00"])
            object_y = int(moments["m01"] / moments["m00"])

            # How far the object is from the image centre (negative = left).
            error_x = object_x - center_x
            error_y = object_y - center_y   # not used yet (no tilt servo)

            if error_x > DEAD_ZONE:
                direction = "RIGHT"
            elif error_x < -DEAD_ZONE:
                direction = "LEFT"
            else:
                direction = "CENTERED"

            # -----------------------------
            # Servo tracking logic
            # -----------------------------
            current_time = time.time()

            # Change the angle at most every UPDATE_INTERVAL seconds, not every frame,
            # so the servo speed does not depend on the camera frame rate.
            if current_time - last_update_time >= UPDATE_INTERVAL:
                old_angle = servo_angle

                if direction == "LEFT":
                    servo_angle -= STEP * SERVO_DIRECTION
                elif direction == "RIGHT":
                    servo_angle += STEP * SERVO_DIRECTION

                # Keep the angle between 0 and 180.
                servo_angle = max(0, min(180, servo_angle))

                # Only send when the angle changed.
                if servo_angle != old_angle:
                    send_angle(servo_angle)

                last_update_time = current_time

            print(
                f"object=({object_x}, {object_y}) "
                f"error_x={error_x} "
                f"direction={direction} "
                f"servo_angle={servo_angle} "
                f"green_area={green_area}"
            )

            # Draw detected object center (red dot, OpenCV colours are BGR).
            cv2.circle(frame, (object_x, object_y), 10, (0, 0, 255), -1)

            # Draw error line from frame center to object center.
            cv2.line(
                frame,
                (center_x, center_y),
                (object_x, object_y),
                (0, 0, 255),
                2
            )

            cv2.putText(
                frame,
                f"Object: ({object_x}, {object_y})",
                (20, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )

            cv2.putText(
                frame,
                f"Error X: {error_x}",
                (20, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )

            cv2.putText(
                frame,
                f"Direction: {direction}",
                (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )

        else:
            # Nothing green enough, so the servo does not move.
            print(f"No object detected. area={green_area}")

            cv2.putText(
                frame,
                "No green object detected",
                (20, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )

        # Draw dead-zone boundaries (yellow lines at centre +-30 px).
        cv2.line(
            frame,
            (center_x - DEAD_ZONE, 0),
            (center_x - DEAD_ZONE, height),
            (0, 255, 255),
            2
        )

        cv2.line(
            frame,
            (center_x + DEAD_ZONE, 0),
            (center_x + DEAD_ZONE, height),
            (0, 255, 255),
            2
        )

        # Draw camera center marker and crosshair.
        cv2.circle(frame, (center_x, center_y), 10, (0, 255, 0), -1)
        cv2.line(frame, (center_x, 0), (center_x, height), (255, 0, 0), 2)
        cv2.line(frame, (0, center_y), (width, center_y), (255, 0, 0), 2)

        cv2.putText(
            frame,
            f"Frame Center: ({center_x}, {center_y})",
            (20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        cv2.imshow("Mask", mask)
        cv2.imshow("Webcam Test", frame)

        # waitKey(1) also lets OpenCV refresh the windows.
        if cv2.waitKey(1) == ord("q"):
            break

finally:
    # Runs even after an error or Ctrl+C: servo back to the middle, then free
    # the camera, the COM port and the windows.
    send_angle(90)
    time.sleep(0.3)

    cap.release()
    arduino.close()
    cv2.destroyAllWindows()
