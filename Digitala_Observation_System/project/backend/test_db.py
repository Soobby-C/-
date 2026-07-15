import sqlite3
import os

db_path = r'C:\Users\86191\.crawl4ai\.crawl4ai\robots\robots_cache.db'
print(f'DB path: {db_path}')
print(f'Exists: {os.path.exists(db_path)}')
print(f'Dir writable: {os.access(os.path.dirname(db_path), os.W_OK)}')

try:
    conn = sqlite3.connect(db_path)
    conn.execute('PRAGMA journal_mode=WAL')
    print('DB connection OK')
    conn.close()
except Exception as e:
    print(f'Error: {e}')
