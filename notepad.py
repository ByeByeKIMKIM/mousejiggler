import json
import os
import random
import string
import sys
import threading
import time
import webbrowser
import platform
import subprocess

# Third-party libraries
import pyautogui
import requests
from pynput import mouse

# Use ttkbootstrap for a modern UI
import ttkbootstrap as ttk
from ttkbootstrap.scrolled import ScrolledText # Use the themed ScrolledText
from tkinter import messagebox

# --- CONFIGURABLE SETTINGS ---
CHECKOUT_URL = "https://mousejiggler.lemonsqueezy.com/buy/a17a068a-82a0-4bd9-88b8-0158b8e2c1ac" # UPDATE THIS
LICENSE_API_ENDPOINT = "https://api.lemonsqueezy.com/v1/licenses/validate" # UPDATE THIS

# # --- CONFIGURATION MANAGEMENT ---
# CONFIG_FILE = "config.json"
# DEFAULT_CONFIG = {
#     "is_pro": False,
#     "license_key": "",
#     "mouse_mover": {
#         "enabled": True, "delay_seconds": 4.0,
#         "use_custom_boundary": False,
#         "boundary_box": {"left": 100, "top": 100, "width": 800, "height": 600},
#     },
#     "auto_typer": {
#         "enabled": False, "delay_seconds": 4.0,
#         "use_custom_list": False,
#         "custom_list": ["Default message 1", "Default message 2"],
#     },
# }

# def resource_path(relative_path):
#     """ Get absolute path to resource, works for dev and for PyInstaller """
#     try:
#         # PyInstaller creates a temp folder and stores path in _MEIPASS
#         base_path = sys._MEIPASS
#     except Exception:
#         base_path = os.path.abspath(".")

#     return os.path.join(base_path, relative_path)

# def load_config():
#     if not os.path.exists(CONFIG_FILE):
#         save_config(DEFAULT_CONFIG)
#         return DEFAULT_CONFIG
#     try:
#         with open(CONFIG_FILE, "r") as f:
#             return json.load(f)
#     except (json.JSONDecodeError, IOError):
#         save_config(DEFAULT_CONFIG)
#         return DEFAULT_CONFIG

# def save_config(config):
#     try:
#         with open(CONFIG_FILE, "w") as f:
#             json.dump(config, f, indent=2)
#     except IOError:
#         pass

# --- CONFIGURATION MANAGEMENT ---
def get_config_path():
    """Returns the path to the config file in the user's home directory."""
    home_dir = os.path.expanduser("~")
    # Using a dot-prefix to make the file hidden on macOS/Linux
    return os.path.join(home_dir, ".notepad_app_config.json")

CONFIG_FILE = get_config_path()
DEFAULT_CONFIG = {
    "is_pro": False,
    "license_key": "",
    "mouse_mover": {
        "enabled": True, "delay_seconds": 4.0,
        "use_custom_boundary": False,
        "boundary_box": {"left": 100, "top": 100, "width": 800, "height": 600},
    },
    "auto_typer": {
        "enabled": False, "delay_seconds": 4.0,
        "use_custom_list": False,
        "custom_list": ["Default message 1", "Default message 2"],
    },
}

# The resource_path function is no longer needed for the config file,
# but we leave it in case you add other assets like icons later.
def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def load_config():
    """Loads config from user's home directory."""
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG
    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG

def save_config(config):
    """Saves config to user's home directory."""
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=2)
    except IOError:
        # In a real app, you might want to log this error
        pass

# --- GLOBAL CONTROL VARIABLES ---
stop_event = threading.Event()
active_threads = []
config = load_config()

# --- TASK LOGIC (runs in background threads) ---

def on_click(x, y, button, pressed):
    if pressed and button == mouse.Button.right:
        if not stop_event.is_set():
            stop_event.set()
        return False

def mouse_mover_task(cfg, is_pro):
    if is_pro and cfg["use_custom_boundary"]:
        box = cfg["boundary_box"]
        min_x, max_x = box["left"], box["left"] + box["width"]
        min_y, max_y = box["top"], box["top"] + box["height"]
    else:
        w, h = pyautogui.size()
        min_x, max_x = 0, w - 1
        min_y, max_y = 0, h - 1
    
    while not stop_event.is_set():
        pyautogui.moveTo(random.randint(min_x, max_x), random.randint(min_y, max_y), 1.0, pyautogui.easeInOutQuad)
        stop_event.wait(cfg["delay_seconds"])

def auto_typer_task(cfg, is_pro):
    text_source = cfg["custom_list"] if is_pro and cfg["use_custom_list"] and cfg["custom_list"] else None
    while not stop_event.is_set():
        text = random.choice(text_source) if text_source else "".join(random.choices(string.ascii_letters + string.digits, k=12))
        pyautogui.typewrite(text, 0.02)
        stop_event.wait(1.5)
        if stop_event.is_set(): break
        pyautogui.press("backspace", presses=len(text), interval=0.01)
        stop_event.wait(cfg["delay_seconds"])

# --- MAIN GUI APPLICATION CLASS ---

class AutoUtilityApp(ttk.Window):
    def __init__(self):
        super().__init__(themename="litera") 
        self.title("Notepad")
        self.geometry("600x900")

        self.is_running = False
        self.build_ui()
        self.update_ui_from_config()

        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def build_ui(self):
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill="both", expand=True)

        # --- Mouse Mover Section ---
        mover_frame = ttk.LabelFrame(main_frame, text="Mouse Mover", padding=10)
        mover_frame.pack(fill="x", pady=5)
        self.mover_enabled = ttk.BooleanVar()
        ttk.Checkbutton(mover_frame, text="Enable Mouse Mover", variable=self.mover_enabled, bootstyle="round-toggle").pack(anchor="w", pady=5)
        ttk.Label(mover_frame, text="Move Delay (seconds) [Pro Feature]:").pack(anchor="w")
        self.mover_delay = ttk.Entry(mover_frame, width=10)
        self.mover_delay.pack(anchor="w", pady=(0, 10))

        # Pro: Boundary Box
        self.mover_boundary_frame = ttk.LabelFrame(mover_frame, text="Custom Boundary [Pro Feature]", padding=10)
        self.mover_boundary_frame.pack(fill="x", pady=5)
        self.mover_use_boundary = ttk.BooleanVar()
        # MODIFIED: Checkbox now spans 5 columns to cover the new explanation label
        ttk.Checkbutton(self.mover_boundary_frame, text="Use Custom Boundary", variable=self.mover_use_boundary, bootstyle="round-toggle").grid(row=0, columnspan=5, sticky="w", pady=5)
        
        ttk.Label(self.mover_boundary_frame, text="L:").grid(row=1, column=0)
        self.mover_b_left = ttk.Entry(self.mover_boundary_frame, width=6)
        self.mover_b_left.grid(row=1, column=1, padx=5)
        ttk.Label(self.mover_boundary_frame, text="T:").grid(row=1, column=2)
        self.mover_b_top = ttk.Entry(self.mover_boundary_frame, width=6)
        self.mover_b_top.grid(row=1, column=3, padx=5)
        
        ttk.Label(self.mover_boundary_frame, text="W:").grid(row=2, column=0)
        self.mover_b_width = ttk.Entry(self.mover_boundary_frame, width=6)
        self.mover_b_width.grid(row=2, column=1, padx=5)
        ttk.Label(self.mover_boundary_frame, text="H:").grid(row=2, column=2)
        self.mover_b_height = ttk.Entry(self.mover_boundary_frame, width=6)
        self.mover_b_height.grid(row=2, column=3, padx=5)
        
        # --- NEW: Explanation for the custom boundary fields ---
        explanation_text = (
            "L: Left edge position (x)\n"
            "T: Top edge position (y)\n"
            "W: Width in pixels\n"
            "H: Height in pixels\n\n"
            "Note: (0,0) is the top-left\n"
            "corner of the screen."
        )
        explanation_label = ttk.Label(
            self.mover_boundary_frame, 
            text=explanation_text, 
            justify="left", 
            bootstyle="secondary"
        )
        explanation_label.grid(row=1, column=4, rowspan=2, sticky="w", padx=(20, 0))
        # --- END NEW ---

        # --- Auto Typer Section ---
        typer_frame = ttk.LabelFrame(main_frame, text="Auto Typer", padding=10)
        typer_frame.pack(fill="x", pady=5)
        self.typer_enabled = ttk.BooleanVar()
        ttk.Checkbutton(typer_frame, text="Enable Auto Typer", variable=self.typer_enabled, bootstyle="round-toggle").pack(anchor="w", pady=5)
        ttk.Label(typer_frame, text="Typing Delay (seconds) [Pro Feature]:").pack(anchor="w")
        self.typer_delay = ttk.Entry(typer_frame, width=10)
        self.typer_delay.pack(anchor="w", pady=(0, 10))
        
        # Pro: Custom Text List
        self.typer_list_frame = ttk.LabelFrame(typer_frame, text="Custom Text List [Pro Feature]", padding=10)
        self.typer_list_frame.pack(fill="x", pady=5)
        self.typer_use_list = ttk.BooleanVar()
        ttk.Checkbutton(self.typer_list_frame, text="Use Custom List (one phrase per line)", variable=self.typer_use_list, bootstyle="round-toggle").pack(anchor="w", pady=5)
        self.typer_custom_list = ScrolledText(self.typer_list_frame, height=4, width=50, autohide=True)
        self.typer_custom_list.pack(fill="x", expand=True)

        # --- Control & Status Section ---
        control_frame = ttk.Frame(main_frame, padding=10)
        control_frame.pack(fill="x")
        self.start_stop_button = ttk.Button(control_frame, text="Start", command=self.toggle_tasks, bootstyle="success", width=15)
        self.start_stop_button.pack(pady=10, ipady=5)
        self.status_label = ttk.Label(control_frame, text="Status: Stopped", bootstyle="danger")
        self.status_label.pack()
        
        # --- Pro Activation Section ---
        self.pro_frame = ttk.LabelFrame(main_frame, text="Pro Activation", padding=10)
        self.pro_frame.pack(fill="x", pady=10)
        self.pro_status_label = ttk.Label(self.pro_frame, text="Version: Free", bootstyle="info")
        self.pro_status_label.pack()
        self.license_entry = ttk.Entry(self.pro_frame, width=40)
        self.license_entry.pack(pady=5)
        self.activate_button = ttk.Button(self.pro_frame, text="Activate Pro", command=self.activate_pro, bootstyle="primary-outline")
        self.activate_button.pack(side="left", padx=5, fill="x", expand=True)
        self.upgrade_button = ttk.Button(self.pro_frame, text="Upgrade Now", command=lambda: webbrowser.open(CHECKOUT_URL), bootstyle="primary")
        self.upgrade_button.pack(side="right", padx=5, fill="x", expand=True)
        
    def update_ui_from_config(self):
        """Populates the GUI fields with values from the loaded config."""
        self.mover_enabled.set(config["mouse_mover"]["enabled"])
        self.mover_delay.delete(0, "end")
        self.mover_delay.insert(0, config["mouse_mover"]["delay_seconds"])
        self.mover_use_boundary.set(config["mouse_mover"]["use_custom_boundary"])
        box = config["mouse_mover"]["boundary_box"]
        self.mover_b_left.delete(0, "end")
        self.mover_b_left.insert(0, box["left"])
        self.mover_b_top.delete(0, "end")
        self.mover_b_top.insert(0, box["top"])
        self.mover_b_width.delete(0, "end")
        self.mover_b_width.insert(0, box["width"])
        self.mover_b_height.delete(0, "end")
        self.mover_b_height.insert(0, box["height"])
        
        self.typer_enabled.set(config["auto_typer"]["enabled"])
        self.typer_delay.delete(0, "end")
        self.typer_delay.insert(0, config["auto_typer"]["delay_seconds"])
        self.typer_use_list.set(config["auto_typer"]["use_custom_list"])
        self.typer_custom_list.delete("1.0", "end")
        self.typer_custom_list.insert("1.0", "\n".join(config["auto_typer"]["custom_list"]))
        
        self.update_pro_features()

    def update_pro_features(self):
        """Enables/disables Pro UI elements based on license status."""
        is_pro = config.get("is_pro", False)
        pro_state = "normal" if is_pro else "disabled"

        self.mover_delay.config(state=pro_state)
        self.typer_delay.config(state=pro_state)
        
        self.typer_custom_list.text.config(state=pro_state)

        for frame in [self.mover_boundary_frame, self.typer_list_frame]:
            for widget in frame.winfo_children():
                if widget != self.typer_custom_list:
                    try:
                        widget.configure(state=pro_state)
                    except Exception:
                        pass
        
        if is_pro:
            self.pro_status_label.config(text="Version: ⭐ Pro", bootstyle="success")
            self.license_entry.pack_forget()
            self.activate_button.pack_forget()
            self.upgrade_button.pack_forget()
        else:
            self.pro_status_label.config(text="Version: Free", bootstyle="info")


    def collect_config_from_ui(self):
        """Gathers values from the UI and updates the global config dict."""
        try:
            config["mouse_mover"]["enabled"] = self.mover_enabled.get()
            config["mouse_mover"]["delay_seconds"] = float(self.mover_delay.get())
            config["mouse_mover"]["use_custom_boundary"] = self.mover_use_boundary.get()
            config["mouse_mover"]["boundary_box"]["left"] = int(self.mover_b_left.get())
            config["mouse_mover"]["boundary_box"]["top"] = int(self.mover_b_top.get())
            config["mouse_mover"]["boundary_box"]["width"] = int(self.mover_b_width.get())
            config["mouse_mover"]["boundary_box"]["height"] = int(self.mover_b_height.get())

            config["auto_typer"]["enabled"] = self.typer_enabled.get()
            config["auto_typer"]["delay_seconds"] = float(self.typer_delay.get())
            config["auto_typer"]["use_custom_list"] = self.typer_use_list.get()
            text_list = self.typer_custom_list.get("1.0", "end-1c").strip().split("\n")
            config["auto_typer"]["custom_list"] = [line for line in text_list if line]
            return True
        except ValueError:
            messagebox.showerror("Invalid Input", "Please ensure all number fields (delays, boundaries) contain valid numbers.")
            return False

    def toggle_tasks(self):
        if self.is_running:
            self.stop_tasks()
        else:
            self.start_tasks()
    
    def start_tasks(self):
        if not self.collect_config_from_ui():
            return

        mover_enabled = config["mouse_mover"]["enabled"]
        typer_enabled = config["auto_typer"]["enabled"]
        is_pro = config["is_pro"]

        if not is_pro:
            config["mouse_mover"]["delay_seconds"] = 4.0
            config["auto_typer"]["delay_seconds"] = 4.0
            self.mover_delay.delete(0, "end")
            self.mover_delay.insert(0, "4.0")
            self.typer_delay.delete(0, "end")
            self.typer_delay.insert(0, "4.0")

        if mover_enabled and typer_enabled and not is_pro:
            messagebox.showwarning(
                "Pro Feature",
                "Running the Mouse Mover and Auto Typer simultaneously is a Pro feature.\n\nPlease enable only one module or upgrade to Pro."
            )
            return
        
        stop_event.clear()
        global active_threads
        active_threads = []

        if mover_enabled:
            t = threading.Thread(target=mouse_mover_task, args=(config["mouse_mover"], is_pro), daemon=True)
            active_threads.append(t)
        
        if typer_enabled:
            t = threading.Thread(target=auto_typer_task, args=(config["auto_typer"], is_pro), daemon=True)
            active_threads.append(t)

        if not active_threads:
            messagebox.showwarning("No Tasks Enabled", "Please enable at least one module before starting.")
            return
        
        self.is_running = True
        self.start_stop_button.config(text="Stop", bootstyle="danger")
        self._start_countdown(5)

    def _start_countdown(self, seconds):
        if self.is_running and seconds > 0:
            self.status_label.config(text=f"Status: Starting in {seconds}...", bootstyle="warning")
            self.after(1000, self._start_countdown, seconds - 1)
        elif self.is_running:
            self._execute_tasks()

    def _execute_tasks(self):
        self.status_label.config(text=f"Status: Running... (Right-click to stop)", bootstyle="success")
        
        self.listener_thread = threading.Thread(target=lambda: mouse.Listener(on_click=on_click).run(), daemon=True)
        self.listener_thread.start()
        
        global active_threads
        for t in active_threads:
            t.start()
            
        self.after(100, self.check_if_stopped)

    def stop_tasks(self):
        stop_event.set()
        self.is_running = False
        self.status_label.config(text="Status: Stopped", bootstyle="danger")
        self.start_stop_button.config(text="Start", bootstyle="success")
    
    def check_if_stopped(self):
        if self.is_running and stop_event.is_set():
            self.stop_tasks()
        if self.is_running:
             self.after(100, self.check_if_stopped)

    def activate_pro(self):
        key = self.license_entry.get().strip()
        if not key:
            messagebox.showerror("Error", "Please enter a license key.")
            return
        
        self.activate_button.config(text="Validating...", state="disabled")
        threading.Thread(target=self.validate_key_thread, args=(key,), daemon=True).start()

    def validate_key_thread(self, key):
        try:
            response = requests.post(LICENSE_API_ENDPOINT, json={"license_key": key}, timeout=10)
            if response.status_code == 200 and response.json().get("valid"):
                messagebox.showinfo("Success", "License key is valid! Pro features unlocked.")
                config["is_pro"] = True
                config["license_key"] = key
                save_config(config)
                self.update_ui_from_config()
            else:
                error = response.json().get('error', 'Invalid or inactive key.')
                messagebox.showerror("Activation Failed", f"Could not activate: {error}")
        except requests.RequestException as e:
            messagebox.showerror("Network Error", f"Could not connect to activation server: {e}")
        finally:
            self.activate_button.config(text="Activate Pro", state="normal")

    def on_closing(self):
        if self.is_running:
            self.stop_tasks()
        if self.collect_config_from_ui():
            save_config(config)
        self.destroy()

if __name__ == "__main__":
    app = AutoUtilityApp()
    app.mainloop()