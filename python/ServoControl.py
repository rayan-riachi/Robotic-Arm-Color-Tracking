# Stage 1: move one servo by typing angles on the laptop.
# Works with firmware/ServoControl/ServoControl.ino on the Arduino Uno
# (servo on pin 9, 9600 baud, one number per line).
# Typing 120 sends "120\n" and the servo turns to 120 degrees. q quits.
# The input is checked here first, so only numbers from 0 to 180 reach the board.
# Run from the python/ folder with the Serial Monitor closed:
#   python ServoControl.py

import serial   # pyserial
import time

# Port name and baud rate must match the Arduino (Serial.begin(9600)).
# If the port cannot be opened, check the COM number in Device Manager.
arduino = serial.Serial("COM3", 9600)

# Opening the port resets the Uno, so give it time to restart.
time.sleep(2)

while True:
    user_input = input("Enter angle 0-180, or q to quit: ")

    if user_input == "q":
        break

    try:
        angle = int(user_input)          # "120" -> 120, "abc" -> ValueError
    except ValueError:
        print("Invalid input. Type a number from 0 to 180, or q.")
        continue

    if 0 <= angle <= 180:
        command = f"{angle}\n"           # the newline marks the end of the command
        arduino.write(command.encode())  # a serial port sends bytes, not text
    else:
        print("Angle must be between 0 and 180.")

arduino.close()   # free the COM port for other programs
