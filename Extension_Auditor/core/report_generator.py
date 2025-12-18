import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from datetime import datetime

class ReportGenerator:
    def __init__(self, save_path="reports"):
        self.save_path = save_path
        if not os.path.exists(self.save_path):
            os.makedirs(self.save_path)

    def generate_pdf(self, extension_name, version, score, risk_level, findings):
        # Create filename based on timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"Audit_Report_{extension_name.replace(' ', '_')}_{timestamp}.pdf"
        filepath = os.path.join(self.save_path, filename)

        c = canvas.Canvas(filepath, pagesize=letter)
        width, height = letter

        # --- HEADER ---
        c.setFillColor(colors.darkblue)
        c.rect(0, height - 80, width, 80, fill=True, stroke=False)
        
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 24)
        c.drawString(50, height - 50, "Browser Extension Security Audit")
        
        c.setFont("Helvetica", 12)
        c.drawString(50, height - 70, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

        # --- SUMMARY SECTION ---
        c.setFillColor(colors.black)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, height - 120, f"Target: {extension_name} (v{version})")

        # Color code the risk level
        risk_color = colors.green
        if risk_level == "CRITICAL": risk_color = colors.red
        elif risk_level == "HIGH": risk_color = colors.orange
        elif risk_level == "MEDIUM": risk_color = colors.yellow

        c.setFillColor(risk_color)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, height - 145, f"Risk Level: {risk_level}")
        c.drawString(250, height - 145, f"Security Score: {score}/100")

        # --- DETAILED FINDINGS ---
        c.setFillColor(colors.black)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, height - 180, "Detailed Findings:")
        
        c.setFont("Helvetica", 10)
        y_position = height - 200

        for finding in findings:
            if y_position < 50:  # New page if at bottom
                c.showPage()
                y_position = height - 50
            
            # Simple text wrapping logic
            if len(finding) > 90:
                finding = finding[:90] + "..."
            
            # Add warning icon text
            if "HIGH" in finding or "Critical" in finding:
                c.setFillColor(colors.red)
            else:
                c.setFillColor(colors.black)

            c.drawString(60, y_position, f"• {finding}")
            y_position -= 20

        # --- FOOTER ---
        c.save()
        return filepath