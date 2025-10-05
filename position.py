import pyautogui
import time

print("Press Ctrl-C to quit.")

try:
    while True:
        # Get and print the mouse coordinates.
        x, y = pyautogui.position()
        positionStr = f"X: {str(x).ljust(4)} Y: {str(y).ljust(4)}"
        print(positionStr, end='\r')
        time.sleep(0.1)
except KeyboardInterrupt:
    print("\nDone.")

# -1869 -474,  -128 -4437
# -1869 456,  -128 450
#
#