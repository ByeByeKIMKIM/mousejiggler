import json
import os
import random
import string
import sys
import threading
import time
import webbrowser

# Third-party libraries (install with pip)
import pyautogui
import requests
from pynput import mouse

# --- CONFIGURABLE SETTINGS ---
# Replace this with the actual checkout link from your payment provider.
CHECKOUT_URL = "https://mousejiggler.lemonsqueezy.com/buy/a17a068a-82a0-4bd9-88b8-0158b8e2c1ac?discount=0"
# Replace this with the API endpoint for your chosen service.
LICENSE_API_ENDPOINT = "https://api.lemonsqueezy.com/v1/licenses/validate"

# --- DEFAULT CONFIGURATION ---
# This dictionary is used to create the config.json file if it doesn't exist.
DEFAULT_CONFIG = {
    "is_pro": False,
    "license_key": "",
    "mouse_mover": {
        "delay_seconds": 2,
        "use_custom_boundary": False,
        "boundary_box": {"left": 0, "top": 0, "width": 800, "height": 600},
    },
    "auto_typer": {
        "delay_seconds": 3,
        "use_custom_list": False,
        "custom_list": ["Status update: In progress", "Q4 Projections"],
    },
}

# --- GLOBAL THREADING EVENT ---
stop_event = threading.Event()

# --- CORE FUNCTIONS ---

def load_config(filepath="config.json"):
    """Loads config from a JSON file, or creates a default one."""
    if not os.path.exists(filepath):
        print(f"Config file not found. Creating default '{filepath}'...")
        with open(filepath, "w") as f:
            json.dump(DEFAULT_CONFIG, f, indent=2)
        return DEFAULT_CONFIG
    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        print("Error reading config.json. It might be corrupted. Using default settings.")
        return DEFAULT_CONFIG

def save_config(config, filepath="config.json"):
    """Saves the current configuration to the JSON file."""
    with open(filepath, "w") as f:
        json.dump(config, f, indent=2)

def on_click(x, y, button, pressed):
    """Callback function to stop the script on right-click."""
    if pressed and button == mouse.Button.right:
        print("\nRight-click detected. Stopping all tasks...")
        stop_event.set()
        return False

# --- TASK FUNCTIONS ---

def mouse_mover_task(config):
    """Core loop for moving the mouse based on loaded configuration."""
    print("-> Mouse Mover task started.")
    cfg = config["mouse_mover"]
    is_pro = config["is_pro"]

    if is_pro and cfg["use_custom_boundary"]:
        print("-> Using custom boundary box (Pro feature).")
        box = cfg["boundary_box"]
        min_x, max_x = box["left"], box["left"] + box["width"]
        min_y, max_y = box["top"], box["top"] + box["height"]
    else:
        screen_width, screen_height = pyautogui.size()
        min_x, max_x = 0, screen_width - 1
        min_y, max_y = 0, screen_height - 1

    try:
        while not stop_event.is_set():
            target_x = random.randint(min_x, max_x)
            target_y = random.randint(min_y, max_y)
            pyautogui.moveTo(target_x, target_y, duration=1.0, tween=pyautogui.easeInOutQuad)
            stop_event.wait(cfg["delay_seconds"])
    except pyautogui.FailSafeException:
        print("\nFailsafe triggered in mouse mover.")
        stop_event.set()
    finally:
        print("-> Mouse Mover task finished.")

def auto_typer_task(config):
    """Core loop for typing text based on loaded configuration."""
    print("-> Auto Typer task started.")
    cfg = config["auto_typer"]
    is_pro = config["is_pro"]

    if is_pro and cfg["use_custom_list"] and cfg["custom_list"]:
        print("-> Typing from custom list (Pro feature).")
        text_source = cfg["custom_list"]
    else:
        text_source = None  # Flag to generate random text

    try:
        while not stop_event.is_set():
            text_to_type = (
                random.choice(text_source)
                if text_source
                else "".join(random.choice(string.ascii_letters) for _ in range(10))
            )
            pyautogui.typewrite(text_to_type, interval=0.04)
            stop_event.wait(1.5)
            if stop_event.is_set(): break
            pyautogui.press("backspace", presses=len(text_to_type), interval=0.01)
            stop_event.wait(cfg["delay_seconds"])
    finally:
        print("-> Auto Typer task finished.")

# --- PAYMENT & ACTIVATION ---

def validate_license_key(license_key):
    """Sends a license key to the provider's API for validation."""
    print(f"Validating key: {license_key[:8]}...")
    payload = {"license_key": license_key}
    try:
        response = requests.post(LICENSE_API_ENDPOINT, json=payload, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get("valid"):
                return True, "License key is valid!"
            else:
                return False, data.get("error", "The license key is not active.")
        else:
            return False, f"API Error (Status {response.status_code}). Please try again later."
    except requests.RequestException as e:
        return False, f"Network error: {e}"

def activate_pro(config):
    """Prompts user for a key and attempts activation."""
    key = input("Please paste your license key and press Enter: ").strip()
    if not key:
        print("No key entered.")
        return

    is_valid, message = validate_license_key(key)
    print(message)
    if is_valid:
        config["is_pro"] = True
        config["license_key"] = key
        save_config(config)
        print("✅ Success! Pro features have been unlocked. Please restart the application.")
        sys.exit()

# --- MAIN APPLICATION ---

def main():
    """Main function to display the menu and manage tasks."""
    config = load_config()

    while True:
        status = "⭐ Pro Version" if config["is_pro"] else "Free Version"
        print("\n--- Automation Utility ---")
        print(f"Status: {status}")
        print("----------------------------")
        print("1: Run Random Mouse Mover")
        print("2: Run Auto Typer")
        if config["is_pro"]:
            print("3: Run Both Simultaneously (Pro)")
        print("----------------------------")
        if not config["is_pro"]:
            print("u: Upgrade to Pro (Opens Browser)")
            print("a: Activate Pro Version")
        print("e: Edit Config (Opens config.json)")
        print("q: Quit")

        choice = input("Enter your choice: ").lower()

        tasks_to_run = []
        if choice == '1':
            tasks_to_run.append(mouse_mover_task)
        elif choice == '2':
            tasks_to_run.append(auto_typer_task)
        elif choice == '3' and config["is_pro"]:
            tasks_to_run.extend([mouse_mover_task, auto_typer_task])
        elif choice == 'u' and not config["is_pro"]:
            print("Opening your browser to the upgrade page...")
            webbrowser.open(CHECKOUT_URL)
        elif choice == 'a' and not config["is_pro"]:
            activate_pro(config)
        elif choice == 'e':
            print("Opening config.json for editing. Restart the app after saving.")
            os.startfile("config.json") # For Windows. Use 'open' on macOS, 'xdg-open' on Linux.
        elif choice == 'q':
            print("Exiting.")
            break
        
        if tasks_to_run:
            print("\nStarting task(s) in 3 seconds... RIGHT-CLICK to stop.")
            time.sleep(3)
            stop_event.clear()

            listener = mouse.Listener(on_click=on_click)
            listener.start()

            threads = [threading.Thread(target=task, args=(config,)) for task in tasks_to_run]
            for t in threads:
                t.start()
            for t in threads:
                t.join()

            if listener.is_alive():
                listener.stop()
            print("\nAll tasks have been stopped. Returning to menu.")

if __name__ == "__main__":
    main()