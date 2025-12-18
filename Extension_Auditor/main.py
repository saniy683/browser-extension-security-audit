import os
import sys
import customtkinter as ctk
from gui.app_ui import SecurityAuditorApp

# Ensure we can find the core and gui modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def main():
    print("------------------------------------------------")
    print("   Browser Extension Security Auditor v1.0")
    print("   Starting System...")
    print("------------------------------------------------")

    # Set Theme (The "Impressive" Look)
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")

    # Launch GUI
    app = SecurityAuditorApp()
    app.mainloop()

if __name__ == "__main__":
    main()
