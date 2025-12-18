import os
import json
import re

class ExtensionAnalyzer:
    def __init__(self, folder_path):
        self.root_path = folder_path
        self.folder_path = folder_path 
        self.manifest_data = {}
        self.risk_score = 0
        self.findings = []
        
        # Risk Databases
        self.DANGEROUS_PERMISSIONS = {
            "high": ["<all_urls>", "tabs", "cookies", "webRequest", "webRequestBlocking", "debugger", "declarativeNetRequest", "nativeMessaging"],
            "medium": ["history", "bookmarks", "management", "privacy", "proxy", "clipboardRead", "downloads"],
            "low": ["storage", "unlimitedStorage", "notifications", "alarms", "contextMenus", "activeTab"]
        }
        self.SUSPICIOUS_PATTERNS = {
            r"eval\(": "Possible arbitrary code execution (High Risk)",
            r"document\.cookie": "Accessing user cookies (Medium Risk)",
            r"keylogger": "Potential Keylogger string detected (Critical)",
            r"navigator\.sendbeacon": "Silent data exfiltration detected (High Risk)"
        }

    def load_manifest(self):
        self.findings.append(f"DEBUG: Scanning root: {os.path.basename(self.root_path)}")
        
        manifest_path = None
        
        # 1. Aggressive Recursive Search
        for root, dirs, files in os.walk(self.root_path):
            for f in files:
                if f.lower() == "manifest.json":
                    manifest_path = os.path.join(root, f)
                    self.folder_path = root
                    self.findings.append(f"DEBUG: Found manifest at: {os.path.relpath(manifest_path, self.root_path)}")
                    break
            if manifest_path: break
        
        if not manifest_path:
            self.findings.append(f"❌ ERROR: manifest.json not found.")
            return False
        
        # 2. Robust JSON Parsing (With URL Protection)
        try:
            with open(manifest_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                
                # Remove BOM
                if content.startswith(u'\ufeff'): content = content[1:]
                
                # --- BETTER CLEANING LOGIC ---
                # 1. Remove Block Comments /* ... */
                content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
                
                # 2. Remove Line Comments //, BUT keep http:// and https://
                # Logic: Split by lines, only strip // if it's NOT part of a URL
                lines = content.split('\n')
                clean_lines = []
                for line in lines:
                    if "//" in line:
                        if "http://" in line or "https://" in line or "chrome://" in line:
                            # Likely a URL, keep the line safe
                            clean_lines.append(line)
                        else:
                            # Strip the comment part
                            clean_lines.append(line.split("//")[0])
                    else:
                        clean_lines.append(line)
                content = "\n".join(clean_lines)

                # 3. Fix trailing commas (common error)
                content = re.sub(r',(\s*})', r'\1', content)
                content = re.sub(r',(\s*])', r'\1', content)

                # Parse with strict=False to allow control characters
                self.manifest_data = json.loads(content, strict=False)
            return True
        except Exception as e:
            self.findings.append(f"❌ JSON PARSE ERROR: {str(e)}")
            return False

    def get_info(self):
        return {
            "name": self.manifest_data.get("name", "Unknown"),
            "version": self.manifest_data.get("version", "0.0")
        }

    def scan_permissions(self):
        perms = self.manifest_data.get("permissions", [])
        if "host_permissions" in self.manifest_data:
            perms.extend(self.manifest_data["host_permissions"])

        self.findings.append(f"🔍 Analyzing {len(perms)} permissions...")
        
        for p in perms:
            if isinstance(p, dict): continue 
            
            if p in self.DANGEROUS_PERMISSIONS["high"]:
                self.findings.append(f"⚠️ HIGH RISK PERMISSION: {p}")
                self.risk_score += 20
            elif p in self.DANGEROUS_PERMISSIONS["medium"]:
                self.findings.append(f"🔸 Medium Risk Permission: {p}")
                self.risk_score += 10
            elif p in self.DANGEROUS_PERMISSIONS["low"]:
                self.findings.append(f"🔹 Low Risk Permission: {p}")
                self.risk_score += 5

    def scan_code(self):
        self.findings.append("🔍 Scanning JavaScript code...")
        for root, dirs, files in os.walk(self.folder_path):
            for file in files:
                if file.endswith(".js"):
                    self._analyze_file_content(os.path.join(root, file), file)

    def _analyze_file_content(self, file_path, file_name):
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
                for pattern, desc in self.SUSPICIOUS_PATTERNS.items():
                    if re.search(pattern, content, re.IGNORECASE):
                        msg = f"🛑 CODE ALERT ({file_name}): {desc}"
                        if msg not in self.findings:
                            self.findings.append(msg)
                            self.risk_score += 15
        except: pass

    def get_final_report(self):
        self.risk_score = min(self.risk_score, 100)
        risk_level = "SAFE"
        if self.risk_score > 75: risk_level = "CRITICAL"
        elif self.risk_score > 40: risk_level = "HIGH"
        elif self.risk_score > 10: risk_level = "MEDIUM"
        elif self.risk_score > 0:  risk_level = "LOW"

        return {"score": self.risk_score, "level": risk_level, "findings": self.findings}