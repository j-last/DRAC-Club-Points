from GUI.MainWindow import MainWindow

import sqlite3
import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
db_path = BASE_DIR / "Database" / "Club_100_2026.db"

# connect to database
conn = sqlite3.connect(db_path)

try:
    conn.execute("PRAGMA foreign_keys = ON;")

    # runs the app
    MainWindow(conn).root.mainloop()

    # makes a backup with a timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    backup_path = BASE_DIR / "Database" / "backups" / f"backup_{timestamp}.db"
    backup_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        dest_conn = sqlite3.connect(backup_path)
        conn.backup(dest_conn)

# closes db connections even if the app crashes
    finally:
        dest_conn.close()
finally: 
    conn.close()
