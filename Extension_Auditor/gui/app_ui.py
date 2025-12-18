import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import threading
import subprocess  # To open the PDF automatically
from core.extractor import ExtensionExtractor
from core.analyzer import ExtensionAnalyzer
from core.report_generator import ReportGenerator

class SecurityAuditorApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("Browser Extension Security Auditor")
        self.geometry("900x700")
        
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

        # --- EXPORT FEATURE SETUP ---
        self.current_report_data = None
        
        # Hidden Export Button (we create it here but don't pack/show it yet)
        self.btn_export = ctk.CTkButton(self.main_area, text="📄 Download PDF Report", 
                                      fg_color="green", 
                                      height=40,
                                      font=ctk.CTkFont(size=16, weight="bold"),
                                      command=self.export_report)

    def log(self, message):
        self.console_log.insert("end", message + "\n")
        self.console_log.see("end")

    def upload_file(self):
        # Hide the export button if a new file is uploaded
        self.btn_export.pack_forget()
        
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
            self.log(f"✅ Extraction Successful")
            
            # 2. Analyze
            self.log("\n--- STARTING PHASE 3: SECURITY SCAN ---")
            analyzer = ExtensionAnalyzer(extract_path)
            
            # ATTEMPT TO LOAD MANIFEST
            if analyzer.load_manifest():
                data = analyzer.get_info()
                self.log(f"📘 Analyzing: {data.get('name')} (v{data.get('version')})")
                
                # RUN THE SCANS
                analyzer.scan_permissions()
                analyzer.scan_code()
                
                # GET RESULTS
                report = analyzer.get_final_report()
                
                # SAVE DATA FOR EXPORT
                self.current_report_data = {
                    "name": data.get('name'),
                    "version": data.get('version'),
                    "score": report['score'],
                    "level": report['level'],
                    "findings": report['findings']
                }

                # PRINT RESULTS TO LOG
                for finding in report['findings']:
                    self.log(finding)
                
                self.log("\n----------------------------------")
                self.log(f"🛡️ SECURITY SCORE: {report['score']}/100")
                self.log(f"🛡️ RISK LEVEL: {report['level']}")
                self.log("----------------------------------")
                self.log("✅ Analysis Complete.")

                # SHOW EXPORT BUTTON (Must use .after() because we are in a thread)
                self.after(0, lambda: self.btn_export.pack(pady=20))
                
            else:
                # --- ERROR HANDLING ---
                self.log("❌ CRITICAL ERROR: Could not read extension.")
                self.log("👇 DEBUG LOGS (Why it failed):")
                # Print the specific errors/findings from the analyzer to help debugging
                for issue in analyzer.findings:
                    self.log(issue)
        else:
            self.log("❌ Error: Extraction Failed.")

    def export_report(self):
        if self.current_report_data:
            generator = ReportGenerator()
            try:
                path = generator.generate_pdf(
                    self.current_report_data['name'],
                    self.current_report_data['version'],
                    self.current_report_data['score'],
                    self.current_report_data['level'],
                    self.current_report_data['findings']
                )
                messagebox.showinfo("Success", f"Report saved to:\n{path}")
                
                # Try to open the PDF automatically
                try:
                    os.startfile(path)
                except AttributeError:
                    # Linux/MacOS support
                    subprocess.call(['open', path])
            except Exception as e:
                messagebox.showerror("Error", f"Failed to generate report: {str(e)}")