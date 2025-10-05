import pyautogui
import time
import random
import string
from pynput import mouse

# --- Global Flag ---
keep_running = True

def on_click(x, y, button, pressed):
    """This function is called by the listener when a mouse click occurs."""
    # We check if the button is the right button AND it's being pressed down.
    if pressed and button == mouse.Button.right:
        global keep_running
        print("\nRight-click detected. Stopping the script...")
        keep_running = False
        return False # Stops the listener thread

def generate_random_string(min_len, max_len):
    """Generates a random string of letters, digits, and spaces."""
    length = random.randint(min_len, max_len)
    chars = string.ascii_letters + string.digits + ' ' * 10
    return ''.join(random.choice(chars) for _ in range(length))

# Start the mouse listener in a background thread.
listener = mouse.Listener(on_click=on_click)
listener.start()

print("Starting automatic typing in 5 seconds...")
print("To stop: RIGHT-CLICK YOUR MOUSE/TRACKPAD or press Ctrl-C.")
time.sleep(5)

try:
    while keep_running:
        text_to_type = generate_random_string(min_len=5, max_len=15)
        
        print(f"Typing {len(text_to_type)} characters...")
        pyautogui.typewrite(text_to_type, interval=0.04)
        
        time.sleep(1.5)
        
        if not keep_running:
            break
            
        print("Deleting text...")
        for _ in range(len(text_to_type)):
            pyautogui.press('backspace')
            time.sleep(0.01)
        
        time.sleep(3)

except KeyboardInterrupt:
    print("\nCtrl-C pressed. Stopping the script...")
finally:
    keep_running = False
    if listener.is_alive():
        listener.stop()
    print("Program stopped.")