import smtplib
from email.mime.text import MIMEText
import csv
import os
from datetime import datetime

TARGET_EMAIL = "targetemail@gmail.com"

# SMTP setup details
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "your_email"
SENDER_PASSWORD = "your_password" 

def send_alert(subject, message):
    msg = MIMEText(message)
    msg['Subject'] = subject
    msg['From'] = SENDER_EMAIL
    msg['To'] = TARGET_EMAIL

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        print(f"Alert successfully sent to {TARGET_EMAIL}")
        
        # --- HARDCODED ABSOLUTE PATH ---
        log_file = "/home/hmichelle/projects/alert_logs.csv"
        file_exists = os.path.isfile(log_file)
        
        with open(log_file, mode='a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            # Add headers if the file is being created for the first time
            if not file_exists:
                writer.writerow(["Timestamp", "Target Email", "Subject", "Message"])
            
            # Append the actual alert data
            timestamp_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            writer.writerow([timestamp_now, TARGET_EMAIL, subject, message])
            
    except Exception as e:
        print(f"Error sending email: {e}")
