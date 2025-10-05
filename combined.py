import pyautogui
import time
import random
import string
from pynput import mouse
import sys
import threading

# --- Thread-Safe Stop Signal ---
# An Event is a simple way to communicate between threads.
# We'll .set() it to signal that all threads should stop.
stop_event = threading.Event()

def on_click(x, y, button, pressed):
    """Callback function to stop the script on right-click."""
    if pressed and button == mouse.Button.right:
        print("\nRight-click detected. Stopping all tasks...")
        stop_event.set()  # This signals all listening threads to stop
        return False      # This stops the pynput listener thread itself

def mouse_mover_task():
    """
    The core loop for moving the mouse.
    This function is designed to be run in a separate thread.
    """
    print("-> Mouse Mover task started.")
    try:
        screen_width, screen_height = pyautogui.size()
        # The loop continues as long as the stop_event is NOT set
        while not stop_event.is_set():
            target_x = random.randint(0, screen_width - 1)
            target_y = random.randint(0, screen_height - 1)
            move_duration = random.uniform(0.5, 1.5)
            
            pyautogui.moveTo(target_x, target_y, duration=move_duration, tween=pyautogui.easeInOutQuad)
            
            # Instead of time.sleep(), we wait on the event. This makes the
            # script stop almost instantly when right-clicked, instead of
            # finishing its sleep cycle.
            stop_event.wait(2) 
            
    except pyautogui.FailSafeException:
        print("\nFailsafe triggered in mouse mover.")
        stop_event.set() # Signal other threads to stop too
    finally:
        print("-> Mouse Mover task finished.")

def auto_typer_task():
    """
    The core loop for typing and deleting text.
    This function is also designed to be run in a separate thread.
    """
    print("-> Auto Typer task started.")
    try:
        while not stop_event.is_set():
            text_to_type = ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(random.randint(5, 15)))
            
            pyautogui.typewrite(text_to_type, interval=0.04)
            stop_event.wait(1.5) # Using event.wait for responsive stopping
            
            if stop_event.is_set(): break
            
            pyautogui.press('backspace', presses=len(text_to_type), interval=0.01)
            stop_event.wait(3)

    finally:
        print("-> Auto Typer task finished.")

def main():
    """Main function to provide user choice and manage threads."""
    while True:
        print("\n--- Automation Utility ---")
        print("1: Run Random Mouse Mover")
        print("2: Run Auto Typer")
        print("3: Run Both Simultaneously")
        print("q: Quit")
        choice = input("Enter your choice: ")

        if choice in ['1', '2', '3']:
            print("\nStarting in 3 seconds... RIGHT-CLICK to stop.")
            time.sleep(3)
            
            stop_event.clear()  # Reset the stop signal for a new run
            
            # Create and start the single mouse listener
            listener = mouse.Listener(on_click=on_click)
            listener.start()

            threads = []
            if choice == '1':
                # Run only the mouse mover
                mouse_thread = threading.Thread(target=mouse_mover_task)
                threads.append(mouse_thread)
                mouse_thread.start()
            
            elif choice == '2':
                # Run only the auto typer
                typer_thread = threading.Thread(target=auto_typer_task)
                threads.append(typer_thread)
                typer_thread.start()
            
            elif choice == '3':
                # Run both tasks by creating a thread for each
                mouse_thread = threading.Thread(target=mouse_mover_task)
                typer_thread = threading.Thread(target=auto_typer_task)
                threads.extend([mouse_thread, typer_thread])
                mouse_thread.start()
                typer_thread.start()
            
            # Wait for all threads to complete. They will complete when the
            # stop_event is set by the right-click.
            for t in threads:
                t.join()
            
            # Clean up the listener
            if listener.is_alive():
                listener.stop()

            print("All tasks have been stopped.")

        elif choice.lower() == 'q':
            print("Exiting program.")
            sys.exit()
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()