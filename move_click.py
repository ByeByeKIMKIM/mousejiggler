import pyautogui
import time
import random
from pynput import mouse

# --- Global Flag ---
# A signal to communicate between the listener thread and the main loop.
keep_running = True

def on_click(x, y, button, pressed):
    """This function is called by the listener when a mouse click is detected."""
    # Check if the button is the right button AND it's being pressed down.
    if pressed and button == mouse.Button.right:
        global keep_running
        print("\nRight-click detected. Stopping the script...")
        keep_running = False
        return False # This stops the listener thread.

# --- Define the boundaries for mouse movement ---
# You can customize these values to fit your screen.
LEFT_BOUNDARY = -1869
RIGHT_BOUNDARY = -128
TOP_BOUNDARY = -474
BOTTOM_BOUNDARY = 456

# LEFT_BOUNDARY = 89
# TOP_BOUNDARY = 96
# RIGHT_BOUNDARY = 1406
# BOTTOM_BOUNDARY= 848

# Start the mouse listener in a separate thread.
listener = mouse.Listener(on_click=on_click)
listener.start()

print("Starting random mouse movement in 5 seconds...")
print("To stop: RIGHT-CLICK YOUR MOUSE/TRACKPAD, move mouse to a corner, or press Ctrl-C.")
time.sleep(5)

try:
    # This loop will continue as long as keep_running is True.
    while keep_running:
        target_x = random.randint(LEFT_BOUNDARY, RIGHT_BOUNDARY)
        target_y = random.randint(TOP_BOUNDARY, BOTTOM_BOUNDARY)
        move_duration = random.uniform(0.5, 1.5)

        pyautogui.moveTo(target_x, target_y, duration=move_duration, tween=pyautogui.easeInOutQuad)
        time.sleep(2)

except (pyautogui.FailSafeException, KeyboardInterrupt):
    print("\nFailsafe triggered or Ctrl-C pressed.")
finally:
    # Ensure the listener is stopped and cleaned up properly.
    keep_running = False
    if listener.is_alive():
        listener.stop()
    print("Program stopped.")