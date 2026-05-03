import os
import sqlite3
import sys
sys.stdout.reconfigure(encoding='utf-8')

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT_DIR, "poultry_data.db")

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
cur.execute("SELECT sql FROM sqlite_master WHERE name='batches'")
print(cur.fetchone()[0])
conn.close()
