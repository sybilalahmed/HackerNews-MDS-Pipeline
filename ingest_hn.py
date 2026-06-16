import requests
import pyodbc
from datetime import datetime

conn_str = (
    "Driver={ODBC Driver 17 for SQL Server};"
    "Server=localhost\\SQLEXPRESS01;"
    "Database=HN_Analytics;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;" 
)

def fetch_and_load_hn():
    print(f"[{datetime.now()}] Initializing data pipeline stream...")
    
    
    top_url = "https://hacker-news.firebaseio.com/v0/topstories.json"
    try:
        top_ids = requests.get(top_url).json()[:100]
    except Exception as e:
        print(f"Failed to fetch ID list from API: {e}")
        return

    
    try:
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()
    except Exception as e:
        print(f"Database connection failed: {e}")
        return

    
    batch_data = []
    print("Downloading active processing payloads...")
    for item_id in top_ids:
        item_url = f"https://hacker-news.firebaseio.com/v0/item/{item_id}.json"
        try:
            res = requests.get(item_url).json()
            if res and res.get('type') == 'story':
                batch_data.append((
                    res.get('id'),
                    res.get('title'),
                    res.get('by'),
                    res.get('score', 0),
                    res.get('descendants', 0),  
                    res.get('time'),
                    res.get('url', ''),
                    res.get('type')
                ))
        except Exception as e:
            print(f"Skipping ID {item_id}: {e}")
            continue

    
    upsert_query = """
    MERGE stg_raw_hn_posts AS target
    USING (SELECT ? AS item_id) AS source ON (target.item_id = source.item_id)
    WHEN MATCHED THEN
        UPDATE SET score = ?, comment_count = ?, extracted_at = GETDATE()
    WHEN NOT MATCHED THEN
        INSERT (item_id, title, author, score, comment_count, post_time_epoch, post_url, post_type)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """

    try:
      
        records = [(r[0], r[3], r[4], r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]) for r in batch_data]
        cursor.executemany(upsert_query, records)
        conn.commit()
        print(f"[{datetime.now()}] Data pipeline sync complete. Staged/updated {len(batch_data)} records.")
    except Exception as e:
        print(f"Database transaction failure: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    fetch_and_load_hn()