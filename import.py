import os
import gzip
import glob
import pandas as pd
import re
from sqlalchemy import create_engine

# Connection string including your database password
db_uri = 'postgresql://hmichelle:wLHqFI63xXj9b@127.0.0.1:5432/momo_dump'
engine = create_engine(db_uri)

# Adjust path pattern if your files are in a specific subfolder (e.g., './incoming_data/*.gz')
file_pattern = './incoming_Data/*.gz'
files = glob.glob(file_pattern)

print(f"Scanning folder for files...")

data = []
for file_path in files:
    file_name = os.path.basename(file_path)
    
    try:
        with gzip.open(file_path, 'rt', encoding='utf-8') as f:
            row_count = sum(1 for _ in f)
    except Exception:
        row_count = 0
        
    data.append({
        'file_name': file_name,
        'number_of_rows': row_count
    })

df = pd.DataFrame(data)

if df.empty:
    print("No files found matching the pattern in this directory!")
else:
    # Automatically extract historical dates and times from the filenames
    def extract_timestamp_from_filename(filename):
        match = re.search(r'(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})', filename)
        if match:
            year, month, day, hour, minute = match.groups()
            return pd.Series([f"{year}-{month}-{day}", f"{hour}:{minute}:00"])
        return pd.Series([None, None])

    df[['file_date', 'file_time']] = df['file_name'].apply(extract_timestamp_from_filename)

    print(f"Pushing {len(df)} files with correct historical dates to database...")

    df.to_sql('file_info', 
              con=engine, 
              schema='track_dump', 
              if_exists='replace', 
              index=False)

    print(f"Success! Uploaded {len(df)} files with true historical timestamps.")