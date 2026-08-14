import time
import random
from datetime import datetime
from sqlalchemy import create_engine, text

# Database connection string including your password
db_uri = 'postgresql://hmichelle:wLHqFI63xXj9b@127.0.0.1:5432/momo_dump'
engine = create_engine(db_uri)

print("🚀 Starting direct-to-database live stream generator...")
print("Inserting new records into PostgreSQL... Press Ctrl+C to stop.")

try:
    while True:
        now = datetime.now()
        timestamp_str = now.strftime("%Y%m%d%H%M")
        
        # Generate simulated file name and timestamps
        file_name = f"transactions-{timestamp_str}-17816{random.randint(100,900)}-m3-0.csv.gz"
        file_date = now.strftime("%Y-%m-%d")
        file_time = now.strftime("%H:%M:%S")
        row_count = random.randint(500, 15000)

        # Insert directly into your track_dump.file_info table
        insert_query = text("""
            INSERT INTO track_dump.file_info (file_name, file_date, file_time, number_of_rows)
            VALUES (:file_name, :file_date, :file_time, :row_count);
        """)
        
        with engine.begin() as conn:
            conn.execute(insert_query, {
                "file_name": file_name, 
                "file_date": file_date, 
                "file_time": file_time, 
                "row_count": row_count
            })
            
        print(f"[{file_time}] Ingested -> {file_name} ({row_count:,} rows)", flush=True)

        # Wait 10 minutes (600 seconds). 
        # (Change to 10 or 15 seconds if you want to test and watch your dashboard update immediately!)
        time.sleep(30)

except KeyboardInterrupt:
    print("\n🛑 Direct database stream stopped.")