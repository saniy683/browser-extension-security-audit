import os

# --- CONFIGURATION ---
PROJECT_NAME = "Extension_Auditor"
FOLDERS = [
    f"{PROJECT_NAME}/core",         # Backend Logic
    f"{PROJECT_NAME}/gui",          # Frontend UI
    f"{PROJECT_NAME}/utils",        # Helper scripts
    f"{PROJECT_NAME}/reports",      # Final PDF reports
    f"{PROJECT_NAME}/temp",         # Extracted files go here
    f"{PROJECT_NAME}/assets",       # Images/Icons
]

# --- FILE CONTENTS (The "Impressive" Code) ---

# 1. REQUIREMENTS (Dependencies)
CODE_REQ = """customtkinter
pillow
packaging
"""

# 2. MAIN.PY (Entry Point)
CODE_MAIN = """import os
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
"""

# 3. GUI (Modern Interface)
CODE_GUI = """import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import threading
from core.extractor import ExtensionExtractor
from core.analyzer import ExtensionAnalyzer

class SecurityAuditorApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("Browser Extension Security Auditor")
        self.geometry("900x650")
        
        # Grid Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar (Left)
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        self.logo_label = ctk.CTkLabel(self.sidebar, text="🛡️ BESA", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=20)

        self.btn_dashboard = ctk.CTkButton(self.sidebar, text="Dashboard", fg_color="transparent", border_width=2)
        self.btn_dashboard.grid(row=1, column=0, padx=20, pady=10)

        # Main Content (Right)
        self.main_area = ctk.CTkFrame(self, corner_radius=10)
        self.main_area.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        # Header
        self.lbl_header = ctk.CTkLabel(self.main_area, text="Upload Extension for Analysis", font=ctk.CTkFont(size=24))
        self.lbl_header.pack(pady=40)

        # Upload Button
        self.btn_upload = ctk.CTkButton(self.main_area, text="Select File (.crx / .zip)", height=50, command=self.upload_file)
        self.btn_upload.pack(pady=10)

        # Status Log
        self.console_log = ctk.CTkTextbox(self.main_area, width=600, height=300)
        self.console_log.pack(pady=20)
        self.log("System Ready. Waiting for file...")

    def log(self, message):
        self.console_log.insert("end", message + "\\n")
        self.console_log.see("end")

    def upload_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Extension Files", "*.crx *.zip *.xpi")])
        if file_path:
            self.log(f"File selected: {os.path.basename(file_path)}")
            self.start_analysis(file_path)

    def start_analysis(self, file_path):
        # Run in separate thread to prevent UI freezing
        thread = threading.Thread(target=self.run_process, args=(file_path,))
        thread.start()

    def run_process(self, file_path):
        self.log("--- STARTING PHASE 2: EXTRACTION ---")
        
        # 1. Extract
        extractor = ExtensionExtractor()
        extract_path = extractor.extract(file_path)
        
        if extract_path:
            self.log(f"✅ Extraction Successful: {extract_path}")
            
            # 2. Analyze Manifest
            self.log("--- STARTING PHASE 2: MANIFEST CHECK ---")
            analyzer = ExtensionAnalyzer(extract_path)
            if analyzer.load_manifest():
                data = analyzer.get_info()
                self.log(f"✅ Extension Name: {data.get('name', 'Unknown')}")
                self.log(f"✅ Version: {data.get('version', 'Unknown')}")
                self.log("Phase 2 Complete. Ready for Security Scanning.")
            else:
                self.log("❌ Error: Manifest.json missing or invalid.")
        else:
            self.log("❌ Error: Extraction Failed.")
"""

# 4. CORE: EXTRACTOR
CODE_EXTRACTOR = """import zipfile
import os
import shutil

class ExtensionExtractor:
    def __init__(self):
        self.base_temp_path = os.path.join(os.getcwd(), "temp")
        if not os.path.exists(self.base_temp_path):
            os.makedirs(self.base_temp_path)

    def extract(self, file_path):
        try:
            # Create a clean folder name from the file name
            folder_name = os.path.basename(file_path).replace(".", "_")
            extract_dest = os.path.join(self.base_temp_path, folder_name)

            # Clean up if it already exists
            if os.path.exists(extract_dest):
                shutil.rmtree(extract_dest)
            os.makedirs(extract_dest)

            # Unzip
            with zipfile.ZipFile(file_path, 'r') as zip_ref:
                zip_ref.extractall(extract_dest)
            
            return extract_dest
        except Exception as e:
            print(f"Extraction Error: {e}")
            return None
"""

# 5. CORE: ANALYZER
CODE_ANALYZER = """import os
import json

class ExtensionAnalyzer:
    def __init__(self, folder_path):
        self.folder_path = folder_path
        self.manifest_data = {}

    def load_manifest(self):
        manifest_path = os.path.join(self.folder_path, "manifest.json")
        if not os.path.exists(manifest_path):
            return False
        
        try:
            with open(manifest_path, 'r', encoding='utf-8') as f:
                # Remove comments if any (basic approach)
                content = f.read()
                self.manifest_data = json.loads(content)
            return True
        except:
            return False

    def get_info(self):
        return {
            "name": self.manifest_data.get("name", "Unknown"),
            "version": self.manifest_data.get("version", "0.0")
        }
"""

# --- BUILDER FUNCTION ---
def create_project():
    print("🚀 Building Project Structure...")
    
    # 1. Create Folders
    for folder in FOLDERS:
        os.makedirs(folder, exist_ok=True)
        print(f"📂 Created: {folder}")

    # 2. Create Files
    files = {
        f"{PROJECT_NAME}/requirements.txt": CODE_REQ,
        f"{PROJECT_NAME}/main.py": CODE_MAIN,
        f"{PROJECT_NAME}/gui/app_ui.py": CODE_GUI,
        f"{PROJECT_NAME}/gui/__init__.py": "",
        f"{PROJECT_NAME}/core/extractor.py": CODE_EXTRACTOR,
        f"{PROJECT_NAME}/core/analyzer.py": CODE_ANALYZER,
        f"{PROJECT_NAME}/core/__init__.py": ""
    }

    for path, content in files.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"📄 Created: {path}")

    print("\n✅ SETUP COMPLETE!")
    print("------------------------------------------------")
    print("NEXT STEPS:")
    print(f"1. cd {PROJECT_NAME}")
    print("2. pip install -r requirements.txt")
    print("3. python main.py")

if __name__ == "__main__":
    create_project()