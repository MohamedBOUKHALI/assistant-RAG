from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

def create_it_support_pdf(file_path):
    c = canvas.Canvas(file_path, pagesize=letter)
    width, height = letter
    
    # Page 1: Procedures
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, "IT Support Procedures - Internal Document")
    
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, height - 80, "1. Password Reset Procedure")
    c.setFont("Helvetica", 10)
    text = [
        "To reset a user password, follow these steps:",
        "1. Verify the identity of the technician via their employee ID.",
        "2. Access the Active Directory Management Console.",
        "3. Search for the user by their email or username.",
        "4. Right-click on the user account and select 'Reset Password'.",
        "5. Provide a temporary password and check 'User must change password at next logon'.",
        "6. Notify the user via a secure channel."
    ]
    y = height - 100
    for line in text:
        c.drawString(60, y, line)
        y -= 15
        
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y - 20, "2. Network Connectivity Troubleshooting")
    c.setFont("Helvetica", 10)
    text = [
        "If a technician reports a connectivity issue:",
        "- Check if the device has a valid IP address using 'ipconfig'.",
        "- Ping the gateway (192.168.1.1) to verify local connection.",
        "- Ping 8.8.8.8 to check external internet access.",
        "- If pings fail, check the physical cable or the Wi-Fi status.",
        "- Restart the network adapter if necessary."
    ]
    y -= 40
    for line in text:
        c.drawString(60, y, line)
        y -= 15
        
    # Page 2: FAQ & Incident Management
    c.showPage()
    y = height - 50
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "3. Frequently Asked Questions (FAQ)")
    y -= 20
    c.setFont("Helvetica-Bold", 10)
    c.drawString(60, y, "Q: What is the company's VPN address?")
    y -= 15
    c.setFont("Helvetica", 10)
    c.drawString(70, y, "A: The primary VPN address is vpn.company.com. Use your AD credentials and MFA.")
    
    y -= 30
    c.setFont("Helvetica-Bold", 10)
    c.drawString(60, y, "Q: How do I report a hardware incident?")
    y -= 15
    c.setFont("Helvetica", 10)
    c.drawString(70, y, "A: Use the ticketing system at https://itsupport.company.com/tickets or call extension 5555.")
    
    y -= 40
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "4. Incident Severity Levels")
    y -= 20
    text = [
        "Level 1 (Critical): Total service outage affecting all users (e.g., mail server down).",
        "Level 2 (High): Major degradation of service or outage affecting a department.",
        "Level 3 (Medium): Technical issue affecting a single user with no workaround.",
        "Level 4 (Low): Small technical issues with a known workaround or general inquiry."
    ]
    c.setFont("Helvetica", 10)
    for line in text:
        c.drawString(60, y, line)
        y -= 15
        
    c.save()
    print(f"PDF created at {file_path}")

if __name__ == "__main__":
    pdf_path = os.path.join("data", "it_support_v1.pdf")
    create_it_support_pdf(pdf_path)
