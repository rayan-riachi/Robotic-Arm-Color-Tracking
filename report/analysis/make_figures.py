# Makes the two figures of the report (not part of the robot code):
#   pwm.png             the servo signal for 0, 90 and 180 degrees
#   vision_pipeline.png the vision steps of CameraTest.py on a made-up test image
# The test image has a green ball, 150 single green pixels (noise) and two small
# green patches, so I can see what the mask clean-up removes and what it keeps.
# Needs: opencv-python, numpy, matplotlib
# Run from anywhere: python report/analysis/make_figures.py

from pathlib import Path

import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")               # save figures without opening windows
import matplotlib.pyplot as plt

FIG = Path(__file__).resolve().parents[1] / "figures"
FIG.mkdir(exist_ok=True)


# ---------------------------------------------------------- 1) PWM signal
# one pulse every 20 ms, the pulse width sets the angle
plt.figure(figsize=(7.2, 2.6))
for k, (width, label) in enumerate([(0.5, "0°: 0.5 ms"), (1.45, "90°: 1.45 ms"), (2.4, "180°: 2.4 ms")]):
    t = [0, 0, width, width, 20, 20, 20 + width, 20 + width, 40]
    y = np.array([0, 1, 1, 0, 0, 1, 1, 0, 0]) + (2 - k) * 1.5    # three signals stacked
    plt.plot(t, y, lw=2)
    plt.text(41, (2 - k) * 1.5 + 0.35, label, fontsize=9, va="center")
plt.annotate("", xy=(0, 4.25), xytext=(20, 4.25), arrowprops=dict(arrowstyle="<->", color="grey"))
plt.text(10, 4.45, "period 20 ms (50 Hz)", ha="center", fontsize=8, color="grey")
plt.xlim(-1, 50)
plt.ylim(-0.2, 4.9)
plt.yticks([])
plt.xlabel("time (ms)")
plt.tight_layout()
plt.savefig(FIG / "pwm.png", dpi=200)
plt.close()


# ---------------------------------------------------------- 2) vision steps on a test image
H, W = 480, 640
green = (40, 200, 40)                                     # BGR

img = np.full((H, W, 3), 90, np.uint8)                    # grey background
cv2.rectangle(img, (0, int(H * 0.7)), (W, H), (60, 70, 80), -1)   # a darker "table"
ball_x, ball_y = W // 2 - 110, H // 2 - 30
cv2.circle(img, (ball_x, ball_y), 45, green, -1)          # the object

rng = np.random.default_rng(0)                            # same noise every run
for x, y in zip(rng.integers(0, W, 150), rng.integers(0, H, 150)):
    img[y, x] = green                                     # single noise pixels
cv2.circle(img, (540, 90), 6, green, -1)                  # two small green patches
cv2.circle(img, (500, 400), 6, green, -1)

# the same steps and values as CameraTest.py
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
mask_raw = cv2.inRange(hsv, (40, 80, 80), (80, 255, 255))
mask = cv2.erode(mask_raw, None, iterations=1)
mask = cv2.dilate(mask, None, iterations=2)
m = cv2.moments(mask)
area = m["m00"] / 255
obj_x = int(m["m10"] / m["m00"])
obj_y = int(m["m01"] / m["m00"])
error_x = obj_x - W // 2

# area of the ball alone, without the noise and the patches
ball_only = np.zeros((H, W, 3), np.uint8)
cv2.circle(ball_only, (ball_x, ball_y), 45, green, -1)
ball_raw = cv2.inRange(cv2.cvtColor(ball_only, cv2.COLOR_BGR2HSV), (40, 80, 80), (80, 255, 255))
ball_clean = cv2.dilate(cv2.erode(ball_raw, None, iterations=1), None, iterations=2)

print("white pixels: raw mask", int(mask_raw.sum() / 255), "| after clean-up", int(area))
print("ball alone: raw", int(ball_raw.sum() / 255), "| after clean-up", int(ball_clean.sum() / 255))
print("computed centre", (obj_x, obj_y), "| real ball centre", (ball_x, ball_y), "| error_x", error_x)

# the drawings of the "Webcam Test" window
shown = img.copy()
cx, cy = W // 2, H // 2
cv2.circle(shown, (obj_x, obj_y), 10, (0, 0, 255), -1)
cv2.line(shown, (cx, cy), (obj_x, obj_y), (0, 0, 255), 2)
cv2.line(shown, (cx - 30, 0), (cx - 30, H), (0, 255, 255), 2)
cv2.line(shown, (cx + 30, 0), (cx + 30, H), (0, 255, 255), 2)
cv2.circle(shown, (cx, cy), 10, (0, 255, 0), -1)
cv2.line(shown, (cx, 0), (cx, H), (255, 0, 0), 2)
cv2.line(shown, (0, cy), (W, cy), (255, 0, 0), 2)

fig, ax = plt.subplots(1, 4, figsize=(11, 2.6))
panels = [(img[:, :, ::-1], "1. camera frame\n480 x 640 x 3"),            # BGR -> RGB to show it
          (mask_raw, f"2. inRange mask\n{int(mask_raw.sum() / 255)} white px"),
          (mask, f"3. after erode + dilate\n{int(area)} white px"),
          (shown[:, :, ::-1], "4. 'Webcam Test' window\n(centre, error line, dead zone)")]
for a, (picture, title) in zip(ax, panels):
    a.imshow(picture, cmap="gray")
    a.set_title(title, fontsize=8.5)
    a.axis("off")
plt.tight_layout()
plt.savefig(FIG / "vision_pipeline.png", dpi=200)
plt.close()
print("figures saved in", FIG)
