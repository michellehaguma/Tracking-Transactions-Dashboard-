import time
from datetime import datetime
import pandas as pd
from sqlalchemy import create_engine
import alert  # This imports your alert.py script!

db_uri = 'postgresql://hmichelle:wLHqFI63xXj9b@127.0.0.1:5432/momo_dump'
engine = create_engine(db_uri)

def check_pipeline():
    try:
        query = """
            SELECT file_date, file_time 
            FROM track_dump.file_info 
            ORDER BY file_date DESC, file_time DESC 
            LIMIT 1
        """
        df = pd.read_sql(query, con=engine)
        
        if not df.empty:
            # Stitch the date and time together into a Python datetime object
            latest_str = f"{df['file_date'].iloc[0]} {df['file_time'].iloc[0]}"
            latest_timestamp = datetime.strptime(latest_str, "%Y-%m-%d %H:%M:%S")
            
            # Calculate the difference between right now and the last file
            time_diff = datetime.now() - latest_timestamp
            minutes_since_last_file = time_diff.total_seconds() / 60
            
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Watchdog check: Last file was {minutes_since_last_file:.1f} mins ago.")
            
            # 3. Trigger the alert if it's been more than 60 minutes
            if minutes_since_last_file > 60:
                subject = "SLA Warning: BNR Momo Pipeline Stalled"
                message = f"Warning! No files have arrived in the last {minutes_since_last_file:.1f} minutes.\nLast recorded file was at: {latest_timestamp}"
                
                # Call the function from your alert.py file
                alert.send_alert(subject, message)
                
    except Exception as e:
        print(f"Monitor error: {e}")

if __name__ == "__main__":
    print("Starting Pipeline Watch...")
    while True:
        check_pipeline()
        time.sleep(600)  # Sleep for 10 minutes (600 seconds) before checking again